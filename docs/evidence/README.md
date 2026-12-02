# Evidence

Sanitized, real evidence only, grouped per work package (`tp00` ... `tp06`).
TP00 is engineering preparation; `tp01`-`tp06` are the assessed laboratories.

## Naming

```text
tpNN-<topic>.txt      examples: tp04-ssh-key-authentication.txt
                                tp04-firewall-positive-test.txt
                                tp04-firewall-negative-test.txt
                                tp05-systemd-timer-status.txt
                                tp06-backup-verification.txt
```

These are naming examples, not existing files. Lower-case, hyphen-separated, one topic per file.

## Rules

- Start each file with: machine, date/time, the question being answered, the exact command.
- Show only the relevant output; mark truncation with `[...]`.
- State what the evidence proves and what it does not (see `docs/templates/`).
- Link each file from `docs/requirements.md` (Evidence column) and from `docs/report.md`.
- No passwords, tokens, private keys, password hashes, full authentication logs or unnecessary personal data.
- Unsanitized raw output goes into an ignored location (`raw/`, `*.log`), never into Git.
