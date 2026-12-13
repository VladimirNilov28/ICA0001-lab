# Lab 5 – Processes, services and logs

> Course work package 05 · Guide: [guide.md](guide.md) · Status: NOT STARTED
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
| P05-01 | Tools present (ps, pgrep, systemctl, journalctl, systemd-analyze, logger) | script | NOT RUN | - |
| P05-02 | Short-lived process: PID, PPID and NI found; cleaned up with trap | script | NOT RUN | - |
| P05-03 | TERM ends the test process within a bounded time | script | NOT RUN | - |
| P05-04 | Health script file exists, root-owned, not world-writable, executable | script | NOT RUN | - |
| P05-05 | Service unit exists and passes systemd-analyze verify | script | NOT RUN | - |
| P05-06 | ExecStart uses an absolute path to an existing file | script | NOT RUN | - |
| P05-07 | Hardening: at least NoNewPrivileges=yes, no unjustified broad access | script | NOT RUN | - |
| P05-08 | Manual start gives Result=success and exit code 0 | script | NOT RUN | - |
| P05-09 | Fresh journal contains the health-OK marker | script | NOT RUN | - |
| P05-10 | Timer unit exists and passes verification | script | NOT RUN | - |
| P05-11 | Timer uses a valid OnCalendar expression | script | NOT RUN | - |
| P05-12 | Persistent=true; timer enabled and active | script | NOT RUN | - |
| P05-13 | list-timers shows the next run | script | NOT RUN | - |
| P05-14 | Learner's unit is not failed; other system failures reported separately | script | NOT RUN | - |
| M05-01 | Explain program, process, service and unit | manual | NOT RUN | - |
| M05-02 | Interpret PID, PPID, STAT, NI, CPU and memory output | manual | NOT RUN | - |
| M05-03 | Justify TERM and KILL as a last resort | manual | NOT RUN | - |
| M05-04 | Distinguish active, enabled, failed, static and masked | manual | NOT RUN | - |
| M05-05 | Journal query scoped by boot, unit, time and priority | manual | NOT RUN | - |
| M05-06 | Failure analysis: hypothesis, one change, rerun of original test | manual | NOT RUN | - |
| M05-07 | Evidence contains no full authentication log or restricted data | manual | NOT RUN | - |
| M05-08 | Explain timer Persistent=true in relation to calendar scheduling | manual | NOT RUN | - |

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
