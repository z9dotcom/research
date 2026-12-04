#!/usr/bin/env python3
"""Grade a candidate `toolkit` package against the hidden tests.

Usage: python3 grade.py <candidate_dir>

candidate_dir must contain a toolkit/ package. The hidden tests run in a fresh
subprocess with candidate_dir first on sys.path and a temporary working
directory. Prints one JSON line:
    {"task": "t1-build", "passed": N, "total": M, "per_module": {"roman": [p, t], ...}}
"""

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

TASK = "t1-build"
HERE = os.path.dirname(os.path.abspath(__file__))
HIDDEN = os.path.join(HERE, "hidden", "test_hidden.py")
TIMEOUT_S = 120
PER_TEST_ALARM_S = 20
MODULES = ["roman", "intervals", "lru", "slug", "money", "cron"]

# Runs inside the candidate's subprocess. argv: candidate_dir, hidden_path, out_path.
# Writes {"import_ok": {...}, "results": {test_id: bool}} to out_path after each test,
# so partial results survive a timeout.
RUNNER = r'''
import importlib
import importlib.util
import json
import signal
import sys
import unittest

candidate, hidden_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
modules = ["roman", "intervals", "lru", "slug", "money", "cron"]
sys.path.insert(0, candidate)


def save(import_ok, results):
    with open(out_path, "w") as handle:
        json.dump({"import_ok": import_ok, "results": results}, handle)


import_ok = {}
for name in modules:
    try:
        importlib.import_module("toolkit." + name)
        import_ok[name] = True
    except BaseException:
        import_ok[name] = False

results = {}
save(import_ok, results)


class AlarmTimeout(Exception):
    pass


def on_alarm(signum, frame):
    raise AlarmTimeout("test exceeded time limit")


signal.signal(signal.SIGALRM, on_alarm)


def flatten(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            for test in flatten(item):
                yield test
        else:
            yield item


spec = importlib.util.spec_from_file_location("test_hidden", hidden_path)
hidden = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hidden)
tests = list(flatten(unittest.TestLoader().loadTestsFromModule(hidden)))

for test in tests:
    outcome = False
    result = unittest.TestResult()
    try:
        signal.alarm(PER_TEST_ALARM_S)
        test.run(result)
        outcome = result.testsRun == 1 and result.wasSuccessful() and not result.skipped
    except BaseException:
        outcome = False
    finally:
        signal.alarm(0)
    results[test.id()] = bool(outcome)
    save(import_ok, results)
'''.replace("PER_TEST_ALARM_S", str(PER_TEST_ALARM_S))


def load_hidden_tests():
    """Return [(test_id, module_name)] for every hidden test, without importing toolkit."""
    spec = importlib.util.spec_from_file_location("test_hidden", HIDDEN)
    hidden = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hidden)
    loaded = unittest.TestLoader().loadTestsFromModule(hidden)
    pairs = []
    stack = [loaded]
    while stack:
        suite = stack.pop()
        for item in suite:
            if isinstance(item, unittest.TestSuite):
                stack.append(item)
            else:
                pairs.append((item.id(), getattr(item, "MODULE", None)))
    return pairs


def run_candidate(candidate_dir):
    """Run the hidden tests against candidate_dir. Returns the runner's dict or {}."""
    work_dir = tempfile.mkdtemp(prefix="t1-grade-")
    out_path = os.path.join(work_dir, "results.json")
    try:
        subprocess.run(
            [sys.executable, "-I", "-B", "-c", RUNNER, candidate_dir, HIDDEN, out_path],
            cwd=work_dir,
            timeout=TIMEOUT_S,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except (subprocess.TimeoutExpired, OSError):
        pass
    try:
        with open(out_path) as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return {}
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


def grade(candidate_dir):
    tests = load_hidden_tests()
    per_module = {name: [0, 0] for name in MODULES}
    for _, module in tests:
        per_module[module][1] += 1
    run = run_candidate(candidate_dir)
    import_ok = run.get("import_ok", {})
    results = run.get("results", {})
    passed = 0
    for test_id, module in tests:
        if import_ok.get(module, False) and results.get(test_id, False):
            per_module[module][0] += 1
            passed += 1
    return {
        "task": TASK,
        "passed": passed,
        "total": len(tests),
        "per_module": per_module,
    }


def main():
    sys.dont_write_bytecode = True
    if len(sys.argv) != 2:
        sys.stderr.write("usage: python3 grade.py <candidate_dir>\n")
        return 2
    candidate_dir = os.path.abspath(sys.argv[1])
    try:
        report = grade(candidate_dir)
    except Exception:
        # Grader-side failure: report zero rather than crash.
        report = {"task": TASK, "passed": 0, "total": 0,
                  "per_module": {name: [0, 0] for name in MODULES}}
    print(json.dumps(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
