# Lab 3 – Software, users and permissions

> Course work package 03 · Guide: [guide.md](guide.md) · Status: NOT STARTED
>
> Replace every *italic prompt* with real content. Unknown value: `TODO: verify`. Not run: `NOT RUN`. Could not run: `BLOCKED` + reason. Record only what was actually observed.

## Goal (Eesmärk)

*What this lab achieves and why, in 2–3 sentences, in your own words.*

## VM(s)

| VM | Role in this lab | OS / version | Notes |
|---|---|---|---|
| TODO: verify | | | |

## Configuration and actions (Teostatud seadistused ja muudatused)

*In order: starting state, what you changed and how, why, and where the backup/rollback copy is. Do not paste whole terminal history.*

## Commands and actual results (Kontrollimine)

| # | VM | Command | Expected | Actual (short) | Exit | Evidence |
|---|---|---|---|---|---|---|
| 1 | | | | | | |

## Check output

| Date | VM | Script | Status | Interpretation | Result file / evidence |
|---|---|---|---|---|---|
| | | | NOT RUN | | |

*Script = path under `scripts/checks/`. Status = PASS / FAIL / BLOCKED / NOT RUN (PASS only means exit status 0). Interpretation = what the output shows and what the script does not check (see the guide).*

## Evidence

| File | What it proves | What it does not prove |
|---|---|---|
| | | |

## Problems and fixes

| Symptom | Check | Cause | Fix | Re-check |
|---|---|---|---|---|
| | | | | |

## What I learned

*What you now understand that you did not before; what surprised you.*

## Conclusion (Järeldus)

*3–5 sentences: what you did, why, how you verified it, what you would do if it failed.*

## Criteria (Kontrollkriteeriumid)

Source: `kontrollkriteeriumid.pdf` of this work package (IDs verbatim, descriptions paraphrased). Status: NOT RUN / IN PROGRESS / DONE / FAIL / BLOCKED. DONE needs an evidence link.

| ID | Criterion (short paraphrase) | Course check | Status | Evidence |
|---|---|---|---|---|
| TP03-K01 | Ubuntu with APT tooling present | script | NOT RUN | - |
| TP03-K02 | Package state is not half-configured | script | NOT RUN | - |
| TP03-K03 | Package sources reviewed | manual | NOT RUN | - |
| TP03-K04 | Full-upgrade changes reviewed beforehand | manual | NOT RUN | - |
| TP03-K05 | Correct upgrade sequence used | both | NOT RUN | - |
| TP03-K06 | Pending upgrades checked | script | NOT RUN | - |
| TP03-K07 | Package origin and actual version evidenced | manual | NOT RUN | - |
| TP03-K08 | Package and file association shown | manual | NOT RUN | - |
| TP03-K09 | Other package formats distinguished (supporting knowledge) | manual | NOT RUN | - |
| TP03-K10 | Access matrix exists | manual | NOT RUN | - |
| TP03-K11 | Work done as ordinary user with a working admin path | script | NOT RUN | - |
| TP03-K12 | Groups created with correct roles | manual | NOT RUN | - |
| TP03-K13 | Lab users have correct UID, home and groups | manual | NOT RUN | - |
| TP03-K14 | Password and aging state checked without exposing secrets | manual | NOT RUN | - |
| TP03-K15 | User account rename | manual | NOT RUN | - |
| TP03-K16 | Shared directories have correct owner, group and mode | manual | NOT RUN | - |
| TP03-K17 | SGID group inheritance demonstrated | manual | NOT RUN | - |
| TP03-K18 | umask leaves required group permission | manual | NOT RUN | - |
| TP03-K19 | Two group members can collaborate | manual | NOT RUN | - |
| TP03-K20 | Excess cross-group access denied | manual | NOT RUN | - |
| TP03-K21 | ACLs used only as a justified exception | manual | NOT RUN | - |
| TP03-K22 | Special permissions audited safely | manual | NOT RUN | - |
| TP03-K23 | Main sudoers syntax valid | script | NOT RUN | - |
| TP03-K24 | Separate sudoers drop-in file | manual | NOT RUN | - |
| TP03-K25 | Rule allows only the exact command | manual | NOT RUN | - |
| TP03-K26 | Allowed sudo action succeeds | manual | NOT RUN | - |
| TP03-K27 | Changed argument or another file denied | manual | NOT RUN | - |
| TP03-K28 | Permission fault diagnosed layer by layer | manual | NOT RUN | - |
| TP03-K29 | Pre-removal checks for account done | manual | NOT RUN | - |
| TP03-K30 | Recovery plan usable | manual | NOT RUN | - |
| TP03-K31 | Result persists in a new session | manual | NOT RUN | - |
| TP03-K32 | No secrets or unjustified personal data in evidence | manual | NOT RUN | - |

<!-- working:start -->
## Before marking this lab complete

- [ ] Every guide step done in order; the mandatory exercises are done.
- [ ] The lab's check scripts run on the right VM(s) *after the last change*; output saved and interpreted, including WARN lines and what the scripts do not cover (or `BLOCKED` with the reason).
- [ ] Every manual criterion has a command/output or an explanation in these notes.
- [ ] The result survived a full shutdown and restart, and the checks were repeated afterwards (course rule).
- [ ] Evidence sanitized per [docs/workflow.md](../../docs/workflow.md) and linked above.
- [ ] No criterion marked DONE without an evidence link; no row left without a status.
- [ ] Conclusion written; any AI help recorded in [99-sources-and-ai.md](../99-sources-and-ai.md).
- [ ] `pytest` still passes locally.
<!-- working:end -->
