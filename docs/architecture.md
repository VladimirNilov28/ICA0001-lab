# Architecture

**Status: proposed design. Nothing in this document has been implemented or verified.**
The real environment has not been inspected yet (Issue #1). Every environment-specific value is `TBD`
and must be filled in from observed output, never guessed.

Legend: **Course** = required or implied by the course criteria (see
[requirements.md](requirements.md)); **Proposed** = project decision awaiting confirmation;
**TBD** = unresolved.

## 1. Components

| Component | Role | Basis | Notes |
|---|---|---|---|
| Proxmox VE host | Hypervisor and management plane | Proposed ([ADR-0001](decisions/0001-proxmox-kvm-virtualization.md)) | Version, hardware, CPU virtualization support: TBD |
| QEMU/KVM | Virtualization of both guests | Proposed | Comes with Proxmox VE |
| Ubuntu workstation VM | SSH client, documentation workstation | Course (TP01-K03) | Hostname, resources: TBD |
| Ubuntu server VM | Managed server (SSH, UFW, health service, backups) | Course (TP01-K03) | Hostname, resources: TBD |
| UEFI firmware | Firmware for both VMs | Course (TP01-K05) | Proxmox: OVMF; confirm in VM config and `/sys/firmware/efi` |
| External network | Outbound connectivity for updates | Course (TP01-K04, K09) | Bridge, NAT or routed: TBD |
| Isolated lab network | Workstation-to-server traffic, no external route | Course (TP01-K04, K09) | Bridge name, subnet: TBD |
| Administrative SSH access | Key-based access to the server from the workstation | Course (TP04) | Source network, port, user: TBD |
| Firewall boundaries | UFW on the server; host-level exposure of Proxmox | Course (TP04) for UFW; Proposed for host | Rules: TBD |
| Independent backup storage | Backups outside the VMs' own storage | Course (TP01-K16) | Medium, location: TBD |

## 2. Topology

```mermaid
flowchart TB
  admin[Administrator workstation - outside scope]
  inet[External network / Internet]

  subgraph host[Proxmox VE host - TBD]
    direction TB
    mgmt[Management interface - TBD]
    vmbr_ext[External bridge - TBD]
    vmbr_lab[Isolated lab bridge - TBD, no uplink]
    subgraph ws[Ubuntu workstation VM - TBD]
      ws_ext[NIC 1 external - TBD]
      ws_lab[NIC 2 lab - TBD]
    end
    subgraph srv[Ubuntu server VM - TBD]
      srv_ext[NIC 1 external - TBD]
      srv_lab[NIC 2 lab - TBD]
    end
  end

  backup[(Independent backup storage - TBD)]

  admin -->|restricted, TBD| mgmt
  inet --- vmbr_ext
  vmbr_ext --- ws_ext
  vmbr_ext --- srv_ext
  ws_lab --- vmbr_lab
  srv_lab --- vmbr_lab
  host -.->|scheduled VM backups| backup
```

Planned traffic rules (design intent, not configuration):

- Workstation and server reach each other only over the isolated lab network.
- The external network is used for package updates only.
- The lab bridge has no route to the external network.
- Server SSH accepts connections from the lab network only (enforced by UFW and SSH configuration, TP04).

## 3. Administrative access and firewall boundaries

```mermaid
flowchart LR
  subgraph trusted[Lab network - TBD subnet]
    ws[Workstation VM]
    srv[Server VM: sshd + UFW]
  end
  other[Any other source]
  console[Hypervisor console - recovery path]

  ws -->|SSH, key only| srv
  other -.->|denied by UFW default| srv
  console -.->|out-of-band recovery| srv
```

| Boundary | Intended control | Verification (course) | State |
|---|---|---|---|
| Server inbound | UFW default deny, SSH allowed from lab subnet only | TP04 N04-11..13, M04-04, M04-05 | Not started |
| SSH authentication | Ed25519 key, password and root login disabled after the key works | TP04 N04-08, M04-03 | Not started |
| Proxmox management | Reachable only from a trusted administrator network | ENG, Issue #1 | TBD |
| Recovery path | Hypervisor console stays available while SSH or firewall rules change | TP04 M04-06 | TBD |

Rule: a remote-access change is made only with the console path available and an existing session open.

## 4. Backup and disaster recovery strategy

```mermaid
flowchart LR
  vm[VM disks and config] -->|backup job - method TBD| store[(Independent backup storage - TBD)]
  store -->|checksum| verify{Hash matches?}
  verify -->|yes| restore[Trial restore to a separate target]
  verify -->|no| investigate[Investigate and repeat backup]
  restore --> check[Boot or content check - TP01-K18]
  files[Selected configs and data inside the server VM] -->|rsync script - TP06| store
```

Two levels, matching the course:

1. **VM level (TP01):** an independent copy of each VM (not only inside the VM's own storage), a recorded
   checksum, a documented 8-12 step recovery path (import, UEFI, disk, networks, identity) and an actual
   restore or guided walkthrough. The course examples export an OVA from VirtualBox; the Proxmox
   equivalent (backup archive, restore to a new VM ID) is **TBD** and needs instructor confirmation.
2. **File level (TP06):** a Bash script validates the backup target, takes a dry run, copies with
   `rsync`, writes a checksum manifest, and a trial restore verifies content and metadata.

A hypervisor snapshot is used only as a rollback aid before risky changes; it is never described as the
independent backup.

## 5. Unresolved decisions

| ID | Decision | Needed from | Blocks |
|---|---|---|---|
| D-01 | Is Proxmox VE/QEMU-KVM acceptable to the instructor (course examples use VirtualBox)? | Instructor | ADR-0001, Issue #1 |
| D-02 | Proxmox host: physical or nested; hardware, CPU/RAM/disk inventory | Inspection | Resource budget |
| D-03 | External network model (bridge to LAN, NAT, routed) | Inspection | TP01-K04 |
| D-04 | Isolated lab bridge name and subnet | Design after inventory | TP04 |
| D-05 | Guest hostnames, VM IDs, sizes | Design after inventory | TP01 |
| D-06 | Ubuntu LTS release and ISO filename | Current syllabus | TP01-K01 |
| D-07 | Independent backup medium and location | Inventory | TP01-K16, TP06 |
| D-08 | Equivalent of OVA export/import on Proxmox for TP01-K17/K18 | Instructor | TP01 |
| D-09 | Management exposure of the Proxmox interface | Inventory | Issue #1 |
