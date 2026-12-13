# Shell checks

Run from the MacBook with `pytest remote --target VM --lab N` (see the top-level README). Layout:
`scripts/checks/<NN-topic | common>/<name>.sh`, shared code in `scripts/lib/`. The two-digit prefix is the lab number
the runner uses for `--lab`.

| Script | Lab | Origin | Original file name (course portal) |
|---|---|---|---|
| `01-baseline/system-baseline-check.sh` | 1 | course self-check, unmodified | `01-labor-paigaldus-ja-algseis.sh` |
| `01-baseline/collect-baseline.sh` | 1 | written for this project | – |
| `02-cli-files/cli-workspace-check.sh` | 2 | course self-check, unmodified | `02-kasurida-failid-ja-abi.sh` |
| `03-users-permissions/software-users-permissions-check.sh` | 3 | course self-check, unmodified | `03-tarkvara-kasutajad-ja-oigused(1).sh` |
| `04-network-ssh/network-firewall-ssh-check.sh` | 4 | course self-check, unmodified | `04-vork-tulemüür-ja-ssh.sh` |
| `05-services-logs/processes-services-logs-check.sh` | 5 | course self-check, unmodified | `05-protsessid-teenused-ja-logid.sh` |
| `06-backup-diagnostics/backup-restore-diagnostics-check.sh` | 6 | course self-check, unmodified | `06-skript-varundus-ja-tervikdiagnostika.sh` |
| `common/identify-host.sh` | any | written for this project | – |
| `../lib/ica0001-check-lib.sh` | 1–6 | course library, unmodified | `lib/ica0001-check-lib.sh` |

"Unmodified": the files were only moved and renamed; their SHA-256 sums were identical to the originals at that
moment (`git log` of this directory shows any later edit). Keep edits to them minimal and record the reason here.
The course scripts locate the library through `$SCRIPT_DIR/lib/...`; the runner resolves that to `scripts/lib/` when it
builds the temporary bundle, so no script needed changing.

## What each kind of script needs

- **Course scripts** source `lib/ica0001-check-lib.sh`, write a report under `$XDG_STATE_HOME` and read their settings
  from a `KEY=value` file (`$ICA0001_CONFIG`). The runner therefore runs them in *bundle* mode: script, library and the
  target's optional settings file go into a temporary directory on the VM, `XDG_STATE_HOME` points into it, and the
  directory is removed on exit. Settings: `config/kontrollsatted.example.conf`.
- **Our scripts** are self-contained and read-only, so they run through `bash -s` (nothing is written on the VM).
  Rules: no `$0`/sourcing, no `sudo`, never read stdin, no changes to the system.

## What a result means

Exit status 0 means the script finished without reporting a failure. It says nothing about criteria the script does not
test, and the course library prints `WARN` lines without changing the exit status. The per-lab guides in `labs/` list what
each script covers and what it does not.
