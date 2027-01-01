# M3 eval (t-patch)

| clean rime | baseline 23/29 | dev 55/67 | test 74/96 | **dev+test 129/163 (0.7914)** |
| M2 patch | baseline 25/29 | dev 58/67 | test 76/96 | **dev+test 134/163 (0.8221)** |
| M3 patch | baseline 25/29 | dev 48/67 | test 69/96 | **dev+test 117/163 (0.7178)** |

- fixed vs M2 (4): abbr-01, abbr-02, abbr2-02, abbr2-09
- regressed vs M2 (21): abbr-03, abbr2-01, abbr2-03, abbr2-04, abbr2-05, abbr2-06, abbr2-07, abbr2-08, abbr2-10, abbr2-11, abbr2-12, abbr2-13, abbr2-14, abbr2-15, abbr2-16, abbr2-17, typo-03, typo2-03, typo2-06, typo2-07, typo2-11
- probe top1 changed: 8; probe top5-only changed: 5 (of 100)
  - PROBE TOP1 `sh` (p_sh_input): `['是', '说', '上']` -> `['上海', '是', '说']`
  - PROBE TOP1 `yx` (p_yx_input): `['一些', '影响', '游戏']` -> `['邮箱']`
  - PROBE TOP1 `nh` (p_nh_input): `['女孩', '你会', '你回']` -> `['你好']`
  - PROBE TOP1 `zg` (p_zg_input): `['这个', '整个', '最高']` -> `['中国']`
  - PROBE TOP1 `znogguo` (p_fail_znogguo): `['总过', '纵谷', '总']` -> `[]`
  - PROBE TOP1 `shenzhn` (p_fail_shenzhn): `['甚至能', '深着呢', '神之怒']` -> `['神', '深', '身']`
  - PROBE TOP1 `wozaidockerlitianjiapeizhi` (p_fail_docker_sent): `['我在东出口而立添加配置', '我在动词客人里添加配置', '我在动此刻人力添加配置']` -> `['我在', '我再', '握在']`
  - PROBE TOP1 `kubernetesjiqunbushu` (p_fail_k8s_sent): `['苦巴尔瑙尔特殊集群部署', '哭吧二女儿特殊集群部署', '哭吧']` -> `['苦', '哭', '酷']`
  - probe top5 `nihap` (p_nihap): ['你好', '你会安排', '你好啊平', '你哈皮', '你好啊朋友'] -> ['你好', '你哈皮', '你', '尼', '泥']
  - probe top5 `docker` (p_docker): ['docker', 'Docker Hub', 'Dockerfile', '动词客人', '动抽空儿'] -> ['docker', 'Docker Hub', 'Dockerfile']
  - probe top5 `kubernetes` (p_kubernetes): ['Kubernetes', '苦巴尔瑙尔特殊', '哭吧二女儿特殊', '哭吧', '酷吧'] -> ['Kubernetes', '苦', '哭', '酷', '库']
  - probe top5 `python` (p_python): ['python', 'pythonic', '朋友通红', '跑一趟红', '平樱桃红'] -> ['python', 'pythonic']
  - probe top5 `excel` (p_excel): ['excel', 'excellent', 'excellence', '恶心策略', '嗯新策略'] -> ['excel', 'excellent', 'excellence', '饿', '呃']
- FIXED `abbr-01` [abbreviation/baseline] `nh` -> top1 `你好`
- FIXED `abbr-02` [abbreviation/baseline] `zg` -> top1 `中国`
- FIXED `abbr2-02` [abbreviation/test] `sh` -> top1 `上海`
- FIXED `abbr2-09` [abbreviation/test] `yx` -> top1 `邮箱`
- REGRESSED `abbr-03` [abbreviation/baseline] `wm` expected `我们` got `wma`
- REGRESSED `abbr2-01` [abbreviation/test] `bj` expected `北京` got `B级`
- REGRESSED `abbr2-03` [abbreviation/dev] `gz` expected `广州` got `Gzip`
- REGRESSED `abbr2-04` [abbreviation/dev] `sz` expected `深圳` got `sz`
- REGRESSED `abbr2-05` [abbreviation/dev] `xz` expected `现在` got `X战警`
- REGRESSED `abbr2-06` [abbreviation/dev] `jt` expected `今天` got `JTAG`
- REGRESSED `abbr2-07` [abbreviation/dev] `mt` expected `明天` got `M-Team`
- REGRESSED `abbr2-08` [abbreviation/test] `wj` expected `文件` got `wj`
- REGRESSED `abbr2-10` [abbreviation/dev] `dn` expected `电脑` got `DNSPod`
- REGRESSED `abbr2-11` [abbreviation/test] `shj` expected `手机` got `shj`
- REGRESSED `abbr2-12` [abbreviation/test] `gs` expected `公司` got `g11n`
- REGRESSED `abbr2-13` [abbreviation/test] `gj` expected `国家` got `gj`
- REGRESSED `abbr2-14` [abbreviation/dev] `rm` expected `人民` got `rm`
- REGRESSED `abbr2-15` [abbreviation/test] `zf` expected `政府` got `zf`
- REGRESSED `abbr2-16` [abbreviation/test] `dx` expected `大学` got `D型`
- REGRESSED `abbr2-17` [abbreviation/dev] `xx` expected `学习` got `xx`
- REGRESSED `typo-03` [pinyin_typo/baseline] `shrufa` expected `输入法` got `shrufa`
- REGRESSED `typo2-03` [pinyin_typo/dev] `zhngguo` expected `中国` got `zhngguo`
- REGRESSED `typo2-06` [pinyin_typo/test] `nihoa` expected `你好` got `你`
- REGRESSED `typo2-07` [pinyin_typo/dev] `shurfa` expected `输入法` got `书`
- REGRESSED `typo2-11` [pinyin_typo/test] `shanghia` expected `上海` got `上`
