#!/bin/sh
# Comprueba las demostraciones con AnTT y los resultados de los programas con Rust.
# ANTT=/ruta/a/rattle/antt sh herramientas/comprobar.sh
set -e
: "${ANTT:?Falta ANTT: la carpeta antt del repositorio de Rattle, ya compilada}"
aqui=$(cd "$(dirname "$0")" && pwd); d=$(mktemp -d); trap 'rm -rf "$d"' EXIT
cp -r "$aqui/antt/src" "$d/"
sed "s#RUTA_ANTT#$ANTT#g" "$aqui/antt/antt-project.json" > "$d/antt-project.json"
(cd "$d" && ANTT_CACHE_DIR="$d/cache" "$ANTT/target/release/antt" check --no-cache src > salida.txt 2>&1) || { cat "$d/salida.txt"; exit 1; }
grep -oE '[0-9]+ declaration\(s\) admitted, [0-9]+ not' "$d/salida.txt" | tail -1
rustc -A warnings "$aqui/rust/programas.rs" -o "$d/programas" && "$d/programas"
