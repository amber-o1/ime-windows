# M4 eval (gram-moqi)

- exp: `E:\WorkBuddyData\2026-12-31-10-48-41\ime-m4\exp\rime-m4gram`
- dump time: cases 7.7s (192), probes 1.3s (132)

| 状态 | 结果 |
|---|---|
| M3 ref (v6-final) | baseline 28/29 | dev 58/67 | test 82/96 | **dev+test 140/163 (0.8589)** |
| candidate | baseline 28/29 | dev 47/67 | test 75/96 | **dev+test 122/163 (0.7485)** |

- fixed (3): homo-34, homo-43, homo-47
- regressed (21): abbr2-01, abbr2-03, abbr2-04, abbr2-05, abbr2-06, abbr2-11, abbr2-13, abbr2-16, abbr2-17, homo-06, homo-07, homo-08, homo-11, homo-13, homo-17, homo-23, homo-26, homo-31, homo-32, homo-41, homo-45
- probe top1 changed: 2; probe top5-only changed: 15 (of 132)
  - PROBE TOP1 `znogguo` (p_fail_znogguo): `['总过', '纵谷', '总']` -> `['总国', '总过', '总果']`
  - PROBE TOP1 `wozaidockerlitianjiapeizhi` (p_fail_docker_sent): `['我在DOCKER里添加配置', '我在', '我再']` -> `['我在DOCKER里天价配置', '我在DOCKER里添加配置', '我在DOCKER力添加配置']`
  - probe top5 `nihap` (p_nihap): ['你好', '你会安排', '你哈皮', '你好啊平', '你好啊朋友'] -> ['你好', '你会安排', '你还安排', '你回安排', '你好啊朋友']
  - probe top5 `linux` (p_linux): ['Linux', 'LINUX DO', '里奴性', '狸奴下', '狸奴'] -> ['Linux', 'LINUX DO', '狸奴下', '狸奴笑', '狸奴些']
  - probe top5 `python` (p_python): ['python', 'pythonic', '朋友通红', '跑一趟红', '平樱桃红'] -> ['python', 'pythonic', '培养天虹', '聘用通红', '配有通红']
  - probe top5 `excel` (p_excel): ['excel', 'excellent', 'excellence', '恶心策略', '嗯新策略'] -> ['excel', 'excellent', 'excellence', '而下策略', '而下测量']
  - probe top5 `mingtianjia` (p_fail_mingtianjia): ['明天家', '明添加', '明天', '命题', '明体'] -> ['明天家', '明天价', '明天加', '明天', '命题']
  - probe top5 `zaiWINDOWSxiuanzhuangruanjian` (p_fail_win_sent): ['在WINDOWS修安装软件', '在WINDOWS修按装软件', '在WINDOWS修安装如按键', '在', '再'] -> ['在WINDOWS修安装软件', '在WINDOWS秀安装软件', '在WINDOWS休安装软件', '在', '再']
  - probe top5 `zhegeIPdizhizhiduoshao` (p_fail_ip_sent): ['这个IP地址值多少', '这个IP地直至多少', '这个IP地址只多少', '这个', '这歌'] -> ['这个IP地址值多少', '这个IP地址知多少', '这个IP地址之多少', '这个', '这歌']
  - probe top5 `xiuan` (p_word_xiuan): ['喜欢', '修按', '修', '秀', '休'] -> ['喜欢', '修按', '秀按', '休按', '修']
  - probe top5 `mysql` (p_tok_mysql): ['MySQL', '没有睡权利', '没有失去了', '没有生气来', '没有生气'] -> ['MySQL', '没有失去了', '没有说起了', '没有生气来', '没有生气']
  - probe top5 `redis` (p_tok_redis): ['Redis', 'redistribute', 'redistributed', 'redistribution', '热第三'] -> ['Redis', 'redistribute', 'redistributed', 'redistribution', '热地上']
  - probe top5 `nginx` (p_tok_nginx): ['Nginx', '能够IP那些', '能够', '那个', '哪个'] -> ['Nginx', '能够IP男性', '那个IP男性', '能够IP女性', '能够']
  - probe top5 `ubuntu` (p_tok_ubuntu): ['Ubuntu', 'UDP不能吐', 'UDP', 'URL'] -> ['Ubuntu', 'UDP不能吐', 'URL不能吐', 'UDP步辇图', 'UDP']
  - probe top5 `chatgpt` (p_tok_chatgpt): ['ChatGPT', '插图高频头', '差太过普通', '插图', '插头'] -> ['ChatGPT', '插图高频头', '插头高频头', '插图个平台', '插图']
  - probe top5 `markdown` (p_tok_markdown): ['markdown', '骂人空洞为您', '吗人口动物脑', '骂人蝌蚪文你', '骂人'] -> ['markdown', '骂人看懂我能', '骂人可都为您', '骂人看懂为您', '骂人']
  - probe top5 `dockerfile` (p_tok_dockerfile): ['Dockerfile', '动冲口而发IP了', 'DOCKER放IP了', '东出口而非IP了', 'DOCKER'] -> ['Dockerfile', '东冲口而发IP乐', '东冲口而发IP了', '动词可润肺IP乐', 'DOCKER']
- FIXED `homo-34` [long_sentence_ctx/dev] `yonghufankuishuochangjushurudezhunquelvhaiyoutishengkongjian` -> top1 `用户反馈说长句输入的准确率还有提升空间`
- FIXED `homo-43` [long_sentence_ctx/test] `zhebudianyingdejuqingbiwoxiangxiangdeyaojingcai` -> top1 `这部电影的剧情比我想象的要精彩`
- FIXED `homo-47` [long_sentence_ctx/test] `zhegejijiedeliuganbijiaoyanzhongzhuyifanghu` -> top1 `这个季节的流感比较严重注意防护`
- REGRESSED `abbr2-01` [abbreviation/test] `bj` expected `北京` got `报价`
- REGRESSED `abbr2-03` [abbreviation/dev] `gz` expected `广州` got `故障`
- REGRESSED `abbr2-04` [abbreviation/dev] `sz` expected `深圳` got `上涨`
- REGRESSED `abbr2-05` [abbreviation/dev] `xz` expected `现在` got `现状`
- REGRESSED `abbr2-06` [abbreviation/dev] `jt` expected `今天` got `镜头`
- REGRESSED `abbr2-11` [abbreviation/test] `shj` expected `手机` got `商机`
- REGRESSED `abbr2-13` [abbreviation/test] `gj` expected `国家` got `工具`
- REGRESSED `abbr2-16` [abbreviation/test] `dx` expected `大学` got `对象`
- REGRESSED `abbr2-17` [abbreviation/dev] `xx` expected `学习` got `谢谢`
- REGRESSED `homo-06` [long_sentence_ctx/test] `zhegewentiwoyijingfankuigeijishubumenle` expected `这个问题我已经反馈给技术部门了` got `这个问题我已经反馈给技术部门乐`
- REGRESSED `homo-07` [long_sentence_ctx/dev] `xinbanbendeanzhuangbaoyijingshangchuandaowangpan` expected `新版本的安装包已经上传到网盘` got `新版本的安装包一经上传到网盘`
- REGRESSED `homo-08` [long_sentence_ctx/dev] `haizimingtianyaocanjiaxuexiaodeqizhongkaoshi` expected `孩子明天要参加学校的期中考试` got `孩子明天要参加学校的其中考试`
- REGRESSED `homo-11` [long_sentence_ctx/test] `wodeshoujikuaimeidianlexuyaojiegechongdianqi` expected `我的手机快没电了需要借个充电器` got `我的手机快没电了需要接个充电器`
- REGRESSED `homo-13` [long_sentence_ctx/test] `mafannibangwoxiugaiyixiazhefenhetongdetiaokuan` expected `麻烦你帮我修改一下这份合同的条款` got `麻烦你帮我修改一下这分合同的条款`
- REGRESSED `homo-17` [long_sentence_ctx/test] `tameitianzaoshangliudianqichuangpaobubanxiaoshi` expected `他每天早上六点起床跑步半小时` got `她每天早上六点起床跑步半小时`
- REGRESSED `homo-23` [long_sentence_ctx/dev] `womenzhengzaipinggujijiagongyingshangdebaojia` expected `我们正在评估几家供应商的报价` got `我们正在评估计价供应商的报价`
- REGRESSED `homo-26` [long_sentence_ctx/dev] `mamarangwoguonianhuijiadeshihoudaidiantechan` expected `妈妈让我过年回家的时候带点特产` got `妈妈让我过年回家的事后带点特产`
- REGRESSED `homo-31` [long_sentence_ctx/test] `shurufadehouxuanpaixuduidazitiyanyingxianghenda` expected `输入法的候选排序对打字体验影响很大` got `输入法的后续安排许对打字体验影响很大`
- REGRESSED `homo-32` [long_sentence_ctx/dev] `lixianmoxingtuilisudujuedingleshurushifouliuchang` expected `离线模型推理速度决定了输入是否流畅` got `离线模型推理速度决定了输入时否流畅`
- REGRESSED `homo-41` [long_sentence_ctx/dev] `tingshuoxinkaidenajiahuoguodianweidaohenzhengzong` expected `听说新开的那家火锅店味道很正宗` got `听说新开的那架火锅店味道很正宗`
- REGRESSED `homo-45` [long_sentence_ctx/dev] `qingdajiatiqianshifenzhongjinruhuiyishiqiandao` expected `请大家提前十分钟进入会议室签到` got `请大家提前十分钟进入会议室前导`
