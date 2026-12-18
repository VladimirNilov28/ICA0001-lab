"""One test per (script, target). PASS = the script ran and exited 0; FAIL = it ran and
exited non-zero; BLOCKED (skip or fail) = no verdict could be produced.

Exit status 0 only means the script reported no failure. Read the printed output:
the course scripts also print WARN lines, and a script proves only what it tests.
See docs/workflow.md.
"""

import shlex

import pytest

from labcheck.runner import Blocked, load_sudo_password, run_check, save_result


def test_check(check, target, request, show):
    args = shlex.split(request.config.getoption("--script-args"))
    sudo_password = None
    if request.config.getoption("--sudo-check"):
        try:
            sudo_password = load_sudo_password(target.name)
        except Blocked as exc:
            pytest.fail(str(exc), pytrace=False)
    try:
        result = run_check(
            check,
            target,
            args=args,
            timeout=request.config.getoption("--ssh-timeout"),
            sudo_password=sudo_password,
        )
    except Blocked as exc:
        pytest.skip(f"BLOCKED: {exc}")
    path = save_result(result)
    show(f"{result.render()}\nresult file: {path}")
    if result.status != "PASS":
        pytest.fail(result.explain(), pytrace=False)
