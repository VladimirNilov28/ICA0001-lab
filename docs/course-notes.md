# Course notes: what the materials say, what the scripts do, where they disagree

Source of truth is the course material in `docs/Lab_ICA0001/` (PDFs and text, local only, never committed). The shell
checks that came with it now live in the project: [../scripts/checks/README.md](../scripts/checks/README.md). Statements
about those scripts and the library come from **reading their source**; none has been run through this repository's
runner against a VM. Older manually run infrastructure commands are reconstructed separately in
[infrastructure-history.md](infrastructure-history.md) and do not count as course-check evidence. Descriptions of
criteria are paraphrases; read the original `kontrollkriteeriumid.pdf` when wording matters.

## Course materials (local only)

`docs/Lab_ICA0001/` is ignored by Git, so a fresh clone does not contain it. Per lab folder `NN/`: `oppijale.pdf` short
learner guide · `NN-*.pdf` lecture slides · `oppematerjal.pdf` study text · `harjutusulesanded.pdf` exercises ·
`kontrollkriteeriumid.pdf` criteria and what the script can/cannot check · `kordamiskusimused.pdf` review questions ·
`asukoht-suures-pildis.pdf` course map. Course level: `Juhised dokumentatsioni koostamiseks.txt` (documentation rules),
`ICA0001-dokumentatsiooni-naidis.md/.pdf` (sample document, fictional values). Do not copy them into the project.

## The course scripts and their library

| Lab | Script (`scripts/checks/`) | Settings it reads |
|---|---|---|
| 1 | `01-baseline/system-baseline-check.sh` | `ROLE`, `WORKSTATION_HOST`, `SERVER_HOST`, `SSH_PUBLIC_KEY` |
| 2 | `02-cli-files/cli-workspace-check.sh` | `M2_ROOT` |
| 3 | `03-users-permissions/software-users-permissions-check.sh` | `PROJECT_GROUPS`, `PROJECT_USERS`, `PROJECT_ROOT`, `SUDOERS_FILE` |
| 4 | `04-network-ssh/network-firewall-ssh-check.sh` | `ROLE`, `SERVER_LAB_IP`, `SSH_PORT`, `SSH_USER`, `SSH_PUBLIC_KEY`, `LAB_CIDR`; opens an outbound SSH connection from the VM it runs on |
| 5 | `05-services-logs/processes-services-logs-check.sh` | `UNIT_NAME`, `TIMER_NAME`, `LOG_MARKER`; starts and kills its own `sleep 30` probe |
| 6 | `06-backup-diagnostics/backup-restore-diagnostics-check.sh` | `RESTORE_TARGET`, `STUDENT_SCRIPT`, `BACKUP_TARGET`, `BACKUP_SOURCE`; first argument = path to check |

What they have in common (verified by reading `scripts/lib/ica0001-check-lib.sh` and each script):

1. **Path assumptions.** Every script computes `SCRIPT_DIR` from `$0` and sources `$SCRIPT_DIR/lib/ica0001-check-lib.sh`.
   Piping one through `bash -s` therefore fails; the runner ships script + library as a tar bundle into a `mktemp -d`
   directory, runs it from there and removes the directory. The library is looked up in `scripts/lib/`.
2. **Settings come from a file, not the environment.** `load_config` reads `KEY=value` lines from `$ICA0001_CONFIG`
   (default `~/.config/ica0001/kontrollsatted.conf`) and the library's defaults overwrite any environment variable of the
   same name. Missing file = WARN and a general check only. The runner ships a per-target local file
   (`config/targets.toml` `settings = ...`, template `config/kontrollsatted.example.conf`) for the run and deletes it.
3. **Report file.** `start_report` writes `<part>-latest.txt` under `$ICA0001_REPORT_DIR` or `$XDG_STATE_HOME/ica0001/reports`
   (default `~/.local/state`). The library keeps no progress between runs, and the boot-persistence check only prints
   the boot id and uptime. The runner sets `XDG_STATE_HOME` inside the temporary directory, so nothing stays on the VM and
   the lab 6 check that the report lies under `XDG_STATE_HOME` still passes. The MacBook keeps the output.
4. **Exit status.** `finish_report` returns 0 = no FAIL found, 1 = at least one FAIL, 2 = the report could not be
   written/closed. **WARN does not change the status** and the library says so itself: a pass is not a grade and WARN items
   need a justification. The runner maps 2 (for these scripts), 97/98 (bundle set-up) and ssh's 255 to `BLOCKED` (no
   verdict), 1 to `FAIL`.
5. **Privileged probes.** `ufw status`, `sshd -t`, `sshd -T` and reading `/etc/sudoers` need root, so an ordinary-user
   run prints WARN or skips them: *not verified*, not a pass. Lab 4's UFW and `sshd` probes now use the shared
   `run_privileged` helper only when the owner explicitly passes `--sudo-check`; the script still runs as the ordinary
   SSH user. The local ignored `.env` supplies the per-target sudo password to a temporary file in the encrypted SSH
   bundle. No other course check uses sudo. The runner must not execute a whole script as root because that changes
   UID, `$HOME`, and the library's root-run WARN.
6. Non-Ubuntu systems get a WARN from `check_ubuntu`, not a FAIL.

Per-lab "covers / does not cover" lists are in each `labs/labNN/guide.md`.

## Discrepancies and decisions

These are findings and their handling. Open actions that follow from them (deadline, language, sudo, instructor questions) are tracked as rows in `ICA0001-tracker.xlsx`, sheet `General`.

| # | Finding | Handling |
|---|---|---|
| D-01 | Criteria PDFs label many items "script" that the shipped scripts do not test (e.g. N04-04/09/10/13/14, P05-04/06/07/11/12/13, S06-01/04..10/12/14/16/17). The lab 4 criteria call the script a formative aid that does not replace your explanation or the instructor's decision. | A passing script run is never recorded as proof of those IDs; collect your own evidence. Listed in each guide. |
| D-02 | Lab 5 criteria name `pgrep` and `logger` as required tools; the script checks `top` and `loginctl` instead. | Check the tools you need yourself. |
| D-03 | Lab 4 criteria list `WORKSTATION_LAB_IP`, `LAB_INTERFACE`, `SERVER_HOST`, `WORKSTATION_HOST` as settings; the script reads none of them. The library accepts `WORKSTATION_HOST` and `SERVER_HOST` but not `LAB_INTERFACE` or `WORKSTATION_LAB_IP` (an unknown key in the settings file only produces a WARN). | Documented; no action. |
| D-04 | Lab 6 "script" criteria S06-xx are about **your own** script, which the shipped script never executes. | Test your script and keep that output as evidence. |
| D-05 | Lab 1 criteria describe a persistence comparison with an earlier run; the library only prints boot id and uptime. | Compare outputs before/after the restart yourself (lab 1 `collect-baseline.sh` helps). |
| D-06 | The course's example topology (workstation + server, NAT + internal network, VirtualBox) differs from the actual one (VyOS + Linux Server + Linux Client on Proxmox, reached over SSH). | Neither is forced onto the other; see [infrastructure.md](infrastructure.md). |
| D-07 | The repository's earlier plan (35 issues, "TP00" host preparation, Proxmox ADR) assumed provisioning two Ubuntu VMs from an ISO and treated hypervisor modification as a task. The environment already exists and the host must not be changed without authorization. | Old plan retired and removed from the repository. |
| D-08 | The earlier README quoted assessment points (20/40/40, thresholds) from "lecture slides" that are not in `docs/Lab_ICA0001/`. | Not carried over. TODO: verify from the original source. |
| D-09 | The earlier docs gave the deadline as 11 December 2026. | Not repeated. TODO: verify the current deadline. |
| D-10 | The course sample document is Estonian; the documentation rules do not name a language. | TODO: confirm the language with the instructor. |
| D-11 | Lab 1 slides point to an Ubuntu 26.04 LTS mirror folder as the ISO source. | Take the exact release/URL from the current slides when doing lab 1. |
| D-12 | An earlier revision of this repository kept the course scripts local-only and untracked. The owner decided they are ordinary project code. | They are tracked under `scripts/`; the PDFs stay local-only. |

## What a check leaves on a VM

| Script kind | Mechanism | Left on the VM |
|---|---|---|
| Self-contained (ours) | piped to `bash -s` on stdin | nothing (our scripts are read-only) |
| Needs sibling files (course scripts) | tar stream into `mktemp -d` (`/tmp/ica0001-check.XXXXXX`), run from there with stdin closed, removed on exit by a trap; `XDG_STATE_HOME` inside it | only if the SSH session is killed hard: the temp directory (list with `ls -d /tmp/ica0001-check.*`, delete by hand). Unless a check itself does something (lab 5 starts and ends its own probe), nothing else |

## What the final document needs (from the course documentation rules)

One individual consolidated document for the whole course; a section per lab with goal, configuration/changes,
verification, result, conclusion; evidence next to its section with an explanation of what it proves; long logs and
scripts may be appendices with a clear reference to lab and check; one searchable-text PDF (plus appendices if needed).
No six separate reports and no extra summary report. See [workflow.md](workflow.md) for how this repository produces it.
