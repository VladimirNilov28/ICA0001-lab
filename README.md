# ICA0001 lab workbench

Do the six ICA0001 labs, run the lab checks from your MacBook over SSH, and keep honest notes that become one final
document. Course PDFs stay in `docs/Lab_ICA0001/` (local only, not in Git).
Repository: <https://github.com/VladimirNilov28/ICA0001-lab>

```text
MacBook: repo + pytest + ssh ──(your SSH setup)──> lab VMs (VyOS, Linux Server, Linux Client on Proxmox)
   │ sends a .sh check over the SSH connection, gets output + exit status back
   └ keeps the result in results/ (ignored); you copy sanitized parts into labs/labNN/evidence/
```

No check is installed on a VM. Self-contained scripts go through `bash -s` (nothing written). Scripts that source a
library or read a settings file (the course checks) are streamed into a `mktemp -d` directory that a trap removes on exit.

## Status

Everything is `NOT STARTED` / `NOT RUN`; no check has been run against a VM from this repository. VM roles and topology
are `TODO: verify` ([docs/infrastructure.md](docs/infrastructure.md)). Per-lab status and the old GitHub plan:
[docs/roadmap.md](docs/roadmap.md).

## Set up once (on the MacBook)

```bash
python3 --version                      # needs 3.11 or newer
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt        # just pytest
cp config/targets.example.toml config/targets.toml   # optional; ignored by Git
cp config/kontrollsatted.example.conf config/server.conf   # optional course-check settings; ignored by Git
ssh ica-server true                    # once per VM: accept the host key yourself
```

Host names, users, keys and addresses go in `~/.ssh/config` (use the agent), never in the repository.
`--target NAME` is a key in `config/targets.toml` or directly an ssh alias. Runs use `BatchMode=yes` (no password prompts)
and the normal host-key checking; they never use `sudo`, `sshpass` or agent forwarding.

## Running checks

```bash
pytest                                              # local tests only; never touches a VM
pytest remote --target server --collect-only -q     # list what WOULD run (no connection)
pytest remote --target server --lab common          # which machine answered? (read-only)
pytest remote --target server --lab 1               # all checks for lab 1
pytest remote --target server --lab 4 -k network-firewall    # one script
pytest remote --target server --lab 1 --lab 2       # several labs
pytest remote --target server --lab 6 --script-args "/path/on/the/vm"
```

Each run prints the script's output and saves `results/<lab>/<UTC time>_<target>_<script>.txt` (target name, script,
mode, timestamp, duration, exit status, stdout, stderr).

- `PASS` = the script ran and exited 0. `FAIL` = it ran and exited non-zero (the remote status is preserved and shown).
- `BLOCKED` (shown as a skip or a failure with the reason) = **no verdict**: ssh error 255, timeout, temp-directory/tar
  setup error, the course library unable to write its report, or a missing dependency file.
- **A pass does not prove criteria the script does not test.** The course library also prints `WARN` lines without
  changing the exit status. Each lab guide lists what its scripts cover and what they do not.

## Working on a lab

1. Read `labs/labNN/guide.md` (steps in order, why each step, which VMs, how to check, evidence to keep).
2. Do the steps on the right VM(s); write in `labs/labNN/notes.md` as you go.
3. Run the checks (above), read the output.
4. Save sanitized evidence in `labs/labNN/evidence/`; say what it proves and does not prove.
5. Update the notes' tables and criteria; work through the "Before marking this lab complete" list.

Details, evidence naming and the sanitization checklist: [docs/workflow.md](docs/workflow.md).
New notes start from [labs/TEMPLATE.md](labs/TEMPLATE.md) (the six lab files already follow it).

## Final document

`make report` assembles `labs/00-front.md`, `labs/lab01..06/notes.md`, `labs/99-sources-and-ai.md` into `build/report.md`
(one source, no duplicate reports); see [docs/workflow.md](docs/workflow.md) for the PDF step.

## Layout

```text
README.md  AGENTS.md  Makefile  pyproject.toml  requirements.txt
scripts/
  checks/<NN-topic|common>/*.sh   the shell checks, tracked project code (see scripts/checks/README.md)
  lib/                            shared shell library used by the course checks
  build-report.sh                 notes -> build/report.md
labcheck/runner.py                the SSH runner (bundle/stdin, results)
remote/                           pytest entry for remote checks (never collected by plain `pytest`)
tests/                            local tests: runner with a fake ssh, repo hygiene, shell scripts
labs/
  TEMPLATE.md  00-front.md  99-sources-and-ai.md
  lab01 … lab06/                  guide.md · notes.md (YOUR section) · evidence/
config/                           *.example files tracked; your targets.toml / settings stay local
docs/                             workflow.md · infrastructure.md · course-notes.md · roadmap.md
  Lab_ICA0001/                    course PDFs and reference text (local only, ignored)
results/  build/                  generated; ignored
```

## Adding a check

Put a read-only `.sh` in `scripts/checks/<NN-topic>/` (`NN` = lab number) or `common/`, named for what it checks. A
script with no `$0`/sourcing runs through `bash -s` and leaves nothing behind; one that sources adjacent files (`$SCRIPT_DIR/lib/…`) is
bundled automatically (shared files go in `scripts/lib/`). `pytest` runs `bash -n` and, if installed, ShellCheck.

## Safety

- Never commit secrets, keys, tokens, hashes, unredacted logs, VM images or the course PDFs. Local settings
  (`config/targets.toml`, `config/*.conf`), `results/` and `build/` are ignored.
- The repository is **public**: publishing lab solutions may conflict with academic-integrity rules; confirm with the
  instructor before committing real lab work. Visibility is unchanged; no licence has been added.
- Do not change the Proxmox host without explicit authorization; keep a console path while changing SSH, Netplan or
  firewall rules. GitHub Actions runs only `pytest` and never reaches your lab network. More in [AGENTS.md](AGENTS.md).
