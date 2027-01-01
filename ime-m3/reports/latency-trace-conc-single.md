# Weasel latency trace statistics

Source: logs/trace-conc-single

## TSF (weasel TSF DLL, in the target application process)

- **cb_phase1_testkeydown**: n=280 p50=7.15ms p95=14.63ms p99=21.68ms max=41.51ms mean=7.77ms
- **cb_phase2_keydown**: n=280 p50=0.00ms p95=0.00ms p99=0.00ms max=0.00ms mean=0.00ms
- **cb_phase3_testkeyup**: n=280 p50=3.51ms p95=4.58ms p99=5.26ms max=11.37ms mean=3.03ms
- **cb_phase4_keyup**: n/a
- **ipc_keydown_eaten**: n=280 p50=1.59ms p95=2.42ms p99=2.80ms max=5.43ms mean=1.52ms
- **ipc_keyup**: n=280 p50=0.37ms p95=0.44ms p99=0.51ms max=0.61ms mean=0.33ms
- **ensure_echo**: n=560 p50=0.03ms p95=0.05ms p99=0.06ms max=0.07ms mean=0.03ms
- **update_composition_request**: n=560 p50=3.68ms p95=11.65ms p99=14.14ms max=33.84ms mean=4.34ms
- **do_edit_session**: n=560 p50=1.17ms p95=4.90ms p99=7.36ms max=26.69ms mean=1.60ms
- **compose_e2e_cb**: n=240 p50=7.35ms p95=15.53ms p99=23.80ms max=41.51ms mean=8.41ms
- **commit_e2e_cb**: n=40 p50=3.54ms p95=7.81ms p99=8.84ms max=8.84ms mean=3.97ms

## Server (WeaselServer.exe)

- **wait_key_events**: n=561 p50=0.00ms p95=0.00ms p99=0.00ms max=0.00ms mean=0.00ms
- **req_key_events**: n=561 p50=0.40ms p95=2.31ms p99=2.48ms max=2.85ms mean=0.91ms
- **wait_non_key**: n=2459 p50=0.00ms p95=0.00ms p99=0.00ms max=0.01ms mean=0.00ms
- **req_non_key**: n=2459 p50=0.24ms p95=0.52ms p99=0.70ms max=143.67ms mean=0.28ms
- **rime_process_key**: n=561 p50=0.05ms p95=0.93ms p99=1.04ms max=1.52ms mean=0.33ms
- **respond_build_send**: n=561 p50=0.23ms p95=1.22ms p99=1.30ms max=1.72ms mean=0.45ms
- **update_ui**: n=561 p50=0.04ms p95=0.11ms p99=0.23ms max=0.44ms mean=0.05ms

### srv_req by IPC message (32772 = PROCESS_KEY_EVENT)

- 32769: n=562 p50=0.01ms p95=0.02ms p99=0.03ms max=0.05ms mean=0.01ms
- 32770: n=1 p50=143.67ms p95=143.67ms p99=143.67ms max=143.67ms mean=143.67ms
- 32772: n=561 p50=0.40ms p95=2.31ms p99=2.48ms max=2.85ms mean=0.91ms
- 32774: n=1 p50=0.15ms p95=0.15ms p99=0.15ms max=0.15ms mean=0.15ms
- 32776: n=1895 p50=0.30ms p95=0.54ms p99=0.73ms max=1.41ms mean=0.28ms
