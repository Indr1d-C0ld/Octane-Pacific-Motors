#!/bin/bash
# Il pacchetto per Debian 13 e derivate: octane-pacific-motors_VERSIONE_amd64.deb. Non serve sudo.
#   tools/rilascio/pacchetto_debian.sh CARTELLA_BUILD CARTELLA_USCITA
# La build vuole: cmake ... -DOCTANE_DATI=/usr/share/games/octane-pacific-motors/data -DCMAKE_SKIP_RPATH=ON
set -euo pipefail
source "$(dirname "$0")/comune.sh"
B=${1:?manca la cartella della build}; U=${2:?manca la cartella di uscita}
N=octane-pacific-motors
P=$(mktemp -d); trap 'rm -rf -- "${P:?}"' EXIT
grep -q "^OCTANE_DATI:.*=/usr/share/games/$N/data$" "$B/CMakeCache.txt" || { echo "la build non cerca i dati in /usr/share/games/$N/data"; exit 1; }
T=$P/$N; D=$T/usr/share/doc/$N
install -Dsm755 "$B/app/octane" "$T/usr/games/$N"
copia_dati "$T/usr/share/games/$N/data"
install -Dm644 "$R/tools/rilascio/octane.png" "$T/usr/share/icons/hicolor/128x128/apps/$N.png"
mkdir -p "$T/usr/share/applications" "$D" "$T/DEBIAN" "$T/usr/share/man/man6"
cat > "$T/usr/share/applications/$N.desktop" <<F
[Desktop Entry]
Type=Application
Name=OCTANE · Pacific Motors
Comment=Simulatore di auto americane d'epoca in pixel art
Comment[en]=Pixel art simulator of classic American cars
Exec=$N
Icon=$N
Terminal=false
Categories=Game;Simulation;SportsGame;
Keywords=auto;corse;drag;muscle;street rod;
F
{ echo "OCTANE · Pacific Motors"; echo "https://github.com/Indr1d-C0ld/Octane-Pacific-Motors"; echo; echo "Copyright 2026 Indr1d-C0ld"
  echo "GNU General Public License versione 3: il testo completo è in /usr/share/common-licenses/GPL-3"; echo
  echo "toml++ (nel programma):"; cat "$R/engine/terzi/tomlplusplus/LICENSE"; } > "$D/copyright"
leggimi "La partita si salva in ~/.local/share/octane." > "$D/LEGGIMI.txt"
printf '%s (%s) stable; urgency=medium\n\n  * Versione %s: https://github.com/Indr1d-C0ld/Octane-Pacific-Motors/releases\n\n -- Indr1d-C0ld <102763446+Indr1d-C0ld@users.noreply.github.com>  %s\n' "$N" "$VERSIONE" "$VERSIONE" "$(LC_ALL=C date -R -d "@$SOURCE_DATE_EPOCH")" | gzip -9n > "$D/changelog.gz"
printf '.TH OCTANE-PACIFIC-MOTORS 6 "" "OCTANE %s"\n.SH NOME\noctane\\-pacific\\-motors \\- simulatore di auto americane d\x27epoca\n.SH USO\n.B octane\\-pacific\\-motors\n[\\-\\-partita FILE]\n.SH FILE\n~/.local/share/octane\n' "$VERSIONE" | gzip -9n > "$T/usr/share/man/man6/$N.6.gz"
# Le dipendenze le legge dal programma; la SDL3 può non essere installata qui, quindi si scrive a mano
mkdir -p "$P/x/debian"; echo "Source: $N" > "$P/x/debian/control"
DIP=$(cd "$P/x" && dpkg-shlibdeps --ignore-missing-info -l"$R/tools/deps/sysroot/usr/lib/x86_64-linux-gnu" -O "$T/usr/games/$N" 2>/dev/null | sed 's/^shlibs:Depends=//')
[[ $DIP == *libc6* && $DIP == *libstdc++6* ]] || { echo "dipendenze non lette: $DIP"; exit 1; }
[[ $DIP == *libsdl3-0* ]] || DIP="$DIP, libsdl3-0 (>= 3.2.0)"
cat > "$T/DEBIAN/control" <<F
Package: $N
Version: $VERSIONE
Architecture: amd64
Section: games
Priority: optional
Maintainer: Indr1d-C0ld <102763446+Indr1d-C0ld@users.noreply.github.com>
Installed-Size: $(du -sk "$T/usr" | cut -f1)
Depends: $DIP
Homepage: https://github.com/Indr1d-C0ld/Octane-Pacific-Motors
Description: simulatore di auto d'epoca in pixel art
 Sessantaquattro auto dal 1929 al 1969, ognuna con la sua scheda tecnica, i
 suoi interni e la sua officina. Quarto di miglio, strada di montagna, salita
 con dosso, canale dell'Acquedotto e Passo Alto di notte, contro
 sessantacinque rivali.
 .
 Grafica a 960x540 e 256 colori. Impostazioni per ogni aspetto del gioco e mod
 da accendere, creare e condividere. Testi in italiano, con una mod d'esempio
 che traduce i menu in inglese.
F
(cd "$T" && find usr -type f -print0 | sort -z | xargs -0 md5sum) > "$T/DEBIAN/md5sums"
find "$T" -type d -exec chmod 755 {} +; find "$T/usr/share" -type f -exec chmod 644 {} +
mkdir -p "$U"
dpkg-deb --root-owner-group -Zxz --build "$T" "$U/${N}_${VERSIONE}_amd64.deb"
