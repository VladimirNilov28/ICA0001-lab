#!/usr/bin/env bats
# Unit tests for scripts/dev/check-docs.sh. They only use a temporary directory.

setup() {
  SCRIPT="$BATS_TEST_DIRNAME/../../scripts/dev/check-docs.sh"
  WORK="$(mktemp -d)"
}

teardown() {
  rm -rf -- "$WORK"
}

@test "broken relative link is reported" {
  printf '[x](missing.md)\n' > "$WORK/a.md"
  run bash -c 'source "$1"; cd "$2"; check_links; echo "errors=$errors"' _ "$SCRIPT" "$WORK"
  [[ "$output" == *"broken link"* ]]
  [[ "$output" == *"errors=1"* ]]
}

@test "valid relative link, anchor and external link pass" {
  printf '[a](b.md#top) [e](https://example.org/x)\n' > "$WORK/a.md"
  printf 'target\n' > "$WORK/b.md"
  run bash -c 'source "$1"; cd "$2"; check_links; echo "errors=$errors"' _ "$SCRIPT" "$WORK"
  [[ "$output" == "errors=0" ]]
}

@test "private key marker is detected" {
  # Built at runtime so this test file does not itself match the secret scan.
  printf -- '-----BEGIN %s PRIVATE KEY-----\n' OPENSSH > "$WORK/leak.txt"
  run bash -c 'source "$1"; cd "$2"; check_secrets; echo "errors=$errors"' _ "$SCRIPT" "$WORK"
  [[ "$output" == *"possible secret"* ]]
  [[ "$output" == *"errors=1"* ]]
}

@test "missing required files are reported" {
  run bash "$SCRIPT" "$WORK"
  [ "$status" -eq 1 ]
  [[ "$output" == *"missing required file: README.md"* ]]
}
