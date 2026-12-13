# Workflow: from lab guide to final document

## The loop for one lab

0. Open the lab's sheet in the tracker and pick the first open row (the `Next` line).
1. Open `labs/labNN/guide.md`: goal, required outcome, the steps in order with the purpose of each, what the checks do and do not cover.
2. Follow the steps in order on the right VM(s). Keep `labs/labNN/notes.md` open and write as you go (actions, commands, actual results, problems).
3. Run checks **from the MacBook** (see README, "Running checks"): the lab's scripts (`pytest remote --target VM --lab N`) and `--lab common` to confirm which machine answered.
4. Read the printed output and the exit status. `PASS` only means exit status 0; the course scripts also print WARN lines that you must read. `FAIL` = the script ran and found a problem; `BLOCKED` = no verdict (ssh failure, timeout, set-up error, missing dependency file).
5. Save sanitized evidence (below) and write one short interpretation per piece.
6. Update the notes: checks-and-results table and evidence table (what each file proves and does not prove).
7. Update the tracker ([../ICA0001-tracker.xlsx](../ICA0001-tracker.xlsx), the lab's sheet): set the row status and put the evidence path in the row. The sheet's `Gate` rows are the completion list; a lab is complete only when its result survived a full shutdown and restart and the checks were repeated (course rule).

The tracker is the only place for status. Its `Overview` sheet explains the status values:
`NOT STARTED` · `IN PROGRESS` · `DONE` · `BLOCKED` · `FAIL` · `N/A`. `DONE` needs an evidence path; a check you have
not run is `NOT STARTED`, never "OK". Notes hold the written documentation only; do not copy statuses into them.
Editing the workbook: change cells in Excel (or a compatible editor); add a row by copying an existing one in the same
sheet and giving it a unique `Ref`. `pytest` checks the workbook's structure and evidence paths.

## Raw results vs evidence

| | Raw result | Evidence |
|---|---|---|
| Where | `results/<lab>/<UTC time>_<target>_<script>.txt` | `labs/labNN/evidence/` |
| Created by | the runner, automatically | you, by copying and sanitizing a result or a command output |
| In Git | **no** (ignored) | yes, after the checklist below |
| Contains | full stdout, stderr, exit status, target name, script, timestamp | the relevant part only, truncation marked `[...]` |

## Evidence naming

```text
labNN-<vm>-<topic>-<YYYYMMDD>.txt        lab04-server-ufw-status-20261210.txt
labNN-<topic>.png                        lab01-vm-settings.png      (sanitized screenshot)
common-<vm>-<topic>-<YYYYMMDD>.txt       in labs/common/evidence/ (VM identification, not tied to one lab)
```

Lower case, hyphens, one topic per file. Start each text file with: VM, date/time, the question being answered, the exact command.
Link every file from the notes (evidence table) and write its path in the evidence column of the tracker row it supports.

## What each piece of evidence proves

Every row of the evidence table states both columns. Typical examples:

| Evidence | Proves | Does not prove |
|---|---|---|
| Course self-check output, exit 0 | The script's checks on that machine at that time reported no failure | Anything the script does not test (see the guide); WARN items; that the result survives a reboot |
| `ip -br address` + `ip route get` | Address on an interface, route chosen at that moment | That SSH authentication works, or that it persists after a reboot |
| `sshd -T` excerpt | Effective server settings (needs root to produce) | That a real login behaves that way |
| `sha256sum -c` OK | The copy matches the recorded hash | That the copy boots or restores |

## Sanitization checklist (before anything goes into `labs/`)

- No passwords, tokens, private keys, key passphrases, recovery keys, Tailscale auth keys, password hashes.
- No full `auth.log` or `journalctl` dump: query narrowly (unit, boot, priority, time) and truncate with `[...]`.
- No tailnet names or Tailscale addresses (`*.ts.net`, the CGNAT range 100.64/10), no public IPs, no host keys, serial numbers, licence data.
- Lab-internal addresses and VM names are fine when they are part of the task; replace everything else with a label (`<MANAGEMENT-IP>`).
- No real names, student ID, e-mail, or other people's user names. Personal data goes only into the submitted PDF.
- Public key fingerprints are fine; private keys never.
- `pytest` scans the repository for the common secret patterns; it is a safety net, not a review. Read the diff.

## Final document

The course wants **one** individual consolidated document, a section per lab, exported as a searchable-text PDF; no per-lab
reports and no extra summary report. There is exactly one source for each part:

```text
labs/00-front.md            document details, change register, goal/limits, architecture
labs/lab01..06/notes.md     one section per lab (the notes ARE the section)
labs/99-sources-and-ai.md   sources and AI use
```

`scripts/build-report.sh` concatenates them in that order into `build/report.md` (ignored by Git), drops the parts
marked `<!-- working:start -->` … `<!-- working:end -->` and rewrites evidence links. Never edit `build/report.md`.
It also prints how many `NOT RUN`, `BLOCKED`, `TODO`, `TBD` remain in the text: the document is not ready while they do.

Make the PDF (this last step is not tested in this repository; pandoc was not available when it was written):

```bash
make report                                          # -> build/report.md
pandoc build/report.md -s -o build/report.html       # then print to PDF from a browser, or, with a LaTeX engine:
pandoc build/report.md -o build/report.pdf
pdftotext build/report.pdf - | grep -c "Lab 1"       # confirm the text is searchable
```

Long logs and scripts may go in appendices; each must say which lab and which check it belongs to.
Student-written scripts (for example the lab 6 backup script) are lab deliverables, not checks: keep them next to the
notes, e.g. `labs/lab06/scripts/` (create it when needed), and install them on the VM as the assignment requires.
