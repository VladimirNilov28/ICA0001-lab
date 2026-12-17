# Proxmox homelab: reconstructed setup history

This is a historical record reconstructed from conversation excerpts and later Proxmox screenshots. It
is not a live inventory, a current-state check, or proof that ICA0001 lab criteria are complete. A result
is called **reported** when the recovered history says it succeeded; **discussed** means the command or
change was considered but its execution is not established; **unresolved** means the test or final state
is missing. Current Lab 1 VM hardware screenshots are recorded in [the Lab 1 notes](../labs/lab01/notes.md).

Management addresses, tailnet addresses and MagicDNS names are deliberately omitted. The lab-only subnet
is retained where needed to explain routing. SSH key setup is documented separately.

## Proxmox installation and boot

I first tried writing the Proxmox ISO to a USB drive with Rufus in DD mode. The firmware reported
`GPT header corruption` and did not offer the drive as the expected UEFI boot option. I switched to
Ventoy, copied `proxmox-ve_9.2-1.iso` to the drive, and booted it through the firmware's UEFI boot menu.
The Ventoy path was reported to work.

Proxmox VE 9.2.0 was installed in UEFI mode on a separate SATA SSD. The Windows NVMe was kept out of
Proxmox storage. The Windows Boot Manager EFI files were found on the SSD used for the Proxmox
installation, which created a boot dependency that was not obvious from the drive labels.

### Windows and GRUB recovery

After installation, `update-grub` listed Proxmox kernels and UEFI firmware settings but did not add
Windows automatically. The recovered notes identify an override conflict: the general GRUB file set
`GRUB_DISABLE_OS_PROBER=false`, while Proxmox's drop-in set it to `true`. `os-prober` later found the
Windows Boot Manager EFI loader on the other disk's EFI partition. Windows was eventually launched from
the GRUB menu using chainloading.

The final contents of `/etc/grub.d/40_custom`, the exact lasting GRUB override, and a current reboot test
were not recovered. A `/usr/local/sbin/pve-reboot` script was also mentioned, but its final purpose and
implementation are unknown. These are historical observations; no boot configuration should be changed
based on this note without inspecting the current host and preserving a recovery path.

## APT repositories and host inventory

The recovered history says the Proxmox and Ceph Enterprise sources were disabled and a Proxmox
`pve-no-subscription` source was configured for Debian Trixie. `apt update` was run and reported
`181 packages can be upgraded`. The exact final contents and enabled state of the source files were not
preserved. `apt full-upgrade -y` was discussed, but execution was not confirmed.

Two version snapshots were recalled: an earlier Proxmox 9.2.0 / PVE Manager 9.2.2 / kernel 7.0.2-6-pve
snapshot, and a later Proxmox 9.2.0 / PVE Manager 9.2.21 / kernel 7.0.14-20-pve snapshot. The difference
is consistent with intervening updates, but the exact upgrade sequence is not known. Approximate storage
figures were `local` around 64 GB and `local-lvm` around 130 GB free; exact capacity and usage were not
preserved.

## Bridges, VyOS and the lab network

The host's physical NIC was attached to `vmbr0`, the home-LAN bridge. A separate `vmbr1` bridge was
created with no physical port or host IP for the virtual lab. Autostart and VLAN-aware mode were reported
enabled for `vmbr1`. Its purpose was to keep the guest lab network separate from the physical LAN.

The recovered guest topology uses VyOS between the home-LAN and lab sides. VyOS `eth0` was the WAN-side
interface, and `eth1` the lab-side interface. The internal lab subnet was `10.10.0.0/24`; the Ubuntu
Server address was recorded as `10.10.0.9`. An earlier draft used a different subnet, so that draft is
not treated as the final configuration.

The reported connectivity results were not identical in every direction:

| Path | Recovered result | Limit |
|---|---|---|
| Proxmox host → VyOS WAN side | Ping succeeded | Raw output and current state not retained |
| VyOS → Ubuntu Server on the lab network | 4 replies from 4 pings; 0% packet loss | Historical result; not a current re-test |
| Proxmox host → VyOS and Ubuntu Server after the route was configured | Both responded: 4/4 replies, 0% packet loss | Output supplied by the owner confirms the route and these two destinations; Ubuntu Client was not included in this capture |
| MacBook → Ubuntu Server through Tailscale subnet routing | Ping to `10.10.0.9` succeeded | Historical result; route persistence and current state not rechecked |

VyOS's saved configuration excerpt shows an `OUTSIDE-IN` jump for traffic arriving from WAN toward the
lab network, but the complete rule chain was not included. The owner clarified that the Proxmox-to-guest
ping issue was resolved by adding the host route below. The excerpt does not establish that a VyOS
firewall change was needed or made. The MacBook subnet-route test and Proxmox host route are separate
paths into the lab.

### Proxmox route via the VyOS WAN address

`vmbr1` is an isolated virtual bridge for the guest lab and has no Proxmox host address, so it is not
itself a route from the Proxmox host into the guest subnet. I made a DHCP reservation in the MikroTik
DHCP server so VyOS kept the same address on its WAN interface, then added
a route on Proxmox for `10.10.0.0/24` through that reserved VyOS address. The WAN address itself is
omitted here because it is a home-network management detail. The route command has this form:

```bash
ip route add 10.10.0.0/24 via <reserved-VyOS-WAN-address>
ip route get 10.10.0.9
```

This is the route that resolved Proxmox-to-guest ping. The owner supplied current output showing the
route through `vmbr0` and successful pings to VyOS (`10.10.0.1`) and Ubuntu Server (`10.10.0.9`), each
with 4/4 replies and 0% packet loss. The home-LAN next-hop address is omitted from this repository.
The DHCP reservation keeps the next-hop stable if VyOS would otherwise receive a different WAN address.
The Ubuntu Client was not included in the supplied ping output, and persistence after a Proxmox reboot
has not been checked here.

## Tailscale remote access and subnet routing

Tailscale was installed on the Proxmox host, and `tailscaled` was enabled to start at boot. The recovered
command included `--accept-dns=false` so Tailscale would not replace the host's DNS configuration:

```bash
curl -fsSL https://tailscale.com/install.sh | sh
systemctl enable --now tailscaled
tailscale up --accept-dns=false
```

The service state was checked with `systemctl status tailscaled`, `systemctl is-enabled tailscaled`, and
`systemctl is-active tailscaled`. `tailscale status` showed the host and MacBook in the tailnet. Direct
SSH and the Proxmox Web UI through Tailscale were reported working, including a Web UI check from mobile
internet. This avoided forwarding the Proxmox management ports through the home router. Tailscale Serve
and a reverse proxy were discussed but were not used for this access path.

The setup was later extended so the Proxmox host advertised the lab subnet as a Tailscale subnet route.
The recovered steps were:

```bash
echo 'net.ipv4.ip_forward = 1' > /etc/sysctl.d/99-tailscale.conf
sysctl -p /etc/sysctl.d/99-tailscale.conf
tailscale set --advertise-routes=10.10.0.0/24
```

The route also had to be approved in the Tailscale administration console. A successful MacBook ping to
the Ubuntu Server's lab address is evidence that the route worked at that time. The approval record,
complete command output, and post-reboot persistence check were not recovered. No Tailscale addresses,
device names or MagicDNS names are stored here.

## SSH access paths

The MacBook's `proxmox` alias reaches the Proxmox host through Tailscale. The MacBook now also has
`ica-server` and `ica-client` aliases for direct SSH access to the Ubuntu guests through the advertised
lab subnet route; the owner reports that both connect. The Proxmox host separately has `vyos` and
`ubuntu-server` aliases for its guest-side SSH access. The shown VyOS configuration disables password
authentication for SSH and has an Ed25519 public key registered for the `admin` account under the label
`proxmox`. Actual host addresses, usernames, key paths, public-key material, and complete SSH
configuration are intentionally kept out of this repository; they belong in the respective machine's
`~/.ssh/config` and the guest's own authorized-key configuration. The Client course checks have now run:
the course baseline script passed but warned that `ROLE=client` is not a recognized role,
`WORKSTATION_HOST` was unset, and the public-key path was unset. The owner clarified that
`ubuntu-client` had earlier been entered as `SERVER_HOST` by mistake, then corrected the local settings
to `WORKSTATION_HOST=ubuntu-client` and `ROLE=workstation`. The corrected settings have not been retested.
The MacBook's unrelated
`office` alias and OrbStack include are not part of this lab path. The connection commands are:

```bash
# On the MacBook: Proxmox management access
ssh proxmox

# On the MacBook: direct guest access
ssh ica-server
ssh ica-client

# Once connected to Proxmox: separate guest-side SSH access
ssh vyos
ssh ubuntu-server
```

The direct MacBook guest aliases and the Proxmox host's own guest aliases are separate SSH configurations.

## VM inventory: revisions and current reference

Older conversation excerpts contain a different VM numbering and different resource sizes from the later
Proxmox Hardware screenshots. The older discussion referred to VM 100 as Ubuntu Desktop, VM 101 as
Ubuntu Server, and VM 102 as VyOS. The later screenshots show VM 100 as VyOS, VM 101 as Ubuntu Server,
and VM 102 as Ubuntu Client. They also show different CPU and disk allocations. I use the later
screenshots as the current hardware reference in [Lab 1 notes](../labs/lab01/notes.md); the conflicting
older values are not copied into the current VM inventory. A fresh `qm config` capture is still needed
to confirm the current configuration.

## Ubuntu Server and terminal observations

The recovered history identifies the Ubuntu Server hostname as `ubuntu-server` and its lab address as
`10.10.0.9`. The exact outputs of `sudo apt update` and `sudo apt full-upgrade -y` were not retained, so
the final package state is unknown. Installing and enabling `qemu-guest-agent` was discussed, but its
installation and service state were not confirmed.

While using Ghostty to connect to the Ubuntu Server, `nano` reported that it could not initialize the
`xterm-ghostty` terminal type. Setting `TERM=xterm-256color` was considered as a temporary workaround,
but there is no record that it was applied or that it resolved the issue. A separate `nano` error with
the same terminal type was reported in a Proxmox session; these are two separate incidents.

## Relationship to ICA0001

Some of this infrastructure work predates the formal Lab 1 workflow in this repository. Historical
installation and connectivity reports do not by themselves close course criteria: the repository still
needs sanitized evidence, baseline outputs, backup and recovery validation, and post-restart checks.
