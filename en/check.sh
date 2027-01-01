#!/bin/sh
# Checks the proofs with AnTT and the results of the programs with Rust.
# ANTT=/path/to/rattle/antt sh en/check.sh
set -e
: "${ANTT:?ANTT is missing: the antt folder of the Rattle repository, already built}"
here=$(cd "$(dirname "$0")" && pwd); d=$(mktemp -d); trap 'rm -rf "$d"' EXIT
cp -r "$here/antt/src" "$d/"
sed "s#ANTT_PATH#$ANTT#g" "$here/antt/antt-project.json" > "$d/antt-project.json"
(cd "$d" && ANTT_CACHE_DIR="$d/cache" "$ANTT/target/release/antt" check --no-cache src > output.txt 2>&1) || { cat "$d/output.txt"; exit 1; }
grep -oE '[0-9]+ declaration\(s\) admitted, [0-9]+ not' "$d/output.txt" | tail -1
rustc -A warnings "$here/rust/programs.rs" -o "$d/programs" && "$d/programs"
