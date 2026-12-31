# M2 rerank evaluation (eval-v2, 10-candidate pool)

## Split summary (ALL scored categories)

| split | rime | emoji_filter | lm_4m | lm_31m |
|---|---|---|---|---|
| baseline | 23/29 (0.793) | 23/29 (0.793) | 23/29 (0.793) | 23/29 (0.793) |
| dev | 55/67 (0.821) | 56/67 (0.836) | 56/67 (0.836) | 55/67 (0.821) |
| test | 74/96 (0.771) | 74/96 (0.771) | 74/96 (0.771) | 74/96 (0.771) |

Recall@10 (candidate pool ceiling; independent of rerank):

- dev+test: 123/163 (0.755) | 123/163 (0.755) | 123/163 (0.755) | 123/163 (0.755)

## By category (dev+test)

| category | n | rime | emoji_filter | lm_4m | lm_31m |
|---|---|---|---|---|---|
| abbreviation | 17 | 14/17 | 15/17 | 15/17 | 14/17 |
| idiom | 20 | 20/20 | 20/20 | 20/20 | 20/20 |
| long_sentence | 0 | 0/0 | 0/0 | 0/0 | 0/0 |
| long_sentence_ctx | 50 | 31/50 | 31/50 | 31/50 | 31/50 |
| mixed | 18 | 14/18 | 14/18 | 14/18 | 14/18 |
| pinyin_typo | 30 | 22/30 | 22/30 | 22/30 | 22/30 |
| proper_noun | 20 | 20/20 | 20/20 | 20/20 | 20/20 |
| punctuation | 8 | 8/8 | 8/8 | 8/8 | 8/8 |
| short_ambiguous | 0 | 0/0 | 0/0 | 0/0 | 0/0 |
| stability | 0 | 0/0 | 0/0 | 0/0 | 0/0 |

## Hyper-parameters (selected on dev only)

- `lm_4m`: alpha=0.5, lambda=4.0
- `lm_31m`: alpha=0.5, lambda=4.0

## Changes vs emoji_filter baseline

### lm_4m: fixed=0 regressed=0

### lm_31m: fixed=1 regressed=2
- FIXED `abbr-02` [abbreviation] `zg` -> `中国` (rank now 4)
- REGRESSED `short-05` [short_ambiguous] `xiexie` -> `谢谢` (top1 now `写写`)
- REGRESSED `abbr2-04` [abbreviation] `sz` -> `深圳` (top1 now `设置`)
