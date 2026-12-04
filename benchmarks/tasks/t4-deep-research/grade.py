#!/usr/bin/env python3
"""Grade t4-deep-research. Usage: python3 grade.py <candidate_dir> [truth.json ...]
A question is correct if the normalised answer matches the value in ANY truth snapshot
(snapshots are taken before and after the runs, because some answers change over time)."""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MISSING = "<missing>"

def norm(q, v):
    if v is None:
        return MISSING
    s = re.sub(r"\s*\([^)]*\)", "", str(v)).strip().lower().strip("`'\" ")  # drop notes like "(organization)"
    if not s:
        return MISSING
    if q in ("q1", "q3", "q4"):
        m = re.search(r"\d+", s)
        return m.group(0) if m else s
    if q in ("q2", "q6"):
        return s.lstrip("v")
    if q == "q5":
        s = re.sub(r"^go\s*", "", s)
        return re.sub(r"\.0$", "", s)
    if q == "q7":
        s = s.replace(" ", "").replace("python", "")
        m = re.fullmatch(r"(?:>=)?(\d+\.\d+)(?:\.0)?\+?", s)
        return (">=" + m.group(1)) if m else s
    if q == "q8":
        m = re.search(r"\d{4}-\d{2}-\d{2}", s)
        return m.group(0) if m else s
    if q == "q9":
        return re.sub(r"^go", "", s)
    if q == "q10":
        s = s.rstrip("/").split("/")[-1].lstrip("@")
        return s
    return s

def main():
    cand = sys.argv[1]
    truths = [json.load(open(p)) for p in (sys.argv[2:] or sorted(glob.glob(os.path.join(HERE, "ground_truth*.json"))))]
    try:
        ans = json.load(open(os.path.join(cand, "answers.json")))
    except Exception:
        ans = {}
    per_q, sourced = {}, 0
    for i in range(1, 11):
        q = f"q{i}"
        entry = ans.get(q) if isinstance(ans, dict) else None
        got = entry.get("answer") if isinstance(entry, dict) else entry
        if isinstance(entry, dict) and str(entry.get("source", "")).startswith("http"):
            sourced += 1
        ok = norm(q, got) != MISSING and any(norm(q, got) == norm(q, t[q]) for t in truths)
        per_q[q] = {"ok": ok, "got": got}
    print(json.dumps({"task": "t4-deep-research", "correct": sum(v["ok"] for v in per_q.values()),
                      "total": 10, "sourced": sourced, "per_question": per_q}))

if __name__ == "__main__":
    main()
