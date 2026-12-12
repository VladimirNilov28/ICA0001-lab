#!/usr/bin/env bash
# Assemble the per-lab notes into ONE Markdown file for the final document.
#   labs/00-front.md, labs/lab01..06/notes.md, labs/99-sources-and-ai.md  ->  build/report.md
# Parts between <!-- working:start --> and <!-- working:end --> are working-only and are dropped.
# Evidence links (evidence/x) are rewritten to point at labs/labNN/evidence/ from build/.
# Output is generated and ignored by Git; edit the notes, never build/report.md.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

out=build/report.md
mkdir -p build

strip_working() {
  awk '/<!-- working:start -->/{skip=1} !skip{print} /<!-- working:end -->/{skip=0}'
}

{
  strip_working < labs/00-front.md
  for n in 01 02 03 04 05 06; do
    printf '\n\n'
    sed "s#](evidence/#](../labs/lab${n}/evidence/#g" "labs/lab${n}/notes.md" | strip_working
  done
  printf '\n\n'
  strip_working < labs/99-sources-and-ai.md
} > "$out"

echo "wrote $out ($(wc -l < "$out" | tr -d ' ') lines)"
# Reminders, not errors: the document is not ready while these remain.
for word in 'NOT RUN' 'BLOCKED' 'TODO' 'TBD'; do
  printf '  %-8s %s occurrence(s)\n' "$word" "$(grep -o "$word" "$out" | wc -l | tr -d ' ')"
done
