# M3 eval (ta-guo-gou)

| clean rime | baseline 23/29 | dev 55/67 | test 74/96 | **dev+test 129/163 (0.7914)** |
| M2 patch | baseline 25/29 | dev 58/67 | test 76/96 | **dev+test 134/163 (0.8221)** |
| M3 patch | baseline 27/29 | dev 58/67 | test 79/96 | **dev+test 137/163 (0.8405)** |

- fixed vs M2 (5): abbr-01, abbr-02, abbr2-02, abbr2-09, typo2-04
- regressed vs M2 (0): none
- probe top1 changed: 6; probe top5-only changed: 1 (of 100)
  - PROBE TOP1 `gou` (p_gou): `['够', '狗', '构']` -> `['过', '国', '果']`
  - PROBE TOP1 `sh` (p_sh_input): `['是', '说', '上']` -> `['上海', '是', '说']`
  - PROBE TOP1 `yx` (p_yx_input): `['一些', '影响', '游戏']` -> `['邮箱', '一些', '影响']`
  - PROBE TOP1 `nh` (p_nh_input): `['女孩', '你会', '你回']` -> `['你好', '女孩', '你会']`
  - PROBE TOP1 `zg` (p_zg_input): `['这个', '整个', '最高']` -> `['中国', '这个', '整个']`
  - PROBE TOP1 `zhonggou` (p_fail_zhonggou): `['中冓', '中', '种']` -> `['中国', '种过', '中过']`
  - probe top5 `nihap` (p_nihap): ['你好', '你会安排', '你好啊平', '你哈皮', '你好啊朋友'] -> ['你好', '你会安排', '你哈皮', '你好啊平', '你好啊朋友']
- FIXED `abbr-01` [abbreviation/baseline] `nh` -> top1 `你好`
- FIXED `abbr-02` [abbreviation/baseline] `zg` -> top1 `中国`
- FIXED `abbr2-02` [abbreviation/test] `sh` -> top1 `上海`
- FIXED `abbr2-09` [abbreviation/test] `yx` -> top1 `邮箱`
- FIXED `typo2-04` [pinyin_typo/test] `zhonggou` -> top1 `中国`
