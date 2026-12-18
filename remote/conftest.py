"""pytest entry point for REMOTE checks. Plain `pytest` never loads this directory.

    pytest remote --target server --lab 1
"""

import pytest

from labcheck.runner import Blocked, discover, load_target, normalize_lab


def pytest_addoption(parser):
    group = parser.getgroup("ica0001", "ICA0001 remote checks")
    group.addoption("--target", help="VM name: a key in config/targets.toml or an ssh alias (required)")
    group.addoption("--lab", action="append", default=[], help="01..06 or 'common'; repeatable; default: all labs")
    group.addoption("--script-args", default="", help="arguments passed to every selected script (shell-style string)")
    group.addoption("--ssh-timeout", type=float, default=300, help="seconds before a remote run is abandoned")
    group.addoption(
        "--sudo-check",
        action="store_true",
        help="use the target's CLIENT_PSWD or SERVER_PSWD for scoped privileged Lab 4 checks",
    )


def pytest_configure(config):
    if not config.getoption("--target", default=None):
        raise pytest.UsageError("remote checks need --target NAME (see README: Running checks)")


def pytest_generate_tests(metafunc):
    if "check" in metafunc.fixturenames:
        labs = [normalize_lab(v) for v in metafunc.config.getoption("--lab")] or None
        checks = discover(labs)
        metafunc.parametrize("check", checks, ids=[f"{c.lab}/{c.name}" for c in checks])


@pytest.fixture(scope="session")
def target(request):
    try:
        return load_target(request.config.getoption("--target"))
    except Blocked as exc:
        pytest.exit(f"BLOCKED: {exc}", returncode=3)


@pytest.fixture
def show(request):
    """Print to the terminal even for passing tests (pytest would capture it)."""
    reporter = request.config.pluginmanager.getplugin("terminalreporter")

    def _show(text):
        reporter.write_line("")
        for line in text.splitlines():
            reporter.write_line(line)

    return _show
