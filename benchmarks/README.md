# z9 benchmark

Real, auto-graded runs comparing three setups in Claude Code:

| Setup | How it was run |
|---|---|
| **z9** | Opus 5.5 main session, prompt starts with `/z9`, Haiku/Sonnet z9 agents installed |
| **Opus 5.5 alone** | same model and settings, the Skill tool disabled (so no z9) |
| **Haiku alone** | `claude-haiku-5-5`, the Skill tool disabled |

Every run is a fresh headless session (`claude -p ... --output-format json --effort high`) in an empty folder. Cost, time and per-model token use come from the session's own JSON result. A hidden grader that the session never sees scores the folder afterwards.

Results: [`results/results.md`](results/results.md). Raw per-run data: [`results/results.json`](results/results.json).

## Tasks

| Task | What the session gets | How it's graded |
|---|---|---|
| **T1 build** | a `toolkit` package with 6 stubbed modules (roman numerals, interval merging, LRU cache, slugify, money formatting, a cron parser) whose docstrings are the spec, plus 6 visible tests | 69 hidden tests |
| **T2 bug hunt** | a `shop` package (inventory, pricing, orders, reports) with 8 planted bugs that contradict its README and docstrings, plus 10 visible tests | 8 hidden bug tests + 19 hidden regression tests (a fix that breaks documented behaviour counts against it) |
| **T3 research** | 10 well-known GitHub repos; find license, main language, creation year and latest release for each, with a source | 40 facts checked against the GitHub API |
| **T4 deep research** | 10 multi-hop questions: find the right project first, page through long release lists, count releases in a year, read `go.mod`, and cross-check PyPI, crates.io and go.dev | 10 answers checked against live API ground truth |

Research answers that can change (latest releases, latest versions) are checked against snapshots taken just before and just after the runs. Neither snapshot changed during the runs.

## Reproduce

```bash
python3 benchmarks/run_bench.py --claude "$(command -v claude)" --out /tmp/z9runs --parallel 3
```

```bash
python3 benchmarks/aggregate.py /tmp/z9runs
```

`--tasks t3-research t4-deep-research` runs a subset. Refresh research ground truth with `python3 benchmarks/tasks/t4-deep-research/ground_truth.py ground_truth_after.json`. Set `GITHUB_TOKEN` if GitHub's anonymous limit of 60 calls an hour is used up; the research runs use it up quickly.

## Caveats

- **Small n.** 1–2 runs per setup per task (December 2026): z9 and Opus 2 runs each on T1, T3 and T4; 1 run each on T2. Haiku 1 run on each task. A second T2 z9 run was stopped partway through to save usage and is excluded.
- **Sized for one agent.** All four tasks fit comfortably in one agent's context, which is the case z9's own guidance says to skip. Larger jobs, where parallel workers have more to win, weren't measured.
- **Shared conditions.** Runs went 3 at a time on one machine and one account, so wall times include some contention. The conditions were the same for all setups.
- **Plain Opus isn't strictly solo.** Claude Code can spawn its own helper agents and uses a small model to read fetched web pages, so "Opus alone" also shows some Haiku usage on the research tasks.
- **Shared lessons.** z9 runs read and write the global lessons file (`~/.z9/lessons.md`), so a later z9 run could use what an earlier one learned. That is z9's self-improvement loop working as designed, but it means the z9 runs weren't fully independent.
- One grader fix after the runs: T4 originally failed the answer "fastapi (organization)" for an extra label. The grader now ignores notes in parentheses, and every run was re-graded with the same grader.
