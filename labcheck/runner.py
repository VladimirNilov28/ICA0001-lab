"""Send a local .sh check to a lab VM over SSH, run it there, keep the result locally.

Nothing here knows addresses, users or keys: the SSH destination is a name that
~/.ssh/config (or targets.toml, which only maps a short name to such an alias)
resolves. Host-key checking is left at the ssh defaults.

Two ways of running a script, chosen automatically per script:

stdin   The script is piped to `bash -s` on the VM. Nothing is written there.
        Used when the script is self-contained.
bundle  The script (plus the files it sources next to itself) is streamed as a
        tar archive into a fresh `mktemp -d` directory on the VM, run from there,
        and the directory is removed when the shell exits (EXIT/HUP/INT/TERM
        trap). Used when the script locates files via $0 / BASH_SOURCE, as the
        teacher scripts do ($SCRIPT_DIR/lib/...).

Exit codes 97 and 98 are reserved for bundle set-up failures (mktemp, tar).
Exit code 255 is what ssh itself returns when it cannot connect.
"""

from __future__ import annotations

import io
import re
import shlex
import subprocess
import tarfile
import time
import tomllib
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEACHER_DIR = ROOT / "docs" / "Lab_ICA0001"
PROJECT_DIR = ROOT / "checks"
RESULTS_DIR = ROOT / "results"
CONFIG_FILE = ROOT / "targets.toml"

# -T: no pty (stdin carries the script). BatchMode: never prompt for a password.
# Host-key checking is deliberately NOT set here.
SSH_OPTIONS = ["-T", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10"]

SSH_FAILED = 255
_ENV_KEY = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")
_NEEDS_BUNDLE = re.compile(r"\$0\b|\$\{0\}|BASH_SOURCE")
_SIBLING_REF = re.compile(r"\$\{?SCRIPT_DIR\}?/([A-Za-z0-9_./-]+)")

# Runs on the VM. {env} and {args} are already shell-quoted by quote().
_BUNDLE_SCRIPT = """\
d=$(mktemp -d "${{TMPDIR:-/tmp}}/ica0001-check.XXXXXX") || exit 97
trap 'rm -rf "$d"' EXIT
trap 'exit 143' HUP INT TERM
tar -xf - -C "$d" || exit 98
cd "$d" && {env}bash ./check.sh{args}
"""


class Blocked(Exception):
    """The check cannot be run at all (missing dependency, bad target)."""


@dataclass(frozen=True)
class Check:
    lab: str  # "01".."06" or "common"
    kind: str  # "teacher" or "project"
    path: Path

    @property
    def name(self) -> str:
        return self.path.name

    @property
    def needs_bundle(self) -> bool:
        text = self.path.read_text(encoding="utf-8")
        return bool(_NEEDS_BUNDLE.search(text) or _SIBLING_REF.search(text))

    def siblings(self) -> dict[str, Path]:
        """Files the script sources next to itself, keyed by relative path.

        Raises Blocked if one cannot be found (the teacher library is not part
        of the materials in docs/Lab_ICA0001).
        """
        found: dict[str, Path] = {}
        missing: list[str] = []
        text = self.path.read_text(encoding="utf-8")
        for rel in sorted(set(_SIBLING_REF.findall(text))):
            if ".." in Path(rel).parts or Path(rel).is_absolute():
                raise Blocked(f"{self.name} references {rel!r}, which leaves the script directory")
            for base in (self.path.parent, TEACHER_DIR):
                candidate = base / rel
                if candidate.is_file():
                    found[rel] = candidate
                    break
            else:
                missing.append(rel)
        if missing:
            raise Blocked(
                f"{self.name} needs {', '.join(missing)} next to the script, which is "
                f"not in {self.path.parent}. Ask the instructor for it (see docs/course-notes.md)."
            )
        return found


def discover(
    labs: list[str] | None = None,
    kind: str = "all",
    teacher_dir: Path = TEACHER_DIR,
    project_dir: Path = PROJECT_DIR,
) -> list[Check]:
    """All checks, sorted by lab then kind then name. labs: ["01", "common"] or None."""
    checks: list[Check] = []
    if kind in ("all", "teacher") and teacher_dir.is_dir():
        for lab_dir in sorted(p for p in teacher_dir.iterdir() if re.fullmatch(r"0[1-6]", p.name)):
            checks += [Check(lab_dir.name, "teacher", p) for p in sorted(lab_dir.glob("*.sh"))]
    if kind in ("all", "project") and project_dir.is_dir():
        for lab_dir in sorted(p for p in project_dir.iterdir() if p.is_dir()):
            checks += [Check(lab_dir.name, "project", p) for p in sorted(lab_dir.glob("*.sh"))]
    if labs:
        checks = [c for c in checks if c.lab in labs]
    return sorted(checks, key=lambda c: (c.lab, c.kind, c.name))


def normalize_lab(value: str) -> str:
    """'1' -> '01', 'common' -> 'common'."""
    return value if value == "common" else value.zfill(2)


@dataclass(frozen=True)
class Target:
    name: str
    destination: str  # what is handed to ssh: normally an alias from ~/.ssh/config
    env: dict[str, str] = field(default_factory=dict)


def load_target(name: str, config_file: Path = CONFIG_FILE) -> Target:
    """Look up a target in targets.toml; fall back to using the name as the ssh alias."""
    entry: dict = {}
    if config_file.is_file():
        entry = tomllib.loads(config_file.read_text(encoding="utf-8")).get(name, {})
    destination = entry.get("ssh", name)
    if not isinstance(destination, str) or not destination or destination.startswith("-"):
        raise Blocked(f"target {name!r}: ssh destination must be a non-empty alias, not an option")
    env = {str(k): str(v) for k, v in entry.get("env", {}).items()}
    bad = [k for k in env if not _ENV_KEY.match(k)]
    if bad:
        raise Blocked(f"target {name!r}: invalid environment variable name(s): {bad}")
    return Target(name, destination, env)


def quote(items: list[str]) -> str:
    return "".join(" " + shlex.quote(i) for i in items)


def _env_prefix(env: dict[str, str]) -> str:
    return "env" + quote([f"{k}={v}" for k, v in env.items()]) + " " if env else ""


def _make_bundle(check: Check, siblings: dict[str, Path]) -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as tar:
        members = {"check.sh": check.path, **siblings}
        for arcname, src in members.items():
            data = src.read_bytes()
            info = tarfile.TarInfo(arcname)
            info.size = len(data)
            info.mode = 0o700 if arcname == "check.sh" else 0o600
            info.mtime = int(time.time())
            tar.addfile(info, io.BytesIO(data))
    return buf.getvalue()


def build_invocation(check: Check, target: Target, args: list[str]) -> tuple[str, str, bytes]:
    """Return (mode, remote command, stdin payload)."""
    env = _env_prefix(target.env)
    if not check.needs_bundle:
        payload = check.path.read_bytes()
        return "stdin", f"{env}bash -s --{quote(args)}", payload
    payload = _make_bundle(check, check.siblings())
    return "bundle", _BUNDLE_SCRIPT.format(env=env, args=quote(args)), payload


@dataclass
class Result:
    target: str
    script: str  # repo-relative path
    lab: str
    kind: str
    mode: str
    started: datetime
    duration: float
    returncode: int | None  # None: timed out
    stdout: str
    stderr: str

    @property
    def status(self) -> str:
        if self.returncode is None or self.returncode == SSH_FAILED:
            return "BLOCKED"  # no verdict: ssh could not run the script
        return "PASS" if self.returncode == 0 else "FAIL"

    def explain(self) -> str:
        if self.returncode is None:
            return "BLOCKED: timed out waiting for the VM"
        if self.returncode == SSH_FAILED:
            return "BLOCKED: ssh failed (exit 255): connection, key or host-key problem; see stderr"
        if self.returncode in (97, 98) and self.mode == "bundle":
            return f"FAIL: bundle set-up failed on the VM (exit {self.returncode}: mktemp/tar)"
        return f"{self.status}: remote exit status {self.returncode}"

    def render(self) -> str:
        out = self.stdout if self.stdout.endswith("\n") or not self.stdout else self.stdout + "\n"
        return (
            "# ICA0001 check result\n"
            f"target:      {self.target}\n"
            f"script:      {self.script}\n"
            f"kind:        {self.kind}\n"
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
) -> Result:
    """Run one check on one target. Raises Blocked if it cannot even be prepared."""
    mode, remote, payload = build_invocation(check, target, args or [])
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
    return Result(
        target=target.name,
        script=script,
        lab=check.lab,
        kind=check.kind,
        mode=mode,
        started=started,
        duration=time.monotonic() - t0,
        returncode=rc,
        stdout=out.decode("utf-8", "replace"),
        stderr=err.decode("utf-8", "replace"),
    )


def save_result(result: Result, results_dir: Path = RESULTS_DIR) -> Path:
    """Write the result under results/<lab>/ (ignored by Git) and return the path."""
    stamp = result.started.strftime("%Y%m%dT%H%M%SZ")
    safe = lambda s: re.sub(r"[^A-Za-z0-9._-]", "_", s)  # noqa: E731
    path = results_dir / result.lab / f"{stamp}_{safe(result.target)}_{safe(Path(result.script).name)}.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(result.render(), encoding="utf-8")
    return path
