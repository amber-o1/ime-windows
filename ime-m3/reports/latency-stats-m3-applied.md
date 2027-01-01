# Weasel latency trace statistics

Source: logs/trace-m3-applied

## TSF (weasel TSF DLL, in the target application process)

- **cb_phase1_testkeydown**: n=1702 p50=4.22ms p95=14.38ms p99=15.94ms max=44.56ms mean=5.17ms
- **cb_phase2_keydown**: n=1672 p50=0.00ms p95=0.00ms p99=0.00ms max=0.00ms mean=0.00ms
- **cb_phase3_testkeyup**: n=1702 p50=2.70ms p95=5.22ms p99=11.95ms max=29.45ms mean=2.86ms
- **cb_phase4_keyup**: n/a
- **ipc_keydown_eaten**: n=1672 p50=2.12ms p95=4.99ms p99=6.28ms max=7.47ms mean=2.30ms
- **ipc_keyup**: n=1732 p50=0.38ms p95=0.58ms p99=0.66ms max=0.85ms mean=0.38ms
- **ensure_echo**: n=3404 p50=0.06ms p95=0.13ms p99=0.16ms max=0.22ms mean=0.07ms
- **update_composition_request**: n=3404 p50=1.94ms p95=6.25ms p99=13.17ms max=36.28ms mean=2.51ms
- **do_edit_session**: n=3404 p50=1.64ms p95=3.40ms p99=7.21ms max=28.26ms mean=1.81ms
- **compose_e2e_cb**: n=1572 p50=4.19ms p95=14.51ms p99=15.95ms max=44.56ms mean=5.24ms
- **commit_e2e_cb**: n=100 p50=5.09ms p95=6.82ms p99=7.11ms max=7.52ms mean=5.17ms

## Server (WeaselServer.exe)

- **wait_key_events**: n=3405 p50=0.00ms p95=0.00ms p99=0.00ms max=0.00ms mean=0.00ms
- **req_key_events**: n=3405 p50=0.52ms p95=3.58ms p99=5.72ms max=7.51ms mean=1.31ms
- **wait_non_key**: n=13407 p50=0.00ms p95=0.00ms p99=0.00ms max=0.12ms mean=0.00ms
- **req_non_key**: n=13407 p50=0.02ms p95=0.09ms p99=0.56ms max=314.59ms mean=0.07ms
- **rime_process_key**: n=3405 p50=0.05ms p95=1.96ms p99=3.72ms max=5.73ms mean=0.57ms
- **respond_build_send**: n=3405 p50=0.31ms p95=1.54ms p99=2.13ms max=2.90ms mean=0.58ms
- **update_ui**: n=3405 p50=0.05ms p95=0.09ms p99=0.13ms max=0.51ms mean=0.05ms

### srv_req by IPC message (32772 = PROCESS_KEY_EVENT)

- 32769: n=3406 p50=0.02ms p95=0.03ms p99=0.04ms max=0.12ms mean=0.02ms
- 32770: n=1 p50=314.59ms p95=314.59ms p99=314.59ms max=314.59ms mean=314.59ms
- 32771: n=1 p50=11.26ms p95=11.26ms p99=11.26ms max=11.26ms mean=11.26ms
- 32772: n=3405 p50=0.52ms p95=3.58ms p99=5.72ms max=7.51ms mean=1.31ms
- 32774: n=1 p50=0.14ms p95=0.14ms p99=0.14ms max=0.14ms mean=0.14ms
- 32776: n=9997 p50=0.02ms p95=0.34ms p99=0.59ms max=1.60ms mean=0.05ms
- 32780: n=1 p50=0.04ms p95=0.04ms p99=0.04ms max=0.04ms mean=0.04ms
