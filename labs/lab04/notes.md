# Lab 4 – Network, firewall and SSH

<!-- working:start -->
> Course work package 04 · Guide: [guide.md](guide.md)
> Unknown value: `TODO: verify`. Record only what was actually observed.
> Status, criteria and next steps for this lab live in the tracker: [ICA0001-tracker.xlsx](../../ICA0001-tracker.xlsx), sheet `#18 Lab 04 Network SSH`.
> This file is the written documentation: fill each section as you work. Replace every *italic prompt*.
<!-- working:end -->

## Goal (Eesmärk)

*What this lab achieves and why, in 2–3 sentences, in your own words.*

## VM(s)

| VM | Role in this lab | OS / version | Notes |
|---|---|---|---|
| Ubuntu Client | Workstation (initiates SSH) | Ubuntu 26.04.1 LTS | Client-to-Server RSA key login tested |
| Ubuntu Server | Server (accepts SSH) | Ubuntu 26.04.1 LTS | Accepted the Client's RSA public key |

## Network diagram

The diagram shows the observed topology without publishing local IP or MAC addresses. The MacBook's
route through Tailscale and the Proxmox subnet router was previously reported working. Proxmox's route
through the VyOS WAN interface was corrected during this lab, but that route is currently runtime-only.
The SSH source address seen by the Ubuntu Server must be checked again before choosing the UFW source
network.

```mermaid
flowchart LR
    Mac[MacBook<br/>SSH client]
    Tail[Tailscale]
    PVE[Proxmox<br/>Tailscale subnet router]
    LAN[Home LAN<br/>vmbr0]
    WAN[VyOS WAN<br/>eth0]
    Router[VyOS router / firewall]
    Lab[Isolated lab network<br/>vmbr1]
    Client[Ubuntu Client<br/>workstation<br/>ens18]
    Server[Ubuntu Server<br/>server<br/>ens18]

    Mac -->|SSH / TCP 22| Tail
    Tail -. advertised lab route .-> PVE
    PVE -->|route via VyOS WAN<br/>runtime correction; restart not checked| LAN
    LAN --> WAN
    WAN --> Router
    Router -->|routes to lab subnet| Lab
    Lab --> Client
    Lab --> Server

    Client -->|workstation SSH / TCP 22<br/>RSA public-key login verified| Server
    Server -.->|optional reverse SSH / TCP 22<br/>RSA public-key login verified| Client
```

The exact local addresses are in the VM network configuration and `~/.ssh/config`; they are not copied
into this public repository. Both SSH directions have now been tested with public-key authentication.
The source address observed by the Server still needs confirmation before setting UFW.

## Configuration and actions (Teostatud seadistused ja muudatused)

I assigned stable addresses to the Ubuntu Server and Client so the MacBook's SSH aliases keep pointing
to the right machines after a restart. The exact addresses and MAC addresses are kept in the local VM
configuration and `~/.ssh/config`, not repeated here because this repository is public.

The course UFW policy has not been applied yet. A generic UFW example is not evidence of a change to the
Ubuntu Server. The course policy must allow SSH only from the verified lab network; a broad `allow
OpenSSH` rule would not satisfy that requirement.

### Stable addressing and SSH access

After a server restart, the `ica-server` SSH alias stopped connecting because its `HostName` still held
the previous DHCP address. I checked the VM's current address and its DHCP lease, then configured a
static address on `ens18` in each Ubuntu VM's Netplan configuration. The server and client use distinct
addresses on the existing lab subnet, with the VyOS LAN interface as their default route and DNS
resolver. I moved VyOS's dynamic DHCP pool start past the static addresses to prevent the pool from
handing those addresses to another device. The updated DHCP pool setting is present in VyOS's saved
configuration.

Before replacing each Netplan file, I made a root-owned copy on that VM:
`/root/00-installer-config.yaml.pre-static-20261217`. I generated and applied the Netplan configuration,
then checked each VM's address and route. I updated the MacBook's `ica-server` alias to use the server's
stable address; `ica-client` already used the client's stable address. The actual values remain in the
local configuration files.

During diagnosis, Proxmox also had a route to the lab subnet through an unreachable next hop. The
verified VyOS WAN address responded, so I replaced the route at runtime and confirmed that Proxmox could
ping VyOS again. This route change was not made persistent or tested across a Proxmox host restart.

### Workstation-to-Server SSH

From Ubuntu Client, I installed the workstation's RSA public key in the Server account with
`ssh-copy-id`. A subsequent SSH session from Client to Server using that key succeeded. The private key
stays on Client; only its public key was copied. This verifies the course's normal workstation-to-server
direction.

I also tried the reverse direction as an experiment: I generated a separate RSA key on the Server and
tried to install its public key in the Client account. That attempt failed. Password prompts from the
Client were rejected, and the Server could not log in with the new key because it had not been installed.
I opened and saved the Client's `sshd_config` with `PasswordAuthentication yes`, but I have not checked
the running daemon's response to a reload. A later check showed `passwordauthentication yes` from
`sudo sshd -T`, and `sudo sshd -t` returned successfully. The file contains `PasswordAuthentication yes`
and `KbdInteractiveAuthentication no`; the search found no uncommented setting in the drop-in files.
The first reverse-login attempts prompted for a password and rejected it. Later attempts returned only
`Permission denied (publickey)`. After reloading the Client's SSH service, `ssh-copy-id` successfully
installed the Server's public key and a new SSH session from Server to Client using that key succeeded.
This resolved the observed reverse-login problem. The earlier failures were consistent with the Client
SSH service not having reloaded after the configuration edit. The first `ssh-copy-id` attempt after the
reload omitted the target host and printed usage without making a change. Server-to-Client key access is
optional for the workstation-to-server course path.

The host-key prompt for the Server and Client was accepted during these attempts, but I did not compare
the fingerprints out of band. No fingerprints, private keys or passwords are included here.

Before applying the course policy to the Ubuntu Server, I will identify the actual SSH source and the
lab CIDR, inspect existing rules and listening services, keep the Proxmox console and a second working
administrative session available, and preview the scoped rule:

```bash
ip -br address
ip route
sudo ufw status verbose
sudo ufw status numbered
sudo ss -lntup
systemctl is-active ssh
sudo ufw --dry-run allow proto tcp from <LAB_CIDR> to any port 22
```

`<LAB_CIDR>` is a placeholder for the network confirmed from observed interface and route output. I will
not assume the MacBook's Tailscale path reaches the server from that subnet. Once the management path
and required services are understood, the intended course policy is:

```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow proto tcp from <LAB_CIDR> to any port 22
sudo ufw enable
sudo ufw status verbose
sudo ufw status numbered
```

I will then test SSH from the allowed workstation path and a controlled denied path, and repeat the checks
after a reboot. If access is lost, the recovery path is the Proxmox console; from there I can inspect
`sudo ufw status numbered` and temporarily run `sudo ufw disable`. These are planned steps, not completed
commands. See the [Ubuntu Server firewall documentation](https://ubuntu.com/server/docs/security-firewall/).

## Checks and results (Kontrollimine)

<!-- working:start -->
One row per command or check script run. Script runs: put the script path under "Command" and your interpretation (what it shows, what it does not check, WARN lines) under "Actual". Pass/fail status of tasks is kept in the tracker, not here.
<!-- working:end -->

| # | VM | Command or script | Expected | Actual and interpretation | Exit | Evidence |
|---|---|---|---|---|---|---|
| 1 | Proxmox | `ip route show`; ping the configured and previously used VyOS WAN next hops | The route should use the reachable VyOS WAN address | The existing route used an unreachable next hop; the previously verified VyOS WAN address responded. | Pass after correction | Output summarized here; addresses omitted |
| 2 | Proxmox | `ip route replace <LAB_SUBNET> via <VYOS_WAN_IP> dev vmbr0`; `ping -c 2 <VYOS_LAN_IP>` | Proxmox should reach VyOS on the lab network | Route replacement restored reachability; both ping replies returned with no packet loss. Runtime-only change; persistence remains unverified. | Pass | Output summarized here; addresses omitted |
| 3 | Ubuntu Server | `sudo netplan generate`; `sudo netplan apply`; after reboot: `hostname; hostname -I; ip route`; `ssh ica-server true` | Server should retain its static address and default route, and the alias should connect | `ubuntu-server` returned its configured static address; the default route used the VyOS LAN interface. SSH through `ica-server` worked after reboot. | Pass | Output summarized here; addresses omitted |
| 4 | Ubuntu Client | `sudo netplan generate`; `sudo netplan apply`; after reboot: `hostname; hostname -I; ip route`; `ssh ica-client true` | Client should retain its static address and default route, and the alias should connect | `ubuntu-client` returned its configured static address; the default route used the VyOS LAN interface. SSH through `ica-client` worked after reboot. | Pass | Output summarized here; addresses omitted |
| 5 | MacBook / VyOS | `ssh -G ica-server`; `show configuration commands` filtered for the DHCP pool start; inspect `/config/config.boot` | The SSH alias should use the stable server address; DHCP should not lease the static addresses | The `ica-server` alias now points to the server's stable address. The DHCP pool begins after the static assignments, and the setting is present in the saved VyOS configuration. | Pass | Output summarized here; addresses omitted |
| 6 | Ubuntu Server | `sudo ufw status verbose`; `sudo ufw status numbered` | Confirm current firewall state before applying the course policy | Not run yet. No Lab 4 UFW policy has been applied or verified. | Not run | — |
| 7 | Ubuntu Client | `ip -br link`; `ip -br address`; `ip route`; `systemctl status ssh.service --no-pager` | Client interface is up, has its lab address and route, and the SSH service is available | `ens18` was UP with an IPv4 address and default route. `ssh.service` was enabled and active, listening on port 22. The pasted snapshots include both static and DHCP route output; the later post-reboot check in this session showed the static route. | Pass; conflicting snapshots noted | Output summarized here; addresses and MAC omitted |
| 8 | Ubuntu Client → Ubuntu Server | `ssh-copy-id -i ~/.ssh/client_to_server_rsa.pub vladni@<SERVER_IP>`; `ssh -i ~/.ssh/client_to_server_rsa vladni@<SERVER_IP>` | Install the Client public key and open a key-authenticated session to Server | One public key was added on Server; the subsequent SSH session from Client to Server succeeded. This verifies the workstation-to-server direction. | Pass | Output summarized here; no key or address copied |
| 9 | Ubuntu Client | `cat /etc/os-release`; `uname -a`; `lsblk`; `findmnt /`; `systemctl --failed` | Record OS, kernel, boot/root disk layout and failed units | The pasted baseline reports Ubuntu 26.04.1 LTS, kernel 7.0.0-48, a 40 GB disk with EFI and ext4 root partitions, and no failed units. Its hostname line differs from the `ubuntu-client` prompt, so confirm the hostname before treating that line as a current baseline. | Partial; hostname needs confirmation | Output summarized here; machine identifiers omitted |
| 10 | Ubuntu Server → Ubuntu Client | `ssh-keygen -t rsa`; `ssh-copy-id -i ~/.ssh/server_to_client_rsa.pub user01@<CLIENT_IP>`; `ssh -i ~/.ssh/server_to_client_rsa user01@<CLIENT_IP>` | Optional reverse key login | The first `ssh-copy-id` attempt without a target printed usage and made no change. After the Client SSH service was reloaded, `ssh-copy-id` added one public key and the subsequent key-authenticated Server-to-Client session succeeded. | Pass after reload | Output summarized here; no key, address, fingerprint or password copied |
| 11 | Ubuntu Client | `sudo sshd -T | grep -i passwordauthentication`; `sudo sshd -t`; search SSH config and drop-ins | Confirm effective password setting and config syntax | Effective output returned `passwordauthentication yes`; `sshd -t` exited successfully. The file search found the setting in `sshd_config` and no uncommented override in drop-ins. The later key-copy success followed a reload of the Client SSH service. | Pass | Output summarized here; no credentials or host identifiers copied |

## Evidence

| File | What it proves | What it does not prove |
|---|---|---|
| No separate evidence files created. The sanitized command results are recorded in this note. | Verifies the static addresses and SSH aliases after guest restarts, both SSH key directions, and the observed route correction. | Does not prove the Lab 4 UFW policy, a denied SSH path, out-of-band host-key fingerprint comparison, or Proxmox route persistence after a host restart. |

## Problems and fixes

| Symptom | Check | Cause | Fix | Re-check |
|---|---|---|---|---|
| After a server restart, `ica-server` timed out. | Checked the VM's address and DHCP lease; compared them with `HostName` in the MacBook's SSH config. Rebooted the guest to observe DHCP behavior. | Ubuntu used DHCP, so its address changed while the SSH alias retained the old address. | Assigned fixed addresses in each Ubuntu VM's Netplan config, moved the VyOS DHCP pool start beyond those addresses, and updated `ica-server` to the server's stable address. | Rebooted Server and Client separately. Both retained their configured addresses and static default routes; `ica-server` and `ica-client` connected. |
| Proxmox could not reach the lab subnet during diagnosis. | Compared the active route's next hop with the previously verified VyOS WAN address and pinged both. | The active route pointed to an unreachable next hop. | Replaced the route at runtime with the reachable VyOS WAN next hop. | Proxmox pinged VyOS with no packet loss. Route persistence across a Proxmox restart was not checked. |
| Server-to-Client `ssh-copy-id` failed; direct key login from Server to Client was denied. | Checked the Client's SSH service output and attempted password and public-key login from Server. Later, `sudo sshd -T` returned `passwordauthentication yes` and `sudo sshd -t` succeeded. | The Client SSH service had not been reloaded after the configuration edit. | Reloaded the Client SSH service, then reran `ssh-copy-id` with the target host. | Resolved: `ssh-copy-id` installed the key and key-authenticated Server-to-Client login succeeded. The required Client-to-Server public-key login also succeeds. |

## What I learned

I learned to distinguish a guest's DHCP address from its stable identity: the VM hostname stayed the
same while its address changed, which left the MacBook SSH alias pointing at an old address. A static
Netplan address, a matching SSH alias, and a DHCP pool that excludes those addresses kept both VMs
reachable after restart. I also found that Proxmox's route to the lab subnet can fail independently of
the guest addresses. Installing a key is directional: a public key must be installed separately on
each destination account. Reloading the Client's SSH service after changing its configuration allowed
the Server's key to be installed; both SSH directions now work with their respective keys.

## Conclusion (Järeldus)

The Server and Client now keep stable addresses across guest restarts, and both MacBook SSH aliases
connect again. The Client can log into the Server with its RSA key, and the optional reverse key login also works after
reloading the Client SSH service. The Proxmox route correction currently exists only at runtime. The
course UFW policy remains unapplied and unverified; I still need to confirm the permitted SSH source and
test the scoped firewall rule with the Proxmox console available for recovery.
