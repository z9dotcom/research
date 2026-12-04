# Calibrating the writing checker

z9's writing mode gates every rewrite with `z9/scripts/tells.py`. This folder sets that gate the way Google DeepMind's SynthID-Text paper sets its detector threshold (Dathathri et al., *Nature* 634, 818–823, 2024, Methods, "Detectability metric"): choose the threshold on known human text so that a fixed share of it (1%) is wrongly flagged, then report results on data the threshold never saw. The paper also notes that longer texts carry more evidence, so the results here are broken down by length.

## Data

- Human and ChatGPT answers: HC3 (Guo et al., arXiv 2301.07597, CC BY-SA 4.0), `reddit_eli5` config. The human answers are Reddit "Explain Like I'm Five" answers written before ChatGPT existed. The ChatGPT answers respond to the same questions and date from December 2022 to January 2023. The harness uses the first 4 MB of the file (1,328 questions). `fetch_hc3.sh` downloads it into `data/`, which is not committed.
- Fresh model answers: `samples/haiku-5.5/`, 40 answers by Claude Haiku 5.5 written on 4 December 2026 to the questions in `samples/questions.json` (every 33rd question of the same file; those 40 questions come from HC3 and are shared under CC BY-SA 4.0). The model was asked to answer in its normal style with no style rules. These were held out: nothing was tuned on them.

## Method

1. HC3 text is tokenised with spaces before punctuation, so `calibrate.py` undoes that first. Answers under 50 words are skipped.
2. The questions are split in two: even positions are the dev half and odd positions are the test half. No question appears in both.
3. On the dev half, `--sweep` reports the human fail rate for score allowances 0–4 at a density limit of 1.0. Allowance 2 was the most lenient setting that kept human fails under 1% (0.9%, 10 of 1,158). Allowance 0 is the old density-only rule.
4. `--mine` lists 3–5 word phrases that appear in at least 2% of the dev half's ChatGPT answers and at least 10 times as often as in its human answers. Four stock phrases from that list were added to the checker (`there are a few reasons why`, `so in short`, `if you have any other questions`, and the general form of `it's also important to note`). Topic phrases such as "is a type of" were left out.
5. The default mode reports the final rule on the test half and the Haiku sample, and writes `results.md` and `results.json`.

Two other changes came from the same data. Typed double hyphens no longer count as em dashes: in the human answers they outnumbered real em dashes 68 to 9, and models write the "—" character. And a score of 2 or less now passes at any length, because one stock phrase in 120 words is a density of 1.7.

## Results on the held-out half

| Rule | Human answers wrongly failed | ChatGPT answers flagged | Haiku 5.5 answers flagged |
|---|---|---|---|
| Old: density ≤ 1.0 only | 5.6% (65 of 1,168) | 50.7% (336 of 663) | 0 of 40 |
| New: density ≤ 1.0 or score ≤ 2 | 0.9% (11 of 1,168) | 27.1% (180 of 663) | 0 of 40 |

By length, the new rule fails 0.5% of human answers of 50–99 words, 0.5% at 100–199, 3.8% at 200–399 (6 of 160), and 0% at 400+ (56 answers). Full tables are in `results.md`.

## What this shows and what it doesn't

- The new gate rarely fails ordinary human writing, so the editor won't "fix" text that was fine.
- It catches about a quarter of 2022-era ChatGPT answers and none of the 40 answers from a current model, which averaged 0.07 tells per 100 words. The checker finds stock phrasing, which old chatbots used heavily and current models mostly avoid unprompted. It is not a detector of AI writing, and a clean score says nothing about who wrote a text.
- The 1% target held overall on the test half (0.9%) but not in every length band: 200–399 words came out at 3.8% on 160 answers. The 400+ band has only 56 human answers and no ChatGPT answers.
- The human answers are informal forum writing. Formal prose such as essays, reports and docs may score differently.
- The T5 benchmark keeps its own frozen copy of the original checker, so its results are unaffected.

## Reproduce

```bash
bash benchmarks/calibration/fetch_hc3.sh
```

```bash
python3 benchmarks/calibration/calibrate.py --sweep
```

```bash
python3 benchmarks/calibration/calibrate.py
```

`python3 benchmarks/calibration/calibrate.py --mine` prints the phrase list from step 4.
