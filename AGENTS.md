# AGENTS.md - Instructions for AI coding agents

Applies to Hermes, Codex, Claude Code and any other automated assistant working in this repository.
Humans should read it too. Start with `README.md` (workflow and commands).

## Project context

- Course: ICA0001 - Operating Systems, TalTech. Deadline: TODO: verify.
- Goal: complete the six assessed labs, understand the material, and document real results.
- Work happens on a MacBook; lab VMs (VyOS, Linux Server, Linux Client on a home Proxmox host) are reached by SSH.
  VM roles, addresses and topology are unverified: see `docs/infrastructure.md`.
- Source of truth for requirements: the course PDFs and text in `docs/Lab_ICA0001/` (local only, never committed, never
  edited). Do not invent academic requirements; if the course and the repository disagree, keep the course requirement and
  record the discrepancy in `docs/course-notes.md`.
- The shell checks (including the course-provided self-checks and their library) are ordinary project code, tracked in
  Git under `scripts/`. Course PDFs and other reference material stay local-only; do not copy them into the repository.
- `ICA0001-tracker.xlsx` is the only place for task/lab status (one sheet per Issue plus `General`); Markdown carries no
  status tables. Do not create, edit, close or comment on GitHub Issues, Projects or milestones
  unless the owner asks.

## Engineering principles

- Smallest structure that works; no new layers, frameworks or dependencies unless they clearly simplify the workflow.
- Checks are Bash (`scripts/checks/`). Python is only the local runner and tests (`labcheck/`, `remote/`, `tests/`).
  Do not rewrite shell checks in Python. Keep the course scripts' behaviour intact; change one only when the runner
  requires it and record why in `scripts/checks/README.md`.
- Never fabricate execution results, output, measurements, peer reviews or assessment outcomes.
  Not run = `NOT STARTED` in the tracker (`NOT RUN` in prose); could not run = `BLOCKED` plus the reason; ran and failed = `FAIL`. Unknown value = `TODO: verify`.
- A check proves only what it tests. State what a piece of evidence proves and what it does not.
- Least privilege: ordinary user; `sudo` only for the specific command that needs it. The remote runner stays
  unprivileged by default; `--sudo-check` may use the ignored per-target `.env` password only for the read-only
  UFW and `sshd` probes in the Lab 4 self-check. Never run the whole check script as root.
- Out of scope until after the course: Terraform, OpenTofu, Ansible, Kubernetes, Prometheus, Grafana, Packer.

## Working a lab

1. Read `labs/labNN/guide.md` and the course files it names; inspect the real environment before assuming anything.
2. For risky or irreversible steps, propose first and wait for confirmation.
3. Implement in small steps; owner-run remote checks: `pytest remote --target NAME --lab N` (README, "Running checks").
4. Capture sanitized evidence in `labs/labNN/evidence/`, update `labs/labNN/notes.md` (written work) and the lab's tracker row (status + evidence path); see docs/workflow.md.
5. Run `pytest` (local tests), review `git diff` (staged and unstaged), scan for secrets and personal data.

Remote checks run only when the owner asks for them and names the target. Never connect to Proxmox, the VPN or a VM on
your own initiative; never run remote checks from CI.

## Infrastructure safety

- Never modify the Proxmox host without explicit authorization for that specific change.
- Never run destructive storage or filesystem operations (`dd`, `mkfs`, `wipefs`, `parted`, `rm -rf` on variable paths,
  `zfs destroy`, `qm destroy`, `pvesm remove`) without verifying the target first (`lsblk -f`, `findmnt`, `realpath -e`,
  `qm config`) and receiving explicit confirmation.
- Never expose the Proxmox management interface more than necessary.
- Never enable firewall policies (UFW, Proxmox firewall) that could lock out administrators; keep the console path open
  and a second session logged in while changing SSH, Netplan or firewall rules.
- Preserve a recovery path: console access, a tested backup, a documented rollback. Back up a working configuration
  before overwriting it (timestamped copy outside the edited directory) and record where it is.
- Prefer dry runs (`rsync --dry-run`, `netplan try`, `sshd -t`, `visudo -c`, `systemd-analyze verify`).
- Privileged or destructive tests run only inside the lab VMs, never on hosted CI or on the MacBook.
- A VM snapshot is a rollback aid, not an independent backup.

## Security

Never commit: passwords, tokens, API keys, VPN auth keys; SSH private keys (public fingerprints are fine); password
hashes; management addresses, tailnet names, host keys, serial numbers, license data; VM images, backups, ISOs;
unredacted auth logs or full journal dumps; personal data (names, student IDs, e-mail, other people's user names);
course PDFs. SSH details live in `~/.ssh/config`; personal runner settings live in the ignored `config/targets.toml` and
`config/*.conf`. Sanitize evidence first and mark truncation with `[...]`. `pytest` scans for common secret patterns;
review the diff by eye anyway. The repository is public.

## Documentation

- Repository docs and code comments: English. The final document's language is TODO: confirm with the instructor.
- One working note per lab (`labs/labNN/notes.md`); `scripts/build-report.sh` assembles the single final document.
  Do not create separate per-lab reports or a second summary.
- Record observed results only; separate expected from observed. Record AI assistance honestly in
  `labs/99-sources-and-ai.md` (what for, what was verified, what was corrected).

## Git conventions

Conventional Commits (`feat`, `fix`, `docs`, `test`, `chore`, `ci`; scope optional). One logical change per commit,
no unrelated files. Reference an issue only if the owner names one. No force-push to `main`, no history rewriting, no
change to repository visibility or licence without the owner's decision. Do not commit unless asked.

## Verification

```bash
pytest          # local tests: runner (fake ssh), repo hygiene, shell scripts; never touches a VM
make lint       # ShellCheck on scripts/, if installed
make report     # assemble build/report.md
```

`pytest` verifies repository files only. Verification of the lab VMs is manual plus `pytest remote ...` run by the owner.
