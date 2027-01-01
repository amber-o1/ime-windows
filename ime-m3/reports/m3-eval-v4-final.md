# M3 eval (v4-final)

| clean rime | baseline 23/29 | dev 55/67 | test 74/96 | **dev+test 129/163 (0.7914)** |
| M2 patch | baseline 25/29 | dev 58/67 | test 76/96 | **dev+test 134/163 (0.8221)** |
| M3 patch | baseline 28/29 | dev 58/67 | test 82/96 | **dev+test 140/163 (0.8589)** |

- fixed vs M2 (9): abbr-01, abbr-02, abbr2-02, abbr2-09, mixed-02, mixed2-03, typo2-04, typo2-12, typo2-13
- regressed vs M2 (0): none
- probe top1 changed: 15; probe top5-only changed: 2 (of 100)
  - PROBE TOP1 `docker` (p_docker): `['docker', 'Docker Hub', 'Dockerfile']` -> `['DOCKER', 'docker', 'Docker Hub']`
  - PROBE TOP1 `windows` (p_windows): `['Windows', 'Windows 11', 'Windows 10']` -> `['WINDOWS', 'Windows', 'Windows 11']`
  - PROBE TOP1 `linux` (p_linux): `['Linux', 'LINUX DO', '里奴性']` -> `['LINUX', 'Linux', 'LINUX DO']`
  - PROBE TOP1 `python` (p_python): `['python', 'pythonic', '朋友通红']` -> `['PYTHON', 'python', 'pythonic']`
  - PROBE TOP1 `excel` (p_excel): `['excel', 'excellent', 'excellence']` -> `['EXCEL', 'excel', 'excellent']`
  - PROBE TOP1 `sh` (p_sh_input): `['是', '说', '上']` -> `['上海', '是', '说']`
  - PROBE TOP1 `yx` (p_yx_input): `['一些', '影响', '游戏']` -> `['邮箱', '一些', '影响']`
  - PROBE TOP1 `nh` (p_nh_input): `['女孩', '你会', '你回']` -> `['你好', '女孩', '你会']`
  - PROBE TOP1 `zg` (p_zg_input): `['这个', '整个', '最高']` -> `['中国', '这个', '整个']`
  - PROBE TOP1 `zhonggou` (p_fail_zhonggou): `['中冓', '中', '种']` -> `['中国', '中冓', '中']`
  - PROBE TOP1 `guangzou` (p_fail_guangzou): `['光走', '光', '广']` -> `['广州', '光走', '光']`
  - PROBE TOP1 `shenzhn` (p_fail_shenzhn): `['甚至能', '深着呢', '神之怒']` -> `['深圳', '甚至能', '深着呢']`
  - PROBE TOP1 `wozaidockerlitianjiapeizhi` (p_fail_docker_sent): `['我在东出口而立添加配置', '我在动词客人里添加配置', '我在动此刻人力添加配置']` -> `['我在DOCKER里添加配置', '我在', '我再']`
  - PROBE TOP1 `kubernetesjiqunbushu` (p_fail_k8s_sent): `['苦巴尔瑙尔特殊集群部署', '哭吧二女儿特殊集群部署', '哭吧']` -> `['Kubernetes集群部署', 'Kubernetes']`
  - PROBE TOP1 `xiuan` (p_word_xiuan): `['修按', '修', '秀']` -> `['喜欢', '修按', '修']`
  - probe top5 `nihap` (p_nihap): ['你好', '你会安排', '你好啊平', '你哈皮', '你好啊朋友'] -> ['你好', '你会安排', '你哈皮', '你好啊平', '你好啊朋友']
  - probe top5 `kubernetes` (p_kubernetes): ['Kubernetes', '苦巴尔瑙尔特殊', '哭吧二女儿特殊', '哭吧', '酷吧'] -> ['Kubernetes']
- FIXED `abbr-01` [abbreviation/baseline] `nh` -> top1 `你好`
- FIXED `abbr-02` [abbreviation/baseline] `zg` -> top1 `中国`
- FIXED `abbr2-02` [abbreviation/test] `sh` -> top1 `上海`
- FIXED `abbr2-09` [abbreviation/test] `yx` -> top1 `邮箱`
- FIXED `mixed-02` [mixed/baseline] `kubernetesjiqunbushu` -> top1 `Kubernetes集群部署`
- FIXED `mixed2-03` [mixed/test] `wozaidockerlitianjiapeizhi` -> top1 `我在DOCKER里添加配置`
- FIXED `typo2-04` [pinyin_typo/test] `zhonggou` -> top1 `中国`
- FIXED `typo2-12` [pinyin_typo/test] `guangzou` -> top1 `广州`
- FIXED `typo2-13` [pinyin_typo/test] `shenzhn` -> top1 `深圳`
