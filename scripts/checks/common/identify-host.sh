#!/usr/bin/env bash
# Project check (not a teacher check): which machine am I talking to?
# Read-only. Proves only that the SSH target answers and what it calls itself;
# it does not prove the VM has the role you intended.
# Self-contained: runs over `bash -s`, so it must not read stdin.
set -u

echo "date:     $(date --iso-8601=seconds 2>/dev/null || date)"
echo "hostname: $(hostname 2>/dev/null || echo unknown)"
echo "user:     $(id -un 2>/dev/null || echo unknown) (uid $(id -u 2>/dev/null || echo ?))"
echo "kernel:   $(uname -sr 2>/dev/null || echo unknown)"
echo "uptime:   $(uptime -p 2>/dev/null || uptime 2>/dev/null || echo unknown)"
if [ -r /etc/os-release ]; then
  # shellcheck disable=SC1091
  echo "os:       $(. /etc/os-release && echo "${PRETTY_NAME:-unknown}")"
else
  echo "os:       unknown (no /etc/os-release)"
fi
