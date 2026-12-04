# Models, cost and context

## Who does what

| Role | Model | Agent | Does |
|---|---|---|---|
| **Planner / judge** | Opus 5.5 (`claude-opus-5-5`), high effort | the main session | understanding, decomposition, contracts and foundations, briefs, verification, conflict resolution, synthesis, final report |
| **Workers** | Haiku (latest; pin `claude-haiku-5-5` if you want it fixed) | `z9-builder`, `z9-researcher` | bulk reading, searching, mechanical and well-specified coding, running checks, first-pass summaries |
| **Specialist** | Sonnet (latest) | `z9-specialist` | escalations: subtasks Haiku failed twice, or that need solid reasoning but are still well-scoped |

Rule of thumb: **judgment stays with Opus, volume goes to Haiku, and Sonnet is the middle rung.**

Good Haiku work: implementing to a clear spec, writing tests in an existing style, applying migration rules across files, searching and summarizing docs, gathering sources, mapping a codebase, running and reporting checks.

Keep with Opus (or Sonnet): designing interfaces and data models, ambiguous requirements, security-sensitive code, concurrency, tricky algorithms, debugging a subtle failure, deciding between conflicting evidence, the final recommendation.

## Routing table

Route every subtask to the **cheapest model that will reliably pass its Check**. Reliability first, then cost, then speed: a cheap attempt that fails twice costs more than one Sonnet attempt.

| Subtask type | First try | Why |
|---|---|---|
| Codebase mapping, file/usage search, log or doc summarizing | Haiku | read-heavy, easy to verify |
| Web/docs research on one lane, source gathering | Haiku | volume reading; you verify sources |
| Implement to a precise spec (contract pasted, files owned) | Haiku | well-specified |
| Tests in an existing style; mechanical migrations/renames | Haiku | pattern-following |
| Running checks, triaging failures into a list | Haiku | mechanical |
| Pre-screen review of a big wave | Haiku | flags, you decide |
| Implementation needing local design choices; non-trivial debugging | Sonnet | judgment within scope |
| Security-sensitive code, concurrency, data migrations with risk | Sonnet (or you) | cost of a mistake is high |
| Resolving conflicting research evidence | Sonnet researcher, then you | needs weighing |
| Anything Haiku failed twice | Sonnet | escalation ladder |
| Contracts/architecture, final synthesis, recommendation | **Opus (you)** | the judgment z9 exists for |

**Routing lessons override this table.** If `.z9/lessons.md` or `~/.z9/lessons.md` says a task type keeps failing on Haiku in this project, start it on Sonnet; if Sonnet keeps one-shotting something trivially, try routing it back to Haiku. See `loops.md` §5.

## Why it saves money — and how much

Haiku's per-token price is a small fraction of Opus's (check the current numbers at the official pricing page, platform.claude.com/pricing — they change between model generations). Headlines like "a fortieth of the price" compare raw per-token rates. **Real savings are lower**, because:
- Opus still spends tokens planning, briefing, verifying and synthesizing.
- Some Haiku work gets redone (re-dispatches, escalations).
- Each subagent re-reads some context it needs.

z9 pays off most when the worker share of tokens is large: lots of reading (research, codebase mapping), lots of similar edits (migrations, test suites), lots of independent pieces. It pays off least on small tasks or tasks dominated by judgment — which is why SKILL.md's "direct, fast path, or full z9?" check matters.

To keep the balance right:
- Keep briefs dense: paste the 10 relevant lines, don't make every worker read the same 2,000-line file.
- Ask for summaries with pointers, not raw dumps, so your Opus context doesn't fill with worker output.
- Verify by sampling where trust is earned; verify fully where it matters (see `verification.md`).
- Fix small problems yourself instead of a full re-dispatch round trip.

### Evidence

- **z9's own benchmark** (`benchmarks/` in the repo): on four small tasks, full z9 scored the same as a single Opus session (100%) at 1.5× the cost and 1.7× the time. Haiku alone also scored 100% at about a quarter of Opus's cost. That result is why the fast path exists.
- **Anthropic** (multi-agent research system, June 2025): agents use about 4× the tokens of chat, and multi-agent systems about 15×. Token usage alone explained 80% of the performance variance on their browsing eval. https://www.anthropic.com/engineering/multi-agent-research-system
- **Google Research et al.** (arXiv 2512.08296): compared with a single agent, multi-agent setups ranged from +80.8% on decomposable work to −70.0% on sequential work. https://arxiv.org/abs/2512.08296
- **FrugalGPT** (arXiv 2305.05176): a cascade that tries cheaper models first and escalates only when an answer fails a check matched the best single model at much lower cost. z9's fast path uses the same idea with your real check (tests, a grader) as the gate.

## Effort

- **Main session:** `xhigh` is the recommended default for z9 planning/verification sessions; `high` if sessions feel slow or costly; `max` for the hardest planning (set via `/effort` or the `CLAUDE_CODE_EFFORT_LEVEL` env var — the settings file accepts up to `xhigh`).
- **Workers:** leave Haiku at its default. If you want, agent files accept an `effort:` field, but for well-briefed mechanical work extra effort rarely helps — a better brief does.

## Sizing the fan-out

| Task size | Workers per wave | Waves |
|---|---|---|
| Medium (a feature with 2–3 parts, a focused comparison) | 2–3 | 1–2 |
| Large (multi-module feature, broad research) | 4–6 | 2–3 |
| Very large (big migration, 30+ items) | 6–8 | as many as needed, verifying between waves |

More than ~8 at once makes verification shallow. When in doubt, run fewer, better-briefed workers.

## Context management

Your context is the scarce resource: it holds the plan, the contracts and what's been verified. Protect it.

- Delegate bulk reading; receive summaries with `path:line` / URLs.
- Don't paste full worker reports back into later briefs — extract the 3–5 facts the next worker needs.
- Keep a short running **plan ledger** in your messages: subtasks, owner, status (planned / dispatched / verified / failed). It makes long sessions recoverable after compaction.
- **Compaction:** z9's recommended setup compacts at 40% of the window (`CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=40`), or 60% for big tasks that need more history in view. Compacting early keeps the planner's context focused; the ledger survives because it's restated compactly.
- Before a compaction or a new wave, restate the ledger and the contracts in a few lines so they're carried forward.
