# Lab 6 guide – Scripting, backup and whole-system diagnostics

Course files (local only, `docs/Lab_ICA0001/06/`): `oppijale.pdf`, `06-skript-varundus-ja-taastamine.pdf` (slides),
`oppematerjal.pdf`, `harjutusulesanded.pdf` (12 mandatory + 3 optional), `kontrollkriteeriumid.pdf` (S06-01..17 and S06-04A
script, M06-01..08 manual), `kordamiskusimused.pdf`, `06-skript-varundus-ja-tervikdiagnostika.sh` (course self-check, now `scripts/checks/06-backup-diagnostics/backup-restore-diagnostics-check.sh`).
Notes: [notes.md](notes.md). Status and criteria: [tracker](../../ICA0001-tracker.xlsx), sheet `#28 Lab 06 Scripts Backup`.

## What this lab is for

Automate one repeatable admin task safely, prove that a backup can be restored, and tie all earlier labs into one
whole-system diagnosis you can defend orally.

## Required outcome (course, paraphrased)

- At least one simple Bash script does a justified, repeatable admin task: readable, checks preconditions, exits with a
  clear code, tolerates re-runs, does not depend on an earlier session.
- The backup location is justified and checked with `findmnt --target`: on a different failure domain, or honestly
  labelled as only a logical-separation simulation (which does not replace the recoverability proof).
- The backup holds chosen data and at least one restore into a separate location was tried.
- A given fault is solved as symptom → hypothesis → check → fix → re-check.

## Steps, with the purpose of each

1. Choose a real repeating task; write input, preconditions, desired end state, errors and rollback before coding. *Purpose: the script contract (M06-01).*
2. Shebang, strict mode (`set -Eeuo pipefail`), quoting, checked exit codes, clear messages; do not hide errors. *Purpose: S06-01..03; know its limits (M06-02).*
3. Make it state-based: check whether the object/setting already exists; a second run must not duplicate. *Purpose: S06-06..08.*
4. Do not tie progress to a `/tmp` file, a PID, run order, a fixed IP or host name; durable state goes in your XDG state directory. *Purpose: survives reboot and copy.*
5. Test: first run, second run, partial state, missing precondition, wrong input, after VM reboot, on a VM copy elsewhere. *Purpose: test matrix (exercise 3).*
6. Pick the data and the risk; file-level example `rsync -aHAX --numeric-ids` to a safe target; document what the flags preserve. *Purpose: S06-12.*
7. Create a checksum list before and after the backup; restore into a NEW directory, never over the only copy. *Purpose: S06-13/14.*
8. Compare checksums, owners, groups, modes and extended attributes of restored files as appropriate. *Purpose: S06-15/16, M06-05.*
9. Let a peer run one check or restore step from your written instructions only; record where they got stuck and one fix you made. *Purpose: M06-07.*
10. Whole-system diagnosis: boot, disks, users/permissions, network/SSH/UFW, services/logs, script, backup, documentation vs the real system. *Purpose: tie labs 1–5 together.*
11. Rehearse the defence without a live AI: one change, one fault, one restore, one justified technical choice. *Purpose: oral defence.*

## Exercises (`harjutusulesanded.pdf`)

Mandatory: 1 script contract · 2 state-based script · 3 test matrix · 4 static check and reboot · 5 package-management
maintenance plan · 6 backup plan · 7 backup and checksums · 8 trial restore · 9 corrupted-backup test · 10 VM copy ·
11 four diagnosis scenarios (broken/stopped SSH; wrong UFW source network; wrong group/SGID on a shared directory;
lost or changed backup target) · 12 peer check. Optional: verifiable config file `ica0001-check.conf` · versioned backup ·
availability, RAID and LVM.

## Checks

| Script (`scripts/checks/…`) | What | Command |
|---|---|---|
| `06-backup-diagnostics/backup-restore-diagnostics-check.sh` | Course self-check, see below; takes an optional backup/restore path as its first argument | `pytest remote --target VM --lab 6` (add `--script-args "/path/on/the/vm"` for lab 6) |

Other scripts for this lab: no further scripts yet; your own backup script is a deliverable, not a check. `-k backup-restore` selects just this script.

**Course self-check, by reading its source and its library** (`scripts/lib/ica0001-check-lib.sh`; see [docs/course-notes.md](../../docs/course-notes.md)):
failed units and the boot id/uptime (library; no comparison with earlier runs); tools `bash sha256sum tar rsync stat findmnt`; the given
backup/restore object exists (SHA-256 of a file, file count of a directory); its report lies under `XDG_STATE_HOME` (the runner points that at its temporary directory, so the check still passes and nothing stays behind); with `STUDENT_SCRIPT`: `bash -n` and `shellcheck` (WARN if shellcheck is missing); with `BACKUP_TARGET`: exists,
readable tar archive or `SHA256SUMS` verifies; with `BACKUP_SOURCE`: source and target are on different devices
(`findmnt`); source vs `RESTORE_TARGET` compared with `diff -qr`.

**It does not run your script**, so it does not check: executable bit and Bash header (S06-01), input validation (S06-04),
dry-run default (S06-05), first/second run and partial-state behaviour (S06-06..09), package guidance (S06-10),
rsync dry run (S06-12), restore-directory emptiness (S06-14), `rsync -aHAX` metadata comparison (S06-16), corrupted-copy
detection (S06-17) or S06-04A, although the criteria label these as script checks. You must evidence them yourself.

## Which VM(s)

Not specified in the materials read for this guide: TODO: verify. The four diagnosis scenarios involve SSH, UFW,
a shared directory and a backup target.

## Pitfalls

- The backup target must be verified with `findmnt --target` before writing; never run `rsync --delete` unverified.
- A VM snapshot is not an independent backup (M06-04).
- Keep dry-run as the default of your script.
- No secrets in the script or in `ica0001-check.conf`.

## Evidence to collect

Script contract and usage; the test matrix with real outputs; `findmnt --target` for the backup; checksum list and
`sha256sum -c` result; restore comparison; four scenario write-ups; peer feedback and the resulting fix.
