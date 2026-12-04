# Build playbook

How to run z9 on code: features, refactors, migrations, test suites, bug sweeps and audits.

## Contents
1. Map the project
2. Choose a split strategy
3. Lay foundations
4. File ownership
5. Waves
6. Dispatching builders
7. Verifying each diff
8. Integration
9. Git hygiene
10. Task-type recipes

---

## 1. Map the project

Before splitting, know:
- **Stack and layout** — languages, frameworks, where source, tests and config live.
- **How to check** — the exact test, type-check, lint and build commands. Run them once *before* any changes so you know the baseline (pre-existing failures must not be blamed on workers, nor hidden by them).
- **Conventions** — naming, error handling, logging, test style, import style. Skim `AGENTS.md`, a couple of representative files and their tests.
- **The blast radius** — which modules the task touches and what depends on them.

For an unfamiliar or large codebase, send one or two Luna researchers to map it ("list the modules involved in checkout, with entry points and `path:line` references") instead of reading it all yourself.

## 2. Choose a split strategy

| Strategy | Split by | Good for |
|---|---|---|
| **Vertical slices** | feature path (route → service → DB → tests) | new features with several independent endpoints/screens |
| **Horizontal layers** | layer (DB, API, UI) | when layers have stable contracts between them |
| **By module/file set** | directory or package | refactors, renames, lint/type cleanups, migrations |
| **By item list** | each item of a known list | "add tests for these 12 functions", "migrate these 30 components" |
| **Implement / test** | one builder writes code, another writes tests from the spec | when an independent test author catches more bugs |

Prefer the split that produces the **fewest shared files**. Shared files are where parallel work collides.

## 3. Lay foundations

Anything multiple builders depend on — shared types, interfaces, DB schema, API contracts, config keys, a new utility — must exist **before** they start, or they'll each invent their own. Either:
- write it yourself (usually best when it's small and design-heavy — it's the part that needs judgment), or
- make it wave 1, verify it, then start wave 2.

Paste the foundation's key signatures into every wave-2 brief.

## 4. File ownership

Give each builder an explicit **owned files** list. Rules:
- A file has at most **one** owner per wave.
- Builders may *read* anything but *edit* only what they own.
- If a builder discovers it needs to change a file it doesn't own, it stops and reports — you decide (do it yourself, or give it to the owner next wave).
- Files everyone wants to touch (route index, barrel exports, a registry, `package.json`, a changelog) — keep them for yourself at integration time, and have builders report the lines they'd add.

## 5. Waves

```
Wave 0 (you):    map · baseline checks · foundations
Wave 1 (Luna):  independent builders in parallel
Verify wave 1
Wave 2 (Luna):  work that depends on wave 1 (integration glue, dependent modules, tests across pieces)
Verify wave 2
Integrate (you): shared files · full test run · cleanup
```

Keep each wave ≤ ~6–8 builders so verification stays thorough. If the item list is long (e.g. 40 components to migrate), batch several items per builder and run multiple waves, verifying a wave before the next — early waves teach you what to put in later briefs.

## 6. Dispatching builders

Use `z9_builder` (or the built-in `worker` agent spawned with model `gpt-6-luna`) with the builder template from `briefing.md`. Each brief includes the stack, check commands, owned files, pasted interfaces, conventions, and the report format. Launch a wave in one message.

When the project uses git, parallel builders editing the same working tree is fine **as long as file ownership doesn't overlap**. For riskier parallel work (big refactors, conflicting experiments), use worktree isolation for each builder so each has its own copy and you merge deliberately.

## 7. Verifying each diff

For each builder report (full checklist in `verification.md`):
1. **Read the diff**, not just the report. Check every changed file is in its owned list.
2. **Rerun its checks yourself** — tests, type-check, lint.
3. **Review against the plan** — does it do what was asked, nothing more? Any invented APIs, swallowed errors, `any`-casts, skipped or weakened tests, hard-coded values, TODOs left behind?
4. **Style** — matches the project's conventions.
5. Accept, fix it yourself (small issues), or re-dispatch with a precise correction.

Red flags that need a closer look: tests modified to pass, broad `try/catch`, disabled lint rules, new dependencies, deleted code outside scope, mocks of the thing under test.

## 8. Integration

1. Apply the shared-file edits builders reported.
2. Remove duplication between builders (two near-identical helpers → one).
3. Run the **full** suite, type-check, lint and build — not just the targeted tests.
4. Compare to the baseline: no new failures; pre-existing failures noted, not silently "fixed" by deleting tests.
5. Read the combined diff once end-to-end for coherence.

## 9. Git hygiene

- Don't let builders commit or push. You commit at the end (only if the user wants commits), with a message describing the whole change.
- If the user wants reviewable history, commit per wave or per subtask after verification.
- Never force-push or rewrite history as part of z9.

## 10. Task-type recipes

**New feature** — you design the contract (types, endpoints, data model) → wave 1: vertical slices, each with its own tests → wave 2: wiring and cross-slice tests → integrate.

**Refactor / rename** — map usages with a researcher → split by module → each builder updates its module and its tests → you update shared exports → full suite.

**Migration (library/framework/API version)** — researcher summarizes the breaking changes from the official migration guide → you write a short "migration rules" block → builders apply the rules per module; paste the rules in every brief → integrate and run everything.

**Test coverage push** — list untested units → builders each take a batch, test style pasted from an existing good test → you check tests actually assert behavior (not just run code) and fail when the code is broken (mutate one line to confirm on a sample).

**Bug sweep / lint or type cleanup** — split by directory → builders fix within scope, report anything needing a design decision rather than guessing → you handle the judgment calls.

**Codebase audit (security, performance, quality)** — research mode, not build mode: researchers per subsystem or per concern report findings with `path:line` and severity → you verify each high-severity finding by reading the code → produce a prioritized report → optionally a build round to fix the confirmed ones.
