"""Fetch ground truth for the research task from the GitHub REST API (~20 calls).
Set GITHUB_TOKEN if the anonymous limit (60/hour) is used up; it is only sent to api.github.com."""
import json, sys, urllib.request, urllib.error, os
HERE = os.path.dirname(os.path.abspath(__file__))
def get(url):
    h = {"Accept": "application/vnd.github+json", "User-Agent": "z9-bench"}
    if os.environ.get("GITHUB_TOKEN"):
        h["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    req = urllib.request.Request(url, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=30) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404: return None
        raise
def snapshot():
    out = {}
    for repo in open(os.path.join(HERE, "repos.txt")).read().split():
        meta = get(f"https://api.github.com/repos/{repo}")
        rel = get(f"https://api.github.com/repos/{repo}/releases/latest")
        out[repo] = {"license": (meta.get("license") or {}).get("spdx_id"), "language": meta.get("language"),
                     "created_year": int(meta["created_at"][:4]), "latest_release": rel["tag_name"] if rel else "none"}
    return out
if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "ground_truth.json")
    json.dump(snapshot(), open(path, "w"), indent=2); print("wrote", path)
