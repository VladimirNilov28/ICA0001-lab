# Lab 2 – Command line, files and help

> Course work package 02 · Guide: [guide.md](guide.md) · Status: NOT STARTED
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
| TP02-K01 | Work is done on an Ubuntu system | script | NOT RUN | - |
| TP02-K02 | Required commands present (find, grep, lsblk, findmnt, df, du, stat) | script | NOT RUN | - |
| TP02-K03 | Workspace is under the learner's home directory | manual | NOT RUN | - |
| TP02-K04 | Mutating commands are confined to the workspace | manual | NOT RUN | - |
| TP02-K05 | Root filesystem has free space | script | NOT RUN | - |
| TP02-K06 | Inode usage checked | script | NOT RUN | - |
| TP02-K07 | Practice dataset is complete (config, list, log, large file, link objects) | manual | NOT RUN | - |
| TP02-K08 | find skips cache and archive trees (-prune) | manual | NOT RUN | - |
| TP02-K09 | Multi-extension find is correctly grouped | manual | NOT RUN | - |
| TP02-K10 | grep excludes the cache directory | manual | NOT RUN | - |
| TP02-K11 | Extended regex matches two terms | manual | NOT RUN | - |
| TP02-K12 | Size search finds files over 2 MiB | manual | NOT RUN | - |
| TP02-K13 | Time search separates recent from old files | manual | NOT RUN | - |
| TP02-K14 | Broken symbolic link found | manual | NOT RUN | - |
| TP02-K15 | stdout and stderr redirected separately | manual | NOT RUN | - |
| TP02-K16 | tee creates a visible audit trail | manual | NOT RUN | - |
| TP02-K17 | Complex filenames handled safely | manual | NOT RUN | - |
| TP02-K18 | Key found via local help | manual | NOT RUN | - |
| TP02-K19 | File types distinguished | manual | NOT RUN | - |
| TP02-K20 | Block device, filesystem and mount point related | both | NOT RUN | - |
| TP02-K21 | Safe removal of storage media | manual | NOT RUN | - |
| TP02-K22 | df vs du difference understood | manual | NOT RUN | - |
| TP02-K23 | Inode experiment is bounded and verified | both | NOT RUN | - |
| TP02-K24 | locate vs find difference clear | manual | NOT RUN | - |
| TP02-K25 | Exit codes interpreted correctly | manual | NOT RUN | - |
| TP02-K26 | pipefail effect demonstrated | manual | NOT RUN | - |
| TP02-K27 | Integrated data flow answers a question | manual | NOT RUN | - |
| TP02-K28 | Results persist in a new terminal | manual | NOT RUN | - |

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
