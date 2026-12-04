# Worked examples

Three end-to-end runs, condensed. They show the shape of good planning, briefs, verification and reporting — adapt, don't copy.

---

## Example 1 — Build: notifications feature in a web app

**User:** "Add in-app notifications: a bell in the header with an unread count, a dropdown list, mark-as-read, and an API. @z9"

**Plan (planner)**
- Mapped: Next.js + Prisma + Vitest. Baseline: `npm test` 212 pass, 0 fail; `npx tsc --noEmit` clean.
- Done = bell shows unread count, dropdown lists latest 20, clicking marks read, API covered by tests, full suite green.
- Foundations (written by the planner directly, small and design-heavy): Prisma `Notification` model + migration; shared type `NotificationDTO`; API contract:
  - `GET /api/notifications?limit=20` → `{ items: NotificationDTO[], unreadCount }`
  - `POST /api/notifications/:id/read` → `204`
- Wave 1 (3 Luna builders, parallel):
  - **B1 API** — owns `app/api/notifications/**`, `lib/notifications.ts`, `tests/api/notifications.test.ts`
  - **B2 UI** — owns `components/NotificationBell.tsx`, `components/NotificationList.tsx`, their tests
  - **B3 Seed + fixtures** — owns `prisma/seed-notifications.ts`, `tests/fixtures/notifications.ts`
- Reserved for the planner at integration: `components/Header.tsx` (mount the bell), `prisma/seed.ts` (call the new seed).

**Dispatch** — one message, three `z9_builder` subagents, each brief with the contract and `NotificationDTO` pasted, the Vitest style from an existing test, owned files, and `npm test -- notifications` + `npx tsc --noEmit` as the check.

**Verify**
- B1: diff in scope; tests pass on rerun; but `read` endpoint didn't check the notification belongs to the current user → security issue. Correction brief quoting the line; re-dispatched; fixed and a test added for another user's id → 404.
- B2: fine; one stray `console.log` removed by the planner directly.
- B3: fine.

**Integrate** — mounted bell in `Header.tsx`, wired seed, full suite: 231 pass, 0 fail; tsc clean.

**Report to user** — what was built; verification ("full suite 231/231, type-check clean, auth check on mark-as-read added after review"); split ("3 Luna builders, 1 re-dispatch; contract, schema and integration by the planner"); open item: no real-time push yet (polling every 60s).

---

## Example 2 — Research: choosing a background job queue

**User:** "We're on Node + Postgres, ~50k jobs/day, small team, want to self-host. Which job queue should we use? Go deep."

**Frame (planner)**
- Real question: which queue to adopt for *this* team.
- Criteria: works with Postgres (avoid adding Redis if possible), reliability (retries, dead-letter), scheduling/cron, observability/UI, maintenance burden, community health, TypeScript support.
- Time window: current releases (2026).

**Fan-out (5 Luna researchers, one message)**
- R1 **pg-boss** · R2 **Graphile Worker** · R3 **BullMQ** (Redis-based, as the reference point) — each: criteria table with sources, repo health (last release, issue response, contributors) with dates.
- R4 **Independent evidence** — benchmarks, production write-ups, migration stories across all three.
- R5 **Devil's advocate** — strongest case *against* Postgres-based queues at 50k/day (table bloat, locking, vacuum).

**Cross-check (planner)**
- Claim table built. Opened load-bearing sources: each project's docs for retries/cron, the release pages for dates.
- Conflict: R1 said pg-boss lacks a dashboard; R4 found a community UI. Follow-up researcher → community UI exists but is unmaintained since early 2025 → graded "weak".
- R5's bloat concern: checked against Postgres docs and both projects' docs — at 50k/day with routine archiving it's manageable → noted as a risk with mitigation.

**Synthesis (planner)** — Bottom line: Graphile Worker or pg-boss, with a reasoned pick for their criteria; BullMQ only if they're adding Redis anyway. Criteria table with citations, risks (bloat, mitigation), confidence notes (dashboard claims weak), what would change the answer (10× volume → reconsider Redis-based). Sources listed, primary first.

---

## Example 3 — Audit: security review of an API codebase

**User:** "Audit our Express API for security issues before launch."

**Plan (planner)**
- Mapped with one Luna researcher: 4 route groups (auth, users, billing, admin), middleware chain, DB layer — with `path:line` refs.
- Research mode (audit), lanes by concern *and* subsystem:
  - R1 authn/authz on every route (missing middleware, IDOR)
  - R2 input handling (SQL/NoSQL injection, validation, file uploads)
  - R3 secrets & config (hard-coded keys, CORS, cookies, headers)
  - R4 dependencies (known-vulnerable packages via the lockfile and `npm audit`)
  - R5 billing + admin flows specifically (higher stakes)
- Each researcher: findings as `severity — path:line — issue — evidence — suggested fix`; told not to edit code.

**Verify (planner)** — every high/critical finding re-read in the code by the planner: 2 of 7 "highs" were false positives (validation happened in middleware the researcher missed) → dropped with a note. Confirmed: an admin route missing role check, and session cookie without `secure`.

**Report** — prioritized table (confirmed only, with `path:line`), false positives listed separately so the user knows they were checked, and an offer: "Want me to run a build round to fix the 5 confirmed issues?" → on yes, build mode with one builder per fix, each verified.
