# Lab 1 – Setup, installation and baseline

> Course work package 01 · Guide: [guide.md](guide.md) · Status: NOT STARTED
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
| TP01-K01 | ISO originates from an official Ubuntu source (URL and exact filename) | manual | NOT RUN | - |
| TP01-K02 | ISO SHA-256 matches the published hash | manual | NOT RUN | - |
| TP01-K03 | Lab contains a workstation and a server with different names and roles | manual | NOT RUN | - |
| TP01-K04 | Network plan includes an outbound network and an isolated lab network | manual | NOT RUN | - |
| TP01-K05 | VMs use the planned firmware (UEFI), confirmed in VM config and guest | both | NOT RUN | - |
| TP01-K06 | Ubuntu and a non-empty, distinct hostname are identifiable | script | NOT RUN | - |
| TP01-K07 | Root filesystem and disks identified (disk, partition, filesystem, mount point) | manual | NOT RUN | - |
| TP01-K08 | At least one non-loopback interface is up with an address (or reason explained) | script | NOT RUN | - |
| TP01-K09 | NAT and lab interfaces are associated with roles by address and route | manual | NOT RUN | - |
| TP01-K10 | Both systems fully updated (update, full-upgrade, autoremove; dpkg audit) | both | NOT RUN | - |
| TP01-K11 | Failed systemd units checked | script | NOT RUN | - |
| TP01-K12 | Server has the OpenSSH package and a running service | manual | NOT RUN | - |
| TP01-K13 | Ed25519 lab key created for an ordinary user (permissions 700/600, no private key in evidence) | both | NOT RUN | - |
| TP01-K14 | Baseline of both VMs saved and interpreted (text output, at least five conclusions) | manual | NOT RUN | - |
| TP01-K15 | VMs boot after a full shutdown and required state persists | both | NOT RUN | - |
| TP01-K16 | Independent backup exists (not only in the VM's own storage; hash matches) | manual | NOT RUN | - |
| TP01-K17 | Recovery path documented in 8-12 steps (import, UEFI, disk, networks, identity) | manual | NOT RUN | - |
| TP01-K18 | Recoverability verified (import/copy boot or guided walkthrough) | manual | NOT RUN | - |
| TP01-K19 | At least one fault diagnosed (symptom, check, cause, fix, recheck) | manual | NOT RUN | - |
| TP01-K20 | Evidence set contains no secrets or unnecessary personal data | manual | NOT RUN | - |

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
