# ICA0001 lab workbench

Do the six ICA0001 labs, run the course checks from your MacBook over SSH, and keep honest notes that
become one final document. Course materials live in `docs/Lab_ICA0001/` (local only, not in Git).
Repository: <https://github.com/VladimirNilov28/ICA0001-lab>

```text
MacBook: repo + pytest + ssh ──(Tailscale/SSH)──> lab VMs (VyOS, Linux Server, Linux Client on Proxmox)
   │ sends a .sh script on the SSH connection, gets output + exit status back
   └ keeps the result in results/ (ignored); you copy sanitized parts into labs/labNN/evidence/
```

No check script is installed on a VM. Self-contained scripts go through `bash -s` (nothing written); scripts that
need sibling files (the teacher scripts) are streamed into a `mktemp -d` directory that a trap removes on exit.

## Status

Everything is `NOT STARTED` / `NOT RUN`. **Blocker:** the six teacher scripts source
`lib/ica0001-check-lib.sh`, which is not in the provided materials, so they are reported `BLOCKED` until you get it from
the instructor ([docs/course-notes.md](docs/course-notes.md)). VM roles and topology are `TODO: verify`
([docs/infrastructure.md](docs/infrastructure.md)). Per-lab status and the old GitHub plan:
[docs/roadmap.md](docs/roadmap.md).

## Set up once (on the MacBook)

```bash
python3 --version                      # needs 3.11 or newer
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt        # just pytest
cp targets.example.toml targets.toml   # optional; edit names (ignored by Git)
ssh ica-server true                    # once per VM: accept the host key yourself
```

Host names, users, keys and addresses go in `~/.ssh/config` (use the agent), never in the repository.
`--target NAME` is a key in `targets.toml` or directly an ssh alias. Runs use `BatchMode=yes` (no password prompts) and the
normal host-key checking; they never use `sudo`, `sshpass` or agent forwarding.

## Running checks

```bash
pytest                                              # local unit/repo tests only; never touches a VM
pytest checks --target server --collect-only -q     # list what WOULD run (no connection)
pytest checks --target server --lab common          # which machine answered? (read-only)
pytest checks --target server --lab 1               # everything for lab 1 (teacher + project scripts)
pytest checks --target server --lab 4 --kind teacher
pytest checks --target server --lab 1 --lab 2       # several labs
pytest checks --target server --lab 6 --kind teacher --script-args "/path/on/the/vm"
```

Each run prints the script's output and the exit status, and saves `results/<lab>/<UTC time>_<target>_<script>.txt`
(target name, script, kind, mode, timestamp, duration, exit status, stdout, stderr).
`PASS` = remote exit status 0, `FAIL` = non-zero (the remote status is preserved and shown), `BLOCKED`/skipped = no verdict
(missing library, ssh error 255, timeout). Exit 0 is **not** "everything is fine": read the WARN lines, and see what the
script does not cover in the lab's guide.

## Working on a lab

1. Read `labs/labNN/guide.md` (steps in order, why each step, what the checks cover).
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
README.md  AGENTS.md  Makefile  pyproject.toml  requirements.txt  targets.example.toml
labs/
  TEMPLATE.md              note template
  00-front.md  99-sources-and-ai.md    document front matter, sources and AI use
  lab01 … lab06/           guide.md (course guide) · notes.md (YOUR section) · evidence/
checks/                    project .sh checks: checks/<lab or common>/*.sh, plus the pytest entry (test_remote.py)
labcheck/runner.py         the SSH runner
tests/                     local tests: runner (fake ssh), repo hygiene, project scripts
scripts/build-report.sh    notes -> build/report.md
docs/
  Lab_ICA0001/             course materials, teacher scripts (local only, ignored; checksums in Lab_ICA0001.sha256)
  course-notes.md          what the scripts do, discrepancies, open decisions
  infrastructure.md        your VMs and topology (TODO: verify)
  workflow.md              lab loop, evidence rules, final document
  roadmap.md               lab order, status, old GitHub plan mapping (needs revision)
results/  build/  targets.toml    generated or personal; ignored by Git
```

## Adding a project check

Put a read-only `.sh` in `checks/<lab>/` (`01`..`06` or `common`). Keep it self-contained (no `$0`, no sourcing, no
reading stdin) so it runs through `bash -s` and leaves nothing behind. `pytest` runs `bash -n` and ShellCheck (if installed) on it.

## Safety

- Never commit secrets, keys, tokens, hashes, unredacted logs, VM images or the course PDFs/scripts.
- The repository is **public**: publishing lab solutions may conflict with academic-integrity rules; confirm with the
  instructor before committing real lab work. Visibility is unchanged; no licence has been added.
- Do not change the Proxmox host without explicit authorization; keep a console path while changing SSH, Netplan or
  firewall rules. GitHub Actions runs only `pytest` and never reaches your lab network. More in [AGENTS.md](AGENTS.md).
