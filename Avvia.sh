#!/bin/bash
set -eu
cd "$(dirname "$0")/gioco"
if [ ! -f scocche.dat ]; then
    echo "Prima dell'avvio esegui dalla radice di OCTANE: python3 importa.py CARTELLA_SR1 CARTELLA_SR2" >&2
    exit 1
fi
exec python3 pacific.py "$@"
