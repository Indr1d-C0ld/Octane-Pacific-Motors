# Quello che serve ai due pacchetti: si legge con «source»
R=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
VERSIONE=$(sed -n 's/^project(octane VERSION \([0-9.]*\).*/\1/p' "$R/engine/CMakeLists.txt")
[[ $VERSIONE =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "versione non trovata in engine/CMakeLists.txt"; exit 1; }
export SOURCE_DATE_EPOCH=${SOURCE_DATE_EPOCH:-$(git -C "$R" log -1 --format=%ct)}
# I dati che il gioco legge, e solo quelli che stanno in Git: niente schede del parco futuro e niente documenti
copia_dati() {
    mkdir -p "$1"
    git -C "$R" ls-files -z -- data | grep -zvE '^data/parco/|\.md$' | tar -C "$R" --null -T - -cf - | tar -C "$1" --strip-components=1 -xf -
    [ -f "$1/obiettivi.toml" ] || { echo "dati incompleti"; exit 1; }
}
leggimi() { sed "s/@V@/$VERSIONE/" "$R/tools/rilascio/LEGGIMI.txt" | python3 -c 'import sys; sys.stdout.write(sys.stdin.read().replace("@DOVE@", sys.argv[1]))' "$1"; }
