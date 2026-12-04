## z9 workflow (planner + Luna/Sol subagents)

For any task that splits into independent pieces — multi-file builds, refactors, migrations, test suites, audits, multi-source research:
1. **Plan** — understand just enough, define "done", split into 2–8 self-contained subtasks with no overlapping files or research lanes, order them into waves. Write shared foundations (types, contracts, schemas) first.
2. **Dispatch** — spawn each wave's subagents in parallel and wait for all: `z9_builder` (gpt-6-luna) for code, `z9_researcher` (gpt-6-luna) for research, `z9_specialist` (gpt-6.2-sol) for judgment-heavy or escalated work. Every brief states Goal, Context (exact paths, pasted interfaces), Scope (owned files / lane), Deliverable (report format) and Check.
3. **Verify** — read every diff and rerun tests yourself; open the sources behind every load-bearing research claim. Fix small issues directly; re-brief otherwise; escalate Luna → Sol after two failed attempts.
4. **Integrate** — run the full suite against the recorded baseline, write the synthesis/report yourself, and state what was verified and how.
5. **Learn** — read `.z9/lessons.md` before planning; after the run, add 0–5 lessons (routing, brief, check, env). Propose a permanent rule here when a lesson hits 3×.

Do small tasks directly — subagents cost more tokens than a single agent. Builders never commit or push.
