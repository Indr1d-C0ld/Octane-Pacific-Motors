#!/usr/bin/env python3
"""L'icona del programma: la ruota della Mustang davanti al sole del piazzale, presi dalla schermata del garage.
Scrive octane.png (128 x 128) e octane.ico accanto a questo file."""
from pathlib import Path
from PIL import Image, ImageDraw

QUI = Path(__file__).resolve().parent
garage = Image.open(QUI.parent.parent / "docs/img/garage.png").convert("RGBA")
ico = garage.crop((652, 104, 780, 232))
sfondo = Image.new("RGBA", (128, 128))
# Cielo e sole fino all'orizzonte, sotto l'asfalto della notte
sfondo.paste(ico.crop((0, 0, 128, 92)), (0, 0))
d = ImageDraw.Draw(sfondo)
d.rectangle((0, 92, 127, 127), fill=(16, 14, 34, 255))
for y in range(94, 128, 6):
    d.line((0, y, 127, y), fill=(44, 30, 66, 255))
centro, raggio = (380, 343), 47
ruota = garage.crop((centro[0] - raggio, centro[1] - raggio, centro[0] + raggio + 1, centro[1] + raggio + 1))
tondo = Image.new("L", ruota.size)
ImageDraw.Draw(tondo).ellipse((0, 0, 2 * raggio, 2 * raggio), fill=255)
d.ellipse((13, 112, 114, 126), fill=(6, 6, 16, 255))
d.ellipse((15, 23, 113, 121), fill=(8, 8, 20, 255))
sfondo.paste(ruota, (64 - raggio, 72 - raggio), tondo)
angoli = Image.new("L", (128, 128))
ImageDraw.Draw(angoli).rounded_rectangle((0, 0, 127, 127), 18, fill=255)
sfondo.putalpha(angoli)
sfondo.save(QUI / "octane.png", optimize=True)
grande = sfondo.resize((256, 256), Image.NEAREST)
grande.save(QUI / "octane.ico", sizes=[(n, n) for n in (16, 24, 32, 48, 64, 128, 256)])
