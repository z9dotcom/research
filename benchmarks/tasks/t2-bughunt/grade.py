#!/usr/bin/env python3
"""Grade a bug-hunt candidate.

Usage: python3 grade.py <candidate_dir>

candidate_dir must contain shop/. Both hidden test files run in fresh
subprocesses with the candidate first on sys.path and a temporary working
directory. Prints one JSON line. A broken candidate scores zero, never a crash.
"""

import ast
import json
import os
import subprocess
import sys
import tempfile

TASK = "t2-bughunt"
BUGS_TOTAL = 8
TIMEOUT_SECONDS = 120

HERE = os.path.dirname(os.path.abspath(__file__))
BUG_TESTS = os.path.join(HERE, "hidden", "test_bugs.py")
REGRESSION_TESTS = os.path.join(HERE, "hidden", "test_regression.py")

# Runs in a child interpreter: imports the candidate, runs one hidden file, and
# writes the ids of every test that ran and every test that failed to a JSON file.
CHILD = r'''
import importlib.util
import json
import sys
import unittest

candidate, hidden_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, candidate)

spec = importlib.util.spec_from_file_location("hidden_tests", hidden_path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

suite = unittest.defaultTestLoader.loadTestsFromModule(module)


def flatten(item):
    if isinstance(item, unittest.TestSuite):
        for sub in item:
            yield from flatten(sub)
    else:
        yield item


ran = [test.id() for test in flatten(suite)]
result = unittest.TestResult()
suite.run(result)
failed = [test.id() for test, _ in result.failures + result.errors]
with open(out_path, "w", encoding="utf-8") as handle:
    json.dump({"ran": ran, "failed": failed}, handle)
'''


def expected_test_ids(path):
    """Return 'Class.method' ids for every test method in a hidden file, read without importing it."""
    with open(path, encoding="utf-8") as handle:
        tree = ast.parse(handle.read(), filename=path)
    ids = []
    for node in tree.body:
        if not isinstance(node, ast.ClassDef):
            continue
        for item in node.body:
            if isinstance(item, ast.FunctionDef) and item.name.startswith("test"):
                ids.append(f"{node.name}.{item.name}")
    return ids


def passing_test_ids(candidate, hidden_path):
    """Run one hidden file against the candidate in a fresh subprocess; return the ids that passed."""
    with tempfile.TemporaryDirectory() as work_dir:
        out_path = os.path.join(work_dir, "result.json")
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        env.pop("PYTHONPATH", None)
        try:
            subprocess.run(
                [sys.executable, "-I", "-B", "-c", CHILD, candidate, hidden_path, out_path],
                cwd=work_dir,
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=TIMEOUT_SECONDS,
                check=False,
            )
        except Exception:
            return set()
        try:
            with open(out_path, encoding="utf-8") as handle:
                data = json.load(handle)
        except Exception:
            return set()
    failed = {".".join(tid.split(".")[1:]) for tid in data.get("failed", [])}
    ran = {".".join(tid.split(".")[1:]) for tid in data.get("ran", [])}
    return ran - failed


def main(argv):
    if len(argv) != 2:
        sys.stderr.write("usage: python3 grade.py <candidate_dir>\n")
        return 2
    candidate = os.path.abspath(argv[1])

    bug_ids = expected_test_ids(BUG_TESTS)
    regression_ids = expected_test_ids(REGRESSION_TESTS)
    passed_bugs = passing_test_ids(candidate, BUG_TESTS)
    passed_regression = passing_test_ids(candidate, REGRESSION_TESTS)

    bugs_fixed = 0
    for number in range(1, BUGS_TOTAL + 1):
        prefix = f"TestBug{number}."
        members = [tid for tid in bug_ids if tid.startswith(prefix)]
        if members and all(tid in passed_bugs for tid in members):
            bugs_fixed += 1

    summary = {
        "task": TASK,
        "bugs_fixed": bugs_fixed,
        "bugs_total": BUGS_TOTAL,
        "regression_passed": sum(1 for tid in regression_ids if tid in passed_regression),
        "regression_total": len(regression_ids),
    }
    print(json.dumps(summary, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
