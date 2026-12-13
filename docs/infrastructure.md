# Infrastructure

Overview of the real lab environment. Task and lab status live in [../ICA0001-tracker.xlsx](../ICA0001-tracker.xlsx); lab
procedures live in `labs/labNN/guide.md`.

## Architecture

```text
MacBook (repository, pytest runner, SSH client)
   |  Tailscale (installed on the Proxmox host only) + SSH
   |  route to the guest VMs: TODO: verify
   v
Proxmox host (Tailscale installed here)
   |-- VyOS VM
   |-- Linux Server VM
   `-- Linux Client VM
```

- The repository, the pytest runner and the SSH client run on the MacBook. The instructor has approved Proxmox for the lab.
- Tailscale is installed on the Proxmox host only, not on the guest VMs. Tailscale therefore does not by itself give the
  MacBook SSH access to the guests: that depends on a route or SSH configuration that is not yet verified
  (`TODO: verify`). No method (subnet routing, ProxyJump, other) is assumed here.
- Checks are sent from the MacBook over SSH; output and exit status come back into `results/` (ignored by Git). Nothing
  permanent is installed on a VM; see [course-notes.md](course-notes.md).
- SSH aliases, users, keys and addresses stay in `~/.ssh/config` and the ignored `config/targets.toml`, never in the repository.

## VMs

| VM | Role | OS / version | Network / access |
| --- | --- | --- | --- |
| VyOS | Virtual router/firewall | VyOS 2026.10.01-0035-rolling | NAT and lab network (`TODO: verify` interfaces); SSH route from MacBook: `TODO: verify` |
| Linux Server | General-purpose Linux lab server | Ubuntu Server 26.04.1 LTS | Lab network (`TODO: verify`); SSH route from MacBook: `TODO: verify` |
| Linux Client | Course workstation (`TODO: verify`; likely, not confirmed) | Ubuntu Desktop 26.04.1 | Lab network (`TODO: verify`); SSH route from MacBook: `TODO: verify` |

Installation sources: <https://vyos.net/get/>, <https://ubuntu.com/download/server>, <https://ubuntu.com/download/desktop>.

## Open points

- MacBook-to-guest SSH route: `TODO: verify`.
- Whether Linux Client and Linux Server map to the course's *workstation* and *server* roles (the course scripts take a
  `ROLE` argument): `TODO: verify`.
- VyOS's role relative to the course's NAT + lab network, and whether it routes between the other two VMs: `TODO: verify`.
- Which network the MacBook's SSH arrives from, relevant before restricting SSH by firewall in lab 4: `TODO: verify`.
- VyOS is Debian-based, not Ubuntu; the course scripts may only partly apply to it: `TODO: verify`.

Until a point is confirmed with observed output, treat it as unverified. Differences from the course's VirtualBox example
topology are recorded in [course-notes.md](course-notes.md).

## Safety

Rules for changing Proxmox, SSH, Netplan and firewalls (authorization, console path, backups, snapshots) are in
[../AGENTS.md](../AGENTS.md) under "Infrastructure safety".
