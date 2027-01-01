# M4 eval (fix-moqi-c16)

| 状态 | 结果 |
|---|---|
| M3 ref (eval-v2.1) | baseline 28/29 | dev 60/67 | test 82/96 | **dev+test 142/163 (0.8712)** |
| candidate | baseline 28/29 | dev 62/67 | test 87/96 | **dev+test 149/163 (0.9141)** |

- fixed vs M3 (7): homo-16, homo-28, homo-34, homo-43, homo-47, typo2-02, typo2-15
- regressed vs M3 (0): none
- probe top1 changed: 2; top5-only: 7 (of 132)
  - PROBE TOP1 `znogguo` (p_fail_znogguo): `['总过', '纵谷', '总']` -> `['中国', '总过', '纵谷']`
  - PROBE TOP1 `mingtianjia` (p_fail_mingtianjia): `['明天家', '明添加', '明天']` -> `['明天见', '明天家', '明添加']`
  - probe top5 `nihap` (p_nihap): ['你好', '你会安排', '你哈皮', '你好啊平', '你好啊朋友'] -> ['你好', '你会安排', '你好啊平', '你好啊朋友', '你好啊']
  - probe top5 `linux` (p_linux): ['Linux', 'LINUX DO', '里奴性', '狸奴下', '狸奴'] -> ['Linux', 'LINUX DO', '狸奴下', '里奴性', '狸奴']
  - probe top5 `python` (p_python): ['python', 'pythonic', '朋友通红', '跑一趟红', '平樱桃红'] -> ['python', 'pythonic', '朋友通红', '跑一趟红', '跑一趟']
  - probe top5 `excel` (p_excel): ['excel', 'excellent', 'excellence', '恶心策略', '嗯新策略'] -> ['excel', 'excellent', 'excellence', '恶心策略', '而形成']
  - probe top5 `zhegeIPdizhizhiduoshao` (p_fail_ip_sent): ['这个IP地址值多少', '这个IP地直至多少', '这个IP地址只多少', '这个', '这歌'] -> ['这个IP地址值多少', '这个IP地址只多少', '这个IP地址之多少', '这个', '这歌']
  - probe top5 `mysql` (p_tok_mysql): ['MySQL', '没有睡权利', '没有失去了', '没有生气来', '没有生气'] -> ['MySQL', '没有睡权利', '没有失去了', '没有生气', '泖阳社区']
  - probe top5 `markdown` (p_tok_markdown): ['markdown', '骂人空洞为您', '吗人口动物脑', '骂人蝌蚪文你', '骂人'] -> ['markdown', '骂人空洞为您', '骂人看动物脑', '骂人蝌蚪文你', '骂人']
- FIXED `homo-16` [long_sentence_ctx/test] `xiageyuewomenzhunbeibandaoyigegengdadebangongshi` -> `下个月我们准备搬到一个更大的办公室`
- FIXED `homo-28` [long_sentence_ctx/dev] `mingtianshangwushidianyouyigezhongyaodekehuhuiyi` -> `明天上午十点有一个重要的客户会议`
- FIXED `homo-34` [long_sentence_ctx/dev] `yonghufankuishuochangjushurudezhunquelvhaiyoutishengkongjian` -> `用户反馈说长句输入的准确率还有提升空间`
- FIXED `homo-43` [long_sentence_ctx/test] `zhebudianyingdejuqingbiwoxiangxiangdeyaojingcai` -> `这部电影的剧情比我想象的要精彩`
- FIXED `homo-47` [long_sentence_ctx/test] `zhegejijiedeliuganbijiaoyanzhongzhuyifanghu` -> `这个季节的流感比较严重注意防护`
- FIXED `typo2-02` [pinyin_typo/test] `znogguo` -> `中国`
- FIXED `typo2-15` [pinyin_typo/test] `mingtianjia` -> `明天见`
