# M4 eval (wx-recipe)

| 状态 | 结果 |
|---|---|
| M3 ref (eval-v2.1) | baseline 28/29 | dev 60/67 | test 82/96 | **dev+test 142/163 (0.8712)** |
| candidate | baseline 29/29 | dev 58/67 | test 89/96 | **dev+test 147/163 (0.9018)** |

- fixed vs M3 (11): homo-12, homo-16, homo-18, homo-20, homo-28, homo-34, homo-43, homo-47, long-07, typo2-02, typo2-15
- regressed vs M3 (5): homo-08, homo-11, homo-27, homo-41, homo-45
- probe top1 changed: 3; top5-only: 9 (of 132)
  - PROBE TOP1 `znogguo` (p_fail_znogguo): `['总过', '纵谷', '总']` -> `['中国', '总过', '纵谷']`
  - PROBE TOP1 `mingtianjia` (p_fail_mingtianjia): `['明天家', '明添加', '明天']` -> `['明天见', '明天家', '明添加']`
  - PROBE TOP1 `zhegeIPdizhizhiduoshao` (p_fail_ip_sent): `['这个IP地址值多少', '这个IP地直至多少', '这个IP地址只多少']` -> `['这个IP地址只多少', '这个IP地址值多少', '这个IP地址之多少']`
  - probe top5 `nihap` (p_nihap): ['你好', '你会安排', '你哈皮', '你好啊平', '你好啊朋友'] -> ['你好', '你会安排', '你好啊朋友', '你好啊', '你很爱']
  - probe top5 `linux` (p_linux): ['Linux', 'LINUX DO', '里奴性', '狸奴下', '狸奴'] -> ['Linux', 'LINUX DO', '里奴性', '狸奴', '林']
  - probe top5 `python` (p_python): ['python', 'pythonic', '朋友通红', '跑一趟红', '平樱桃红'] -> ['python', 'pythonic', '朋友天后你', '朋友他红', '跑一趟']
  - probe top5 `excel` (p_excel): ['excel', 'excellent', 'excellence', '恶心策略', '嗯新策略'] -> ['excel', 'excellent', 'excellence', '而形成而来', '恶心策略']
  - probe top5 `mysql` (p_tok_mysql): ['MySQL', '没有睡权利', '没有失去了', '没有生气来', '没有生气'] -> ['MySQL', '没有失去了', '没有生气', '泖阳社区', '美颜神器']
  - probe top5 `nginx` (p_tok_nginx): ['Nginx', '能够IP那些', '能够', '那个', '哪个'] -> ['Nginx', '能够IP那些', '你个IP那些', '能够IP你下', '能够']
  - probe top5 `chatgpt` (p_tok_chatgpt): ['ChatGPT', '插图高频头', '差太过普通', '插图', '插头'] -> ['ChatGPT', '插图股票他', '插图个普通', '插图', '插头']
  - probe top5 `markdown` (p_tok_markdown): ['markdown', '骂人空洞为您', '吗人口动物脑', '骂人蝌蚪文你', '骂人'] -> ['markdown', '骂人看动物你', '骂人看到哦为您', '骂人', '马肉']
  - probe top5 `dockerfile` (p_tok_dockerfile): ['Dockerfile', '动冲口而发IP了', 'DOCKER放IP了', '东出口而非IP了', 'DOCKER'] -> ['Dockerfile', '东出口而非IP了', '动词可乳房IP了', '动查看而非IP了', 'DOCKER']
- FIXED `homo-12` [long_sentence_ctx/test] `huochewandianlesuoyiwomenkenengganbushangfeiji` -> `火车晚点了所以我们可能赶不上飞机`
- FIXED `homo-16` [long_sentence_ctx/test] `xiageyuewomenzhunbeibandaoyigegengdadebangongshi` -> `下个月我们准备搬到一个更大的办公室`
- FIXED `homo-18` [long_sentence_ctx/test] `qingzaishoudaoyoujianhoujinkuaihuifuqueren` -> `请在收到邮件后尽快回复确认`
- FIXED `homo-20` [long_sentence_ctx/test] `xitongshengjiqijianfuwukenenghuiduanzanzhongduan` -> `系统升级期间服务可能会短暂中断`
- FIXED `homo-28` [long_sentence_ctx/dev] `mingtianshangwushidianyouyigezhongyaodekehuhuiyi` -> `明天上午十点有一个重要的客户会议`
- FIXED `homo-34` [long_sentence_ctx/dev] `yonghufankuishuochangjushurudezhunquelvhaiyoutishengkongjian` -> `用户反馈说长句输入的准确率还有提升空间`
- FIXED `homo-43` [long_sentence_ctx/test] `zhebudianyingdejuqingbiwoxiangxiangdeyaojingcai` -> `这部电影的剧情比我想象的要精彩`
- FIXED `homo-47` [long_sentence_ctx/test] `zhegejijiedeliuganbijiaoyanzhongzhuyifanghu` -> `这个季节的流感比较严重注意防护`
- FIXED `long-07` [long_sentence/baseline] `zheciceshidemubiaoshiyanzhengchangjushuruhelianxiangzaizhenjishangdexingneng` -> `这次测试的目标是验证长句输入和联想在真机上的性能`
- FIXED `typo2-02` [pinyin_typo/test] `znogguo` -> `中国`
- FIXED `typo2-15` [pinyin_typo/test] `mingtianjia` -> `明天见`
- REGRESSED `homo-08` [long_sentence_ctx/dev] `haizimingtianyaocanjiaxuexiaodeqizhongkaoshi` expected `孩子明天要参加学校的期中考试` got `孩子明天要参加学校的其中考试`
- REGRESSED `homo-11` [long_sentence_ctx/test] `wodeshoujikuaimeidianlexuyaojiegechongdianqi` expected `我的手机快没电了需要借个充电器` got `我的手机快没电了需要接个充电器`
- REGRESSED `homo-27` [long_sentence_ctx/dev] `zhejiadiandekafeiweidaobucuojiushirentaiduole` expected `这家店的咖啡味道不错就是人太多了` got `这家电的咖啡味道不错就是人太多了`
- REGRESSED `homo-41` [long_sentence_ctx/dev] `tingshuoxinkaidenajiahuoguodianweidaohenzhengzong` expected `听说新开的那家火锅店味道很正宗` got `听说新开的那家火锅点味道很正宗`
- REGRESSED `homo-45` [long_sentence_ctx/dev] `qingdajiatiqianshifenzhongjinruhuiyishiqiandao` expected `请大家提前十分钟进入会议室签到` got `请大家提前十分钟进入会议室前到`
