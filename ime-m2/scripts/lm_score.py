# -*- coding: utf-8 -*-
"""Load a trained TinyLM checkpoint and score candidate strings (char log-prob)."""
import json, os
import torch
import torch.nn.functional as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from train_lm import TinyLM  # noqa: E402


class LMScorer:
    def __init__(self, ckpt_path, threads=8):
        torch.set_num_threads(threads)
        ck = torch.load(ckpt_path, map_location='cpu', weights_only=False)
        self.cfg = ck['cfg']
        vocab = json.load(open(ck.get('vocab_path', os.path.join(ROOT, 'data', 'lm_vocab.json')), encoding='utf-8'))
        self.itos = vocab['itos']
        self.stoi = vocab['stoi']
        self.bos = self.stoi['<bos>']
        self.eos = self.stoi['<eos>']
        self.unk = self.stoi['<unk>']
        self.pad = self.stoi['<pad>']
        self.model = TinyLM(len(self.itos), self.cfg)
        self.model.load_state_dict(ck['state_dict'])
        self.model.eval()

    @torch.no_grad()
    def score_texts(self, texts):
        """Return list of (total_logprob, n_tokens) for each text."""
        seqs = []
        for t in texts:
            ids = [self.bos] + [self.stoi.get(ch, self.unk) for ch in t] + [self.eos]
            seqs.append(ids)
        maxlen = max(len(s) for s in seqs)
        x = torch.full((len(seqs), maxlen), self.pad, dtype=torch.long)
        for i, s in enumerate(seqs):
            x[i, :len(s)] = torch.tensor(s, dtype=torch.long)
        logits = self.model(x[:, :-1])  # (B, T-1, V)
        logp = F.log_softmax(logits, dim=-1)
        tgt = x[:, 1:]
        mask = tgt != self.pad
        tok_lp = logp.gather(-1, tgt.unsqueeze(-1)).squeeze(-1)
        tok_lp = tok_lp * mask
        total = tok_lp.sum(dim=1)
        ntok = mask.sum(dim=1)
        return list(zip(total.tolist(), ntok.tolist()))
