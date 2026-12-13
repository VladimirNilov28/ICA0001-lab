# Lab 4 – Network, firewall and SSH

> Course work package 04 · Guide: [guide.md](guide.md) · Status: NOT STARTED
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
| N04-01 | Lab interface exists | script | NOT RUN | - |
| N04-02 | Server lab address and prefix configured | script | NOT RUN | - |
| N04-03 | Route uses the expected interface and source address | script | NOT RUN | - |
| N04-04 | Name resolves to the documented address (or IP-only use is deliberate) | script | NOT RUN | - |
| N04-05 | OpenSSH server installed and service active | script | NOT RUN | - |
| N04-06 | sshd -t exits 0 | script | NOT RUN | - |
| N04-07 | SSH listens on the configured port | script | NOT RUN | - |
| N04-08 | Effective PermitRootLogin forbids ordinary root login | script | NOT RUN | - |
| N04-09 | authorized_keys contains the TP01 key fingerprint (or justified substitute) | script | NOT RUN | - |
| N04-10 | Home, .ssh and authorized_keys have safe ownership and permissions | script | NOT RUN | - |
| N04-11 | UFW active with default incoming deny | script | NOT RUN | - |
| N04-12 | SSH rule has the expected source network, protocol and port | script | NOT RUN | - |
| N04-13 | Local TCP port answers | script | NOT RUN | - |
| N04-14 | No unexpected failed network/SSH units | script | NOT RUN | - |
| N04-15 | OpenSSH package state visible (installed and candidate full versions) | script | NOT RUN | - |
| N04-16 | Effective AllowAgentForwarding documented | script | NOT RUN | - |
| M04-01 | Network diagram matches the current state of both VMs | manual | NOT RUN | - |
| M04-02 | Host key trust: fingerprint compared out of band (console) | manual | NOT RUN | - |
| M04-03 | New key-based session from the workstation | manual | NOT RUN | - |
| M04-04 | Permitted path: TCP and SSH succeed from the workstation | manual | NOT RUN | - |
| M04-05 | Denied path: connection fails from a separate source network (or missing test option honestly described) | manual | NOT RUN | - |
| M04-06 | Rollback path: backup and restore step demonstrated | manual | NOT RUN | - |
| M04-07 | Diagnostics: symptom, hypothesis, check, one change, recheck | manual | NOT RUN | - |
| M04-08 | Evidence safety: no keys, passwords or identifiers | manual | NOT RUN | - |
| M04-09 | Agent forwarding decision: explain ssh -A risk, prefer ssh -J where suitable | manual | NOT RUN | - |
| M04-10 | Restricted key entry: explain scope of restrict or prove in a safe test | manual | NOT RUN | - |
| M04-11 | Package version interpretation (ssh -V, full version, source, security info) | manual | NOT RUN | - |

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
