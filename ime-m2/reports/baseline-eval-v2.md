# M2 baseline eval v2 (Rime rime-ice clean config, 10-candidate pool)

- cases total: 203, scored: 192 (association skipped: 11)
- cases with emoji/symbol in Rime top5: 33

## Summary by split and system

| split | system | n | pass | pass_rate | recall@10 |
|---|---|---|---|---|---|
| baseline | rime | 29 | 23 | 0.793 | 0.862 |
| baseline | emoji_filter | 29 | 23 | 0.793 | 0.862 |
| dev | rime | 67 | 55 | 0.821 | 0.791 |
| dev | emoji_filter | 67 | 56 | 0.836 | 0.791 |
| test | rime | 96 | 74 | 0.771 | 0.729 |
| test | emoji_filter | 96 | 74 | 0.771 | 0.729 |

## By category (all splits)

| category | n | rime pass | rime recall@10 | filter pass |
|---|---|---|---|---|
| abbreviation | 20 | 15/20 | 18/20 | 16/20 |
| idiom | 22 | 22/22 | 22/22 | 22/22 |
| long_sentence | 7 | 6/7 | 6/7 | 6/7 |
| long_sentence_ctx | 50 | 31/50 | 31/50 | 31/50 |
| mixed | 20 | 15/20 | 15/20 | 15/20 |
| pinyin_typo | 33 | 23/33 | 25/33 | 23/33 |
| proper_noun | 23 | 23/23 | 23/23 | 23/23 |
| punctuation | 9 | 9/9 | 0/9 | 9/9 |
| short_ambiguous | 6 | 6/6 | 6/6 | 6/6 |
| stability | 2 | 2/2 | 2/2 | 2/2 |

## Cases where candidate pool lacks expected (generation gap, recall@10 = 0)

- `long-07` [long_sentence] `zheciceshidemubiaoshiyanzhengchangjushuruhelianxiangzaizhenjishangdexingneng` -> expected `这次测试的目标是验证长句输入和联想在真机上的性能`, top1 `这次测试的目标是验证长句输入和联想在真迹上的性能`, pool=10
- `typo-02` [pinyin_typo] `zhonggu` -> expected `中国`, top1 `中古`, pool=10
- `mixed-02` [mixed] `kubernetesjiqunbushu` -> expected `Kubernetes集群部署`, top1 `苦巴尔瑙尔特殊集群部署`, pool=10
- `punct-01` [punctuation] `hao,` -> expected `好，`, top1 `好，`, pool=0
- `homo-03` [long_sentence_ctx] `tazuotianxiawuqutushuguanjielesanbenshu` -> expected `他昨天下午去图书馆借了三本书`, top1 `他昨天下午区图书馆接了三本书`, pool=10
- `homo-09` [long_sentence_ctx] `zhejiacantingdechuancaizuodefeichangdidao` -> expected `这家餐厅的川菜做得非常地道`, top1 `这家餐厅的川菜做的非常地道`, pool=10
- `homo-10` [long_sentence_ctx] `jidechumenqianbakongtiaohedengdouguandiao` -> expected `记得出门前把空调和灯都关掉`, top1 `记得出门前把控调和等都关掉`, pool=10
- `homo-12` [long_sentence_ctx] `huochewandianlesuoyiwomenkenengganbushangfeiji` -> expected `火车晚点了所以我们可能赶不上飞机`, top1 `或车晚点了所以我们可能赶不上飞机`, pool=10
- `homo-16` [long_sentence_ctx] `xiageyuewomenzhunbeibandaoyigegengdadebangongshi` -> expected `下个月我们准备搬到一个更大的办公室`, top1 `下个月我们准备半到一个更大的办公室`, pool=10
- `homo-18` [long_sentence_ctx] `qingzaishoudaoyoujianhoujinkuaihuifuqueren` -> expected `请在收到邮件后尽快回复确认`, top1 `请在收到邮件后尽快恢复确认`, pool=10
- `homo-19` [long_sentence_ctx] `zhegegongnengdeshejihaixuyaozaitaolunyixia` -> expected `这个功能的设计还需要再讨论一下`, top1 `这个功能的设计还需要在讨论一下`, pool=10
- `homo-20` [long_sentence_ctx] `xitongshengjiqijianfuwukenenghuiduanzanzhongduan` -> expected `系统升级期间服务可能会短暂中断`, top1 `系统升级期间服务可能会短暂终端`, pool=10
- `homo-24` [long_sentence_ctx] `zhegexiangmudijindubiyuanjihuamanleliangtian` -> expected `这个项目的进度比原计划慢了两天`, top1 `这个项目递进杜比原计划满了两天`, pool=10
- `homo-28` [long_sentence_ctx] `mingtianshangwushidianyouyigezhongyaodekehuhuiyi` -> expected `明天上午十点有一个重要的客户会议`, top1 `明天上午试点有一个重要的客户会议`, pool=10
- `homo-29` [long_sentence_ctx] `qingbazhefenwenjiandayinsanfendaidaohuiyishi` -> expected `请把这份文件打印三份带到会议室`, top1 `请把这份文件打印三分带到会议室`, pool=10
- `homo-33` [long_sentence_ctx] `zhegeceshiyonglifugailetongyinziheyingwenhunshudechangjing` -> expected `这个测试用例覆盖了同音字和英文混输的场景`, top1 `这个测试用例覆盖了同音字和英文混熟的场景`, pool=10
- `homo-34` [long_sentence_ctx] `yonghufankuishuochangjushurudezhunquelvhaiyoutishengkongjian` -> expected `用户反馈说长句输入的准确率还有提升空间`, top1 `用户反馈说唱拘束入的准确率还有提升空间`, pool=10
- `homo-37` [long_sentence_ctx] `zhegejiekoufanhuideshujugeshixuyaotiaozheng` -> expected `这个接口返回的数据格式需要调整`, top1 `这个借口返回的数据格式需要调整`, pool=10
- `homo-38` [long_sentence_ctx] `wendangxiedehenqingchudanshibuzhouyoudianduo` -> expected `文档写得很清楚但是步骤有点多`, top1 `文档写的很清楚但是步骤有点多`, pool=10
- `homo-42` [long_sentence_ctx] `womenyuehaozhouliuxiawuliangdianzaikafeiguanjianmian` -> expected `我们约好周六下午两点在咖啡馆见面`, top1 `我们越好周六下午亮点在咖啡馆见面`, pool=10
- `homo-43` [long_sentence_ctx] `zhebudianyingdejuqingbiwoxiangxiangdeyaojingcai` -> expected `这部电影的剧情比我想象的要精彩`, top1 `这不电影的剧情比我想象的要精彩`, pool=10
- `homo-47` [long_sentence_ctx] `zhegejijiedeliuganbijiaoyanzhongzhuyifanghu` -> expected `这个季节的流感比较严重注意防护`, top1 `这个季节得流感比较严重注意防护`, pool=10
- `homo-48` [long_sentence_ctx] `tabayaoshiluozaibangongshilezhihaodengtongshihuilai` -> expected `他把钥匙落在办公室了只好等同事回来`, top1 `他把钥匙落在办公室乐至号灯同时回来`, pool=10
- `typo2-02` [pinyin_typo] `znogguo` -> expected `中国`, top1 `总过`, pool=10
- `typo2-04` [pinyin_typo] `zhonggou` -> expected `中国`, top1 `中冓`, pool=10
- `typo2-05` [pinyin_typo] `niho` -> expected `你好`, top1 `霓虹`, pool=10
- `typo2-09` [pinyin_typo] `beijin` -> expected `北京`, top1 `被禁`, pool=10
- `typo2-12` [pinyin_typo] `guangzou` -> expected `广州`, top1 `光走`, pool=10
- `typo2-14` [pinyin_typo] `jintiantianqihenha` -> expected `今天天气很好`, top1 `今天天气很哈`, pool=10
- `typo2-15` [pinyin_typo] `mingtianjia` -> expected `明天见`, top1 `明天家`, pool=10
- `abbr2-02` [abbreviation] `sh` -> expected `上海`, top1 `是`, pool=10
- `abbr2-09` [abbreviation] `yx` -> expected `邮箱`, top1 `一些`, pool=10
- `mixed2-03` [mixed] `wozaidockerlitianjiapeizhi` -> expected `我在DOCKER里添加配置`, top1 `我在东出口而立添加配置`, pool=10
- `mixed2-12` [mixed] `zaiWINDOWSxiuanzhuangruanjian` -> expected `在WINDOWS下安装软件`, top1 `在WINDOWS修安装软件`, pool=10
- `mixed2-14` [mixed] `TAOBAOshangmaidedongxi` -> expected `TAOBAO上买的东西`, top1 `TAOBAO上卖的东西`, pool=2
- `mixed2-15` [mixed] `zhegeIPdizhizhiduoshao` -> expected `这个IP地址是多少`, top1 `这个IP地址值多少`, pool=10
- `punct2-01` [punctuation] `hao,` -> expected `好，`, top1 `好，`, pool=0
- `punct2-02` [punctuation] `shi.` -> expected `是。`, top1 `是。`, pool=0
- `punct2-03` [punctuation] `women!` -> expected `我们！`, top1 `我们！`, pool=0
- `punct2-04` [punctuation] `ni?` -> expected `你？`, top1 `你？`, pool=0
- `punct2-05` [punctuation] `zaijian.` -> expected `再见。`, top1 `再见。`, pool=0
- `punct2-06` [punctuation] `xiexie,` -> expected `谢谢，`, top1 `谢谢，`, pool=0
- `punct2-07` [punctuation] `duibuqi.` -> expected `对不起。`, top1 `对不起。`, pool=0
- `punct2-08` [punctuation] `meiguanxi.` -> expected `没关系。`, top1 `没关系。`, pool=0

Total recall@10 misses: 44 / 192
