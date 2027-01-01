# M4 eval (gram-baguwen-compact)

- exp: `E:\WorkBuddyData\2026-12-31-10-48-41\ime-m4\exp\rime-m4gram`
- dump time: cases 9.8s (192), probes 1.2s (132)

| 状态 | 结果 |
|---|---|
| M3 ref (v6-final) | baseline 28/29 | dev 58/67 | test 82/96 | **dev+test 140/163 (0.8589)** |
| candidate | baseline 28/29 | dev 50/67 | test 77/96 | **dev+test 127/163 (0.7791)** |

- fixed (3): homo-03, homo-16, homo-47
- regressed (16): abbr2-17, homo-02, homo-06, homo-07, homo-08, homo-11, homo-23, homo-31, homo-32, homo-35, homo-36, homo-41, homo-45, homo-46, homo-49, homo-50
- probe top1 changed: 2; probe top5-only changed: 16 (of 132)
  - PROBE TOP1 `zaiWINDOWSxiuanzhuangruanjian` (p_fail_win_sent): `['在WINDOWS修安装软件', '在WINDOWS修按装软件', '在WINDOWS修安装如按键']` -> `['在WINDOWS秀安装软件', '再WINDOWS秀安装软件', '在WINDOWS修安装软件']`
  - PROBE TOP1 `zhegeIPdizhizhiduoshao` (p_fail_ip_sent): `['这个IP地址值多少', '这个IP地直至多少', '这个IP地址只多少']` -> `['这个IP地知之多少', '这个IP地之之多少', '这个IP地知知多少']`
  - probe top5 `nihap` (p_nihap): ['你好', '你会安排', '你哈皮', '你好啊平', '你好啊朋友'] -> ['你好', '你和安排', '你还安排', '你会安排', '你好啊朋友']
  - probe top5 `linux` (p_linux): ['Linux', 'LINUX DO', '里奴性', '狸奴下', '狸奴'] -> ['Linux', 'LINUX DO', '狸奴下', '狸奴小', '利奴下']
  - probe top5 `python` (p_python): ['python', 'pythonic', '朋友通红', '跑一趟红', '平樱桃红'] -> ['python', 'pythonic', '怕一套红', '片一套红', '怕一通红']
  - probe top5 `excel` (p_excel): ['excel', 'excellent', 'excellence', '恶心策略', '嗯新策略'] -> ['excel', 'excellent', 'excellence', '而下册了', '而行测量']
  - probe top5 `znogguo` (p_fail_znogguo): ['总过', '纵谷', '总', '宗', '纵'] -> ['总过', '宗过', '纵过', '纵谷', '总']
  - probe top5 `guangzou` (p_fail_guangzou): ['广州', '光走', '光', '广', '逛'] -> ['广州', '光走', '广走', '光', '广']
  - probe top5 `mingtianjia` (p_fail_mingtianjia): ['明天家', '明添加', '明天', '命题', '明体'] -> ['明天家', '明天假', '明添加', '明天', '命题']
  - probe top5 `wozaidockerlitianjiapeizhi` (p_fail_docker_sent): ['我在DOCKER里添加配置', '我在', '我再', '握在', '卧在'] -> ['我在DOCKER里添加配置', '我在DOCKER李天价配置', '我在DOCKER里添加配制', '我在', '我再']
  - probe top5 `xiuan` (p_word_xiuan): ['喜欢', '修按', '修', '秀', '休'] -> ['喜欢', '修按', '秀按', '修安', '修']
  - probe top5 `mysql` (p_tok_mysql): ['MySQL', '没有睡权利', '没有失去了', '没有生气来', '没有生气'] -> ['MySQL', '没有是去了', '没有时去了', '没有时请了', '没有生气']
  - probe top5 `redis` (p_tok_redis): ['Redis', 'redistribute', 'redistributed', 'redistribution', '热第三'] -> ['Redis', 'redistribute', 'redistributed', 'redistribution', '热地上']
  - probe top5 `nginx` (p_tok_nginx): ['Nginx', '能够IP那些', '能够', '那个', '哪个'] -> ['Nginx', '能够IP女性', '那个IP女性', '你给IP女性', '能够']
  - probe top5 `ubuntu` (p_tok_ubuntu): ['Ubuntu', 'UDP不能吐', 'UDP', 'URL'] -> ['Ubuntu', 'UDP不能吐', 'URL不能吐', 'UDP不能图', 'UDP']
  - probe top5 `chatgpt` (p_tok_chatgpt): ['ChatGPT', '插图高频头', '差太过普通', '插图', '插头'] -> ['ChatGPT', '插图个平台', '插图个普通', '插图个配套', '插图']
  - probe top5 `markdown` (p_tok_markdown): ['markdown', '骂人空洞为您', '吗人口动物脑', '骂人蝌蚪文你', '骂人'] -> ['markdown', '骂人看的哦我那', '马人看的哦我那', '骂人看的哦我你', '骂人']
  - probe top5 `dockerfile` (p_tok_dockerfile): ['Dockerfile', '动冲口而发IP了', 'DOCKER放IP了', '东出口而非IP了', 'DOCKER'] -> ['Dockerfile', '东出口而非IP了', '东城客人放IP了', '东出口而发IP了', 'DOCKER']
- FIXED `homo-03` [long_sentence_ctx/dev] `tazuotianxiawuqutushuguanjielesanbenshu` -> top1 `他昨天下午去图书馆借了三本书`
- FIXED `homo-16` [long_sentence_ctx/test] `xiageyuewomenzhunbeibandaoyigegengdadebangongshi` -> top1 `下个月我们准备搬到一个更大的办公室`
- FIXED `homo-47` [long_sentence_ctx/test] `zhegejijiedeliuganbijiaoyanzhongzhuyifanghu` -> top1 `这个季节的流感比较严重注意防护`
- REGRESSED `abbr2-17` [abbreviation/dev] `xx` expected `学习` got `谢谢`
- REGRESSED `homo-02` [long_sentence_ctx/dev] `zhefenbaogaoxuyaozaizhouwuzhiqiantijiao` expected `这份报告需要在周五之前提交` got `这份报告须要在周五之前提交`
- REGRESSED `homo-06` [long_sentence_ctx/test] `zhegewentiwoyijingfankuigeijishubumenle` expected `这个问题我已经反馈给技术部门了` got `这个问题我一惊反馈给技术部门了`
- REGRESSED `homo-07` [long_sentence_ctx/dev] `xinbanbendeanzhuangbaoyijingshangchuandaowangpan` expected `新版本的安装包已经上传到网盘` got `新版本的安装包一经上传到网盘`
- REGRESSED `homo-08` [long_sentence_ctx/dev] `haizimingtianyaocanjiaxuexiaodeqizhongkaoshi` expected `孩子明天要参加学校的期中考试` got `还自明天要参加学校的期中考试`
- REGRESSED `homo-11` [long_sentence_ctx/test] `wodeshoujikuaimeidianlexuyaojiegechongdianqi` expected `我的手机快没电了需要借个充电器` got `我的手机快没电了需要接个充电器`
- REGRESSED `homo-23` [long_sentence_ctx/dev] `womenzhengzaipinggujijiagongyingshangdebaojia` expected `我们正在评估几家供应商的报价` got `我们正在评估及家供应商的报价`
- REGRESSED `homo-31` [long_sentence_ctx/test] `shurufadehouxuanpaixuduidazitiyanyingxianghenda` expected `输入法的候选排序对打字体验影响很大` got `输入法的候选派徐对大自体验影响很大`
- REGRESSED `homo-32` [long_sentence_ctx/dev] `lixianmoxingtuilisudujuedingleshurushifouliuchang` expected `离线模型推理速度决定了输入是否流畅` got `离线模型推理速度决定了书如是否流畅`
- REGRESSED `homo-35` [long_sentence_ctx/test] `womenzaifuwuqishangbushulexindepeizhihecidian` expected `我们在服务器上部署了新的配置和词典` got `我们在服务器上不输了新的配置和次点`
- REGRESSED `homo-36` [long_sentence_ctx/test] `qingjianchayixiarizhiliyoumeiyoubaocuoxinxi` expected `请检查一下日志里有没有报错信息` got `请检查一下日之力有没有报错信息`
- REGRESSED `homo-41` [long_sentence_ctx/dev] `tingshuoxinkaidenajiahuoguodianweidaohenzhengzong` expected `听说新开的那家火锅店味道很正宗` got `听说新开的那家或过点味道很正宗`
- REGRESSED `homo-45` [long_sentence_ctx/dev] `qingdajiatiqianshifenzhongjinruhuiyishiqiandao` expected `请大家提前十分钟进入会议室签到` got `请大家提前是分钟进入会一是前到`
- REGRESSED `homo-46` [long_sentence_ctx/test] `jintiandekuaidikenengyaodaowanshangcainengsongdao` expected `今天的快递可能要到晚上才能送到` got `今天的快地可能要到晚上才能送到`
- REGRESSED `homo-49` [long_sentence_ctx/test] `zhejiajiudiandezaocanzhongleihenduoerqiemianfei` expected `这家酒店的早餐种类很多而且免费` got `这家酒店的早餐中雷很多而且免费`
- REGRESSED `homo-50` [long_sentence_ctx/dev] `womendemubiaoshirangyonghuyonggengshaodeanjiandachugengzhundezhongwen` expected `我们的目标是让用户用更少的按键打出更准的中文` got `我们的目标是让用户用更少的案件大出更准的中文`
