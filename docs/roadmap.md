# Roadmap

Deadline: **11 December 2026** (milestone [ICA0001 - Course Submission](https://github.com/VladimirNilov28/ICA0001-lab/milestone/1)).
Dates per phase are not fixed yet (TBD). Estimates are taken from the GitHub Issues and are the issue
authors' planning figures, not measurements.

Rules: academic requirements first; `optional` issues (#3, #35) are done only if they do not delay the
submission; each TP is complete only when its result survives a full shutdown and restart.

## Order and dependencies

```mermaid
flowchart LR
  tp00[TP00 prepare host and repo] --> tp01[TP01 VMs and baseline]
  tp01 --> tp02[TP02 CLI and filesystems]
  tp01 --> tp03[TP03 packages and access]
  tp03 --> tp04[TP04 network, SSH, UFW]
  tp04 --> tp05[TP05 systemd and logs]
  tp05 --> tp06[TP06 automation and recovery]
```

The order follows the course sequence; TP02 and TP03 depend only on working VMs from TP01.
The next unstarted issue is [#1](https://github.com/VladimirNilov28/ICA0001-lab/issues/1)
(Proxmox host and administrative access), which blocks TP01.

## TP00 - Environment & Infrastructure

Project: [12](https://github.com/users/VladimirNilov28/projects/12). Estimated effort: 3.75 h.

| Issue | Title | Estimate (h) | Note |
|---|---|---|---|
| [#1](https://github.com/VladimirNilov28/ICA0001-lab/issues/1) | Prepare Proxmox host and administrative access | 2 |  |
| [#2](https://github.com/VladimirNilov28/ICA0001-lab/issues/2) | Bootstrap repository and documentation workflow | 1 |  |
| [#3](https://github.com/VladimirNilov28/ICA0001-lab/issues/3) | Set up lightweight CI and local verification | 0.75 | optional |

## TP01 - Virtualization & OS Provisioning

Project: [13](https://github.com/users/VladimirNilov28/projects/13). Estimated effort: 5 h.

| Issue | Title | Estimate (h) | Note |
|---|---|---|---|
| [#4](https://github.com/VladimirNilov28/ICA0001-lab/issues/4) | Verify Ubuntu installation media and design VM topology | 1 |  |
| [#5](https://github.com/VladimirNilov28/ICA0001-lab/issues/5) | Provision both Ubuntu VMs and capture baseline | 2 |  |
| [#6](https://github.com/VladimirNilov28/ICA0001-lab/issues/6) | Install SSH and create lab authentication key | 0.5 |  |
| [#7](https://github.com/VladimirNilov28/ICA0001-lab/issues/7) | Back up, restore and validate VM persistence | 1.5 |  |

## TP02 - Linux CLI & Filesystems

Project: [14](https://github.com/users/VladimirNilov28/projects/14). Estimated effort: 5 h.

| Issue | Title | Estimate (h) | Note |
|---|---|---|---|
| [#8](https://github.com/VladimirNilov28/ICA0001-lab/issues/8) | Create a safe CLI practice dataset | 0.5 |  |
| [#9](https://github.com/VladimirNilov28/ICA0001-lab/issues/9) | Implement file discovery and content searches | 1 |  |
| [#10](https://github.com/VladimirNilov28/ICA0001-lab/issues/10) | Practice shell streams, quoting and help | 1 |  |
| [#11](https://github.com/VladimirNilov28/ICA0001-lab/issues/11) | Inspect filesystems and temporary storage | 1.5 |  |
| [#12](https://github.com/VladimirNilov28/ICA0001-lab/issues/12) | Validate pipelines and complete integrated CLI challenge | 1 |  |

## TP03 - Package Management & Access Control

Project: [15](https://github.com/users/VladimirNilov28/projects/15). Estimated effort: 6 h.

| Issue | Title | Estimate (h) | Note |
|---|---|---|---|
| [#13](https://github.com/VladimirNilov28/ICA0001-lab/issues/13) | Audit package sources and perform full upgrade | 1 |  |
| [#14](https://github.com/VladimirNilov28/ICA0001-lab/issues/14) | Design RBAC and manage lab users and groups | 1.5 |  |
| [#15](https://github.com/VladimirNilov28/ICA0001-lab/issues/15) | Configure collaborative directories and test access boundaries | 1.5 |  |
| [#16](https://github.com/VladimirNilov28/ICA0001-lab/issues/16) | Configure least-privilege sudo and recovery | 1.5 |  |
| [#17](https://github.com/VladimirNilov28/ICA0001-lab/issues/17) | Verify access policy in a fresh session | 0.5 |  |

## TP04 - Networking & System Hardening

Project: [16](https://github.com/users/VladimirNilov28/projects/16). Estimated effort: 7.5 h.

| Issue | Title | Estimate (h) | Note |
|---|---|---|---|
| [#18](https://github.com/VladimirNilov28/ICA0001-lab/issues/18) | Configure persistent lab networking and name resolution | 2 |  |
| [#19](https://github.com/VladimirNilov28/ICA0001-lab/issues/19) | Establish verified SSH key authentication | 1.5 |  |
| [#20](https://github.com/VladimirNilov28/ICA0001-lab/issues/20) | Harden SSH and review forwarding risks | 1.5 |  |
| [#21](https://github.com/VladimirNilov28/ICA0001-lab/issues/21) | Enforce UFW policy and prove network boundaries | 1.5 |  |
| [#22](https://github.com/VladimirNilov28/ICA0001-lab/issues/22) | Troubleshoot network failures and retest after cold boot | 1 |  |

## TP05 - Systemd & Observability

Project: [17](https://github.com/users/VladimirNilov28/projects/17). Estimated effort: 5 h.

| Issue | Title | Estimate (h) | Note |
|---|---|---|---|
| [#23](https://github.com/VladimirNilov28/ICA0001-lab/issues/23) | Inspect Linux processes, priorities and signals | 1 |  |
| [#24](https://github.com/VladimirNilov28/ICA0001-lab/issues/24) | Implement hardened systemd health service | 1.5 |  |
| [#25](https://github.com/VladimirNilov28/ICA0001-lab/issues/25) | Schedule persistent health checks with systemd timer | 1 |  |
| [#26](https://github.com/VladimirNilov28/ICA0001-lab/issues/26) | Collect scoped journals and diagnose service failure | 1 |  |
| [#27](https://github.com/VladimirNilov28/ICA0001-lab/issues/27) | Validate service persistence and VM-copy identity | 0.5 |  |

## TP06 - Automation & Disaster Recovery

Project: [18](https://github.com/users/VladimirNilov28/projects/18). Estimated effort: 16 h.

| Issue | Title | Estimate (h) | Note |
|---|---|---|---|
| [#28](https://github.com/VladimirNilov28/ICA0001-lab/issues/28) | Implement safe idempotent provisioning script | 3 |  |
| [#29](https://github.com/VladimirNilov28/ICA0001-lab/issues/29) | Implement backup target validation and checksum verification | 2 |  |
| [#30](https://github.com/VladimirNilov28/ICA0001-lab/issues/30) | Implement safe trial restore and metadata checks | 1.5 |  |
| [#31](https://github.com/VladimirNilov28/ICA0001-lab/issues/31) | Execute provisioning and recovery acceptance matrix | 2 |  |
| [#32](https://github.com/VladimirNilov28/ICA0001-lab/issues/32) | Complete four end-to-end fault diagnosis scenarios | 1.5 |  |
| [#33](https://github.com/VladimirNilov28/ICA0001-lab/issues/33) | Obtain peer review and implement one substantive fix | 1 |  |
| [#34](https://github.com/VladimirNilov28/ICA0001-lab/issues/34) | Finalize consolidated course report and submission | 4 |  |
| [#35](https://github.com/VladimirNilov28/ICA0001-lab/issues/35) | Add portable Bash regression tests | 1 | optional |

Issue states and project status are authoritative on GitHub; this table is a planning snapshot taken at bootstrap time (35 issues, all open).
