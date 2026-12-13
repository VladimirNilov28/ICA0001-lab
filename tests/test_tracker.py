"""Structure checks for ICA0001-tracker.xlsx. Local only: reads the workbook, never touches a VM."""

import re
import subprocess
from urllib.parse import unquote

import pytest
from openpyxl import load_workbook

from labcheck import runner
from labcheck.runner import ROOT

WORKBOOK = ROOT / "ICA0001-tracker.xlsx"
STATUSES = {"NOT STARTED", "IN PROGRESS", "DONE", "BLOCKED", "FAIL", "N/A"}
HEADER = ["Ref", "Type", "Task", "Status", "VM / system", "How to verify", "Guide / script", "Evidence (repo path)",
          "Notes / blocker", "Attention"]
HEADER_ROW, FIRST_ROW = 6, 7
CRITERION_ID = re.compile(r"(TP0\d-K\d+|[NMPS]0\d-\d+A?)\Z")
EXPECTED_CRITERIA = 155  # 20+28+32+27+22+26 IDs in the course criteria PDFs


@pytest.fixture(scope="module")
def wb():
    assert WORKBOOK.is_file(), "ICA0001-tracker.xlsx is missing"
    return load_workbook(WORKBOOK)


def task_sheets(wb):
    return [ws for ws in wb.worksheets if ws.title != "Overview"]


def task_rows(ws):
    for row in ws.iter_rows(min_row=FIRST_ROW, max_col=len(HEADER), values_only=False):
        if row[0].value not in (None, ""):
            yield row


def test_workbook_is_not_ignored_by_git():
    assert subprocess.run(["git", "check-ignore", "-q", WORKBOOK.name], cwd=ROOT).returncode != 0


def test_sheet_layout(wb):
    names = wb.sheetnames
    assert names[:2] == ["Overview", "General"]
    for name in names[2:]:
        assert re.match(r"#\d+ \S", name) or name == "Unassigned", f"unexpected sheet {name!r}"
    for ws in task_sheets(wb):
        assert [c.value for c in ws[HEADER_ROW][: len(HEADER)]] == HEADER, ws.title


def test_rows_are_valid_and_unique(wb):
    refs, problems = [], []
    for ws in task_sheets(wb):
        for row in task_rows(ws):
            ref, status, evidence = row[0].value, row[3].value, (row[7].value or "").strip()
            refs.append(ref)
            if status not in STATUSES:
                problems.append(f"{ws.title}/{ref}: bad status {status!r}")
            if status == "DONE" and not evidence:
                problems.append(f"{ws.title}/{ref}: DONE without evidence")
            if not row[2].value:
                problems.append(f"{ws.title}/{ref}: empty task")
            for path in re.findall(r"labs/\S+", evidence):
                if not (ROOT / path.rstrip(";,")).exists():
                    problems.append(f"{ws.title}/{ref}: evidence path not found: {path}")
    dupes = {r for r in refs if refs.count(r) > 1}
    assert not problems, "\n".join(problems)
    assert not dupes, f"refs on more than one row/sheet: {sorted(dupes)}"


def test_every_course_criterion_appears_exactly_once(wb):
    ids = [row[0].value for ws in task_sheets(wb) for row in task_rows(ws) if CRITERION_ID.match(str(row[0].value))]
    assert len(ids) == len(set(ids)) == EXPECTED_CRITERIA


def test_every_check_script_has_a_row(wb):
    linked = set()
    for ws in task_sheets(wb):
        for row in task_rows(ws):
            if row[1].value == "Check" and row[6].hyperlink:
                linked.add(unquote(row[6].hyperlink.target or ""))
    scripts = {str(c.path.relative_to(ROOT)).replace("\\", "/") for c in runner.discover()}
    assert scripts <= linked, f"no Check row for: {sorted(scripts - linked)}"


def test_links_resolve(wb):
    problems = []
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                link = cell.hyperlink
                if link is None:
                    continue
                if link.location:
                    sheet = link.location.split("!")[0].strip("'")
                    if sheet not in wb.sheetnames:
                        problems.append(f"{ws.title}!{cell.coordinate}: no sheet {sheet!r}")
                elif link.target and not link.target.startswith(("http://", "https://")):
                    if not (ROOT / unquote(link.target)).exists():
                        problems.append(f"{ws.title}!{cell.coordinate}: missing file {link.target}")
    assert not problems, "\n".join(problems)


def test_overview_lists_every_task_sheet(wb):
    ov = wb["Overview"]
    linked = {c.hyperlink.location.split("!")[0].strip("'") for row in ov.iter_rows(min_row=5, max_col=3)
              for c in row if c.hyperlink is not None and c.hyperlink.location}
    assert {ws.title for ws in task_sheets(wb)} <= linked
