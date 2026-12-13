# Lab 2 guide – Command line, files, help and data streams

Course files (local only, `docs/Lab_ICA0001/02/`): `oppijale.pdf`, `02-kasurida-ja-failisusteemid.pdf` (slides),
`oppematerjal.pdf`, `harjutusulesanded.pdf` (CH01–CH20), `kontrollkriteeriumid.pdf` (TP02-K01..K28),
`kordamiskusimused.pdf`, `02-kasurida-failid-ja-abi.sh` (course self-check, now `scripts/checks/02-cli-files/cli-workspace-check.sh`). Notes: [notes.md](notes.md). Status and criteria: [tracker](../../ICA0001-tracker.xlsx), sheet `#8 Lab 02 CLI Files`.

## What this lab is for

Move around the file system safely, find help on the machine itself, combine commands with pipes and
redirections, find files and text, and tell device / file system / mount point / space apart. The aim is
explainable commands, not copied ones.

## Required outcome (course, paraphrased)

- Explain absolute vs relative paths; create, copy, move and remove files only inside a practice tree.
- Find a command, manual page and option from local help.
- Use `|`, `>`, `>>`, `2>`, `2>&1`, `tee`; search with `find` and `grep`; check exit codes.

## Steps, with the purpose of each

1. Establish where you are (`pwd`, `ls -lah`, `$HOME`) before any `rm`, `mv`, `chmod`, `chown`. *Purpose: destructive commands need a known target.*
2. Build the practice tree under your home (the exercises use `$HOME/ica0001/tp02`, variable `BASE`). *Purpose: every mutating command stays inside it (K03/K04).*
3. Local help in order: `type -a`, `--help`, `man`, `info`, `apropos`. Save one example where you found an option in help. *Purpose: K18.*
4. Names with spaces and special characters: quoting and escaping. *Purpose: K17.*
5. Copy, move, remove only inside the tree; check the target with `realpath`/`pwd` before any recursive command. *Purpose: safety habit.*
6. Standard streams: separate stdout and stderr, append with `>>`, pipe, `tee`. *Purpose: K15/K16; explain why outputs did not mix.*
7. `find` by name, type, size, time, permissions (with `-prune`, grouped `-o`); `grep` with exclusions and extended regex. *Purpose: K08–K14.*
8. `lsblk -f`, `findmnt`, `df -hT`, `du -sh`: device vs file system vs mount point vs used space. *Purpose: K20/K22.*
9. Use a teacher-provided removable medium only as instructed; flush and unmount before removal. *Purpose: K21.*
10. One 5–8 command pipeline that answers a real admin question, with a written conclusion. *Purpose: K27.*

## Exercises (`harjutusulesanded.pdf`)

CH01 verifiable tree and data · CH02 `find` with exclusion · CH03 several extensions, correct grouping · CH04 case-insensitive
`grep` excluding cache · CH05 two search words (ERE) · CH06 file size · CH07 modification time · CH08 broken symlink ·
CH09 stdout/stderr separately · CH10 audit trail with `tee` · CH11 safe file names · CH12 key found in help ·
CH13 file type, permissions, inode · CH14 block device, file system, mount point · CH15 safe use of removable media ·
CH16 `df` vs `du` · CH17 inode usage · CH18 `locate` vs `find` · CH19 exit codes and `pipefail` · CH20 integrated question.

## Checks

| Script (`scripts/checks/…`) | What | Command |
|---|---|---|
| `02-cli-files/cli-workspace-check.sh` | Course self-check, see below | `pytest remote --target VM --lab 2` |

Other scripts for this lab: no further scripts yet (CH01–CH20 are your own commands; capture them as evidence). `-k cli-workspace` selects just this script.

**Course self-check, by reading its source and its library** (`scripts/lib/ica0001-check-lib.sh`; see [docs/course-notes.md](../../docs/course-notes.md)):
Ubuntu detected; `man find grep lsblk findmnt df du stat realpath` present; `$HOME` readable and writable;
FHS directories exist; root file system and inode use below 90 %; if `M2_ROOT` is set, the practice tree has at
least 3 files, 2 sub-directories, a symlink, a hidden object, a hard-linked file and a non-empty file named `*otsing*`.

**It does not check** (the course says so): the actual CH01–CH20 commands, outputs or your understanding. Those are
manual criteria (most of K03, K04, K07–K19, K21, K22, K24–K28; K20 and K23 partly).

## Which VM(s)

Not specified in the materials read for this guide: TODO: verify (any Ubuntu/Linux guest the lab uses).

## Pitfalls

- `find -name` is case-sensitive, `-iname` is not; unquoted `*` is expanded by the shell, not by `find`.
- Without `pipefail` a pipeline reports only its last command's status (CH19).
- The inode experiment must be bounded and verified; do not fill the real root file system.

## Evidence to collect

Help-lookup example (question, source, option found, working check); a pipeline with input, output and
interpretation; a device/file-system/mount table with a conclusion.
