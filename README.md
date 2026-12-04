# research `/z9`

**Planner plans, workers work, planner verifies.**

**research** (skill name **z9**) is a skill for big coding and research jobs. It works in **Claude Code** and in **ChatGPT / Codex**. The main session plans the work, hands the bulk of it to cheap, fast worker models running in parallel, then checks every result before it reaches you.

| App | Planner (main session) | Workers (volume) | Specialist (escalations) |
|---|---|---|---|
| Claude Code | Opus 5.5 (`claude-opus-5-5`) | Haiku: `z9-builder`, `z9-researcher` | Sonnet: `z9-specialist` |
| ChatGPT / Codex | `gpt-6.2-sol` (high effort), or the strongest model you have | `gpt-6-luna`: `z9_builder`, `z9_researcher` | `gpt-6.2-sol`: `z9_specialist` |

```
              ┌──────────── planner (Opus 5.5 / Sol) ───────────┐
              │  1. PLAN    split into independent subtasks      │
              │  2. BRIEF   goal · context · scope · deliverable │
              └───────┬───────────────┬───────────────┬──────────┘
                      ▼               ▼               ▼
                  worker          worker          worker       ← run in parallel
              (Haiku / Luna)
                      │               │               │
              ┌───────▼───────────────▼───────────────▼──────────┐
              │  3. VERIFY  read diffs · rerun tests · open      │
              │             sources · re-dispatch or escalate ───┼──► specialist (Sonnet / Sol)
              │  4. INTEGRATE  merge · full suite · synthesize   │
              └──────────────────────────────────────────────────┘
```

## Why

- **Cheaper on big jobs.** Worker models cost a small fraction of the planner's price per token, and they do the bulk reading, searching and typing.
- **Faster on big jobs.** Independent pieces run in parallel.
- **Still high quality.** The planner does the judgment and checks every worker result before it reaches you.

**The honest cost note.** The planner still spends tokens on planning, briefing, verifying and synthesizing, and some work gets redone. So the real saving is smaller than the per-token price gap. It is biggest on wide research, codebase mapping, migrations and test suites, and smallest on small or judgment-heavy tasks. For small tasks z9 tells the agent to skip the workflow. The benchmark below shows the small-task side of this.

## Benchmarks (real runs)

Four auto-graded tasks, each run headless in Claude Code in December 2026. Method, caveats and raw data are in [`benchmarks/`](benchmarks/README.md).

| Task | z9 | Opus 5.5 alone | Haiku alone |
|---|---|---|---|
| T1 build: 6 modules, 69 hidden tests | 69/69 · 228s · $1.16 | 69/69 · 169s · $0.95 | 69/69 · 191s · $0.10 |
| T2 bug hunt: 8 planted bugs | 8/8, 0 regressions · 89s · $0.70 | 8/8, 0 regressions · 76s · $0.56 | 8/8, 0 regressions · 104s · $0.04 |
| T3 research: 40 facts on 10 repos | 40/40 · 118s · $0.66 | 40/40 · 51s · $0.45 | 40/40 · 48s · $0.03 |
| T4 deep research: 10 multi-hop questions | 10/10 · 336s · $1.28 | 10/10 · 160s · $0.59 | 10/10 · 299s · $0.50 |
| **Whole suite** | **100% · 12.8 min · $3.80** | **100% · 7.6 min · $2.56** | **100% · 10.7 min · $0.67** |

What the numbers say:

- **Accuracy.** z9 got every point in every run: 69/69 hidden tests, 8/8 bugs with zero regressions, 40/40 facts and 10/10 multi-hop answers. Every research answer came with a source.
- **Research.** On deep research, Haiku workers carried 69% of z9's tokens while Opus planned and checked. z9 sent out 7–8 workers per run.
- **Speed and cost.** At this size, z9 was slower and more expensive than plain Opus: 1.5× the cost and 1.7× the time. Every task fit in one agent, and Haiku alone also got everything right for about a quarter of Opus's cost. The planning and checking overhead pays off only when the work is big enough to split, and these tasks weren't. Larger jobs weren't measured.

Times and costs are means over 1–2 runs per setup. Costs are the API-equivalent figures Claude Code reports.

## Install

Five ways in. Options 1 and 2 cover both apps.

**1. One-liner (recommended).** Auto-detects Claude Code and ChatGPT/Codex:

```bash
curl -fsSL https://raw.githubusercontent.com/z9dotcom/research/main/install.sh | bash
```

Pick an app explicitly with `claude`, `chatgpt` or `both`:

```bash
curl -fsSL https://raw.githubusercontent.com/z9dotcom/research/main/install.sh | bash -s -- claude
```

```bash
curl -fsSL https://raw.githubusercontent.com/z9dotcom/research/main/install.sh | bash -s -- chatgpt
```

```bash
curl -fsSL https://raw.githubusercontent.com/z9dotcom/research/main/install.sh | bash -s -- both
```

Remove it with `bash -s -- uninstall` in the same one-liner.

**2. From a clone.** The same options, run locally:

```bash
git clone https://github.com/z9dotcom/research.git
```

```bash
cd research && ./install.sh
```

(`./install.sh claude|chatgpt|both|uninstall` works the same way.)

What the installer does:

- **Claude Code:** the skill to `~/.claude/skills/z9`, the agents to `~/.claude/agents/z9-builder.md`, `z9-researcher.md`, `z9-specialist.md`.
- **ChatGPT / Codex:** the skill to `~/.agents/skills/z9`, the agents to `~/.codex/agents/z9_builder.toml`, `z9_researcher.toml`, `z9_specialist.toml`.
- Saves any older version it replaces to `~/.z9/backups/` and prints the usage guide.

**3. Claude Code plugin.** Inside Claude Code:

```
/plugin marketplace add z9dotcom/research
```

```
/plugin install research@research
```

Or from a shell:

```bash
claude plugin marketplace add z9dotcom/research
```

```bash
claude plugin install research@research
```

Plugin skills are namespaced, so the command becomes **`/research:z9`**. For plain `/z9`, use option 1 or 2.

**4. ChatGPT desktop app / Codex plugin.**

```bash
codex plugin marketplace add z9dotcom/research
```

Restart the ChatGPT desktop app, open the **Plugins Directory**, choose the **z9 Research** marketplace and install.

**5. Manual copy.** Claude Code:

```bash
cp -R research/z9 ~/.claude/skills/z9
```

Codex / ChatGPT desktop app:

```bash
cp -R research/chatgpt/research/skills/z9 ~/.agents/skills/z9
```

Restart Claude Code or start a new session after any install.

### Per-project setup (optional)

Inside a project, run `/z9 install` (Claude Code) or `$z9 install` (Codex). It shows the changes first, then merges them: agents, a z9 section in `CLAUDE.md` or `AGENTS.md`, and the settings below. The skill works without this.

Recommended Claude Code settings (`.claude/settings.json`):

```json
{
  "model": "claude-opus-5-5",
  "effortLevel": "xhigh",
  "env": { "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": "40" }
}
```

Recommended Codex settings (`~/.codex/config.toml`, or `.codex/config.toml` in a trusted project):

```toml
[agents]
max_concurrent_threads_per_session = 8
default_subagent_model = "gpt-6-luna"
default_subagent_reasoning_effort = "high"
```

## Where it works

| Surface | Command | Status |
|---|---|---|
| Claude Code (CLI, IDE) | `/z9 <task>` (or `/research:z9` via the plugin) | works |
| Codex CLI, Codex IDE extension | `$z9 <task>` | works |
| ChatGPT desktop app | `$z9 <task>` or `@z9` | works |
| ChatGPT on the web or phone | `@z9` | only for skills in OpenAI's plugin directory or a ChatGPT workspace. See [PUBLISHING.md](PUBLISHING.md) |

Run any of them with no task to see the usage guide.

**Requirements:** Claude Code with subagent support and access to Opus 5.5, or the ChatGPT desktop app / Codex with subagents (on by default in current releases) and access to `gpt-6.2-sol` and `gpt-6-luna`. Other models still run it, with weaker results.

## Use

The skill triggers on its own for big or splittable tasks. Ask for it by name:

```
/z9 migrate all our class components in src/components to hooks
```

```
/z9 compare Supabase, Neon and PlanetScale for our app: we need branching, row-level security and EU hosting
```

```
$z9 audit the API for auth and input-validation issues before launch
```

- **Build mode:** the planner maps the project, records baseline test results, writes shared types and contracts, and gives each worker its own files. Workers run in parallel waves. The planner reviews every diff, reruns checks and runs the full suite at the end.
- **Research mode:** the planner splits the question into lanes (one per option, sub-question or source type, plus a devil's advocate). Workers return findings with a source and a confidence for each claim. The planner opens the key sources and writes the answer with citations.

## Model routing

Each subtask goes to the **cheapest model that will reliably pass its check**. Reliability first, then cost, then speed.

| Subtask | Claude Code | ChatGPT / Codex |
|---|---|---|
| Mapping, search, summarizing, gathering sources | Haiku | `gpt-6-luna` |
| Implementing to a precise spec, tests in an existing style, mechanical migrations, running checks | Haiku | `gpt-6-luna` |
| Local design choices, non-trivial debugging, security-sensitive or risky code | Sonnet | `gpt-6.2-sol` |
| Anything a worker failed twice | Sonnet | `gpt-6.2-sol` |
| Contracts, architecture, final synthesis, recommendation | Opus 5.5 (planner) | planner (`gpt-6.2-sol`) |

The escalation ladder is **worker ×2 → specialist ×1 → planner**. Routing lessons (below) override this table.

## Loops and self-improvement

Every non-trivial run follows the same loop:

```
RECALL → FRAME → PLAN → DISPATCH → VERIFY → (REPAIR ↺) → INTEGRATE → RETRO
```

- **RECALL:** read the lessons files and apply what's relevant.
- **FRAME + PLAN:** write down what "done" means and how it will be checked. Split the work and route each piece.
- **DISPATCH:** launch a wave of workers in one message, each with a full brief.
- **VERIFY / REPAIR:** read diffs, rerun checks, open sources. Fix slips directly, rewrite briefs for misunderstandings, escalate capability gaps.
- **INTEGRATE:** merge, run the full check, report.
- **RETRO:** record 0 to 5 lessons.

A live **z9 ledger** tracks each subtask in your messages:

```
Z9 LEDGER: goal: <one line> · done = <check>
| # | subtask       | owner/lane        | model  | wave | tries | status    |
|---|---------------|-------------------|--------|------|-------|-----------|
| 1 | API endpoints | builder · src/api | worker | 1    | 1     | verified  |
| 2 | UI bell + list| builder · src/ui  | worker | 1    | 2     | repairing |
budget: waves 1/4 · retries used 1 · escalations 0
```

**Budgets (defaults):** 4 waves per run · 2 worker tries per subtask, then escalate · 1 specialist try · 2 research follow-up rounds · up to 8 agents per wave · 3 worker self-fix iterations.

**Inner loops:**

- **Worker self-check:** every brief says "iterate until the check passes or you've tried 3 fixes, then report exactly what fails."
- **Brief refinement:** if two workers make the same mistake, patch the shared context before the next wave.
- **Pre-screen reviewers:** for waves of more than about 6 reports, a cheap reviewer flags suspicious items first.
- **Self-improving prompts:** two or three per brief, such as self-critique, a rubric, evidence discipline for research, and a stop rule.

**Lessons across runs** live in `.z9/lessons.md` (this project) and `~/.z9/lessons.md` (your home folder, for z9 in general). Each lesson has a tag, a date and a count:

```
- [2026-12-04] [check] `npm test` needs `TZ=UTC` here or date tests fail. (seen 1×)
```

Repeats bump the count. A lesson that reaches **3×** is proposed as a permanent rule, and applied only with your OK. Full details: [`z9/references/loops.md`](z9/references/loops.md).

## Repo layout

```
research/
├── README.md · PUBLISHING.md · LICENSE · install.sh
├── .claude-plugin/                   # Claude Code plugin.json, marketplace.json
├── .agents/plugins/marketplace.json  # ChatGPT / Codex marketplace
├── benchmarks/                       # tasks, hidden graders, runner, results
├── z9/                               # Claude Code skill
│   ├── SKILL.md · references/ · assets/agents/z9-*.md · assets/settings.json
└── chatgpt/research/               # ChatGPT / Codex plugin
    ├── plugin.json
    └── skills/z9/                    # SKILL.md · references/ · agents/openai.yaml
        └── assets/codex-agents/z9_*.toml · config.toml
```

## Publish your own

Fork it, make it yours, and ship it for both apps: your own Claude Code plugin marketplace, your own ChatGPT/Codex marketplace, a ChatGPT workspace, or OpenAI's public plugin directory. Step by step in **[PUBLISHING.md](PUBLISHING.md)**.

## License

MIT, see [LICENSE](LICENSE).
