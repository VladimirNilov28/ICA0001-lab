"""Unit tests for the runner. No network: `ssh` is replaced by tests/fake_ssh.py,
which executes the remote command locally under `sh` with TMPDIR pointed at a
temporary directory, so cleanup behaviour is observable."""

import json
import shutil
import sys
from pathlib import Path

import pytest

from labcheck import runner
from labcheck.runner import Blocked, Check, Target

FAKE_SSH = [sys.executable, str(Path(__file__).with_name("fake_ssh.py"))]
needs_sh = pytest.mark.skipif(not (shutil.which("sh") and shutil.which("tar") and shutil.which("mktemp")),
                              reason="needs sh, tar and mktemp")


@pytest.fixture
def remote_tmp(tmp_path, monkeypatch):
    d = tmp_path / "remote-tmp"
    d.mkdir()
    monkeypatch.setenv("TMPDIR", d.as_posix())
    return d


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


def make_check(tmp_path, body, kind="project", lab="common") -> Check:
    return Check(lab, kind, write(tmp_path / "scripts" / lab / "t.sh", body))


# --- discovery -----------------------------------------------------------------------------

def test_discover_finds_teacher_and_project_scripts(tmp_path):
    write(tmp_path / "teacher" / "01" / "a.sh", "")
    write(tmp_path / "teacher" / "02" / "b.sh", "")
    write(tmp_path / "teacher" / "lib" / "ignored.sh", "")
    write(tmp_path / "project" / "01" / "c.sh", "")
    write(tmp_path / "project" / "common" / "d.sh", "")
    found = runner.discover(teacher_dir=tmp_path / "teacher", project_dir=tmp_path / "project")
    assert [(c.lab, c.kind, c.name) for c in found] == [
        ("01", "project", "c.sh"), ("01", "teacher", "a.sh"), ("02", "teacher", "b.sh"), ("common", "project", "d.sh"),
    ]
    only = runner.discover(["01"], "teacher", tmp_path / "teacher", tmp_path / "project")
    assert [c.name for c in only] == ["a.sh"]


def test_normalize_lab():
    assert runner.normalize_lab("1") == "01"
    assert runner.normalize_lab("common") == "common"


def test_real_repo_project_checks_are_discovered():
    names = {(c.lab, c.name) for c in runner.discover(kind="project")}
    assert ("01", "baseline.sh") in names and ("common", "identify.sh") in names


# --- targets -------------------------------------------------------------------------------

def test_target_defaults_to_name_as_ssh_alias(tmp_path):
    t = runner.load_target("server", tmp_path / "missing.toml")
    assert (t.name, t.destination, t.env) == ("server", "server", {})


def test_target_from_config(tmp_path):
    cfg = write(tmp_path / "t.toml", '[server]\nssh = "alias-x"\n[server.env]\nROLE = "server"\n')
    t = runner.load_target("server", cfg)
    assert (t.destination, t.env) == ("alias-x", {"ROLE": "server"})


@pytest.mark.parametrize("body", ['[s]\nssh = "-oProxyCommand=evil"\n', '[s]\nssh = ""\n',
                                  '[s]\nssh = "a"\n[s.env]\n"BAD KEY" = "x"\n'])
def test_bad_target_config_is_blocked(tmp_path, body):
    with pytest.raises(Blocked):
        runner.load_target("s", write(tmp_path / "t.toml", body))


# --- running -------------------------------------------------------------------------------

@needs_sh
def test_stdin_mode_runs_script_and_preserves_exit_status(tmp_path, remote_tmp):
    check = make_check(tmp_path, 'echo "out:$1"; echo "err" >&2; exit 3\n')
    res = runner.run_check(check, Target("t", "dest"), ["a b"], ssh_command=FAKE_SSH)
    assert res.mode == "stdin"
    assert (res.returncode, res.status) == (3, "FAIL")
    assert res.stdout.strip() == "out:a b" and res.stderr.strip() == "err"
    assert list(remote_tmp.iterdir()) == []  # nothing written remotely


@needs_sh
def test_success_is_pass(tmp_path, remote_tmp):
    res = runner.run_check(make_check(tmp_path, "true\n"), Target("t", "d"), ssh_command=FAKE_SSH)
    assert res.status == "PASS"


@needs_sh
def test_arguments_and_env_are_quoted_not_interpreted(tmp_path, remote_tmp):
    check = make_check(tmp_path, 'printf "[%s]" "$1" "$FOO"\n')
    evil = "x; touch PWNED; $(touch PWNED2) `touch PWNED3`"
    res = runner.run_check(check, Target("t", "d", {"FOO": "it's $HOME"}), [evil], ssh_command=FAKE_SSH)
    assert res.stdout == f"[{evil}][it's $HOME]"
    assert not list(Path.cwd().glob("PWNED*"))


@needs_sh
def test_bundle_mode_runs_in_temp_dir_and_cleans_up_after_failure(tmp_path, remote_tmp):
    script = write(tmp_path / "01" / "x.sh", '#!/usr/bin/env bash\necho "dir=$(dirname "$0")"; pwd; exit 5\n')
    res = runner.run_check(Check("01", "teacher", script), Target("t", "d"), ssh_command=FAKE_SSH)
    assert res.mode == "bundle"
    assert res.returncode == 5  # the script's own status survives the cleanup trap
    assert "ica0001-check." in res.stdout  # ran from the temporary directory
    assert list(remote_tmp.iterdir()) == []  # removed even though the script failed


@needs_sh
def test_bundle_with_real_sibling_reference(tmp_path, remote_tmp, monkeypatch):
    teacher = tmp_path / "teacher"
    write(teacher / "lib" / "helper.sh", 'helper() { echo "helper says $1"; }\n')
    monkeypatch.setattr(runner, "TEACHER_DIR", teacher)
    script = write(teacher / "01" / "x.sh",
                   'set -u\nSCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"\n'
                   '. "$SCRIPT_DIR/lib/helper.sh"\nhelper "$1"\n')
    check = Check("01", "teacher", script)
    assert check.needs_bundle and list(check.siblings()) == ["lib/helper.sh"]
    res = runner.run_check(check, Target("t", "d"), ["hi"], ssh_command=FAKE_SSH)
    assert (res.returncode, res.stdout.strip()) == (0, "helper says hi")
    assert list(remote_tmp.iterdir()) == []


def test_missing_sibling_is_blocked(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, "TEACHER_DIR", tmp_path / "nowhere")
    script = write(tmp_path / "01" / "x.sh", '. "$SCRIPT_DIR/lib/ica0001-check-lib.sh"\n')
    with pytest.raises(Blocked, match="ica0001-check-lib.sh"):
        runner.run_check(Check("01", "teacher", script), Target("t", "d"), ssh_command=FAKE_SSH)


def test_sibling_path_traversal_is_blocked(tmp_path):
    script = write(tmp_path / "01" / "x.sh", '. "$SCRIPT_DIR/../../etc/passwd"\n')
    with pytest.raises(Blocked, match="leaves the script directory"):
        Check("01", "teacher", script).siblings()


def test_ssh_failure_is_blocked_not_fail(tmp_path):
    fail255 = [sys.executable, "-c", "import sys; sys.stderr.write('Permission denied'); sys.exit(255)"]
    res = runner.run_check(make_check(tmp_path, "true\n"), Target("t", "d"), ssh_command=fail255)
    assert res.status == "BLOCKED" and "255" in res.explain() and "Permission denied" in res.stderr


def test_timeout_is_blocked(tmp_path):
    slow = [sys.executable, "-c", "import time; time.sleep(30)"]
    res = runner.run_check(make_check(tmp_path, "true\n"), Target("t", "d"), ssh_command=slow, timeout=0.5)
    assert res.status == "BLOCKED" and res.returncode is None and "timed out" in res.explain()


def test_missing_ssh_binary_is_blocked(tmp_path):
    with pytest.raises(Blocked):
        runner.run_check(make_check(tmp_path, "true\n"), Target("t", "d"), ssh_command=["definitely-not-ssh"])


@needs_sh
def test_ssh_invocation_is_safe(tmp_path, remote_tmp, monkeypatch):
    log = tmp_path / "argv.log"
    monkeypatch.setenv("FAKE_SSH_LOG", str(log))
    runner.run_check(make_check(tmp_path, "true\n"), Target("t", "my-alias"), ssh_command=FAKE_SSH)
    argv = json.loads(log.read_text().splitlines()[0])
    assert "BatchMode=yes" in argv and "my-alias" in argv and "-T" in argv
    joined = " ".join(argv)
    assert "StrictHostKeyChecking" not in joined and "UserKnownHostsFile" not in joined
    assert "sshpass" not in joined and "-A" not in argv  # no password helper, no agent forwarding


@needs_sh
def test_saved_result_is_readable_and_has_no_connection_details(tmp_path, remote_tmp):
    check = make_check(tmp_path, "echo hello\n", lab="01")
    res = runner.run_check(check, Target("server", "secret-alias"), ssh_command=FAKE_SSH)
    path = runner.save_result(res, tmp_path / "results")
    text = path.read_text(encoding="utf-8")
    assert path.parent.name == "01" and path.name.endswith("_server_t.sh.txt")
    for needle in ("target:      server", "kind:        project", "mode:        stdin", "started:",
                   "duration_s:", "exit_status: 0", "status:      PASS", "--- stdout ---\nhello\n", "--- stderr ---"):
        assert needle in text
    assert "secret-alias" not in text


def test_result_filename_is_sanitized(tmp_path):
    from datetime import datetime, timezone
    res = runner.Result("srv", "docs/x/03-tarkvara (1).sh", "03", "teacher", "bundle",
                        datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc), 0.1, 0, "", "")
    assert runner.save_result(res, tmp_path).name == "20260102T030405Z_srv_03-tarkvara__1_.sh.txt"
