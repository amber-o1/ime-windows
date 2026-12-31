# M2 rule/generation fixes evaluation

- patch: `fix/rime_ice.custom.yaml`; cases scored: 192 (11 association skipped)

| split | n | baseline pass | patched pass | baseline recall@10 | patched recall@10 |
|---|---|---|---|---|---|
| baseline | 29 | 23 (0.793) | 25 (0.862) | 25 | 26 |
| dev | 67 | 55 (0.821) | 58 (0.866) | 53 | 58 |
| test | 96 | 74 (0.771) | 76 (0.792) | 70 | 76 |
| dev_test | 163 | 129 (0.791) | 134 (0.822) | 123 | 134 |

- emoji/symbol slots in top5: 38 -> 0

- fixed: abbr2-17, mixed2-14, typo-01, typo-02, typo2-05, typo2-09, typo2-14
- regressed: none

- FIXED `abbr2-17` [abbreviation] `xx` -> `学习` (top1 `谢谢`, rank 4)
- FIXED `mixed2-14` [mixed] `TAOBAOshangmaidedongxi` -> `TAOBAO上买的东西` (top1 `TAOBAO上卖的东西`, rank 2)
- FIXED `typo-01` [pinyin_typo] `nihap` -> `你好` (top1 `你好`, rank 1)
- FIXED `typo-02` [pinyin_typo] `zhonggu` -> `中国` (top1 `中国`, rank 1)
- FIXED `typo2-05` [pinyin_typo] `niho` -> `你好` (top1 `你好`, rank 1)
- FIXED `typo2-09` [pinyin_typo] `beijin` -> `北京` (top1 `北京`, rank 1)
- FIXED `typo2-14` [pinyin_typo] `jintiantianqihenha` -> `今天天气很好` (top1 `今天天气很好`, rank 1)
