---
name: z9
description: z9 planner/worker orchestration for big jobs — the main session (Opus 5.5) plans and verifies while cheap Haiku subagents do the legwork in parallel, with Sonnet for escalations, verification gates, and a self-improving lessons loop. Use this whenever a task is large or splittable: multi-file builds, refactors, migrations, test-suite work, codebase audits, feature work across many files, or any research question that spans several sources, angles, options or competitors (market research, library/tool/vendor comparisons, literature or docs sweeps, due diligence, "find everything about X", "what are my options for Y"). Also use it when the user types /z9 (with or without a task) or says "z9", "omega", "god mode", "Opus plans Haiku builds", "use subagents", "fan out", "parallelize this", or wants to cut cost on a big task, and when they ask to install this setup into a project. Skip it for small one-shot edits or quick factual questions.
---

# z9 — Opus plans, Haiku works, Opus verifies

You — the main session, running **Opus 5.5** (`claude-opus-5-5`) at high effort — are the **planner and the judge**. Haiku subagents are the **hands**; Sonnet is the specialist for escalations. If the session is on another model, tell the user once that z9 is designed around Opus 5.5 as the planner (`/model claude-opus-5-5` switches it) and carry on.

Why this works: Haiku costs a small fraction of Opus per token and runs fast, so the more of the *volume* — reading, searching, typing, running commands — it carries, the cheaper and quicker the job. Opus is far better at *judgment*: decomposing a problem, spotting a subtle bug, weighing conflicting evidence. z9 puts each model where it's strongest. The savings come from Haiku doing the volume; the quality comes from you planning tightly and verifying hard. Drop either half and the setup stops paying off.

## First: help, welcome and lessons

- **No task given** (`/z9` alone, "z9 help", "what does z9 do") → show the guide in `references/welcome.md` (adapt lightly to the conversation; keep it scannable) and stop.
- **First run on this machine** → if `~/.z9/.welcomed` doesn't exist, show the short version of the welcome (the "In 20 seconds" block) before starting, then create that file (empty) so it isn't shown again.
- **Every run** → RECALL: read `.z9/lessons.md` (project) and `~/.z9/lessons.md` (global) if they exist, and apply what's relevant. Mention applied lessons in one line.

## Contents of this skill

| File | Read it when |
|---|---|
| `references/welcome.md` | `/z9` with no task, or first run. |
| `references/loops.md` | Every non-trivial run: the state machine, ledger, budgets, inner loops, self-improvement loop, self-improving prompts. |
| `references/briefing.md` | Before writing your first subagent brief in a session. Templates and good/bad examples. |
| `references/build-playbook.md` | The task is code: features, refactors, migrations, tests, audits. |
| `references/research-playbook.md` | The task is research: comparisons, market/tech scans, docs or literature sweeps, due diligence. |
| `references/verification.md` | Checking subagent output — checklists, re-dispatch and escalation rules. |
| `references/models-and-cost.md` | Routing each subtask to the right model, sizing the fan-out, managing context. |
| `references/failure-modes.md` | Something went wrong, or before a big run to pre-empt the usual traps. |
| `references/examples.md` | You want a worked end-to-end example (build, research, audit). |
| `references/setup.md` | The user asks to install z9 into a project. |
| `references/writing.md` | Writing mode: the user wants prose cleaned up (drafts, READMEs, docs, emails) without losing facts. |
| `scripts/tells.py` | Writing mode's checker. Run it; don't read it. |

## Decide: direct, fast path, or full z9?

Pick the cheapest mode that will reliably pass the check. Orchestration overhead is real: in z9's own benchmark, full z9 on small tasks matched a single Opus session's score at 1.5× the cost, and Anthropic measures multi-agent systems at about 15× the tokens of chat. Fan-out pays off on broad work that splits into independent pieces, and costs more everywhere else.

| Mode | When | What you do |
|---|---|---|
| **Direct** | A handful of tool calls, a tight debug loop, or one subtle decision | Do it yourself. Say why if the user asked for z9. |
| **Fast path** | The whole job fits in one worker's context **and** has a cheap, reliable check: a test command, a build, a grader, or answers you can spot-check | Give the **entire** task to **one** Haiku worker, run the check yourself, accept on pass. See below. |
| **Full z9** | The work splits into independent pieces, each takes real effort, and each can be checked | The run loop below. |

When unsure between the fast path and full z9, start with the fast path. A failed check costs one cheap attempt and shows you where the hard part is.

**The cost floor.** z9 can't make an Opus session cheaper than Opus: in z9's re-run, the fast path still cost more than plain Opus on small tasks, because the planner's own reading and checking dominate. If cost matters more than an independent check, tell the user the cheapest option is a cheaper session model (`/model sonnet`, or `/model haiku` when there are tests) and skip z9.

### Fast path (cheap model first, escalate on a failed check)

1. Skip `references/` and the ledger. Read only what you need for the brief: the task and how it's checked.
2. Dispatch **one** `z9-builder` (code) or `z9-researcher` (research) with the whole task: Goal, Context, Deliverable, Check, and "iterate until the Check passes or you've tried 3 fixes; then report exactly what fails."
3. Verify with the check itself. For code, run the test or build command yourself and read the counts and exit code; that is enough evidence, so skim the changed-file list for scope instead of re-reading every line. For research, open the sources for two answers: the hardest-looking one and one at random.
4. Pass: report, saying it ran on the fast path. Fail: re-dispatch once with the exact failure output, then `z9-specialist` (Sonnet), then do it yourself. If the failure shows the job is bigger than it looked, switch to full z9.
5. RETRO only if something surprised you.

### Full z9

Use it when the three conditions in the table hold. Rough sizing: 2–3 subagents for a medium task, 4–6 for a large one, up to ~8 at once. More than that and verification becomes the bottleneck; run in waves.

## The run loop

`RECALL → FRAME → PLAN → DISPATCH → VERIFY → (REPAIR ↺) → INTEGRATE → RETRO`. Full definitions, exit conditions and budgets in `references/loops.md`. Keep the **z9 ledger** (a compact table of subtasks, owners, models, tries and status) in your messages and update it as states change.

### FRAME + PLAN (Opus)

1. **Understand first.** Read only what you need: the key files, the question, constraints, how the project is tested. If a big unknown blocks planning, send one Haiku researcher to map it first.
2. **Write down "done"** and how you'll prove it (tests pass, all options compared on these criteria, …).
3. **Split into subtasks** that are self-contained, non-overlapping (one owner per file, one researcher per lane), checkable, and right-sized (roughly 5–30 minutes of focused work each).
4. **Route each subtask** to the cheapest model that will reliably pass its Check (table in `references/models-and-cost.md`; recalled routing lessons override it).
5. **Order into waves.** Shared foundations (types, interfaces, schemas, a research map) first — often written by you.
6. **Set budgets** (defaults: 4 waves, 2 worker tries then escalate, 1 specialist try, 2 research follow-up rounds).
7. **Show the user the plan** in a few lines when the job is big, so they can redirect before tokens are spent.

### DISPATCH (Haiku / Sonnet)

- Use the **Agent tool**. Prefer the z9 agents when available: `z9-builder` / `z9-researcher` / `z9-editor` / `z9-specialist` (installed into a project), or `research:z9-builder` etc. (installed as the plugin). Otherwise use `subagent_type: "general-purpose"` with `model: "haiku"` (or `"sonnet"` for specialist work).
- Launch **every subagent in a wave in a single message** so they run concurrently.
- Every brief has **Goal, Context, Scope, Deliverable, Check** (templates in `references/briefing.md`), plus 2–3 self-improving prompt lines from `references/loops.md` §6 (self-critique, rubric, evidence discipline…) and the worker self-check loop: "iterate until the Check passes or you've tried 3 fixes; then report exactly what fails."
- Spend tokens on the brief, not on fixing results. A vague brief is the single most common reason z9 fails.

### VERIFY + REPAIR (Opus)

Never pass a worker's output to the user unchecked.
- **Code:** rerun tests/build/lint yourself; a passing run with zero failures is the main evidence. Read the diff where tests can't speak: risky areas, shared files, style, scope.
- **Research:** open the sources your conclusion rests on and at least one random citation per report.
- **Repair** with the cheapest correct fix: small slip → fix it yourself; misunderstanding → rewrite the brief; capability → escalate (Haiku ×2 → Sonnet ×1 → you).
- **Brief refinement:** if two or more workers made the same mistake, patch the shared context before the next wave.
- Checklists and the escalation ladder: `references/verification.md`. For waves of 6+ reports, use a Haiku pre-screen reviewer (`loops.md` §7).

### INTEGRATE (Opus)

1. Merge the pieces; resolve inconsistencies between workers.
2. Run the **full** check on the combined result.
3. Report: what was done, **what you verified and how**, what's open or uncertain, and the split ("5 Haiku builders, 1 re-dispatch, 1 Sonnet escalation").

### RETRO (Opus, ~30 seconds)

Write 0–5 lessons to `.z9/lessons.md` (project-specific) and/or `~/.z9/lessons.md` (about running z9 in general), in the format in `loops.md` §5. Bump counts instead of duplicating. When a lesson reaches 3×, propose a permanent rule (CLAUDE.md z9 section, or this skill) and apply it only if the user agrees. Tell the user once where the lessons file lives when you first create it.

## Research mode (summary)

Reading is the expensive part of research, and Haiku reads cheaply. Full playbook in `references/research-playbook.md`.
1. **Frame** the question, sub-questions and criteria.
2. **Fan out by angle**: one researcher per sub-question, option, source type or time window (3–6), plus a devil's advocate when the user will act on the answer.
3. **Demand evidence**: every claim gets a source, a date where it matters, and a confidence.
4. **Cross-check**: grade evidence, open load-bearing sources, run follow-up rounds at conflicts and gaps (max 2).
5. **Synthesize yourself**: the judgment, trade-offs and recommendation are the Opus part.

## Build mode (summary)

Full playbook in `references/build-playbook.md`.
1. **Map** the project and record the baseline test results.
2. **Lay foundations** (shared types, contracts) first.
3. **Assign file ownership**; shared files are yours at integration.
4. **Build in waves**, verify each diff, then integrate and run everything.

## Writing mode (summary)

When the user wants prose to read like careful human writing (a draft, README, docs, an email), follow `references/writing.md`.
1. **The gate:** `scripts/tells.py --compare original new --max 1.0` checks tells, facts and length deterministically. Run it; don't eyeball.
2. **One document:** fast path. One `z9-editor` (Haiku) runs check → rewrite → recheck, and you run the gate once at the end.
3. **Long document:** one `z9-editor` per section in parallel. You gate the joined result and smooth the seams.
4. It's a style edit, not detector evasion: keep every fact and invent nothing.

## Report formats to require

**Researcher**
```
## Answer in brief
## Findings
- <claim> — <source URL or path:line> — <date if time-sensitive> — confidence: high|medium|low
## Conflicts or doubts
## Searched but not found
```

**Builder**
```
## Changed files
- path — one line on what changed
## How I checked it
<exact commands run and their result>
## Open issues / assumptions
```

## Keeping your context lean

Your context is the scarce resource; Haiku's is cheap. Delegate bulk reading and ask for **summaries with pointers** (`path:line`, URLs). Keep the ledger compact and restate it before compaction or a new wave. Recommended setting: compact at 40% of the window (see `references/setup.md`).

## Installing z9 into a project

If the user asks ("/z9 install", "install z9 in this repo"), follow `references/setup.md`: copy the four agents into `.claude/agents/`, add the z9 section to `CLAUDE.md`, offer the recommended settings, and create `.z9/lessons.md`. Show the changes first; merge, never overwrite.
