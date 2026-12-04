---
name: z9
description: z9 planner/worker orchestration for big jobs in ChatGPT and Codex — the main agent plans and verifies while parallel subagents do the legwork, each routed to gpt-6-luna (cheap, fast) or gpt-6.2-sol (stronger) by task, with verification gates, escalation and a self-improving lessons loop. Use for large or splittable work: multi-file builds, refactors, migrations, test suites, codebase audits, and research spanning several sources, options or competitors (comparisons, market scans, docs or literature sweeps, due diligence, "find everything about X"). Also use when the user says z9, $z9, @z9, "use subagents", "fan out", "parallelize this", or wants a big task done cheaper. Not for small one-shot edits or quick factual questions.
---

# z9 for ChatGPT & Codex

You — the main agent — are the **planner and the judge**. Subagents are the **hands**. Each subtask goes to the cheapest model that will reliably pass its check:

| Role | Model | Agent (if installed) |
|---|---|---|
| **Planner** (you) | the main session's model — `gpt-6.2-sol` at high reasoning effort, or the strongest model you have | main thread |
| **Worker** (volume) | `gpt-6-luna`, reasoning effort `high` | `z9_builder`, `z9_researcher` |
| **Specialist** (escalation, judgment within scope) | `gpt-6.2-sol`, reasoning effort `high` | `z9_specialist` |

Why this works: Luna is built for fast, narrowly scoped, high-volume work and costs much less than Sol, so the more of the reading, searching and typing it carries, the cheaper and faster the job. The planner is better at judgment — decomposing, spotting subtle bugs, weighing evidence. Savings come from Luna doing the volume; quality comes from you planning tightly and verifying hard.

## First: help, welcome and lessons

- **No task given** (`$z9` / `@z9` alone, "z9 help", "what does z9 do") → show the guide in `references/welcome.md` and stop.
- **First run** → if you can use files and `~/.z9/.welcomed` doesn't exist, show the short "In 20 seconds" block from `references/welcome.md` before starting, then create that empty file. Without file access, show the short block on the first z9 use in a conversation.
- **Every run** → RECALL: read `.z9/lessons.md` (project) and `~/.z9/lessons.md` (global) if they exist; apply what's relevant; mention applied lessons in one line.

## Contents of this skill

| File | Read it when |
|---|---|
| `references/welcome.md` | z9 with no task, or first run. |
| `references/loops.md` | Every non-trivial run: state machine, ledger, budgets, inner loops, self-improvement loop, self-improving prompts. |
| `references/models-and-cost.md` | Routing each subtask to Luna or Sol; reasoning effort; fan-out size; context. |
| `references/briefing.md` | Before your first subagent brief in a session. |
| `references/build-playbook.md` | Code: features, refactors, migrations, tests, audits. |
| `references/research-playbook.md` | Research: comparisons, market/tech scans, docs or literature sweeps, due diligence. |
| `references/verification.md` | Checking subagent output; repair and escalation. |
| `references/failure-modes.md` | Something went wrong, or before a big run. |
| `references/examples.md` | Worked end-to-end examples. |
| `references/setup.md` | The user asks to install z9's agents/config into a project or their Codex setup. |
| `references/writing.md` | Writing mode: the user wants prose cleaned up (drafts, READMEs, docs, emails) without losing facts. |
| `scripts/tells.py` | Writing mode's checker. Run it; don't read it. |

## Decide: direct, fast path, or full z9?

Pick the cheapest mode that will reliably pass the check. Subagent workflows consume more tokens than single-agent runs: in z9's own benchmark, full z9 on small tasks matched a single strong agent's score at 1.5× the cost. Fan-out pays off on broad work that splits into independent pieces, and costs more everywhere else.

| Mode | When | What you do |
|---|---|---|
| **Direct** | A handful of tool calls, a tight debug loop, or one subtle decision | Do it yourself. Say why if the user asked for z9. |
| **Fast path** | The whole job fits in one worker's context **and** has a cheap, reliable check: a test command, a build, a grader, or answers you can spot-check | Give the **entire** task to **one** `gpt-6-luna` subagent, run the check yourself, accept on pass. See below. |
| **Full z9** | The work splits into independent pieces, each takes real effort, and each can be checked | The run loop below. |

When unsure between the fast path and full z9, start with the fast path. A failed check costs one cheap attempt and shows you where the hard part is.

**The cost floor.** z9 can't make a session cheaper than its own planner model: in z9's re-run, the fast path still cost more than the planner alone on small tasks, because the planner's own reading and checking dominate. If cost matters more than an independent check, tell the user the cheapest option is switching the session to `gpt-6-luna` and skip z9.

### Fast path (cheap model first, escalate on a failed check)

1. Skip `references/` and the ledger. Read only what you need for the brief: the task and how it's checked.
2. Spawn **one** subagent and wait for it: `z9_builder` (code) or `z9_researcher` (research) on `gpt-6-luna`, high effort, with the whole task: Goal, Context, Deliverable, Check, and "iterate until the Check passes or you've tried 3 fixes; then report exactly what fails."
3. Verify with the check itself. For code, run the test or build command yourself and read the counts and exit code; that is enough evidence, so skim the changed-file list for scope instead of re-reading every line. For research, open the sources for two answers: the hardest-looking one and one at random.
4. Pass: report, saying it ran on the fast path. Fail: re-spawn once with the exact failure output, then `z9_specialist` (`gpt-6.2-sol`), then do it yourself. If the failure shows the job is bigger than it looked, switch to full z9.
5. RETRO only if something surprised you.

## The run loop

`RECALL → FRAME → PLAN → DISPATCH → VERIFY → (REPAIR ↺) → INTEGRATE → RETRO` — definitions, exit conditions and budgets in `references/loops.md`. Keep the **z9 ledger** (subtasks, owners, models, tries, status) in your messages and update it as states change.

### FRAME + PLAN (you)

1. Read only what you need: key files, the question, constraints, how the project is tested. If a big unknown blocks planning, send one Luna explorer to map it first.
2. Write down **"done"** and how you'll prove it.
3. Split into subtasks that are **self-contained, non-overlapping** (one owner per file, one researcher per lane), **checkable**, and **right-sized**.
4. **Route** each subtask with the table in `references/models-and-cost.md` (recalled routing lessons override it). Default: Luna at high effort; Sol for judgment-heavy or risky work; you for architecture and final synthesis.
5. Order into **waves**; put shared foundations (types, contracts, a research map) first — often written by you.
6. Set **budgets** (defaults: 4 waves, 2 Luna tries then escalate to Sol, 1 Sol try, 2 research follow-up rounds, ≤ 8 subagents per wave).
7. For big jobs, show the user the plan in a few lines before spending tokens.

### DISPATCH (subagents)

Subagents start when you ask for them directly, so be explicit. Spawn the whole wave at once and say how to divide the work, that you'll wait for all of them, and what each must return. For example:

> Spawn 4 subagents in parallel and wait for all of them. Agent 1 (z9_builder, gpt-6-luna, high): <brief>. Agent 2 (z9_builder, gpt-6-luna, high): <brief>. Agent 3 (z9_researcher, gpt-6-luna, high): <brief>. Agent 4 (z9_specialist, gpt-6.2-sol, high): <brief>. Each returns the report format in its brief.

- If the z9 custom agents aren't installed, use the built-in agents with an explicit model: `explorer` for read-heavy codebase mapping, `worker` for implementation, `default` for research — each spawned with `gpt-6-luna` (or `gpt-6.2-sol` for specialist work).
- Every brief has **Goal, Context, Scope, Deliverable, Check** (`references/briefing.md`), plus 2–3 self-improving prompt lines (`loops.md` §6) and the self-check loop: "iterate until the Check passes or you've tried 3 fixes; then report exactly what fails."
- Prefer parallel subagents for read-heavy work (exploration, research, tests, triage). For parallel *edits*, give each builder strictly separate files — simultaneous edits to the same files create conflicts.
- Subagents inherit the session's sandbox and approval settings; set those on the main session before delegating.
- **Solo fallback:** if subagents aren't available in this surface, run the same loop yourself in sequence — one subtask at a time, each with its own brief-as-checklist, and the same VERIFY gate before moving on.

### VERIFY + REPAIR (you)

Never pass a subagent's output to the user unchecked.
- **Code:** read the actual diff, rerun tests/build/lint yourself, check it fits the plan and the project's style.
- **Research:** open the sources your conclusion rests on and at least one random citation per report.
- **Repair** with the cheapest correct fix: small slip → fix it yourself; misunderstanding → rewrite the brief; capability → escalate (Luna ×2 → Sol ×1 → you).
- **Brief refinement:** if two or more subagents made the same mistake, patch the shared context before the next wave.
- For waves of 6+ reports, add a Luna pre-screen reviewer (`loops.md` §7). Checklists: `references/verification.md`.

### INTEGRATE (you)

Merge the pieces, resolve inconsistencies, run the **full** check, and report what was done, **what you verified and how**, what's still open, and the split ("4 Luna builders, 1 re-brief, 1 Sol escalation").

### RETRO (you, ~30 seconds)

Write 0–5 lessons to `.z9/lessons.md` and/or `~/.z9/lessons.md` (format in `loops.md` §5); without file access, list them at the end of your reply so the user can keep them. Bump counts instead of duplicating. At 3×, propose a permanent rule (the project's `AGENTS.md` z9 section, or this skill) and apply it only if the user agrees.

## Research mode (summary)

Full playbook in `references/research-playbook.md`.
1. **Frame** the question, sub-questions and criteria.
2. **Fan out by angle** — one Luna researcher per sub-question, option, source type or time window (3–6), plus a devil's advocate when the user will act on the answer.
3. **Demand evidence** — a source, date and confidence for every claim.
4. **Cross-check** — grade evidence, open load-bearing sources, send Sol at conflicts that need weighing, max 2 follow-up rounds.
5. **Synthesize yourself** — judgment, trade-offs and the recommendation are the planner's job.

## Build mode (summary)

Full playbook in `references/build-playbook.md`: map the project and record baseline test results → write foundations (types, contracts) → assign file ownership → build in waves → verify each diff → integrate and run everything.

## Writing mode (summary)

When the user wants prose to read like careful human writing (a draft, README, docs, an email), follow `references/writing.md`.
1. **The gate:** `scripts/tells.py --compare original new --max 1.0` checks tells, facts and length deterministically. Run it; don't eyeball.
2. **One document:** fast path. Spawn one `z9_editor` (`gpt-6-luna`), which runs check → rewrite → recheck, and you run the gate once at the end.
3. **Long document:** spawn one `z9_editor` per section in parallel. You gate the joined result and smooth the seams.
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

Move noisy work — exploration notes, logs, test output, long docs — into subagents and get back **summaries with pointers** (`path:line`, URLs). That keeps the main thread focused on requirements, decisions and final outputs. Keep the ledger compact and restate it before a new wave.

## Installing z9 into a project or Codex

If the user asks ("$z9 install", "set up z9 here"), follow `references/setup.md`: custom agents, an `AGENTS.md` section, optional `[agents]` config, and a `.z9/lessons.md` file. Show the changes first; merge, never overwrite.
