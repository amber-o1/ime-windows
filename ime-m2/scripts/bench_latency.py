# -*- coding: utf-8 -*-
"""CPU latency benchmark for exported ONNX rerankers (onnxruntime).

For each model file (fp32 / int8) and each (batch, seq_len) scenario, run a warmup
then timed forward passes and report p50/p95/p99/max in milliseconds.

Scenarios:
  B5xL4, B10xL4, B10xL8, B10xL16, B20xL16, B1xL8
Threads: 1 (single-thread worst case) and 8 (typical desktop).
Output: reports/latency-onnx.json / .md
"""
import argparse, json, os, platform, time
import numpy as np
import onnxruntime as ort

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCENARIOS = [(5, 4), (10, 4), (10, 8), (10, 16), (20, 16), (1, 8)]


def pct(v, p):
    v = sorted(v)
    return v[min(len(v) - 1, int(len(v) * p))]


def bench(path, threads, batch, seq, trials=120, warmup=25, seed=0):
    so = ort.SessionOptions()
    so.intra_op_num_threads = threads
    so.inter_op_num_threads = 1
    so.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    sess = ort.InferenceSession(path, sess_options=so, providers=['CPUExecutionProvider'])
    rng = np.random.default_rng(seed)
    ids = rng.integers(4, 1000, size=(batch, seq)).astype(np.int64)
    feed = {'ids': ids}
    for _ in range(warmup):
        sess.run(None, feed)
    lat = []
    for _ in range(trials):
        t0 = time.perf_counter()
        sess.run(None, feed)
        lat.append((time.perf_counter() - t0) * 1000.0)
    return {
        'p50': round(pct(lat, 0.50), 3), 'p95': round(pct(lat, 0.95), 3),
        'p99': round(pct(lat, 0.99), 3), 'max': round(max(lat), 3),
        'mean': round(float(np.mean(lat)), 3), 'n': trials,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--onnx', nargs='*', default=[])
    ap.add_argument('--out', default=os.path.join(ROOT, 'reports', 'latency-onnx.json'))
    ap.add_argument('--md', default=os.path.join(ROOT, 'reports', 'latency-onnx.md'))
    ap.add_argument('--trials', type=int, default=120)
    args = ap.parse_args()
    files = args.onnx or [p for p in sorted(
        [os.path.join(ROOT, 'models', f) for f in os.listdir(os.path.join(ROOT, 'models')) if f.endswith('.onnx')]
        if os.path.isdir(os.path.join(ROOT, 'models')) else [])]
    results = {'host': {'cpu': platform.processor() or platform.machine(), 'python': platform.python_version(),
                        'ort': ort.__version__, 'threads_config': [1, 8]},
               'models': {}}
    for f in files:
        if not os.path.exists(f):
            print('missing', f); continue
        name = os.path.basename(f)
        results['models'][name] = {'size_bytes': os.path.getsize(f), 'scenarios': {}}
        for th in (1, 8):
            for batch, seq in SCENARIOS:
                key = f'{th}t/B{batch}xL{seq}'
                r = bench(f, th, batch, seq, trials=args.trials)
                results['models'][name]['scenarios'][key] = r
                print(f'{name:24s} {key:14s} p50={r["p50"]:7.3f} p95={r["p95"]:7.3f} p99={r["p99"]:7.3f} ms', flush=True)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    json.dump(results, open(args.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    lines = ['# ONNX CPU latency benchmark (onnxruntime)', '',
             f'- host: {results["host"]}', '',
             '| model | scenario | p50 ms | p95 ms | p99 ms | max ms |', '|---|---|---|---|---|---|']
    for name, md in results['models'].items():
        for key, r in md['scenarios'].items():
            lines.append(f"| {name} | {key} | {r['p50']:.2f} | {r['p95']:.2f} | {r['p99']:.2f} | {r['max']:.2f} |")
    lines += ['', 'Note: forward pass only (softmax/length-norm/ranking overhead is negligible, <0.1 ms).',
              'Baseline M0 key->candidate-update p50 4.33 ms / p95 21.35 ms (i7-13650HX, Weasel+rime trace).', '']
    os.makedirs(os.path.dirname(args.md), exist_ok=True)
    open(args.md, 'w', encoding='utf-8').write('\n'.join(lines))
    print('wrote', args.out, args.md)


if __name__ == '__main__':
    main()
