## z9 workflow (Opus 5.5 plans, Haiku works, Opus verifies)

For any task that splits into independent pieces — multi-file builds, refactors, migrations, test suites, audits, multi-source research:
1. **Plan** — understand just enough, define "done", split into 2–8 self-contained subtasks with no overlapping files or research lanes, order them into waves. Write shared foundations (types, contracts, schemas) first.
2. **Dispatch** — run each wave in parallel in one message: `z9-builder` for code, `z9-researcher` for research. Every brief states Goal, Context (exact paths, pasted interfaces), Scope (owned files / lane), Deliverable (report format) and Check.
3. **Verify** — read every diff and rerun tests yourself; open the sources behind every load-bearing research claim. Fix small issues directly; re-dispatch with a correction brief otherwise; escalate to `z9-specialist` (Sonnet) after two failed attempts or for subtle logic.
4. **Integrate** — apply shared-file edits, run the full suite against the recorded baseline, write the synthesis/report yourself, and state what was verified and how.
5. **Learn** — read `.z9/lessons.md` before planning; after the run, add 0–5 lessons (routing, brief, check, env). Propose a permanent rule here when a lesson hits 3×.

Do small tasks directly — don't spawn agents for a handful of tool calls. Builders never commit or push.
