#!/usr/bin/env bash
# Project check (not a teacher check): collect the lab 1 baseline evidence.
# Commands come from the lab 1 guide (section "Kogu algseisundi tõendid") plus
# findmnt / timedatectl / systemctl --failed from its step list.
#
# Read-only. Exit status: 0 = every command ran and exited 0; 1 = at least one
# command is missing or failed (named at the end). This is an evidence
# collector: it has no pass/fail criteria for the VALUES, you interpret them.
# Self-contained: runs over `bash -s`, so it must not read stdin.
set -u

OS_RELEASE_FILE="${OS_RELEASE_FILE:-/etc/os-release}" # overridable for unit tests only
failed=()

run() {
  printf '\n$ %s\n' "$*"
  if ! "$@" </dev/null; then
    failed+=("$*")
  fi
}

# These commands report unit state through both their output and exit status.
# For example, `systemctl is-enabled ssh` exits nonzero when ssh.service is
# disabled, which is a valid observation when ssh.socket provides activation.
# Record the status without treating the reported state as a collection error.
observe_state() {
  printf '\n$ %s\n' "$*"
  if "$@" </dev/null; then
    rc=0
  else
    rc=$?
  fi
  printf '(state query exit status: %s)\n' "$rc"
}

run date --iso-8601=seconds
run hostnamectl
run cat "$OS_RELEASE_FILE"
run uname -a
run lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS
run findmnt /
run ip -br address
run ip route
run timedatectl
run systemctl --failed --no-pager

printf '\n$ firmware mode\n'
if [ -d /sys/firmware/efi ]; then echo "UEFI"; else echo "BIOS (no /sys/firmware/efi)"; fi

# Server-only part, detected by the presence of the ssh unit (no role config needed).
if systemctl cat ssh >/dev/null 2>&1; then
  observe_state systemctl is-enabled ssh
  observe_state systemctl is-active ssh
  if systemctl cat ssh.socket >/dev/null 2>&1; then
    observe_state systemctl is-enabled ssh.socket
    observe_state systemctl is-active ssh.socket
  else
    printf '\n(no ssh.socket unit: socket activation not configured)\n'
  fi
  printf '\n$ ss -lntp | grep :22\n'
  ss -lntp </dev/null 2>&1 | grep -E '(:22[[:space:]]|:22$)' || echo "(nothing listening on :22 visible to this user)"
else
  printf '\n(no ssh.service unit: server-only checks skipped)\n'
fi

printf '\n'
if [ "${#failed[@]}" -gt 0 ]; then
  echo "RESULT: ${#failed[@]} command(s) failed or missing:"
  printf '  - %s\n' "${failed[@]}"
  exit 1
fi
echo "RESULT: all baseline commands ran"
