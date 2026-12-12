# Course notes: what the materials say, what the scripts do, where they disagree

Source of truth is `docs/Lab_ICA0001/` (local only; see "Course materials" below). Statements about the teacher
scripts come from **reading their source**; no script has been run (see the missing library below). Descriptions of
criteria are paraphrases; read the original `kontrollkriteeriumid.pdf` when wording matters.

## Course materials

`docs/Lab_ICA0001/` is ignored by Git (copyrighted course material in a public repository), so a fresh clone does not
contain it. [Lab_ICA0001.sha256](Lab_ICA0001.sha256) lists SHA-256 sums of the files as they were when this repository
was reorganised; `pytest` re-checks them when the folder exists, which shows the originals were not edited since then
(it cannot show they match the instructor's originals). Adding new files (for example the missing library) is not flagged.

Per lab folder `NN/`: `oppijale.pdf` short learner guide · `NN-*.pdf` lecture slides · `oppematerjal.pdf` study text ·
`harjutusulesanded.pdf` exercises · `kontrollkriteeriumid.pdf` criteria and what the script can/cannot check ·
`kordamiskusimused.pdf` review questions · `asukoht-suures-pildis.pdf` course map · `NN-*.sh` teacher self-check script.
Course level: `Juhised dokumentatsioni koostamiseks.txt` (documentation rules), `ICA0001-dokumentatsiooni-naidis.md/.pdf`
(sample document, fictional values).

## The teacher scripts

| Lab | File | Reads settings | Notes |
|---|---|---|---|
| 1 | `01-labor-paigaldus-ja-algseis.sh` | `ROLE`, `WORKSTATION_HOST`, `SERVER_HOST`, `SSH_PUBLIC_KEY`, `EVIDENCE_ROOT` | boot-persistence comparison (in the library) |
| 2 | `02-kasurida-failid-ja-abi.sh` | `M2_ROOT` | |
| 3 | `03-tarkvara-kasutajad-ja-oigused(1).sh` | `PROJECT_GROUPS`, `PROJECT_USERS`, `PROJECT_ROOT`, `SUDOERS_FILE` | `(1)` is a duplicate-download suffix, file untouched |
| 4 | `04-vork-tulemüür-ja-ssh.sh` | `ROLE`, `SERVER_LAB_IP`, `SSH_PORT`, `SSH_USER`, `SSH_PUBLIC_KEY`, `LAB_CIDR` | opens an outbound SSH connection from the VM it runs on |
| 5 | `05-protsessid-teenused-ja-logid.sh` | `UNIT_NAME`, `TIMER_NAME`, `LOG_MARKER` | starts and kills its own `sleep 30` probe |
| 6 | `06-skript-varundus-ja-tervikdiagnostika.sh` | `RESTORE_TARGET`, `STUDENT_SCRIPT`, `BACKUP_TARGET`, `BACKUP_SOURCE`; first argument = path to check | |

Common to all six:

1. **They cannot run on their own.** Each one starts with `. "$SCRIPT_DIR/lib/ica0001-check-lib.sh"` and then calls
   `start_report`, `load_config`, `check_ubuntu`, `ok`/`warn`/`fail`, `finish_report` (and `check_boot_persistence`,
   `check_no_failed_units`). That library is **not** in `docs/Lab_ICA0001/` (no `lib/` folder, no mention in the PDFs).
   Until you have it (**TODO: ask the instructor / look in Moodle**), the runner reports these checks as `BLOCKED` and
   does not contact the VM. I did not write a substitute: it would be inventing the teacher's checks. When you place the
   library at `docs/Lab_ICA0001/lib/ica0001-check-lib.sh`, the runner ships it with the script automatically.
2. **How the settings reach the script is unknown** (environment, command-line options, a config file; the lab 4 criteria
   only say "command-line options or a password-less configuration file"). `targets.toml` can export variables per
   target as a placeholder; confirm against the library.
3. **What the library leaves on the VM is unknown.** The criteria describe a report kept in the user's XDG state directory
   and a boot-persistence comparison that must not live in a path lost at reboot. So a teacher-script run is expected to
   leave state under `~/.local/state` on the VM. That is the teacher's design (and removing it would defeat the
   persistence check); the runner removes only its own temporary directory. TODO: verify after obtaining the library.
4. **None of them call `sudo`.** `ufw status`, `sshd -t`, `sshd -T` and reading `/etc/sudoers` need root, so run as an
   ordinary user they print WARN or skip. That is a *not verified*, not a pass. Running the whole script under `sudo`
   would change what other checks see (UID, `$HOME`) and is not demonstrably what the course intends, so the runner
   does not do it. **Open decision:** for the root-only items, run the individual commands yourself and keep their output
   as manual evidence (the script itself suggests showing checked output to the instructor).
5. Per-lab "covers / does not cover" lists are in each `labs/labNN/guide.md`.

## Discrepancies and decisions

| # | Finding | Handling |
|---|---|---|
| D-01 | Criteria PDFs label many items "script" that the shipped scripts do not test (e.g. N04-04/09/10/13/14, P05-04/06/07/11/12/13, S06-01/04..10/12/14/16/17). The lab 4 criteria call the script a formative aid that does not replace your explanation or the instructor's decision. | A passing script run is never recorded as proof of those IDs; collect your own evidence. Listed in each guide. |
| D-02 | Lab 5 criteria name `pgrep` and `logger` as required tools; the script checks `top` and `loginctl` instead. | Check the tools you need yourself. |
| D-03 | Lab 4 criteria list `WORKSTATION_LAB_IP`, `LAB_INTERFACE`, `SERVER_HOST`, `WORKSTATION_HOST` as settings; the shipped script reads none of them. | Documented; no action. |
| D-04 | Lab 6 "script" criteria S06-xx are about **your own** script, which the shipped script never executes. | Test your script and keep that output as evidence. |
| D-05 | The course's example topology (workstation + server, NAT + internal network, VirtualBox) differs from the actual one (VyOS + Linux Server + Linux Client on Proxmox via Tailscale/SSH). | Neither is forced onto the other; see [infrastructure.md](infrastructure.md). |
| D-06 | The repository's earlier plan (35 issues, "TP00" host preparation, Proxmox ADR) assumed provisioning two Ubuntu VMs from an ISO and treated hypervisor modification as a task. The owner's environment already exists and the host must not be changed without authorization. | Old plan retired; see [roadmap.md](roadmap.md). |
| D-07 | The earlier README quoted assessment points (20/40/40, thresholds) from "lecture slides". Those slides are not in `docs/Lab_ICA0001/`. | Not carried over. TODO: verify from the original source. |
| D-08 | The earlier docs gave the deadline as 11 December 2026. | Not repeated. TODO: verify the current deadline. |
| D-09 | The course sample document is Estonian; the documentation rules do not name a language. The earlier plan assumed Estonian. | TODO: confirm the language with the instructor. |
| D-10 | Lab 1 slides point to an Ubuntu 26.04 LTS mirror folder as the ISO source. | Take the exact release/URL from the current slides when doing lab 1. |

## What a check leaves on a VM

| Script kind | Mechanism | Left on the VM |
|---|---|---|
| Project (self-contained) | piped to `bash -s` on stdin | nothing, unless the script itself writes something (project checks here are read-only) |
| Teacher (needs sibling files) | tar stream into `mktemp -d` (`/tmp/ica0001-check.XXXXXX`), run from there, removed on exit by a trap | temp directory only if the SSH session is killed hard (list with `ls -d /tmp/ica0001-check.*`, delete by hand); plus the library's own state (item 3) |

## Evidence the final document needs (from the course documentation rules)

One individual consolidated document for the whole course; a section per lab with goal, configuration/changes,
verification, result, conclusion; evidence next to its section with an explanation of what it proves; long logs and
scripts may be appendices with a clear reference to lab and check; one searchable-text PDF (plus appendices if needed).
No six separate reports and no extra summary report. See [workflow.md](workflow.md) for how this repository produces it.
