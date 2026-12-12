"""One test per (script, target). Exit status 0 = PASS; anything else = FAIL.

An exit status of 0 only means the script finished without reporting a failure.
Read the printed output: teacher scripts also print WARN lines, and a project
script only proves what it prints. See docs/course-notes.md.
"""

import shlex

import pytest

from labcheck.runner import Blocked, run_check, save_result


def test_check(check, target, request, show):
    args = shlex.split(request.config.getoption("--script-args"))
    try:
        result = run_check(check, target, args=args, timeout=request.config.getoption("--ssh-timeout"))
    except Blocked as exc:
        pytest.skip(f"BLOCKED: {exc}")
    path = save_result(result)
    show(f"{result.render()}\nresult file: {path}")
    if result.status != "PASS":
        pytest.fail(result.explain(), pytrace=False)
