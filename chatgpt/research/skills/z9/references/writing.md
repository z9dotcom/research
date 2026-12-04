# Writing mode: remove the tells of machine-written prose

Use this when the user wants text to read like careful human writing: a draft, a README, an email, docs, a report. The job is a style edit: plain words, no stock phrases, no formulaic structure, and **every fact kept**.

**What it is not.** It is not a tool for beating AI detectors or stripping watermarks, and its checker is not a detector. Google DeepMind's SynthID-Text (*Nature*, 23 Oct 2024, https://doi.org/10.1038/s41586-024-08025-4) detects a statistical watermark built into one model's own output. It does not judge style, and the paper notes that edits and paraphrasing weaken the watermark. If the user's school, employer or publisher requires disclosure of AI help, editing the style doesn't change that, so say so if it comes up.

## The checker

If the surface can't run scripts (ChatGPT chat without a code tool), apply the tells list below by hand and say the gate wasn't run.


`scripts/tells.py` in this skill (installed at `~/.agents/skills/z9/scripts/tells.py`) is deterministic, uses the standard library only, and runs in milliseconds.

```
python3 <skill>/scripts/tells.py draft.md                            # list tells, density per 100 words
python3 <skill>/scripts/tells.py --compare original.md draft.md --max 1.0   # the gate
```

The gate passes when the style is clean (at most 1.0 tells per 100 words, or a total tell score of 2 or less), no fact from the original is missing (numbers, dates, money, versions, URLs, code spans, multi-word names), and the length is 60–110% of the original. `--allow 0` drops the score allowance and judges by density alone.

**How the gate was set.** It uses the calibration method from the SynthID-Text paper. The threshold is chosen on known human text so that about 1% of it is wrongly flagged, and then checked at different lengths, because short texts carry less evidence. The data is HC3: Reddit "Explain Like I'm Five" answers written before ChatGPT existed, plus ChatGPT's answers to the same questions. The allowance was chosen on one half of the questions and tested on the other half:

| Held-out half (answers of 50+ words) | Human answers wrongly failed | ChatGPT answers (Dec 2022) flagged |
|---|---|---|
| Old rule (density only) | 5.6% (65 of 1,168) | 50.7% (336 of 663) |
| Current rule (score allowance 2) | 0.9% (11 of 1,168) | 27.1% (180 of 663) |

The same rule flagged 0 of 40 fresh answers from Claude Haiku 5.5, which averaged 0.07 tells per 100 words. Current models rarely use these stock phrases unprompted. So this is a style checker, not a detector, and a clean score says nothing about who wrote a text. The full method, data and per-length numbers are in the repo's `benchmarks/calibration/`.

## The loop

1. **Baseline.** Copy the original aside (`original.md`) and run the checker on it.
2. **Rewrite** the flagged spots, then read the whole piece once for flow. Fix causes, not just matches: delete a stock phrase instead of swapping in a synonym.
3. **Gate.** Run `--compare original.md draft.md --max 1.0`. Fail: fix exactly what it names and re-run. Stop after 3 rounds and report what still fails.
4. **Read it aloud in your head.** The checker can't judge rhythm or sense. Make sure every sentence still says what the original meant.

**Routing.** One document that fits in one context: the fast path, with **one** `z9_editor` subagent (`gpt-6-luna`) running the loop, and you running the gate once at the end. A long document: one `z9_editor` per section or chapter, spawned in parallel, then you run the gate on the joined result and smooth the seams. Escalate a section that fails twice to `z9_specialist` (`gpt-6.2-sol`).

## Tells and fixes

Grouped as in Wikipedia's "Signs of AI writing" guide and word-frequency studies (sources below). One tell means little; a cluster is what reads as machine-made.

**Vocabulary.** delve, tapestry, testament, realm, pivotal, intricate, meticulous, underscore, showcase, foster, leverage, robust, seamless, vibrant, bustling, nestled, embark, multifaceted, myriad, plethora. Fix: use the plain word (*look at*, *shows*, *careful*, *strong*), or name the concrete thing the abstract noun stands for.

**Stock phrases.** "In today's fast-paced world", "when it comes to", "plays a pivotal role", "a testament to", "it's worth noting that", "whether you're X or Y", "let's dive in", "in conclusion", "despite these challenges". Fix: delete the phrase and start with the actual point.

**Copula dodges.** "serves as", "stands as", "boasts", "features" where *is* or *has* would do. Fix: use *is* or *has*.

**Structure.**
- Negative parallelism ("It's not just X, it's Y", "not only X but also Y"): say the claim directly.
- Forced groups of three: keep only the items that are true and needed.
- Signpost openers ("Moreover,", "Furthermore,", "Notably,", "Ultimately,"): cut them or use a real connective.
- Participle tails (", highlighting its importance"): delete, or state the specific consequence.
- Summary closers that repeat the paragraph: cut them.

**Punctuation and formatting.** Stacks of em dashes (keep about one per 200 words; use commas, colons, parentheses or full stops; only the "—" character counts, since a typed `--` is a common human habit), bold labels inside running prose, emoji bullets, chatbot residue ("Here are several…", "I hope this helps").

**Vague attribution and puffery.** "Experts say", "studies show", "widely regarded", "breathtaking", "world-class". Fix: name the source, give the number, or cut.

## Rules

- Keep every fact, figure, name, date, link and code span exactly. If a sentence must go, its facts move to a neighbouring sentence.
- Keep the author's format (headings, lists, code blocks) and voice. Edit the prose; don't redesign the document.
- Don't add typos, slang, fake anecdotes or invented opinions to "sound human". Careful human writing is plain and specific, not sloppy.
- Prefer cutting to replacing. Most tells are filler.
- Vary sentence length because the content calls for it, not to a formula.

## Sources

- Wikipedia, "Signs of AI writing" (WikiProject AI Cleanup): https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing. This guide paraphrases its categories; no text is copied.
- Kobak et al., "Delving into ChatGPT usage in academic writing through excess vocabulary": https://arxiv.org/abs/2406.07016. "delves" appeared about 28× more often than expected in 2024 PubMed abstracts.
- Kousha & Thelwall: https://arxiv.org/abs/2509.09596. Large rises from 2022 to 2024–25 for *delve*, *underscore*, *intricate* and *meticulous*.
- Dathathri et al. (Google DeepMind), "Scalable watermarking for identifying large language model outputs", *Nature* 634, 818–823 (2024): https://doi.org/10.1038/s41586-024-08025-4. Its Methods section sets the detector's threshold from the top 1% of scores on unwatermarked text and notes that longer texts carry more evidence. The gate above borrows that calibration method.
- Guo et al., "How Close is ChatGPT to Human Experts? Comparison Corpus, Evaluation, and Detection" (HC3 dataset, CC BY-SA 4.0): https://arxiv.org/abs/2301.07597. It was used for calibration. The z9 repo includes 40 of its questions, credited under that license, and none of its answers.
