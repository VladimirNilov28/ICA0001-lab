# Lab 3 guide – Software, users and permissions

Course files (local only, `docs/Lab_ICA0001/03/`): `oppijale.pdf`, `03-tarkvara-kasutajad-ja-oigused.pdf` (slides),
`oppematerjal.pdf`, `harjutusulesanded.pdf` (24 exercises), `kontrollkriteeriumid.pdf` (TP03-K01..K32),
`kordamiskusimused.pdf`, `03-tarkvara-kasutajad-ja-oigused(1).sh` (course self-check, now `scripts/checks/03-users-permissions/software-users-permissions-check.sh`; the `(1)` is a duplicate-download
suffix in the provided file name, left unchanged). Notes: [notes.md](notes.md). Status and criteria: [tracker](../../ICA0001-tracker.xlsx), sheet `#13 Lab 03 Users Perms`.

## What this lab is for

Manage software and access on the least-privilege principle, and prove the result from another user's point of view
(an actual access test, not just `ls -l`).

## Required outcome (course, paraphrased)

- Package sources and update state are verifiable.
- At least two role-based groups and users exist.
- Shared directories have owner, group and mode matching a described need.
- Administrative rights are justified and limited.
- Permissions are verified by real access tests.

## Steps, with the purpose of each

1. Inspect APT sources and the release (`apt-cache policy`, `apt list --upgradable`); no unexplained PPA. *Purpose: know where software comes from.*
2. Update in order: `sudo apt update`, `sudo apt full-upgrade`, `sudo apt autoremove`; read the changes first. *Purpose: K05.*
3. Trace one package: `apt show`/`apt policy`, `dpkg -L`, `dpkg -S`. *Purpose: origin, contents, ownership of files.*
4. Create ordinary users and groups for the given roles; check UID/GID, home, shell, aging, membership with real commands. *Purpose: K12–K14.*
5. Create a group work directory: owner, group, SGID, sensible `umask`; prove group inheritance with two different users. *Purpose: K16–K19.*
6. Compare symbolic and numeric `chmod`; explain owner/group/other for r/w/x. *Purpose: understand modes, no `chmod 777`.*
7. Give admin rights only through the needed role: a separate file in `/etc/sudoers.d/`, checked with `visudo -cf`. *Purpose: K23–K27.*
8. Create a too-wide permission or wrong group on a safe copy; diagnose with `namei -l`, `stat`, `getfacl`, `id`; fix. *Purpose: K28.*
9. Prove after logout or reboot that membership and settings persisted. *Purpose: K31.*
10. Document an access matrix: who may reach which resource, and why. *Purpose: K10.*

## Exercises (`harjutusulesanded.pdf`)

01 package sources/state pre-check · 02 full-upgrade plan and simulation · 03 full system upgrade · 04 one package, full trace ·
05 local package / other formats risk · 06 access matrix · 07 create groups · 08 create lab users · 09 account state and aging ·
10 rename a user · 11 shared directories · 12 umask effect · 13 group inheritance and collaboration · 14 forbidden cross access ·
15 directory permission meaning · 16 is an ACL needed · 17 SUID/SGID/sticky audit · 18 restricted sudoers rule ·
19 allowed and denied sudo attempts · 20 wrong permission: diagnosis and recovery · 21 account removal walk-through ·
22 recovery plan · 23 persistence re-check · 24 evidence set and self-assessment.

## Checks

| Script (`scripts/checks/…`) | What | Command |
|---|---|---|
| `03-users-permissions/software-users-permissions-check.sh` | Course self-check, see below | `pytest remote --target VM --lab 3` |

Other scripts for this lab: no further scripts yet. `-k software-users` selects just this script.

**Course self-check, by reading its source and its library** (`scripts/lib/ica0001-check-lib.sh`; see [docs/course-notes.md](../../docs/course-notes.md)):
tool presence (`apt dpkg id stat getent getfacl sudo visudo`, WARN only); `dpkg --audit`; pending upgrades and a
simulated `autoremove`; ordinary UID (≥ 1000), home mode 700/750/755; `/etc/sudoers` syntax (only if readable);
with settings: `PROJECT_GROUPS` and `PROJECT_USERS` exist, `PROJECT_ROOT` has SGID, is group-writable and its
objects carry the directory's group, `SUDOERS_FILE` passes `visudo -cf` and contains no `NOPASSWD: ALL`.

**Needs privileges it does not request:** `/etc/sudoers` is normally not readable by an ordinary user, so that check
only prints a WARN that tells you to show the checked output to the instructor. The runner does not use `sudo`
(see [docs/course-notes.md](../../docs/course-notes.md) for the open decision).

**It does not check**: the access matrix, exact sudo rule scope, denied attempts, ACL justification, special-permission
audit, persistence in a new session, secrets in evidence. Most criteria are manual (only K01, K02, K06, K11, K23 are
script-only; K05 is both).

## Which VM(s)

Not specified in the materials read for this guide: TODO: verify.

## Pitfalls

- `chmod -R 777` hides the real problem and is not accepted as a fix.
- Group membership applies to new sessions only; test after logging in again.
- Keep one working admin session open while editing sudoers; always `visudo -cf` the file first.
- Do not print password hashes (`/etc/shadow`) in evidence.

## Evidence to collect

Access matrix; the allowed and the denied access test side by side; sudoers file content plus `visudo -cf` output;
before/after of the diagnosed permission fault.
