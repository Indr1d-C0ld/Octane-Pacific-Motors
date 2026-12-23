"""La mano dei ritratti: volumi, ciocche e contorni dipinti quattro volte più grandi, poi portati a pixel dentro le rampe della tavolozza.

Ogni punto della tela grande ha una materia (una rampa di indici, dal buio alla luce) e un tono con la virgola. Alla fine:
  - dentro una materia il tono si arrotonda con una trama leggera, e i pixel rimasti soli si puliscono;
  - sul confine fra due materie si cerca, fra le tinte di quelle due rampe, la più vicina alla media: è l'antialias che si faceva a mano.
Nessun colore esce dalla tavolozza.
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

from paesaggio import PAL

K = 4
SOLE = np.array([0.62, -0.50, 0.60])          # da destra, dall'alto, un po' verso chi guarda
SOLE /= np.linalg.norm(SOLE)
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16 - 0.5


def _lab(rgb):
    """Oklab: le distanze fra due tinte somigliano a quelle che vede l'occhio."""
    v = np.asarray(rgb, float) / 255
    v = np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
    m = v @ np.array([[0.4122214708, 0.2119034982, 0.0883024619], [0.5363325363, 0.6806995451, 0.2817188376], [0.0514459929, 0.1073969566, 0.6299787005]])
    return np.cbrt(m) @ np.array([[0.2104542553, 1.9779984951, 0.0259040371], [0.7936177850, -2.4285922050, 0.7827717662], [-0.0040720468, 0.4505937099, -0.8086757660]])


LAB = _lab(PAL)


def curva(punti, chiusa=False, passi=10):
    """Una curva che passa per tutti i punti (Catmull-Rom)."""
    p = np.array(punti, float)
    n = len(p)
    t = (np.arange(passi) / passi)[:, None]
    u = []
    for i in range(n if chiusa else n - 1):
        a, b, d, e = (p[(i + k) % n] if chiusa else p[max(0, min(n - 1, i + k))] for k in (-1, 0, 1, 2))
        u.append(0.5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3))
    return np.vstack(u if chiusa else u + [p[-1:]])


def sfuma(a, r):
    return nd.gaussian_filter(np.asarray(a, np.float32), r * K, mode="nearest")


def campana(x):
    return np.exp(-0.5 * np.square(x))


class Tela:
    def __init__(self, w, h, materie):
        self.w, self.h = w, h
        self.nomi = ["vuoto", *materie]
        self.rampe = [None, *(np.array(r) for r in materie.values())]
        self.m = np.zeros((h * K, w * K), np.uint8)
        self.t = np.zeros((h * K, w * K), np.float32)
        self.fermi = np.zeros((h, w), bool)          # i pixel messi a mano: la pulizia non li tocca
        yy, xx = np.mgrid[0 : h * K, 0 : w * K]
        self.x, self.y = (xx + 0.5).astype(np.float32) / K, (yy + 0.5).astype(np.float32) / K

    def copia(self):
        u = object.__new__(Tela)
        u.__dict__.update(self.__dict__)
        u.m, u.t, u.fermi = self.m.copy(), self.t.copy(), self.fermi.copy()
        return u

    # ------------------------------------------------------------------ maschere
    def forma(self, *punti, dritta=False):
        im = Image.new("1", (self.w * K, self.h * K), 0)
        q = np.array(punti, float) if dritta else curva(punti, True)
        ImageDraw.Draw(im).polygon([tuple(v) for v in q * K], fill=1)
        return np.array(im)

    def tondo(self, x, y, rx, ry=None, gira=0.0):
        dx, dy = self.x - x, self.y - y
        if gira:
            c, s = np.cos(gira), np.sin(gira)
            dx, dy = dx * c + dy * s, dy * c - dx * s
        return (dx / rx) ** 2 + (dy / (ry or rx)) ** 2 < 1

    def nastro(self, punti, largo, passi=8):
        """Un tratto di larghezza variabile: (finestra, maschera, u da -1 a 1 di traverso, t da 0 a 1 lungo il tratto, tangente)."""
        p = curva(punti, False, passi)
        passo = np.linalg.norm(np.diff(p, axis=0), axis=1)
        s = np.minimum(1, np.concatenate([[0], np.cumsum(passo)]) / max(1e-6, passo.sum()))
        w = np.array([largo(v) for v in s]) if callable(largo) else np.full(len(s), float(largo))
        b = w.max() + 1
        x0, y0 = np.floor((p.min(0) - b) * K).astype(int)
        x1, y1 = np.ceil((p.max(0) + b) * K).astype(int)
        fin = (slice(max(0, y0), max(0, min(self.h * K, y1))), slice(max(0, x0), max(0, min(self.w * K, x1))))
        X, Y = self.x[fin], self.y[fin]
        if not X.size:
            return fin, np.zeros(X.shape, bool), X, X, (X, X)
        meglio, U, T, TX, TY = np.full(X.shape, 9.0, np.float32), np.zeros_like(X), np.zeros_like(X), np.zeros_like(X), np.zeros_like(X)
        for i in range(len(p) - 1):
            d = p[i + 1] - p[i]
            l2 = float(d @ d)
            if l2 < 1e-9:
                continue
            g = max(w[i], w[i + 1]) + 0.5          # solo il riquadro attorno a questo pezzetto
            a0, a1 = ((np.minimum(p[i], p[i + 1]) - g) * K).astype(int), np.ceil((np.maximum(p[i], p[i + 1]) + g) * K).astype(int)
            z = (slice(max(0, a0[1] - fin[0].start), max(0, a1[1] - fin[0].start)), slice(max(0, a0[0] - fin[1].start), max(0, a1[0] - fin[1].start)))
            xx, yy = X[z], Y[z]
            if not xx.size:
                continue
            q = np.clip(((xx - p[i, 0]) * d[0] + (yy - p[i, 1]) * d[1]) / l2, 0, 1)
            ex, ey = xx - (p[i, 0] + q * d[0]), yy - (p[i, 1] + q * d[1])
            r = np.hypot(ex, ey) / np.maximum(0.05, w[i] + q * (w[i + 1] - w[i]))
            k = r < meglio[z]
            l = l2 ** 0.5
            lato = np.sign(ex * -d[1] + ey * d[0])
            meglio[z][k], U[z][k], T[z][k] = r[k], (r * lato)[k], (s[i] + q * (s[i + 1] - s[i]))[k]
            TX[z][k], TY[z][k] = d[0] / l, d[1] / l
        return fin, meglio < 1, U, T, (TX, TY)

    # ------------------------------------------------------------------ pittura
    def posa(self, dove, materia, tono):
        i = self.nomi.index(materia)
        self.m[dove] = i
        self.t[dove] = tono[dove] if isinstance(tono, np.ndarray) else tono

    def tocca(self, quanto, su=None, dove=None):
        """Schiarisce o scurisce quello che c'è già, senza cambiarne la materia."""
        k = self.m > 0
        if su:
            k = np.isin(self.m, [self.nomi.index(n) for n in ([su] if isinstance(su, str) else su)])
        if dove is not None:
            k = k & dove
        self.t[k] += quanto[k] if isinstance(quanto, np.ndarray) else quanto

    def tratto(self, punti, largo, materia, tono, su=None, sfila=(0.0, 0.0)):
        """Un segno di pennello. `sfila`: quanto si assottiglia all'inizio e alla fine, da 0 a 1."""
        a, b = sfila
        def l(s):
            q = 1.0
            if a and s < a:
                q = min(q, 0.15 + 0.85 * (s / a) ** 0.8)
            if b and s > 1 - b:
                q = min(q, 0.15 + 0.85 * ((1 - s) / b) ** 0.8)
            return largo / 2 * q
        fin, k, u, _, _ = self.nastro(punti, l)
        if su:
            k = k & np.isin(self.m[fin], [self.nomi.index(n) for n in ([su] if isinstance(su, str) else su)])
        self.m[fin][k] = self.nomi.index(materia)
        self.t[fin][k] = tono
        return fin, k

    def ombra_di(self, maschera, dx, dy, r, quanto, su=None):
        """L'ombra che una forma getta su ciò che le sta dietro."""
        s = np.roll(maschera.astype(np.float32), (round(dy * K), round(dx * K)), (0, 1))
        self.tocca(-quanto * sfuma(s, r), su, ~maschera)

    # ------------------------------------------------------------------ volumi
    @staticmethod
    def gonfia(maschera, raggio, alto, liscio=1.5):
        """Una forma piatta diventa un cuscino: `raggio` è quanto ci mette a salire dal bordo."""
        d = np.minimum(nd.distance_transform_edt(maschera) / K / raggio, 1)
        return sfuma(alto * np.sqrt(1 - (1 - d) ** 2), liscio)

    @staticmethod
    def luce(z, sole=SOLE, giro=0.25):
        """Quanta luce prende ogni punto di un rilievo (in pixel): da 0 a 1. `giro`: quanto la luce scavalca il bordo dell'ombra."""
        gy, gx = np.gradient(z * K)
        n = 1 / np.sqrt(1 + gx * gx + gy * gy)
        return np.clip((-gx * n * sole[0] - gy * n * sole[1] + n * sole[2] + giro) / (1 + giro), 0, 1), (-gx * n, -gy * n, n)

    @staticmethod
    def lucido(normale, quanto=20, sole=SOLE):
        m = sole + np.array([0, 0, 1.0])
        m /= np.linalg.norm(m)
        return np.clip(normale[0] * m[0] + normale[1] * m[1] + normale[2] * m[2], 0, 1) ** quanto

    # ------------------------------------------------------------------ capelli
    def ciocca(self, punti, largo, materia, base, rilievo=1.6, lustro=None, forza=3.0, radice=0.25, punta=0.55, bordo=1.4, riga=0.0, seme=0):
        """Una ciocca: più larga in mezzo, tonda di traverso, con il lustro dove passa la fascia di luce."""
        def l(s):
            q = min(1.0, 0.35 + 0.65 * (s / radice) ** 0.7) if s < radice else 1.0
            return largo / 2 * (q if s < 1 - punta else min(q, max(0.05, ((1 - s) / punta) ** 0.75)))
        fin, k, u, t, (tx, ty) = self.nastro(punti, l)
        # la normale di traverso: a sinistra o a destra della tangente
        nx, ny = -ty * u, tx * u
        nz = np.sqrt(np.clip(1 - u * u, 0, 1))
        d = nx * SOLE[0] + ny * SOLE[1] + nz * SOLE[2]
        tono = base + rilievo * (d - 0.45) - bordo * np.clip(np.abs(u) - 0.72, 0, 1) / 0.28
        if riga:                  # i capelli dentro la ciocca
            tono = tono + riga * np.sin(u * 7 + seme) * (1 - np.abs(u))
        if lustro is not None:
            tono = tono + forza * lustro[fin] * np.clip(d + 0.15, 0, 1) ** 1.5
        i = self.nomi.index(materia)
        self.m[fin][k] = i
        self.t[fin][k] = tono[k]

    def chioma(self, guide, quante, largo, materia, base, seme=1, disordine=1.0, ordine="caso", buio=None, **altro):
        """Tante ciocche fra una linea guida e l'altra. `buio`: un campo che si somma al tono (l'ombra della massa)."""
        r = np.random.default_rng(seme)
        n = max(len(g) for g in guide)
        G = []
        for g in guide:                      # stesso numero di punti per tutte
            p = curva(g, False, 12)
            G.append(p[np.linspace(0, len(p) - 1, max(n, 5)).round().astype(int)])
        G = np.array(G)
        posti = np.linspace(0, len(G) - 1, quante)
        if ordine == "caso":
            r.shuffle(posti)
        elif ordine == "indietro":
            posti = posti[::-1]
        elif ordine == "centro":             # prima i lati, poi il mezzo
            posti = sorted(posti, key=lambda v: -abs(v - (len(G) - 1) / 2))
        for v in posti:
            i = min(len(G) - 2, int(v))
            p = G[i] + (v - i) * (G[i + 1] - G[i])
            p = p + r.normal(0, disordine, p.shape) * np.linspace(0.25, 1, len(p))[:, None]
            b = base + r.normal(0, 0.45)
            if buio is not None:
                q = p[len(p) // 2]
                b += float(buio[min(self.h * K - 1, max(0, int(q[1] * K))), min(self.w * K - 1, max(0, int(q[0] * K)))])
            self.ciocca(p, largo * r.uniform(0.75, 1.25), materia, b, seme=r.uniform(0, 6), **altro)

    # ------------------------------------------------------------------ dai volumi ai pixel
    def pixel(self, trama=0.45, contorno=None):
        """`trama`: larghezza della sfumatura a retino fra due toni, da 0 (bande nette) a 1; una sola o una per materia."""
        if not isinstance(trama, dict):
            trama = {"": trama}
        h, w = self.h, self.w
        def a_blocchi(a):
            return a.reshape(h, K, w, K).transpose(0, 2, 1, 3).reshape(h, w, K * K)
        M, T = a_blocchi(self.m), a_blocchi(self.t)
        n = len(self.rampe)
        conta = np.stack([(M == i).sum(2) for i in range(n)], 2)
        pieno = conta[:, :, 0] <= K * K // 2
        conta[:, :, 0] = 0
        primo = conta.argmax(2)
        quota = conta.max(2) / np.maximum(1, conta.sum(2))
        out = np.zeros((h, w), np.uint8)
        yy, xx = np.mgrid[0:h, 0:w]
        ret = BAYER[yy % 4, xx % 4]
        toni = np.full((h, w), -1)
        for i in range(1, n):
            q = pieno & (primo == i) & (quota >= 0.72)
            if not q.any():
                continue
            r = self.rampe[i]
            media = np.where(M == i, T, 0).sum(2) / np.maximum(1, conta[:, :, i])
            toni[q] = np.clip(np.floor(media + 0.5 + ret * trama.get(self.nomi[i], trama[""])), 0, len(r) - 1)[q].astype(int)
        toni = np.where(self.fermi, toni, self._pulisci(toni, np.where(pieno & (quota >= 0.72), primo, 0)))
        for i in range(1, n):
            q = pieno & (primo == i) & (quota >= 0.72)
            out[q] = self.rampe[i][toni[q]]
        # i confini
        for y, x in zip(*np.nonzero(pieno & (quota < 0.72))):
            v = M[y, x] > 0
            mm, tt = M[y, x][v], T[y, x][v]
            col, scelte = np.zeros(3), set()
            for j, t in zip(mm, tt):
                r = self.rampe[j]
                t = min(len(r) - 1, max(0, t))
                k = int(t)
                f = t - k
                col += LAB[r[k]] * (1 - f) + LAB[r[min(len(r) - 1, k + 1)]] * f
            for j in set(mm.tolist()):
                scelte.update(self.rampe[j].tolist())
            s = np.array(sorted(scelte))
            out[y, x] = s[np.square(LAB[s] - col / len(mm)).sum(1).argmin()]
        if contorno is not None:             # la sagoma: una linea scura, ma non dove batte il sole
            p = np.pad(out > 0, 1)
            p[-1] = True
            dentro = p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
            for y, x in zip(*np.nonzero((out > 0) & ~dentro)):
                if primo[y, x]:
                    out[y, x] = contorno(self.nomi[primo[y, x]], self.rampe[primo[y, x]], not p[y + 1, x + 2] or not p[y, x + 1])
        return out

    @staticmethod
    def _pulisci(toni, materia):
        """Un pixel tutto solo, più chiaro o più scuro di tutti e quattro i vicini della stessa materia, prende il tono del più vicino."""
        a = np.pad(toni, 1, constant_values=-1)
        m = np.pad(materia, 1)
        c, mc = a[1:-1, 1:-1], m[1:-1, 1:-1]
        v = np.stack([a[:-2, 1:-1], a[2:, 1:-1], a[1:-1, :-2], a[1:-1, 2:]])
        vm = np.stack([m[:-2, 1:-1], m[2:, 1:-1], m[1:-1, :-2], m[1:-1, 2:]])
        tutti = (vm == mc).all(0) & (mc > 0)
        su, giu = (v > c).all(0) & tutti, (v < c).all(0) & tutti
        # il retino regolare si salva: due passi più in là c'è un tono uguale
        b = np.pad(toni, 2, constant_values=-1)
        rete = np.stack([b[:-4, 2:-2], b[4:, 2:-2], b[2:-2, :-4], b[2:-2, 4:], b[1:-3, 1:-3], b[3:-1, 3:-1], b[1:-3, 3:-1], b[3:-1, 1:-3]])
        solo = (rete == c).sum(0) < 2
        u = c.copy()
        u[su & solo], u[giu & solo] = v.min(0)[su & solo], v.max(0)[giu & solo]
        return u
