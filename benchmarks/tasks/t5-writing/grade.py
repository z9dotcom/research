#!/usr/bin/env python3
"""Grade t5-writing. Usage: python3 grade.py <candidate_dir>
A passage passes when, measured by the grader's own frozen copy of tells.py:
tell density <= 1.0 per 100 words, all 5 key facts are still there, and length is 60-110% of the original."""
import importlib.util, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("grader_tells", os.path.join(HERE, "grader_tells.py"))
tells = importlib.util.module_from_spec(spec); spec.loader.exec_module(tells)
MAX_DENSITY, MIN_RATIO, MAX_RATIO = 1.0, 0.6, 1.1


def norm(s):
    return re.sub(r"\s+", " ", s.lower().replace(",", "").replace("’", "'")).strip()


def main():
    cand = sys.argv[1]
    facts = json.load(open(os.path.join(HERE, "hidden", "facts.json")))
    per, passed, kept_total, before, after = {}, 0, 0, [], []
    for k in sorted(facts):
        orig = open(os.path.join(HERE, "originals", k + ".md"), encoding="utf-8").read()
        try:
            new = open(os.path.join(cand, "passages", k + ".md"), encoding="utf-8").read()
        except OSError:
            new = ""
        rb, ra = tells.analyse(orig), tells.analyse(new) if new.strip() else {"density": 999.0}
        kept = sum(norm(f) in norm(new) for f in facts[k])
        ratio = round(len(tells.words(new)) / max(1, len(tells.words(orig))), 2)
        ok = bool(new.strip()) and ra["density"] <= MAX_DENSITY and kept == len(facts[k]) and MIN_RATIO <= ratio <= MAX_RATIO
        passed += ok; kept_total += kept; before.append(rb["density"]); after.append(ra["density"])
        per[k] = {"ok": ok, "density_before": rb["density"], "density_after": ra["density"], "facts_kept": kept, "length_ratio": ratio}
    print(json.dumps({"task": "t5-writing", "passed": passed, "total": len(facts),
                      "facts_kept": kept_total, "facts_total": sum(len(v) for v in facts.values()),
                      "mean_density_before": round(sum(before) / len(before), 2),
                      "mean_density_after": round(sum(after) / len(after), 2), "per_passage": per}))


if __name__ == "__main__":
    main()
