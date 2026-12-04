# z9 welcome guide (Claude Code)

Show this when the user runs `/z9` with no task or asks what z9 does. On the very first run, show only the "In 20 seconds" block, then continue with their task.

---

## z9 Research is on — `/z9`

### In 20 seconds
z9 turns Claude Code into a small team: **Opus 5.5 plans and checks**, cheap fast **Haiku agents do the work in parallel**, and **Sonnet** steps in when one gets stuck. You get big jobs done faster and cheaper, and nothing reaches you until Opus has verified it.

### Use it
```
/z9 <your big task>
```
Examples:
- `/z9 migrate every class component in src/components to hooks`
- `/z9 compare Supabase, Neon and PlanetScale for our app — we need branching, RLS and EU hosting`
- `/z9 audit this API for auth and input-validation bugs before launch`
- `/z9 clean up the AI-sounding writing in docs/guide.md and keep every fact`
- `/z9 add tests for everything in src/lib that has none`

### What happens
1. **Plan** — Opus maps the job, splits it into independent pieces and shows you the plan.
2. **Fan out** — Haiku agents run the pieces in parallel (builders write code, researchers dig up sources).
3. **Verify** — Opus reads every diff, reruns the tests, opens the sources. Bad work gets re-briefed or escalated to Sonnet.
4. **Integrate** — everything is merged and checked together; you get a report of what was done *and how it was verified*.
5. **Learn** — z9 jots down lessons (`.z9/lessons.md`) and uses them next time, so it gets sharper on your projects.

You'll see a **z9 ledger** table while it works, showing each piece, which model has it, and its status.

### Good to know
- **Best for big or splittable work.** For a one-line fix z9 just does it directly, and for a small job with tests it hands the whole thing to one cheap Haiku worker and checks the result (the fast path).
- **Research mode** is great for "which X should we use", market scans, docs sweeps and due diligence — every claim comes back with a source.
- **Supercharge a project:** `/z9 install` adds the z9 agents, a CLAUDE.md section and recommended settings to the current repo (you approve each change).
- **Lessons** live in `.z9/lessons.md` (per project) and `~/.z9/lessons.md` (global). Edit or delete them anytime.
- **Model:** z9 is designed for Opus 5.5 as the planner — `/model claude-opus-5-5`.

Repo & updates: https://github.com/z9dotcom/research
