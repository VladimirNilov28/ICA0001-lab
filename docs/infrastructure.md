# Infrastructure

Everything here is either **stated by the owner** (not independently verified) or `TODO: verify`.
Nothing was inspected from the repository: no connection to Proxmox, Tailscale or any VM was made while writing it.
Do not fill in addresses, VM IDs, bridge names or sizes from memory; copy them from observed command output.

## Working setup (stated by the owner)

```text
MacBook (this repository, pytest, ssh)
   |  Tailscale + SSH  (path details: TODO: verify)
   v
Home Proxmox host  ->  VyOS VM, Linux Server VM, Linux Client VM
```

| Item | Value |
|---|---|
| Where the repository, notes, pytest and the `.sh` checks live | MacBook only |
| How checks reach a VM | `ssh` from the MacBook; script text is sent from the MacBook, output and exit status come back and are stored in `results/` (ignored by Git) |
| What is installed on the VMs for checks | Nothing permanent; see "What a check leaves on a VM" in [course-notes.md](course-notes.md) |
| SSH host names, users, keys, addresses | In `~/.ssh/config` on the MacBook, never in the repository |

## VMs

| VM | Role | OS / version | Reached via | Network(s) | Notes |
|---|---|---|---|---|---|
| VyOS | TODO: verify (router/firewall?) | TODO: verify | TODO: verify | TODO: verify | The course materials do not mention VyOS |
| Linux Server | TODO: verify | TODO: verify | TODO: verify | TODO: verify | |
| Linux Client | TODO: verify | TODO: verify | TODO: verify | TODO: verify | |

SSH alias per VM is configured locally in `config/targets.toml` (copy of [../config/targets.example.toml](../config/targets.example.toml)) and
`~/.ssh/config`. Roles are not assumed: fill the table after inspecting each VM
(`pytest remote --target NAME --lab common` shows what a machine calls itself).

## What the course describes (example topology, not a requirement for yours)

From the lab 1 and lab 4 materials (`docs/Lab_ICA0001/01`, `04`): two Ubuntu LTS VMs, a **workstation** that starts
management connections and a **server** that offers services. Each has two adapters: adapter 1 NAT (outbound, DHCP) and
adapter 2 an internal "lab" network. In the lab 4 example the server is `.10` and the workstation `.20` in a /24
(`192.168.56.0/24`); those are example values, the materials say to use your own. Examples assume VirtualBox.

## Differences and open questions

Status of each question is kept in the tracker ([../ICA0001-tracker.xlsx](../ICA0001-tracker.xlsx)), "Tracked in" below.
Until a question is answered here with observed output, treat it as `TODO: verify`.

| # | Question | Why it matters | Tracked in |
|---|---|---|---|
| I-01 | Which of your VMs plays the course's *workstation* and which the *server*? Likely Client and Server, not confirmed | The course scripts take `ROLE` (workstation/server); lab 1, 4, 6 criteria assume both | `#36 VM access path` |
| I-02 | What is VyOS's role relative to the course's NAT + lab network? | Labs 1 and 4 ask you to identify which interface is NAT and which is the lab network, by address and route | `#36 VM access path` |
| I-03 | Does the instructor accept Proxmox/KVM instead of the examples' VirtualBox, and what replaces OVA export/import for TP01-K17/K18 (backup archive and restore to a new VM ID?) | A checked deviation, not an approved one | `General` GEN-07 |
| I-04 | Is UEFI (OVMF) configured for the VMs (TP01-K05)? | Confirm in the VM config and with `/sys/firmware/efi` | `#4 Lab 01 Baseline` TP01-K05 |
| I-05 | Can the course scripts run on VyOS (Debian based)? | The library only WARNs when the OS is not Ubuntu, but many checks assume Ubuntu tools (apt, ufw, netplan, systemd) | `#36 VM access path` |
| I-06 | Lab 4 asks you to restrict SSH to the lab network with UFW. Which network does your MacBook (Tailscale/SSH) arrive from? | A rule that excludes it cuts off your own management path | `#18 Lab 04 Network SSH` N04-11/12 |
| I-07 | Does the lab 4 script's own SSH test in lab 4 (VM to server) work with your VM-to-VM paths? | It runs on the VM, not on the MacBook | `#18 Lab 04 Network SSH` (check row) |

## Safety rules for this environment

- Do not change the Proxmox host without explicit authorization for that exact change; record any approved change.
- Keep a console path (Proxmox console) and a second logged-in session while changing SSH, Netplan or firewall rules.
- Back up before overwriting a configuration (timestamped copy outside the edited directory) and note where it is.
- A snapshot is a rollback aid, not an independent backup.
- Do not expose the Proxmox management interface more than necessary.
