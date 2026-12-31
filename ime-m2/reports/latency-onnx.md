# ONNX CPU latency benchmark (onnxruntime)

- host: {'cpu': 'Intel64 Family 6 Model 183 Stepping 1, GenuineIntel', 'python': '3.13.14', 'ort': '1.32.0', 'threads_config': [1, 8]}

| model | scenario | p50 ms | p95 ms | p99 ms | max ms |
|---|---|---|---|---|---|
| lm_31m.onnx | 1t/B5xL4 | 21.34 | 28.34 | 30.48 | 30.48 |
| lm_31m.onnx | 1t/B10xL4 | 28.69 | 43.86 | 51.10 | 51.10 |
| lm_31m.onnx | 1t/B10xL8 | 52.26 | 71.88 | 76.41 | 76.41 |
| lm_31m.onnx | 1t/B10xL16 | 102.23 | 123.14 | 138.45 | 138.45 |
| lm_31m.onnx | 1t/B20xL16 | 203.01 | 242.59 | 277.31 | 277.31 |
| lm_31m.onnx | 1t/B1xL8 | 12.08 | 18.80 | 19.66 | 19.66 |
| lm_31m.onnx | 8t/B5xL4 | 7.40 | 13.47 | 21.36 | 21.36 |
| lm_31m.onnx | 8t/B10xL4 | 11.71 | 15.90 | 19.93 | 19.93 |
| lm_31m.onnx | 8t/B10xL8 | 18.35 | 21.27 | 22.14 | 22.14 |
| lm_31m.onnx | 8t/B10xL16 | 32.71 | 36.45 | 36.66 | 36.66 |
| lm_31m.onnx | 8t/B20xL16 | 60.58 | 68.22 | 82.46 | 82.46 |
| lm_31m.onnx | 8t/B1xL8 | 4.99 | 6.02 | 6.28 | 6.28 |
| lm_31m_int8.onnx | 1t/B5xL4 | 9.22 | 11.69 | 14.36 | 14.36 |
| lm_31m_int8.onnx | 1t/B10xL4 | 14.01 | 17.98 | 23.98 | 23.98 |
| lm_31m_int8.onnx | 1t/B10xL8 | 27.79 | 52.16 | 64.16 | 64.16 |
| lm_31m_int8.onnx | 1t/B10xL16 | 44.65 | 68.29 | 80.20 | 80.20 |
| lm_31m_int8.onnx | 1t/B20xL16 | 94.01 | 126.03 | 150.75 | 150.75 |
| lm_31m_int8.onnx | 1t/B1xL8 | 7.05 | 11.44 | 13.80 | 13.80 |
| lm_31m_int8.onnx | 8t/B5xL4 | 5.92 | 8.95 | 12.26 | 12.26 |
| lm_31m_int8.onnx | 8t/B10xL4 | 7.27 | 10.06 | 10.85 | 10.85 |
| lm_31m_int8.onnx | 8t/B10xL8 | 14.59 | 16.04 | 16.97 | 16.97 |
| lm_31m_int8.onnx | 8t/B10xL16 | 20.89 | 24.62 | 27.58 | 27.58 |
| lm_31m_int8.onnx | 8t/B20xL16 | 35.19 | 38.68 | 42.21 | 42.21 |
| lm_31m_int8.onnx | 8t/B1xL8 | 3.98 | 5.70 | 5.85 | 5.85 |
| lm_4m.onnx | 1t/B5xL4 | 2.18 | 2.53 | 2.56 | 2.56 |
| lm_4m.onnx | 1t/B10xL4 | 3.78 | 4.81 | 6.38 | 6.38 |
| lm_4m.onnx | 1t/B10xL8 | 6.61 | 10.17 | 14.72 | 14.72 |
| lm_4m.onnx | 1t/B10xL16 | 13.07 | 19.06 | 20.30 | 20.30 |
| lm_4m.onnx | 1t/B20xL16 | 26.79 | 41.26 | 42.79 | 42.79 |
| lm_4m.onnx | 1t/B1xL8 | 1.18 | 1.62 | 1.73 | 1.73 |
| lm_4m.onnx | 8t/B5xL4 | 1.04 | 1.55 | 1.67 | 1.67 |
| lm_4m.onnx | 8t/B10xL4 | 1.74 | 2.38 | 2.58 | 2.58 |
| lm_4m.onnx | 8t/B10xL8 | 3.63 | 4.31 | 4.96 | 4.96 |
| lm_4m.onnx | 8t/B10xL16 | 5.11 | 5.84 | 6.61 | 6.61 |
| lm_4m.onnx | 8t/B20xL16 | 9.49 | 11.29 | 11.37 | 11.37 |
| lm_4m.onnx | 8t/B1xL8 | 0.85 | 1.15 | 1.23 | 1.23 |
| lm_4m_int8.onnx | 1t/B5xL4 | 2.07 | 3.93 | 4.11 | 4.11 |
| lm_4m_int8.onnx | 1t/B10xL4 | 2.90 | 7.29 | 8.42 | 8.42 |
| lm_4m_int8.onnx | 1t/B10xL8 | 6.76 | 13.41 | 19.70 | 19.70 |
| lm_4m_int8.onnx | 1t/B10xL16 | 11.37 | 14.81 | 19.34 | 19.34 |
| lm_4m_int8.onnx | 1t/B20xL16 | 21.06 | 34.26 | 39.30 | 39.30 |
| lm_4m_int8.onnx | 1t/B1xL8 | 1.38 | 2.13 | 4.74 | 4.74 |
| lm_4m_int8.onnx | 8t/B5xL4 | 1.42 | 2.08 | 2.37 | 2.37 |
| lm_4m_int8.onnx | 8t/B10xL4 | 1.93 | 3.05 | 3.47 | 3.47 |
| lm_4m_int8.onnx | 8t/B10xL8 | 3.02 | 4.20 | 4.47 | 4.47 |
| lm_4m_int8.onnx | 8t/B10xL16 | 5.13 | 6.06 | 6.49 | 6.49 |
| lm_4m_int8.onnx | 8t/B20xL16 | 8.54 | 10.03 | 10.16 | 10.16 |
| lm_4m_int8.onnx | 8t/B1xL8 | 1.15 | 1.50 | 1.67 | 1.67 |

Note: forward pass only (softmax/length-norm/ranking overhead is negligible, <0.1 ms).
Baseline M0 key->candidate-update p50 4.33 ms / p95 21.35 ms (i7-13650HX, Weasel+rime trace).
