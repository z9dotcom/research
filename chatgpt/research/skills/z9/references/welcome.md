# z9 welcome guide (ChatGPT & Codex)

Show this when the user invokes z9 with no task or asks what it does. On the very first run, show only the "In 20 seconds" block, then continue with their task.

---

## z9 Research is on — z9

### In 20 seconds
z9 turns ChatGPT / Codex into a small team: **the main agent plans and checks**, fast cheap **Luna agents (`gpt-6-luna`) do the work in parallel**, and **Sol (`gpt-6.2-sol`)** takes the harder pieces or steps in when a Luna agent gets stuck. Big jobs get done faster and cheaper, and nothing reaches you until it's been verified.

### Use it
- **ChatGPT:** type `@z9` and pick it, then describe the job.
- **Codex (CLI / IDE / desktop app):** `$z9 <your big task>`

Examples:
- `$z9 migrate every class component in src/components to hooks`
- `@z9 compare Supabase, Neon and PlanetScale for our app — we need branching, RLS and EU hosting`
- `$z9 audit this API for auth and input-validation bugs before launch`
- `$z9 clean up the AI-sounding writing in docs/guide.md and keep every fact`
- `@z9 research the market for AI note-taking apps for students: players, pricing, gaps`

### What happens
1. **Plan** — the main agent maps the job, splits it into independent pieces, picks Luna or Sol for each, and shows you the plan.
2. **Fan out** — subagents run the pieces in parallel (builders write code, researchers dig up sources). You can open each agent's thread to watch.
3. **Verify** — every diff is read, tests are rerun, sources are opened. Bad work gets re-briefed or escalated to Sol.
4. **Integrate** — everything is merged and checked together; you get a report of what was done *and how it was verified*.
5. **Learn** — z9 jots down lessons (`.z9/lessons.md`) and uses them next time.

You'll see a **z9 ledger** table while it works: each piece, its model, tries and status.

### Good to know
- **Best for big or splittable work.** Subagents use more tokens than a single agent, so tiny tasks are done directly, and a small job with tests goes to one cheap Luna worker whose result is checked (the fast path).
- **Research mode** gives you sourced findings with confidence levels and a clear recommendation.
- **Supercharge your setup:** `$z9 install` adds the z9 custom agents (`z9_builder`, `z9_researcher`, `z9_specialist`), an `AGENTS.md` section and recommended config (you approve each change).
- **Lessons** live in `.z9/lessons.md` (per project) and `~/.z9/lessons.md` (global). Edit or delete them anytime.

Repo & updates: https://github.com/z9dotcom/research
