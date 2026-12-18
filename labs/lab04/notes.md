# Lab 4 – Network, firewall and SSH

<!-- working:start -->
> Course work package 04 · Guide: [guide.md](guide.md)
> Status, criteria and next steps for this lab live in the tracker: [ICA0001-tracker.xlsx](../../ICA0001-tracker.xlsx), sheet `#18 Lab 04 Network SSH`.
> This file records the actions, commands, observed results and remaining limits for the lab.
<!-- working:end -->

## Goal (Eesmärk)

Set up and troubleshoot the network and SSH paths between the MacBook, Proxmox, VyOS, Ubuntu Client and Ubuntu Server.
I used DNS, static addressing, UFW and SSH keys to make the intended paths work and checked the final state after the changes.

## VM(s)

| VM | Role in this lab | OS / version | Notes |
|---|---|---|---|
| Ubuntu Client | Workstation (initiates SSH) | Ubuntu 26.04.1 LTS | Client-to-Server RSA key login tested |
| Ubuntu Server | Server (accepts SSH) | Ubuntu 26.04.1 LTS | Accepted the Client's RSA public key |

### Network diagram

The diagram shows the observed topology without publishing local IP or MAC addresses. The MacBook's
route through Tailscale and the Proxmox subnet router was previously reported working. Proxmox's route
through the VyOS WAN interface was corrected during this lab, but that route is currently runtime-only.
The Server logs showed that the MacBook management connection arrives from the Proxmox/home-LAN side,
while the workstation connection arrives from the lab subnet. An earlier Server UFW rule allowed only
the home LAN and caused a Client-to-Server timeout. The current privileged read-only check confirms
that the Server now allows SSH from the lab subnet as well as the home-LAN management network; both
key-authenticated SSH directions succeed.

```mermaid
flowchart LR
    Mac[MacBook<br/>SSH client]
    Tail[Tailscale]
    PVE[Proxmox<br/>Tailscale subnet router]
    LAN[Home LAN<br/>vmbr0]
    WAN[VyOS WAN<br/>eth0]
    Router[VyOS router / firewall<br/>lab gateway: 10.10.0.1/24]
    Lab[Isolated lab network<br/>vmbr1 · 10.10.0.0/24]
    Client[Ubuntu Client<br/>workstation<br/>ens18: 10.10.0.10/24]
    Server[Ubuntu Server<br/>server<br/>ens18: 10.10.0.9/24]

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

The lab-subnet addresses are included below because they identify the actual course network; home-LAN
and Tailscale management addresses remain private. Both SSH directions work with public-key authentication. Server logs
showed that MacBook management traffic and Client lab traffic arrive from different networks. VyOS DNS
records and a Client search domain now make the Server's short hostname resolve.

## Configuration and actions (Teostatud seadistused ja muudatused)

### 1. Static addresses and reachability

**Problem.** After a Server restart, `ica-server` still pointed to the old DHCP address. Separately,
Proxmox could not reach VyOS and the VMs on the lab subnet: VyOS's WAN address came from the home
router by DHCP, and Proxmox needed a route to the lab subnet through VyOS.

**What I checked.** On each guest, I inspected its address, DHCP lease, interface and route. On Proxmox,
I compared `ip route show` with the reachable VyOS WAN address and tested both next hops.

**What I changed.** In the MikroTik DHCP Server, I made a static lease for VyOS's WAN interface so its
next-hop address would not change. From Proxmox, I added a route to the lab subnet via that reserved
address. I then assigned static addresses to both guests' `ens18` interfaces, set VyOS as their default
gateway and DNS resolver, moved VyOS's DHCP pool start beyond those addresses, and updated the MacBook's
`ica-server` alias. Before editing each guest's Netplan file, I saved a copy at
`/root/00-installer-config.yaml.pre-static-20261217`. Home-LAN and MAC addresses remain in the local
configuration; lab-subnet addresses are recorded below.

```bash
# Ubuntu Server and Client: validate and apply the existing Netplan configuration
sudo vim /etc/netplan/00-installer-config.yaml
sudo netplan generate
sudo netplan apply
hostname
hostname -I
ip route

# Proxmox: add the route to the lab network via VyOS's reserved WAN address (runtime only)
ip route add 10.10.0.0/24 via <VYOS_WAN_IP>
ip route show
ping -c 4 10.10.0.1
ping -c 4 10.10.0.9
```

#### Netplan: static addressing on Server and Client

I edited `/etc/netplan/00-installer-config.yaml` on each guest. Before the static-address change, I
saved a copy in `/root/00-installer-config.yaml.pre-static-20261217`. The Client also has DHCPv6
disabled and a DNS search domain. Home-network addresses are omitted; lab addresses are shown.
The existing MAC match and `set-name: ens18` were retained.

Server:

```yaml
network:
  ethernets:
    ens18:
      dhcp4: false
      addresses: [10.10.0.9/24]
      routes:
        - to: default
          via: 10.10.0.1
      nameservers:
        addresses: [10.10.0.1]
      match:
        macaddress: <SERVER_MAC>
      set-name: ens18
  version: 2
```

Client:

```yaml
network:
  ethernets:
    ens18:
      dhcp4: false
      dhcp6: false
      addresses: [10.10.0.10/24]
      routes:
        - to: default
          via: 10.10.0.1
      nameservers:
        addresses: [10.10.0.1]
        search: [lab.home.arpa]
      match:
        macaddress: <CLIENT_MAC>
      set-name: ens18
  version: 2
```

I validated each file with `netplan generate`, applied the static address configuration with
`netplan apply`, and rechecked the address and route. I did not use `netplan try` before applying these
static-address changes; I used `netplan try` later for the Client's DNS search-domain change, as recorded
in §3.

```bash
sudo netplan generate
sudo netplan apply
ip -br address
ip route
```

`netplan generate` completed without errors on both guests. The resulting `ens18` link was `UP` at
`10.10.0.9/24` on Server and `10.10.0.10/24` on Client; both default routes pointed to VyOS at
`10.10.0.1`. When I later added
the Client search domain, `netplan try` warned that `systemd-networkd` was not running and its D-Bus
unit was missing, then fell back to restarting `systemd-networkd`. I accepted the trial before timeout;
`resolvectl status` then showed the lab search domain and VyOS DNS server. The exact transcript is in §3.

After the DNS issue described in §3, I backed up the Client Netplan file again as
`/etc/netplan/00-installer-config.yaml.bak`, added `lab.home.arpa` to `nameservers.search`, and used
`sudo netplan try` so the change could roll back if not accepted.

Current read-only verification just run on both guests returned:

```text
NETPLAN_GENERATE_OK
# Server
ens18  UP  10.10.0.9/24
default via 10.10.0.1 dev ens18 proto static
10.10.0.0/24 dev ens18 proto kernel scope link src 10.10.0.9

# Client
ens18  UP  10.10.0.10/24
default via 10.10.0.1 dev ens18 proto static
10.10.0.0/24 dev ens18 proto kernel scope link src 10.10.0.10
```

**Result.** Both guests retained their static address and VyOS default route after reboot; `ica-server`
and `ica-client` connected. Proxmox's route table showed the lab route via VyOS on `vmbr0`; both
four-packet pings returned with `0% packet loss`. I did not make that Proxmox route persistent or test
it after a host restart.

VyOS's current DHCP configuration confirms the pool starts after the static guest assignments. The
MikroTik static-lease change was made in its DHCP Server interface, not in a shell; no screenshot or
timestamp was retained. The current VyOS config records the resulting DHCP values:

```text
service dhcp-server ... option default-router 10.10.0.1
service dhcp-server ... option name-server 10.10.0.1
service dhcp-server ... range 0 start <DHCP_POOL_START_AFTER_STATIC>
service dhcp-server ... range 0 stop <DHCP_POOL_END>
```

Sanitized output pattern:

```text
ens18  UP  <VM_LAB_IP>/24
default via 10.10.0.1 dev ens18
10.10.0.0/24 via <VYOS_WAN_IP> dev vmbr0
4 packets transmitted, 4 received, 0% packet loss
```

### 2. SSH keys in both directions

**Client → Server.** I created a separate RSA key on Client and installed its public half in the Server
account. The first SSH session succeeded; the private key remained on Client.

These are Lab 4 directional keys. The recorded output does not compare the installed key's fingerprint
with the Lab 1 key, so I do not claim that N04-09's “TP01 key” wording is met by the fingerprint
requirement; the instructor-approved RSA exception applies to the key type, not automatically to key
identity.

```bash
# Ubuntu Client
ssh-keygen -t rsa -f ~/.ssh/client_to_server_rsa
ssh-copy-id -i ~/.ssh/client_to_server_rsa.pub vladni@10.10.0.9
ssh -i ~/.ssh/client_to_server_rsa vladni@10.10.0.9 true
```

**Server → Client (optional reverse direction).** The first `ssh-copy-id` attempts failed: password
authentication was not taking effect after the Client config edit, and the Client had not accepted the
new public key. I checked `sshd -t` and `sshd -T`, reloaded the Client SSH service, then repeated
`ssh-copy-id` with the target included. The key copy and a new key-authenticated session succeeded.
One earlier `ssh-copy-id` invocation omitted the host and printed its usage; it made no change.

The failed reverse attempts printed `Permission denied (publickey,password)` and then
`Permission denied (publickey)`. After the Client SSH service reload, `ssh-copy-id` reported
`Number of key(s) added: 1`; the next key-authenticated SSH command opened a Client shell successfully.

```bash
# Ubuntu Server
ssh-keygen -t rsa -f ~/.ssh/server_to_client_rsa
ssh-copy-id -i ~/.ssh/server_to_client_rsa.pub user01@10.10.0.10
ssh -i ~/.ssh/server_to_client_rsa user01@10.10.0.10 true

# Ubuntu Client: check syntax and reload after its SSH config edit
sudo sshd -t
sudo systemctl reload ssh.service
```

I also checked the key and account permissions. The supplied output showed mode `700` for Client's
`.ssh` directory and `600` for its private key; on Server the home directory was `750`, `.ssh` was
`700`, and `authorized_keys` was `600`, owned by the matching account. The private key itself is not
included here.

```bash
# Ubuntu Client
stat -c '%a %n' ~/.ssh ~/.ssh/client_to_server_rsa

# Ubuntu Server
stat -c '%a %U:%G %n' "$HOME" "$HOME/.ssh" "$HOME/.ssh/authorized_keys"
```

Sanitized results:

```text
700 <client-home>/.ssh
600 <client-home>/.ssh/client_to_server_rsa
750 <server-user>:<server-user> <server-home>
700 <server-user>:<server-user> <server-home>/.ssh
600 <server-user>:<server-user> <server-home>/.ssh/authorized_keys
```

The host-key prompts were accepted during these attempts, but I did not compare the fingerprints out of
band. No host fingerprints, private keys or passwords are included here.

The supplied snapshots from both guests also showed no failed systemd units:

```bash
systemctl --failed --no-pager
```

```text
0 loaded units listed.
```

These are the provided baseline results; they were not repeated after the final Lab 4 SSH and UFW changes.

### 3. DNS: add VyOS records and a Client search domain

**Problem.** Client could reach Server by numeric address, but `resolvectl query ubuntu-server` and
`getent hosts ubuntu-server` did not resolve its short name. The resolver had no search domain.

Before the fix, the Client output was:

```text
ubuntu-server: resolve call failed: No appropriate name servers or networks for name found

getent hosts ubuntu-server
# no output
```

**VyOS check and change.** DNS forwarding already listened on the lab gateway, allowed queries from the
lab subnet, and DHCP advertised VyOS as DNS server. I added two authoritative A records:

```text
show configuration commands | match "service dns forwarding"
show configuration commands | match "service dhcp-server"
configure
set service dns forwarding authoritative-domain lab.home.arpa records a ubuntu-server address 10.10.0.9
set service dns forwarding authoritative-domain lab.home.arpa records a ubuntu-client address 10.10.0.10
compare
commit
save
exit
```

`compare` showed the two new records under `lab.home.arpa`. `commit` and `save` completed without an
error. The records point to Server at `10.10.0.9` and Client at `10.10.0.10`.

Sanitized `compare` result:

```text
[service dns forwarding]
+ authoritative-domain lab.home.arpa {
+     records {
+         a ubuntu-client { address "10.10.0.10" }
+         a ubuntu-server { address "10.10.0.9" }
+     }
+ }
```

Current read-only verification from VyOS showed:

```text
service dns forwarding allow-from 10.10.0.0/24
service dns forwarding authoritative-domain lab.home.arpa records a ubuntu-client address 10.10.0.10
service dns forwarding authoritative-domain lab.home.arpa records a ubuntu-server address 10.10.0.9
service dns forwarding listen-address 10.10.0.1
service dns forwarding name-server 1.1.1.1
service dns forwarding name-server 8.8.8.8
service dhcp-server ... option default-router 10.10.0.1
service dhcp-server ... option name-server 10.10.0.1
service dhcp-server ... range 0 start <DHCP_POOL_START_AFTER_STATIC>
service dhcp-server ... range 0 stop <DHCP_POOL_END>
```

This verifies the records and that the DHCP pool begins after the static guest addresses. The query was
`show configuration commands | match "service dns forwarding"` and the corresponding
`service dhcp-server` match; the pool and records were already present in the saved VyOS configuration.

**Client change and verification.** I backed up the existing Netplan file and added
`lab.home.arpa` under `nameservers.search`, leaving the static address, default route and DNS server
unchanged.

```bash
sudo cp /etc/netplan/00-installer-config.yaml /etc/netplan/00-installer-config.yaml.bak
sudo vim /etc/netplan/00-installer-config.yaml
sudo netplan generate
sudo netplan try
resolvectl status
resolvectl query ubuntu-server.lab.home.arpa
resolvectl query ubuntu-server
getent hosts ubuntu-server
```

`netplan generate` returned without an error. `netplan try` warned that `systemd-networkd` was not
running, fell back to restarting it, and offered a timed confirmation; I accepted the configuration.
Afterward, `resolvectl status` listed `lab.home.arpa`, and both the fully qualified and short Server
names resolved to its lab address. `getent hosts` returned the Server name and address.

The warning shown during `netplan try` was:

```text
systemd-networkd is not running, output might be incomplete.
Failed to reload network settings: Unit dbus-org.freedesktop.network1.service not found.
Falling back to a hard restart of systemd-networkd.service
Changes will revert in 116 seconds
Configuration accepted.
```

Sanitized output after the fix:

```text
Current DNS Server: 10.10.0.1
DNS Domain: lab.home.arpa
ubuntu-server: 10.10.0.9
Information acquired via protocol DNS
```

**SSH host-key hiccup.** The first BatchMode connection by the new DNS name returned
`Host key verification failed`. The name was not yet in Client's `known_hosts`, and BatchMode cannot
prompt for acceptance. I compared the displayed key with the one already trusted for the Server address,
accepted the matching key for the DNS name, and retried. The same key-authenticated SSH command then
succeeded; this was a host identity prompt, not a bad user key.

The retry returned exit status `0` and no output:

```bash
ssh -i ~/.ssh/client_to_server_rsa -o BatchMode=yes vladni@ubuntu-server true
```

### 4. SSH forwarding concepts checked

I also compared the OpenSSH version reported by the client, the installed Ubuntu package and the
repository candidate. On both guests, installed and candidate versions matched:

```bash
ssh -V
dpkg-query -W -f='${binary:Package} ${Version}\n' openssh-server
apt-cache policy openssh-server
```

```text
OpenSSH_10.2p1 Ubuntu-2ubuntu3.8, OpenSSL 3.5.5 27 Jan 2026
openssh-server 1:10.2p1-2ubuntu3.8
Installed: 1:10.2p1-2ubuntu3.8
Candidate: 1:10.2p1-2ubuntu3.8
```

The OpenSSH upstream version is `10.2p1`; Ubuntu's package revision is `1:10.2p1-2ubuntu3.8`.
The package policy showed the installed candidate in Ubuntu's `resolute-updates` and
`resolute-security` repositories; the base `resolute` repository carried `1:10.2p1-2ubuntu3`.
APT's candidate matched the installed revision. This records the configured source and package state,
not an independent review of a particular security advisory. I checked the listener and the Mac's
effective client setting:

```bash
sudo ss -lntp
ssh -G ica-server | grep -i forwardagent
```

SSH was listening on TCP/22 over IPv4 and IPv6; the only other listed listeners were the local
systemd-resolved DNS sockets. The Mac client reported `forwardagent no`. UFW controls which remote
sources can reach the wildcard SSH listener.

- `ssh -A` forwards access to the local SSH agent for that session. A remote user with access to the
  forwarded agent may request signatures; it does not copy the private key. Use it only with a trusted host.
- `ssh -J` connects through a jump host to another destination; it is not agent forwarding.
- `restrict` in an `authorized_keys` entry disables agent, port and X11 forwarding, PTY allocation, and
  `~/.ssh/rc` for that key.

My `ssh -A` attempt asked for a password, so it proved only that an SSH login was attempted, not that
agent forwarding worked. References: [OpenSSH `ssh`](https://man.openbsd.org/ssh.1),
[OpenSSH `authorized_keys`](https://man.openbsd.org/sshd.8).

### 5. UFW: allow the required SSH paths

**Problem.** MacBook SSH reached Server, but Client-to-Server SSH timed out. The Server log showed
different sources for MacBook management traffic and Client lab traffic. At that point Server allowed
SSH only from the management LAN. Client's UFW was initially inactive.

**Server: inspect, preview, then enable.** The command output showed UFW inactive at first; the preview
printed a proposed TCP/22 rule and changed nothing. I then added the management rule, set the defaults,
and enabled UFW. The first outgoing-policy command was mistyped and rejected; I immediately ran the
correct command.

```bash
sudo ufw status numbered
sudo ufw status verbose
sudo ufw --dry-run allow proto tcp from <MANAGEMENT_LAN_CIDR> to any port 22
sudo ufw allow proto tcp from <MANAGEMENT_LAN_CIDR> to any port 22
sudo ufw default deny incoming
sudo default allow outgoing                 # typo; rejected, no change
sudo ufw default allow outgoing             # corrected command
sudo ufw enable
sudo ufw status verbose
sudo ufw status numbered
```

The final output at that stage was `Status: active`, `Default: deny (incoming), allow (outgoing)`,
with TCP/22 allowed from the management LAN. Later privileged inspection and the self-check confirmed
that the Server also allows SSH from the lab subnet. The exact time when that additional rule was
entered is not recorded; the current `ufw show added` output below confirms the configured command.
The MacBook-to-Server SSH check succeeded; Client-to-Server continued to time out until the lab-subnet
rule was present.

The active policy output at that stage:

```text
Status: active
Logging: on (low)
Default: deny (incoming), allow (outgoing), disabled (routed)
22/tcp  ALLOW IN  <MANAGEMENT_LAN_CIDR>
```

The enable step prompted about potentially disrupting SSH. I confirmed from the open session, answered
`y`, and UFW reported `Firewall is active and enabled on system startup`.

Before adding the rule, `sudo ufw status numbered` and `sudo ufw status verbose` both returned
`Status: inactive`.

**Client: keep both management and lab access.** UFW initially reported `Status: inactive`. I added
SSH rules for the observed management source and lab subnet before setting the defaults and enabling
the firewall. Values are replaced with placeholders in this public note.

```bash
sudo ufw status
sudo ufw show added
sudo ufw allow proto tcp from <MANAGEMENT_HOST_CIDR> to any port 22
sudo ufw allow proto tcp from 10.10.0.0/24 to any port 22
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw enable
sudo ufw status verbose
sudo ufw status numbered
```

The resulting Client policy was active, denied incoming by default, allowed outgoing, and had SSH
rules for the management host and lab subnet. MacBook-to-Client and Server-to-Client key logins worked.
After the Server lab-subnet rule was present, Client-to-Server key login worked too. I did not record a
controlled denied-path test after the final rules were installed. Recovery is available through the
Proxmox console; from there, `sudo ufw status numbered` shows the rules and `sudo ufw disable` temporarily
turns UFW off. See [Ubuntu Server firewall documentation](https://ubuntu.com/server/docs/security-firewall/).

The rule-add commands each printed `Rules updated`; enabling UFW reported
`Firewall is active and enabled on system startup`.

The current configured commands, returned by `sudo ufw show added`, are:

```text
# Server
ufw allow from <MANAGEMENT_LAN_CIDR> to any port 22 proto tcp
ufw allow from 10.10.0.0/24 to any port 22 proto tcp

# Client
ufw allow from <MANAGEMENT_HOST_CIDR> to any port 22 proto tcp
ufw allow from 10.10.0.0/24 to any port 22 proto tcp
```

Current `sudo ufw status verbose` on both guests returned `Status: active` and
`Default: deny (incoming), allow (outgoing), disabled (routed)`. These are current-state command outputs;
the Server lab-rule's original entry time was not captured.

The course step says to allow SSH only from the lab network. My final rules also allow the MacBook's
management path, because it reaches the guests from a different network. This is a deliberate access
path exception; the management network details remain private. The final state is therefore not
“lab subnet only.”

### 6. Pytest wrapper setup

I copied the example target and settings files to ignored local files, filled the Server and Client
settings, created a virtual environment and installed the project requirements:

```bash
cp config/targets.example.toml config/targets.toml
cp config/kontrollsatted.example.conf config/server.conf
cp config/kontrollsatted.example.conf config/client.conf
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

The first checks ran without privilege. Both scripts exited successfully, but WARN lines showed that
ordinary SSH users could not inspect UFW/`sshd` state; the Client probe also did not select its custom
private key. I added an opt-in `--sudo-check` for only the read-only privileged probes. It reads the
target password from the ignored `.env`; the script still runs as the ordinary SSH account. No
password is written to output or notes.

```bash
.venv/bin/pytest remote --target server --lab 4 -k network-firewall -q
.venv/bin/pytest remote --target client --lab 4 -k network-firewall -q
.venv/bin/pytest remote --target server --lab 4 -k network-firewall --sudo-check -q
.venv/bin/pytest remote --target client --lab 4 -k network-firewall --sudo-check -q
```

The unprivileged runs returned Server `PASS=16, WARN=5` and Client `PASS=16, WARN=4`; they could not
read UFW or effective `sshd` settings. The remaining SSH WARNs were in the probe design: Client now
uses the private key paired with its configured public-key path; Server reports that Client-to-Server
access is checked from the workstation instead of trying an irrelevant self-login.

### 7. Server SSH hardening: commands and result

**Problem.** The effective settings showed password authentication and agent forwarding enabled. I
kept an SSH session open and checked the drop-ins. The earlier `50-cloud-init.conf` set
`PasswordAuthentication yes`; the later `99-key-only.conf` set `no`, but OpenSSH used the first value.
The `sudo` password was passed separately and was not recorded.

Effective settings before the fix:

```text
passwordauthentication yes
allowagentforwarding yes
/etc/ssh/sshd_config.d/50-cloud-init.conf: PasswordAuthentication yes
/etc/ssh/sshd_config.d/99-key-only.conf: PasswordAuthentication no
```

**Backup, early drop-in, validation and reload** were run in a privileged shell on Server:

```bash
backup=/root/ica0001-ssh-backup-20261218
install -d -m 700 "$backup"
cp -a /etc/ssh/sshd_config "$backup/"
cp -a /etc/ssh/sshd_config.d "$backup/"
printf '%s\n' 'PasswordAuthentication no' 'AllowAgentForwarding no' \
  > /etc/ssh/sshd_config.d/00-ica0001-lab.conf
chmod 644 /etc/ssh/sshd_config.d/00-ica0001-lab.conf
sshd -t
sshd -T | grep -Ei '^(passwordauthentication|allowagentforwarding|permitrootlogin)'
systemctl reload ssh.service
systemctl is-active ssh.service ssh.socket
```

`sshd -t` exited without an error. Effective settings and service state:

```text
permitrootlogin prohibit-password
passwordauthentication no
allowagentforwarding no
active
active
Backup saved: /root/ica0001-ssh-backup-20261218
```

After reload, I opened a new MacBook connection and ran both remote checks:

```bash
ssh ica-server true && echo 'MacBook-to-Server SSH: OK'
.venv/bin/pytest remote --target server --lab 4 -k network-firewall --sudo-check -q
.venv/bin/pytest remote --target client --lab 4 -k network-firewall --sudo-check -q
```

The new SSH connection returned `MacBook-to-Server SSH: OK`. Both check summaries:

```text
Server: Kokku: PASS=22 WARN=0 FAIL=0
Client: Kokku: PASS=20 WARN=0 FAIL=0
1 passed
1 passed
```

The Client self-check connects to Server with its configured key. The Server self-check reports
`INFO`: Client-to-Server is checked from the workstation, so Server does not attempt a self-login.
Final configuration and connection checks:

```text
sshd -t: exit 0
passwordauthentication no
allowagentforwarding no
permitrootlogin prohibit-password
ssh.service: active
ssh.socket: active
MacBook-to-Server SSH: OK
```

Passwords, private keys, management addresses and key fingerprints were not copied into these notes.


## Checks and results (Kontrollimine)

<!-- working:start -->
| Stage | Commands | Result |
|---|---|---|
| Static network and route | Proxmox: <code>ip route show</code>, <code>ip route add &lt;LAB_CIDR&gt; via &lt;VYOS_WAN_IP&gt;</code>, <code>ping -c 4</code>. Guests: <code>netplan generate</code>, <code>netplan apply</code>, <code>ip route</code>. | Proxmox's route points through VyOS; both recorded four-packet pings had 0% loss. Server and Client retained their static addresses and default route after reboot. Proxmox route persistence is unverified. |
| VyOS DNS and Client search domain | VyOS: inspect, <code>configure</code>, add two A records, <code>compare</code>, <code>commit</code>, <code>save</code>. Client: <code>netplan generate</code>, <code>netplan try</code>, <code>resolvectl query</code>, <code>getent hosts</code>. | The initial short-name query failed. After the changes, FQDN and short name resolved; <code>netplan try</code> displayed the networkd fallback warning and was accepted. |
| UFW | Both guests: <code>ufw status verbose</code>, <code>ufw show added</code>, then self-check with <code>--sudo-check</code>. | Current rules allow SSH from each VM's required management source and the lab subnet. Defaults are deny incoming and allow outgoing. Both UFW checks pass. Current allow commands are captured in §5; the Server rule's original timestamp was not retained. |
| SSH and key paths | <code>sshd -t</code>, selected <code>sshd -T</code> values, <code>systemctl is-active ssh.service ssh.socket</code>; new MacBook and Client key logins. | Server key access still works; password authentication and agent forwarding are disabled. Client-to-Server and Server-to-Client key tests pass. |
| Failed units | Supplied <code>systemctl --failed --no-pager</code> output from both guests. | Both snapshots showed <code>0 loaded units listed</code>; this was not repeated after the final Lab 4 changes. |
| Final Lab 4 self-check | <code>.venv/bin/pytest remote --target server --lab 4 -k network-firewall --sudo-check -q</code>; same command with <code>--target client</code>. | Server: <strong>PASS=22, WARN=0, FAIL=0</strong>; Client: <strong>PASS=20, WARN=0, FAIL=0</strong>. Pytest reported <code>1 passed</code> for each VM. |
| Local validation | <code>.venv/bin/pytest tests/test_runner.py -q -k 'not real_course_script'</code>; <code>bash -n</code>; <code>git diff --check</code>. | <code>31 passed, 1 deselected</code>; shell syntax and diff checks passed. The deselected fake-SSH test has a known macOS wait/PID issue unrelated to the VM checks. |

<!-- working:end -->
## Evidence

| File | What it proves | What it does not prove |
|---|---|---|
| No separate evidence files created. Commands and summarized outputs are recorded in this note; runner output is stored in ignored `results/`. | Records static addressing and routes, VyOS DNS, UFW rules, SSH key access, and final self-checks. | `ss -lntp` confirms a listener, but no separate local TCP connect test was recorded. No controlled denied-path or backup-restore test was run. Host-key fingerprints were not compared out of band. Proxmox route persistence after host restart and full checks after the final reboot are unverified. |

## Problems and fixes

| Problem I saw | What fixed it | Where the command trail is |
|---|---|---|
| `ica-server` stopped connecting after Server got a new DHCP address. | Static guest addresses, updated SSH alias, DHCP pool moved beyond those addresses. | §1 |
| Proxmox could not reach the VMs through the lab subnet. | Reserved VyOS WAN address in the MikroTik DHCP Server, then added a Proxmox route through VyOS. | §1 |
| Server-to-Client key copy failed; the first command also omitted its target. | Reloaded Client SSH after its config edit, then reran `ssh-copy-id` with the host and checked a new key login. | §2 |
| Client could not resolve `ubuntu-server`. | Added VyOS A records and the Client Netplan search domain; accepted the timed Netplan trial and checked DNS again. | §3 |
| BatchMode SSH by the new DNS name stopped at host-key verification. | Compared with the already trusted Server key, accepted the matching name entry, retried successfully. | §3 |
| Client-to-Server SSH timed out after UFW was enabled. | Confirmed the source networks and current rules; allowed the lab subnet on Server. | §5 |
| Server self-check warned about password login and agent forwarding. | Found the earlier cloud-init drop-in took precedence, backed up SSH config, added an earlier hardening drop-in, validated and reloaded. | §7 |
| Self-check SSH WARNs remained despite manual key access. | Client probe now selects its configured key; Server skips the irrelevant self-login probe. | §6 and final checks |

## What I learned

- IP routing and DNS are separate: a working numeric route does not make a short hostname resolvable.
- SSH public keys work in one direction at a time; each destination account needs the corresponding public key.
- Firewall rules must account for the actual source network. MacBook management traffic and Client lab traffic reached Server from different networks.
- Check the effective SSH configuration with `sshd -T`; a later-looking drop-in may lose because an earlier file sets the same option first.
- A passing Pytest process only says the script exited successfully. Read WARN lines and supply privilege only to checks that need it.
- `ssh -A` needs a trusted-host decision; a password-based SSH login does not demonstrate that agent forwarding worked.

## Conclusion (Järeldus)

The Server and Client retain their addresses, DNS resolves the Server name, and the intended SSH paths
work through UFW. Server permits key login but rejects password authentication and agent forwarding.
Both final Lab 4 self-checks pass with no WARN or FAIL. Proxmox's route is active now; persistence after
a Proxmox restart has not been verified.
