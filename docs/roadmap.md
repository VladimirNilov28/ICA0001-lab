# Roadmap

Follow the course order. Each lab uses earlier work where applicable; see the course map in the local materials. The lab guides and notes are the detailed working instructions. This page is a short status overview.

Course deadline: `TODO: verify`. Prioritize assessed course work; optional repository improvements come later.

## Lab status

| Lab | Guide | Notes | GitHub issue | Course checks | Status |
|---|---|---|---|---|---|
| 1 — Setup and baseline | [Guide](../labs/lab01/guide.md) | [Notes](../labs/lab01/notes.md) | [#4](https://github.com/VladimirNilov28/ICA0001-lab/issues/4) | NOT RUN | NOT STARTED |
| 2 — CLI and filesystems | [Guide](../labs/lab02/guide.md) | [Notes](../labs/lab02/notes.md) | [#8](https://github.com/VladimirNilov28/ICA0001-lab/issues/8) | NOT RUN | NOT STARTED |
| 3 — Packages and access | [Guide](../labs/lab03/guide.md) | [Notes](../labs/lab03/notes.md) | [#13](https://github.com/VladimirNilov28/ICA0001-lab/issues/13) | NOT RUN | NOT STARTED |
| 4 — Networking, SSH and firewall | [Guide](../labs/lab04/guide.md) | [Notes](../labs/lab04/notes.md) | [#18](https://github.com/VladimirNilov28/ICA0001-lab/issues/18) | NOT RUN | NOT STARTED |
| 5 — Processes, services and logs | [Guide](../labs/lab05/guide.md) | [Notes](../labs/lab05/notes.md) | [#23](https://github.com/VladimirNilov28/ICA0001-lab/issues/23) | NOT RUN | NOT STARTED |
| 6 — Automation, backup and recovery | [Guide](../labs/lab06/guide.md) | [Notes](../labs/lab06/notes.md) | [#28](https://github.com/VladimirNilov28/ICA0001-lab/issues/28) | NOT RUN | NOT STARTED |

“NOT STARTED” reflects this repository’s notes. If you did work outside the repository, transfer only accurate results and evidence before changing the status.

## Current GitHub work plan

- [#36 — Document the real VM access path and roles](https://github.com/VladimirNilov28/ICA0001-lab/issues/36)
- [#4, #8, #13, #18, #23, #28 — One step-by-step issue per lab](https://github.com/VladimirNilov28/ICA0001-lab/issues)
- [#33 — Peer review and apply one correction](https://github.com/VladimirNilov28/ICA0001-lab/issues/33)
- [#34 — Assemble and submit the consolidated report](https://github.com/VladimirNilov28/ICA0001-lab/issues/34)
- [#35 — Local runner regression tests](https://github.com/VladimirNilov28/ICA0001-lab/issues/35) is complete.

The previous granular lab issues were consolidated into the six lab issues above and closed as duplicates. Issues #1–#3 remain closed historical setup tasks. The previous issue plan assumed the repository would provision a different environment; do not use that plan.

## Before running a course check

1. Confirm the VM SSH alias and role from your real setup; unresolved details stay `TODO: verify` in [infrastructure notes](infrastructure.md).
2. Read the relevant lab guide and the original course criteria in the local-only course folder.
3. Run local runner tests on the MacBook with `pytest`.
4. Run a course check only when you choose a target VM: `pytest remote --target <ssh-alias> --lab N`. Pytest sends the shell check over SSH; it does not install it on the VM.
5. Read the complete output, including WARN lines. A passing exit code does not prove criteria the script does not check.
6. Record actual results and link sanitized evidence in the lab notes.
