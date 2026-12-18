# Lab 1 – Setup, installation and baseline

> Guide: [guide.md](guide.md) · Evidence: [evidence/](evidence/)
> Dates in this note: the first setup was done in December 2026; the checks marked "2026-12-18" were re-run that day.

## Goal (Eesmärk)

Build two Ubuntu 26.04.1 LTS machines (a workstation and a server) on the Proxmox VE host, check the installation images,
record the baseline of both machines and confirm that the baseline survives a restart.
The course example is VirtualBox. My instructor allowed Proxmox instead, so some details differ from the example.

## Environment

- Hypervisor: Proxmox VE 9.2.0 (PVE Manager 9.2.21), Debian Trixie.
- Host: Intel Core i9-10900K, 32 GB RAM, 240 GB SSD for Proxmox. A 1 TB NVMe is left for Windows and is not used by Proxmox.
- Remote access: Tailscale on the Proxmox host, advertising the lab subnet 10.10.0.0/24 as a route.

## VM(s)

| VM | Role | OS | Resources | Hostname | Notes |
|---|---|---|---|---|---|
| 100 | Router | VyOS 2026.10.01 rolling | 2 vCPU, 2 GiB, 8 GiB disk | – | eth0 on `vmbr0` (outside), eth1 on `vmbr1` (lab, 10.10.0.1/24) |
| 101 | Server | Ubuntu 26.04.1 LTS | 4 vCPU, 4 GiB, 24 GiB disk, UEFI (OVMF) | `ubuntu-server` | one NIC `ens18` on `vmbr1` |
| 102 | Workstation | Ubuntu 26.04.1 LTS (desktop) | 4 vCPU, 8 GiB, 40 GiB disk, UEFI (OVMF) | `ubuntu-client` | one NIC `ens18` on `vmbr1` |

The course example gives each Ubuntu VM a NAT adapter and a lab adapter. I use one adapter per Ubuntu VM on the isolated
bridge `vmbr1`. VyOS connects `vmbr1` to the outside bridge `vmbr0`, so the lab machines reach the outside through VyOS.
The instructor approved this layout.

```mermaid
flowchart LR
    MAC[MacBook] -->|Tailscale route 10.10.0.0/24| PVE[Proxmox host]
    PVE -->|static route via VyOS WAN| VYOS[VyOS 10.10.0.1]
    VYOS -->|vmbr1| SRV[ubuntu-server 10.10.0.9]
    VYOS -->|vmbr1| CLI[ubuntu-client 10.10.0.10]
```

## Configuration and actions (Teostatud seadistused ja muudatused)

### 1. Installation images

I downloaded the Ubuntu 26.04 desktop and server images from the official release page together with `SHA256SUMS`.
On the Proxmox host I computed the hashes of the images in storage:

```bash
sha256sum /var/lib/vz/template/iso/ubuntu-26.04.1-desktop-amd64.iso \
          /var/lib/vz/template/iso/ubuntu-26.04.1-live-server-amd64.iso
```

Both match the published values:

```text
601e30fbf5d97759367c632e2c33630665039b7e2158fd068403da3ccf1bda1f  ubuntu-26.04.1-desktop-amd64.iso
cc8a95cde20f6ced61a322420de00f10cc3c90ced545daa46cb9c1a117f1d927  ubuntu-26.04.1-live-server-amd64.iso
```

I also checked the `SHA256SUMS` signature on 2026-12-18. `gpg` was not installed on the Mac until that day, so I installed
`gnupg` with Homebrew, imported the Ubuntu CD Image signing key (ID `843938DF228D22F7B3742BC0D94AA3F0EFE21092`) and ran
`gpg --verify`. Result: `Good signature`. The warning that the key is not certified by a trusted signature is expected:
I did not add the key to a trust list. Output: [evidence/01-gpg-verify-SHA256SUMS.txt](evidence/01-gpg-verify-SHA256SUMS.txt).

### 2. Proxmox installation

I wrote `proxmox-ve_9.2-1.iso` to a USB stick with Ventoy and installed Proxmox VE from it to the 240 GB Kingston SSD.
The Windows NVMe was not touched and is not configured as Proxmox storage.

The APT sources for the enterprise repositories of Proxmox and Ceph were disabled, and the `pve-no-subscription`
repository was configured for Trixie. I did not re-check the final file state in this session.

### 3. Bridges

`vmbr0` is the LAN bridge with the physical NIC. For the lab network I added a bridge without a physical port:

```text
auto vmbr1
iface vmbr1 inet manual
    bridge-ports none
    bridge-stp off
    bridge-fd 0
```

I did not re-check autostart or VLAN settings in this session.

### 4. Remote access with Tailscale

I installed Tailscale on the Proxmox host, enabled `tailscaled` and signed the host in with `--accept-dns=false`,
so the host's DNS was not changed. I advertised the lab subnet:

```bash
echo 'net.ipv4.ip_forward = 1' > /etc/sysctl.d/99-tailscale.conf
sysctl -p /etc/sysctl.d/99-tailscale.conf
tailscale set --advertise-routes=10.10.0.0/24
```

The route was approved in the Tailscale admin console. I did not keep the approval record.

Check on 2026-12-18: on the Mac, `route -n get 10.10.0.9` goes through the VPN interface, and pings to
`10.10.0.1` and `10.10.0.9` returned 0% packet loss. The VPN had to be switched on first.

### 5. Route from Proxmox to the lab network

Proxmox had no route to 10.10.0.0/24 at first. The home router gives VyOS's WAN address by DHCP, so I reserved that
address in the DHCP server, which keeps the next hop stable. Then I added the route on Proxmox:

```bash
ip route add 10.10.0.0/24 via <VYOS_WAN_IP>
```

The route is written into `/etc/network/interfaces` on `vmbr0` (`post-up ip route replace`). On 2026-12-18 I found that the saved next hop was an old address that does not answer, and corrected it to the VyOS WAN address (evidence: [04-proxmox-route-fix-2026-12-18.txt](../lab04/evidence/04-proxmox-route-fix-2026-12-18.txt)). It has not been tested across a Proxmox host restart (see Open items).

### 6. Addresses of the Ubuntu VMs

At the end of Lab 1 the server got `10.10.0.11` by DHCP after a restart. In Lab 4 I made both guests static
(`10.10.0.9` for the server, `10.10.0.10` for the workstation). On 2026-12-18 both show `ens18` UP with those addresses
and `default via 10.10.0.1 proto static`.

### 7. Package updates

On both guests I refreshed the package index and ran `apt full-upgrade` and `apt autoremove`.
Server: 159 upgrades and 8 new packages, 5 unused packages removed, kernel `7.0.0-48-generic`, then a reboot.
Workstation: 5 security updates installed.

On 2026-12-18 `apt list --upgradable` showed 10 packages on the server and 50 on the workstation. I ran
`apt-get update`, `apt-get full-upgrade` (with `--force-confdef --force-confold`, so no configuration prompt) and
`apt-get autoremove` on both. Server: 14 packages upgraded, 0 removed. Workstation: 54 upgraded, 0 removed. Afterwards
`apt list --upgradable` shows 0 on both, `dpkg --audit` is clean, and no reboot-required flag is set. Both run kernel
`7.0.0-48-generic`. Output: [evidence/01-upgrade-server-2026-12-18.txt](evidence/01-upgrade-server-2026-12-18.txt),
[evidence/01-upgrade-client-2026-12-18.txt](evidence/01-upgrade-client-2026-12-18.txt).

### 8. SSH keys

The criteria ask for an Ed25519 key. I first used RSA, because the instructor approved it verbally. On 2026-12-18 I
switched the workstation to Ed25519 anyway: `id_ed25519_ica0001`.
The new key was added to the server's `authorized_keys`, login with it was tested, then the RSA key was removed from the
server and its key pair moved out of `~/.ssh`. The RSA key is refused now.

- Workstation → server: an Ed25519 key pair on the workstation. Its public part is in the server account's `authorized_keys`.
  Key login works (checked 2026-12-18); the RSA key is no longer accepted.
- Server → workstation: an RSA key pair, used only for the reverse direction. The criteria do not cover it. Key login works (checked 2026-12-18).
- Permissions: `~/.ssh` is 700 on both, the private keys and `authorized_keys` are 600.

The server also has an Ed25519 key for the Proxmox host. That key is not the lab key.

### 9. Restart (K15)

On 2026-12-18 I restarted both guests with `systemctl reboot`, one after the other. The server came back at 03:26 UTC,
the workstation at about 05:26 local time. After each restart: static `ens18` address, default route via `10.10.0.1`,
`ssh` active, 0 failed units, kernel `7.0.0-48-generic`. The baseline checks were run again after both restarts:
server PASS 15 / WARN 0 / FAIL 0, workstation PASS 14 / WARN 0 / FAIL 0. Evidence: `01-pytest-after-reboot-*.txt`.

### 10. Backup (K16–K18)

I made an independent copy of the server (VM 101) on 2026-12-18:

- `vzdump 101 --mode snapshot --compress zstd --storage local` on the Proxmox host. The VM kept running. Archive:
  3.0 GB, stored under `/var/lib/vz/dump/` on the host.
- The archive was copied to my MacBook, outside the repository, because a copy on the same host is not independent.
  SHA-256 is the same on both sides: `57fa54fa…d4d8`. Evidence: `01-backup-vzdump-101-2026-12-18.txt`.
- Restore test: I restored the archive as a separate VM (VMID 901) with a new MAC address and the network link
  disconnected, so it could not take over the lab address. It started, and the console showed the Ubuntu login prompt
  (`ubuntu-server login:`). Evidence: `01-restore-test-901-login-screen.png`. I destroyed VM 901 afterwards.
  VMs 100, 101 and 102 were not changed by the test.

The restore test shows that the archive boots to a login prompt. It does not prove a login inside the restored
system, because its network was disconnected. The workstation (VM 102) has no backup; I decided that it is not needed for this course.

## Checks and results (Kontrollimine)

| # | Check | Command or source | Result (date) | Criterion |
|---|---|---|---|---|
| 1 | ISO SHA-256 | `sha256sum` on Proxmox storage | Both match the published values (recorded in this session) | K02 (partly) |
| 2 | ISO signature | `gpg --verify SHA256SUMS.gpg SHA256SUMS` | Good signature from the Ubuntu CD Image key (2026-12-18) | K02 |
| 3 | UEFI on both VMs | `test -d /sys/firmware/efi` | Yes on both (2026-12-18) | K05 |
| 4 | OS and hostname | `hostnamectl`, `/etc/os-release` | `ubuntu-server` and `ubuntu-client`, Ubuntu 26.04.1 LTS, kernel 7.0.0-48-generic (2026-12-18) | K06 |
| 5 | Disks and root FS | `findmnt /`, `lsblk` | Server: EFI 1 GiB, `/boot` 2 GiB, LVM root ext4 10.5 GiB. Workstation: EFI 1 GiB, root ext4 38.9 GiB on `/dev/sda2` (2026-12-18) | K07 |
| 6 | Interfaces and routes | `ip -br address`, `ip route` | `ens18` UP, `10.10.0.9/24` and `10.10.0.10/24`, default via `10.10.0.1` (2026-12-18) | K08, K09 |
| 7 | Failed units | `systemctl --failed` | 0 on both (2026-12-18) | K11 |
| 8 | Package integrity | `dpkg --audit` | Clean on both, before and after the upgrade (2026-12-18) | K10 |
| 9 | Pending updates | `apt list --upgradable` | Before: server 10, workstation 50. After full-upgrade and autoremove: 0 on both (2026-12-18) | K10 |
| 10 | OpenSSH server | `dpkg-query`, `apt-cache policy`, `systemctl`, `ss -lnt` | `1:10.2p1-2ubuntu3.8` installed and candidate from `resolute-updates`; sshd active, listens on TCP 22 (2026-12-18) | K12 |
| 11 | Key files | `ssh-keygen -lf`, `stat` | Ed25519 workstation key accepted by server, old RSA key refused; modes 700 and 600 (2026-12-18) | K13 (Ed25519, checked 2026-12-18) |
| 12 | Course script, original file from the archive | `ssh HOST 'bash -s' < 01-labor-paigaldus-ja-algseis.sh` | Server: stops at line 71, `EVIDENCE_ROOT: unbound variable` (2026-12-18). Workstation: same, plus FAIL "key is not Ed25519" | K14 |
| 13 | Course script, repo copy (adapted), via pytest | `pytest remote --target server --lab 1` | Server PASS 15 / WARN 0 / FAIL 0 (2026-12-18) | K14 |
| 14 | Course script, repo copy (adapted), via pytest | `pytest remote --target client --lab 1` | Workstation PASS 14 / WARN 0 / FAIL 0 (2026-12-18) | K14 |
| 15 | Restart persistence | `systemctl reboot` on both VMs, then the baseline checks | Both back after the restart; static addresses, routes, ssh active, 0 failed units; PASS 15 / 0 / 0 and PASS 14 / 0 / 0 (2026-12-18) | K15 |
| 17 | Independent backup | `vzdump 101 --mode snapshot` on the host, archive copied to the MacBook | 3.0 GB; SHA-256 equal on host and MacBook (2026-12-18) | K16 |
| 18 | Restore test | `qmrestore` of the archive as VMID 901, NIC disconnected, start | Running; console shows the login prompt; VM 901 destroyed afterwards (2026-12-18) | K17, K18 (partly; workstation not backed up) |
| 16 | Upgrade run | `apt-get update`, `full-upgrade`, `autoremove` on both VMs | Server 14 upgraded, workstation 54 upgraded; autoremove 0; no reboot-required flag; kernel 7.0.0-48-generic (2026-12-18) | K10 |

Adaptations to the course script (repo copy). Each one is a deviation from the original and is recorded here:

- The `EVIDENCE_ROOT` block is removed. The original stops with `unbound variable` under `set -u` when that variable is empty.
- The key check accepts `ssh-rsa` as well as Ed25519. It is no longer needed after the switch to Ed25519, and I left it in place.
- The workstation settings use `ROLE=workstation`, which the script expects.

## Evidence

Files are in [evidence/](evidence/). Personal identifiers and key fingerprints are replaced with placeholders.

| File | What it proves | What it does not prove |
|---|---|---|
| `01-server-readonly-2026-12-18.txt`, `01-client-readonly-2026-12-18.txt` | Identity, firmware, disks, addresses, routes, failed units, package state and OpenSSH versions of both VMs | Package state is not clean (10 and 50 pending updates); it is a snapshot, not a restart test |
| `01-course-script-original-run-server.txt`, `…-client.txt` | Original course script stops on `EVIDENCE_ROOT` and rejects RSA on the workstation | That the adapted copy is equal to the original |
| `01-pytest-server-PASS15.txt`, `01-pytest-client-PASS14.txt` | Adapted course checks pass on both VMs, re-run after the upgrade (2026-12-18) | Criteria the script does not test (K01, K16–K18, K19, K20) |
| `01-gpg-verify-SHA256SUMS.txt` | The published checksum file is signed by the Ubuntu CD Image key (Good signature) | That the key is the one the instructor expects, beyond the published fingerprint |
| `01-upgrade-server-2026-12-18.txt`, `01-upgrade-client-2026-12-18.txt` | Pending updates before and after, package counts, `dpkg --audit`, reboot-required flag, running kernel | Behaviour after a Proxmox host restart |
| `01-pytest-after-reboot-server.txt`, `01-pytest-after-reboot-client.txt` | Baseline checks pass after the restart of both VMs | Host-level behaviour |
| `01-backup-vzdump-101-2026-12-18.txt` | Archive created by vzdump, both SHA-256 values equal | That the archive restores the full system |
| `01-restore-test-901-2026-12-18.txt`, `01-restore-test-901-login-screen.png` | Archive boots to the Ubuntu login prompt as VM 901 | Login inside the restored system (network disconnected) |

## Problems and fixes

| Symptom | Check | Cause | Fix | Re-check |
|---|---|---|---|---|
| SSH to the lab VMs timed out | `route -n get 10.10.0.9` on the Mac | VPN was off, so the lab route was missing | Turned the VPN on | Ping to `10.10.0.1` and `10.10.0.9`, 0% loss |
| Proxmox could not reach the VMs | `ip route show`, `ping` from Proxmox | No route to 10.10.0.0/24 | DHCP reservation for VyOS WAN, route via it on Proxmox | Ping from Proxmox, 0% loss (recorded earlier, not repeated) |
| Server address changed after restart | `ip -br address` | DHCP gave `.11` instead of `.9` | Static address in Lab 4 | `ens18` on `10.10.0.9/24` (2026-12-18) |
| Original course script stopped | Run output | `EVIDENCE_ROOT` not set and `set -u` | Adapted copy removes the block. Not tested: set `EVIDENCE_ROOT=` empty in the run environment | Repo copy PASS (2026-12-18) |
| Workstation key rejected by the course check | Run output | Check requires Ed25519 | Switched the workstation key to Ed25519 | Client PASS 14 with the Ed25519 key (2026-12-18) |
| Workstation role unknown | WARN in run output | `ROLE=client` in the settings file | `ROLE=workstation` in the local settings | Client WARN 0 (2026-12-18) |

## What I learned

- A working route is not the same as a working name. The lab needed a short name resolved by VyOS DNS (see Lab 4).
- `set -u` makes a script stop on an unset variable. A check that passes can hide a missing setting, so I read the original output too.
- A firmware check (`/sys/firmware/efi`) and a `findmnt /` check show different layers: firmware and file system.

## Open items

Done since the earlier version: updates (K10), GPG check (K02), restart of both VMs (K15), independent backup and restore
test for the server (K16–K18, partly), and the Proxmox route check after a host restart. Autostart was set on the Proxmox
VMs (VyOS first); the workstation VM did not start at boot and needed a manual start, which I did not investigate.

1. **Backup of the workstation (VM 102): not done, decided not needed.** The server is backed up; the workstation is not.
2. **Proxmox route after a host restart: verified (2026-12-18).** I restarted the Proxmox host. The route came back from the
   `post-up` line in `/etc/network/interfaces`, and the lab checks passed afterwards. Evidence: `01-proxmox-host-reboot-2026-12-18.txt`.
3. **Single-adapter layout (K04, K09):** accepted as a documented deviation. Each VM has one adapter on the lab bridge, and VyOS is the only gateway instead of a second NAT adapter. The instructor approved this verbally; there is no written record.

## Conclusion (Järeldus)

Both VMs run Ubuntu 26.04.1 LTS with UEFI, correct hostnames and a working lab network through VyOS. The installation
images match the published SHA-256 values, and the checksum file has a good GPG signature. Both VMs are fully updated and
have been restarted; the baseline checks pass after the restarts. The workstation uses an Ed25519 key (K13). The server has
an independent backup whose SHA-256 matches on the MacBook, and a test copy of it boots to the login prompt. The Proxmox
route survives a host restart. Still open: a backup of the workstation (not needed for this course by my decision) and the
documented deviation: the single-adapter layout with VyOS as the gateway (verbal approval only).
