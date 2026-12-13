# Lab 6 – Scripting, backup and whole-system diagnostics

> Course work package 06 · Guide: [guide.md](guide.md) · Status: NOT STARTED
>
> Replace every *italic prompt* with real content. Unknown value: `TODO: verify`. Not run: `NOT RUN`. Could not run: `BLOCKED` + reason. Record only what was actually observed.

## Goal (Eesmärk)

*What this lab achieves and why, in 2–3 sentences, in your own words.*

## VM(s)

| VM | Role in this lab | OS / version | Notes |
|---|---|---|---|
| TODO: verify | | | |

## Configuration and actions (Teostatud seadistused ja muudatused)

*In order: starting state, what you changed and how, why, and where the backup/rollback copy is. Do not paste whole terminal history.*

## Commands and actual results (Kontrollimine)

| # | VM | Command | Expected | Actual (short) | Exit | Evidence |
|---|---|---|---|---|---|---|
| 1 | | | | | | |

## Check output

| Date | VM | Script | Status | Interpretation | Result file / evidence |
|---|---|---|---|---|---|
| | | | NOT RUN | | |

*Script = path under `scripts/checks/`. Status = PASS / FAIL / BLOCKED / NOT RUN (PASS only means exit status 0). Interpretation = what the output shows and what the script does not check (see the guide).*

## Evidence

| File | What it proves | What it does not prove |
|---|---|---|
| | | |

## Problems and fixes

| Symptom | Check | Cause | Fix | Re-check |
|---|---|---|---|---|
| | | | | |

## What I learned

*What you now understand that you did not before; what surprised you.*

## Conclusion (Järeldus)

*3–5 sentences: what you did, why, how you verified it, what you would do if it failed.*

## Criteria (Kontrollkriteeriumid)

Source: `kontrollkriteeriumid.pdf` of this work package (IDs verbatim, descriptions paraphrased). Status: NOT RUN / IN PROGRESS / DONE / FAIL / BLOCKED. DONE needs an evidence link.

| ID | Criterion (short paraphrase) | Course check | Status | Evidence |
|---|---|---|---|---|
| S06-01 | Script exists, is executable, has a Bash header | script | NOT RUN | - |
| S06-02 | bash -n passes | script | NOT RUN | - |
| S06-03 | shellcheck passes (justified WARN if the tool is absent) | script | NOT RUN | - |
| S06-04 | Input validation: invalid user/group name and forbidden path stop before any change | script | NOT RUN | - |
| S06-04A | TP03 account parameter MANAGED_USER (default insener2) verified with getent; old name not hard-coded | script | NOT RUN | - |
| S06-05 | Dry run is the default: no system change, plan visible | script | NOT RUN | - |
| S06-06 | First run creates the required target state | script | NOT RUN | - |
| S06-07 | Second run leaves the same state: no duplicates or drift | script | NOT RUN | - |
| S06-08 | Partial state: only the missing or wrong part is repaired | script | NOT RUN | - |
| S06-09 | Postcondition: exit 0 only after getent/stat verification | script | NOT RUN | - |
| S06-10 | Package-management guidance contains update, full-upgrade, autoremove; does not present upgrade as full upgrade | script | NOT RUN | - |
| S06-11 | Backup target exists, is mounted and (where possible) is a different block device from root | script | NOT RUN | - |
| S06-12 | Backup dry run with the validated target (rsync --dry-run --itemize-changes) | script | NOT RUN | - |
| S06-13 | Checksum manifest: relative paths, excludes itself, sha256sum -c passes | script | NOT RUN | - |
| S06-14 | Restore directory exactly validated and empty before restore | script | NOT RUN | - |
| S06-15 | Restored content verified (diff -qr or equivalent) | script | NOT RUN | - |
| S06-16 | Metadata check: rsync -aHAX --dry-run shows no difference or differences justified | script | NOT RUN | - |
| S06-17 | Corrupted copy: checksum verification returns non-zero after a test modification | script | NOT RUN | - |
| M06-01 | Explain script contract, danger boundary and rollback | manual | NOT RUN | - |
| M06-02 | Understand limits of set -Eeuo pipefail | manual | NOT RUN | - |
| M06-03 | Justify backup risk, failure domain, retention and recovery objective | manual | NOT RUN | - |
| M06-04 | VM snapshot is not named the only independent backup | manual | NOT RUN | - |
| M06-05 | Restored file opened or configuration passes its syntax check | manual | NOT RUN | - |
| M06-06 | Four diagnostic scenarios resolved causally | manual | NOT RUN | - |
| M06-07 | Peer feedback led to one substantive fix and a retest | manual | NOT RUN | - |
| M06-08 | Secrets, private keys and access tokens removed from documentation | manual | NOT RUN | - |

<!-- working:start -->
## Before marking this lab complete

- [ ] Every guide step done in order; the mandatory exercises are done.
- [ ] The lab's check scripts run on the right VM(s) *after the last change*; output saved and interpreted, including WARN lines and what the scripts do not cover (or `BLOCKED` with the reason).
- [ ] Every manual criterion has a command/output or an explanation in these notes.
- [ ] The result survived a full shutdown and restart, and the checks were repeated afterwards (course rule).
- [ ] Evidence sanitized per [docs/workflow.md](../../docs/workflow.md) and linked above.
- [ ] No criterion marked DONE without an evidence link; no row left without a status.
- [ ] Conclusion written; any AI help recorded in [99-sources-and-ai.md](../99-sources-and-ai.md).
- [ ] `pytest` still passes locally.
<!-- working:end -->
