# Infrastructure

Overview of the real lab environment. Task and lab status live in [../ICA0001-tracker.xlsx](../ICA0001-tracker.xlsx); lab
procedures live in `labs/labNN/guide.md`. The longer recovered setup history is in
[infrastructure-history.md](infrastructure-history.md).

## Architecture

```text
MacBook (repository, pytest runner, Tailscale client)
   |-- Tailscale management access --> Proxmox host
   `-- advertised lab route 10.10.0.0/24 --> Proxmox subnet router
                                             |-- vmbr0 --> VyOS WAN (eth0)
                                             `-- vmbr1 --> VyOS LAN (eth1)
                                                          |-- Ubuntu Server
                                                          `-- Ubuntu Client
```

- The repository, the pytest runner and the SSH client run on the MacBook. The instructor has approved Proxmox for the lab.
- Tailscale is installed on the Proxmox host only, not on the guest VMs. Recovered history says the host advertised
  `10.10.0.0/24` as a subnet route, and a ping from the MacBook to the Ubuntu Server on that subnet succeeded at the
  time. This is historical evidence, not a current reachability or persistence check. Tailscale and SSH settings are
  still kept out of the repository.
- Direct SSH and Web UI access to the Proxmox host through Tailscale were reported working. From the MacBook, SSH
  aliases `ica-server` and `ica-client` now connect to the Ubuntu guests through the advertised lab subnet route.
  The separate `proxmox` alias reaches the host; Proxmox also has its own `vyos` and `ubuntu-server` aliases.
  The runner executed both Lab 1 checks on target `client`. At the time, the course check reported
  `ROLE=client` and an unset `WORKSTATION_HOST`; the owner later corrected the local settings to
  `ROLE=workstation` and `WORKSTATION_HOST=ubuntu-client`. That corrected configuration has not been
  rerun. `SSH_PUBLIC_KEY` was unset during the earlier test run. Full SSH configs, addresses, usernames
  and key paths stay on the machines and are not copied here.
- Proxmox initially could not ping the lab VMs because it had no route to their subnet. The owner reports reserving
  VyOS's DHCP-assigned WAN address in MikroTik DHCP and adding a route through that stable next hop; after that,
  Proxmox could ping the VMs. The supplied Proxmox route and ping outputs, along with the owner-reported successful restart, are recorded in [Lab 1 notes](../labs/lab01/notes.md).
- Checks are sent from the MacBook over SSH; output and exit status come back into `results/` (ignored by Git). Nothing
  permanent is installed on a VM; see [course-notes.md](course-notes.md).
- SSH aliases, users, keys and addresses stay in `~/.ssh/config` and the ignored `config/targets.toml`, never in the repository.

## VMs

| VM ID in latest screenshot | VM | Role | OS / ISO version | Network / access |
| --- | --- | --- | --- | --- |
| 100 | VyOS | Virtual router/firewall | VyOS 2026.10.01-0035-rolling | `net0` on `vmbr0`; `net1` on `vmbr1`; guest routing was reported working |
| 101 | Linux Server | Course server | Ubuntu Server 26.04.1 | `net0` on `vmbr1`; MacBook ping over subnet routing was reported working |
| 102 | Linux Client | Course workstation | Ubuntu Desktop 26.04.1 | `net0` on `vmbr1` |

The VM IDs above follow the later Proxmox Hardware screenshots in [Lab 1 notes](../labs/lab01/notes.md). Older
conversation excerpts assign different IDs and resources, so the IDs still need a current `qm config` inventory.

Installation sources: <https://vyos.net/get/>, <https://ubuntu.com/download/server>, <https://ubuntu.com/download/desktop>.

## Open points

- Retest that Tailscale advertises the lab subnet and that the route persists after a Proxmox reboot.
- Correct the Client course settings to use `ROLE=workstation`; `WORKSTATION_HOST=ubuntu-client` is now set. Set
  `SSH_PUBLIC_KEY` only to the real public-key path when ready. Save sanitized Client check output.
- Capture the current Proxmox route and repeat a ping to each guest, including after a Proxmox reboot, to verify
  that the reported working route persists. The route is for `10.10.0.0/24` via the VyOS WAN address reserved in
  MikroTik DHCP; the home-network gateway address is intentionally omitted.
- Confirm the live VM IDs and resources; older dialogue and later Proxmox screenshots disagree on numbering and sizes.
- Confirm which source network reaches the Ubuntu Server for SSH, before restricting it with UFW in Lab 4.
- VyOS is Debian-based, not Ubuntu; the course scripts may only partly apply to it: `TODO: verify`.

Until a point is confirmed with observed output, treat it as unverified. Differences from the course's VirtualBox example
topology are recorded in [course-notes.md](course-notes.md).

## Safety

Rules for changing Proxmox, SSH, Netplan and firewalls (authorization, console path, backups, snapshots) are in
[../AGENTS.md](../AGENTS.md) under "Infrastructure safety".
