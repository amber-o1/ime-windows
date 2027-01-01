# Weasel latency trace statistics

Source: logs/trace-m3-0a

## TSF (weasel TSF DLL, in the target application process)

- **cb_phase1_testkeydown**: n=1702 p50=3.41ms p95=12.50ms p99=14.57ms max=44.45ms mean=4.28ms
- **cb_phase2_keydown**: n=1672 p50=0.00ms p95=0.00ms p99=0.00ms max=0.00ms mean=0.00ms
- **cb_phase3_testkeyup**: n=1702 p50=2.49ms p95=4.63ms p99=8.28ms max=26.18ms mean=2.64ms
- **cb_phase4_keyup**: n/a
- **ipc_keydown_eaten**: n=1672 p50=1.44ms p95=3.00ms p99=4.54ms max=8.02ms mean=1.65ms
- **ipc_keyup**: n=1732 p50=0.29ms p95=0.46ms p99=0.52ms max=0.66ms mean=0.31ms
- **ensure_echo**: n=3404 p50=0.04ms p95=0.08ms p99=0.12ms max=0.24ms mean=0.05ms
- **update_composition_request**: n=3404 p50=1.81ms p95=5.86ms p99=11.84ms max=39.05ms mean=2.34ms
- **do_edit_session**: n=3404 p50=1.51ms p95=3.16ms p99=6.50ms max=29.72ms mean=1.66ms
- **compose_e2e_cb**: n=1572 p50=3.38ms p95=12.61ms p99=14.66ms max=44.45ms mean=4.32ms
- **commit_e2e_cb**: n=100 p50=4.59ms p95=6.15ms p99=6.52ms max=6.98ms mean=4.59ms

## Server (WeaselServer.exe)

- **wait_key_events**: n=3405 p50=0.00ms p95=0.00ms p99=0.00ms max=0.00ms mean=0.00ms
- **req_key_events**: n=3405 p50=0.42ms p95=2.51ms p99=4.01ms max=8.03ms mean=0.96ms
- **wait_non_key**: n=13407 p50=0.00ms p95=0.00ms p99=0.00ms max=0.03ms mean=0.00ms
- **req_non_key**: n=13407 p50=0.01ms p95=0.08ms p99=0.47ms max=208.03ms mean=0.05ms
- **rime_process_key**: n=3405 p50=0.04ms p95=1.24ms p99=2.81ms max=7.05ms mean=0.43ms
- **respond_build_send**: n=3405 p50=0.24ms p95=1.21ms p99=1.35ms max=1.66ms mean=0.40ms
- **update_ui**: n=3405 p50=0.04ms p95=0.07ms p99=0.10ms max=0.20ms mean=0.04ms

### srv_req by IPC message (32772 = PROCESS_KEY_EVENT)

- 32769: n=3406 p50=0.01ms p95=0.03ms p99=0.04ms max=0.10ms mean=0.02ms
- 32770: n=1 p50=208.03ms p95=208.03ms p99=208.03ms max=208.03ms mean=208.03ms
- 32771: n=1 p50=3.01ms p95=3.01ms p99=3.01ms max=3.01ms mean=3.01ms
- 32772: n=3405 p50=0.42ms p95=2.51ms p99=4.01ms max=8.03ms mean=0.96ms
- 32774: n=1 p50=0.13ms p95=0.13ms p99=0.13ms max=0.13ms mean=0.13ms
- 32776: n=9997 p50=0.02ms p95=0.24ms p99=0.50ms max=0.90ms mean=0.04ms
- 32780: n=1 p50=0.06ms p95=0.06ms p99=0.06ms max=0.06ms mean=0.06ms
