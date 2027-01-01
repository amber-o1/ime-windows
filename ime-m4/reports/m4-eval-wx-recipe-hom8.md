# M4 eval (wx-recipe-hom8)

| 状态 | 结果 |
|---|---|
| M3 ref (eval-v2.1) | baseline 28/29 | dev 60/67 | test 82/96 | **dev+test 142/163 (0.8712)** |
| candidate | baseline 29/29 | dev 60/67 | test 91/96 | **dev+test 151/163 (0.9264)** |

- fixed vs M3 (15): homo-03, homo-12, homo-16, homo-18, homo-20, homo-29, homo-34, homo-37, homo-42, homo-43, homo-47, homo-48, long-07, typo2-02, typo2-15
- regressed vs M3 (5): homo-08, homo-11, homo-27, homo-41, homo-45
- probe top1 changed: 3; top5-only: 15 (of 132)
  - PROBE TOP1 `znogguo` (p_fail_znogguo): `['总过', '纵谷', '总']` -> `['中国', '总过', '总国']`
  - PROBE TOP1 `mingtianjia` (p_fail_mingtianjia): `['明天家', '明添加', '明天']` -> `['明天见', '名添加', '明天']`
  - PROBE TOP1 `zhegeIPdizhizhiduoshao` (p_fail_ip_sent): `['这个IP地址值多少', '这个IP地直至多少', '这个IP地址只多少']` -> `['这个IP地址知多少', '这个IP地址只多少', '这个IP地址值多少']`
  - probe top5 `nihap` (p_nihap): ['你好', '你会安排', '你哈皮', '你好啊平', '你好啊朋友'] -> ['你好', '你会安排', '你还安排', '你好啊朋友', '你好啊']
  - probe top5 `linux` (p_linux): ['Linux', 'LINUX DO', '里奴性', '狸奴下', '狸奴'] -> ['Linux', 'LINUX DO', '里奴性', '力奴性', '理奴性']
  - probe top5 `python` (p_python): ['python', 'pythonic', '朋友通红', '跑一趟红', '平樱桃红'] -> ['python', 'pythonic', '培养天后那', '朋友天后那', '培养天后你']
  - probe top5 `excel` (p_excel): ['excel', 'excellent', 'excellence', '恶心策略', '嗯新策略'] -> ['excel', 'excellent', 'excellence', '而形成恶劣', '而形成而来']
  - probe top5 `guangzou` (p_fail_guangzou): ['广州', '光走', '光', '广', '逛'] -> ['广州', '光走', '广走', '光', '广']
  - probe top5 `wozaidockerlitianjiapeizhi` (p_fail_docker_sent): ['我在DOCKER里添加配置', '我在', '我再', '握在', '卧在'] -> ['我在DOCKER里添加配置', '我再DOCKER里添加配置', '我在', '我再', '握在']
  - probe top5 `zaiWINDOWSxiuanzhuangruanjian` (p_fail_win_sent): ['在WINDOWS修安装软件', '在WINDOWS修按装软件', '在WINDOWS修安装如按键', '在', '再'] -> ['在WINDOWS修安装软件', '在WINDOWS秀安装软件', '在WINDOWS休安装软件', '在', '再']
  - probe top5 `xiuan` (p_word_xiuan): ['喜欢', '修按', '修', '秀', '休'] -> ['喜欢', '修按', '秀按', '休按', '修']
  - probe top5 `mysql` (p_tok_mysql): ['MySQL', '没有睡权利', '没有失去了', '没有生气来', '没有生气'] -> ['MySQL', '没有事情啦', '没有事情了', '没有生气', '泖阳社区']
  - probe top5 `redis` (p_tok_redis): ['Redis', 'redistribute', 'redistributed', 'redistribution', '热第三'] -> ['Redis', 'redistribute', 'redistributed', 'redistribution', '然而地上']
  - probe top5 `nginx` (p_tok_nginx): ['Nginx', '能够IP那些', '能够', '那个', '哪个'] -> ['Nginx', '能够IP那些', '能够IP女性', '那个IP那些', '能够']
  - probe top5 `ubuntu` (p_tok_ubuntu): ['Ubuntu', 'UDP不能吐', 'UDP', 'URL'] -> ['Ubuntu', 'UDP不能图', 'URL不能图', 'UDP不能吐', 'UDP']
  - probe top5 `chatgpt` (p_tok_chatgpt): ['ChatGPT', '插图高频头', '差太过普通', '插图', '插头'] -> ['ChatGPT', '长安提供平台', '长安提供配套', '长安提供普通', '插图']
  - probe top5 `markdown` (p_tok_markdown): ['markdown', '骂人空洞为您', '吗人口动物脑', '骂人蝌蚪文你', '骂人'] -> ['markdown', '骂人看到哦为你', '骂人看到哦我能', '骂人看到哦我那', '骂人']
  - probe top5 `dockerfile` (p_tok_dockerfile): ['Dockerfile', '动冲口而发IP了', 'DOCKER放IP了', '东出口而非IP了', 'DOCKER'] -> ['Dockerfile', '东出口而非IP了', '都参考而非IP了', '都出口而非IP了', 'DOCKER']
- FIXED `homo-03` [long_sentence_ctx/dev] `tazuotianxiawuqutushuguanjielesanbenshu` -> `他昨天下午去图书馆借了三本书`
- FIXED `homo-12` [long_sentence_ctx/test] `huochewandianlesuoyiwomenkenengganbushangfeiji` -> `火车晚点了所以我们可能赶不上飞机`
- FIXED `homo-16` [long_sentence_ctx/test] `xiageyuewomenzhunbeibandaoyigegengdadebangongshi` -> `下个月我们准备搬到一个更大的办公室`
- FIXED `homo-18` [long_sentence_ctx/test] `qingzaishoudaoyoujianhoujinkuaihuifuqueren` -> `请在收到邮件后尽快回复确认`
- FIXED `homo-20` [long_sentence_ctx/test] `xitongshengjiqijianfuwukenenghuiduanzanzhongduan` -> `系统升级期间服务可能会短暂中断`
- FIXED `homo-29` [long_sentence_ctx/dev] `qingbazhefenwenjiandayinsanfendaidaohuiyishi` -> `请把这份文件打印三份带到会议室`
- FIXED `homo-34` [long_sentence_ctx/dev] `yonghufankuishuochangjushurudezhunquelvhaiyoutishengkongjian` -> `用户反馈说长句输入的准确率还有提升空间`
- FIXED `homo-37` [long_sentence_ctx/test] `zhegejiekoufanhuideshujugeshixuyaotiaozheng` -> `这个接口返回的数据格式需要调整`
- FIXED `homo-42` [long_sentence_ctx/dev] `womenyuehaozhouliuxiawuliangdianzaikafeiguanjianmian` -> `我们约好周六下午两点在咖啡馆见面`
- FIXED `homo-43` [long_sentence_ctx/test] `zhebudianyingdejuqingbiwoxiangxiangdeyaojingcai` -> `这部电影的剧情比我想象的要精彩`
- FIXED `homo-47` [long_sentence_ctx/test] `zhegejijiedeliuganbijiaoyanzhongzhuyifanghu` -> `这个季节的流感比较严重注意防护`
- FIXED `homo-48` [long_sentence_ctx/test] `tabayaoshiluozaibangongshilezhihaodengtongshihuilai` -> `他把钥匙落在办公室了只好等同事回来`
- FIXED `long-07` [long_sentence/baseline] `zheciceshidemubiaoshiyanzhengchangjushuruhelianxiangzaizhenjishangdexingneng` -> `这次测试的目标是验证长句输入和联想在真机上的性能`
- FIXED `typo2-02` [pinyin_typo/test] `znogguo` -> `中国`
- FIXED `typo2-15` [pinyin_typo/test] `mingtianjia` -> `明天见`
- REGRESSED `homo-08` [long_sentence_ctx/dev] `haizimingtianyaocanjiaxuexiaodeqizhongkaoshi` expected `孩子明天要参加学校的期中考试` got `孩子明天要参加学校的其中考试`
- REGRESSED `homo-11` [long_sentence_ctx/test] `wodeshoujikuaimeidianlexuyaojiegechongdianqi` expected `我的手机快没电了需要借个充电器` got `我的手机快没电了需要接个充电器`
- REGRESSED `homo-27` [long_sentence_ctx/dev] `zhejiadiandekafeiweidaobucuojiushirentaiduole` expected `这家店的咖啡味道不错就是人太多了` got `这家电的咖啡味道不错就是人太多了`
- REGRESSED `homo-41` [long_sentence_ctx/dev] `tingshuoxinkaidenajiahuoguodianweidaohenzhengzong` expected `听说新开的那家火锅店味道很正宗` got `听说新开的那家火锅点味道很正宗`
- REGRESSED `homo-45` [long_sentence_ctx/dev] `qingdajiatiqianshifenzhongjinruhuiyishiqiandao` expected `请大家提前十分钟进入会议室签到` got `请大家提前十分钟进入会议室前导`
