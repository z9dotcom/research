#!/usr/bin/env python3
"""tells.py: find the stylistic tells that make prose read as machine-written.

A deterministic checker for z9's writing mode. It flags stock vocabulary, stock phrases,
formulaic structures, punctuation habits and vague attribution, and reports a density
(weighted tells per 100 words). It is a style checklist, not an AI detector: plenty of
human writing trips a few of these, and clean text can still be machine-written.

  python3 tells.py FILE                     # report tells in FILE
  python3 tells.py --compare ORIG NEW       # also check NEW keeps ORIG's facts and length
  python3 tells.py --max 1.0 [--allow N] FILE  # exit 1 if density is above 1.0 per 100 words
                                            # and score is above N (default 2; --allow 0 = density only)
  python3 tells.py --json FILE              # machine-readable output

Facts checked by --compare: numbers (with units/commas normalised), dates, money, version
numbers, URLs, `code spans`, and multi-word capitalised names that appear in ORIG.
Standard library only.
"""
import argparse, json, re, sys

# --- what counts as a tell --------------------------------------------------
# Each entry: (category, weight, regex). Weight 2 = strong tell, 1 = mild.
WORDS_STRONG = [
    "delve", "delves", "delving", "tapestry", "testament", "realm", "multifaceted", "bustling",
    "nestled", "embark", "embarks", "embarking", "plethora", "myriad", "intricate", "intricacies",
    "meticulous", "meticulously", "underscore", "underscores", "underscoring", "showcase",
    "showcases", "showcasing", "boasts", "commendable", "ever-evolving", "ever-changing",
    "game-changer", "game-changing", "unleash", "unleashes", "unlock the", "harness the power",
    "seamless", "seamlessly", "synergy", "synergies", "vibrant", "pivotal", "paramount",
]
WORDS_MILD = [
    "foster", "fosters", "fostering", "leverage", "leverages", "leveraging", "robust",
    "holistic", "transformative", "cutting-edge", "groundbreaking", "elevate", "elevates",
    "streamline", "streamlines", "empower", "empowers", "empowering", "navigate the",
    "navigating the", "landscape of", "the landscape", "resonate", "resonates", "noteworthy",
    "invaluable", "comprehensive", "crucial", "dynamic", "innovative", "enhance", "enhances",
    "endeavor", "endeavors", "interplay", "nuanced", "profound", "profoundly", "truly",
    "incredibly", "remarkably", "genuinely", "deeply",
]
PHRASES = [  # stock phrases, openers and closers (weight 2)
    r"in today'?s (fast-paced|digital|modern|ever[- ]changing|rapidly evolving) (world|landscape|age|era)",
    r"in the (world|realm|landscape) of",
    r"when it comes to",
    r"plays? an? (crucial|pivotal|vital|key|significant|important) role",
    r"a (wide|broad|diverse) (range|array|variety) of",
    r"(stands|serves) as a (testament|reminder|beacon)",
    r"a testament to",
    r"it(?:'?s| is) (also )?(important|crucial|essential) to (note|remember|understand|keep in mind|consider)",
    r"it(?:'?s| is) (also )?worth (noting|mentioning)",
    r"there are (a few|several|many|a number of) (reasons|factors|ways)( why)?",  # mined from HC3 (dev half)
    r"\bso,? in short\b",
    r"whether you'?re an? [^.,;]{1,40}? or an?",
    r"let'?s (dive|delve) in",
    r"dive (deep )?into",
    r"at the end of the day",
    r"the (key|main) takeaway",
    r"in (conclusion|summary)",
    r"to sum (it )?up",
    r"rich (history|tapestry|heritage|culture)",
    r"look no further",
    r"(i hope this helps|happy to help|feel free to (reach out|ask)|let me know if)",
    r"(?<!know )if you have any (other |further |more )?questions",
    r"(^|\n)\s*(certainly|absolutely|great question|of course)[!,.]",
    r"(paving|pave) the way",
    r"(more|now) than ever( before)?",
    r"(navigate|navigating) the complexities",
    r"(not only|not just|not merely) [^.;:]{1,70}?,? but (also )?",
    r"despite (these|its|the) (challenges|setbacks|limitations)",
    r"(^|\n)\s*here (are|is) (several|some|a few|the)\b",
    r"marking a (pivotal|significant|key|major) (moment|milestone|step)",
    r"\b(serves|stands) as (a|an|the)\b",
]
STRUCTURE = [  # formulaic structures (weight 2)
    (r"\b(it'?s|this is|that'?s|it is|this isn'?t|it isn'?t) not (just |only |merely )?[^.;!?]{1,60}?[,;:—–]\s*(it'?s|this is|that'?s|it is)\b", "negative parallelism"),
    (r"(^|[.!?]\s+)(ultimately|overall|in essence|essentially|notably|importantly|interestingly|moreover|furthermore|additionally),", "signpost opener"),
    (r",\s+(highlighting|underscoring|emphasizing|emphasising|reflecting|showcasing|demonstrating|illustrating|signaling|signalling|cementing|solidifying) (its|their|the|a|an|how)\b", "participle tail"),
]
ATTRIBUTION = [  # vague attribution and puffery (weight 1)
    r"\b(experts|studies|research|critics|many|some) (say|says|suggest|suggests|show|shows|believe|believes|argue|argues|agree)\b",
    r"\bit is (widely|generally|often) (believed|considered|recognized|acknowledged)\b",
    r"\b(widely|highly) regarded\b",
    r"\bbreathtaking\b", r"\bstunning\b", r"\bunparalleled\b", r"\bworld-class\b", r"\bstate-of-the-art\b",
]
FORMAT = [  # markdown habits (weight 1)
    (r"^\s*[-*]\s+\*\*[^*\n]{1,40}:\*\*", "bold inline label in a bullet"),
    (r"^\s*[-*]\s+[\U0001F300-\U0001FAFF☀-➿]", "emoji bullet"),
]
EM_DASH_ALLOWANCE = 200  # one em dash per 200 words is fine; beyond that each one counts
SHORT_ALLOWANCE = 2  # tells of score <= this always pass --max (see gate)


def compile_rules():
    rules = []
    for w in WORDS_STRONG:
        rules.append(("vocabulary", 2, re.compile(r"\b" + re.escape(w) + r"\b", re.I), w))
    for w in WORDS_MILD:
        rules.append(("vocabulary", 1, re.compile(r"\b" + re.escape(w) + r"\b", re.I), w))
    for p in PHRASES:
        rules.append(("stock phrase", 2, re.compile(p, re.I), None))
    for p, label in STRUCTURE:
        rules.append(("structure", 2, re.compile(p, re.I | re.M), label))
    for p in ATTRIBUTION:
        rules.append(("vague attribution / puffery", 1, re.compile(p, re.I), None))
    for p, label in FORMAT:
        rules.append(("formatting", 1, re.compile(p, re.M), label))
    return rules


RULES = compile_rules()


def strip_code(text):
    """Ignore fenced code blocks and inline code: tells there aren't prose."""
    text = re.sub(r"```.*?```", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    return re.sub(r"`[^`\n]*`", "", text)


def words(text):
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9'’-]*", text)


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def analyse(text):
    prose = strip_code(text)
    n_words = max(1, len(words(prose)))
    hits, seen = [], set()
    for cat, weight, rx, label in RULES:
        for m in rx.finditer(prose):
            key = (m.start(), m.end())
            if any(s <= m.start() < e for s, e in seen if cat == "vocabulary"):
                continue
            seen.add(key)
            hits.append({"category": cat, "weight": weight, "line": line_of(prose, m.start()),
                         "match": m.group(0).strip()[:80], "rule": label or m.group(0).strip().lower()[:40]})
    # Only the Unicode em dash counts: typed " -- " is a keyboard habit in human forum writing
    # (68 double hyphens vs 9 em dashes in the human half of HC3), while models emit "—".
    dashes = [m.start() for m in re.finditer(r"—", prose)]
    allowed = n_words // EM_DASH_ALLOWANCE
    for pos in dashes[allowed:]:
        hits.append({"category": "punctuation", "weight": 1, "line": line_of(prose, pos),
                     "match": "—", "rule": "em dash beyond 1 per %d words" % EM_DASH_ALLOWANCE})
    score = sum(h["weight"] for h in hits)
    by_cat = {}
    for h in hits:
        by_cat[h["category"]] = by_cat.get(h["category"], 0) + h["weight"]
    return {"words": n_words, "score": score, "density": round(100.0 * score / n_words, 2),
            "by_category": by_cat, "em_dashes": len(dashes), "hits": sorted(hits, key=lambda h: h["line"])}


def gate(result, max_density, allowance=SHORT_ALLOWANCE):
    """Style pass/fail for --max. A couple of tells mean little in a short text, so a score
    at or under the allowance always passes. The allowance was set so that about 1% of
    human answers fail (see benchmarks/calibration/).
    """
    return result["density"] <= max_density or result["score"] <= allowance


# --- fact preservation ------------------------------------------------------
FACT_PATTERNS = [
    r"https?://\S+",                                             # URLs
    r"`[^`\n]+`",                                                # code spans
    r"\bv?\d+\.\d+(?:\.\d+)+\b",                                 # version numbers
    r"[$€£]\s?\d[\d,]*(?:\.\d+)?(?:\s?(?:million|billion|k))?",  # money
    r"\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.? \d{1,2}(?:st|nd|rd|th)?,? \d{4}\b",  # dates
    r"\b\d[\d,]*(?:\.\d+)?%?",                                   # other numbers
    r"\b(?:Dr|Mr|Mrs|Ms|Prof)\.? [A-Z][a-z]+(?: [A-Z][a-z]+)*",  # titled names
    r"\b[A-Z][a-z]+(?: (?:de|van|von|da|of|the) )?(?: ?[A-Z][a-z]+){1,3}\b",  # capitalised multi-word names
]
STOP_CAPS = {"In", "The", "This", "That", "It", "A", "An", "And", "But", "Or", "As", "At", "On", "For", "With", "We", "Our", "Its", "If", "When", "Whether"}


def norm(s):
    s = s.lower().replace(",", "").replace("’", "'")
    return re.sub(r"\s+", " ", s).strip(" .")


def facts(text):
    found = []
    for p in FACT_PATTERNS:
        for m in re.finditer(p, text, re.I if "jan|feb" in p else 0):
            f = m.group(0).strip()
            if p.startswith(r"\b[A-Z]"):
                parts = f.split()
                while parts and parts[0] in STOP_CAPS:
                    parts = parts[1:]
                if len(parts) < 2:
                    continue
                f = " ".join(parts)
            if re.fullmatch(r"\d", f):
                continue  # single digits are too often reworded ("three" vs "3")
            found.append(f)
    out, seen = [], set()
    for f in found:
        if norm(f) not in seen:
            seen.add(norm(f)); out.append(f)
    return out


def compare(orig, new):
    nn = norm(new)
    missing = [f for f in facts(orig) if norm(f) not in nn]
    ratio = round(len(words(strip_code(new))) / max(1, len(words(strip_code(orig)))), 2)
    return {"missing_facts": missing, "length_ratio": ratio}


# --- CLI ----------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*", help="file(s) to check, or - for stdin")
    ap.add_argument("--compare", nargs=2, metavar=("ORIG", "NEW"), help="check NEW against ORIG for facts and length")
    ap.add_argument("--max", type=float, help="fail (exit 1) if density is above this")
    ap.add_argument("--allow", type=int, default=SHORT_ALLOWANCE,
                    help="with --max: also pass if score is at or below this (0 = density only)")
    ap.add_argument("--min-ratio", type=float, default=0.6, help="with --compare: shortest allowed length ratio")
    ap.add_argument("--max-ratio", type=float, default=1.1, help="with --compare: longest allowed length ratio")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    targets = list(a.files)
    if a.compare:
        targets = [a.compare[1]]
    if not targets:
        ap.error("give a file, - for stdin, or --compare ORIG NEW")
    ok, results = True, {}
    for t in targets:
        text = sys.stdin.read() if t == "-" else open(t, encoding="utf-8").read()
        r = analyse(text)
        if a.compare:
            r.update(compare(open(a.compare[0], encoding="utf-8").read(), text))
            if r["missing_facts"] or not (a.min_ratio <= r["length_ratio"] <= a.max_ratio):
                ok = False
        if a.max is not None:
            passed = gate(r, a.max, a.allow)
            r["gate"] = {"max": a.max, "allow": a.allow, "pass": passed}
            if not passed:
                ok = False
        results[t] = r
    if a.json:
        print(json.dumps(results if len(results) > 1 else next(iter(results.values())), indent=2))
    else:
        for t, r in results.items():
            print(f"{t}: {r['words']} words, tell score {r['score']}, density {r['density']} per 100 words")
            if r["by_category"]:
                print("  by category: " + ", ".join(f"{k} {v}" for k, v in sorted(r["by_category"].items(), key=lambda kv: -kv[1])))
            for h in r["hits"][:40]:
                print(f"  line {h['line']:>3}  [{h['category']}] {h['match']}")
            if len(r["hits"]) > 40:
                print(f"  ... {len(r['hits']) - 40} more")
            if "missing_facts" in r:
                print(f"  length ratio {r['length_ratio']} (allowed {a.min_ratio}–{a.max_ratio})")
                print("  missing facts: " + (", ".join(r["missing_facts"]) if r["missing_facts"] else "none"))
            if "gate" in r:
                g = r["gate"]
                print(f"  gate: density <= {g['max']} or score <= {g['allow']}: {'pass' if g['pass'] else 'fail'}")
        print("PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
