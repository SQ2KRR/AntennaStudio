"""Rysowanie brył bez okna 3D: bufor głębokości w numpy i zarysy tam, gdzie zmienia się część, głębokość albo kierunek ściany.

Dzięki temu rysunek złożeniowy powstaje tak samo w programie, w teście i w eksporcie, a zasłonięte krawędzie znikają same.
"""

import base64
import struct
import zlib
from dataclasses import dataclass

import numpy as np

KOLORY = {"druk": (0.62, 0.74, 0.93), "metal": (0.88, 0.55, 0.30), "nosnik": (0.80, 0.82, 0.85), "zlacze": (0.96, 0.78, 0.25),
          "kabel": (0.30, 0.33, 0.38), "blacha": (0.86, 0.88, 0.90), "sruba": (0.60, 0.63, 0.67), "symetryzator": (0.45, 0.47, 0.52)}
LINIA_DRUTU = 5         # pikseli obrazu; cieńszy drut na rysunku całej anteny ginie
SWIATLO = np.array([0.35, -0.55, 0.76])
KRAWEDZ = np.array([28, 34, 42], np.uint8)
IZOMETRIA, Z_PRZODU, Z_BOKU, Z_GORY, Z_TYLU = (1.0, -1.15, 0.75), (1.0, 0.0, 0.0), (0.0, -1.0, 0.0), (0.0, 0.0, 1.0), (-1.0, -0.9, 0.7)


@dataclass(frozen=True)
class Obraz:
    """Gotowy widok: piksele, skala i miejsca, w których widać poszczególne części."""
    dane: str               # PNG w base64
    szer: int
    wys: int
    skala: float            # pikseli obrazu na mm
    srodek: tuple           # rzut środka sceny w mm
    osie: tuple             # (w prawo, w górę) jako wektory
    widoczne: dict          # numer części → (x, y) w pikselach obrazu

    def piksel(self, punkt):
        """Położenie punktu 3D na obrazie."""
        u, v = (float(np.dot(punkt, os)) for os in self.osie)
        return self.szer / 2 + (u - self.srodek[0]) * self.skala, self.wys / 2 - (v - self.srodek[1]) * self.skala


def _osie(kierunek):
    d = np.array(kierunek, float)
    d /= np.linalg.norm(d)
    gora = np.array([0.0, 0.0, 1.0]) if abs(d[2]) < 0.99 else np.array([1.0, 0.0, 0.0])
    prawo = np.cross(gora, d)
    prawo /= np.linalg.norm(prawo)
    return prawo, np.cross(d, prawo), d


def trojkaty(ksztalt, odchylka, kat=0.45):
    """(punkty, ściany). `Shape.tessellate` dzieli łuki tak gęsto, że jeden zagięty drut ma 50 tysięcy trójkątów."""
    import MeshPart
    return MeshPart.meshFromShape(Shape=ksztalt, LinearDeflection=odchylka, AngularDeflection=kat).Topology


def _trojkaty(czesci, odchylka):
    """Tablice wierzchołków (n, 3, 3) i numerów części."""
    wszystkie, numery = [], []
    for i, c in enumerate(czesci):
        if c.ksztalt.isNull():
            continue
        punkty, sciany = trojkaty(c.ksztalt, odchylka)
        if not sciany:
            continue
        p = np.array([tuple(q) for q in punkty], float)
        wszystkie.append(p[np.array(sciany)])
        numery.append(np.full(len(sciany), i))
    return np.concatenate(wszystkie), np.concatenate(numery)


def narysuj(czesci, kierunek, szer, wys, wyroznione=(), przyblizenie=None):
    """`wyroznione`: numery części w pełnym kolorze, reszta blednie. `przyblizenie`: (środek 3D, promień w mm)."""
    prawo, gora, d = _osie(kierunek)
    gabaryt = max((max(c.ksztalt.BoundBox.DiagonalLength, 0.1) for c in czesci if not c.ksztalt.isNull()), default=1.0)
    zasieg = przyblizenie[1] if przyblizenie else gabaryt
    t, numer = _trojkaty(czesci, max(zasieg / 700, 0.02))
    normalne = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    normalne /= np.maximum(np.linalg.norm(normalne, axis=1), 1e-12)[:, None]
    # Ściany odwrócone tyłem i tak zasłoni przód tej samej bryły.
    przodem = normalne @ d > 1e-6
    t, numer, normalne = t[przodem], numer[przodem], normalne[przodem]
    xyz = np.stack([t @ prawo, t @ gora, t @ d], -1)
    if przyblizenie:
        srodek = np.array([np.dot(przyblizenie[0], prawo), np.dot(przyblizenie[0], gora)])
        skala = min(szer, wys) / 2 / przyblizenie[1]
    else:
        dol, szczyt = xyz[..., :2].reshape(-1, 2).min(0), xyz[..., :2].reshape(-1, 2).max(0)
        srodek, rozmiar = (dol + szczyt) / 2, np.maximum(szczyt - dol, 1e-6)
        skala = 0.97 * min(szer / rozmiar[0], wys / rozmiar[1])
    piksele = np.empty_like(xyz)
    piksele[..., 0] = szer / 2 + (xyz[..., 0] - srodek[0]) * skala
    piksele[..., 1] = wys / 2 - (xyz[..., 1] - srodek[1]) * skala
    piksele[..., 2] = xyz[..., 2]
    glebia, ktory = _bufor(piksele, szer, wys)
    rgb, widoczne = _pokoloruj(czesci, numer, normalne, glebia, ktory, skala, set(wyroznione))
    for i, c in enumerate(czesci):
        if getattr(c, "os", ()) and not c.ksztalt.isNull() and c.os[1] * skala < LINIA_DRUTU:
            _pogrub(rgb, c, i, widoczne, _kolor(c, i, set(wyroznione)), lambda q: (szer / 2 + (np.dot(q, prawo) - srodek[0]) * skala, wys / 2 - (np.dot(q, gora) - srodek[1]) * skala))
    return Obraz(_png(rgb), szer, wys, skala, tuple(srodek), (prawo, gora), widoczne)


def _pogrub(rgb, c, numer, widoczne, kolor, na_piksel):
    """Drut o stałej grubości na obrazie, niezależnie od skali. Najdłuższy odcinek dostaje miejsce na dymek."""
    wys, szer, _ = rgb.shape
    pol, najdluzszy = LINIA_DRUTU // 2, 0.0
    for os in c.os[0]:
        for a, b in zip(os, os[1:]):
            (x1, y1), (x2, y2) = na_piksel(a), na_piksel(b)
            dlugosc = float(np.hypot(x2 - x1, y2 - y1))
            if dlugosc > 50 * max(szer, wys):
                continue        # duże zbliżenie: bryła jest wtedy i tak dobrze widoczna
            t = np.linspace(0, 1, max(2, int(dlugosc) + 1))
            xs, ys = np.round(x1 + (x2 - x1) * t).astype(int), np.round(y1 + (y2 - y1) * t).astype(int)
            for dx in range(-pol, pol + 1):
                for dy in range(-pol, pol + 1):
                    x, y = xs + dx, ys + dy
                    w = (x >= 0) & (x < szer) & (y >= 0) & (y < wys)
                    rgb[y[w], x[w]] = [int(200 * k) for k in kolor]
            if dlugosc > najdluzszy:
                najdluzszy = dlugosc
                widoczne[numer] = int(np.clip((x1 + x2) / 2, 0, szer - 1)), int(np.clip((y1 + y2) / 2, 0, wys - 1))


def _bufor(p, szer, wys):
    """Dla każdego piksela głębokość i numer najbliższego trójkąta."""
    glebia, ktory = np.full((wys, szer), -np.inf), np.full((wys, szer), -1, np.int64)
    a, b, c = p[:, 0], p[:, 1], p[:, 2]
    pole = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])
    od = np.maximum(np.floor(p[..., :2].min(1) - 0.5), 0).astype(int)
    do = np.minimum(np.ceil(p[..., :2].max(1) + 0.5), (szer, wys)).astype(int)
    for i in np.nonzero((np.abs(pole) > 1e-9) & (do > od).all(1))[0]:
        x = np.arange(od[i, 0], do[i, 0]) + 0.5
        y = (np.arange(od[i, 1], do[i, 1]) + 0.5)[:, None]
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = p[i]
        wb = ((x - ax) * (cy - ay) - (cx - ax) * (y - ay)) / pole[i]
        wc = ((bx - ax) * (y - ay) - (x - ax) * (by - ay)) / pole[i]
        z = az + wb * (bz - az) + wc * (cz - az)
        okno = glebia[od[i, 1]:do[i, 1], od[i, 0]:do[i, 0]]
        maska = (wb >= -1e-6) & (wc >= -1e-6) & (wb + wc <= 1 + 1e-6) & (z > okno)
        okno[maska] = z[maska]
        ktory[od[i, 1]:do[i, 1], od[i, 0]:do[i, 0]][maska] = i
    return glebia, ktory


def _pokoloruj(czesci, numer, normalne, glebia, ktory, skala, wyroznione):
    tlo = ktory < 0
    nr = np.where(tlo, -1, numer[ktory])
    n = np.where(tlo[..., None], 0.0, normalne[ktory])
    paleta = np.array([_kolor(c, i, wyroznione) for i, c in enumerate(czesci)] + [(1.0, 1.0, 1.0)])
    jasnosc = 0.60 + 0.40 * np.abs(n @ (SWIATLO / np.linalg.norm(SWIATLO)))
    rgb = np.clip(paleta[nr] * np.where(tlo, 1.0, jasnosc)[..., None] * 255, 0, 255).astype(np.uint8)
    zarys = np.zeros(nr.shape, bool)
    skok = 3.0 / skala + 0.3     # mm głębokości między sąsiednimi pikselami, który oznacza osobną krawędź
    z = np.where(tlo, -1e6, glebia)
    for os in (0, 1):
        a, b = [slice(None)] * 2, [slice(None)] * 2
        a[os], b[os] = slice(None, -1), slice(1, None)
        a, b = tuple(a), tuple(b)
        zarys[a] |= (nr[a] != nr[b]) | (np.abs(z[a] - z[b]) > skok * 4) | ((n[a] * n[b]).sum(-1) < 0.8) & ~tlo[a] & ~tlo[b]
    rgb[zarys] = KRAWEDZ
    return rgb, _srodki(nr, len(czesci))


def _kolor(c, i, wyroznione):
    kolor = np.array(KOLORY.get(c.rodzaj, (0.7, 0.7, 0.7)))
    if not wyroznione:
        return tuple(kolor)
    return (0.93, 0.36, 0.13) if i in wyroznione else tuple(0.25 * kolor + 0.72)


def _srodki(nr, ile):
    """Dla każdej widocznej części piksel leżący naprawdę na niej, możliwie w środku widocznego obszaru."""
    wynik = {}
    ys, xs = np.nonzero(nr >= 0)
    numery = nr[ys, xs]
    kolejnosc = np.argsort(numery, kind="stable")
    ys, xs, numery = ys[kolejnosc], xs[kolejnosc], numery[kolejnosc]
    granice = np.searchsorted(numery, np.arange(ile + 1))
    for i in range(ile):
        x, y = xs[granice[i]:granice[i + 1]], ys[granice[i]:granice[i + 1]]
        if len(x) < 6:
            continue
        najblizszy = np.argmin((x - x.mean()) ** 2 + (y - y.mean()) ** 2)
        wynik[i] = int(x[najblizszy]), int(y[najblizszy])
    return wynik


def _png(rgb):
    wys, szer, _ = rgb.shape
    surowe = np.concatenate([np.zeros((wys, 1), np.uint8), rgb.reshape(wys, -1)], 1).tobytes()

    def kawalek(nazwa, dane):
        return struct.pack(">I", len(dane)) + nazwa + dane + struct.pack(">I", zlib.crc32(nazwa + dane))
    return base64.b64encode(b"\x89PNG\r\n\x1a\n" + kawalek(b"IHDR", struct.pack(">IIBBBBB", szer, wys, 8, 2, 0, 0, 0))
                            + kawalek(b"IDAT", zlib.compress(surowe, 6)) + kawalek(b"IEND", b"")).decode("ascii")
