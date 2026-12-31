# M2 prototype: offline lattice beam decoder + 4M LM rescoring

- cases: 57 (long sentences, Rime preedit syllables as input)
- Rime top1: 37/57 = 0.649
- Decoder top1 (alpha=0.0, beam=4): 2/57 = 0.035
- n-best contains expected: 6/57 = 0.105
- fixed: 0, regressed: 35

## By alpha (dev-selected)

| alpha | decoder pass | rime pass | nbest cover |
|---|---|---|---|
| 0.0 | 2 | 37 | 6 |
| 0.02 | 2 | 37 | 5 |
| 0.05 | 2 | 37 | 3 |
| 0.1 | 2 | 37 | 3 |

## Fixed cases


## Regressed cases

- `long-02`: rime=`明天下午三点开会` -> decoder=`明天下五三点开会` (expected=`明天下午三点开会`)
- `long-03`: rime=`请你办理一下入职手续` -> decoder=`请你办理一下入之手续` (expected=`请你办理一下入职手续`)
- `long-04`: rime=`我这周都要加班到很晚` -> decoder=`我这周都要假半岛很万` (expected=`我这周都要加班到很晚`)
- `long-06`: rime=`如果明天没有问题我们就按原计划进行` -> decoder=`如果明天没有问题我们久案院机华金性` (expected=`如果明天没有问题我们就按原计划进行`)
- `homo-01`: rime=`明天早上八点在公司门口集合` -> decoder=`明天早上把电仔公司门口机和` (expected=`明天早上八点在公司门口集合`)
- `homo-02`: rime=`这份报告需要在周五之前提交` -> decoder=`折分报告需要在洲物质前提交` (expected=`这份报告需要在周五之前提交`)
- `homo-04`: rime=`我们周末打算去爬山或者看电影` -> decoder=`我们周末打算去怕山货者看电影` (expected=`我们周末打算去爬山或者看电影`)
- `homo-05`: rime=`请你把会议纪要发到工作群里` -> decoder=`请你把会以及要发到工作裙力` (expected=`请你把会议纪要发到工作群里`)
- `homo-06`: rime=`这个问题我已经反馈给技术部门了` -> decoder=`这个问题我已经凡溃给技术部门了` (expected=`这个问题我已经反馈给技术部门了`)
- `homo-07`: rime=`新版本的安装包已经上传到网盘` -> decoder=`新版本的安装抱意境上传导网盘` (expected=`新版本的安装包已经上传到网盘`)
- `homo-08`: rime=`孩子明天要参加学校的期中考试` -> decoder=`孩子明天要参加学校的其中考试` (expected=`孩子明天要参加学校的期中考试`)
- `homo-11`: rime=`我的手机快没电了需要借个充电器` -> decoder=`我的手机会美点了需要节哥充电齐` (expected=`我的手机快没电了需要借个充电器`)
- `homo-13`: rime=`麻烦你帮我修改一下这份合同的条款` -> decoder=`马犯你帮我宿该一下着分合同的条款` (expected=`麻烦你帮我修改一下这份合同的条款`)
- `homo-14`: rime=`最近天气变冷了很多人都感冒了` -> decoder=`最近天气边冷了很多人斗感帽乐` (expected=`最近天气变冷了很多人都感冒了`)
- `homo-15`: rime=`这次出差大概需要一周时间` -> decoder=`这次出差大概需要一周事件` (expected=`这次出差大概需要一周时间`)
- `homo-17`: rime=`他每天早上六点起床跑步半小时` -> decoder=`他没天早上流电器创炮部办销师` (expected=`他每天早上六点起床跑步半小时`)
- `homo-21`: rime=`你上次推荐的那本书我已经看完了` -> decoder=`你上此推荐的娜本数我意境看完了` (expected=`你上次推荐的那本书我已经看完了`)
- `homo-22`: rime=`周末的机票比平时贵了不少` -> decoder=`周末的机票比平时规乐部少` (expected=`周末的机票比平时贵了不少`)
- `homo-23`: rime=`我们正在评估几家供应商的报价` -> decoder=`我们正在评估级家工影上的报价` (expected=`我们正在评估几家供应商的报价`)
- `homo-25`: rime=`他利用业余时间学习了人工智能相关课程` -> decoder=`他利用业与时间学习了人公制能响观课程` (expected=`他利用业余时间学习了人工智能相关课程`)
- `homo-26`: rime=`妈妈让我过年回家的时候带点特产` -> decoder=`妈妈让我过年回家的事后代电特产` (expected=`妈妈让我过年回家的时候带点特产`)
- `homo-27`: rime=`这家店的咖啡味道不错就是人太多了` -> decoder=`这价点的咖啡味道不错旧是人太多了` (expected=`这家店的咖啡味道不错就是人太多了`)
- `homo-30`: rime=`我们公司的年会定在下周五晚上` -> decoder=`我们公司的念会定在下州无万上` (expected=`我们公司的年会定在下周五晚上`)
- `homo-31`: rime=`输入法的候选排序对打字体验影响很大` -> decoder=`输入法的候选排序队达字体验影响很大` (expected=`输入法的候选排序对打字体验影响很大`)
- `homo-32`: rime=`离线模型推理速度决定了输入是否流畅` -> decoder=`力限模型退理速度决定了输入世不刘场` (expected=`离线模型推理速度决定了输入是否流畅`)
- `homo-35`: rime=`我们在服务器上部署了新的配置和词典` -> decoder=`我们在服务器上不属了心的配置和次点` (expected=`我们在服务器上部署了新的配置和词典`)
- `homo-36`: rime=`请检查一下日志里有没有报错信息` -> decoder=`情检察一下日治理有没有包错信息` (expected=`请检查一下日志里有没有报错信息`)
- `homo-39`: rime=`他花了两个小时才把这个问题定位出来` -> decoder=`他花了两个小石材吧者格问题定位出来` (expected=`他花了两个小时才把这个问题定位出来`)
- `homo-40`: rime=`这台电脑的内存和硬盘都需要升级` -> decoder=`这太电脑的内存和硬盘都需要生机` (expected=`这台电脑的内存和硬盘都需要升级`)
- `homo-41`: rime=`听说新开的那家火锅店味道很正宗` -> decoder=`听说心开的哪家活过电未到很正宗` (expected=`听说新开的那家火锅店味道很正宗`)
- `homo-44`: rime=`考试前一定要好好复习错题和笔记` -> decoder=`考试前一定要好好复西错体和比机` (expected=`考试前一定要好好复习错题和笔记`)
- `homo-45`: rime=`请大家提前十分钟进入会议室签到` -> decoder=`轻大家提前十分钟进入会议事千到` (expected=`请大家提前十分钟进入会议室签到`)
- `homo-46`: rime=`今天的快递可能要到晚上才能送到` -> decoder=`今天地会地可能药导万上才能送到` (expected=`今天的快递可能要到晚上才能送到`)
- `homo-49`: rime=`这家酒店的早餐种类很多而且免费` -> decoder=`这假酒店的早餐中累很多而且免费` (expected=`这家酒店的早餐种类很多而且免费`)
- `homo-50`: rime=`我们的目标是让用户用更少的按键打出更准的中文` -> decoder=`我们的目标是让用户用更少的案件大出更准的钟问` (expected=`我们的目标是让用户用更少的按键打出更准的中文`)

## Remaining misses (dev+test)

- `long-02` expected=`明天下午三点开会` decoder=`明天下五三点开会` in_nbest=False
- `long-03` expected=`请你办理一下入职手续` decoder=`请你办理一下入之手续` in_nbest=False
- `long-04` expected=`我这周都要加班到很晚` decoder=`我这周都要假半岛很万` in_nbest=False
- `long-06` expected=`如果明天没有问题我们就按原计划进行` decoder=`如果明天没有问题我们久案院机华金性` in_nbest=False
- `long-07` expected=`这次测试的目标是验证长句输入和联想在真机上的性能` decoder=`这次测试的目标世言征场居输入和联想在真机上的性能` in_nbest=False
- `homo-01` expected=`明天早上八点在公司门口集合` decoder=`明天早上把电仔公司门口机和` in_nbest=False
- `homo-02` expected=`这份报告需要在周五之前提交` decoder=`折分报告需要在洲物质前提交` in_nbest=False
- `homo-03` expected=`他昨天下午去图书馆借了三本书` decoder=`他作天下误区图书观接了三本书` in_nbest=False
- `homo-04` expected=`我们周末打算去爬山或者看电影` decoder=`我们周末打算去怕山货者看电影` in_nbest=False
- `homo-05` expected=`请你把会议纪要发到工作群里` decoder=`请你把会以及要发到工作裙力` in_nbest=False
- `homo-06` expected=`这个问题我已经反馈给技术部门了` decoder=`这个问题我已经凡溃给技术部门了` in_nbest=True
- `homo-07` expected=`新版本的安装包已经上传到网盘` decoder=`新版本的安装抱意境上传导网盘` in_nbest=False
- `homo-08` expected=`孩子明天要参加学校的期中考试` decoder=`孩子明天要参加学校的其中考试` in_nbest=True
- `homo-09` expected=`这家餐厅的川菜做得非常地道` decoder=`这价餐厅的串才做的费长地道` in_nbest=False
- `homo-10` expected=`记得出门前把空调和灯都关掉` decoder=`记得出门前巴空调和灯都管钓` in_nbest=False
- `homo-11` expected=`我的手机快没电了需要借个充电器` decoder=`我的手机会美点了需要节哥充电齐` in_nbest=False
- `homo-12` expected=`火车晚点了所以我们可能赶不上飞机` decoder=`火车晚点了所以我们可能感部商飞机` in_nbest=False
- `homo-13` expected=`麻烦你帮我修改一下这份合同的条款` decoder=`马犯你帮我宿该一下着分合同的条款` in_nbest=False
- `homo-14` expected=`最近天气变冷了很多人都感冒了` decoder=`最近天气边冷了很多人斗感帽乐` in_nbest=False
- `homo-15` expected=`这次出差大概需要一周时间` decoder=`这次出差大概需要一周事件` in_nbest=True
- `homo-16` expected=`下个月我们准备搬到一个更大的办公室` decoder=`下个月我们准备伴到一个更大的办公室` in_nbest=False
- `homo-17` expected=`他每天早上六点起床跑步半小时` decoder=`他没天早上流电器创炮部办销师` in_nbest=False
- `homo-18` expected=`请在收到邮件后尽快回复确认` decoder=`清在受到邮件后金会恢复雀任` in_nbest=False
- `homo-19` expected=`这个功能的设计还需要再讨论一下` decoder=`这个功能的涉及还需要在套轮一下` in_nbest=False
- `homo-20` expected=`系统升级期间服务可能会短暂中断` decoder=`系统升级期间服务可能回端暂种断` in_nbest=False
- `homo-21` expected=`你上次推荐的那本书我已经看完了` decoder=`你上此推荐的娜本数我意境看完了` in_nbest=False
- `homo-22` expected=`周末的机票比平时贵了不少` decoder=`周末的机票比平时规乐部少` in_nbest=True
- `homo-23` expected=`我们正在评估几家供应商的报价` decoder=`我们正在评估级家工影上的报价` in_nbest=False
- `homo-24` expected=`这个项目的进度比原计划慢了两天` decoder=`这个项目低尽毒比远计划满了两天` in_nbest=False
- `homo-25` expected=`他利用业余时间学习了人工智能相关课程` decoder=`他利用业与时间学习了人公制能响观课程` in_nbest=False
- `homo-26` expected=`妈妈让我过年回家的时候带点特产` decoder=`妈妈让我过年回家的事后代电特产` in_nbest=False
- `homo-27` expected=`这家店的咖啡味道不错就是人太多了` decoder=`这价点的咖啡味道不错旧是人太多了` in_nbest=False
- `homo-28` expected=`明天上午十点有一个重要的客户会议` decoder=`明天商务实店友一个中要的客户会议` in_nbest=False
- `homo-29` expected=`请把这份文件打印三份带到会议室` decoder=`情吧者分文件大银三分待岛会议时` in_nbest=False
- `homo-30` expected=`我们公司的年会定在下周五晚上` decoder=`我们公司的念会定在下州无万上` in_nbest=False
- `homo-31` expected=`输入法的候选排序对打字体验影响很大` decoder=`输入法的候选排序队达字体验影响很大` in_nbest=False
- `homo-32` expected=`离线模型推理速度决定了输入是否流畅` decoder=`力限模型退理速度决定了输入世不刘场` in_nbest=False
- `homo-33` expected=`这个测试用例覆盖了同音字和英文混输的场景` decoder=`这个测试用力覆盖了通银子和英文婚数的场景` in_nbest=False
- `homo-34` expected=`用户反馈说长句输入的准确率还有提升空间` decoder=`用户反馈数场居属入得准确率孩有提升空间` in_nbest=False
- `homo-35` expected=`我们在服务器上部署了新的配置和词典` decoder=`我们在服务器上不属了心的配置和次点` in_nbest=False
- `homo-36` expected=`请检查一下日志里有没有报错信息` decoder=`情检察一下日治理有没有包错信息` in_nbest=False
- `homo-37` expected=`这个接口返回的数据格式需要调整` decoder=`这个接口返回的数据个是需要调证` in_nbest=False
- `homo-38` expected=`文档写得很清楚但是步骤有点多` decoder=`文档写得很清楚单实布洲有点多` in_nbest=False
- `homo-39` expected=`他花了两个小时才把这个问题定位出来` decoder=`他花了两个小石材吧者格问题定位出来` in_nbest=False
- `homo-40` expected=`这台电脑的内存和硬盘都需要升级` decoder=`这太电脑的内存和硬盘都需要生机` in_nbest=False
- `homo-41` expected=`听说新开的那家火锅店味道很正宗` decoder=`听说心开的哪家活过电未到很正宗` in_nbest=False
- `homo-42` expected=`我们约好周六下午两点在咖啡馆见面` decoder=`我们越好粥流下无亮点在咖啡馆碱面` in_nbest=False
- `homo-43` expected=`这部电影的剧情比我想象的要精彩` decoder=`这不电影的剧情比我想想得要经菜` in_nbest=False
- `homo-44` expected=`考试前一定要好好复习错题和笔记` decoder=`考试前一定要好好复西错体和比机` in_nbest=False
- `homo-45` expected=`请大家提前十分钟进入会议室签到` decoder=`轻大家提前十分钟进入会议事千到` in_nbest=False
- `homo-46` expected=`今天的快递可能要到晚上才能送到` decoder=`今天地会地可能药导万上才能送到` in_nbest=False
- `homo-47` expected=`这个季节的流感比较严重注意防护` decoder=`这个季节的流干必角眼中主义方湖` in_nbest=False
- `homo-48` expected=`他把钥匙落在办公室了只好等同事回来` decoder=`他把要是落在办公室了之好等通实回来` in_nbest=False
- `homo-49` expected=`这家酒店的早餐种类很多而且免费` decoder=`这假酒店的早餐中累很多而且免费` in_nbest=False
- `homo-50` expected=`我们的目标是让用户用更少的按键打出更准的中文` decoder=`我们的目标是让用户用更少的案件大出更准的钟问` in_nbest=False