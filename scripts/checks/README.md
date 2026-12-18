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
| `04-network-ssh/network-firewall-ssh-check.sh` | 4 | course self-check, adapted for optional scoped privileged probes | `04-vork-tulemüür-ja-ssh.sh` |
| `05-services-logs/processes-services-logs-check.sh` | 5 | course self-check, unmodified | `05-protsessid-teenused-ja-logid.sh` |
| `06-backup-diagnostics/backup-restore-diagnostics-check.sh` | 6 | course self-check, unmodified | `06-skript-varundus-ja-tervikdiagnostika.sh` |
| `common/identify-host.sh` | any | written for this project | – |
| `../lib/ica0001-check-lib.sh` | 1–6 | course library, adapted with opt-in `run_privileged` helper | `lib/ica0001-check-lib.sh` |

Other course scripts were only moved and renamed; their SHA-256 sums matched the originals at that moment. Lab 4 now
uses the shared `run_privileged` helper for its read-only UFW and `sshd` probes when the user explicitly passes
`--sudo-check`. Without that flag, those commands retain their ordinary-user behavior and print WARN when privileges
are needed. The runner still executes the script as the normal SSH user. The course scripts locate the library through
`$SCRIPT_DIR/lib/...`; the runner resolves that to `scripts/lib/` in the temporary bundle.

For Lab 4, the SSH reachability probe runs from Client to Server and selects the private key paired with the configured
`SSH_PUBLIC_KEY` when that path ends in `.pub`. The Server check reports this direction as an informational note instead
of trying to SSH from Server back into itself; the workstation-to-server path is the relevant course path and is checked
from Client.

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
