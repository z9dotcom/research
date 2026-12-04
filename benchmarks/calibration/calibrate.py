#!/usr/bin/env python3
"""Calibrate z9's tells gate against HC3 reddit_eli5: human answers vs ChatGPT answers.

Method (after the SynthID-Text calibration): choose the pass threshold on known human text
so that only ~1% of human answers are wrongly flagged, check that the rate holds by text
length, and report on a held-out split.

Rows are split by position: even positions are DEV (tuning), odd positions are TEST (report).
Answers under 50 words are not scored.

  python3 calibrate.py --sweep   # DEV only: human fail and ChatGPT flag rates for allowances 0-4
  python3 calibrate.py           # TEST only: report at --max/--allow, writes results.md and results.json
  python3 calibrate.py --mine    # DEV only: over-represented 3-5 word phrases in ChatGPT answers

Standard library only.
"""
import argparse, glob, json, os, re, sys
from collections import Counter
from statistics import mean

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "z9", "scripts")))
import tells  # noqa: E402

gate = getattr(tells, "gate", None) or (lambda r, m, a: r["density"] <= m or r["score"] <= a)
DEFAULT_ALLOW = getattr(tells, "SHORT_ALLOWANCE", 2)

DATA = os.path.join(HERE, "data", "reddit_eli5_head.jsonl")
HAIKU_DIR = os.path.join(HERE, "samples", "haiku-5.5")
RESULTS_MD = os.path.join(HERE, "results.md")
RESULTS_JSON = os.path.join(HERE, "results.json")
DATASET = "HC3 reddit_eli5 (first 4 MB of Hello-SimpleAI/HC3)"
MIN_WORDS = 50
BUCKETS = [("50-99", 50, 99), ("100-199", 100, 199), ("200-399", 200, 399), ("400+", 400, None)]
LABELS = [b[0] for b in BUCKETS] + ["All"]
SWEEP_ALLOWS = [0, 1, 2, 3, 4]
OLD_ALLOW = 0  # the old rule: density only
MINE_MIN_RATE = 0.02
MINE_MIN_RATIO = 10
MINE_TOP = 50
SENT_END = re.compile(r"[.!?]+|\n+")
TOKEN = re.compile(r"[a-z0-9]+(?:'[a-z0-9]+)*")


def clean(t):
    t = re.sub(r"\s+([.,!?;:%)])", r"\1", t); t = re.sub(r"([(])\s+", r"\1", t)
    t = re.sub(r"\s+'\s*(s|t|re|ve|ll|d|m)\b", r"'\1", t); t = t.replace(" n't", "n't")
    return t


def bucket_of(n):
    for label, lo, hi in BUCKETS:
        if n >= lo and (hi is None or n <= hi):
            return label
    return None


def load_rows():
    rows, bad = [], 0
    with open(DATA, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                bad += 1  # the last line of the head file is usually cut off
    return rows, bad


def split_rows(rows):
    dev, test = rows[0::2], rows[1::2]
    shared = {r["question"] for r in dev} & {r["question"] for r in test}
    assert not shared, f"dev and test share {len(shared)} question(s)"
    return dev, test


def score_answers(rows, split):
    """Score every answer of MIN_WORDS or more. Each item is the tells.analyse result plus metadata."""
    items, skipped = [], {"human": 0, "chatgpt": 0}
    for r in rows:
        for kind, key in (("human", "human_answers"), ("chatgpt", "chatgpt_answers")):
            for ans in r[key]:
                text = clean(ans)
                res = tells.analyse(text)
                if res["words"] < MIN_WORDS:
                    skipped[kind] += 1
                    continue
                res.update(kind=kind, bucket=bucket_of(res["words"]), split=split, text=text)
                items.append(res)
    return items, skipped


def score_haiku():
    paths = sorted(glob.glob(os.path.join(HAIKU_DIR, "*.md")))
    assert len(paths) == 40, f"expected 40 Haiku samples, found {len(paths)}"
    out = []
    for p in paths:
        with open(p, encoding="utf-8") as f:
            res = tells.analyse(f.read())
        res["file"] = os.path.basename(p)
        out.append(res)
    return out


def summary(items, mx, allow):
    flagged = sum(1 for i in items if not gate(i, mx, allow))
    return {"n": len(items), "flagged": flagged,
            "rate": flagged / len(items) if items else None,
            "mean_density": round(mean(i["density"] for i in items), 2) if items else None}


def group_stats(items, kind, mx, allow):
    """Per length bucket and overall ('All') for one kind of answer."""
    out = {}
    for label in LABELS:
        sel = [i for i in items if i["kind"] == kind and (label == "All" or i["bucket"] == label)]
        out[label] = summary(sel, mx, allow)
    return out


def fmt_rate(k, n):
    return "—" if n == 0 else f"{100.0 * k / n:.1f}% ({k}/{n})"


def fmt_dens(d):
    return "—" if d is None else f"{d:.2f}"


def table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    return out + ["| " + " | ".join(r) + " |" for r in rows]


def sweep(dev_items, mx):
    out = []
    for allow in SWEEP_ALLOWS:
        h = group_stats(dev_items, "human", mx, allow)
        c = group_stats(dev_items, "chatgpt", mx, allow)
        out += [f"## allowance {allow}", ""]
        rows = [[L, str(h[L]["n"]), fmt_rate(h[L]["flagged"], h[L]["n"]),
                 str(c[L]["n"]), fmt_rate(c[L]["flagged"], c[L]["n"])] for L in LABELS]
        out += table(["Bucket", "Human n", "Human fail", "ChatGPT n", "ChatGPT flag"], rows) + [""]
    return out


def mine(dev_items):
    chat = [i for i in dev_items if i["kind"] == "chatgpt"]
    human = [i for i in dev_items if i["kind"] == "human"]
    nc, nh = len(chat), len(human)
    cdf, hdf = Counter(), Counter()
    for i in chat:
        cdf.update(ngrams_of(i["text"]))
    for i in human:
        hdf.update(ngrams_of(i["text"]))
    cands = []
    for g, c in cdf.items():
        if c / nc < MINE_MIN_RATE:
            continue
        h = hdf.get(g, 0)
        ratio = (c / nc) / ((h + 1) / nh)  # add-one smoothing on the human count
        if ratio >= MINE_MIN_RATIO:
            cands.append((ratio, c, h, g))
    cands.sort(key=lambda x: (-x[0], -x[1], x[3]))
    return cands, nc, nh


def ngrams_of(text):
    """Set of 3-5 word lowercase phrases (document frequency), never crossing a sentence end."""
    grams = set()
    for sent in SENT_END.split(text.lower().replace("’", "'")):
        toks = TOKEN.findall(sent)
        for n in range(3, 6):
            for i in range(len(toks) - n + 1):
                grams.add(" ".join(toks[i:i + n]))
    return grams


def report(test_items, haiku, skipped, mx, allow, bad, n_test):
    hn, ho = group_stats(test_items, "human", mx, allow), group_stats(test_items, "human", mx, OLD_ALLOW)
    cn, co = group_stats(test_items, "chatgpt", mx, allow), group_stats(test_items, "chatgpt", mx, OLD_ALLOW)
    hk_n, hk_o = summary(haiku, mx, allow), summary(haiku, mx, OLD_ALLOW)
    words = [h["words"] for h in haiku]
    md = [f"Dataset: {DATASET}; split: TEST (odd row positions, held out); max: {mx} per 100 words; allow: {allow}.", ""]
    md += [f"Rows in TEST: {n_test}; unparseable lines dropped: {bad}. Answers under {MIN_WORDS} words are not scored: "
           f"human {skipped['human']}, ChatGPT {skipped['chatgpt']}.", ""]
    md += [f"## Test by length bucket (max {mx}, allow {allow})", ""]
    md += table(["Bucket", "Human n", "Human fail", "Human mean density", "ChatGPT n", "ChatGPT flag",
                 "ChatGPT mean density"],
                [[L, str(hn[L]["n"]), fmt_rate(hn[L]["flagged"], hn[L]["n"]), fmt_dens(hn[L]["mean_density"]),
                  str(cn[L]["n"]), fmt_rate(cn[L]["flagged"], cn[L]["n"]), fmt_dens(cn[L]["mean_density"])]
                 for L in LABELS])
    md += ["", f"## Old rule (allowance 0, density only) side by side with allow {allow}", ""]
    md += table(["Bucket", f"Human fail, allow {allow}", "Human fail, allow 0 (old)",
                 f"ChatGPT flag, allow {allow}", "ChatGPT flag, allow 0 (old)"],
                [[L, fmt_rate(hn[L]["flagged"], hn[L]["n"]), fmt_rate(ho[L]["flagged"], ho[L]["n"]),
                  fmt_rate(cn[L]["flagged"], cn[L]["n"]), fmt_rate(co[L]["flagged"], co[L]["n"])]
                 for L in LABELS])
    md += ["", f"## Haiku 5.5 held-out sample ({len(haiku)} answers, not cleaned, all scored; "
           f"{min(words)}-{max(words)} words)", ""]
    md += table(["Rule", "Haiku flag", "Haiku mean density"],
                [[f"allow {allow}", fmt_rate(hk_n["flagged"], hk_n["n"]), fmt_dens(hk_n["mean_density"])],
                 ["allow 0 (old)", fmt_rate(hk_o["flagged"], hk_o["n"]), fmt_dens(hk_o["mean_density"])]])
    payload = {"dataset": DATASET, "split": "test", "max": mx, "allow": allow, "old_allow": OLD_ALLOW,
               "unparseable_lines": bad, "rows_test": n_test, "skipped_under_50_words": skipped,
               "test": {"chosen": {"human": hn, "chatgpt": cn}, "old": {"human": ho, "chatgpt": co}},
               "haiku": {"n": len(haiku), "chosen": hk_n, "old": hk_o}}
    return "\n".join(md) + "\n", payload


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--sweep", action="store_true", help="DEV only: fail rates for allowances 0-4")
    mode.add_argument("--mine", action="store_true", help="DEV only: over-represented ChatGPT phrases")
    ap.add_argument("--max", type=float, default=1.0, help="density limit per 100 words (default 1.0)")
    ap.add_argument("--allow", type=int, default=DEFAULT_ALLOW,
                    help=f"score allowance, 0 = density only (default {DEFAULT_ALLOW})")
    a = ap.parse_args()

    rows, bad = load_rows()
    dev_rows, test_rows = split_rows(rows)

    if a.sweep or a.mine:
        dev_items, skipped = score_answers(dev_rows, "dev")
        print(f"Dataset: {DATASET}; split: DEV (even row positions); {len(dev_rows)} rows; "
              f"unparseable lines dropped: {bad}.")
        print(f"Answers under {MIN_WORDS} words are not scored: human {skipped['human']}, "
              f"ChatGPT {skipped['chatgpt']}.\n")
        if a.sweep:
            print(f"# Sweep on DEV (max {a.max} per 100 words); fail = flagged by the gate\n")
            print("\n".join(sweep(dev_items, a.max)))
        else:
            cands, nc, nh = mine(dev_items)
            print(f"# Mined phrases on DEV: ChatGPT docs {nc}, human docs {nh}; 3-5 words; "
                  f"ChatGPT doc rate >= {MINE_MIN_RATE:.0%} and ratio >= {MINE_MIN_RATIO}x, "
                  f"ratio uses human rate (h+1)/{nh}; {len(cands)} candidates.\n")
            md = table(["#", "Phrase", "ChatGPT docs", "Human docs", "Ratio"],
                       [[str(k), g, f"{100.0 * c / nc:.1f}% ({c}/{nc})", f"{100.0 * h / nh:.1f}% ({h}/{nh})",
                         f"{r:.1f}x"]
                        for k, (r, c, h, g) in enumerate(cands[:MINE_TOP], 1)])
            print("\n".join(md))
        return

    test_items, skipped = score_answers(test_rows, "test")
    haiku = score_haiku()
    md, payload = report(test_items, haiku, skipped, a.max, a.allow, bad, len(test_rows))
    payload["dataset"] = DATASET
    with open(RESULTS_MD, "w", encoding="utf-8") as f:
        f.write(md)
    with open(RESULTS_JSON, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
        f.write("\n")
    print(md, end="")


if __name__ == "__main__":
    main()
