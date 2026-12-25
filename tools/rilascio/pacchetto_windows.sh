#!/bin/bash
# Lo zip per Windows 10 (1903) e 11 a 64 bit: Octane-Pacific-Motors-VERSIONE-windows-x86_64.zip. Si estrae e si apre octane.exe.
#   LLVM_MINGW=... SDL3_MINGW=.../x86_64-w64-mingw32 tools/rilascio/pacchetto_windows.sh CARTELLA_BUILD CARTELLA_USCITA
# La build si prepara con tools/rilascio/windows.cmake.
set -euo pipefail
source "$(dirname "$0")/comune.sh"
B=${1:?manca la cartella della build}; U=${2:?manca la cartella di uscita}
: "${LLVM_MINGW:?}" "${SDL3_MINGW:?}"
N=Octane-Pacific-Motors-$VERSIONE-windows-x86_64
P=$(mktemp -d); trap 'rm -rf -- "${P:?}"' EXIT
T=$P/$N; mkdir -p "$T/LICENZE"
grep -q '^OCTANE_DATI:STRING=data$' "$B/CMakeCache.txt" || { echo "la build non cerca i dati accanto al programma"; exit 1; }
"$LLVM_MINGW/bin/x86_64-w64-mingw32-strip" -o "$T/octane.exe" "$B/app/octane.exe"
cp "$SDL3_MINGW/bin/SDL3.dll" "$T/"
copia_dati "$T/data"
leggimi "Per giocare: estrarre tutta la cartella e aprire octane.exe. Windows può avvisare che
l'autore è sconosciuto, perché il programma non è firmato.
La partita si salva in %APPDATA%\\octane." | sed 's/$/\r/' > "$T/LEGGIMI.txt"
cp "$R/LICENSE" "$T/LICENZE/OCTANE-GPL-3.0.txt"
cp "$R/engine/terzi/tomlplusplus/LICENSE" "$T/LICENZE/tomlplusplus-MIT.txt"
cp "$SDL3_MINGW/../LICENSE.txt" "$T/LICENZE/SDL3-zlib.txt"
cp "$LLVM_MINGW/LICENSE.TXT" "$T/LICENZE/LLVM-libcxx-libunwind.txt"
cp "$LLVM_MINGW/x86_64-w64-mingw32/share/mingw32/COPYING.MinGW-w64-runtime.txt" "$T/LICENZE/mingw-w64-runtime.txt"
# Fuori dal pacchetto deve restare solo quello che Windows ha già
for d in $("$LLVM_MINGW/bin/llvm-objdump" -p "$T/octane.exe" "$T/SDL3.dll" | awk '/DLL Name:/ {print tolower($3)}' | sort -u); do
    [[ $d =~ ^(sdl3|kernel32|msvcrt|user32|gdi32|shell32|ole32|oleaut32|advapi32|imm32|winmm|version|setupapi|api-ms-win-crt-.*)\.dll$ ]] || { echo "manca $d"; exit 1; }
done
mkdir -p "$U"; Z=$(cd "$U" && pwd)/$N.zip
python3 - "$P" "$N" "$Z" "$SOURCE_DATE_EPOCH" <<'F'
import pathlib, sys, time, zipfile
p, n, z, quando = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3], time.gmtime(int(sys.argv[4]))[:6]
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as f:
    for x in sorted((p / n).rglob("*")):
        if x.is_file():
            i = zipfile.ZipInfo(str(x.relative_to(p)), quando)
            i.compress_type, i.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            f.writestr(i, x.read_bytes())
F
echo "$Z"
