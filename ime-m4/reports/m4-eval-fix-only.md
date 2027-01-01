# M4 eval (fix-only)

| 状态 | 结果 |
|---|---|
| M3 ref (eval-v2.1) | baseline 28/29 | dev 60/67 | test 82/96 | **dev+test 142/163 (0.8712)** |
| candidate | baseline 28/29 | dev 60/67 | test 84/96 | **dev+test 144/163 (0.8834)** |

- fixed vs M3 (2): typo2-02, typo2-15
- regressed vs M3 (0): none
- probe top1 changed: 2; top5-only: 0 (of 132)
  - PROBE TOP1 `znogguo` (p_fail_znogguo): `['总过', '纵谷', '总']` -> `['中国', '总过', '纵谷']`
  - PROBE TOP1 `mingtianjia` (p_fail_mingtianjia): `['明天家', '明添加', '明天']` -> `['明天见', '明天家', '明添加']`
- FIXED `typo2-02` [pinyin_typo/test] `znogguo` -> `中国`
- FIXED `typo2-15` [pinyin_typo/test] `mingtianjia` -> `明天见`
