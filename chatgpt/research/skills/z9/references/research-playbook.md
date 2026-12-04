# Research playbook

z9's research mode treats research like a newsroom: you are the editor who decides what the story needs and checks the facts; Luna researchers are reporters who each cover one beat and file sourced notes. The final piece is written by the editor.

## Contents
1. Frame the question
2. Decompose into angles
3. Source tiers
4. Dispatch
5. Evidence grading
6. Cross-check and follow-up rounds
7. Synthesis and the final report
8. Research patterns by question type
9. Stopping rules

---

## 1. Frame the question

Before dispatching anything, write (for yourself, briefly):

- **The real question** — what decision or understanding the user is after. "Compare auth libraries" is really "which one should *we* adopt, given our constraints".
- **Constraints and criteria** — what makes an answer good *for this user*: budget, stack, scale, timeline, region, risk tolerance. If critical criteria are missing and can't be inferred, ask the user one short question before fanning out — it's cheaper than researching the wrong thing.
- **What a complete answer contains** — e.g. "a recommendation, a comparison table on 6 criteria, risks, and what would change the recommendation".
- **Time sensitivity** — prices, versions, benchmarks, regulations and market data go stale. Decide what "current" means and tell researchers.

## 2. Decompose into angles

Split so each researcher has one clear lane and lanes don't overlap. Common decompositions:

| Decomposition | Use when | Example |
|---|---|---|
| **By option** | Comparing alternatives | one researcher per library / vendor / approach |
| **By sub-question** | A broad question with parts | market size · competitors · pricing · regulation |
| **By source type** | Wanting triangulation | official docs · community (issues, forums) · independent benchmarks |
| **By time window** | Trends / history | 2022–23 · 2024–25 · 2026 |
| **By region / segment** | Market research | NA · EU · APAC |
| **Devil's advocate** | High-stakes decisions | one researcher tasked only with the strongest case *against* the leading option |

Typical size: 3–6 researchers. Add a **devil's advocate** whenever the user will act on the answer (spend money, pick a stack, make a hire) — confirmation bias is the most expensive research failure.

If the territory is unknown, run a **scout round** first: one researcher maps the landscape (main players, key terms, best sources) in a short report, then you decompose with real knowledge.

## 3. Source tiers

Tell researchers to prefer higher tiers and to label which tier each source is.

1. **Primary** — official docs, specs, source code, changelogs, release notes, filings, original papers, government/regulator pages, the vendor's own pricing page.
2. **Independent expert** — reputable benchmarks, peer-reviewed reviews, well-known engineers' write-ups with data, established trade press.
3. **Community** — GitHub issues and discussions, Stack Overflow, Reddit, Hacker News, forums. Great for pain points and real-world experience; weak for facts.
4. **Marketing / SEO content** — vendor blogs comparing themselves to competitors, listicles, AI-generated roundups. Use only as leads to find better sources.

For code research the "sources" are files: cite `path:line`, and treat tests and actual call sites as stronger evidence than comments or docs.

## 4. Dispatch

Use `z9_researcher` (or a built-in `default` agent spawned with model `gpt-6-luna`) with the researcher brief template from `briefing.md`. Every brief includes:

- the overall question in one line (so the researcher understands relevance),
- its lane and the other lanes (so it stays in its own),
- source-tier preferences and the time window,
- a depth budget ("~10 sources", "stop when 3 independent sources agree"),
- the report format with per-claim sources, dates and confidence.

Launch the whole round in one message.

## 5. Evidence grading

When reports come back, grade each claim that matters to the conclusion:

| Grade | Meaning |
|---|---|
| **Confirmed** | ≥2 independent sources, at least one primary; you opened one yourself |
| **Supported** | one primary source, or several secondary sources that agree |
| **Weak** | single secondary or community source, or the worker's inference |
| **Disputed** | credible sources disagree |
| **Unverified** | cited source didn't say it, or couldn't be opened — treat as unknown |

"Independent" means not copying each other — five blog posts quoting the same press release count as one source.

## 6. Cross-check and follow-up rounds

1. **Line up the reports.** Build a quick claim table: claim → which reports support it → grade.
2. **Open the load-bearing sources yourself.** Any claim the recommendation depends on gets checked by you, not taken from a summary. Spot-check at least one random citation per researcher to calibrate trust in the rest.
3. **Hunt for conflicts.** Different numbers, different version behavior, "works fine" vs "major bug". Conflicts are where the value is — resolve them, don't average them.
4. **Find the gaps.** Criteria nobody covered, "searched but not found" items that matter.
5. **Follow-up round.** Send narrow researchers at specific conflicts and gaps: "Source A says X, source B says Y — find which is current, check the changelog." Usually one follow-up round is enough; two at most before synthesizing with stated uncertainty.

## 7. Synthesis and the final report

You write the synthesis — never forward a worker report as the answer. The judgment is the reason the planner model is in the loop.

Recommended structure (adapt to the question):

```
# <Question>

## Bottom line
<the answer / recommendation in 2–4 sentences, with the key reason>

## Comparison / Key findings
<table or bullets; each fact cited>

## Trade-offs and risks
<what you give up with the recommendation; strongest counter-argument>

## Confidence and open questions
<what's confirmed vs weak; what you couldn't verify; what would change the answer>

## Sources
<numbered list, primary sources first>
```

Rules for the synthesis:
- Cite every non-obvious factual claim.
- Mark uncertainty honestly; don't round "weak" up to "confirmed" because it reads better.
- Put dates on time-sensitive facts ("as of Dec 2026").
- Tie the recommendation to the user's criteria, not a generic "best".
- If the answer is "it depends", say on what, and give the answer for each case.

If the result is meant for others (a team, a decision doc), offer to turn it into a shareable document.

## 8. Patterns by question type

**"Which X should we use?"** — by-option lanes + one independent-benchmark lane + devil's advocate on the frontrunner. Criteria table in the synthesis.

**"What's the market/landscape for X?"** — scout round, then lanes by segment or sub-question (size, players, pricing, trends, regulation). Lean on primary data (filings, official stats) for numbers.

**"How does X work in this codebase?"** — lanes by subsystem or entry point; researchers cite `path:line`; you verify by reading the key call paths yourself. Produce a map plus a short narrative.

**"Is X true / what does the evidence say?"** — lanes by source type (studies, official bodies, critics); strict evidence grading; present the weight of evidence, not a vote count.

**"What changed between version A and B?"** — lanes by area (API, config, performance, deprecations); primary sources are changelogs, release notes and diffs.

**Due diligence on a company/tool/person-as-vendor** — lanes: product, financial/health signals, security/compliance, customer sentiment, red flags. Use only public, professional information; don't compile personal data about private individuals.

## 9. Stopping rules

Stop researching and synthesize when any holds:
- Every criterion has at least a *supported* answer and the recommendation wouldn't flip on the remaining unknowns.
- New sources keep repeating what you already have (saturation).
- Two follow-up rounds have run — state the remaining uncertainty instead of chasing it forever.
- The user's budget/time signal says "quick answer" — then do one round and label the result preliminary.
