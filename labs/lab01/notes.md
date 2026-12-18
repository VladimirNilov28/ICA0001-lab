# Lab 1 – Setup, installation and baseline

<!-- working:start -->
> Course work package 01 · Guide: [guide.md](guide.md)
> Status, criteria and next steps for this lab live in the tracker: [ICA0001-tracker.xlsx](../../ICA0001-tracker.xlsx), sheet `#4 Lab 01 Baseline`.
<!-- working:end -->

## Goal (Eesmärk)

Build and document an Ubuntu workstation and server lab on the existing Proxmox VE host, with permission to use Proxmox
instead of the course's VirtualBox example. The Proxmox host, VyOS router, and Tailscale access were prepared before the
formal Lab 1 evidence was collected. This lab records the VM setup and baseline; the earlier infrastructure history is
summarized in [docs/infrastructure-history.md](../../docs/infrastructure-history.md).

**Hardware and environment:**

- CPU: Intel Core i9-10900K
- GPU: NVIDIA GeForce RTX 3070 8 GB
- RAM: 32 GB
- SSD: 256 GB
- Hypervisor: Proxmox VE
- VPN / Remote Access: Tailscale

```mermaid
flowchart TB
    Internet((Internet))
    Tailscale["Tailscale VPN"]

    subgraph HOST["Home PC — Physical Machine"]
        Proxmox["Proxmox VE"]

        subgraph VMS["Virtual Machines"]
            VyOS["VyOS — Virtual Router"]
            UbuntuServer["Ubuntu Server"]
            UbuntuClient["Ubuntu Client — Workstation"]
        end

        Proxmox --> VyOS
        Proxmox --> UbuntuServer
        Proxmox --> UbuntuClient
    end

    Internet --- Tailscale
    Tailscale --- Proxmox
    MacBook["MacBook"] --- Tailscale

    subgraph LAB["Internal lab network — vmbr1 · 10.10.0.0/24"]
        VyOS --- UbuntuServer
        VyOS --- UbuntuClient
    end

    Tailscale -.->|advertised subnet route| LAB
```

## VM(s)

For this lab, I will use the following virtual machines:

| VM | Role in this lab | OS / version | Notes |
|---|---|---|---|
| VyOS | Router | 2026.10.01-0035-rolling-generic-amd64 | Proxmox VM 100; `eth0` WAN, `eth1` lab side |
| Ubuntu Server | Server | Ubuntu 26.04.1 LTS | Proxmox VM 101; hostname `ubuntu-server`; end-of-Lab 1 address was `10.10.0.11` after DHCP changed it on reboot; later made static as recorded in Lab 4 |
| Ubuntu Client | Workstation | Ubuntu 26.04.1 LTS observed on first boot | Proxmox VM 102; hostname is now `ubuntu-client`; Linux login account remains separate from the hostname |

The course example gives each Ubuntu VM a NAT adapter and an isolated lab adapter. My instructor
approved the Proxmox layout instead: each Ubuntu guest has one adapter on isolated `vmbr1`, while VyOS
connects `vmbr1` to the outside network through `vmbr0`. The actual addresses and routes are recorded
below; I do not need to add a second adapter to each Ubuntu VM just to imitate the VirtualBox example.

## Configuration and actions (Teostatud seadistused ja muudatused)

First, I downloaded the ISO images together with their SHA-256 checksum files and GPG signatures. I then proceeded with their verification.

I used macOS to perform these operations. Commands may differ slightly on other operating systems.

### Installing verification utilities

I installed the latest available GnuPG package using Homebrew:

```bash
brew install gnupg
```

I also installed GNU Coreutils to obtain additional checksum utilities:

```bash
brew install coreutils
```

### Verifying the checksum file signature

I used this command to verify the checksum-list signature:

```bash
gpg --keyid-format long --verify SHA256SUMS.gpg SHA256SUMS
```

I did not retain the actual GPG output, so I do not reproduce a sample signature result here. The ISO
integrity checks below are verified separately by comparing each stored image's computed SHA-256 with
the published value.

### Verifying the ISO image

The images are listed on the [official Ubuntu 26.04 release page](https://releases.ubuntu.com/26.04/) and match the published [SHA256SUMS](https://releases.ubuntu.com/26.04/SHA256SUMS). The images attached to the
VMs are `ubuntu-26.04.1-desktop-amd64.iso` and `ubuntu-26.04.1-live-server-amd64.iso`; the `.torrent`
sidecar files are not the VM images.

The published SHA-256 values in `SHA256SUMS` are:

| ISO image | Published SHA-256 |
|---|---|
| `ubuntu-26.04.1-desktop-amd64.iso` | `601e30fbf5d97759367c632e2c33630665039b7e2158fd068403da3ccf1bda1f` |
| `ubuntu-26.04.1-live-server-amd64.iso` | `cc8a95cde20f6ced61a322420de00f10cc3c90ced545daa46cb9c1a117f1d927` |

I had previously checked the Desktop ISO against `SHA256SUMS` and got `OK`. To finish the check on the
actual files stored in Proxmox, I ran:

```bash
sha256sum /var/lib/vz/template/iso/ubuntu-26.04.1-desktop-amd64.iso \
          /var/lib/vz/template/iso/ubuntu-26.04.1-live-server-amd64.iso
```

The computed values matched the official published values for both files:

```text
601e30fbf5d97759367c632e2c33630665039b7e2158fd068403da3ccf1bda1f  ubuntu-26.04.1-desktop-amd64.iso
cc8a95cde20f6ced61a322420de00f10cc3c90ced545daa46cb9c1a117f1d927  ubuntu-26.04.1-live-server-amd64.iso
```


### Boot flash with Proxmox VE

As the next stage is deside to make boot flash with Proxmox VE

I downloaded `proxmox-ve_9.2-1.iso` and prepared boot flash (i used my SandDisk Extreme Pro flash) using Ventoy and then i had copied ISO on the flash

### Installing Proxmox VE

I chose my boot flash in bios

Steps:

1. F8 Boot menu
2. UEFI: SanDisk Extreme PRO
3. Normal Mode
4. Install Proxmox VE (Graphical)

I managed my drives:

| Drive | Action |
| --- | --- |
| Kingston SA400S37 240 GB | Used for Proxmox VE |
| WD_BLACK SN850X 1 TB | Left for Windows |
| SanDisk 128 | Installing drive |

After installation:

- User: `root`
- Realm: `Linux PAM standard authentication`
- Web UI: Proxmox management interface (address omitted from the repository)

### APT repositories

When I checked the Proxmox APT configuration, I found the Enterprise source files
`/etc/apt/sources.list.d/pve-enterprise.sources` and `/etc/apt/sources.list.d/ceph.sources`.
I disabled the Proxmox and Ceph Enterprise sources and configured the Proxmox `pve-no-subscription`
source for Trixie. The Debian `trixie`, `trixie-updates` and `trixie-security` sources were also present.
The recovered history records `apt update` completing with `181 packages can be upgraded`. An earlier
note mentioned moving the PVE source file to a `.disabled` name, but the final source-file state was not
saved, so I cannot confirm whether that was the method used or whether the files remained in place but
disabled

## First checks after installation

After installing Proxmox, I checked the host version, storage, disks and interfaces:

```bash
pveversion -v
pvesm status
lsblk -o NAME,SIZE,FSTYPE,MOUNTPOINTS,MODEL
ip -br addr
```

I recorded Proxmox VE 9.2.0, PVE Manager 9.2.21 and Debian Trixie. The host hardware I recorded was an
Intel Core i9-10900K with 32 GB RAM. I have not included the raw command output here, so these values
are my notes from that check rather than a complete evidence record.

The recovered storage summary lists `local` at approximately 64 GB and about 130 GB free in `local-lvm`.
The Windows NVMe was not mounted or added as Proxmox storage. These are historical approximate values;
the exact capacity and current free space still need a fresh inventory.

### Host network and `vmbr0`

I checked the host interfaces with `ip -br addr` and identified `vmbr0` as the LAN bridge, with the
physical interface `nic0` attached to it. The host address is assigned to the bridge rather than directly
to the physical NIC. I have left the address out of this note because it is a Proxmox management address.

### Internal bridge `vmbr1`

I first checked whether `vmbr1` existed:

```bash
ip link show vmbr1
```

It returned `Device "vmbr1" does not exist`, so I added a bridge without a physical port for the lab
network:

```text
auto vmbr1
iface vmbr1 inet manual
    bridge-ports none
    bridge-stp off
    bridge-fd 0
```

I applied the network change in the Proxmox interface. I have not attached a saved post-change interface
listing or configuration file here. The recovered history also says autostart and VLAN-aware mode were
enabled. I still need a current configuration capture to confirm those settings persist.

### Remote access with Tailscale

I installed Tailscale on the Proxmox host so I could reach its management interface remotely. From the
host's root shell, I used the official installer, enabled and started the daemon, then authenticated the
host:

```bash
curl -fsSL https://tailscale.com/install.sh | sh
systemctl enable --now tailscaled
tailscale up --accept-dns=false
```

`tailscale up --accept-dns=false` completed the device sign-in flow without changing the Proxmox host's
DNS configuration. I checked that `tailscaled` was enabled and active, and confirmed that I could connect
from my MacBook to the Proxmox host over the tailnet using SSH and open the Proxmox Web UI. I repeated
the Web UI check over mobile internet. This avoided forwarding Proxmox management ports through the home
router. Host and client addresses, device names, and the sign-in URL are intentionally omitted from the
repository. The checks I used included:

```bash
systemctl is-enabled tailscaled
systemctl is-active tailscaled
tailscale status
tailscale ip -4
```

The first two commands report service startup and runtime state. `tailscale status` is useful for local
troubleshooting, but its output can contain private device names and tailnet addresses, so I will not save
the raw output here. I used `tailscale ip -4` only to inspect the host's tailnet address locally; I have
not copied that address into this report. I also configured the Proxmox host as a subnet router for the
lab network. I enabled IPv4 forwarding and advertised the route:

```bash
echo 'net.ipv4.ip_forward = 1' > /etc/sysctl.d/99-tailscale.conf
sysctl -p /etc/sysctl.d/99-tailscale.conf
tailscale set --advertise-routes=10.10.0.0/24
```

The route needed approval in the Tailscale admin console. From the MacBook, I tested the subnet route with:

```bash
ping 10.10.0.9
```

The recovered result was successful, confirming that subnet routing worked at that time. At the end of
Lab 1, after the Server reboot caused DHCP to change its address, `ping -c 4 10.10.0.11` from the
MacBook also returned 4/4 replies with no packet loss, confirming that the subnet route still worked.
The approval record was not saved. This confirms a network path to the guest, not SSH authentication
to the guest; I document SSH access separately. Tailscale Serve was considered but not used for this access path:

```bash
tailscale serve --bg https+insecure://localhost:8006
```

See the [official Tailscale Linux installation guide](https://tailscale.com/docs/install/linux).

### Network layout and route checks

The teacher approved using Proxmox instead of the VirtualBox example. The network layout below shows
what I actually configured. The Ubuntu guests each have one adapter on the isolated `vmbr1`; VyOS has
`eth0` on the outside bridge `vmbr0` and `eth1` on the lab bridge `vmbr1`. VyOS provides the gateway
between the lab subnet and the outside network. This is how my setup provides the course's outbound
and isolated networks without adding a separate NAT adapter to each Ubuntu VM.

```mermaid
flowchart LR
    MacBook[MacBook] -->|Tailscale subnet route 10.10.0.0/24| PVE[Proxmox host<br/>vmbr0: <PROXMOX_LAN_IP>]
    PVE -->|static route 10.10.0.0/24 via <VYOS_WAN_IP>| VYOSWAN[VyOS eth0 WAN<br/><VYOS_WAN_IP>]
    VYOSWAN --> VYOSLAN[VyOS eth1 LAN<br/>10.10.0.1/24]
    VYOSLAN -->|vmbr1| SERVER[Ubuntu Server<br/>ens18: 10.10.0.11/24 at end of Lab 1; later set static in Lab 4]
    VYOSLAN -->|vmbr1| CLIENT[Ubuntu Client<br/>ens18: 10.10.0.10/24]
    ROUTER[Home router<br/><HOME_ROUTER_IP>] ---|vmbr0 outside network| PVE
    ROUTER --- VYOSWAN
```

The Proxmox host initially had no route to `10.10.0.0/24`, so it could not ping the lab VMs. I reserved
VyOS's WAN address `<VYOS_WAN_IP>` in the MikroTik DHCP server so the route would keep the same next
hop, then added the route on Proxmox. The output I supplied was:

```text
root@proxmox:~# ip route show
default via <HOME_ROUTER_IP> dev vmbr0 proto kernel onlink
10.10.0.0/24 via <VYOS_WAN_IP> dev vmbr0
<HOME_LAN_CIDR> dev vmbr0 proto kernel scope link src <PROXMOX_LAN_IP>
```

I then checked reachability from Proxmox:

```text
root@proxmox:~# ping -c 4 10.10.0.1
PING 10.10.0.1 (10.10.0.1) 56(84) bytes of data.
64 bytes from 10.10.0.1: icmp_seq=1 ttl=64 time=0.089 ms
64 bytes from 10.10.0.1: icmp_seq=2 ttl=64 time=0.041 ms
64 bytes from 10.10.0.1: icmp_seq=3 ttl=64 time=0.037 ms
64 bytes from 10.10.0.1: icmp_seq=4 ttl=64 time=0.043 ms

--- 10.10.0.1 ping statistics ---
4 packets transmitted, 4 received, 0% packet loss, time 3082ms
rtt min/avg/max/mdev = 0.037/0.052/0.089/0.021 ms

root@proxmox:~# ping -c 4 10.10.0.9
PING 10.10.0.9 (10.10.0.9) 56(84) bytes of data.
64 bytes from 10.10.0.9: icmp_seq=1 ttl=63 time=0.153 ms
64 bytes from 10.10.0.9: icmp_seq=2 ttl=63 time=0.104 ms
64 bytes from 10.10.0.9: icmp_seq=3 ttl=63 time=0.087 ms
64 bytes from 10.10.0.9: icmp_seq=4 ttl=63 time=0.082 ms

--- 10.10.0.9 ping statistics ---
4 packets transmitted, 4 received, 0% packet loss, time 3105ms
rtt min/avg/max/mdev = 0.082/0.106/0.153/0.028 ms
```

I later confirmed that the Client was reachable as well; its baseline output showed `ens18` at
`10.10.0.10/24` with the default route via VyOS at `10.10.0.1`. The supplied Proxmox ping capture
contains the VyOS and Server results only, using the Server's then-current `.9` address. After the
Server reboot assigned `.11`, Proxmox, the Client, and the MacBook each returned 4/4 replies to `.11`
with no packet loss. This documents the actual roles: `vmbr0` is the outside network,
`vmbr1` is the isolated lab network, `eth0`/`eth1` are VyOS WAN/LAN, and `ens18` on each Ubuntu guest is
on the lab subnet. It is the Proxmox static route via VyOS—not a second Ubuntu adapter—that lets the
Proxmox host reach the lab subnet.

The owner reports that all machines were restarted and the lab was working afterward. After updating
the Server, I restarted it to load the new kernel and reran the Lab 1 checks. That reboot changed the
Server's DHCP address from `10.10.0.9` to `10.10.0.11`; the subnet route through VyOS still covers it.
I updated the MacBook's local `ica-server` alias to the new address while retaining verification against
the already accepted host key.

### Latest read-only verification through SSH

I used the MacBook SSH aliases `ica-server` and `ica-client` to recheck the guests after the reported
restart. These commands only read system state:

```bash
hostnamectl --static
cat /etc/os-release
uname -r
findmnt -no SOURCE,FSTYPE,TARGET /
lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS
ip -br address
ip route
test -d /sys/firmware/efi
systemctl --failed --no-pager
dpkg --audit
apt list --upgradable
```

| Check | Ubuntu Server | Ubuntu Client |
|---|---|---|
| Hostname and OS | `ubuntu-server`, Ubuntu 26.04.1 LTS, kernel `7.0.0-48-generic` | `ubuntu-client`, Ubuntu 26.04.1 LTS, kernel `7.0.0-48-generic` |
| Root disk and filesystem | 24 GiB disk; `/boot/efi` on 1 GiB vfat; `/boot` on 2 GiB ext4; root on 10.5 GiB LVM ext4 | 40 GiB disk; 1 GiB vfat EFI partition; root on 38.9 GiB ext4 `/dev/sda2` |
| Lab network | `ens18` UP at `10.10.0.11/24`; default route via `10.10.0.1` | `ens18` UP at `10.10.0.10/24`; default route via `10.10.0.1` |
| Firmware and failed units | UEFI; zero failed units | UEFI; zero failed units |
| `dpkg --audit` | No output (clean) | No output (clean) |
| Upgradable package count after refresh and full upgrade | 0; `dpkg --audit` clean | 0; `dpkg --audit` clean |

The first Server package count came from a stale index. After refreshing it, `apt full-upgrade` reported
159 upgrades and 8 new packages, with none removed; `apt autoremove` removed 5 unused dependencies.
The Client had 5 security updates after its own `apt update`; `apt full-upgrade` installed all 5, and
`apt autoremove` had nothing to remove. Both guests now report zero upgradable packages and an empty
`dpkg --audit`.

The Client account is non-root (UID 1000). Its `.ssh` directory mode is 700, the private-key file mode
reported is 600, and `authorized_keys` mode is 600 with an RSA key. The instructor approved RSA. The
fingerprint is `SHA256:6eDyyhvG1bMVpoPvLPHQmHrnq8tAlNZh9q2nO9LxFYU`; no key contents are included.

### Updates, SSH key, and restart

I refreshed package indexes and ran `apt full-upgrade`, `apt autoremove`, and `dpkg --audit` on both
guests. The Server installed 159 upgrades and 8 new packages, then removed 5 unused dependencies; the
Client installed 5 security updates and had nothing to autoremove. Both now show zero upgradable packages
and clean dpkg audits. The Server received kernel `7.0.0-48-generic` and was rebooted; SSH, network,
systemd, and the Lab 1 checks worked afterward. Its DHCP address changed from `.9` to `.11`, so the MacBook
SSH alias was updated locally.

The owner reports creating an RSA key and says the instructor approved RSA for this lab. Record this
as the instructor-approved exception to the written Ed25519 wording in K13.

The written Lab 1 criteria include VM backup and recovery work (K16–K18). Proxmox was approved instead
of VirtualBox, but the owner has limited memory for VM copies and plans to cover backup in the later
backup lab. Record that as the chosen deferral; no backup work is being done in this lab.

### Ubuntu ISO images and VM hardware

I uploaded the Ubuntu Server and Ubuntu Desktop ISO images to Proxmox storage and attached them to their
VMs. The Hardware views show the following configuration. At the time of the screenshots, the **Start**
button was available; these captures therefore document VM configuration, not a successful guest boot.

| VM | ISO attached | vCPU | RAM | Firmware / machine | System disk | Network |
|---|---|---:|---:|---|---:|---|
| Ubuntu Server (VM 101) | `ubuntu-26.04.1-live-server-amd64.iso` | 4 (1 socket × 4 cores, host CPU type) | 4 GiB | OVMF (UEFI), q35; VirtIO SCSI single | 24 GiB, `local-lvm`, SCSI | VirtIO `net0` on `vmbr1`; 4 MiB EFI disk |
| Ubuntu Client / workstation (VM 102) | `ubuntu-26.04.1-desktop-amd64.iso` | 4 (1 socket × 4 cores, host CPU type) | 8 GiB | OVMF (UEFI), q35; VirtIO SCSI single | 40 GiB, `local-lvm`, SCSI | VirtIO `net0` on `vmbr1`; 4 MiB EFI disk |

The VyOS Hardware view shows VM 100 with its VyOS ISO attached, 2 vCPU, 2 GiB RAM, SeaBIOS, q35,
an 8 GiB SCSI disk, and VirtIO network devices on `vmbr0` and `vmbr1`. I configured the guest-side
interfaces and routing using the linked quick-start. The Proxmox host initially lacked a route to the
lab subnet; the static DHCP reservation for VyOS's WAN address and the host route resolved ping to the
lab VMs, as recorded above.

I checked Proxmox capacity with `nproc`, `free -h`, `df -hT`, and `pvesm status`. The host reports 20 CPU
threads and 31 GiB RAM, with 25 GiB available while the lab VMs are running. The Ubuntu guests allocate
8 vCPU and 12 GiB RAM together; VyOS adds 2 vCPU and 2 GiB, for 10 vCPU and 14 GiB assigned across the
three VMs. The Proxmox root filesystem had 46 GiB free and `local-lvm` had about 114 GiB available.
Those storage pools are on the same Proxmox host and do not provide the independent backup required by
K16.

### Running the Lab 1 checks from the MacBook

I created the local Python environment with `uv venv`, activated `.venv`, and installed the project
dependencies with `uv pip install -r requirements.txt`. My first `pytest` attempt was before activating
the environment and returned `command not found`; it did not run any checks. From the repository root,
with `.venv` active, `pytest remote --target server --collect-only -q` listed eight available remote
checks without connecting to a VM. The `server` target uses the MacBook SSH alias `ica-server`; its
local target and check settings are kept in ignored files under `config/`.

The earlier Server collector exited 1 because it treated the valid `disabled` state of `ssh.service` as
a command failure. I corrected the collector to record both service and socket states; `ssh.socket` is
enabled and active and starts the service on demand. After updating and the full shutdown/start cycle,
the Server collector and course self-check both passed. The current self-check has 13 PASS, 1 WARN,
0 FAIL; the warning is that the Ed25519 key file is unset, since the instructor approved the RSA key.

The earlier Client self-check used `ROLE=client` and had `WORKSTATION_HOST` unset, so its warning count
was 11 PASS, 4 WARN, 0 FAIL. The local settings were corrected to `ROLE=workstation` and
`WORKSTATION_HOST=ubuntu-client`. After the full shutdown/start cycle, both Client checks passed; its
current self-check has 12 PASS, 1 WARN, 0 FAIL. The remaining warning is the same Ed25519/RSA exception.
The commands, outcomes, and interpretations are recorded in the results table below.

## Checks and results (Kontrollimine)

<!-- working:start -->
One row per command or check script run. Script runs: put the script path under "Command" and your interpretation (what it shows, what it does not check, WARN lines) under "Actual". Pass/fail status of tasks is kept in the tracker, not here.
<!-- working:end -->

| # | VM | Command or script | Expected | Actual and interpretation | Exit | Evidence |
|---|---|---|---|---|---|---|
| 1 | Ubuntu Server (VM 101) | Manual: Proxmox → VM 101 → Hardware | Server ISO attached; 4 vCPU, 4 GiB RAM, UEFI, 24 GiB disk, lab bridge | Screenshot shows `ubuntu-26.04.1-live-server-amd64.iso`, 4 vCPU, 4 GiB RAM, OVMF/UEFI, q35, VirtIO SCSI, 24 GiB disk, and `net0` on `vmbr1`. The separate SSH baseline confirms the installed guest boots as Ubuntu Server. | N/A | Hardware screenshot and live SSH check |
| 2 | Ubuntu Client (VM 102) | Manual: Proxmox → VM 102 → Hardware | Desktop ISO attached; 4 vCPU, 8 GiB RAM, UEFI, 40 GiB disk, lab bridge | Screenshot shows `ubuntu-26.04.1-desktop-amd64.iso`, 4 vCPU, 8 GiB RAM, OVMF/UEFI, q35, VirtIO SCSI, 40 GiB disk, and `net0` on `vmbr1`. The separate SSH baseline confirms the installed guest boots as Ubuntu Client. | N/A | Hardware screenshot and live SSH check |
| 3 | VyOS (VM 100) | Manual: Proxmox → VM 100 → Hardware | VyOS ISO attached; WAN and lab adapters | Screenshot shows the VyOS ISO, 2 vCPU, 2 GiB RAM, SeaBIOS, q35, 8 GiB SCSI disk, and VirtIO adapters on `vmbr0` and `vmbr1`. This confirms virtual hardware, not the current guest configuration. | N/A | Hardware screenshot supplied; values transcribed above |
| 4 | VyOS (VM 100), Ubuntu Server (VM 101) | Historical ping checks plus MacBook `ping -c 4 10.10.0.11` after the full shutdown/start cycle | VyOS and MacBook can reach the Ubuntu Server on the lab network | The recovered ping to the former `.9` address succeeded. After the Server received `.11`, the MacBook's current ping returned 4/4 replies with 0% packet loss. These pings verify network reachability, not SSH authentication. | Success; ping exit 0 | Results summarized in the network section above |
| 5 | Proxmox host, VyOS (VM 100), Ubuntu VMs (VM 101 and 102) | `ip route get`; pings to `10.10.0.1`, `.10`, and `.11` after the full shutdown/start cycle | Proxmox reaches the lab subnet through VyOS's reserved WAN next hop | The route to both guests uses `<VYOS_WAN_IP> dev vmbr0`. Proxmox received 4/4 replies from VyOS, Client, and Server. The Client also received 4/4 replies from the Server. | Success; ping exit 0 | Command output and interpretation recorded in the network section above |
| 6 | Ubuntu Server (VM 101) | `scripts/checks/01-baseline/collect-baseline.sh` | Collect baseline commands without errors | First run on the old collector exited 1 on the valid `disabled` state for `ssh.service`. After correction, the remote rerun passed: it recorded `ssh.socket` enabled and active, `ssh.service` active, TCP 22 listening, and ended with `RESULT: all baseline commands ran`. | Initial: FAIL; corrected rerun: PASS, exit 0 | Recorded above in this note |
| 7 | Ubuntu Server (VM 101) | `scripts/checks/01-baseline/system-baseline-check.sh` via `pytest remote --target server --lab 1 -q` | Course baseline self-check after update and restart | PASS: 13 PASS, 1 WARN, 0 FAIL. Role and hostname match; Ubuntu, storage, network, SSH permissions, OpenSSH Server and failed-unit checks passed. The warning is that the Ed25519 key file was not configured; the instructor-approved RSA exception is recorded separately. | PASS; 2 Lab 1 checks passed | Results summarized here; generated result files removed after recording |
| 8 | Ubuntu Client (VM 102) | Manual first-boot inventory: `hostnamectl --static`, `/etc/os-release`, `uname -a`, `lsblk`, `findmnt`, `ip`, `timedatectl`, `systemctl --failed`, firmware check | Record the newly installed guest's initial state | Ubuntu 26.04.1 LTS, kernel 7.0.0-48-generic, UEFI, 40 GiB disk, ext4 root, `ens18` UP on the lab subnet, default route through VyOS, synchronized clock, and no failed units. The owner then set the hostname to `ubuntu-client`; the login account remains unchanged. | Commands returned output; hostname change reported by owner | Recorded above in this note |
| 9 | Ubuntu Client (VM 102) | MacBook: `ssh ica-client` | Connect to the workstation over SSH | The owner reports that the alias connects from the MacBook. Remote checks through target `client` subsequently completed. SSH alias details remain local. | Success reported by owner | Recorded above in this note |
| 10 | Ubuntu Client (VM 102) | `scripts/checks/01-baseline/collect-baseline.sh` via `pytest remote --target client --lab 1 -k collect-baseline` | Collect baseline commands without errors | PASS: Ubuntu 26.04.1 LTS, hostname `ubuntu-client`, kernel 7.0.0-48-generic, UEFI, 40 GiB disk, `ens18` UP on the lab subnet, default route through VyOS, synchronized clock, no failed systemd units. SSH service and socket were enabled and active; TCP 22 was listening. This is the evidence collector, not the course self-check. | PASS; exit 0 | Recorded above in this note |
| 11 | Ubuntu Client (VM 102) | `scripts/checks/01-baseline/system-baseline-check.sh` via `pytest remote --target client --lab 1 -q` | Course baseline self-check with corrected role and hostname settings | PASS: 12 PASS, 1 WARN, 0 FAIL. Ubuntu, hostname, storage, network, SSH permissions and systemd state passed. The warning is that the Ed25519 key file was not configured; the instructor-approved RSA exception is recorded separately. | PASS; 2 Lab 1 checks passed | Results summarized here; generated result files removed after recording |
| 12 | Ubuntu Server (VM 101), Ubuntu Client (VM 102) | Read-only SSH: `hostnamectl --static`, `/etc/os-release`, `uname -r`, `findmnt`, EFI directory check, `ip -br address`, `ip route`, `systemctl --failed`, `dpkg --audit`, `apt list --upgradable` | Confirm identity, boot mode, storage, network and basic system health after restart | At the end of Lab 1, Server was `ubuntu-server`, Ubuntu 26.04.1 LTS, kernel `7.0.0-48-generic`, root on LVM ext4, EFI present, `ens18` UP at `10.10.0.11/24`, route via `10.10.0.1`; Client was `ubuntu-client`, Ubuntu 26.04.1 LTS, kernel `7.0.0-48-generic`, root `/dev/sda2` ext4, EFI present, `ens18` UP at `10.10.0.10/24`, route via `10.10.0.1`. Both had no failed units, clean dpkg audits, and zero remaining upgradable packages. In Lab 4 the Server address was made static at `.9`; see [Lab 4 notes](../lab04/notes.md). | PASS; SSH exit 0 on both | Sanitized command results summarized in the SSH section above |
| 13 | Ubuntu Server (VM 101), Ubuntu Client (VM 102) | `sudo apt update`; `sudo apt full-upgrade`; `sudo apt autoremove`; `sudo dpkg --audit` | Bring both installations fully up to date and verify package consistency | Server: refreshed stale package index; installed 159 upgrades and 8 new packages; removed 5 unused dependencies; rebooted to kernel `7.0.0-48-generic`. Client: installed 5 security updates; nothing to autoremove. Both now list 0 upgradable packages and produce no dpkg audit output. | Successful; post-restart checks passed | Commands and results summarized in this note |
| 14 | Ubuntu Server (VM 101), Ubuntu Client (VM 102), Proxmox host | `sudo systemctl poweroff`; verify `qm status` is `stopped`; `qm start`; repeat baseline and network checks | Confirm both VMs boot from disk and required state persists after a full shutdown | Proxmox reported each VM stopped before it was started again. Both returned over SSH with the expected hostnames, Ubuntu 26.04.1 LTS, UEFI, filesystems, lab addresses, clean package state, no failed units, and passing Lab 1 checks. The Server uses kernel `7.0.0-48-generic`. | Successful; both VM checks passed | Results summarized in this note |
| 15 | Proxmox host | `nproc`; `free -h`; `df -hT`; `pvesm status` | Check available host resources against the VM allocations | The host reports 20 CPU threads and 31 GiB RAM, with 25 GiB available while the VMs run. Ubuntu allocates 8 vCPU and 12 GiB RAM; VyOS adds 2 vCPU and 2 GiB. Proxmox root has 46 GiB free; `local-lvm` has about 114 GiB free on the same host, so that space is not an independent backup destination. | Commands succeeded | Results summarized in the VM hardware section above |

## Evidence

| File | What it proves | What it does not prove |
|---|---|---|
| Proxmox Hardware screenshots supplied in the conversation | ISO attachments and virtual hardware values transcribed in this note | Guest OS status beyond the separate guest baseline outputs |
| Post-shutdown baseline checks recorded above | Both VMs were confirmed stopped in Proxmox, started from disk, and passed post-start SSH checks | Independent backup or restore, deferred to the later lab |
| Recorded above in this note | Both Ubuntu versions, kernels, hostnames, firmware, storage, network, package state, SSH socket/service, and post-shutdown check results | Independent backup and recovery |
| Server baseline checks recorded above in this note | The current course self-check, collector rerun, SSH socket activation, and post-update state | Independent backup or restore |
| This notes file | Commands, outputs, interpretations, conclusions, and the approved deviations recorded above | Independent VM backup and restore, deferred to the later lab |
| Tailscale subnet route and ping results | MacBook-to-Ubuntu Server reachability, including a 4/4 ping to the address assigned at the end of Lab 1 | SSH authentication details, intentionally kept out of this note |

## Problems and fixes

| Symptom | Check | Cause | Fix | Re-check |
|---|---|---|---|---|
| `vmbr1` did not exist | `ip link show vmbr1` | The internal bridge had not yet been created | Added `vmbr1` as a bridge with no physical port and applied the network configuration in Proxmox | VM hardware now uses `vmbr1` and the network is working; save the exact post-change output with the evidence later |
| Proxmox host could not ping the lab VMs before a route was configured | Proxmox could not reach the guest subnet; after the fix, pinged VyOS and Ubuntu Server | Proxmox had no route to `10.10.0.0/24`; VyOS's WAN address could also change while assigned dynamically | Reserved VyOS's WAN address in MikroTik DHCP, then added a Proxmox route through that stable next hop | Supplied output confirms 4/4 replies to VyOS and Server at its then-current `.9` address. After the later Server reboot, DHCP assigned `.11`; the host route still selects VyOS and SSH works through the updated local alias. |
| Lab 1 evidence collector reported FAIL for SSH enabled state, although SSH was active and listening | `systemctl is-enabled ssh` returned `disabled`; `ssh.socket` is enabled and active, listens on TCP 22, and triggers `ssh.service` | Ubuntu's SSH service is started through the enabled socket unit; the old collector treated the valid `disabled` state code as a command failure | Updated `collect-baseline.sh` to record service and socket states without treating their state exit codes as collection failures; no server change needed | Corrected collector rerun passed and recorded all baseline commands |

## Baseline conclusions

1. Both guests run Ubuntu 26.04.1 LTS and have distinct identities: `ubuntu-server` and `ubuntu-client`.
2. The Proxmox hardware settings and guest checks show UEFI boot on the two Ubuntu VMs.
3. The Client root filesystem is ext4 on `/dev/sda2`; the Server uses an Ubuntu LVM root on its 24 GiB virtual disk.
4. The Ubuntu guests use the lab network on `vmbr1`. At the end of Lab 1, Client was `10.10.0.10/24` and Server was `10.10.0.11/24`, both with a default route via VyOS at `10.10.0.1`. In Lab 4, Server was assigned static `10.10.0.9/24`; see [Lab 4 notes](../lab04/notes.md).
5. The collected baseline reported synchronized time and no failed systemd units on the guests; post-update checks still show no failed units.
6. On the Server, `ssh.service` is socket-activated: the service unit is disabled directly, while `ssh.socket` is enabled and active and TCP port 22 is listening.

## Evidence privacy check

The notes contain no passwords, private-key contents, tailnet device names, or tailnet addresses. Proxmox and home-router management addresses are replaced with placeholders; only lab subnet addresses needed to explain the VM routes remain. Test commands, outputs,
and interpretations are recorded in these notes; the VM-side evidence directory was removed from the check.

## What I learned

I learned that an ISO attached to a VM and its Proxmox hardware settings do not prove that the guest OS
has been installed or booted. I also learned how Proxmox assigns a VM's virtual disks, firmware, CPU,
memory, and network adapter to a bridge. The Ubuntu guests are attached to `vmbr1`, while VyOS has one
adapter on each bridge. I learned that an isolated VM bridge does not automatically give the Proxmox
host a route to the guest subnet. Reserving VyOS's WAN address and adding a route through it made the
lab VMs pingable from Proxmox. I learned to check the SSH socket as well as the service: `ssh.service`
is disabled directly, but the enabled `ssh.socket` starts it when a connection arrives. The Server
baseline self-check passed. I corrected the evidence collector to record service and socket state
without failing on a valid nonzero state code; its rerun passed. The Client evidence collector and course
self-check also passed. I used pytest to wrap the teacher-provided scripts for deliberate SSH runs from
the MacBook. The pytest target label `client` is distinct from the course role; the local settings were
corrected to `ROLE=workstation` and `WORKSTATION_HOST=ubuntu-client`, then the checks were rerun
successfully. Both systems are now fully updated, have clean dpkg audits, and have no failed systemd
units. The Server's DHCP address changed after its kernel reboot, so I updated the MacBook alias and
verified the existing host key.

## Conclusion (Järeldus)

I attached the Ubuntu Server and Desktop ISOs to their VMs and configured the lab network through VyOS.
The Proxmox route through VyOS makes the lab subnet reachable from the host. I used pytest to run the
teacher's baseline scripts over SSH and fixed the collector's handling of socket-activated SSH. I updated
both Ubuntu systems, verified clean package audits and no failed units, and confirmed both VMs boot from
disk after a full shutdown. The instructor-approved RSA key and Proxmox topology are documented. Backup
and recovery are deferred to the later backup lab because Proxmox has limited memory for VM copies, so
K16–K18 remain open unless the instructor accepts that deferral for Lab 1.
