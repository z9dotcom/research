# Models, routing, cost and context (ChatGPT & Codex)

## Who does what

| Role | Model | Reasoning effort | Agent | Does |
|---|---|---|---|---|
| **Planner / judge** | main session model: `gpt-6.2-sol`, or the strongest model in your picker | high (xhigh/max for the hardest planning, if supported) | main thread | understanding, decomposition, contracts, briefs, verification, conflict resolution, synthesis, final report |
| **Worker** | `gpt-6-luna` | high (OpenAI's recommended starting point for Luna); medium for trivial bulk | `z9_builder`, `z9_researcher`, built-in `explorer`/`worker` | fast, narrowly scoped, clear, repeatable or high-volume work |
| **Specialist** | `gpt-6.2-sol` | high | `z9_specialist` | judgment within scope, risky code, escalations |

Rule of thumb: **judgment stays with the planner, volume goes to Luna, Sol is the middle rung.**

## Routing table

Route every subtask to the **cheapest model that will reliably pass its Check** — reliability first, then cost, then speed. A Luna attempt that fails twice costs more than one Sol attempt.

| Subtask type | First try | Effort | Why |
|---|---|---|---|
| Codebase mapping, file/usage search, log or doc summarizing | Luna (`explorer` or `z9_researcher`) | high | read-heavy, easy to verify |
| Web/docs research on one lane, source gathering | Luna (`z9_researcher`) | high | volume reading; you verify sources |
| Implement to a precise spec (contract pasted, files owned) | Luna (`z9_builder`) | high | well-specified |
| Tests in an existing style; mechanical migrations/renames | Luna (`z9_builder`) | high | pattern-following |
| Running checks, triaging failures into a list | Luna | medium | mechanical |
| Pre-screen review of a big wave | Luna | high | flags, you decide |
| Implementation needing local design choices; non-trivial debugging | Sol (`z9_specialist`) | medium → high | judgment within scope |
| Security-sensitive code, concurrency, risky data migrations | Sol (or you) | high | mistakes are expensive |
| Resolving conflicting research evidence | Sol, then you | high | needs weighing |
| Anything Luna failed twice | Sol | high | escalation ladder |
| Contracts/architecture, final synthesis, recommendation | **Planner (you)** | high+ | the judgment z9 exists for |

**Routing lessons override this table.** If the lessons files say a task type keeps failing on Luna here, start it on Sol; if Sol keeps one-shotting something trivially, try Luna again. See `loops.md` §5.

How to request the model: name it in the spawn request ("Agent 2 on gpt-6-luna, high reasoning"), or use a custom agent file that sets `model` and `model_reasoning_effort` (see `setup.md`). If you set neither, a subagent inherits the main session's model and effort — which is usually the expensive choice.

## Why it saves money — and how much

Luna is priced and tuned for lighter, high-volume work; Sol costs more and reasons more. Check current prices on OpenAI's pricing page — they change between model generations. Real savings are smaller than the raw per-token gap, because:
- the planner still spends tokens planning, briefing, verifying and synthesizing;
- some work is redone (re-briefs, escalations);
- each subagent does its own model and tool work, so subagent runs use more total tokens than a single agent.

z9 pays off most on parallel volume: broad research, codebase mapping, migrations, test suites. On small or judgment-dominated tasks, do it directly.

## Sizing the fan-out

| Task size | Subagents per wave | Waves |
|---|---|---|
| Medium | 2–3 | 1–2 |
| Large | 4–6 | 2–3 |
| Very large (30+ items) | 6–8 | as many as needed, verifying between waves |

Keep `agents.max_concurrent_threads_per_session` (Codex config) at or above your largest wave; 6–8 is a good setting.

## Context management

- Delegate noisy work (exploration notes, logs, test output, long docs) and get back summaries with pointers.
- Don't paste whole subagent reports into later briefs — extract the 3–5 facts the next agent needs.
- Keep the z9 ledger compact and restate it before each wave so it survives long sessions.
