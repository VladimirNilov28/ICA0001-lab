# Backup and restore validation

Used for TP01 (VM-level) and TP06 (file-level). A backup counts only after a restore has been checked.

| Field | Value |
|---|---|
| Requirement ID(s) | |
| GitHub Issue | |
| Date and time | |
| Operator | |
| Scope | VM image / selected files |
| Overall status | PASS / FAIL / BLOCKED / NOT RUN |

## Source and target

| Item | Value |
|---|---|
| Source (path or VM) | |
| Backup target (path, device, filesystem) | |
| Target independent of the source system disk? | yes / no, how verified (`findmnt --target`, `lsblk -f`) |
| Retention and size | |

## Target validation (before writing)

Commands and output proving the target is mounted, correct and not the root filesystem.

## Backup

| Step | Command | Exit code | Result |
|---|---|---|---|
| Dry run | | | |
| Backup | | | |
| Checksum manifest created | | | |
| Checksum verified | | | |

## Trial restore (to a separate, empty target)

| Step | Command | Exit code | Result |
|---|---|---|---|
| Restore target validated and empty | | | |
| Restore | | | |
| Content comparison (checksum, `diff -qr`, `cmp`) | | | |
| Metadata (owner, group, mode) | | | |
| Open or boot check | | | |

## Negative test

A deliberately modified copy must fail checksum verification (non-zero exit). Record it.

## Recovery path (VM level)

8-12 numbered steps with a check after each (import or restore, firmware, disk, networks, identity).

## Limits

What this backup does not protect against (for example same physical disk, snapshot not independent).

## Evidence

- Files: `docs/evidence/tpNN/tpNN-backup-verification.txt`
