# Contributing

This is a single-owner coursework repository. These rules keep it reviewable and safe; they also apply to
AI agents (see [AGENTS.md](AGENTS.md)).

## Workflow

1. Pick a GitHub Issue (acceptance criteria are in the issue). Order and dependencies:
   [docs/roadmap.md](docs/roadmap.md).
2. Work on `main` for small documentation changes, or on a short-lived branch
   (`tp04-ssh-hardening`) for anything risky; open a pull request using the template.
3. Capture real evidence with the templates in [docs/templates/](docs/templates/).
   Name files `tpNN-<topic>.txt`, for example `tp04-ssh-key-authentication.txt`.
4. Update [docs/requirements.md](docs/requirements.md) (status, implementation, evidence) and
   [docs/report.md](docs/report.md).
5. Run `make verify`, review `git diff`, commit, push.
6. Comment on the issue; close it only when all acceptance criteria are satisfied.

## Commit messages

Conventional Commits with the types listed in AGENTS.md, plus an issue reference:

```text
feat(security): restrict SSH to the lab network

Refs #20
```

## Local checks

Required tools: Bash, GNU Make. Optional: ShellCheck, Bats (`bats-core`).
Without them `make lint` and `make test` print `SKIPPED`; CI installs them and fails if they are missing.

On Windows use a Bash environment (Git for Windows) with `make` on the PATH; macOS and Linux work natively.
Line endings are normalized to LF by `.gitattributes`.

## Building the report PDF (optional, manual)

`docs/report.md` is the source for the final searchable-text PDF. Output goes to `build/`, which is not
committed. A route that was tested during bootstrap (Pandoc 3.14 and Microsoft Edge on Windows):

```bash
mkdir -p build
pandoc docs/report.md -s -o build/report.html
msedge --headless --no-pdf-header-footer --print-to-pdf=build/report.pdf build/report.html
pdftotext build/report.pdf - | head   # confirm the text is extractable and searchable
```

Any Chromium-based browser can replace `msedge`; a LaTeX engine with `pandoc -o build/report.pdf` also works
where installed. Always check that text can be selected and searched before submitting.

## Rules of thumb

- Do not commit secrets, keys, hashes, VM images, backups, ISOs or course materials.
- Do not commit unredacted logs; sanitize and mark truncation with `[...]`.
- Do not claim something works unless a recorded command showed it.
- Keep changes small and in scope of the issue.
