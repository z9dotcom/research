Dataset: HC3 reddit_eli5 (first 4 MB of Hello-SimpleAI/HC3); split: TEST (odd row positions, held out); max: 1.0 per 100 words; allow: 2.

Rows in TEST: 664; unparseable lines dropped: 1. Answers under 50 words are not scored: human 824, ChatGPT 1.

## Test by length bucket (max 1.0, allow 2)

| Bucket | Human n | Human fail | Human mean density | ChatGPT n | ChatGPT flag | ChatGPT mean density |
|---|---|---|---|---|---|---|
| 50-99 | 586 | 0.5% (3/586) | 0.16 | 14 | 7.1% (1/14) | 0.66 |
| 100-199 | 366 | 0.5% (2/366) | 0.12 | 417 | 24.7% (103/417) | 1.15 |
| 200-399 | 160 | 3.8% (6/160) | 0.17 | 232 | 32.8% (76/232) | 0.92 |
| 400+ | 56 | 0.0% (0/56) | 0.12 | 0 | — | — |
| All | 1168 | 0.9% (11/1168) | 0.15 | 663 | 27.1% (180/663) | 1.06 |

## Old rule (allowance 0, density only) side by side with allow 2

| Bucket | Human fail, allow 2 | Human fail, allow 0 (old) | ChatGPT flag, allow 2 | ChatGPT flag, allow 0 (old) |
|---|---|---|---|---|
| 50-99 | 0.5% (3/586) | 6.3% (37/586) | 7.1% (1/14) | 28.6% (4/14) |
| 100-199 | 0.5% (2/366) | 6.0% (22/366) | 24.7% (103/417) | 61.4% (256/417) |
| 200-399 | 3.8% (6/160) | 3.8% (6/160) | 32.8% (76/232) | 32.8% (76/232) |
| 400+ | 0.0% (0/56) | 0.0% (0/56) | — | — |
| All | 0.9% (11/1168) | 5.6% (65/1168) | 27.1% (180/663) | 50.7% (336/663) |

## Haiku 5.5 held-out sample (40 answers, not cleaned, all scored; 183-235 words)

| Rule | Haiku flag | Haiku mean density |
|---|---|---|
| allow 2 | 0.0% (0/40) | 0.07 |
| allow 0 (old) | 0.0% (0/40) | 0.07 |
