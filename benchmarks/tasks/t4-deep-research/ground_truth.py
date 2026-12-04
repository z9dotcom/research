#!/usr/bin/env python3
"""Fetch the live answers for t4-deep-research. Usage: python3 ground_truth.py [out.json]
Set GITHUB_TOKEN to avoid GitHub's anonymous rate limit (it is only sent to api.github.com)."""
import json, os, re, sys, urllib.request

def get(url, raw=False):
    h = {"User-Agent": "z9-benchmark-ground-truth"}
    if url.startswith("https://api.github.com/") and os.environ.get("GITHUB_TOKEN"):
        h["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=60) as r:
        body = r.read().decode()
    return body if raw else json.loads(body)

def releases(repo):
    out, page = [], 1
    while True:
        batch = get(f"https://api.github.com/repos/{repo}/releases?per_page=100&page={page}")
        out += batch
        if len(batch) < 100:
            return out
        page += 1

def main():
    gh = "https://api.github.com/repos/"
    cli = sorted(releases("cli/cli"), key=lambda r: r["published_at"] or "9999")
    fzf = releases("junegunn/fzf")
    gomod = get("https://raw.githubusercontent.com/junegunn/fzf/master/go.mod", raw=True)
    httpcore = get("https://pypi.org/pypi/httpcore/json")["info"]["version"]
    flask = get("https://pypi.org/pypi/flask/json")["info"]["requires_python"]
    axum = get("https://crates.io/api/v1/crates/axum/0.1.0")["version"]["created_at"][:10]
    go = [x["version"] for x in get("https://go.dev/dl/?mode=json") if x["stable"]][0]
    truth = {
        "q1": get(gh + "pallets/jinja")["created_at"][:4],
        "q2": cli[0]["tag_name"],
        "q3": str(sum(1 for r in fzf if (r["published_at"] or "").startswith("2025"))),
        "q4": get(gh + "expressjs/body-parser")["created_at"][:4],
        "q5": re.search(r"^go\s+(\S+)", gomod, re.M).group(1),
        "q6": httpcore,
        "q7": flask,
        "q8": axum,
        "q9": go,
        "q10": get(gh + "tiangolo/sqlmodel")["owner"]["login"],
    }
    text = json.dumps(truth, indent=2)
    if len(sys.argv) > 1:
        open(sys.argv[1], "w").write(text + "\n")
    print(text)

if __name__ == "__main__":
    main()
