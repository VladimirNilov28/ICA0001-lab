# Roadmap

Order follows the course sequence: each lab uses the previous labs' results (course map, `asukoht-suures-pildis.pdf`).
Deadline: **TODO: verify** (earlier docs said 11 December 2026; not re-confirmed from the course materials).
Academic requirements come first; anything else (CI polish, extra checks) waits.

## Status (the one place status is summarised; details live in each lab's notes)

| Lab | Notes | Guide | Teacher script | Status |
|---|---|---|---|---|
| 1 Setup, installation, baseline | [notes](../labs/lab01/notes.md) | [guide](../labs/lab01/guide.md) | BLOCKED: library missing | NOT STARTED |
| 2 Command line, files, help | [notes](../labs/lab02/notes.md) | [guide](../labs/lab02/guide.md) | BLOCKED: library missing | NOT STARTED |
| 3 Software, users, permissions | [notes](../labs/lab03/notes.md) | [guide](../labs/lab03/guide.md) | BLOCKED: library missing | NOT STARTED |
| 4 Network, firewall, SSH | [notes](../labs/lab04/notes.md) | [guide](../labs/lab04/guide.md) | BLOCKED: library missing | NOT STARTED |
| 5 Processes, services, logs | [notes](../labs/lab05/notes.md) | [guide](../labs/lab05/guide.md) | BLOCKED: library missing | NOT STARTED |
| 6 Scripting, backup, diagnostics | [notes](../labs/lab06/notes.md) | [guide](../labs/lab06/guide.md) | BLOCKED: library missing | NOT STARTED |

"NOT STARTED" is the recorded state of this repository: no lab step, check or VM inspection has been performed from it.
Whether you did lab work elsewhere before the reorganisation is not known here; update the rows when you transfer real results.

## Before lab 1

1. Obtain `lib/ica0001-check-lib.sh` from the instructor (see [course-notes.md](course-notes.md)). Without it teacher checks stay `BLOCKED`.
2. Fill the VM table in [infrastructure.md](infrastructure.md) from inspection, and resolve questions I-01..I-03.
3. Confirm the final-document language and the deadline (D-08, D-09).
4. Set up the check runner and run the harmless `--lab common` check once (README).

## Old GitHub plan (needs revision)

Read-only snapshot of the issue list (36 issues: #1-#3 closed, #4-#36 open) and the seven Projects (TP00-TP06). They were
written for a different plan (provision two Ubuntu VMs from an ISO on a Proxmox host the project would prepare, with
per-issue traceability to `docs/requirements.md`, `docs/evidence/tpNN/`, `infrastructure/proxmox/`, `docs/architecture.md`;
none of those paths exist any more). Issues were **not** created, edited, closed or commented on; the owner revises them
separately. Treat every row below as **needs revision**.

| Old issues | Old title (short) | Now covered by | Conflict / reason to revise |
|---|---|---|---|
| #1 (closed), #2 (closed), #3 (closed) | TP00: Proxmox host, repo bootstrap, CI | - | #1 is closed but this repository holds no host inventory, console check or approval record (the old matrix said "Not Started"). Host changes need explicit authorization. Bootstrap and CI as described no longer exist |
| #36 (open) | TP00: write docs about the real environment, `TODO: verify` for unknowns | [infrastructure.md](infrastructure.md) | Same intent; its checklist (hardware, Proxmox version, bridges, remote access path) is still unfilled |
| #4-#7 | TP01 media, VMs, SSH key, backup/restore | Lab 1 | Assume provisioning from an ISO; actual VMs and topology differ (see [infrastructure.md](infrastructure.md)) |
| #8-#12 | TP02 CLI and filesystems | Lab 2 | Re-map to the CH01-CH20 exercises |
| #13-#17 | TP03 packages and access | Lab 3 | Re-map to the 24 exercises |
| #18-#22 | TP04 network, SSH, UFW | Lab 4 | Assume the course's two-VM topology; the Tailscale/VyOS management path is not considered |
| #23-#27 | TP05 systemd and logs | Lab 5 | Re-map to the 10 mandatory exercises |
| #28-#34 | TP06 automation, DR, peer review, final report | Lab 6 and the final document | The report issue should point at the new assembly flow |
| #35 | Optional Bash regression tests | `tests/` (pytest) | Superseded: Bats is not used |

The old 155-ID traceability matrix is not kept as a file: the same IDs (checked against the criteria PDFs) are now the
`Criteria` table at the bottom of each `labs/labNN/notes.md`. The old per-ID issue mapping was derived from the issues, not
from the course, and is dropped.
