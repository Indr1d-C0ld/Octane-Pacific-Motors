# Quello che serve ai due pacchetti: si legge con «source»
R=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
VERSIONE=$(sed -n 's/^project(octane VERSION \([0-9.]*\).*/\1/p' "$R/engine/CMakeLists.txt")
[[ $VERSIONE =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "versione non trovata in engine/CMakeLists.txt"; exit 1; }
export SOURCE_DATE_EPOCH=${SOURCE_DATE_EPOCH:-$(git -C "$R" log -1 --format=%ct)}
# I dati che il gioco legge, e solo quelli che stanno in Git: niente schede del parco futuro; i FORMATO.md e la guida servono a chi scrive mod.
# Accanto a «data» va «mod», con gli esempi
copia_dati() {
    mkdir -p "$1" "$(dirname "$1")/mod"
    git -C "$R" ls-files -z -- mod | tar -C "$R" --null -T - -cf - | tar -C "$(dirname "$1")/mod" --strip-components=1 -xf -
    [ -f "$(dirname "$1")/mod/english/cartellino.toml" ] && [ -f "$1/../mod/june/cartellino.toml" ] || { echo "mancano le mod d'esempio"; exit 1; }
    git -C "$R" ls-files -z -- data | grep -zvE '^data/parco/' | tar -C "$R" --null -T - -cf - | tar -C "$1" --strip-components=1 -xf -
    [ -f "$1/obiettivi.toml" ] && [ -f "$1/regole.toml" ] && [ -f "$1/guida_mod.md" ] || { echo "dati incompleti"; exit 1; }
}
leggimi() { sed "s/@V@/$VERSIONE/" "$R/tools/rilascio/LEGGIMI.txt" | python3 -c 'import sys; sys.stdout.write(sys.stdin.read().replace("@DOVE@", sys.argv[1]))' "$1"; }
