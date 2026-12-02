# Verification record

Copy this file to `docs/evidence/tpNN/tpNN-<topic>.md` (or keep the same fields at the top of a `.txt`
evidence file). Fill every field from what actually happened. Unknown or not done: write `NOT RUN`,
never a guess.

| Field | Value |
|---|---|
| Requirement ID | e.g. TP04-... (see docs/requirements.md) |
| GitHub Issue | #N |
| Date and time (with timezone) | |
| Operator | |
| Environment | Machine (role/hostname), OS and version, network, user, privileges |
| Preconditions | State that must hold before the test; how it was checked |
| Status | PASS / FAIL / BLOCKED / NOT RUN |

## Commands executed

```text
$ command
```

## Expected result

What should happen, written before running the command.

## Actual result

Pasted output, sanitized. Mark truncation with `[...]`.

```text
(output)
```

| Field | Value |
|---|---|
| Exit code | |

## Evidence

- File: `docs/evidence/tpNN/tpNN-<topic>.txt`
- Proves:
- Does not prove:

## Notes

Deviations from the plan, follow-up actions, links to fault diagnosis records.

## Sanitization checklist

- [ ] No passwords, tokens, private keys, password hashes
- [ ] No unnecessary personal data or full authentication logs
