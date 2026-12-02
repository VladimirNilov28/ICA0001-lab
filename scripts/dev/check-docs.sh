#!/usr/bin/env bash
# Validate repository documentation without touching any system state.
#   1. Required bootstrap files exist.
#   2. Relative links in Markdown files resolve to existing paths.
#   3. No obvious secrets (private keys, tokens, password hashes) are present.
# Usage: scripts/dev/check-docs.sh [repo-root]
set -Eeuo pipefail

REQUIRED_FILES=(
  README.md
  AGENTS.md
  CONTRIBUTING.md
  Makefile
  docs/architecture.md
  docs/requirements.md
  docs/report.md
  docs/roadmap.md
  docs/templates/adr.md
  docs/decisions/0001-proxmox-kvm-virtualization.md
)

# Patterns are written so that this file does not match itself.
# shellcheck disable=SC2016  # regexes, not expansions
SECRET_PATTERNS=(
  '-----BEGIN [A-Z ]*PRIVATE KEY-----'
  'gh[pousr]_[A-Za-z0-9]{36,}'
  'github_pat_[A-Za-z0-9_]{40,}'
  'AKIA[0-9A-Z]{16}'
  '\$(1|5|6|y)\$[./A-Za-z0-9]{1,16}\$[./A-Za-z0-9]{20,}'
)

errors=0

fail() {
  printf 'FAIL: %s\n' "$*" >&2
  errors=$((errors + 1))
}

list_markdown() {
  find . \( -path ./.git -o -path ./build -o -path ./node_modules \) -prune -o \
    -type f -name '*.md' -print
}

check_required() {
  local f
  for f in "${REQUIRED_FILES[@]}"; do
    [[ -f "$f" ]] || fail "missing required file: $f"
  done
}

check_links() {
  local md dir link target
  while IFS= read -r md; do
    dir="$(dirname -- "$md")"
    # Extract the target of every inline link: [text](target)
    while IFS= read -r link; do
      target="${link%%#*}"
      target="${target%% *}"
      case "$target" in
        '' | http://* | https://* | mailto:*) continue ;;
      esac
      if [[ "$target" == /* ]]; then
        [[ -e ".$target" ]] || fail "$md: broken link -> $link"
      else
        [[ -e "$dir/$target" ]] || fail "$md: broken link -> $link"
      fi
    done < <(grep -oE '\]\([^)]+\)' "$md" | sed -E 's/^\]\(//; s/\)$//' || true)
  done < <(list_markdown)
}

check_secrets() {
  local pattern hits
  for pattern in "${SECRET_PATTERNS[@]}"; do
    hits="$(grep -rIlE --exclude-dir=.git --exclude-dir=build -e "$pattern" . || true)"
    [[ -z "$hits" ]] || fail "possible secret matching /$pattern/ in: $(tr '\n' ' ' <<<"$hits")"
  done
}

main() {
  cd -- "${1:-$(dirname -- "${BASH_SOURCE[0]}")/../..}"
  check_required
  check_links
  check_secrets
  if ((errors > 0)); then
    printf 'docs check: %d problem(s)\n' "$errors" >&2
    return 1
  fi
  printf 'docs check: OK (required files, local links, secret patterns)\n'
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
  main "$@"
fi
