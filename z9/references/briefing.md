# Writing subagent briefs

A subagent starts with **zero context**: it hasn't seen the conversation, the plan, or the files you read. Everything it needs must be in the brief. Haiku is capable but literal — when a brief is vague it fills the gap with a plausible guess, and that guess is what you'll spend tokens fixing. A good brief is the cheapest quality lever in z9.

## The five parts

Every brief has these, in this order:

1. **Goal** — one sentence: what exists or is known when this subtask is done.
2. **Context** — what the worker needs to know that it can't cheaply discover: exact file paths, relevant decisions already made, conventions, the slice of the plan it belongs to, the interfaces it must match. Quote short snippets (a type signature, a function's contract) instead of making it re-read big files.
3. **Scope** — what it may touch and, just as important, what it must not. For builders: the exact files it owns. For researchers: the angle it covers and what other researchers are covering (so it doesn't drift into their lane).
4. **Deliverable** — the exact report format (see SKILL.md) plus any files it must create.
5. **Check** — how it verifies its own work before reporting: the test command, the build, "open each source and confirm the quote", "run the script on the sample input".

Optional sixth: **Watch out for** — the trap you can foresee ("the date column is a string, not a Date", "v3 docs differ from v4 — we use v4").

## Builder brief template

```
GOAL
<one sentence on the finished state>

CONTEXT
- Project: <language/framework>, tests run with `<command>`, lint with `<command>`.
- Relevant files: <path> (<what it does>), <path> (<what it does>)
- Interfaces to match:
  <paste the type/signature/schema>
- Conventions: <naming, error handling, file layout, test style — 2–4 bullets>
- Decisions already made: <e.g. "use the existing http client in src/lib/http.ts, not fetch">

SCOPE
- You own and may edit: <exact file list>
- You may read anything.
- Do NOT edit: <files owned by others or off-limits>. If you need a change there, stop and report it.
- Don't commit, push, or add dependencies.

DELIVERABLE
<what to build> — then report in this format:
## Changed files / ## How I checked it / ## Open issues / assumptions

CHECK
Run `<test command>` (and `<type-check/lint>`). Report the exact result. If something fails and you can't fix it within scope, report the failure — don't hide it.

WATCH OUT FOR
<optional>
```

## Researcher brief template

```
GOAL
<the specific sub-question this researcher answers>

CONTEXT
- Overall question: <the user's real question, one line>
- Why it matters / what decision it feeds: <one line>
- Already known (don't re-research): <bullets>
- Other researchers are covering: <angles> — stay out of those.

SCOPE
- Cover: <the angle, option, source type or time window>
- Prefer: <primary sources — official docs, repos, filings, papers, changelogs>
- Time sensitivity: <e.g. "only 2026 info for pricing/versions; note dates">
- Budget: <roughly how deep — "about 8–12 sources", "stop when 3 independent sources agree">

DELIVERABLE
Report in this format:
## Answer in brief / ## Findings (claim — source — date — confidence) / ## Conflicts or doubts / ## Searched but not found

CHECK
Before reporting, re-open each source you cite for a key claim and confirm it says what you wrote. Never invent a source, URL or quote; "not found" is a valid finding.
```

## Bad vs good

**Bad builder brief**
> Add pagination to the users API.

What goes wrong: Haiku picks its own pagination style (offset vs cursor), edits the shared types file another builder owns, writes tests in a different style, and reports "done" without running them.

**Good builder brief**
> GOAL: `GET /api/users` supports cursor pagination via `?cursor=&limit=`, returning `{ items, nextCursor }`.
> CONTEXT: Express + TypeScript; tests with `npm test -- users`. Handler is `src/routes/users.ts`; the DB query is `listUsers()` in `src/db/users.ts`. Use the existing `Paginated<T>` type in `src/types/api.ts` (paste below) — don't change it. Cursor = base64 of the last user's `id`. Default limit 20, max 100.
> SCOPE: You own `src/routes/users.ts`, `src/db/users.ts`, `tests/users.test.ts`. Don't edit `src/types/*`.
> DELIVERABLE: the change, plus tests for first page, next page, last page (nextCursor null), and limit > 100 clamped. Report in the builder format.
> CHECK: `npm test -- users` and `npx tsc --noEmit`. Report results verbatim.

**Bad researcher brief**
> Research auth libraries for Next.js.

**Good researcher brief**
> GOAL: Assess **Better Auth** as the auth solution for our Next.js 16 app.
> CONTEXT: Overall question: which auth library to adopt. We need email+password, Google OAuth, org/teams, and self-hosting (no vendor lock-in). Others are covering Auth.js and Clerk.
> SCOPE: official docs, GitHub repo (activity, open issues, release cadence), migration guides; 2026 info only for versions. ~10 sources.
> DELIVERABLE: findings on each requirement (supported? how?), maturity signals with numbers and dates, known pain points; researcher format.
> CHECK: re-open sources behind each requirement verdict.

## Brief hygiene

- **Paths, not descriptions.** "`src/db/users.ts`" beats "the users database file".
- **Paste small, point big.** Paste a 10-line interface; point to a 2,000-line file with what to look for in it.
- **One subtask per brief.** If you write "and also", consider a second worker.
- **State the non-goals.** "Don't refactor unrelated code", "don't evaluate pricing — another researcher has it".
- **Name the format.** Unformatted reports are slow to verify and easy to misread.
- **Same conventions across parallel briefs.** Copy the shared Context block into every brief of a wave so workers stay consistent.
