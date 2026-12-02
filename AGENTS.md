# AGENTS.md - Instructions for AI coding agents

Applies to Hermes, Codex, Claude Code and any other automated assistant working in this repository.
Humans should read it too: it is the contract for how work is done here.

## Project context

- Course: ICA0001 - Operating Systems, TalTech. Deadline: 11 December 2026.
- Goal: complete the assessed laboratories TP01-TP06 and build a professional infrastructure portfolio.
- Environment: Proxmox VE (QEMU/KVM) hosting Ubuntu LTS guests. See `docs/architecture.md`.
- TP00 is engineering preparation, not an assessed laboratory.
- Academic requirements always outrank optional portfolio work. Issues labelled `optional` (#3, #35) are
  deferred if they threaten the course submission.
- Source of truth for requirements: the original course materials (kept locally, never committed) and
  `docs/requirements.md`. If a requirement cannot be checked against the originals, mark it provisional.
  Do not invent academic requirements.

## Engineering principles

- Prefer simplicity over unnecessary complexity; avoid overengineering and speculative abstractions.
- Prioritize reproducibility, security and correctness over speed.
- Follow the original university requirements; record deviations explicitly.
- Prefer native Linux utilities and Bash. No Python/C frameworks for infrastructure.
- Out of scope until after the deadline: Terraform, OpenTofu, Ansible, Kubernetes, Prometheus, Grafana, Packer.
- Follow least privilege: run as an ordinary user, use `sudo` only for the specific command that needs it.
- Implement automation incrementally; every script is tested before the next one is added.
- Never fabricate execution results, command output, measurements, peer reviews or assessment outcomes.
  If something was not run, record it as `NOT RUN` or `BLOCKED`.

## Execution workflow (every GitHub Issue)

1. Retrieve the issue and its acceptance criteria (`gh issue view <n> --comments`).
2. Review the relevant course requirements (see `docs/requirements.md` and the local course materials).
3. Inspect the current environment before assuming anything (hosts, interfaces, disks, versions).
4. Propose an implementation approach; for risky or irreversible steps wait for confirmation.
5. Implement the change in small, reviewable steps.
6. Execute the applicable verification procedures, including a restart/persistence check when required.
7. Capture actual evidence in `docs/evidence/tpNN/` using the templates in `docs/templates/`.
8. Update documentation: `docs/report.md`, `docs/requirements.md` status and evidence columns.
9. Review the Git diff (`git diff --stat`, `git diff`) and scan it for secrets and personal data.
10. Commit and push verified changes only.
11. Update the GitHub Issue (summary, evidence links, verification results) and its Project status.

Do not close an issue until every acceptance criterion is satisfied and evidenced. If blocked, leave it
open and document the blocker in an issue comment.

## Infrastructure safety

- Never modify the Proxmox host without explicit authorization for that specific change.
- Never run destructive storage or filesystem operations (`dd`, `mkfs`, `wipefs`, `parted`, `rm -rf` on
  variable paths, `zfs destroy`, `qm destroy`, `pvesm remove`) without verifying the target first
  (`lsblk -f`, `findmnt`, `realpath -e`, `qm config`) and receiving explicit confirmation.
- Never expose the Proxmox management interface (default TCP 8006, SSH 22) more than necessary.
- Never enable firewall policies (UFW, Proxmox firewall) that could lock out administrators.
  Keep the console path open and a second session logged in while changing SSH or firewall rules.
- Always preserve a recovery path: console access, a tested backup, a documented rollback.
- Never overwrite a working configuration without creating a backup first (timestamped copy outside the
  edited directory) and recording where it is.
- Prefer dry-run modes where supported (`rsync --dry-run`, `netplan try`, `sshd -t`, `visudo -c`,
  `ufw --dry-run`, `systemd-analyze verify`).
- Request explicit confirmation before destructive or irreversible changes.
- Privileged integration tests run only inside the designated laboratory VMs, never on hosted CI or on a
  personal workstation.
- A VM snapshot is a rollback aid, not an independent backup.

## Security

Never commit:

- passwords, authentication tokens, API keys
- SSH private keys (public key fingerprints are fine)
- password hashes (`/etc/shadow` content)
- sensitive host configuration (management addresses, host keys, serial numbers, license data)
- VM disk images, VM backups, ISO images
- unredacted authentication logs (`auth.log`, full `journalctl` dumps)
- personal information (names, student IDs, e-mail, usernames of other people)
- original copyrighted course materials (PDFs, scripts, archives); cite by file name only

Evidence must be sanitized first and truncation marked with `[...]`. Run `make docs` (secret pattern scan)
before every commit, then review the diff by eye. Do not paste secrets into AI assistants or logs.
The repository is public: assume everything committed is world-readable.

## Documentation

- Repository documentation: English.
- Academic report (`docs/report.md`): Estonian, subject to the original course instructions. The course asks
  for one consolidated individual document, exported as a single searchable-text PDF, with a section per
  laboratory.
- Code and comments: English.
- Document actual commands, actual results and deviations. Separate expected results from observed results.
- Every piece of evidence states what it proves and what it does not prove.
- Record AI assistance honestly according to the course requirements (what it was used for, what was
  verified, what was corrected). AI must not supply invented outputs.
- Never fabricate peer reviews or assessment results.
- Unknown values are written as `TBD`; do not guess IP addresses, bridge names, VM IDs, disk IDs or sizes.

## Git conventions

Conventional Commits. Allowed types and scopes:

```text
feat(infra):     feat(network):   feat(security):  feat(storage):
feat(systemd):   feat(backup):    fix:             test:
docs:            chore:           ci:
```

- Reference the GitHub Issue in the commit body or footer (`Refs #N`; use `Closes #N` only when the
  acceptance criteria are met).
- One logical change per commit. Do not touch unrelated files.
- Never force-push to `main`; never rewrite published history without explicit approval.
- Do not change existing GitHub Projects, labels, milestones or issue numbering unnecessarily.
- Do not change repository visibility or add a licence without the owner's decision.

## Verification commands

```bash
make help      # list targets
make lint      # bash -n + ShellCheck on *.sh
make test      # Bats unit tests (tests/unit)
make docs      # required files, local links, secret patterns
make verify    # lint + test + docs
make clean     # remove generated files
```

`make verify` covers repository files only. Verification of the lab VMs is not automated yet.
