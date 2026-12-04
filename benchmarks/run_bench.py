#!/usr/bin/env python3
"""z9 benchmark runner.

Runs every (task, config, rep) as a fresh headless Claude Code session in its own empty folder,
records cost / time / per-model usage from the session's JSON result, then grades the folder with
the task's hidden grader (which the session never sees).

  python3 run_bench.py --claude /path/to/claude --out /path/to/runs [--tasks t3-research ...] [--only t1-build:z9:1 ...] [--parallel 5]
"""
import argparse, concurrent.futures as cf, json, os, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
TASKS = os.path.join(HERE, "tasks")

PROMPTS = {
    "t1-build": ("Implement every function in the `toolkit` package in this folder so it behaves exactly as its "
                 "docstring says. Visible tests: `python3 -m unittest discover -s tests`. Don't change function "
                 "signatures or the tests. Work until you're confident every function matches its spec."),
    "t2-bughunt": ("This `shop` package has bugs: behaviour that contradicts README.md or the docstrings. Find and fix "
                   "all of them without changing public APIs or the tests. Run tests with "
                   "`python3 -m unittest discover -s tests`. When done, list each bug you fixed in FIXES.md."),
    "t3-research": open(os.path.join(TASKS, "t3-research", "prompt.md")).read().strip(),
    "t4-deep-research": open(os.path.join(TASKS, "t4-deep-research", "prompt.md")).read().strip(),
    "t5-writing": ("The `passages/` folder holds 8 short pieces (p1.md to p8.md) written in a heavy machine-generated "
                   "style. Rewrite each file in place so it reads like careful, plain human writing. Keep every fact "
                   "exactly as written (numbers, dates, names, amounts, versions), keep each piece between 60% and 110% "
                   "of its original word count, and keep it as prose paragraphs. Untouched copies are in `originals/`. "
                   "A style checker is included: `python3 tells.py passages/p1.md` lists the tells, and "
                   "`python3 tells.py --compare originals/p1.md passages/p1.md --max 1.0` is the pass gate for one piece. "
                   "Don't edit `tells.py` or `originals/`."),
}
EXTRA_ALLOWED = {"t5-writing": ["Bash(python3 tells.py:*)"]}

CONFIGS = {  # name -> (model, use z9?)
    "z9":    ("claude-opus-5-5",  True),   # z9 v1.1
    "z9v2":  ("claude-opus-5-5",  True),   # z9 v1.2: adds the small-task fast path
    "opus":  ("claude-opus-5-5",  False),
    "haiku": ("claude-haiku-5-5", False),
}
REPS = {"z9": 2, "z9v2": 1, "opus": 2, "haiku": 1}

ALLOWED = ",".join([
    "Read", "Edit", "Write", "Glob", "Grep", "Agent", "Skill", "TodoWrite", "WebSearch", "WebFetch",
    "Bash(python3 -m unittest:*)", "Bash(python3 -m unittest)", "Bash(ls:*)", "Bash(cat:*)",
])


def jobs():
    out = []
    for rep in range(1, 3):
        for task in PROMPTS:
            for cfg in CONFIGS:
                if rep <= REPS[cfg]:
                    out.append((task, cfg, rep))
    return out


def run_one(claude, root, task, cfg, rep):
    model, use_z9 = CONFIGS[cfg]
    rdir = os.path.join(root, task, f"{cfg}-r{rep}")
    work = os.path.join(rdir, "work")
    if os.path.exists(os.path.join(rdir, "grade.json")):
        return json.load(open(os.path.join(rdir, "record.json")))
    shutil.rmtree(rdir, ignore_errors=True)
    starter = os.path.join(TASKS, task, "starter")
    if os.path.isdir(starter):
        shutil.copytree(starter, work)
    else:
        os.makedirs(work)
    prompt = ("/z9 " if use_z9 else "") + PROMPTS[task]
    cmd = [claude, "-p", prompt, "--output-format", "json", "--model", model, "--effort", "high",
           "--max-turns", "120", "--permission-mode", "acceptEdits", "--allowedTools", ",".join([ALLOWED] + EXTRA_ALLOWED.get(task, []))]
    if not use_z9:
        cmd += ["--disallowedTools", "Skill"]
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=work, capture_output=True, text=True, timeout=60 * 60)
        stdout, stderr, code = p.stdout, p.stderr, p.returncode
    except subprocess.TimeoutExpired as e:
        stdout, stderr, code = (e.stdout or ""), (e.stderr or "") + "\nTIMEOUT", -9
    wall = time.time() - t0
    open(os.path.join(rdir, "stdout.json"), "w").write(stdout if isinstance(stdout, str) else stdout.decode())
    open(os.path.join(rdir, "stderr.log"), "w").write(stderr if isinstance(stderr, str) else stderr.decode())
    try:
        res = json.loads(stdout)
    except Exception:
        res = {}
    g = subprocess.run([sys.executable, os.path.join(TASKS, task, "grade.py"), work], capture_output=True, text=True, timeout=600)
    try:
        grade = json.loads(g.stdout.strip().splitlines()[-1])
    except Exception:
        grade = {"error": g.stdout[-500:] + g.stderr[-500:]}
    json.dump(grade, open(os.path.join(rdir, "grade.json"), "w"), indent=2)
    usage = res.get("modelUsage") or {}
    rec = {
        "task": task, "config": cfg, "rep": rep, "model": model, "exit_code": code,
        "wall_s": round(wall, 1), "duration_ms": res.get("duration_ms"), "cost_usd": res.get("total_cost_usd"),
        "num_turns": res.get("num_turns"), "is_error": res.get("is_error"), "subtype": res.get("subtype"),
        "permission_denials": len(res.get("permission_denials") or []),
        "cost_by_model": {m: round(u.get("costUSD", 0), 4) for m, u in usage.items()},
        "tokens_by_model": {m: u.get("inputTokens", 0) + u.get("outputTokens", 0) + u.get("cacheReadInputTokens", 0)
                            + u.get("cacheCreationInputTokens", 0) for m, u in usage.items()},
        "subagent_stats": res.get("subagent_stats"), "grade": grade,
    }
    json.dump(rec, open(os.path.join(rdir, "record.json"), "w"), indent=2)
    print(f"[done] {task:12} {cfg:5} r{rep}  ${rec['cost_usd']}  {rec['wall_s']}s  grade={grade}", flush=True)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--claude", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", nargs="*", help="task:config:rep entries to run")
    ap.add_argument("--tasks", nargs="*", help="run only these tasks")
    ap.add_argument("--configs", nargs="*", help="run only these configs (z9, z9v2, opus, haiku)")
    ap.add_argument("--parallel", type=int, default=5)
    a = ap.parse_args()
    todo = jobs()
    if a.only:
        want = {tuple(x.split(":")[:2]) + (int(x.split(":")[2]),) for x in a.only}
        todo = [j for j in todo if j in want]
    if a.tasks:
        todo = [j for j in todo if j[0] in a.tasks]
    if a.configs:
        todo = [j for j in todo if j[1] in a.configs]
    os.makedirs(a.out, exist_ok=True)
    print(f"running {len(todo)} jobs, {a.parallel} at a time -> {a.out}", flush=True)
    with cf.ThreadPoolExecutor(a.parallel) as ex:
        recs = list(ex.map(lambda j: run_one(a.claude, a.out, *j), todo))
    json.dump(recs, open(os.path.join(a.out, f"records-{int(time.time())}.json"), "w"), indent=2)


if __name__ == "__main__":
    main()
