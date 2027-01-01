# Weasel latency trace statistics

Source: logs/trace-conc-dual

## TSF (weasel TSF DLL, in the target application process)

- **cb_phase1_testkeydown**: n=560 p50=13.45ms p95=27.51ms p99=35.13ms max=82.07ms mean=14.60ms
- **cb_phase2_keydown**: n=560 p50=0.00ms p95=0.00ms p99=0.00ms max=0.00ms mean=0.00ms
- **cb_phase3_testkeyup**: n=560 p50=8.99ms p95=13.48ms p99=21.37ms max=23.91ms mean=8.07ms
- **cb_phase4_keyup**: n/a
- **ipc_keydown_eaten**: n=560 p50=1.63ms p95=2.47ms p99=2.93ms max=5.02ms mean=1.59ms
- **ipc_keyup**: n=560 p50=0.37ms p95=0.77ms p99=1.27ms max=3.18ms mean=0.41ms
- **ensure_echo**: n=1120 p50=0.03ms p95=0.93ms p99=2.09ms max=3.26ms mean=0.17ms
- **update_composition_request**: n=1120 p50=9.53ms p95=21.55ms p99=28.75ms max=74.97ms mean=9.98ms
- **do_edit_session**: n=1120 p50=3.28ms p95=8.69ms p99=12.88ms max=61.88ms mean=3.77ms
- **compose_e2e_cb**: n=480 p50=13.96ms p95=28.38ms p99=35.14ms max=82.07ms mean=15.59ms
- **commit_e2e_cb**: n=80 p50=8.05ms p95=15.10ms p99=17.75ms max=19.80ms mean=8.65ms

## Server (WeaselServer.exe)

- **wait_key_events**: n=1122 p50=0.00ms p95=0.13ms p99=0.49ms max=2.73ms mean=0.03ms
- **req_key_events**: n=1122 p50=0.47ms p95=2.35ms p99=2.62ms max=4.80ms mean=0.96ms
- **wait_non_key**: n=4892 p50=0.00ms p95=1.13ms p99=2.04ms max=4.21ms mean=0.15ms
- **req_non_key**: n=4892 p50=0.39ms p95=1.09ms p99=1.67ms max=140.74ms mean=0.43ms
- **rime_process_key**: n=1122 p50=0.06ms p95=0.94ms p99=1.04ms max=1.85ms mean=0.33ms
- **respond_build_send**: n=1122 p50=0.23ms p95=1.22ms p99=1.31ms max=1.69ms mean=0.45ms
- **update_ui**: n=1122 p50=0.05ms p95=0.34ms p99=0.55ms max=1.25ms mean=0.09ms

### srv_req by IPC message (32772 = PROCESS_KEY_EVENT)

- 32769: n=1124 p50=0.01ms p95=0.02ms p99=0.03ms max=0.05ms mean=0.01ms
- 32770: n=2 p50=4.63ms p95=140.74ms p99=140.74ms max=140.74ms mean=72.69ms
- 32772: n=1122 p50=0.47ms p95=2.35ms p99=2.62ms max=4.80ms mean=0.96ms
- 32774: n=2 p50=0.16ms p95=0.34ms p99=0.34ms max=0.34ms mean=0.25ms
- 32776: n=3763 p50=0.47ms p95=1.19ms p99=1.77ms max=2.89ms mean=0.52ms
- 32780: n=1 p50=0.04ms p95=0.04ms p99=0.04ms max=0.04ms mean=0.04ms
