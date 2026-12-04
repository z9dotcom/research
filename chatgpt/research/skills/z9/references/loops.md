# Harness and loops

z9 is a small harness around the model: explicit states, budgets, gates and a memory of what worked. This file defines every loop the skill runs, when each one stops, and how runs get better over time.

Roles used below:

| Role | Claude Code | ChatGPT / Codex |
|---|---|---|
| **Planner** (you, the main session) | Opus 5.5 | the main session's model — Sol (`gpt-6.2-sol`) at high effort or the strongest model you have |
| **Worker** (volume) | Haiku | Luna (`gpt-6-luna`) |
| **Specialist** (escalation) | Sonnet | Sol (`gpt-6.2-sol`) at high effort |

## Contents
1. The run loop (state machine)
2. The plan ledger
3. Budgets and stop conditions
4. Inner loops
5. The self-improvement loop (across runs)
6. Self-improving prompts (inside briefs)
7. Pre-screen reviewers for big waves

---

## 1. The run loop

```
 ┌─► RECALL ─► FRAME ─► PLAN ─► DISPATCH ─► VERIFY ──pass──► INTEGRATE ─► RETRO ─► done
 │                         ▲                    │
 │                         │                  fail
 │                         └──── REPAIR ◄───────┘   (re-brief · escalate · fix directly)
 └──────────────── lessons from earlier runs feed RECALL ◄────────────── RETRO writes them
```

| State | Do | Exit when |
|---|---|---|
| **RECALL** | Read `.z9/lessons.md` in the project and `~/.z9/lessons.md` if they exist. Pick out the lessons that apply to this task. | You know which lessons apply (often none). |
| **FRAME** | Define the real goal, "done", constraints, how success is checked. Ask the user one question only if a missing fact would waste the run. | "Done" is written down and checkable. |
| **PLAN** | Split into subtasks, assign owners/lanes and models (see routing in `models-and-cost.md`), order into waves, set budgets. Apply recalled lessons. | Ledger exists; every subtask has a Check. |
| **DISPATCH** | Launch the wave's workers in one message with full briefs. | All workers of the wave reported. |
| **VERIFY** | Gate every report (`verification.md`). | Each subtask is *verified* or *failed*. |
| **REPAIR** | For each failed subtask, pick the cheapest correct fix (fix directly / correction brief / escalate). Update the shared brief context if the failure is a pattern. | Back to DISPATCH (or done directly). |
| **INTEGRATE** | Merge, run full checks, write the synthesis/report. | Final gate passed. |
| **RETRO** | Record lessons (section 5). | Lessons file updated, or "no new lessons". |

Move forward only when a state's exit condition holds. If you notice you skipped one, go back — the gates are what make the cheap workers safe to use.

## 2. The plan ledger

Keep a compact ledger in your messages and update it after each state change. It is what lets a long run survive compaction and lets the user see progress.

```
Z9 LEDGER — goal: <one line> — done = <check>
| # | subtask              | owner/lane        | model  | wave | tries | status    |
|---|----------------------|-------------------|--------|------|-------|-----------|
| 1 | API endpoints        | builder · src/api | worker | 1    | 1     | verified  |
| 2 | UI bell + list       | builder · src/ui  | worker | 1    | 2     | repairing |
| 3 | Seed + fixtures      | builder · prisma  | worker | 1    | 1     | verified  |
budget: waves 1/4 · retries used 1 · escalations 0
```

Statuses: planned → dispatched → verified | failed → repairing → escalated → verified | done-by-planner | dropped (with reason).

## 3. Budgets and stop conditions

Set these in PLAN and show them in the ledger. Defaults:

| Budget | Default | When hit |
|---|---|---|
| Waves per run | 4 | Stop dispatching; integrate what's verified; report what's left. |
| Worker tries per subtask | 2 | Escalate to the specialist. |
| Specialist tries per subtask | 1 | Planner does it directly, or reports it as blocked with the reason. |
| Research follow-up rounds | 2 | Synthesize with uncertainty stated. |
| Workers per wave | 6–8 | Split into another wave. |
| Worker self-fix iterations | 3 | Worker reports the failure honestly. |

Stop early (and report) when: the user's goal is met; the remaining work needs a decision only the user can make; the same failure repeats after escalation; or cost is clearly outrunning value (say so and propose a smaller scope). Never loop silently — every extra round should be visible in the ledger.

## 4. Inner loops

**Worker self-check loop** (inside every brief): *do → run the Check → if it fails, fix within scope → re-check*, at most 3 iterations, then report honestly. Put this sentence in briefs: "Iterate until the Check passes or you've tried 3 fixes; then report exactly what fails."

**Verify–repair loop** (planner): verify → classify failure (slip / misunderstanding / capability) → slip: fix directly; misunderstanding: rewrite the brief; capability: escalate. Each pass increments `tries` in the ledger.

**Brief refinement loop** (between waves): after each wave, ask: *did two or more workers make the same mistake or the same assumption?* If yes, the shared context block is missing something — patch it before the next wave and note the patch in the ledger. This is the fastest way quality improves within one run.

**Research deepening loop**: claims table → find conflicts and gaps that would change the answer → narrow follow-up researchers → re-grade → stop per the budget or when the recommendation can't flip.

**Integration loop**: full check fails after merge → locate the culprit subtask (bisect by reverting pieces if needed) → targeted repair → full check again.

## 5. The self-improvement loop (across runs)

z9 keeps a short memory of what worked so each run starts smarter.

**Where:**
- `.z9/lessons.md` in the project — lessons about this codebase or topic (test quirks, conventions workers keep missing, flaky commands).
- `~/.z9/lessons.md` in the home folder — lessons about running z9 itself (brief patterns, routing corrections) that apply everywhere.

The first time you create either file, tell the user in one line where it is and that they can edit or delete it. If the environment has no persistent files (e.g. a web chat), keep the lessons in the conversation and offer them to the user at the end instead.

**RETRO (end of every run, 30 seconds of work):** write 0–5 lessons. A lesson is worth keeping only if it would change a future decision. Format:

```
- [2026-12-04] [routing] Luna failed twice on Prisma migrations with relations → route schema migrations to Sol. (seen 1×)
- [2026-12-04] [brief] Builders kept using `fetch`; add "use src/lib/http.ts" to shared context for this repo. (seen 2×)
- [2026-12-04] [check] `npm test` needs `TZ=UTC` here or date tests fail. (seen 1×)
```

Tags: `routing`, `brief`, `check`, `split`, `research`, `cost`, `env`.

**Upkeep rules:**
- If a lesson already exists, bump its count instead of adding a duplicate.
- Remove lessons that turned out wrong; keep each file under ~40 lines by merging and pruning the least-used.
- Never store secrets, credentials, personal data or large pastes in lessons.

**RECALL (start of every run):** read both files, apply what's relevant (routing overrides, brief additions, check quirks), and mention in one line which lessons you applied.

**Promotion:** when a lesson reaches **3×**, it is a pattern. Propose a permanent improvement — a line in the project's `CLAUDE.md`/`AGENTS.md` z9 section, or an edit to this skill's own instructions — show the exact change, and apply it only if the user agrees. The skill improves itself, but never silently.

**Routing memory:** routing lessons override the default routing table. If Sol/Sonnet keeps succeeding first try on a task type that was escalated, keep routing that type there; if the worker model succeeds repeatedly on something you routed up, route it back down. Cheapest model that reliably passes the Check wins.

## 6. Self-improving prompts (inside briefs)

These lines make each worker check and improve its own output before you ever see it. Add the ones that fit:

- **Self-critique:** "Before reporting, list the two most likely ways your result is wrong, check each, and fix what you find."
- **Rubric check:** "Score your result against this rubric: <3–5 criteria>. Anything below 'meets' — fix it or flag it."
- **Evidence discipline (research):** "For every claim, re-open its source and confirm the exact wording supports it. Delete claims you can't support."
- **Assumption surfacing:** "List every assumption you made that the brief didn't state."
- **Confidence with reasons:** "Rate confidence high/medium/low and give the reason for anything below high."
- **Stop rule:** "If you're stuck after 3 attempts, stop and report what you tried — don't guess."

Use them in proportion: two or three per brief, chosen for the task. Don't paste all six into every brief.

## 7. Pre-screen reviewers for big waves

When a wave has more than ~6 diffs or reports, add a cheap **pre-screen** step: a worker-model reviewer reads each diff/report against its brief and the checklist in `verification.md`, and returns only the suspicious items with reasons. You still verify every load-bearing item yourself, but you look at the flagged ones first and can sample the clean ones. For high-stakes work (security, money, data loss), make the reviewer adversarial: "Your job is to find the strongest reason this is wrong."
