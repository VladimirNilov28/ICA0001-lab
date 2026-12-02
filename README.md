# ICA0001 Linux Infrastructure Lab

Laboratory project for ICA0001 - Operating Systems (TalTech), built as a reproducible,
evidence-driven Linux infrastructure portfolio. Academic requirements always take priority over
optional engineering improvements.

- Repository: <https://github.com/VladimirNilov28/ICA0001-lab>
- Submission deadline: 11 December 2026
- Submission milestone: [ICA0001 - Course Submission](https://github.com/VladimirNilov28/ICA0001-lab/milestone/1)

## Project status

**Bootstrap phase.** The repository contains documentation, templates and lightweight local checks only.
No virtual machine has been provisioned, the Proxmox host has not been inspected or modified, and no
TP01-TP06 laboratory work has been done. Everything described under "Infrastructure architecture" is
**planned**, not implemented.

| Area | State |
|---|---|
| Repository structure, templates, traceability matrix | Implemented (Issue #2) |
| Local checks and CI (`make verify`, GitHub Actions) | Implemented for repository files only (Issue #3, optional) |
| Proxmox host inventory and administrative access | Not started (Issue #1) |
| Laboratory work TP01-TP06 | Not started |
| Final report (searchable PDF) | Skeleton only: `docs/report.md` |

## Project overview

The course asks for an Ubuntu LTS workstation and server that are manageable, secure and recoverable,
documented so that a second administrator can verify them. Assessment (per the course lecture slides):
documentation 20 points, combined mid-term defence 40 points, final defence 40 points; at least 51 points
and every sub-threshold are required.

This project does the assessed work (TP01-TP06) on a Proxmox VE hypervisor and keeps every claim tied to
real command output. TP00 is an engineering preparation phase and is not an assessed laboratory.

## Engineering objectives

1. Satisfy every mandatory course criterion, traced in [docs/requirements.md](docs/requirements.md).
2. Keep evidence real, sanitized and linked to a requirement ID and a GitHub Issue.
3. Make changes reversible: back up before overwriting, keep a console recovery path.
4. Prefer simple, native Linux tooling and Bash; automate only what the course requires.
5. Produce one consolidated document ([docs/report.md](docs/report.md)) that renders to a searchable PDF.

## Technology stack

| Layer | Choice | Status |
|---|---|---|
| Hypervisor | Proxmox VE with QEMU/KVM | Proposed, see [ADR-0001](docs/decisions/0001-proxmox-kvm-virtualization.md) |
| Guest OS | Ubuntu LTS (release per the current syllabus), UEFI firmware | Planned |
| Access and security | OpenSSH (Ed25519 keys), UFW, sudoers, systemd hardening options | Planned (TP03-TP05) |
| Automation | Bash, `rsync`, `sha256sum`, systemd service and timer | Planned (TP05-TP06) |
| Repository checks | Bash, ShellCheck, Bats, GNU Make, GitHub Actions | Implemented |
| Documentation | Markdown, Mermaid; Pandoc is a possible PDF route | Implemented (content pending) |

Terraform, OpenTofu, Ansible, Kubernetes, Prometheus, Grafana, Packer and custom frameworks are out of
scope until after the academic deadline.

## Infrastructure architecture

Planned design. Names, addresses, bridges, VM IDs, disks and resource sizes are **TBD** until the real
environment has been inspected (Issue #1). Details: [docs/architecture.md](docs/architecture.md).

```mermaid
flowchart LR
  admin[Administrator]
  ext[External network]
  subgraph pve[Proxmox VE host - TBD]
    wan[External bridge - TBD]
    lab[Isolated lab bridge - TBD]
    ws[Ubuntu workstation VM]
    srv[Ubuntu server VM]
  end
  bak[(Independent backup storage - TBD)]
  admin -->|management access - TBD| pve
  ext --- wan
  wan --- ws
  wan --- srv
  ws --- lab
  lab --- srv
  pve -.->|VM backups| bak
```

## Repository structure

Target structure; directories are created when they receive meaningful content.

```text
ICA0001-lab/
  .github/            CI workflow, issue and pull request templates
  docs/
    architecture.md   planned architecture (TBD items marked)
    requirements.md   requirements traceability matrix
    report.md         source of the final report (Estonian)
    roadmap.md        phases, issues, order
    decisions/        Architecture Decision Records
    templates/        ADR and evidence/test record templates
    evidence/tp00..tp06/   sanitized evidence per phase
  scripts/dev/        repository checks (no infrastructure changes)
  tests/unit/         unprivileged Bats tests
  AGENTS.md           rules for AI coding agents
  CONTRIBUTING.md     workflow and conventions
  Makefile            help, lint, test, verify, docs, clean
```

Planned later, when lab work needs them: `infrastructure/{proxmox,network,storage}`,
`configs/{netplan,ssh,ufw,sudoers,systemd}`, `scripts/{setup,health,backup}`, `tests/integration`,
`docs/{runbooks,diagrams}`.

## Laboratory roadmap

The project boards are private (not visible without signing in as the owner).

| Phase | Project board | Scope |
|---|---|---|
| TP00 - Environment & Infrastructure | [Project 12](https://github.com/users/VladimirNilov28/projects/12) | Proxmox host preparation, repository bootstrap, optional CI (not assessed) |
| TP01 - Virtualization & OS Provisioning | [Project 13](https://github.com/users/VladimirNilov28/projects/13) | Verified ISO, two Ubuntu VMs, baseline, SSH key, VM backup and restore |
| TP02 - Linux CLI & Filesystems | [Project 14](https://github.com/users/VladimirNilov28/projects/14) | Practice dataset, find/grep, streams, filesystems |
| TP03 - Package Management & Access Control | [Project 15](https://github.com/users/VladimirNilov28/projects/15) | APT, users and groups, shared directories, sudo |
| TP04 - Networking & System Hardening | [Project 16](https://github.com/users/VladimirNilov28/projects/16) | Netplan, SSH key auth and hardening, UFW |
| TP05 - Systemd & Observability | [Project 17](https://github.com/users/VladimirNilov28/projects/17) | Processes, health service and timer, journals |
| TP06 - Automation & Disaster Recovery | [Project 18](https://github.com/users/VladimirNilov28/projects/18) | Idempotent provisioning, backup/restore scripts, diagnosis, peer review, final report |

Issue-level plan: [docs/roadmap.md](docs/roadmap.md).

## Development workflow

Each GitHub Issue follows the loop defined in [AGENTS.md](AGENTS.md): read the issue and the matching
course material, inspect the real environment, implement, verify, capture actual evidence, update the
documentation, review the diff, commit with a Conventional Commit referencing the issue, and update the
issue and project. An issue is closed only when its acceptance criteria are satisfied.
See [CONTRIBUTING.md](CONTRIBUTING.md).

## Testing and verification strategy

- Repository checks (unprivileged, run locally and in CI): `make lint`, `make test`, `make docs`,
  `make verify`. Missing optional tools are reported as `SKIPPED` locally; CI requires them.
- Laboratory verification happens inside the lab VMs only, using the course criteria
  (see [docs/requirements.md](docs/requirements.md)) and the templates in
  [docs/templates/](docs/templates/). Privileged integration tests never run on hosted CI.
- A requirement is complete only after the result survives a full shutdown and restart, as the course
  requires, and evidence records expected versus observed results.
- Lab environment verification via `make verify` is **not implemented** yet.

## Security considerations

- The repository is **public**. Publishing laboratory solutions can conflict with academic integrity and
  publication rules; the owner should confirm with the instructor before lab work is committed.
  Visibility has not been changed.
- Never committed: passwords, tokens, SSH private keys, password hashes, VM images or backups,
  unredacted authentication logs, personal data, original course materials.
  `.gitignore` and `make docs` guard against the common cases; neither replaces manual review.
- Proxmox management access must not be exposed more than necessary; firewall changes keep a console
  recovery path. No licence has been added pending the owner's decision.

## Links

- Issues: <https://github.com/VladimirNilov28/ICA0001-lab/issues>
- Milestone: <https://github.com/VladimirNilov28/ICA0001-lab/milestone/1>
- Projects: see the roadmap table above.
