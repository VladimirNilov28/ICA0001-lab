# ICA0001 lab workbench

Do the six ICA0001 labs, run the lab checks from your MacBook over SSH, and keep honest notes that become one final
document. Course PDFs stay in `docs/Lab_ICA0001/` (local only, not in Git).
Repository: <https://github.com/VladimirNilov28/ICA0001-lab>

## Where to find things

| I want to... | Go to |
|---|---|
| see what to do next, what is done, blocked or needs attention | [ICA0001-tracker.xlsx](ICA0001-tracker.xlsx), start on the `Overview` sheet |
| learn how to do a lab and how to verify it | `labs/labNN/guide.md` |
| write down what I did, results and conclusion | `labs/labNN/notes.md` (this becomes the final document) |
| keep evidence | `labs/labNN/evidence/` (shared setup: `labs/common/evidence/`) |
| run a check script | [Running checks](#running-checks); scripts in [scripts/checks/](scripts/checks/README.md) |
| understand course scripts, discrepancies, open decisions | [docs/course-notes.md](docs/course-notes.md) |
| see the VM setup and recovered history | [docs/infrastructure.md](docs/infrastructure.md), [docs/infrastructure-history.md](docs/infrastructure-history.md) |
| see evidence rules and how the final document is built | [docs/workflow.md](docs/workflow.md) |

Status lives only in the workbook; guides and notes carry no status tables. Older conversation excerpts report some
successful infrastructure checks, but they are not current sanitized evidence from this repository's lab-check runner.
Course task status remains in the workbook and must be supported by evidence paths before a row is marked `DONE`.

```text
MacBook: repo + pytest + ssh ──(your SSH setup)──> lab VMs (VyOS, Linux Server, Linux Client on Proxmox)
   │ sends a .sh check over the SSH connection, gets output + exit status back
   └ keeps the result in results/ (ignored); you copy sanitized parts into labs/labNN/evidence/
```

No check is installed on a VM. Self-contained scripts go through `bash -s` (nothing written). Scripts that source a
library or read a settings file (the course checks) are streamed into a `mktemp -d` directory that a trap removes on exit.

## Set up once (on the MacBook)

```bash
python3 --version                      # needs 3.11 or newer
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt        # pytest, openpyxl (workbook test)
cp config/targets.example.toml config/targets.toml   # optional; ignored by Git
cp config/kontrollsatted.example.conf config/server.conf   # optional course-check settings; ignored by Git
ssh ica-server true                    # once per VM: accept the host key yourself
```

Host names, users, keys and addresses go in `~/.ssh/config` (use the agent), never in the repository.
`--target NAME` is a key in `config/targets.toml` or directly an ssh alias. SSH uses `BatchMode=yes` and normal
host-key checking. The runner does not use `sshpass` or agent forwarding. By default, checks run as the SSH user;
the Lab 4 self-check has an explicit `--sudo-check` mode for its read-only UFW and `sshd` commands.

## Running checks

Plain `pytest` is local only and never connects to a VM. Remote checks (marked `REMOTE CHECK` in the workbook) run only
when you name a target:

```bash
pytest                                              # local tests only; never touches a VM
pytest remote --target server --collect-only -q     # list what WOULD run (no connection)
pytest remote --target server --lab common          # which machine answered? (read-only)
pytest remote --target server --lab 1               # all checks for lab 1
pytest remote --target server --lab 4 -k network-firewall    # one script
pytest remote --target server --lab 4 -k network-firewall --sudo-check  # Lab 4 privileged read-only checks
pytest remote --target server --lab 1 --lab 2       # several labs
pytest remote --target server --lab 6 --script-args "/path/on/the/vm"
```

`--sudo-check` loads `SERVER_PSWD` or `CLIENT_PSWD` from the process environment or the ignored, mode-600 `.env`
file. It supplies the password only to the scoped `sudo` calls in the Lab 4 self-check; the script itself still
runs as the ordinary SSH user. The password is streamed inside the encrypted SSH bundle to a temporary mode-600
file on that VM, removed with the bundle, and is not included in the saved result. Do not commit `.env`.

Each run prints the script's output and saves `results/<lab>/<UTC time>_<target>_<script>.txt` (target name, script,
mode, timestamp, duration, exit status, stdout, stderr).

- `PASS` = the script ran and exited 0. `FAIL` = it ran and exited non-zero (the remote status is preserved and shown).
- `BLOCKED` (shown as a skip or a failure with the reason) = **no verdict**: ssh error 255, timeout, temp-directory/tar
  setup error, the course library unable to write its report, or a missing dependency file.
- **A pass does not prove criteria the script does not test.** The course library also prints `WARN` lines without
  changing the exit status. Each lab guide lists what its scripts cover and what they do not.

## Working on a lab

1. Open the lab's sheet in the workbook; the `Next` line shows the first open item. Set a row `IN PROGRESS` when you start it.
2. Read `labs/labNN/guide.md` (steps in order, why each step, which VMs, how to check, evidence to keep).
3. Do the steps on the right VM(s); write in `labs/labNN/notes.md` as you go.
4. Run the checks (above) where the sheet says `REMOTE CHECK`; read the output, including WARN lines.
5. Save sanitized evidence in `labs/labNN/evidence/`; in the notes say what it proves and does not prove.
6. In the workbook put the evidence path in the row and set `DONE`. A `DONE` row without evidence is flagged.

Details, evidence naming and the sanitization checklist: [docs/workflow.md](docs/workflow.md).
New notes start from [labs/TEMPLATE.md](labs/TEMPLATE.md) (the six lab files already follow it).

## Final document

`make report` assembles `labs/00-front.md`, `labs/lab01..06/notes.md`, `labs/99-sources-and-ai.md` into `build/report.md`
(one source, no duplicate reports); see [docs/workflow.md](docs/workflow.md) for the PDF step.

## Layout

```text
README.md  AGENTS.md  Makefile  pyproject.toml  requirements.txt
ICA0001-tracker.xlsx              the tracker: Overview, General, one sheet per Issue (edit in Excel)
scripts/
  checks/<NN-topic|common>/*.sh   the shell checks, tracked project code (see scripts/checks/README.md)
  lib/                            shared shell library used by the course checks
  build-report.sh                 notes -> build/report.md
labcheck/runner.py                the SSH runner (bundle/stdin, results)
remote/                           pytest entry for remote checks (never collected by plain `pytest`)
tests/                            local tests: runner with a fake ssh, repo hygiene, shell scripts, workbook
labs/
  TEMPLATE.md  00-front.md  99-sources-and-ai.md
  lab01 … lab06/                  guide.md · notes.md (YOUR section) · evidence/
  common/evidence/                evidence that belongs to no single lab (VM identification)
config/                           *.example files tracked; your targets.toml / settings stay local
docs/                             workflow.md · infrastructure.md · infrastructure-history.md · course-notes.md
  Lab_ICA0001/                    course PDFs and reference text (local only, ignored)
results/  build/                  generated; ignored
```

## Adding a check

Put a read-only `.sh` in `scripts/checks/<NN-topic>/` (`NN` = lab number) or `common/`, named for what it checks. A
script with no `$0`/sourcing runs through `bash -s` and leaves nothing behind; one that sources adjacent files (`$SCRIPT_DIR/lib/…`) is
bundled automatically (shared files go in `scripts/lib/`). `pytest` runs `bash -n` and, if installed, ShellCheck. Then add a `Check` row for it on the lab's sheet in the workbook.

## Safety

- Never commit secrets, keys, tokens, hashes, unredacted logs, VM images or the course PDFs. Local settings
  (`config/targets.toml`, `config/*.conf`), `results/` and `build/` are ignored.
- The repository is **public**: publishing lab solutions may conflict with academic-integrity rules; confirm with the
  instructor before committing real lab work. Visibility is unchanged; no licence has been added.
- Do not change the Proxmox host without explicit authorization; keep a console path while changing SSH, Netplan or
  firewall rules. GitHub Actions runs only `pytest` and never reaches your lab network. More in [AGENTS.md](AGENTS.md).
