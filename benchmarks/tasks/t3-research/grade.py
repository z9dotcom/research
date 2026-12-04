"""python3 grade.py <candidate_dir> [truth.json ...] -> one JSON line. A release tag counts if it matches ANY truth snapshot
(snapshots are taken before and after the runs, so a release published mid-benchmark isn't held against anyone)."""
import json, sys, os, glob
HERE = os.path.dirname(os.path.abspath(__file__))
cand = sys.argv[1]
truths = [json.load(open(p)) for p in (sys.argv[2:] or sorted(glob.glob(os.path.join(HERE, "ground_truth*.json"))))]
fields = ["license", "language", "created_year", "latest_release"]
MISSING = object()
norm = lambda v: "<missing>" if v is MISSING or v is None else str(v).strip().lower()
try: ans = json.load(open(os.path.join(cand, "answers.json")))
except Exception: ans = {}
ans = {k.strip().lower(): v for k, v in ans.items()} if isinstance(ans, dict) else {}
per_field = {f: 0 for f in fields}; per_repo = {}; sourced = 0
for repo in truths[0]:
    a = ans.get(repo.lower()) or {}
    if not isinstance(a, dict): a = {}
    if str(a.get("source", "")).startswith("http"): sourced += 1
    ok = 0
    for f in fields:
        if any(norm(a.get(f, MISSING)) == norm(t[repo][f] if t[repo][f] is not None else "none") for t in truths):
            per_field[f] += 1; ok += 1
    per_repo[repo] = ok
total = len(truths[0]) * len(fields)
print(json.dumps({"task": "t3-research", "correct": sum(per_field.values()), "total": total,
                  "per_field": per_field, "sourced_entries": sourced, "per_repo": per_repo}))
