# M3 eval (v5-final)

| clean rime | baseline 23/29 | dev 55/67 | test 74/96 | **dev+test 129/163 (0.7914)** |
| M2 patch | baseline 25/29 | dev 58/67 | test 76/96 | **dev+test 134/163 (0.8221)** |
| M3 patch | baseline 28/29 | dev 58/67 | test 82/96 | **dev+test 140/163 (0.8589)** |

- fixed vs M2 (9): abbr-01, abbr-02, abbr2-02, abbr2-09, mixed-02, mixed2-03, typo2-04, typo2-12, typo2-13
- regressed vs M2 (0): none
- probe top1 changed: 29; probe top5-only changed: 9 (of 132)
  - PROBE TOP1 `docker` (p_docker): `['docker', 'Docker Hub', 'Dockerfile']` -> `['DOCKER', 'docker', 'Docker Hub']`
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
  - PROBE TOP1 `api` (p_tok_api): `['APIs', 'A片', 'A屏']` -> `['API', 'APIs', 'A片']`
  - PROBE TOP1 `sdk` (p_tok_sdk): `['速度快', '斯达康', '上党课']` -> `['SDK', 'SD卡']`
  - PROBE TOP1 `http` (p_tok_http): `['合同谈判', 'HTTP', 'Hypertext Transfer Protocol']` -> `['HTTP', 'Hypertext Transfer Protocol', 'HTTPS']`
  - PROBE TOP1 `json` (p_tok_json): `['接送', '寄送', '惊悚']` -> `['JSON']`
  - PROBE TOP1 `yaml` (p_tok_yaml): `['轧马路', '衙门里', '亚米拉']` -> `['YAML', "YAML Ain't Markup Language"]`
  - PROBE TOP1 `sql` (p_tok_sql): `['失去了', '说起来', '生气了']` -> `['SQL', 'SQLite', 'SQL Server']`
  - PROBE TOP1 `url` (p_tok_url): `['URLs']` -> `['URL', 'URLs']`
  - PROBE TOP1 `dns` (p_tok_dns): `['对你说', '到那时', '丹尼斯']` -> `['DNS', 'DNSPod', 'Dnsmasq']`
  - PROBE TOP1 `tcp` (p_tok_tcp): `['陶瓷片', '陶瓷品', '铜产品']` -> `['TCP', 'TCP/IP']`
  - PROBE TOP1 `udp` (p_tok_udp): `[]` -> `['UDP']`
  - PROBE TOP1 `ssh` (p_tok_ssh): `['事实', '实施', '上述']` -> `['SSH', 'ssh', 'SSH File Transfer Protocol']`
  - PROBE TOP1 `gpu` (p_tok_gpu): `['古朴', '光谱', '公仆']` -> `['GPU', 'G谱号']`
  - PROBE TOP1 `cpu` (p_tok_cpu): `['菜谱', '淳朴', '纯朴']` -> `['CPU', 'C谱号']`
  - PROBE TOP1 `pdf` (p_tok_pdf): `['配电房', '破地方', '泡打粉']` -> `['PDF', 'PDFs', 'PDF Expert']`
  - PROBE TOP1 `ip` (p_tok_ip): `['iPad', 'IPFS', 'InterPlanetary File System']` -> `['IP', 'iPad', 'IPFS']`
  - PROBE TOP1 `app` (p_tok_app): `['挨批评', '阿佩普', '按品牌']` -> `['APP', 'app', 'apps']`
  - PROBE TOP1 `vim` (p_tok_vim): `['VimL', 'VimR', 'Vimium']` -> `['Vim', 'VimL', 'VimR']`
  - PROBE TOP1 `bash` (p_tok_bash): `['把手', '八十', '巴蜀']` -> `['Bash', 'bash', '88VIP']`
  - probe top5 `nihap` (p_nihap): ['你好', '你会安排', '你好啊平', '你哈皮', '你好啊朋友'] -> ['你好', '你会安排', '你哈皮', '你好啊平', '你好啊朋友']
  - probe top5 `kubernetes` (p_kubernetes): ['Kubernetes', '苦巴尔瑙尔特殊', '哭吧二女儿特殊', '哭吧', '酷吧'] -> ['Kubernetes']
  - probe top5 `vscode` (p_vscode): ['VS Code', 'Visual Studio Code'] -> ['VS Code', 'Visual Studio Code', 'Vim顺从地', 'Vim是从的', 'Vim']
  - probe top5 `https` (p_tok_https): ['HTTPS', 'Hypertext Transfer Protocol Secure', '合同图片数', '合同谈判是', '活脱脱拍摄'] -> ['HTTPS', 'Hypertext Transfer Protocol Secure']
  - probe top5 `nginx` (p_tok_nginx): ['Nginx', '能够', '那个', '哪个', '能给'] -> ['Nginx', '能够IP那些', '能够', '那个', '哪个']
  - probe top5 `ubuntu` (p_tok_ubuntu): ['Ubuntu'] -> ['Ubuntu', 'UDP不能吐', 'UDP', 'URL']
  - probe top5 `markdown` (p_tok_markdown): ['markdown', '骂人空洞为您', '吗人口动物脑', '骂人看动物脑', '骂人'] -> ['markdown', '骂人空洞为您', '吗人口动物脑', '骂人蝌蚪文你', '骂人']
  - probe top5 `dockerfile` (p_tok_dockerfile): ['Dockerfile', '动冲口而发', '东出口而非', '动词卡尔夫', '东出口'] -> ['Dockerfile', '动冲口而发IP了', 'DOCKER放IP了', '东出口而非IP了', 'DOCKER']
  - probe top5 `vscode` (p_tok_vscode): ['VS Code', 'Visual Studio Code'] -> ['VS Code', 'Visual Studio Code', 'Vim顺从地', 'Vim是从的', 'Vim']
- FIXED `abbr-01` [abbreviation/baseline] `nh` -> top1 `你好`
- FIXED `abbr-02` [abbreviation/baseline] `zg` -> top1 `中国`
- FIXED `abbr2-02` [abbreviation/test] `sh` -> top1 `上海`
- FIXED `abbr2-09` [abbreviation/test] `yx` -> top1 `邮箱`
- FIXED `mixed-02` [mixed/baseline] `kubernetesjiqunbushu` -> top1 `Kubernetes集群部署`
- FIXED `mixed2-03` [mixed/test] `wozaidockerlitianjiapeizhi` -> top1 `我在DOCKER里添加配置`
- FIXED `typo2-04` [pinyin_typo/test] `zhonggou` -> top1 `中国`
- FIXED `typo2-12` [pinyin_typo/test] `guangzou` -> top1 `广州`
- FIXED `typo2-13` [pinyin_typo/test] `shenzhn` -> top1 `深圳`
