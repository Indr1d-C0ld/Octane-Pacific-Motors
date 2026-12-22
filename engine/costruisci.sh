#!/bin/bash
# Configura, compila e lancia le prove. Non serve sudo.
#   engine/costruisci.sh            compila e prova
#   engine/costruisci.sh --pulito   riparte da una cartella di build vuota
# OCTANE_BUILD sceglie un'altra cartella di build: ogni sessione di lavoro usa la propria.
set -euo pipefail
RADICE="$(cd "$(dirname "$0")/.." && pwd)"
BUILD="${OCTANE_BUILD:-$RADICE/engine/build}"
if [[ "${1:-}" == "--pulito" ]]; then rm -rf -- "$BUILD"; fi
cmake -S "$RADICE/engine" -B "$BUILD" -G Ninja >/dev/null
nice cmake --build "$BUILD"
nice ctest --test-dir "$BUILD" --output-on-failure -j "$(nproc)"
