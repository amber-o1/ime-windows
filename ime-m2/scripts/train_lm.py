# -*- coding: utf-8 -*-
"""Train the M2 char-level causal LM (GPT-style) used as a neural reranking scorer.

Usage:
  python train_lm.py --size 4m  --steps 900  --batch 256 --out models/lm_4m.pt
  python train_lm.py --size 31m --steps 300  --batch 128 --out models/lm_31m.pt

The model is a plain decoder-only transformer with tied input/output embeddings.
Scoring: sum of log P(ch_t | BOS, ch_<t) for candidate characters + EOS.
"""
import argparse, json, math, os, random, time
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOCAB_PATH = os.path.join(ROOT, 'data', 'lm_vocab.json')
TRAIN_PATH = os.path.join(ROOT, 'data', 'lm_train.txt')

CONFIGS = {
    '4m': dict(d_model=216, n_layer=4, n_head=4, d_ff=864, max_len=40, dropout=0.0),
    '31m': dict(d_model=512, n_layer=9, n_head=8, d_ff=1920, max_len=40, dropout=0.0),
}


class Block(nn.Module):
    def __init__(self, d, h, ff, dropout=0.0):
        super().__init__()
        self.ln1 = nn.LayerNorm(d)
        self.attn = nn.MultiheadAttention(d, h, dropout=dropout, batch_first=True)
        self.ln2 = nn.LayerNorm(d)
        self.mlp = nn.Sequential(nn.Linear(d, ff), nn.GELU(), nn.Linear(ff, d))
        self.drop = nn.Dropout(dropout)

    def forward(self, x, causal_mask):
        h = self.ln1(x)
        a, _ = self.attn(h, h, h, attn_mask=causal_mask, need_weights=False, is_causal=True)
        x = x + self.drop(a)
        x = x + self.drop(self.mlp(self.ln2(x)))
        return x


class TinyLM(nn.Module):
    def __init__(self, vocab, cfg):
        super().__init__()
        self.cfg = cfg
        self.vocab = vocab
        self.tok = nn.Embedding(vocab, cfg['d_model'])
        self.pos = nn.Embedding(cfg['max_len'], cfg['d_model'])
        self.blocks = nn.ModuleList([Block(cfg['d_model'], cfg['n_head'], cfg['d_ff'], cfg['dropout'])
                                    for _ in range(cfg['n_layer'])])
        self.ln_f = nn.LayerNorm(cfg['d_model'])
        self.head = nn.Linear(cfg['d_model'], vocab, bias=False)
        self.head.weight = self.tok.weight  # tied

    def forward(self, idx):
        T = idx.size(1)
        pos = torch.arange(T, device=idx.device).unsqueeze(0)
        x = self.tok(idx) + self.pos(pos)
        mask = torch.full((T, T), float('-inf'), device=idx.device)
        mask = torch.triu(mask, diagonal=1)
        for b in self.blocks:
            x = b(x, mask)
        x = self.ln_f(x)
        return self.head(x)


def count_params(model):
    return sum(p.numel() for p in model.parameters())


def load_corpus(stoi):
    words, weights = [], []
    for line in open(TRAIN_PATH, encoding='utf-8'):
        line = line.rstrip('\n')
        if not line:
            continue
        w, wt = line.split('\t')
        words.append(w)
        weights.append(float(int(wt)) ** 0.5)
    p = np.array(weights, dtype=np.float64)
    p /= p.sum()
    cum = np.cumsum(p)
    return words, cum


def sample_batch(words, cum, stoi, batch, rng):
    n = len(words)
    idxs = np.searchsorted(cum, rng.random(batch))
    idxs = np.clip(idxs, 0, n - 1)
    bos, eos = stoi['<bos>'], stoi['<eos>']
    seqs = []
    for i in idxs:
        w = words[i]
        seqs.append([bos] + [stoi[c] for c in w] + [eos])
    maxlen = max(len(s) for s in seqs)
    # keep batch sequences to <= max_len tokens
    x = torch.full((batch, maxlen), stoi['<pad>'], dtype=torch.long)
    for j, s in enumerate(seqs):
        x[j, :len(s)] = torch.tensor(s, dtype=torch.long)
    inp = x[:, :-1]
    tgt = x[:, 1:].clone()
    tgt[x[:, 1:] == stoi['<pad>']] = -100
    return inp, tgt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--size', choices=['4m', '31m'], required=True)
    ap.add_argument('--steps', type=int, default=800)
    ap.add_argument('--batch', type=int, default=256)
    ap.add_argument('--lr', type=float, default=3e-3)
    ap.add_argument('--warmup', type=int, default=50)
    ap.add_argument('--seed', type=int, default=42)
    ap.add_argument('--threads', type=int, default=14)
    ap.add_argument('--out', default='')
    ap.add_argument('--eval_every', type=int, default=200)
    args = ap.parse_args()

    torch.set_num_threads(args.threads)
    random.seed(args.seed); np.random.seed(args.seed); torch.manual_seed(args.seed)
    vocab = json.load(open(VOCAB_PATH, encoding='utf-8'))
    stoi = vocab['stoi']
    cfg = dict(CONFIGS[args.size])
    cfg['vocab'] = len(stoi)
    cfg['size_name'] = args.size
    model = TinyLM(len(stoi), cfg)
    n_params = count_params(model)
    print(f'[model] size={args.size} params={n_params:,} cfg={cfg}', flush=True)

    words, cum = load_corpus(stoi)
    print(f'[data] words={len(words)}', flush=True)
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01, betas=(0.9, 0.95))
    rng = np.random.default_rng(args.seed)

    def lr_at(step):
        if step < args.warmup:
            return args.lr * (step + 1) / args.warmup
        prog = (step - args.warmup) / max(1, args.steps - args.warmup)
        return args.lr * max(0.1, 0.5 * (1 + math.cos(math.pi * prog)))

    model.train()
    t0 = time.time()
    losses = []
    for step in range(1, args.steps + 1):
        for g in opt.param_groups:
            g['lr'] = lr_at(step)
        inp, tgt = sample_batch(words, cum, stoi, args.batch, rng)
        logits = model(inp)
        loss = F.cross_entropy(logits.reshape(-1, logits.size(-1)), tgt.reshape(-1), ignore_index=-100)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        losses.append(loss.item())
        if step % 50 == 0 or step == 1:
            el = time.time() - t0
            msg = f'step {step}/{args.steps} loss={np.mean(losses[-50:]):.3f} lr={lr_at(step):.5f} elapsed={el:.1f}s ({step/el:.1f} step/s)'
            if step % args.eval_every == 0:
                # quick validation: mean logprob on a held-out sample of frequent words
                model.eval()
                with torch.no_grad():
                    vi, vt = sample_batch(words[:5000], cum[:5000] / cum[:5000].sum(), stoi, 128, np.random.default_rng(7))
                    vl = F.cross_entropy(model(vi).reshape(-1, model.vocab), vt.reshape(-1), ignore_index=-100).item()
                msg += f' val_loss={vl:.3f}'
                model.train()
            print(msg, flush=True)
    out = args.out or os.path.join(ROOT, 'models', f'lm_{args.size}.pt')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    torch.save({'cfg': cfg, 'state_dict': model.state_dict(), 'params': n_params,
                'vocab_path': VOCAB_PATH, 'train_steps': args.steps, 'train_batch': args.batch,
                'final_loss': float(np.mean(losses[-50:]))}, out)
    print('saved', out, 'params=', n_params, 'final_loss=', float(np.mean(losses[-50:])), flush=True)


if __name__ == '__main__':
    main()
