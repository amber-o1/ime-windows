# M4 eval (U-bgw-c18)

- exp: `E:\WorkBuddyData\2026-12-31-10-48-41\ime-m4\exp\rime-m4gram`
- dump time: cases 7.2s (192), probes 0.9s (132)

| 状态 | 结果 |
|---|---|
| M3 ref (v6-final) | baseline 28/29 | dev 58/67 | test 82/96 | **dev+test 140/163 (0.8589)** |
| candidate | baseline 28/29 | dev 59/67 | test 84/96 | **dev+test 143/163 (0.8773)** |

- fixed (6): homo-12, homo-16, homo-28, homo-34, homo-43, homo-47
- regressed (3): homo-31, homo-44, homo-45
- probe top1 changed: 1; probe top5-only changed: 11 (of 132)
  - PROBE TOP1 `mingtianjia` (p_fail_mingtianjia): `['明天家', '明添加', '明天']` -> `['明添加', '明天家', '明天']`
  - probe top5 `nihap` (p_nihap): ['你好', '你会安排', '你哈皮', '你好啊平', '你好啊朋友'] -> ['你好', '你会安排', '你好啊平', '你好啊朋友', '你好啊']
  - probe top5 `linux` (p_linux): ['Linux', 'LINUX DO', '里奴性', '狸奴下', '狸奴'] -> ['Linux', 'LINUX DO', '狸奴下', '狸奴', '林']
  - probe top5 `python` (p_python): ['python', 'pythonic', '朋友通红', '跑一趟红', '平樱桃红'] -> ['python', 'pythonic', '跑一趟红', '朋友通红', '跑一趟']
  - probe top5 `excel` (p_excel): ['excel', 'excellent', 'excellence', '恶心策略', '嗯新策略'] -> ['excel', 'excellent', 'excellence', '恶心策略', '而形成']
  - probe top5 `wozaidockerlitianjiapeizhi` (p_fail_docker_sent): ['我在DOCKER里添加配置', '我在', '我再', '握在', '卧在'] -> ['我在DOCKER里添加配置', '我在DOCKER立天家配置', '我在DOCKER立体安家配置', '我在', '我再']
  - probe top5 `zaiWINDOWSxiuanzhuangruanjian` (p_fail_win_sent): ['在WINDOWS修安装软件', '在WINDOWS修按装软件', '在WINDOWS修安装如按键', '在', '再'] -> ['在WINDOWS修安装软件', '在WINDOWS修按装软件', '在WINDOWS修安装软见', '在', '再']
  - probe top5 `mysql` (p_tok_mysql): ['MySQL', '没有睡权利', '没有失去了', '没有生气来', '没有生气'] -> ['MySQL', '没有生气来', '没有睡权利', '没有生气', '泖阳社区']
  - probe top5 `ubuntu` (p_tok_ubuntu): ['Ubuntu', 'UDP不能吐', 'UDP', 'URL'] -> ['Ubuntu', 'UDP不能吐', 'UDP不能突', 'UDP不泥土', 'UDP']
  - probe top5 `chatgpt` (p_tok_chatgpt): ['ChatGPT', '插图高频头', '差太过普通', '插图', '插头'] -> ['ChatGPT', '插图股票他', '插图高频头', '差太过普通', '插图']
  - probe top5 `markdown` (p_tok_markdown): ['markdown', '骂人空洞为您', '吗人口动物脑', '骂人蝌蚪文你', '骂人'] -> ['markdown', '骂人蝌蚪文你', '骂人看动物你', '骂人空洞为您', '骂人']
  - probe top5 `dockerfile` (p_tok_dockerfile): ['Dockerfile', '动冲口而发IP了', 'DOCKER放IP了', '东出口而非IP了', 'DOCKER'] -> ['Dockerfile', '动冲口而发IP了', '东出口而非IP了', 'DOCKER放IP了', 'DOCKER']
- FIXED `homo-12` [long_sentence_ctx/test] `huochewandianlesuoyiwomenkenengganbushangfeiji` -> top1 `火车晚点了所以我们可能赶不上飞机`
- FIXED `homo-16` [long_sentence_ctx/test] `xiageyuewomenzhunbeibandaoyigegengdadebangongshi` -> top1 `下个月我们准备搬到一个更大的办公室`
- FIXED `homo-28` [long_sentence_ctx/dev] `mingtianshangwushidianyouyigezhongyaodekehuhuiyi` -> top1 `明天上午十点有一个重要的客户会议`
- FIXED `homo-34` [long_sentence_ctx/dev] `yonghufankuishuochangjushurudezhunquelvhaiyoutishengkongjian` -> top1 `用户反馈说长句输入的准确率还有提升空间`
- FIXED `homo-43` [long_sentence_ctx/test] `zhebudianyingdejuqingbiwoxiangxiangdeyaojingcai` -> top1 `这部电影的剧情比我想象的要精彩`
- FIXED `homo-47` [long_sentence_ctx/test] `zhegejijiedeliuganbijiaoyanzhongzhuyifanghu` -> top1 `这个季节的流感比较严重注意防护`
- REGRESSED `homo-31` [long_sentence_ctx/test] `shurufadehouxuanpaixuduidazitiyanyingxianghenda` expected `输入法的候选排序对打字体验影响很大` got `输入法的候选排序对大字体眼影响很大`
- REGRESSED `homo-44` [long_sentence_ctx/test] `kaoshiqianyidingyaohaohaofuxicuotihebiji` expected `考试前一定要好好复习错题和笔记` got `考试前一定要好好复习错题何必级`
- REGRESSED `homo-45` [long_sentence_ctx/dev] `qingdajiatiqianshifenzhongjinruhuiyishiqiandao` expected `请大家提前十分钟进入会议室签到` got `请大家提前十分钟进入会议事前到`
