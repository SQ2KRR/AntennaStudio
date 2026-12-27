"""Metalowy nośnik w metodzie momentów.

Nośnik leży w płaszczyźnie, w której z symetrii anteny nie ma pola wzdłuż jego osi, więc nie płynie w nim prąd podłużny.
Zostaje jego grubość. Walec o promieniu r zastępują dipole rozłożone wzdłuż osi:
elektryczne 2πε0r²·E⊥ oraz magnetyczne -πr²·H∥ i -2πr²·H⊥ (przewodzący walec w polu quasi-statycznym).
Porównanie z pełną siatką powierzchni i z NEC2 jest w RAPORT_TESTOW.md.
"""

from dataclasses import dataclass
from math import ceil, pi

import numpy as np

IMPEDANCJA_PROZNI = 376.730
LUSTRO = np.array([1.0, 1.0, -1.0])
OS = 2                          # nośnik biegnie wzdłuż X anteny, czyli Z modelu
KROK_FALI, KROK_ODLEGLOSCI = 1 / 30, 0.8
# Fale na obwodzie walca pomijamy, dlatego wzór kończy się na walcu o średnicy ok. λ/10.
NAJGRUBSZY = 0.1


@dataclass(frozen=True)
class Walec:
    """Odcinek nośnika: położenie osi (y, z), zakres x i promień, w mm."""
    y: float
    z: float
    x1: float
    x2: float
    r: float


class Walce:
    """Dodatek do macierzy momentów. Niewiadomych nie przybywa, więc strojenie prawie nie zwalnia."""

    def __init__(self, model, walce, dlugosc_fali):
        self.model = model
        czesci = [self._podziel(x, dlugosc_fali) for x in walce]
        self.punkty = np.concatenate([p for p, _ in czesci])
        self.waga = np.concatenate([w for _, w in czesci])         # r² · długość kawałka
        self.zrodla = [self._geometria(model.a, model.wektor)]
        if model.masa:
            self.zrodla.append(self._geometria(model.a * LUSTRO, model.wektor * LUSTRO))

    def _odleglosc(self, x):
        """Od osi walca do najbliższego drutu. Wyznacza gęstość punktów i kwadratury."""
        o = self.model.obserwacje
        obok = o[(o[:, OS] > x.x1) & (o[:, OS] < x.x2)]
        return max(np.hypot(obok[:, 0] - x.y, obok[:, 1] - x.z).min(), x.r) if len(obok) else x.r

    def _podziel(self, x, dlugosc_fali):
        krok = min(dlugosc_fali * KROK_FALI, KROK_ODLEGLOSCI * self._odleglosc(x))
        ile = max(4, ceil((x.x2 - x.x1) / krok))
        dl = (x.x2 - x.x1) / ile
        osie = x.x1 + (np.arange(ile) + 0.5) * dl
        return np.column_stack([np.full(ile, x.y), np.full(ile, x.z), osie]), np.full(ile, x.r ** 2 * dl)

    def _geometria(self, a, wektor):
        """Wektory od punktów kwadratury na drutach do punktów walca."""
        blisko = np.linalg.norm(self.punkty[:, None] - (a + wektor / 2)[None], axis=-1).min()
        wezly, wagi = np.polynomial.legendre.leggauss(4 if self.model.dl.max() < 2 * blisko else 12)
        lista = []
        for u, waga in zip((wezly + 1) / 2, wagi / 2):
            r = self.punkty[:, None] - (a + wektor * u)[None]
            lista.append((r, np.sqrt((r ** 2).sum(-1)), waga * self.model.dl))
        return wektor / self.model.dl[:, None], lista

    def _pola(self, k, zrodlo):
        """E i H w punktach walca od każdej funkcji bazowej: (punkty · 3, baza)."""
        m, (t, lista) = self.model, zrodlo
        g, gradient = 0, 0
        for r, dlugosc, waga in lista:
            czesc = np.exp(-1j * k * dlugosc) / (4 * pi * dlugosc) * waga
            g = g + czesc
            gradient = gradient - ((1 + 1j * k * dlugosc) / dlugosc ** 2 * czesc)[..., None] * r
        ile = 3 * len(self.punkty)
        a = (g[..., None] * t).transpose(0, 2, 1).reshape(ile, -1) @ m.prad
        fi = gradient.transpose(0, 2, 1).reshape(ile, -1) @ m.ladunek
        h = np.cross(gradient, t[None]).transpose(0, 2, 1).reshape(ile, -1) @ m.prad
        return -1j * IMPEDANCJA_PROZNI * (k * a + fi / k), h

    def operatory(self, k):
        """(dodatek do macierzy, momenty dipoli na jednostkę prądu bazy)."""
        e, h = self._pola(k, self.zrodla[0])
        for odbicie in self.zrodla[1:]:
            e2, h2 = self._pola(k, odbicie)
            e, h = e - e2, h - h2
        poprzeczne = np.array([1.0, 1.0, 0.0])
        waga_e = np.outer(self.waga, 2 * pi * poprzeczne).reshape(-1, 1)
        waga_h = np.outer(self.waga, 2 * pi * poprzeczne + pi * (1 - poprzeczne)).reshape(-1, 1)
        dodatek = -1j * k * (e.T @ (waga_e * e) / IMPEDANCJA_PROZNI + IMPEDANCJA_PROZNI * h.T @ (waga_h * h))
        return dodatek, np.vstack([1j * k / IMPEDANCJA_PROZNI * waga_e * e, -1j * k * waga_h * h])

    def pole(self, k, momenty, w):
        """Wkład dipoli do pola dalekiego w kierunku `w`, w tych samych jednostkach co prądy drutów."""
        elektryczne, magnetyczne = momenty.reshape(2, -1, 3)

        def suma(punkty, znak_e, znak_m):
            faza = np.exp(1j * k * (punkty @ w))
            return faza @ (elektryczne * znak_e) - np.cross(w, faza @ (magnetyczne * znak_m))
        wynik = suma(self.punkty, 1.0, 1.0)
        # Odbicie dipola elektrycznego i magnetycznego w blasze ma przeciwne znaki.
        return wynik + suma(self.punkty * LUSTRO, -LUSTRO, LUSTRO) if self.model.masa else wynik


__all__ = ["Walce", "Walec", "NAJGRUBSZY"]
