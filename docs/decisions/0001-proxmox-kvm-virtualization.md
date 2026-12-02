# ADR-0001: Use Proxmox VE with QEMU/KVM instead of a desktop hypervisor

- **Status:** Proposed. Not approved by the instructor; no approval has been requested or received yet.
- **Date:** 2026-12-03
- **Related issues:** #1, #4, #5, #7

## Context

- The course needs two Ubuntu LTS VMs (workstation and server) with UEFI firmware, an outbound network,
  an isolated lab network, an independent VM backup and a restore check (TP01-K03..K05, K15..K18).
- The course criteria are written platform-neutrally ("virtualization platform"), but the lab handouts
  use VirtualBox in their examples (adapter names, "Powered Off" state, OVA export).
  No sentence requiring a specific platform was found in the materials read for this ADR; this is to be
  confirmed with the instructor.
- The project is also a portfolio piece: a hypervisor with bridges, storage and backup jobs shows more
  infrastructure skill than a desktop hypervisor.
- Proxmox host hardware, version and network are unknown until Issue #1 is done (TBD).

## Decision

Propose Proxmox VE (QEMU/KVM) as the hypervisor for both guests, with OVMF/UEFI, one external bridge and
one isolated lab bridge. The decision becomes **Accepted** only after (a) the host inventory in Issue #1
confirms it is feasible and (b) the instructor confirms that a non-VirtualBox platform is acceptable
and how TP01-K17/K18 (export/import evidence) is satisfied.

Fallback if not approved or not feasible: a desktop hypervisor as used in the course examples, with the
same architecture (two VMs, two networks, independent backup).

## Alternatives

| Option | Pros | Cons | Why not chosen (yet) |
|---|---|---|---|
| VirtualBox (course example) | Matches handouts exactly; simplest for the instructor to check | Type-2 hypervisor on a desktop OS; less representative of server infrastructure | Kept as fallback |
| VMware Workstation | Familiar desktop tool, good UI | Proprietary desktop product; not what the course shows | No advantage over the example platform |
| Hyper-V | Native on Windows | Windows-only; conflicts with other desktop hypervisors on the same host | Platform-specific |
| libvirt/virt-manager (QEMU/KVM) on Linux | Same KVM engine, no extra OS | Needs a dedicated Linux host; less storage/backup tooling out of the box | Proxmox adds bridges, storage and backup management |
| Bare QEMU | Minimal, educational | Manual device, network and backup handling; high effort | Too much plumbing for the schedule |

## Consequences

- Positive: KVM acceleration; UEFI via OVMF; explicit bridge and storage model; built-in VM backup and
  restore; web console as a recovery path.
- Negative / risks: a dedicated or at least isolated host is needed; the management interface is an
  additional attack surface and must not be exposed unnecessarily; if the host is itself virtual,
  nested virtualization is required and may be slow; the course's OVA-based wording does not map
  one-to-one to Proxmox backups (TBD D-08); more setup time against a fixed deadline (11 December 2026).
- Follow-up: complete Issue #1 inventory; ask the instructor about platform and TP01-K17/K18; update this
  ADR's status; do not modify the host before that (see AGENTS.md).

## References

- Proxmox VE documentation: <https://pve.proxmox.com/pve-docs/>
- Course materials (local, not committed): `01/01-labor-ja-paigaldamine.pdf`, `01/kontrollkriteeriumid.pdf`,
  `04/oppematerjal.pdf`
- [docs/architecture.md](../architecture.md), [docs/requirements.md](../requirements.md)
- GitHub Issue #1
