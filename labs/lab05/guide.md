# Lab 5 guide – Processes, services and logs

Course files (local only, `docs/Lab_ICA0001/05/`): `oppijale.pdf`, `05-protsessid-teenused-ja-logid.pdf` (slides),
`oppematerjal.pdf`, `harjutusulesanded.pdf`, `kontrollkriteeriumid.pdf` (P05-01..14 script, M05-01..08 manual),
`kordamiskusimused.pdf`, `05-protsessid-teenused-ja-logid.sh` (course self-check, now `scripts/checks/05-services-logs/processes-services-logs-check.sh`). Notes: [notes.md](notes.md). Status and criteria: [tracker](../../ICA0001-tracker.xlsx), sheet `#23 Lab 05 Services Logs`.

## What this lab is for

Tell a process from a service, manage systemd units, and use logs for cause-based troubleshooting, including a
small service and timer of your own that survive a reboot.

## Required outcome (course, paraphrased)

- Find a process's PID, parent, user and resource use.
- Check, start, stop, reload and enable/disable a service; know what `active` vs `enabled` mean.
- Query logs by boot, unit, priority and time range.
- Repeat the same test after a fix.

## Steps, with the purpose of each

1. Distinguish program, process, thread, service and systemd unit; find PID, PPID, user, state, command line. *Purpose: M05-01/02.*
2. Describe a resource symptom with `ps`, `pgrep`, `top`/`htop`, `free`, `uptime`, `vmstat`. *Purpose: evidence-based, not guessed.*
3. Start a safe background test process, change its priority, end it with TERM first; KILL only with a reason. *Purpose: M05-03.*
4. Distinguish `active`, `enabled`, `failed`, `masked`. *Purpose: M05-04.*
5. Read a unit with `systemctl cat`; never edit package-owned files, use a drop-in. *Purpose: safe configuration.*
6. Tie `systemctl status`, `journalctl -u`, current-boot log and dependencies into one diagnosis. *Purpose: M05-05.*
7. Create a simple oneshot service and timer, validate the unit files, show the output in the journal. *Purpose: P05-04..13.*
8. Introduce a fault on a copy or follow the instructor's: wrong `ExecStart`, missing file, wrong permission, busy port; change one thing at a time. *Purpose: M05-06.*
9. Write symptom, first hypothesis, check, actual cause, change, re-check. *Purpose: causal diagnosis.*
10. Reboot (or restart the service) and prove what should persist and what should not. *Purpose: P05-12, `Persistent=true`.*

## Exercises (`harjutusulesanded.pdf`)

Mandatory: 1 current process state · 2 niceness and signal · 3 resource symptom · 4 service state map · 5 oneshot service ·
6 calendar-based timer · 7 journal queries · 8 broken service · 9 post-reboot check · 10 troubleshooting report.
Optional: classic log file · `logrotate` dry run · service drop-in file.

## Checks

| Script (`scripts/checks/…`) | What | Command |
|---|---|---|
| `05-services-logs/processes-services-logs-check.sh` | Course self-check, see below | `pytest remote --target VM --lab 5` |

Other scripts for this lab: no further scripts yet. `-k processes-services` selects just this script.

**Course self-check, by reading its source and its library** (`scripts/lib/ica0001-check-lib.sh`; see [docs/course-notes.md](../../docs/course-notes.md)):
tools `ps top systemctl journalctl systemd-analyze loginctl`; process count; failed units; counts of enabled units and
timers; error-priority log lines of this boot (always printed as a WARN to be read, not a verdict); journal disk usage
readable; **it starts a `sleep 30` process, changes its nice value to 5, ends it with TERM and always cleans up**; with
`UNIT_NAME`: unit found, enabled, last `Result=success`, `systemd-analyze verify`, and `LOG_MARKER` found in the journal;
with `TIMER_NAME`: timer found, enabled, active.

**It does not check** although the criteria list them as script checks: that the health script file is root-owned and
not world-writable (P05-04), `ExecStart` uses an absolute existing path (P05-06), hardening such as `NoNewPrivileges=yes`
(P05-07), valid `OnCalendar` (P05-11), `Persistent=true` (P05-12), next run in `list-timers` (P05-13). It also checks
`top`/`loginctl` where the criteria name `pgrep`/`logger` (P05-01). A pass from the script therefore does not establish
those criteria; collect your own evidence. Reading the unit journal as an ordinary user may be restricted; a missing
marker then can mean no permission rather than no log line (TODO: verify on the VM).

## Which VM(s)

Not specified in the materials read for this guide (the examples are about the `ssh` service and a health service):
TODO: verify.

## Pitfalls

- `kill -9` is a last resort: the process cannot clean up. Identify owner and role before ending anything.
- `enabled` ≠ `active`; `Persistent=true` only catches up missed runs, it does not make a timer start by itself.
- Do not paste full authentication logs; query narrowly (unit, boot, priority, time) and truncate with `[...]`.

## Evidence to collect

Process table with interpretation; unit files and `systemd-analyze verify` output; journal excerpts scoped by unit/boot;
`systemctl list-timers` after a reboot; the fault report (symptom → re-check).
