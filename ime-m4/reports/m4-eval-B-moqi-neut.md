# M4 eval (B-moqi-neut)

- exp: `E:\WorkBuddyData\2026-12-31-10-48-41\ime-m4\exp\rime-m4gram`
- dump time: cases 6.6s (192), probes 0.8s (132)

| 状态 | 结果 |
|---|---|
| M3 ref (v6-final) | baseline 28/29 | dev 58/67 | test 82/96 | **dev+test 140/163 (0.8589)** |
| candidate | baseline 28/29 | dev 60/67 | test 84/96 | **dev+test 144/163 (0.8834)** |

- fixed (5): homo-16, homo-28, homo-34, homo-43, homo-47
- regressed (1): homo-31
- probe top1 changed: 0; probe top5-only changed: 8 (of 132)
  - probe top5 `nihap` (p_nihap): ['你好', '你会安排', '你哈皮', '你好啊平', '你好啊朋友'] -> ['你好', '你会安排', '你好啊朋友', '你好啊', '你很爱']
  - probe top5 `linux` (p_linux): ['Linux', 'LINUX DO', '里奴性', '狸奴下', '狸奴'] -> ['Linux', 'LINUX DO', '狸奴下', '里奴性', '狸奴']
  - probe top5 `python` (p_python): ['python', 'pythonic', '朋友通红', '跑一趟红', '平樱桃红'] -> ['python', 'pythonic', '朋友通红', '跑一趟红', '跑一趟']
  - probe top5 `excel` (p_excel): ['excel', 'excellent', 'excellence', '恶心策略', '嗯新策略'] -> ['excel', 'excellent', 'excellence', '恶心策略', '而形成']
  - probe top5 `zhegeIPdizhizhiduoshao` (p_fail_ip_sent): ['这个IP地址值多少', '这个IP地直至多少', '这个IP地址只多少', '这个', '这歌'] -> ['这个IP地址值多少', '这个IP地址只多少', '这个IP地址之多少', '这个', '这歌']
  - probe top5 `mysql` (p_tok_mysql): ['MySQL', '没有睡权利', '没有失去了', '没有生气来', '没有生气'] -> ['MySQL', '没有睡权利', '没有失去了', '没有生气', '泖阳社区']
  - probe top5 `nginx` (p_tok_nginx): ['Nginx', '能够IP那些', '能够', '那个', '哪个'] -> ['Nginx', '能够IP那些', '你个IP那些', '能够', '那个']
  - probe top5 `markdown` (p_tok_markdown): ['markdown', '骂人空洞为您', '吗人口动物脑', '骂人蝌蚪文你', '骂人'] -> ['markdown', '骂人看动物脑', '骂人空洞为您', '骂人蝌蚪文你', '骂人']
- FIXED `homo-16` [long_sentence_ctx/test] `xiageyuewomenzhunbeibandaoyigegengdadebangongshi` -> top1 `下个月我们准备搬到一个更大的办公室`
- FIXED `homo-28` [long_sentence_ctx/dev] `mingtianshangwushidianyouyigezhongyaodekehuhuiyi` -> top1 `明天上午十点有一个重要的客户会议`
- FIXED `homo-34` [long_sentence_ctx/dev] `yonghufankuishuochangjushurudezhunquelvhaiyoutishengkongjian` -> top1 `用户反馈说长句输入的准确率还有提升空间`
- FIXED `homo-43` [long_sentence_ctx/test] `zhebudianyingdejuqingbiwoxiangxiangdeyaojingcai` -> top1 `这部电影的剧情比我想象的要精彩`
- FIXED `homo-47` [long_sentence_ctx/test] `zhegejijiedeliuganbijiaoyanzhongzhuyifanghu` -> top1 `这个季节的流感比较严重注意防护`
- REGRESSED `homo-31` [long_sentence_ctx/test] `shurufadehouxuanpaixuduidazitiyanyingxianghenda` expected `输入法的候选排序对打字体验影响很大` got `输入法的后续安排许对打字体验影响很大`
