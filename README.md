# research `/z9`

**Planner plans, workers work, planner verifies.**

**research** (skill name **z9**) is a skill for big coding and research jobs. It works in **Claude Code** and in **ChatGPT / Codex**. The main session plans the work, hands the bulk of it to cheap, fast worker models running in parallel, then checks every result before it reaches you. It also has a built-in humanizer that turns stiff, AI-sounding writing into plain human prose without losing a single fact.

| App | Planner (main session) | Workers (volume) | Specialist (escalations) |
|---|---|---|---|
| Claude Code | Opus 5.5 (`claude-opus-5-5`) | Haiku: `z9-builder`, `z9-researcher`, `z9-editor` | Sonnet: `z9-specialist` |
| ChatGPT / Codex | `gpt-6.2-sol` (high effort), or the strongest model you have | `gpt-6-luna`: `z9_builder`, `z9_researcher`, `z9_editor` | `gpt-6.2-sol`: `z9_specialist` |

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

- Built to be cheaper on big jobs: worker models cost a small fraction of the planner's price per token, and they do the bulk reading, searching and typing. This hasn't been measured on big jobs yet, and on small jobs z9 costs more (see Benchmarks).
- Built to be faster on big jobs: independent pieces run in parallel.
- Checked work: the planner does the judgment and checks every worker result before it reaches you.

**The honest cost note.** The planner still spends tokens on planning, briefing, verifying and synthesizing, and some work gets redone. So the real saving is smaller than the per-token price gap. It should be biggest on wide research, codebase mapping, migrations and test suites (not measured yet), and it is smallest on small or judgment-heavy tasks. For small tasks z9 tells the agent to skip the workflow. The benchmarks below show the small-task side of this.

### The research behind the design

These are published results for the planner-plus-workers approach z9 is built on. They come from other teams' tests, not from z9's own benchmarks.

- Anthropic's multi-agent research system, with Claude Opus 4 leading and Claude Sonnet 4 workers, beat a single Claude Opus 4 agent by 90.2% on Anthropic's internal research eval. Running workers and their tool calls in parallel cut research time by up to 90% on complex queries. ([Anthropic, June 2025](https://www.anthropic.com/engineering/multi-agent-research-system))
- A study by Google Research and others found a multi-agent setup did 80.8% better than a single agent on a task that splits into independent pieces, and 70% worse on a step-by-step task. That's why z9 fans out only on splittable jobs. ([arXiv 2512.08296](https://arxiv.org/abs/2512.08296))
- FrugalGPT matched the best single model with up to 98% less cost by trying cheaper models first and escalating only when an answer fails a check. z9's fast path works the same way. ([arXiv 2305.05176](https://arxiv.org/abs/2305.05176))

## Writes like a person

z9 has a built-in humanizer. Hand it a draft, an essay, a README or an email and it comes back in a plain, confident, human tone, with every fact exactly where you left it.

- It catches the giveaways. A checker scans for over 120 patterns that make text sound machine-made: stock words like `delve` and `tapestry`, filler like `it's important to note` and `in today's fast-paced world`, `it's not just X, it's Y` structures, chatbot sign-offs, and piles of em dashes.
- It keeps your facts. A script checks every rewrite, so nothing rests on eyeballing: each number, date, name, link and code span has to survive, and the length has to stay within 60–110% of the original. Anything missing goes back for another round.
- It's measured. In the writing benchmark, heavily AI-styled passages went from 8.7 tells per 100 words to 0.1 or less. The pass bar is calibrated on real human writing using the method from Google DeepMind's SynthID-Text paper (*Nature*, 2024), and on held-out data it wrongly fails just 0.9% of human answers.
- It's cheap. A Haiku editor does the rewriting while Opus checks, so z9 cleaned up the writing benchmark for 33% less than Opus alone.
- No watermark. z9 adds no watermark, tag or hidden marker to anything it writes. You get back plain text and nothing else.

It's all one skill: the humanizer, the checker and the editor agent ship inside `/z9` in Claude Code and `$z9` / `@z9` in ChatGPT and Codex, with nothing extra to install. The obvious giveaways it catches include:

| Giveaway | Example |
|---|---|
| Em dashes everywhere | `—` in sentence after sentence |
| Overused AI words | `delve`, `tapestry`, `testament` |
| "Not just X" framing | `it's not just a tool, it's a movement` |
| Filler openers | `it's important to note`, `in today's fast-paced world` |
| Chatbot sign-offs | `I hope this helps!` |
| Emoji bullets and bold labels | `- 🚀 Fast setup`, `- **Speed:** fast` |

```
/z9 clean up the AI-sounding writing in essay.md and keep every fact
```

## Benchmarks (real runs)

Five auto-graded tasks, each run headless in Claude Code in December 2026. Method, caveats and raw data are in [`benchmarks/`](benchmarks/README.md). z9 v1.1 is the first release; v1.2 adds the fast path and writing mode. Each cell shows score · time · cost.

| Task | z9 v1.2 | z9 v1.1 | Opus 5.5 alone | Haiku alone |
|---|---|---|---|---|
| T1 build: 6 modules, 69 hidden tests | 69/69 · 208s · $1.48 | 69/69 · 228s · $1.16 | 69/69 · 169s · $0.95 | 69/69 · 191s · $0.10 |
| T2 bug hunt: 8 planted bugs | 8/8 · 77s · $0.83 | 8/8 · 89s · $0.70 | 8/8 · 76s · $0.56 | 8/8 · 104s · $0.04 |
| T3 research: 40 facts on 10 repos | 40/40 · 94s · $0.77 | 40/40 · 118s · $0.66 | 40/40 · 51s · $0.45 | 40/40 · 48s · $0.03 |
| T4 deep research: 10 multi-hop questions | 10/10 · 239s · $1.09 | 10/10 · 336s · $1.28 | 10/10 · 160s · $0.59 | 10/10 · 299s · $0.50 |
| T5 writing cleanup: 8 AI-styled passages | 7/8 · 172s · $0.66 | not run | 7/8 · 124s · $0.98 | 7/8 · 123s · $0.04 |
| Whole suite (T1–T5) | $4.83 · 13.2 min | | $3.53 · 9.7 min | $0.71 · 12.7 min |

What the numbers say:

- Accuracy was a tie. Every setup got every point on T1–T4. On T5 each setup missed one passage in the same way: it kept a number but reworded the phrase around it ("42 of them" for "42 volunteers"), and the grader requires the exact phrase. All three cut the tell density from 8.7 per 100 words to 0.1 or less.
- On the four coding and research tasks, plain Opus was cheaper than z9: z9 v1.2 cost 1.5–1.9× as much. The fast path didn't change this, because the Opus planner's own reading and checking set the floor.
- On T5 (writing), z9 cost 33% less than plain Opus, because a Haiku editor did the rewriting while Opus only checked.
- Haiku alone matched everyone on all five tasks for about a fifth of Opus's cost. These tasks fit in one agent and were well within Haiku's reach.
- z9 was slower than plain Opus on four tasks and tied on the bug hunt.
- Bottom line: for small, well-specified jobs, run a cheaper model directly. z9 is built for large jobs that split into independent pieces, and these benchmarks don't measure those.

Times and costs are means over 1–2 runs per setup. Costs are the API-equivalent figures Claude Code reports.

### Writing checker calibration

The writing gate is set using the calibration method from Google DeepMind's SynthID-Text paper (*Nature*, 2024). The threshold is chosen on human text so that about 1% of it is wrongly flagged, then tested on held-out data. The data is the HC3 dataset: Reddit answers written before ChatGPT existed, and ChatGPT's answers to the same questions.

| Held-out answers | Human, wrongly failed | ChatGPT (2022), flagged | Claude Haiku 5.5, flagged |
|---|---|---|---|
| Old rule | 5.6% | 50.7% | 0 of 40 |
| New rule | 0.9% | 27.1% | 0 of 40 |

The new rule wrongly fails about one human answer in a hundred, down from one in eighteen. The table also shows what the checker is: it finds stock phrasing, which 2022 ChatGPT used a lot and Haiku 5.5 didn't use at all. It does not detect AI writing. Details are in [`benchmarks/calibration/`](benchmarks/calibration/README.md).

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

- Claude Code: the skill to `~/.claude/skills/z9`, the agents to `~/.claude/agents/z9-builder.md`, `z9-researcher.md`, `z9-editor.md`, `z9-specialist.md`.
- ChatGPT / Codex: the skill to `~/.agents/skills/z9`, the agents to `~/.codex/agents/z9_builder.toml`, `z9_researcher.toml`, `z9_editor.toml`, `z9_specialist.toml`.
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
/z9 clean up the AI-sounding writing in docs/guide.md and keep every fact
```

```
/z9 compare Supabase, Neon and PlanetScale for our app: we need branching, row-level security and EU hosting
```

```
$z9 audit the API for auth and input-validation issues before launch
```

- Build mode: the planner maps the project, records baseline test results, writes shared types and contracts, and gives each worker its own files. Workers run in parallel waves. The planner reviews every diff, reruns checks and runs the full suite at the end.
- Research mode: the planner splits the question into lanes (one per option, sub-question or source type, plus a devil's advocate). Workers return findings with a source and a confidence for each claim. The planner opens the key sources and writes the answer with citations.
- Writing mode: the planner runs `scripts/tells.py` on the text, an editor worker rewrites it in a check, rewrite, recheck loop, and the planner runs the final gate: at most 1.0 tells per 100 words (or a tell score of 2 or less, so one stray phrase doesn't fail a short text), every number, date and name kept, and length within 60–110% of the original. It cleans up style. It is not built to fool AI detectors or remove watermarks.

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

- RECALL: read the lessons files and apply what's relevant.
- FRAME + PLAN: write down what "done" means and how it will be checked. Split the work and route each piece.
- DISPATCH: launch a wave of workers in one message, each with a full brief.
- VERIFY / REPAIR: read diffs, rerun checks, open sources. Fix slips directly, rewrite briefs for misunderstandings, escalate capability gaps.
- INTEGRATE: merge, run the full check, report.
- RETRO: record 0 to 5 lessons.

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

- Worker self-check: every brief says "iterate until the check passes or you've tried 3 fixes, then report exactly what fails."
- Brief refinement: if two workers make the same mistake, patch the shared context before the next wave.
- Pre-screen reviewers: for waves of more than about 6 reports, a cheap reviewer flags suspicious items first.
- Self-improving prompts: two or three per brief, such as self-critique, a rubric, evidence discipline for research, and a stop rule.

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
│   ├── SKILL.md · references/ · scripts/tells.py · assets/agents/z9-*.md · assets/settings.json
└── chatgpt/research/               # ChatGPT / Codex plugin
    ├── plugin.json
    └── skills/z9/                    # SKILL.md · references/ · scripts/tells.py · agents/openai.yaml
        └── assets/codex-agents/z9_*.toml · config.toml
```

## Publish your own

Fork it, make it yours, and ship it for both apps: your own Claude Code plugin marketplace, your own ChatGPT/Codex marketplace, a ChatGPT workspace, or OpenAI's public plugin directory. Step by step in **[PUBLISHING.md](PUBLISHING.md)**.

## License

MIT, see [LICENSE](LICENSE).
