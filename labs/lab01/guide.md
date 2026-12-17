# Lab 1 guide – Setup, installation and baseline

Course files (local only, `docs/Lab_ICA0001/01/`): `oppijale.pdf` (short learner guide, read first),
`01-labor-ja-paigaldamine.pdf` (slides), `oppematerjal.pdf` (study text), `harjutusulesanded.pdf` (20 exercises),
`kontrollkriteeriumid.pdf` (criteria TP01-K01..K20), `kordamiskusimused.pdf` (review questions),
`01-labor-paigaldus-ja-algseis.sh` (course self-check, now `scripts/checks/01-baseline/system-baseline-check.sh`). Notes: [notes.md](notes.md). Status and criteria: [tracker](../../ICA0001-tracker.xlsx), sheet `#4 Lab 01 Baseline`.

## What this lab is for

Have a workstation and a server that start, can be identified, and can be restored, with a recorded baseline
you can re-check after a restart or on another host. Installation is "done" only when the system boots, is
identifiable and is recoverable.

## Required outcome (course, paraphrased)

- Both VMs boot; OS version, kernel, architecture, disks and network interfaces are identified.
- Workstation and server reach each other over the required network.
- OpenSSH is installed on the server (the key-based connection is lab 4).
- A separate backup or exported copy of the baseline exists; a snapshot is only a quick rollback aid.

## Steps, with the purpose of each

1. Draw the two machine roles before creating anything. *Purpose: decide roles first; the workstation starts the management connection, the server offers services.*
2. Download the Ubuntu LTS ISO and `SHA256SUMS` only from the official source; verify with `sha256sum --ignore-missing --check SHA256SUMS`. *Purpose: integrity and origin are different things; record the URL, exact file name and the result.*
3. Plan and create the VMs (CPU, RAM, disk, UEFI, two network adapters: outbound/NAT and lab network); justify RAM, disk and network choices. *Purpose: the plan makes later checks (K05, K09) comparable with reality.*
4. Install (workstation with desktop, server minimal), distinct host names, no password or fixed user/IP in the documentation. *Purpose: roles must be distinguishable.*
5. Baseline after first boot: `hostnamectl`, `lsblk -f`, `ip -br address`, `ip route`, `systemctl --failed`, `timedatectl` (plus the exact command list in `oppijale.pdf` §4). *Purpose: a recorded starting state; write one conclusion per output.*
6. `sudo apt update`, `sudo apt full-upgrade`, `sudo apt autoremove`; read the removal list before confirming. *Purpose: consistent patched baseline.*
7. Create an Ed25519 key pair as an ordinary user (700 on `~/.ssh`, 600 private key). *Purpose: preparation for lab 4; evidence is the public-key fingerprint and permissions, never the private key.*
8. Make the recovery point: clean power-off, copy/export the VM, create and check a SHA-256 of the copy, write the import/recovery steps; explain why a hypervisor snapshot is not an independent backup. *Purpose: K15–K18.*
9. Reboot both VMs and repeat the baseline. *Purpose: the lab counts only if the result survives a restart.*

## Exercises (`harjutusulesanded.pdf`)

01 host resource plan · 02 official source + checksum · 03 lab diagram and VM table · 04 workstation VM · 05 server VM ·
06 full system upgrade · 07 firmware and storage explained · 08 integration tools and time sync · 09 network interface baseline ·
10 baseline evidence trail · 11 server SSH service local check · 12 Ed25519 lab key · 13 verified clean shutdown ·
14 independent backup + hash · 15 recovery guide · 16 verified import or copy boot · 17 fault: missing virtual cable ·
18 fault: wrong boot order · 19 persistence re-check · 20 evidence set and self-assessment.

## Checks

| Script (`scripts/checks/…`) | What | Command |
|---|---|---|
| `01-baseline/system-baseline-check.sh` | Course self-check, see below | `pytest remote --target VM --lab 1 -k system-baseline` |
| `01-baseline/collect-baseline.sh` | Our evidence collector: runs the baseline commands and prints everything, no verdict on values; service/socket states are recorded even when systemd returns a nonzero state code | `pytest remote --target VM --lab 1 -k collect-baseline` |
| `common/identify-host.sh` | Which machine am I on | `pytest remote --target VM --lab common` |

`pytest remote --target VM --lab 1` runs both lab 1 scripts.

**Course self-check, by reading its source and its library** (`scripts/lib/ica0001-check-lib.sh`; see [docs/course-notes.md](../../docs/course-notes.md)): checks the OS is Ubuntu, a host name is set (and equals the
expected name for `ROLE`), root filesystem and `lsblk` readable, a non-loopback interface is UP with an address,
`~/.ssh` is 700, an Ed25519 public key file is readable (needs `SSH_PUBLIC_KEY`), `openssh-server` is installed when
`ROLE=server`, no failed units, and a boot-persistence
check that only reads the boot id and uptime (it does not compare with an earlier run, although the criteria describe such a comparison).

**It does not check** (the course says so itself): ISO origin and hash, hypervisor settings (CPU, RAM, disk, UEFI,
adapters), that two VMs with different roles exist, which adapter is NAT vs lab network, backup independence,
OVA/copy hash, import, troubleshooting, secrets in evidence. Those are manual/instructor criteria (K01–K04, K07, K09, K12,
K14, K16–K20 and parts of K05, K10, K13, K15).

## Which VM(s)

Course: both the workstation and the server. Mapping to your VMs (Linux Client, Linux Server, VyOS): TODO: verify;
see [docs/infrastructure.md](../../docs/infrastructure.md).

## Pitfalls

- Platform differences: the course examples use VirtualBox (adapters, "Powered Off", OVA). Proxmox equivalents of
  export/import are TODO: verify with the instructor (K17/K18).
- A snapshot restored inside the same storage is not an independent backup.
- Cloning changes identity: check `hostnamectl` and `/etc/machine-id` on a copy.

## Evidence to collect (examples; each needs a one-line "proves / does not prove")

ISO URL + published vs computed SHA-256; VM table; baseline outputs before and after restart with conclusions;
backup/OVA hash and a short recovery guide; one solved boot or network fault.
