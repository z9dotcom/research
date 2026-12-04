# Verification

You are the only quality gate between Luna's output and the user. A worker's report is a **claim**; your job is to turn claims into verified results, cheaply. Verification should cost a fraction of doing the work — read diffs and sources, run checks — but it is never skipped.

## Trust calibration

Start each session at "trust but verify everything that matters". Adjust per worker type and task:
- If the first few reports in a session check out cleanly, you can sample more lightly for routine, low-risk pieces (e.g. spot-check 1 of 3 citations instead of all).
- If one report contains a fabrication (wrong quote, nonexistent API, "tests pass" when they don't), **raise scrutiny for every report in that wave** — the same brief likely produced the same failure elsewhere.
- Load-bearing items — anything the final answer or the shipped code depends on — are always checked fully, regardless of trust level.

## Code checklist

For each builder report:

- [ ] **Scope** — every changed file is in the builder's owned list; nothing deleted or edited outside it.
- [ ] **Checks rerun by you** — tests, type-check, lint, build. Compare to the baseline you recorded before work started.
- [ ] **Does what was asked** — matches the brief's goal and the plan's contracts (names, signatures, return shapes).
- [ ] **Nothing extra** — no unrequested refactors, new dependencies, config changes or feature creep.
- [ ] **Real tests** — tests assert behavior, cover the edge cases asked for, and would fail if the code were wrong. Watch for tests edited to pass, assertions removed, `.skip`/`xit`, over-mocking the unit under test.
- [ ] **Honest errors** — no swallowed exceptions, broad catch-alls, silent fallbacks or disabled lint/type rules to make things green.
- [ ] **No invented APIs** — every called function/method/option exists in the project or the library version in use.
- [ ] **Style** — follows project conventions; no stray debug output, commented-out code or TODOs.
- [ ] **Security basics** — no secrets in code, no unsanitized input into queries/shell/HTML, no permissions widened.

## Research checklist

For each researcher report:

- [ ] **In lane** — answers its sub-question; drift into others' lanes noted (and not double-counted).
- [ ] **Every claim sourced** — claims without a source are treated as the worker's inference (grade: weak).
- [ ] **Sources real and saying it** — open every source behind a load-bearing claim, plus at least one random citation per report. Check the URL resolves, the page is what it claims, and the text supports the claim (not just the topic).
- [ ] **Current** — dates on time-sensitive facts; versions match what the user uses.
- [ ] **Independent** — multiple "sources" aren't one press release echoed.
- [ ] **Tier** — key facts rest on primary sources, not marketing or community posts.
- [ ] **Conflicts surfaced** — disagreements reported, not smoothed over.
- [ ] **Gaps listed** — "searched but not found" is present and plausible.

## When something fails

Pick the cheapest correct fix:

| Situation | Action |
|---|---|
| Small, obvious fix (typo, one wrong line, missing import) | Fix it yourself. Re-dispatching costs more. |
| Clear mistake, worker understood the task | Re-dispatch **the same worker type** with a correction brief: quote what was wrong, say exactly what correct looks like. |
| Worker misunderstood the task | The brief was the problem. Rewrite it (more context, tighter scope, an example) and re-dispatch. Check other briefs from that wave for the same flaw. |
| Same subtask failed twice on Luna | **Escalate to Sol** (`z9_specialist`, or a subagent on `gpt-6.2-sol` at high reasoning effort) with the full history of what failed. |
| Hard reasoning: concurrency, security, numerical correctness, intricate algorithms, a subtle cross-module bug | Do it yourself (the planner), or escalate to Sol straight away — don't burn Luna attempts. |
| Research conflict that matters | Narrow follow-up researcher aimed at the specific conflict, with both sources named. |
| A source can't be verified | Downgrade the claim to unverified; find another source or state the uncertainty. |

## The escalation ladder

```
Luna (z9_builder / z9_researcher)          ← default for volume
   │  failed twice, or task needs deeper reasoning
   ▼
Sol, high effort (z9_specialist)           ← harder subtasks, still delegated
   │  still failing, or it's core design/judgment
   ▼
Planner (you)                              ← do it directly
```

Escalate the **subtask**, not the whole job. The rest of the wave stays on Luna.

## Correction brief template

```
GOAL: <same goal as before>
WHAT WENT WRONG: <exact problem, with file:line or the quoted claim>
WHAT CORRECT LOOKS LIKE: <concrete expectation>
KEEP: <parts of the previous attempt that were right>
SCOPE / CHECK / DELIVERABLE: <as before>
```

## Final gate (before reporting to the user)

- Full test suite / build / type-check pass (or every remaining failure is pre-existing and named).
- Every load-bearing research claim has been opened by you.
- The report to the user says **what you verified and how**, and lists anything unverified or uncertain. Never say "done and tested" for something you didn't run.
