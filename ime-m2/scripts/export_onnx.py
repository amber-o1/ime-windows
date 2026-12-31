# -*- coding: utf-8 -*-
"""Export trained TinyLM checkpoints to ONNX (fp32) and dynamic int8 quantized variants.

Usage: python export_onnx.py --ckpt models/lm_4m.pt [--out models/lm_4m.onnx]
Verifies logits parity between PyTorch and ONNXRuntime on a sample batch.
"""
import argparse, json, os, sys, time
import numpy as np
import torch
import onnx
import onnxruntime as ort

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from train_lm import TinyLM


class Wrap(torch.nn.Module):
    def __init__(self, model):
        super().__init__()
        self.m = model

    def forward(self, ids):
        return self.m(ids)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ckpt', required=True)
    ap.add_argument('--out', default='')
    ap.add_argument('--no-quant', action='store_true')
    args = ap.parse_args()
    ck = torch.load(args.ckpt, map_location='cpu', weights_only=False)
    model = TinyLM(ck['cfg']['vocab'] if 'vocab' in ck['cfg'] else len(json.load(open(os.path.join(ROOT, 'data', 'lm_vocab.json'), encoding='utf-8'))['itos']), ck['cfg'])
    model.load_state_dict(ck['state_dict'])
    model.eval()
    out = args.out or os.path.splitext(args.ckpt)[0] + '.onnx'
    dummy = torch.randint(4, 100, (2, 8), dtype=torch.long)
    torch.onnx.export(Wrap(model), (dummy,), out, input_names=['ids'], output_names=['logits'],
                      dynamic_axes={'ids': {0: 'batch', 1: 'seq'}, 'logits': {0: 'batch', 1: 'seq'}},
                      opset_version=17, do_constant_folding=True)
    onnx.checker.check_model(onnx.load(out))
    print('exported', out, os.path.getsize(out), 'bytes')

    # parity check
    with torch.no_grad():
        t_out = model(dummy).numpy()
    sess = ort.InferenceSession(out, providers=['CPUExecutionProvider'])
    o_out = sess.run(None, {'ids': dummy.numpy()})[0]
    print('parity max_abs_diff=', float(np.abs(t_out - o_out).max()))

    if not args.no_quant:
        from onnxruntime.quantization import quantize_dynamic, QuantType
        qout = out.replace('.onnx', '_int8.onnx')
        quantize_dynamic(out, qout, weight_type=QuantType.QInt8)
        qsess = ort.InferenceSession(qout, providers=['CPUExecutionProvider'])
        q_out = qsess.run(None, {'ids': dummy.numpy()})[0]
        print('quantized', qout, os.path.getsize(qout), 'bytes', 'max_abs_diff_vs_fp32=',
              float(np.abs(o_out - q_out).max()))


if __name__ == '__main__':
    main()
