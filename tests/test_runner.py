"""Unit tests for the runner. No network: `ssh` is replaced by tests/fake_ssh.py,
which executes the remote command locally under `sh` with TMPDIR (and HOME)
pointed at temporary directories, so cleanup behaviour is observable."""

import io
import json
import shutil
import sys
import tarfile
from pathlib import Path

import pytest

from labcheck import runner
from labcheck.runner import Blocked, Check, Target

FAKE_SSH = [sys.executable, str(Path(__file__).with_name("fake_ssh.py"))]
needs_sh = pytest.mark.skipif(not (shutil.which("sh") and shutil.which("tar") and shutil.which("mktemp")),
                              reason="needs sh, tar and mktemp")


@pytest.fixture
def remote(tmp_path, monkeypatch):
    """A fake VM: its TMPDIR and HOME are empty directories we can inspect afterwards."""
    tmp, home = tmp_path / "remote-tmp", tmp_path / "remote-home"
    tmp.mkdir()
    home.mkdir()
    monkeypatch.setenv("TMPDIR", tmp.as_posix())
    monkeypatch.setenv("HOME", home.as_posix())
    for var in ("XDG_STATE_HOME", "XDG_CONFIG_HOME", "ICA0001_CONFIG", "ICA0001_REPORT_DIR"):
        monkeypatch.delenv(var, raising=False)
    return type("Remote", (), {"tmp": tmp, "home": home})


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


def make_check(tmp_path, body, lab="common") -> Check:
    return Check(lab, write(tmp_path / "scripts" / lab / "t.sh", body))


# --- discovery -----------------------------------------------------------------------------

def test_discover_groups_by_lab_prefix(tmp_path):
    write(tmp_path / "01-baseline" / "a.sh", "")
    write(tmp_path / "01-baseline" / "b.sh", "")
    write(tmp_path / "02-cli-files" / "c.sh", "")
    write(tmp_path / "common" / "d.sh", "")
    write(tmp_path / "misc" / "ignored.sh", "")
    found = runner.discover(checks_dir=tmp_path)
    assert [(c.lab, c.name) for c in found] == [("01", "a.sh"), ("01", "b.sh"), ("02", "c.sh"), ("common", "d.sh")]
    assert [c.name for c in runner.discover(["02"], tmp_path)] == ["c.sh"]


def test_normalize_lab():
    assert runner.normalize_lab("1") == "01"
    assert runner.normalize_lab("common") == "common"


def test_real_repo_has_checks_for_every_lab():
    labs = {c.lab for c in runner.discover()}
    assert labs == {"01", "02", "03", "04", "05", "06", "common"}


# --- targets -------------------------------------------------------------------------------

def test_target_defaults_to_name_as_ssh_alias(tmp_path):
    t = runner.load_target("server", tmp_path / "missing.toml")
    assert (t.name, t.destination, t.settings) == ("server", "server", None)


def test_target_from_config_with_relative_settings_file(tmp_path):
    write(tmp_path / "server.conf", "ROLE=server\n")
    cfg = write(tmp_path / "t.toml", '[server]\nssh = "alias-x"\nsettings = "server.conf"\n')
    t = runner.load_target("server", cfg)
    assert t.destination == "alias-x" and t.settings == tmp_path / "server.conf"


def test_sudo_password_loads_from_local_env_and_environment_overrides(tmp_path, monkeypatch):
    env_file = write(tmp_path / ".env", 'CLIENT_PSWD="test client pass!"\nSERVER_PSWD=server-pass\n')
    env_file.chmod(0o600)
    assert runner.load_sudo_password("client", env_file) == "test client pass!"
    assert runner.load_sudo_password("server", env_file) == "server-pass"
    monkeypatch.setenv("CLIENT_PSWD", "environment override")
    assert runner.load_sudo_password("client", env_file) == "environment override"


def test_sudo_password_rejects_group_or_world_readable_env_file(tmp_path):
    env_file = write(tmp_path / ".env", "CLIENT_PSWD=test-password\n")
    env_file.chmod(0o644)
    with pytest.raises(Blocked, match="chmod 600"):
        runner.load_sudo_password("client", env_file)


def test_sudo_password_is_only_in_restricted_temporary_bundle_file(tmp_path):
    script = write(
        tmp_path / "04-network-ssh" / "check.sh",
        'SCRIPT_DIR="$(dirname "$0")"\n. "$SCRIPT_DIR/lib/ica0001-check-lib.sh"\n',
    )
    check = Check("04", script)
    secret = "not-a-real-password"
    mode, remote, payload = runner.build_invocation(check, Target("client", "alias"), [], secret)

    assert mode == "bundle"
    assert secret not in remote
    with tarfile.open(fileobj=io.BytesIO(payload), mode="r:") as bundle:
        member = bundle.getmember("sudo-password")
        assert member.mode == 0o600
        assert bundle.extractfile(member).read() == (secret + "\n").encode()


@pytest.mark.parametrize("body", ['[s]\nssh = "-oProxyCommand=evil"\n', '[s]\nssh = ""\n', '[s]\nsettings = "nope.conf"\n'])
def test_bad_target_config_is_blocked(tmp_path, body):
    with pytest.raises(Blocked):
        runner.load_target("s", write(tmp_path / "t.toml", body))


# --- running -------------------------------------------------------------------------------

@needs_sh
def test_stdin_mode_runs_script_and_preserves_exit_status(tmp_path, remote):
    check = make_check(tmp_path, 'echo "out:$1"; echo "err" >&2; exit 3\n')
    res = runner.run_check(check, Target("t", "dest"), ["a b"], ssh_command=FAKE_SSH)
    assert res.mode == "stdin"
    assert (res.returncode, res.status) == (3, "FAIL")
    assert res.stdout.strip() == "out:a b" and res.stderr.strip() == "err"
    assert list(remote.tmp.iterdir()) == []  # nothing written remotely


@needs_sh
def test_success_is_pass(tmp_path, remote):
    res = runner.run_check(make_check(tmp_path, "true\n"), Target("t", "d"), ssh_command=FAKE_SSH)
    assert res.status == "PASS"


@needs_sh
def test_arguments_are_quoted_not_interpreted(tmp_path, remote):
    check = make_check(tmp_path, 'printf "[%s]" "$1"\n')
    evil = "x; touch PWNED; $(touch PWNED2) `touch PWNED3` it's"
    res = runner.run_check(check, Target("t", "d"), [evil], ssh_command=FAKE_SSH)
    assert res.stdout == f"[{evil}]"
    assert not list(Path.cwd().glob("PWNED*"))


@needs_sh
def test_bundle_mode_runs_in_temp_dir_closes_stdin_and_cleans_up_after_failure(tmp_path, remote):
    script = write(tmp_path / "01-x" / "x.sh",
                   '#!/usr/bin/env bash\necho "dir=$(dirname "$0")"; pwd; echo "state=$XDG_STATE_HOME"\n'
                   'mkdir -p "$XDG_STATE_HOME/r" && echo data > "$XDG_STATE_HOME/r/report"\n'
                   'if read -r line; then echo "STDIN-OPEN"; fi\nexit 5\n')
    res = runner.run_check(Check("01", script), Target("t", "d"), ssh_command=FAKE_SSH)
    assert res.mode == "bundle"
    assert res.returncode == 5  # the script's own status survives the cleanup trap
    assert "ica0001-check." in res.stdout and "STDIN-OPEN" not in res.stdout
    assert list(remote.tmp.iterdir()) == []  # temp dir, including state written inside it, is gone
    assert list(remote.home.iterdir()) == []


@needs_sh
def test_bundle_with_sibling_reference(tmp_path, remote, monkeypatch):
    shared = tmp_path / "scripts"
    write(shared / "lib" / "helper.sh", 'helper() { echo "helper says $1"; }\n')
    monkeypatch.setattr(runner, "SHARED_DIR", shared)
    script = write(shared / "checks" / "01-x" / "x.sh",
                   'set -u\nSCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"\n'
                   '. "$SCRIPT_DIR/lib/helper.sh"\nhelper "$1"\n')
    check = Check("01", script)
    assert check.needs_bundle and list(check.siblings()) == ["lib/helper.sh"]
    res = runner.run_check(check, Target("t", "d"), ["hi"], ssh_command=FAKE_SSH)
    assert (res.returncode, res.stdout.strip()) == (0, "helper says hi")
    assert list(remote.tmp.iterdir()) == []


@needs_sh
def test_settings_file_is_shipped_and_exposed_via_ica0001_config(tmp_path, remote):
    script = write(tmp_path / "01-x" / "x.sh", '#!/usr/bin/env bash\necho "cfg=$(cat "$ICA0001_CONFIG")"; : "$0"\n')
    conf = write(tmp_path / "server.conf", "ROLE=server\n")
    res = runner.run_check(Check("01", script), Target("t", "d", conf), ssh_command=FAKE_SSH)
    assert res.stdout.strip() == "cfg=ROLE=server"
    assert list(remote.tmp.iterdir()) == []


@needs_sh
@pytest.mark.skipif(sys.platform == "darwin", reason="macOS bash: the course library's `wait` on a pid fails locally; this test runs on Linux CI")
@pytest.mark.skipif(not (runner.SHARED_DIR / "lib" / "ica0001-check-lib.sh").is_file(), reason="course library not present")
def test_real_course_script_runs_through_the_bundle_and_leaves_nothing(tmp_path, remote):
    """End to end with a real check and the real library, against the local machine (fake ssh)."""
    check = next(c for c in runner.discover(["02"]))
    conf = write(tmp_path / "s.conf", "M2_ROOT=\n")
    res = runner.run_check(check, Target("t", "d", conf), ssh_command=FAKE_SSH)
    assert res.mode == "bundle" and res.status in ("PASS", "FAIL"), res.render()
    assert "kontrollsätted loeti failist" in res.stdout and "Kokku: PASS=" in res.stdout
    assert list(remote.tmp.iterdir()) == []
    assert list(remote.home.iterdir()) == []  # no ~/.local/state/ica0001 left behind


def test_missing_sibling_is_blocked(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, "SHARED_DIR", tmp_path / "nowhere")
    script = write(tmp_path / "01-x" / "x.sh", '. "$SCRIPT_DIR/lib/ica0001-check-lib.sh"\n')
    with pytest.raises(Blocked, match="ica0001-check-lib.sh"):
        runner.run_check(Check("01", script), Target("t", "d"), ssh_command=FAKE_SSH)


def test_sibling_path_traversal_is_blocked(tmp_path):
    script = write(tmp_path / "01-x" / "x.sh", '. "$SCRIPT_DIR/../../etc/passwd"\n')
    with pytest.raises(Blocked, match="leaves the script directory"):
        Check("01", script).siblings()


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
@pytest.mark.parametrize("rc,verdict", [(97, "BLOCKED"), (98, "BLOCKED"), (2, "BLOCKED"), (1, "FAIL"), (0, "PASS")])
def test_no_verdict_codes_for_bundle_scripts_using_the_course_library(tmp_path, remote, monkeypatch, rc, verdict):
    shared = tmp_path / "scripts"
    write(shared / "lib" / "ica0001-check-lib.sh", "true\n")
    monkeypatch.setattr(runner, "SHARED_DIR", shared)
    script = write(shared / "checks" / "01-x" / "x.sh",
                   f'SCRIPT_DIR="$(dirname "$0")"\n. "$SCRIPT_DIR/lib/ica0001-check-lib.sh"\nexit {rc}\n')
    res = runner.run_check(Check("01", script), Target("t", "d"), ssh_command=FAKE_SSH)
    assert res.returncode == rc and res.status == verdict


@needs_sh
def test_exit_2_is_a_normal_failure_for_other_scripts(tmp_path, remote):
    res = runner.run_check(make_check(tmp_path, "exit 2\n"), Target("t", "d"), ssh_command=FAKE_SSH)
    assert res.status == "FAIL"


@needs_sh
def test_ssh_invocation_is_safe(tmp_path, remote, monkeypatch):
    log = tmp_path / "argv.log"
    monkeypatch.setenv("FAKE_SSH_LOG", str(log))
    runner.run_check(make_check(tmp_path, "true\n"), Target("t", "my-alias"), ssh_command=FAKE_SSH)
    argv = json.loads(log.read_text().splitlines()[0])
    assert "BatchMode=yes" in argv and "my-alias" in argv and "-T" in argv
    joined = " ".join(argv)
    assert "StrictHostKeyChecking" not in joined and "UserKnownHostsFile" not in joined
    assert "sshpass" not in joined and "-A" not in argv  # no password helper, no agent forwarding


@needs_sh
def test_saved_result_is_readable_and_has_no_connection_details(tmp_path, remote):
    check = make_check(tmp_path, "echo hello\n", lab="01")
    res = runner.run_check(check, Target("server", "secret-alias"), ssh_command=FAKE_SSH)
    path = runner.save_result(res, tmp_path / "results")
    text = path.read_text(encoding="utf-8")
    assert path.parent.name == "01" and path.name.endswith("_server_t.sh.txt")
    for needle in ("target:      server", "mode:        stdin", "started:", "duration_s:", "exit_status: 0",
                   "status:      PASS", "--- stdout ---\nhello\n", "--- stderr ---"):
        assert needle in text
    assert "secret-alias" not in text


def test_result_filename_is_sanitized(tmp_path):
    from datetime import datetime, timezone
    res = runner.Result("srv", "scripts/checks/x/odd name (1).sh", "03", "bundle",
                        datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc), 0.1, 0, "", "")
    assert runner.save_result(res, tmp_path).name == "20260102T030405Z_srv_odd_name__1_.sh.txt"
