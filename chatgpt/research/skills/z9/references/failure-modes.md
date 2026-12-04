# Failure modes and fixes

The usual ways z9 goes wrong, how to spot them, and what to do. Skim before a big run.

| # | Failure | Symptom | Prevention | Fix |
|---|---|---|---|---|
| 1 | **Vague brief** | Worker builds the wrong thing, picks its own conventions, asks nothing and guesses | Five-part brief (Goal, Context, Scope, Deliverable, Check); paste interfaces | Rewrite the brief, not just the request; check sibling briefs for the same gap |
| 2 | **File collisions** | Two builders edit the same file; one overwrites the other; merge mess | Explicit owned-files lists; shared files reserved for you | Re-apply the lost change yourself; tighten ownership for the next wave |
| 3 | **Incompatible parallel inventions** | Each builder defines its own `User` type or helper | Foundations first (you or wave 1); paste signatures into every brief | Pick one, refactor the others to it at integration |
| 4 | **Fake green** | "Tests pass" but they don't, or tests were weakened to pass | Require exact commands and output; rerun checks yourself | Reject; re-dispatch with "do not modify tests except to add cases" |
| 5 | **Hallucinated API / option** | Calls a function or flag that doesn't exist in this version | Tell workers the library versions; require a check that compiles/runs | Fix or re-dispatch with the correct API quoted from docs |
| 6 | **Fabricated or misread sources** | URL doesn't resolve, or the page doesn't say what's claimed | Brief says "re-open each key source and confirm"; never invent | Downgrade to unverified; raise scrutiny for that wave; follow-up researcher |
| 7 | **Echo-chamber evidence** | Five sources agree because they all copy one press release | Source tiers; "independent" defined in brief | Trace to the original; count it once |
| 8 | **Confirmation bias** | Research converges on the first option found | Devil's-advocate researcher on the frontrunner | Run one before synthesizing |
| 9 | **Lane drift** | Researchers overlap; same facts gathered three times | Name the other lanes in every brief | Deduplicate; tighten lanes next round |
| 10 | **Scope creep** | Worker "improves" unrelated code | "Nothing outside scope" + owned files | Revert unrelated changes |
| 11 | **Over-fanning** | Too many workers; verification gets shallow; context floods | ≤ ~8 per wave; waves with verification in between | Pause, verify what you have, run the rest as a later wave |
| 12 | **Under-fanning / pointless fan-out** | Spawning agents for a 3-step task; slower and pricier than doing it | The "z9 or just do it?" check | Just do it yourself |
| 13 | **Context flood** | Your context fills with raw worker output; you lose the plan | Summaries with pointers; plan ledger; early compaction | Restate the ledger compactly; compact |
| 14 | **Retry loop** | Same subtask fails over and over on Luna | Two strikes then escalate | Escalate to Sol (high effort) with the history, or do it yourself |
| 15 | **Pieces pass, whole fails** | Every builder green, combined build broken | Integration step with full suite | Fix at integration; add a cross-piece test |
| 16 | **Hidden baseline failures** | Pre-existing failing tests blamed on workers, or "fixed" by deletion | Record baseline before starting | Compare against baseline; restore deleted tests |
| 17 | **Unchecked forwarding** | Worker summary pasted to the user as the answer | The final gate in `verification.md` | Verify, then write the answer yourself |
| 18 | **Stale facts** | Old prices, versions or benchmarks presented as current | Time window in research briefs; dates on claims | Re-check against primary sources; date the claims |

## Warning signs mid-run

- A worker report with no commands run, or no sources → treat the whole report as unverified.
- Unusually fast "done" on a hard subtask → read the diff carefully.
- Several workers asking the same question or making the same assumption → your shared context block is missing something; fix it for the next wave.
- You're spending more tokens fixing worker output than the work itself would cost → stop delegating that kind of subtask; do it yourself or escalate.
