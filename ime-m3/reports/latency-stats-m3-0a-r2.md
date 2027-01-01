# Weasel latency trace statistics

Source: logs/trace-m3-0a-r2

## TSF (weasel TSF DLL, in the target application process)

- **cb_phase1_testkeydown**: n=1702 p50=3.40ms p95=12.68ms p99=14.30ms max=44.99ms mean=4.23ms
- **cb_phase2_keydown**: n=1672 p50=0.00ms p95=0.00ms p99=0.00ms max=0.00ms mean=0.00ms
- **cb_phase3_testkeyup**: n=1702 p50=2.50ms p95=5.41ms p99=17.05ms max=30.71ms mean=2.86ms
- **cb_phase4_keyup**: n/a
- **ipc_keydown_eaten**: n=1672 p50=1.45ms p95=2.75ms p99=4.02ms max=8.19ms mean=1.59ms
- **ipc_keyup**: n=1732 p50=0.30ms p95=0.46ms p99=0.52ms max=1.05ms mean=0.31ms
- **ensure_echo**: n=3404 p50=0.04ms p95=0.08ms p99=0.12ms max=0.44ms mean=0.05ms
- **update_composition_request**: n=3404 p50=1.80ms p95=6.57ms p99=13.23ms max=37.29ms mean=2.45ms
- **do_edit_session**: n=3404 p50=1.51ms p95=3.83ms p99=8.78ms max=29.26ms mean=1.76ms
- **compose_e2e_cb**: n=1572 p50=3.38ms p95=12.86ms p99=14.33ms max=44.99ms mean=4.26ms
- **commit_e2e_cb**: n=100 p50=4.57ms p95=6.18ms p99=6.52ms max=7.00ms mean=4.64ms

## Server (WeaselServer.exe)

- **wait_key_events**: n=3405 p50=0.00ms p95=0.00ms p99=0.00ms max=0.00ms mean=0.00ms
- **req_key_events**: n=3405 p50=0.42ms p95=2.39ms p99=3.34ms max=5.69ms mean=0.93ms
- **wait_non_key**: n=13407 p50=0.00ms p95=0.00ms p99=0.00ms max=0.05ms mean=0.00ms
- **req_non_key**: n=13407 p50=0.01ms p95=0.07ms p99=0.48ms max=154.63ms mean=0.05ms
- **rime_process_key**: n=3405 p50=0.04ms p95=1.15ms p99=2.09ms max=4.07ms mean=0.40ms
- **respond_build_send**: n=3405 p50=0.24ms p95=1.19ms p99=1.34ms max=2.75ms mean=0.40ms
- **update_ui**: n=3405 p50=0.04ms p95=0.07ms p99=0.10ms max=0.66ms mean=0.04ms

### srv_req by IPC message (32772 = PROCESS_KEY_EVENT)

- 32769: n=3406 p50=0.01ms p95=0.03ms p99=0.04ms max=0.11ms mean=0.02ms
- 32770: n=1 p50=154.63ms p95=154.63ms p99=154.63ms max=154.63ms mean=154.63ms
- 32771: n=1 p50=2.49ms p95=2.49ms p99=2.49ms max=2.49ms mean=2.49ms
- 32772: n=3405 p50=0.42ms p95=2.39ms p99=3.34ms max=5.69ms mean=0.93ms
- 32774: n=1 p50=0.19ms p95=0.19ms p99=0.19ms max=0.19ms mean=0.19ms
- 32776: n=9997 p50=0.02ms p95=0.24ms p99=0.51ms max=0.97ms mean=0.04ms
- 32780: n=1 p50=0.04ms p95=0.04ms p99=0.04ms max=0.04ms mean=0.04ms
