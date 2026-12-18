"""Send a local .sh check to a lab VM over SSH, run it there, keep the result locally.

Nothing here knows addresses, users or keys: the SSH destination is a name that
~/.ssh/config (or config/targets.toml, which only maps a short name to such an
alias) resolves. Host-key checking is left at the ssh defaults.

Two ways of running a script, chosen automatically per script:

stdin   The script is piped to `bash -s` on the VM. Nothing is written there.
        Used when the script is self-contained.
bundle  The script, the files it sources next to itself (e.g. lib/...) and an
        optional settings file are streamed as a tar archive into a fresh
        `mktemp -d` directory on the VM, run from there with stdin closed, and
        the directory is removed when the shell exits (EXIT/HUP/INT/TERM trap).
        XDG_STATE_HOME is pointed into that directory so reports the script
        writes there disappear with it. Used when the script locates files via
        $0 / BASH_SOURCE / $SCRIPT_DIR.

Exit codes 97 and 98 are reserved for bundle set-up failures (mktemp, tar).
255 is what ssh itself returns when it cannot connect. Scripts that use the
course library (ica0001-check-lib.sh) exit 2 when they cannot write their report.
All of these mean "no verdict" (status BLOCKED), not "the check failed".
"""

from __future__ import annotations

import io
import os
import re
import shlex
import stat
import subprocess
import tarfile
import time
import tomllib
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARED_DIR = ROOT / "scripts"  # holds lib/, searched for files a check sources
CHECKS_DIR = SHARED_DIR / "checks"
RESULTS_DIR = ROOT / "results"
CONFIG_FILE = ROOT / "config" / "targets.toml"
ENV_FILE = ROOT / ".env"
SUDO_PASSWORD_VARIABLES = {"client": "CLIENT_PSWD", "server": "SERVER_PSWD"}

# -T: no pty (stdin carries the script). BatchMode: never prompt for a password.
# Host-key checking is deliberately NOT set here.
SSH_OPTIONS = ["-T", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10"]

SSH_FAILED = 255
SETUP_FAILED = (97, 98)
REPORT_FAILED = 2  # course library: report could not be written
SETTINGS_NAME = "kontrollsatted.conf"  # name the course library's ICA0001_CONFIG points at

_NEEDS_BUNDLE = re.compile(r"\$0\b|\$\{0\}|BASH_SOURCE")
_SIBLING_REF = re.compile(r"\$\{?SCRIPT_DIR\}?/([A-Za-z0-9_./-]+)")
_LAB_DIR = re.compile(r"(0[1-6])-.+|common\Z")

# Runs on the VM. {settings} and {args} are already shell-quoted.
_BUNDLE_SCRIPT = """\
d=$(mktemp -d "${{TMPDIR:-/tmp}}/ica0001-check.XXXXXX") || exit 97
trap 'rm -rf "$d"' EXIT
trap 'exit 143' HUP INT TERM
tar -xf - -C "$d" || exit 98
cd "$d" && XDG_STATE_HOME="$d/state" {settings}{sudo_password_file}bash ./check.sh{args} </dev/null
"""


class Blocked(Exception):
    """The check cannot be run at all (missing dependency, bad target)."""


@dataclass(frozen=True)
class Check:
    lab: str  # "01".."06" or "common"
    path: Path

    @property
    def name(self) -> str:
        return self.path.name

    @property
    def text(self) -> str:
        return self.path.read_text(encoding="utf-8")

    @property
    def needs_bundle(self) -> bool:
        return bool(_NEEDS_BUNDLE.search(self.text) or _SIBLING_REF.search(self.text))

    @property
    def uses_course_library(self) -> bool:
        return "ica0001-check-lib.sh" in self.text

    def siblings(self) -> dict[str, Path]:
        """Files the script sources next to itself, keyed by relative path.

        Looked up beside the script, then under scripts/ (so `$SCRIPT_DIR/lib/x`
        resolves to scripts/lib/x). Raises Blocked if one cannot be found.
        """
        found: dict[str, Path] = {}
        missing: list[str] = []
        for rel in sorted(set(_SIBLING_REF.findall(self.text))):
            if ".." in Path(rel).parts or Path(rel).is_absolute():
                raise Blocked(f"{self.name} references {rel!r}, which leaves the script directory")
            for base in (self.path.parent, SHARED_DIR):
                candidate = base / rel
                if candidate.is_file():
                    found[rel] = candidate
                    break
            else:
                missing.append(rel)
        if missing:
            raise Blocked(f"{self.name} sources {', '.join(missing)}, found neither next to it nor under scripts/")
        return found


def discover(labs: list[str] | None = None, checks_dir: Path | None = None) -> list[Check]:
    """All checks under scripts/checks/<NN-topic|common>/*.sh, sorted. labs: ["01", "common"] or None."""
    checks_dir = checks_dir or CHECKS_DIR
    checks: list[Check] = []
    if checks_dir.is_dir():
        for lab_dir in sorted(p for p in checks_dir.iterdir() if p.is_dir()):
            m = _LAB_DIR.fullmatch(lab_dir.name)
            if m:
                lab = m.group(1) or "common"
                checks += [Check(lab, p) for p in sorted(lab_dir.glob("*.sh"))]
    if labs:
        checks = [c for c in checks if c.lab in labs]
    return sorted(checks, key=lambda c: (c.lab, c.name))


def normalize_lab(value: str) -> str:
    """'1' -> '01', 'common' -> 'common'."""
    return value if value == "common" else value.zfill(2)


@dataclass(frozen=True)
class Target:
    name: str
    destination: str  # what is handed to ssh: normally an alias from ~/.ssh/config
    settings: Path | None = None  # local settings file shipped with bundle-mode scripts


def load_target(name: str, config_file: Path | None = None) -> Target:
    """Look up a target in config/targets.toml; fall back to using the name as the ssh alias."""
    config_file = config_file or CONFIG_FILE
    entry: dict = {}
    if config_file.is_file():
        entry = tomllib.loads(config_file.read_text(encoding="utf-8")).get(name, {})
    destination = entry.get("ssh", name)
    if not isinstance(destination, str) or not destination or destination.startswith("-"):
        raise Blocked(f"target {name!r}: ssh destination must be a non-empty alias, not an option")
    settings = None
    if "settings" in entry:
        settings = Path(entry["settings"])
        if not settings.is_absolute():
            settings = config_file.parent / settings
        if not settings.is_file():
            raise Blocked(f"target {name!r}: settings file {settings} not found")
    return Target(name, destination, settings)


def load_sudo_password(target_name: str, env_file: Path | None = None) -> str:
    """Read an explicitly requested per-VM sudo password from env or a local .env file."""
    variable = SUDO_PASSWORD_VARIABLES.get(target_name.lower())
    if variable is None:
        raise Blocked(f"--sudo-check supports only the configured 'server' and 'client' targets")

    # An already-exported variable takes precedence over the ignored local .env file.
    value = os.environ.get(variable)
    if value is not None:
        password = value
    else:
        env_file = env_file or ENV_FILE
        if not env_file.is_file():
            raise Blocked(f"{variable} is unset and {env_file.name} was not found")
        if stat.S_IMODE(env_file.stat().st_mode) & 0o077:
            raise Blocked(f"{env_file.name} must be readable only by its owner; run chmod 600 {env_file.name}")
        password = None
        for line_number, raw in enumerate(env_file.read_text(encoding="utf-8").splitlines(), 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("export "):
                line = line[len("export "):].lstrip()
            if "=" not in line:
                raise Blocked(f"invalid .env entry on line {line_number}")
            key, raw_value = line.split("=", 1)
            key = key.strip()
            if key != variable:
                continue
            try:
                parts = shlex.split(raw_value.strip(), comments=False, posix=True)
            except ValueError as exc:
                raise Blocked(f"invalid {variable} value in {env_file.name}") from exc
            if len(parts) != 1:
                raise Blocked(f"{variable} must be a single-line value in {env_file.name}")
            password = parts[0]
        if password is None:
            raise Blocked(f"{variable} is missing from {env_file.name}")

    if not password or "\n" in password or "\r" in password:
        raise Blocked(f"{variable} must be a non-empty single-line password")
    return password


def quote(items: list[str]) -> str:
    return "".join(" " + shlex.quote(i) for i in items)


def _make_bundle(
    check: Check,
    siblings: dict[str, Path],
    settings: Path | None,
    sudo_password: str | None = None,
) -> bytes:
    buf = io.BytesIO()
    members = {"check.sh": check.path, **siblings}
    if settings:
        members[SETTINGS_NAME] = settings
    with tarfile.open(fileobj=buf, mode="w") as tar:
        for arcname, src in members.items():
            data = src.read_bytes()
            info = tarfile.TarInfo(arcname)
            info.size = len(data)
            info.mode = 0o700 if arcname == "check.sh" else 0o600
            info.mtime = int(time.time())
            tar.addfile(info, io.BytesIO(data))
        if sudo_password is not None:
            secret = sudo_password.encode("utf-8") + b"\n"
            info = tarfile.TarInfo("sudo-password")
            info.size = len(secret)
            info.mode = 0o600
            info.mtime = int(time.time())
            tar.addfile(info, io.BytesIO(secret))
    return buf.getvalue()


def build_invocation(
    check: Check,
    target: Target,
    args: list[str],
    sudo_password: str | None = None,
) -> tuple[str, str, bytes]:
    """Return (mode, remote command, stdin payload)."""
    if not check.needs_bundle:
        if sudo_password is not None:
            raise Blocked("--sudo-check is supported only by bundled Lab 4 course checks")
        return "stdin", f"bash -s --{quote(args)}", check.path.read_bytes()
    if sudo_password is not None and (check.lab != "04" or not check.uses_course_library):
        raise Blocked("--sudo-check is supported only by the bundled Lab 4 course self-check")
    payload = _make_bundle(check, check.siblings(), target.settings, sudo_password)
    settings = f'ICA0001_CONFIG="$d/{SETTINGS_NAME}" ' if target.settings else ""
    sudo_password_file = 'ICA0001_SUDO_PASSWORD_FILE="$d/sudo-password" ' if sudo_password is not None else ""
    return "bundle", _BUNDLE_SCRIPT.format(
        settings=settings,
        sudo_password_file=sudo_password_file,
        args=quote(args),
    ), payload


@dataclass
class Result:
    target: str
    script: str  # repo-relative path
    lab: str
    mode: str
    started: datetime
    duration: float
    returncode: int | None  # None: timed out
    stdout: str
    stderr: str
    no_verdict: frozenset[int] = frozenset({SSH_FAILED})

    @property
    def status(self) -> str:
        """PASS / FAIL = the script ran and decided; BLOCKED = no verdict was produced."""
        if self.returncode is None or self.returncode in self.no_verdict:
            return "BLOCKED"
        return "PASS" if self.returncode == 0 else "FAIL"

    def explain(self) -> str:
        rc = self.returncode
        if rc is None:
            return "BLOCKED: timed out waiting for the VM (no verdict)"
        if rc == SSH_FAILED:
            return "BLOCKED: ssh failed (exit 255): connection, key or host-key problem; see stderr (no verdict)"
        if rc in SETUP_FAILED and rc in self.no_verdict:
            return f"BLOCKED: bundle set-up failed on the VM (exit {rc}: mktemp/tar; no verdict)"
        if rc in self.no_verdict:
            return f"BLOCKED: exit {rc} means the script could not do its job (e.g. report not writable); no verdict"
        return f"{self.status}: remote exit status {rc}"

    def render(self) -> str:
        out = self.stdout if self.stdout.endswith("\n") or not self.stdout else self.stdout + "\n"
        return (
            "# ICA0001 check result\n"
            f"target:      {self.target}\n"
            f"script:      {self.script}\n"
            f"mode:        {self.mode}\n"
            f"started:     {self.started.isoformat(timespec='seconds')}\n"
            f"duration_s:  {self.duration:.2f}\n"
            f"exit_status: {self.returncode if self.returncode is not None else 'timeout'}\n"
            f"status:      {self.status}\n"
            f"summary:     {self.explain()}\n"
            "--- stdout ---\n"
            f"{out}"
            "--- stderr ---\n"
            f"{self.stderr}"
        )


def run_check(
    check: Check,
    target: Target,
    args: list[str] | None = None,
    ssh_command: list[str] | None = None,
    timeout: float = 300,
    sudo_password: str | None = None,
) -> Result:
    """Run one check on one target. Raises Blocked if it cannot even be prepared."""
    mode, remote, payload = build_invocation(check, target, args or [], sudo_password)
    argv = [*(ssh_command or ["ssh"]), *SSH_OPTIONS, target.destination, f"sh -c {shlex.quote(remote)}"]
    started = datetime.now(timezone.utc)
    t0 = time.monotonic()
    try:
        proc = subprocess.run(argv, input=payload, capture_output=True, timeout=timeout)
        rc, out, err = proc.returncode, proc.stdout, proc.stderr
    except subprocess.TimeoutExpired as exc:
        rc, out, err = None, exc.stdout or b"", exc.stderr or b""
    except FileNotFoundError as exc:
        raise Blocked(f"cannot run {argv[0]!r}: {exc}") from exc
    try:
        script = str(check.path.relative_to(ROOT))
    except ValueError:
        script = str(check.path)
    no_verdict = {SSH_FAILED}
    if mode == "bundle":
        no_verdict.update(SETUP_FAILED)
        if check.uses_course_library:
            no_verdict.add(REPORT_FAILED)
    return Result(
        target=target.name,
        script=script,
        lab=check.lab,
        mode=mode,
        started=started,
        duration=time.monotonic() - t0,
        returncode=rc,
        stdout=out.decode("utf-8", "replace"),
        stderr=err.decode("utf-8", "replace"),
        no_verdict=frozenset(no_verdict),
    )


def save_result(result: Result, results_dir: Path | None = None) -> Path:
    """Write the result under results/<lab>/ (ignored by Git) and return the path."""
    results_dir = results_dir or RESULTS_DIR
    stamp = result.started.strftime("%Y%m%dT%H%M%SZ")
    safe = lambda s: re.sub(r"[^A-Za-z0-9._-]", "_", s)  # noqa: E731
    path = results_dir / result.lab / f"{stamp}_{safe(result.target)}_{safe(Path(result.script).name)}.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(result.render(), encoding="utf-8")
    return path
