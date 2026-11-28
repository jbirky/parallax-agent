#!/usr/bin/env bash
# Zips the parallax plugin's skills for claude.ai, one zip a skill, each with
# its folder at the top as claude.ai wants (<name>/SKILL.md). The person
# uploads them under Customize > Skills > + > Create skill > Upload a skill,
# beside the Parallax connector. Slash commands (disable-model-invocation)
# run only in Claude Code and are left out.
#
#   scripts/zip-skills.sh [out-dir]    (default dist/skills)
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
src=$root/plugins/parallax/skills
out=${1:-$root/dist/skills}
rm -rf "$out"
mkdir -p "$out"
out=$(cd "$out" && pwd)
for dir in "$src"/*/; do
  name=$(basename "$dir")
  skill=$dir/SKILL.md
  if grep -q '^disable-model-invocation: *true' "$skill"; then continue; fi
  # claude.ai's limits: a lowercase name matching the folder, and a
  # description of at most 1024 characters
  declared=$(sed -n 's/^name: *//p' "$skill" | head -1)
  [ "$declared" = "$name" ] || { echo "$name: SKILL.md names it '$declared'"; exit 1; }
  [[ "$name" =~ ^[a-z0-9-]{1,64}$ ]] || { echo "$name: not a valid skill name"; exit 1; }
  chars=$(sed -n 's/^description: *//p' "$skill" | head -1 | wc -m)
  [ "$chars" -le 1025 ] || { echo "$name: description is $((chars - 1)) characters, over 1024"; exit 1; }
  (cd "$src" && zip -qr "$out/$name.zip" "$name" -x '*.DS_Store' '*/__pycache__/*')
done
ls -1 "$out"
