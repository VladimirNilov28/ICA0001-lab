# Lab 4 – Network, firewall and SSH

> Guide: [guide.md](guide.md) · Evidence: [evidence/](evidence/)
> Checks marked "2026-12-18" were run that day. Items recorded earlier and not repeated are marked as such.
> Placeholders: `<admin-user>` server account, `<client-user>` workstation account, `<mgmt-lan>` management network,
> `<mgmt-host>` management machine. Lab-subnet addresses (10.10.0.0/24) stay because the criteria need them.

## Goal (Eesmärk)

Give the workstation a persistent network path to the server, protect the server with a host firewall, and use SSH key
login so that a mistake never locks me out. The risky part is SSH and UFW: I kept a second session open the whole time
and used `netplan try` where it was possible.

## VM(s)

| VM | Role | Address | Notes |
|---|---|---|---|
| `ubuntu-server` | server (accepts SSH) | 10.10.0.9/24, static | Ubuntu 26.04.1 LTS, UEFI |
| `ubuntu-client` | workstation (initiates) | 10.10.0.10/24, static | Ubuntu 26.04.1 LTS, UEFI |
| VyOS | router and DNS for the lab | 10.10.0.1 | DNS records `ubuntu-server`, `ubuntu-client` under `lab.home.arpa` |

## Traffic path

```mermaid
flowchart LR
    MAC[MacBook<br/>management host] -->|SSH TCP 22 via Tailscale route| SRV[ubuntu-server 10.10.0.9]
    CLI[ubuntu-client 10.10.0.10] -->|SSH TCP 22, key login| SRV
    SRV -.->|reverse key login| CLI
    SRV --- UFW[UFW: allow TCP 22 from mgmt and 10.10.0.0/24, deny other incoming]
```

## Configuration and actions (Teostatud seadistused ja muudatused)

### 1. Static addresses (Netplan)

Both guests use one Netplan file for `ens18` with a static address, the VyOS default route and VyOS as DNS.
I saved a copy of the original file before editing (on the server under `/root/`, name recorded earlier).

Server (`/etc/netplan/00-installer-config.yaml`, relevant part):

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
      set-name: ens18
  version: 2
```

Workstation: the same, with `10.10.0.10/24`, `dhcp6: false` and `search: [lab.home.arpa]`.

I ran `sudo netplan generate` and `sudo netplan apply` on the server. On the workstation I used `sudo netplan try` for the search-domain change,
because `netplan try` rolls back on its own if I do not confirm. It printed that `systemd-networkd` was not running, restarted it and
asked for confirmation; I accepted.

Check on 2026-12-18:

- Server: `ens18` UP, `10.10.0.9/24`, default via `10.10.0.1` (proto static).
- Workstation: `ens18` UP, `10.10.0.10/24`, default via `10.10.0.1` (proto static).
- Workstation has two other Netplan files: `00-installer-config.yaml.bak` (not read by Netplan) and
  `01-network-manager-all.yaml`, which sets `renderer: NetworkManager` for the whole system. Check on 2026-12-18:
  NetworkManager manages `ens18` through the connection `netplan-ens18`; `networkctl` reports the same link as unmanaged
  for systemd-networkd. So NetworkManager is the active renderer for this interface.

### 2. Name resolution (VyOS DNS)

The short name `ubuntu-server` did not resolve from the workstation. The VyOS DNS forwarder already listened on the lab gateway
and allowed the lab subnet. I added two authoritative A records under `lab.home.arpa` and committed them on VyOS:

```text
set service dns forwarding authoritative-domain lab.home.arpa records a ubuntu-server address 10.10.0.9
set service dns forwarding authoritative-domain lab.home.arpa records a ubuntu-client address 10.10.0.10
```

Check on 2026-12-18 from the workstation: `resolvectl status` shows `Current DNS Server: 10.10.0.1` and domain `lab.home.arpa`;
`ubuntu-server.lab.home.arpa` resolves to `10.10.0.9`. On the server, `getent hosts ubuntu-server` returns `127.0.1.1`
from the system's own `/etc/hosts` entry. That is the normal Ubuntu mapping for the local host name, not a DNS fault.

### 3. SSH keys in both directions

- Workstation → server: an Ed25519 key pair on the workstation (`id_ed25519_ica0001`), public part in the server account's `authorized_keys`.
- Server → workstation: an RSA key pair, public part in the workstation account's `authorized_keys`. The criteria do not cover this direction.

The first workstation key was RSA, approved verbally by the instructor. On 2026-12-18 I replaced it with Ed25519, which is what criterion N04-09 names. The RSA key was removed from `authorized_keys`, and the old key pair was moved out of `~/.ssh`.

Check on 2026-12-18 from a new session:

```text
Workstation -> server, key login, TCP 22: SSH_OK from ubuntu-server as <admin-user>
Server -> workstation, key login: REV_OK from ubuntu-client as <client-user>
MacBook -> server, key login: MAC_SSH_OK
```

Permissions: `/home/<admin-user>` 750, `~/.ssh` 700, `authorized_keys` 600 on the server. On the workstation the same
pattern for `<client-user>`. Only the public key is in `authorized_keys`; private keys stay in `~/.ssh`.

The first attempts at `ssh-copy-id` failed with `Permission denied (publickey,password)`. I did not pin down the exact cause;
the key was not yet accepted by the workstation. I checked `sshd -t` and `sshd -T`, reloaded the service and
ran `ssh-copy-id` again with the host included. That worked. The first BatchMode login by the new DNS name stopped at
`Host key verification failed`; I compared the key with the one already trusted for the server IP and accepted it.

### 4. SSH server hardening (server only)

The server had `PasswordAuthentication yes` in `50-cloud-init.conf`. In OpenSSH the first value read wins, so my
`99-key-only.conf` (`no`) was ignored. I created `00-ica0001-lab.conf`, which loads first:

```text
PasswordAuthentication no
AllowAgentForwarding no
```

Then `sshd -t` (exit 0) and `systemctl reload ssh.service`. I backed up `sshd_config` and `sshd_config.d` first.
I kept an SSH session open and logged in again from the Mac before closing it.

Check on 2026-12-18 (`sshd -T`, server):

```text
port 22
permitrootlogin prohibit-password
pubkeyauthentication yes
passwordauthentication no
allowagentforwarding no
```

**The workstation is hardened too (2026-12-18).** Before the change `sshd -T` on the workstation showed `passwordauthentication yes`
and `allowagentforwarding yes`. I added `/etc/ssh/sshd_config.d/00-ica0001-lab.conf` with the same two lines as the server,
ran `sshd -t` (exit 0) and reloaded the service. After that `sshd -T` shows `passwordauthentication no` and
`allowagentforwarding no`. A new key login from the MacBook worked immediately afterwards. I kept the backup of
`sshd_config` and `sshd_config.d` under `/root/` on the workstation. Output: [evidence/04-client-hardening-2026-12-18.txt](evidence/04-client-hardening-2026-12-18.txt).

### 5. UFW

Server: `ufw default deny incoming`, `ufw default allow outgoing`, then two rules for SSH:

```text
ufw allow from <mgmt-lan> to any port 22 proto tcp    # my Mac reaches the server from the management network
ufw allow from 10.10.0.0/24 to any port 22 proto tcp  # lab subnet
ufw enable
```

Check on 2026-12-18: `Status: active`, `Default: deny (incoming), allow (outgoing), disabled (routed)`, and the two rules above.

Workstation: the same policy, with rules for `<mgmt-host>` and `10.10.0.0/24`. Check on 2026-12-18: active, same defaults.

The lab criteria say "SSH only from the lab network". I also allow the management host, because my Mac reaches the VMs
from another network. That is a deliberate exception and I document it here.

### 6. OpenSSH version and package source

```text
ssh -V                                        OpenSSH_10.2p1 Ubuntu-2ubuntu3.8, OpenSSL 3.5.5
dpkg-query openssh-server                     1:10.2p1-2ubuntu3.8
apt-cache policy openssh-server               installed = candidate = 1:10.2p1-2ubuntu3.8 (resolute-updates)
```

Upstream version is 10.2p1. Ubuntu's package revision is `2ubuntu3.8`. Security status comes from the Ubuntu package revision,
not from the upstream number alone. I checked the advisory for this revision on 2026-12-18 (see M04-11 in the checks table).

### 7. SSH forwarding (concepts, checked)

- `ssh -A` forwards access to my local agent for that session. A user with root on the server can use that socket while
  the session lasts. It does not copy the private key. I use it only with trusted hosts.
- `ssh -J` (jump host) connects through a bastion to a target without forwarding the agent. It is the better choice when I
  need a second hop.
- `restrict` in `authorized_keys` disables agent and port forwarding, PTY and `~/.ssh/rc` for that key.

`ssh -G ica-server` on the Mac reports `forwardagent no`. The restrict behaviour itself I tested on a temporary key (M04-10 below).

## Third source network (M04-05)

On 2026-12-18 I created a test source outside the networks the server's UFW allows (10.10.0.0/24 and <mgmt-lan>):

- Proxmox bridge `vmbr2` with no physical port, address `172.16.99.1/24`, added to `/etc/network/interfaces` (backup on the
  host). `ip_forward` was already on.
- VM 103 `alpine-source`: Alpine Linux 3.23.8 cloud image (SHA-512 checked against the published value), 1 vCPU,
  512 MiB, address `172.16.99.10/24`, gateway `172.16.99.1`. After the test I removed the VM (purge) and the bridge `vmbr2`.

Results and the reasoning are in the M04-05 row of the checks table and in the evidence file.

## Checks and results (Kontrollimine)

### Course self-check (repo copy, with `--sudo-check` for privileged reads)

| Target | Result (2026-12-18) |
|---|---|
| server | PASS 22, WARN 0, FAIL 0 |
| client | PASS 20, WARN 0, FAIL 0 |

Without `--sudo-check` the same copy reports WARN for UFW and `sshd` (a normal user cannot read them). Those WARN lines
are the reason I use the privileged read. The adapted script differs from the course original in four places:
`run_privileged` for `ufw` and `sshd` (only with `--sudo-check`); `ROLE=server` prints INFO instead of a self-login test;
the workstation uses its own key file (`-i`); and that key condition accepts `ROLE=workstation` as well as `ROLE=client`.
The last change was needed because the Lab 1 check requires `ROLE=workstation`, and with `ROLE=client` removed the key
from the Lab 4 check, which then failed (see Problems and fixes). Original run, unprivileged, 2026-12-18: server PASS 16 / WARN 5,
client PASS 16 / WARN 4.

### Criteria N04 (script and manual, read-only checks 2026-12-18)

| ID | Check | Result |
|---|---|---|
| N04-01 | Lab interface exists | `ens18` UP on both |
| N04-02 | Address and prefix | `10.10.0.9/24` (server), `10.10.0.10/24` (workstation) |
| N04-03 | Route | `ip route get 10.10.0.9` from the workstation uses `ens18` with source `10.10.0.10` |
| N04-04 | Name resolution | `ubuntu-server.lab.home.arpa` → `10.10.0.9` from the workstation (VyOS DNS) |
| N04-05 | OpenSSH server installed and running | Yes, active and enabled on both |
| N04-06 | `sshd -t` exit 0 | Exit 0 on both |
| N04-07 | Listener on the SSH port | `0.0.0.0:22` and `[::]:22` on both |
| N04-08 | Root login | `permitrootlogin prohibit-password` on both |
| N04-09 | Workstation key in `authorized_keys` | Yes, the Ed25519 key of `<client-user>` on the server (2026-12-18). The old RSA key is refused |
| N04-10 | Ownership and modes | Home 750, `.ssh` 700, `authorized_keys` 600, owner = account |
| N04-11 | UFW active, default deny incoming | Yes, both |
| N04-12 | SSH rule with source, TCP, port | Server: `22/tcp ALLOW IN 10.10.0.0/24`, plus management. Workstation: same pattern |
| N04-13 | Local TCP answers | `timeout 3 bash -c '</dev/tcp/127.0.0.1/22'` opens on both |
| N04-14 | Unexpected failed units | 0 loaded failed units on both |
| N04-15 | OpenSSH package full version and candidate | Shown in section 6 |
| N04-16 | Effective `AllowAgentForwarding` on the server | `no` on the server; `no` on the workstation too after the change (2026-12-18) |

### Manual criteria M04

| ID | Check | Result |
|---|---|---|
| M04-01 | Network diagram matches the current state | Diagram above, checked against `ip route` and `ufw status` on 2026-12-18 |
| M04-02 | Host key trust compared out of band | **NOT RUN.** Requires the Proxmox console and a fingerprint from the VM. I accepted the keys over SSH earlier |
| M04-03 | Test from a new session on the workstation | Done 2026-12-18 (SSH_OK, new session, key) |
| M04-04 | Allowed path works from the workstation | TCP 22 opens, key SSH succeeds (2026-12-18) |
| M04-05 | Denied path | Two tests. (1) Port-based: from the workstation, TCP 80 on the server times out while TCP 22 on the same route succeeds; UFW logged the TCP 80 drops (7 entries with SRC=10.10.0.10 DPT=80). (2) Source-based, 2026-12-18: a third network (Proxmox bridge vmbr2, 172.16.99.0/24, VM 103 Alpine) cannot open TCP 22 or 80 on the server. The SYN never reaches the server. The drop point is the VyOS router: its WAN-to-LAN chain NAME_OUTSIDE-IN accepts only the Proxmox LAN address and drops the rest (24 packets dropped, 207 accepted from the Proxmox address). So this is a source-based denial at the router, not at UFW. Evidence: [04-third-source-test-2026-12-18.txt](evidence/04-third-source-test-2026-12-18.txt), [04-vyos-drop-point-2026-12-18.txt](evidence/04-vyos-drop-point-2026-12-18.txt) |
| M04-06 | Way back | Backups checked on copies (2026-12-18): saved server `sshd_config` passes `sshd -t -f`, saved workstation `sshd_config` passes too, Netplan backups parse as YAML, live server config equals its saved copy. I did not restore a live file, so this shows the backups are usable, not a full restore drill. Output: [evidence/04-restore-test-2026-12-18.txt](evidence/04-restore-test-2026-12-18.txt) |
| M04-07 | Fault diagnosis | Described in Problems and fixes |
| M04-08 | Evidence safety | Evidence here is sanitized (placeholders, no keys, no passwords) |
| M04-09 | `ssh -A` risk | Explained in section 7 |
| M04-10 | Restrict key test | Done 2026-12-18 with a temporary key, then removed. The normal command works; `ssh -A` gives no agent socket on the server; local port forwarding is refused (`administratively prohibited`), so no data reaches the tunnel; pty allocation is refused. Output: [evidence/04-restrict-key-test-2026-12-18.txt](evidence/04-restrict-key-test-2026-12-18.txt) |
| M04-11 | Package version reading | Section 6. Advisory check (2026-12-18): USN-8928-1 (14 Oct 2026) fixes several OpenSSH CVEs, among them CVE-2026-106552 (sftp path handling), in `1:10.2p1-2ubuntu3.8`. That is the revision both VMs run, so the fixes are installed |

### Restart check (2026-12-18)

Both VMs were restarted with `systemctl reboot` after all changes, and the checks were run again:

- Addresses and routes: `ens18` static on both, default via `10.10.0.1`.
- SSH: `ssh` active on both; `sshd -t` and effective values unchanged: `passwordauthentication no`,
  `allowagentforwarding no`, `permitrootlogin prohibit-password`.
- UFW: active on both with the same rules.
- Keys: MacBook → server, workstation → server, server → workstation all work.
- Course self-check (pytest, privileged reads): server PASS 22 / 0 / 0, workstation PASS 20 / 0 / 0.

Evidence: `04-post-reboot-summary-2026-12-18.txt`, `04-pytest-after-reboot-*.txt`.
The route on the Proxmox host was also checked after a host restart later the same day (see Lab 1).

## Evidence

| File | What it proves | What it does not prove |
|---|---|---|
| `04-server-readonly-2026-12-18.txt`, `04-client-readonly-2026-12-18.txt` | Addresses, routes, listeners, failed units, UFW and key files on both VMs (2026-12-18) | Persistence after restart |
| `04-server-privileged-readonly.txt`, `04-client-privileged-readonly.txt` | UFW status and rules, `sshd -t`, effective `sshd -T` values, listeners with processes | Anything after the next change |
| `04-client-to-server-allowed.txt` | Workstation reaches server TCP 22 and logs in with the key from a new session | Source-based denial (M04-05) |
| `04-client-to-server-denied-port80.txt` | TCP 80 on the server is dropped (timeout) on the same route | That source-based rules work |
| `04-server-to-client-reverse.txt` | Reverse key login works | |
| `04-pytest-server-sudo-PASS22.txt`, `04-pytest-client-sudo-PASS20.txt` | Adapted course checks with privileged reads pass (2026-12-18, after the fixes above) | Criteria the script does not test (M04-02, M04-05 source-based, restart) |
| `04-client-hardening-2026-12-18.txt` | The workstation SSH change: script output with `sshd -t`, reload and the effective values, plus a new key session | That the change survives a reboot |
| `04-restrict-key-test-2026-12-18.txt` | Restrict key behaves as described in section M04-10, and the key was removed afterwards | Anything beyond these four cases |
| `04-restore-test-2026-12-18.txt` | Saved configs are valid copies (checked on copies, no live restore) | A full restore of a live file |
| `04-third-source-test-2026-12-18.txt` | Connection from a source outside the allowed networks fails; packets stop before the server; UFW log has no entry | That UFW itself would drop it |
| `04-vyos-drop-point-2026-12-18.txt` | VyOS WAN-to-LAN chain accepts only the Proxmox LAN address; default action drops the rest, with counters | Behaviour of UFW for such sources |
| `04-post-reboot-summary-2026-12-18.txt`, `04-pytest-after-reboot-*.txt` | Checks after the restart of both VMs | Host-level behaviour |
| `04-proxmox-route-fix-2026-12-18.txt` | Persistent route corrected to the VyOS WAN address; check after the change | Route after a Proxmox host restart |

## Problems and fixes

| Symptom | Check | Cause | Fix | Re-check |
|---|---|---|---|---|
| Workstation could not resolve `ubuntu-server` | `resolvectl query ubuntu-server` | No search domain, no DNS record | VyOS A records, search domain in Netplan | Resolves to `10.10.0.9` (2026-12-18) |
| Workstation → server SSH timed out after UFW was enabled | `ufw status`, server log | Lab-subnet rule was missing | Added `10.10.0.0/24` rule on the server | Key login works (2026-12-18) |
| Password login still on after `PasswordAuthentication no` | `sshd -T`, `ls /etc/ssh/sshd_config.d/` | Cloud-init drop-in loads first and wins | `00-ica0001-lab.conf` sorts before it | `passwordauthentication no` (2026-12-18) |
| Course check WARN on password and agent forwarding | Course check output | Same as above | Same fix on the server | Server PASS 22 (2026-12-18) |
| Course check WARN "key not reachable" on the workstation | Run output | Script did not pass the lab key with `-i` | Repo copy uses the configured key file | Client PASS 20 (2026-12-18) |
| Key check WARN on the workstation again, after the Lab 1 role change | `pytest remote --target client --lab 4 --sudo-check`, WARN, reproduced twice | Lab 1 needs `ROLE=workstation`; the Lab 4 key condition only matched `ROLE=client`, so no `-i` was passed | Condition accepts both roles | Client PASS 20 (2026-12-18) |

## What I learned

- Routing, DNS, firewall, service and authentication are separate layers. A working ping only proves the route.
- OpenSSH takes the first value of a setting it reads, so the file that sorts first decides.
- A timeout and a refusal mean different things: a firewall drop waits, a closed port answers at once.
- `ssh -A` needs a decision about trust, not only a setting.

## Open items

Done since the earlier version: workstation SSH hardening (N04-16), the restrict-key test (M04-10), the backup check
(M04-06), the Netplan renderer question, the restart check, and the advisory check (M04-11).

1. **M04-02: host key fingerprint not compared out of band.** Needs the Proxmox console: run
   `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` on each VM there and compare it with the fingerprint my Mac trusts.
   I cannot do this over SSH, because that would be the same channel I am checking.
2. **M04-05, source-based denial: done at the router level.** The drop point is VyOS (`NAME_OUTSIDE-IN`). What is still missing: a denial at UFW level for a source outside the allowed networks. The server never receives such packets in this lab design, so UFW is not exercised by this test.
3. **Proxmox route after a host restart: verified** (see Lab 1, open item 2). The lab checks pass afterwards.

## Conclusion (Järeldus)

The lab network works through VyOS. Both VMs have static addresses, names resolve, and key login works in both directions.
Both SSH servers accept only key logins and have agent forwarding off, checked with `sshd -T`, and this still holds after
a restart of both VMs. UFW is active on both with default deny for incoming traffic. The adapted course checks pass with
privileged reads (server 22, workstation 20). The restrict-key behaviour, the backup files and the OpenSSH advisory are
checked. Still open: only the out-of-band host key comparison (M04-02), which needs the Proxmox console. The source-based denial (M04-05) is documented at the router level; the Proxmox route survived a host restart.
