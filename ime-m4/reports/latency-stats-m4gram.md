# Weasel latency trace statistics

Source: logs/trace-m4gram

## TSF (weasel TSF DLL, in the target application process)

- **cb_phase1_testkeydown**: n=1702 p50=3.46ms p95=14.06ms p99=17.06ms max=43.32ms mean=4.56ms
- **cb_phase2_keydown**: n=1672 p50=0.00ms p95=0.00ms p99=0.00ms max=0.00ms mean=0.00ms
- **cb_phase3_testkeyup**: n=1702 p50=4.20ms p95=6.38ms p99=14.23ms max=24.02ms mean=3.97ms
- **cb_phase4_keyup**: n/a
- **ipc_keydown_eaten**: n=1672 p50=1.39ms p95=3.54ms p99=4.61ms max=5.57ms mean=1.58ms
- **ipc_keyup**: n=1732 p50=0.23ms p95=0.39ms p99=0.49ms max=0.62ms mean=0.25ms
- **ensure_echo**: n=3404 p50=0.04ms p95=0.10ms p99=0.14ms max=0.34ms mean=0.05ms
- **update_composition_request**: n=3404 p50=2.04ms p95=7.99ms p99=14.95ms max=37.24ms mean=3.20ms
- **do_edit_session**: n=3404 p50=1.77ms p95=5.38ms p99=7.93ms max=28.22ms mean=2.40ms
- **compose_e2e_cb**: n=1572 p50=3.40ms p95=14.26ms p99=17.07ms max=43.32ms mean=4.56ms
- **commit_e2e_cb**: n=100 p50=5.33ms p95=7.04ms p99=9.45ms max=9.83ms mean=5.53ms

## Server (WeaselServer.exe)

- **wait_key_events**: n=3405 p50=0.00ms p95=0.00ms p99=0.00ms max=0.01ms mean=0.00ms
- **req_key_events**: n=3405 p50=0.36ms p95=2.75ms p99=4.17ms max=5.63ms mean=0.91ms
- **wait_non_key**: n=13407 p50=0.00ms p95=0.00ms p99=0.00ms max=0.15ms mean=0.00ms
- **req_non_key**: n=13407 p50=0.02ms p95=0.12ms p99=0.41ms max=187.83ms mean=0.05ms
- **rime_process_key**: n=3405 p50=0.05ms p95=1.80ms p99=3.23ms max=4.44ms mean=0.46ms
- **respond_build_send**: n=3405 p50=0.18ms p95=0.78ms p99=1.01ms max=1.47ms mean=0.33ms
- **update_ui**: n=3405 p50=0.03ms p95=0.05ms p99=0.10ms max=0.30ms mean=0.03ms

### srv_req by IPC message (32772 = PROCESS_KEY_EVENT)

- 32769: n=3406 p50=0.01ms p95=0.03ms p99=0.05ms max=0.21ms mean=0.02ms
- 32770: n=1 p50=187.83ms p95=187.83ms p99=187.83ms max=187.83ms mean=187.83ms
- 32771: n=1 p50=5.86ms p95=5.86ms p99=5.86ms max=5.86ms mean=5.86ms
- 32772: n=3405 p50=0.36ms p95=2.75ms p99=4.17ms max=5.63ms mean=0.91ms
- 32774: n=1 p50=0.11ms p95=0.11ms p99=0.11ms max=0.11ms mean=0.11ms
- 32776: n=9997 p50=0.02ms p95=0.23ms p99=0.44ms max=0.90ms mean=0.04ms
- 32780: n=1 p50=0.08ms p95=0.08ms p99=0.08ms max=0.08ms mean=0.08ms
