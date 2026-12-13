# Lab 4 guide – Network, firewall and SSH

Course files (local only, `docs/Lab_ICA0001/04/`): `oppijale.pdf`, `04-vork-tulemuur-ja-ssh.pdf` (slides, 47 pages),
`oppematerjal.pdf`, `harjutusulesanded.pdf`, `kontrollkriteeriumid.pdf` (N04-01..16 script, M04-01..11 manual),
`kordamiskusimused.pdf`, `ssh-joonis.jpg` (SSH figure), `04-vork-tulemüür-ja-ssh.sh` (course self-check, now `scripts/checks/04-network-ssh/network-firewall-ssh-check.sh`).
Notes: [notes.md](notes.md). Status and criteria: [tracker](../../ICA0001-tracker.xlsx), sheet `#18 Lab 04 Network SSH`.

## What this lab is for

Give the workstation a justified, persistent network path to the server, protect the server with a host firewall,
and use SSH key authentication so that a mistake always leaves a way back. This is the riskiest lab for locking
yourself out.

## Required outcome (course, paraphrased)

- Show interface, address, route and name resolution; the workstation reaches the server over the lab network.
- Only needed service ports are open on the server; key login works as an ordinary user.
- Explain why `ssh -A` is not a safe default and when `ssh -J` is better; interpret OpenSSH package vs upstream version.
- Restrict password login only after the key and a spare session are verified.
- Tell DNS, route, firewall, service and authentication faults apart.

## Steps, with the purpose of each

1. Draw the traffic path first: source host/IP, destination host/IP, port, service, firewall. *Purpose: M04-01.*
2. Check link and address: `ip -br link`, `ip -br address`. *Purpose: layer by layer, starting at the bottom.*
3. Check route and name resolution separately (`ip route`, `ip route get`, `resolvectl`, `getent hosts`); `ping` alone proves little. *Purpose: N04-03/04.*
4. Make the network persistent with Netplan only after checking the active renderer and files; back up first. *Purpose: N04-02; recoverability.*
5. Validate and apply with a time-limited trial (`netplan try`), especially remotely. *Purpose: automatic rollback.*
6. Install the workstation public key in the right server account; check `~/.ssh` and `authorized_keys` permissions. *Purpose: N04-09/10.*
7. Test key login in a NEW session before restricting passwords; keep one working admin session open. *Purpose: M04-03; no lock-out.*
8. `ssh -G` to confirm agent forwarding is off by default; explain `-A` vs `-J` vs `restrict`. *Purpose: M04-09/10, N04-16.*
9. `ssh -V`, `dpkg-query`, `apt-cache policy` to compare upstream and Ubuntu package versions. *Purpose: M04-11, N04-15.*
10. UFW: default deny incoming, allow SSH only from the lab network; explain each rule. *Purpose: N04-11/12.*
11. Prove the allowed path (`ssh -v`, `ss -lntp`, UFW status) and a denied path (controlled connection attempt). *Purpose: M04-04/05.*
12. Fix a given fault in order: link → IP → route → name → port → service → authentication → application log. *Purpose: M04-07.*

## Exercises (`harjutusulesanded.pdf`)

Mandatory: 1 network diagram and baseline · 2 persistent server address · 3 name resolution and TCP path ·
4 server and user SSH keys · 5 restrict the SSH server without lock-out · 6 agent-forwarding risk and package version ·
7 least-privilege UFW · 8 layered troubleshooting · 9 reboot and copy test. Optional/supporting: interruption-safe remote
update · SSH config alias · separate key `restrict` test · OpenSSH 10.5 diagnostic example · NAT and DMZ model.

## Checks

| Script (`scripts/checks/…`) | What | Command |
|---|---|---|
| `04-network-ssh/network-firewall-ssh-check.sh` | Course self-check, see below | `pytest remote --target VM --lab 4` |

Other scripts for this lab: no further scripts yet. `-k network-firewall` selects just this script.

**Course self-check, by reading its source and its library** (`scripts/lib/ica0001-check-lib.sh`; see [docs/course-notes.md](../../docs/course-notes.md)):
`ip ss ssh ssh-keygen` present; OpenSSH client version, installed and candidate package versions; a non-loopback
interface; default route (WARN if absent); Netplan YAML files exist; a route to `SERVER_LAB_IP`; `SSH_PORT` numeric and in
range; `SSH_PUBLIC_KEY` readable; **from the machine it runs on** a key-only `ssh` attempt to `SSH_USER@SERVER_LAB_IP:SSH_PORT`
with host-key checking on (5 s timeout); with `ROLE=server`: effective `sshd -T` values (password auth, root login, agent
forwarding); with `LAB_CIDR`: a UFW rule mentioning that network and port.

**Needs privileges it does not request:** `ufw status`, `sshd -t` and `sshd -T` need root. As an ordinary user the script
prints WARN (UFW, `sshd -t`) or skips content (effective sshd settings), so those items are *not verified* by a plain run.
The runner does not use `sudo` (open decision in [docs/course-notes.md](../../docs/course-notes.md)). The WARN lines are
not a pass.

**It does not check**: the diagram, name resolution (N04-04), whether the key is in `authorized_keys` (N04-09 asks for it;
the script only reads the public key file), permissions of home/`.ssh`/`authorized_keys` (N04-10), failed units (N04-14),
that the local port answers (N04-13), the denied path, host-key trust, rollback, agent-forwarding reasoning, fault diagnosis.
The variables `WORKSTATION_LAB_IP`, `LAB_INTERFACE`, `SERVER_HOST` and `WORKSTATION_HOST` listed in the criteria are not used
by the shipped script.

## Which VM(s)

Course: workstation (initiates) and server (accepts), connected by the lab network. Mapping to your Linux Client, Linux
Server and VyOS, and whether VyOS routes between them: TODO: verify; see [docs/infrastructure.md](../../docs/infrastructure.md).

## Pitfalls (read before touching SSH, Netplan or UFW)

- Keep the hypervisor console path open and a second SSH session logged in. UFW rules that allow SSH only from the lab
  network can cut off *your own* MacBook path (Tailscale/SSH) if it enters from a different network. Decide the
  management path first (TODO: verify) and test it before enabling UFW.
- `netplan try` rolls back on its own; `netplan apply` does not.
- `sshd -t` before every `sshd` reload; test the new login in a separate session.
- Evidence must not contain private keys, passwords, or unneeded host identifiers (M04-08).

## Evidence to collect

Traffic-path diagram; interface/route/name outputs; `sshd -T` excerpt (`passwordauthentication`, `permitrootlogin`,
`allowagentforwarding`); UFW status; allowed and denied connection tests; the fault diagnosis (symptom, hypothesis,
check, one change, re-check).
