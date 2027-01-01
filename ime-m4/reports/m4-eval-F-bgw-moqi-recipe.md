# M4 eval (F-bgw-moqi-recipe)

- exp: `E:\WorkBuddyData\2026-12-31-10-48-41\ime-m4\exp\rime-m4gram`
- dump time: cases 7.2s (192), probes 0.8s (132)

| 状态 | 结果 |
|---|---|
| M3 ref (v6-final) | baseline 28/29 | dev 58/67 | test 82/96 | **dev+test 140/163 (0.8589)** |
| candidate | baseline 28/29 | dev 59/67 | test 84/96 | **dev+test 143/163 (0.8773)** |

- fixed (3): homo-34, homo-43, homo-47
- regressed (0): none
- probe top1 changed: 0; probe top5-only changed: 5 (of 132)
  - probe top5 `linux` (p_linux): ['Linux', 'LINUX DO', '里奴性', '狸奴下', '狸奴'] -> ['Linux', 'LINUX DO', '里奴性', '狸奴', '林']
  - probe top5 `zhegeIPdizhizhiduoshao` (p_fail_ip_sent): ['这个IP地址值多少', '这个IP地直至多少', '这个IP地址只多少', '这个', '这歌'] -> ['这个IP地址值多少', '这个IP地址只多少', '这个IP地直至多少', '这个', '这歌']
  - probe top5 `mysql` (p_tok_mysql): ['MySQL', '没有睡权利', '没有失去了', '没有生气来', '没有生气'] -> ['MySQL', '没有失去了', '没有睡权利', '没有生气来', '没有生气']
  - probe top5 `chatgpt` (p_tok_chatgpt): ['ChatGPT', '插图高频头', '差太过普通', '插图', '插头'] -> ['ChatGPT', '插图高频头', '差太过普通', '插图个普通', '插图']
  - probe top5 `markdown` (p_tok_markdown): ['markdown', '骂人空洞为您', '吗人口动物脑', '骂人蝌蚪文你', '骂人'] -> ['markdown', '骂人空洞为您', '吗人口动物脑', '吗人口动物你', '骂人']
- FIXED `homo-34` [long_sentence_ctx/dev] `yonghufankuishuochangjushurudezhunquelvhaiyoutishengkongjian` -> top1 `用户反馈说长句输入的准确率还有提升空间`
- FIXED `homo-43` [long_sentence_ctx/test] `zhebudianyingdejuqingbiwoxiangxiangdeyaojingcai` -> top1 `这部电影的剧情比我想象的要精彩`
- FIXED `homo-47` [long_sentence_ctx/test] `zhegejijiedeliuganbijiaoyanzhongzhuyifanghu` -> top1 `这个季节的流感比较严重注意防护`
