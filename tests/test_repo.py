"""Repository hygiene and project-script tests. Local only; no network, no VM."""

import hashlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from labcheck import runner
from labcheck.runner import ROOT

BASH = shutil.which("bash")
needs_bash = pytest.mark.skipif(BASH is None, reason="needs bash")
LAB_IDS = ["01", "02", "03", "04", "05", "06"]
STATUSES = {"NOT RUN", "IN PROGRESS", "DONE", "FAIL", "BLOCKED"}


def repo_files() -> list[Path]:
    """Tracked plus untracked-but-not-ignored files (what could end up in a commit)."""
    try:
        out = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                             cwd=ROOT, capture_output=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("git not available")
    return [ROOT / p for p in out.decode("utf-8").split("\0") if p and (ROOT / p).is_file()]


# --- project scripts -----------------------------------------------------------------------

PROJECT_SCRIPTS = sorted(runner.PROJECT_DIR.glob("*/*.sh")) + sorted((ROOT / "scripts").glob("*.sh"))


@needs_bash
@pytest.mark.parametrize("script", PROJECT_SCRIPTS, ids=lambda p: str(p.relative_to(ROOT)))
def test_script_syntax(script):
    subprocess.run([BASH, "-n", str(script)], check=True)


@pytest.mark.skipif(shutil.which("shellcheck") is None, reason="shellcheck not installed")
def test_shellcheck_clean():
    subprocess.run(["shellcheck", *map(str, PROJECT_SCRIPTS)], check=True)


@pytest.mark.parametrize("script", sorted(runner.PROJECT_DIR.glob("*/*.sh")), ids=lambda p: str(p.relative_to(ROOT)))
def test_project_checks_are_self_contained(script):
    """They run through `bash -s`: no $0, no sourcing of neighbours, nothing left on the VM."""
    check = runner.Check(script.parent.name, "project", script)
    assert not check.needs_bundle, "project checks must be self-contained (see README: Adding a project check)"
    assert "sudo" not in script.read_text(encoding="utf-8"), "project checks must not use sudo"


@needs_bash
def test_baseline_with_stub_commands(tmp_path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    stub = '#!/bin/sh\necho "stub-$(basename "$0") $*"\n[ "${STUB_FAIL:-}" = "$(basename "$0")" ] && exit 1\nexit 0\n'
    for name in ("date", "hostnamectl", "uname", "lsblk", "findmnt", "ip", "timedatectl", "systemctl", "ss"):
        (bin_dir / name).write_text(stub, encoding="utf-8", newline="\n")
        (bin_dir / name).chmod(0o755)
    osr = tmp_path / "os-release"
    osr.write_text("PRETTY_NAME=test\n", encoding="utf-8")
    script = runner.PROJECT_DIR / "01" / "baseline.sh"

    def run(fail=""):
        env = {**os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "OS_RELEASE_FILE": str(osr), "STUB_FAIL": fail}
        return subprocess.run([BASH, str(script)], capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL)

    ok = run()
    assert ok.returncode == 0, ok.stdout + ok.stderr
    for cmd in ("hostnamectl", "lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS", "ip -br address", "ip route", "systemctl is-active ssh"):
        assert f"$ {cmd}" in ok.stdout
    assert "RESULT: all baseline commands ran" in ok.stdout

    bad = run(fail="ip")
    assert bad.returncode == 1
    assert "command(s) failed or missing" in bad.stdout and "ip route" in bad.stdout


# --- secrets and hygiene -------------------------------------------------------------------

# Written so that this file does not match its own patterns.
SECRET_PATTERNS = [
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    r"gh[pousr]_[A-Za-z0-9]{36,}",
    r"github_pat_[A-Za-z0-9_]{40,}",
    r"AKIA[0-9A-Z]{16}",
    r"\$(1|5|6|y)\$[./A-Za-z0-9]{1,16}\$[./A-Za-z0-9]{20,}",  # password hash
    r"tskey-[A-Za-z0-9]{10,}",  # Tailscale auth key
    r"[A-Za-z0-9-]+\.ts\.net\b",  # tailnet host name
    r"\b100\.(6[4-9]|[7-9][0-9]|1[01][0-9]|12[0-7])\.[0-9]{1,3}\.[0-9]{1,3}\b",  # Tailscale CGNAT address
]


def test_no_secrets_in_committable_files():
    hits = []
    for path in repo_files():
        text = path.read_bytes().decode("utf-8", "ignore")
        for pattern in SECRET_PATTERNS:
            if re.search(pattern, text):
                hits.append(f"{path.relative_to(ROOT)}: /{pattern}/")
    assert not hits, "possible secrets or Tailscale details: " + "; ".join(hits)


def test_course_material_and_personal_files_are_ignored():
    for rel in ("docs/Lab_ICA0001/01/x.sh", "docs/Lab_ICA0001/lib/ica0001-check-lib.sh", "results/01/r.txt", "targets.toml",
                "docs/Lab_ICA0001/01/oppijale.pdf"):
        r = subprocess.run(["git", "check-ignore", "-q", rel], cwd=ROOT)
        assert r.returncode == 0, f"{rel} must be ignored by Git"


def test_nothing_from_course_materials_is_committable():
    assert not [p for p in repo_files() if "Lab_ICA0001" in p.relative_to(ROOT).parts[:2] and p.name != "Lab_ICA0001.sha256"]


def test_teacher_materials_unmodified():
    folder = ROOT / "docs" / "Lab_ICA0001"
    if not folder.is_dir():
        pytest.skip("course materials not present (local only)")
    changed = []
    for line in (ROOT / "docs" / "Lab_ICA0001.sha256").read_text(encoding="utf-8").splitlines():
        digest, _, rel = line.partition("  ")
        f = folder / rel
        if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest() != digest:
            changed.append(rel)
    assert not changed, f"course materials changed or missing since the checksum list was made: {changed}"


# --- documentation structure ---------------------------------------------------------------

LINK = re.compile(r"\]\(([^)\s]+)")


def test_markdown_links_resolve_and_avoid_ignored_course_files():
    problems = []
    for md in (p for p in repo_files() if p.suffix == ".md"):
        for target in LINK.findall(md.read_text(encoding="utf-8")):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path = (md.parent / target.split("#")[0]).resolve()
            if "Lab_ICA0001" in path.parts[len(ROOT.parts):]:
                problems.append(f"{md.relative_to(ROOT)}: links into ignored course folder: {target}")
            elif not path.exists():
                problems.append(f"{md.relative_to(ROOT)}: broken link {target}")
    assert not problems, "\n".join(problems)


def h2(path: Path) -> list[str]:
    return re.findall(r"^## (.+)$", path.read_text(encoding="utf-8"), flags=re.M)


@pytest.mark.parametrize("lab", LAB_IDS)
def test_lab_has_guide_notes_and_template_sections(lab):
    d = ROOT / "labs" / f"lab{lab}"
    assert (d / "guide.md").is_file() and (d / "notes.md").is_file() and (d / "evidence").is_dir()
    assert h2(d / "notes.md") == h2(ROOT / "labs" / "TEMPLATE.md"), "notes.md drifted from labs/TEMPLATE.md headings"


def criteria_rows(notes: Path):
    for line in notes.read_text(encoding="utf-8").splitlines():
        if re.match(r"\| (TP0\d-K\d+|[NMPS]0\d-\d+A?) \|", line):
            yield [c.strip() for c in line.strip().strip("|").split("|")]


def test_criteria_tables_are_complete_and_honest():
    ids = []
    for lab in LAB_IDS:
        notes = ROOT / "labs" / f"lab{lab}" / "notes.md"
        for row in criteria_rows(notes):
            assert len(row) == 5, row
            cid, _desc, _check, status, evidence = row
            ids.append(cid)
            assert status in STATUSES, f"{cid}: bad status {status!r}"
            if status == "DONE":
                assert evidence not in ("", "-"), f"{cid} is DONE without an evidence link"
        for target in re.findall(r"\]\((evidence/[^)\s]+)\)", notes.read_text(encoding="utf-8")):
            assert (notes.parent / target).exists(), f"{notes}: missing evidence file {target}"
    assert len(ids) == len(set(ids)) == 155  # 20+28+32+27+22+26 criteria IDs in the course criteria PDFs


# --- final document assembly ---------------------------------------------------------------

@needs_bash
def test_build_report_orders_sections_strips_working_parts_and_rewrites_links(tmp_path):
    shutil.copytree(ROOT / "labs", tmp_path / "labs")
    (tmp_path / "scripts").mkdir()
    shutil.copy(ROOT / "scripts" / "build-report.sh", tmp_path / "scripts" / "build-report.sh")
    notes = tmp_path / "labs" / "lab02" / "notes.md"
    notes.write_text(notes.read_text(encoding="utf-8") + "\n[proof](evidence/lab02-x.txt)\n", encoding="utf-8", newline="\n")
    r = subprocess.run([BASH, str(tmp_path / "scripts" / "build-report.sh")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    out = (tmp_path / "build" / "report.md").read_text(encoding="utf-8")
    heads = [out.index(h) for h in ("# Document details", "# Lab 1 –", "# Lab 2 –", "# Lab 3 –", "# Lab 4 –", "# Lab 5 –",
                                    "# Lab 6 –", "# Sources and AI use")]
    assert heads == sorted(heads)
    assert "working:start" not in out and "Before marking this lab complete" not in out
    assert "](../labs/lab02/evidence/lab02-x.txt)" in out
    assert "NOT RUN" in r.stdout  # reminder counters are printed
