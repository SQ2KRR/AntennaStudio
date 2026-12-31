"""Symulacja konstrukcji drutowych, dopasowanie do kabla 50 Ω i strojenie wymiarów. Tylko numpy.

Liczy ta sama metoda momentów co dla QFH (`symulacja.Model`). Tamten model ma masę w płaszczyźnie z = 0,
a u nas reflektor stoi prostopadle do osi X, więc współrzędne są tu przestawiane cyklicznie: (x, y, z) → (y, z, x).
"""
from qfh_studio.jezyk import T

from dataclasses import dataclass
from math import ceil, inf, log10, pi, tan

import numpy as np

from ..symulacja import Model
from .podstawy import C, fala
from .walce import Walce

GESTOSC = 22                # odcinków na długość fali
IMPEDANCJA_PROZNI = 376.730
LUSTRO = np.array([1.0, 1.0, -1.0])
NIESKONCZONY = T("nieskończony")
ODRZUCONE = 1e9
ZMIANA_ODBICIA = 0.06       # tyle wolno zmienić się wynikowi po zagęszczeniu siatki
KABEL = 50.0


# --- Dopasowanie ---------------------------------------------------------

@dataclass(frozen=True)
class Dopasowanie:
    """Odcinek linii λ/4 między anteną a gniazdem. `zt` = 0 oznacza podłączenie wprost."""
    klucz: str
    nazwa: str
    zt: float
    kable: int = 1
    przekladnia: float = 1.0    # symetryzator: tyle razy zmniejsza opór anteny
    toroid: tuple = ()          # (zwoje od strony kabla, zwoje od strony anteny) na rdzeniu ferrytowym

    @property
    def cel(self):
        """Rezystancja anteny, którą ten układ zamienia dokładnie na 50 Ω."""
        if self.przekladnia != 1:
            return KABEL * self.przekladnia
        return self.zt ** 2 / KABEL if self.zt else KABEL


DOPASOWANIA = {d.klucz: d for d in (
    Dopasowanie("wprost", T("Wprost, 50 Ω"), 0.0),
    Dopasowanie("l75", T("λ/4 z kabla 75 Ω (z ok. 112 Ω)"), 75.0),
    Dopasowanie("l2x75", T("λ/4 z dwóch kabli 75 Ω równolegle (z ok. 28 Ω)"), 37.5, 2),
    Dopasowanie("l50_75", T("λ/4 z kabli 50 i 75 Ω równolegle (z ok. 18 Ω)"), 30.0, 2),
    Dopasowanie("petla4", T("Symetryzator 4:1 z pętli λ/2 kabla 50 Ω"), 0.0, 1, 4.0),
    Dopasowanie("tor1", T("Symetryzator 1:1 na rdzeniu FT240-43"), 0.0, 1, 1.0, (12, 12)),
    Dopasowanie("tor2", T("Transformator 2:1 na rdzeniu FT240-43"), 0.0, 1, 100 / 49, (7, 10)))}


def za_linia(z, d, f, f0):
    """Impedancja widziana przez gniazdo za odcinkiem ćwierćfalowym policzonym dla f0."""
    if d.klucz == "petla4":
        return za_petla_polfalowa(z, f, f0)
    if not d.zt:
        return z / d.przekladnia
    t = 1j * tan(min(pi / 2 * f / f0, pi - 1e-6)) if abs(f / f0 - 1) > 1e-9 else 1e12j
    return d.zt * (z + d.zt * t) / (d.zt + z * t)


def za_petla_polfalowa(z, f, f0, zk=KABEL):
    """Symetryzator 4:1: antena wisi między początkiem i końcem linii o długości λ/2 dla f0.

    Napięcie na końcu linii jest odwrócone, więc antena widzi dwa razy większe, a prąd dzieli się na pół.
    """
    kat = pi * f / f0
    c, js = np.cos(kat), 1j * zk * np.sin(kat)
    u = (c + js / z) / (1 + js / z)             # napięcie na początku przy 1 V na końcu
    prad = (u - 1) / z                          # przez antenę
    return complex(u / (1j * np.sin(kat) / zk - c * prad + prad))


def trojnik_cwiercfalowy(y, f, f0, znaki=(1, 1), zt=75.0):
    """Napięcia portów anteny i impedancja wspólnego wejścia.
    Dwie identyczne bezstratne linie λ/4 dla f0, odwrócenie portu przez znak.
    Równania ABCD uwzględniają również wzajemną admitancję obu anten.
    Nie modelujemy strat, złączy ani promieniowania kabla.
    """
    y = np.asarray(y, dtype=complex)
    znaki = np.asarray(znaki, dtype=complex)
    kat = pi * f / (2 * f0)
    c, js = np.cos(kat), 1j * np.sin(kat)
    v = np.linalg.solve(c * np.eye(len(znaki)) + js * zt * y, znaki)
    i = js / zt * v + c * (y @ v)
    i_we = np.vdot(znaki, i)
    return v, complex(1 / i_we) if abs(i_we) > 1e-15 else complex(inf)


def swr(z, z0=KABEL):
    if not np.isfinite(z) or z.real <= 0:
        return inf
    g = abs((z - z0) / (z + z0))
    return (1 + g) / (1 - g)


# --- Siatka --------------------------------------------------------------

def _obrot(q):
    x, y, z = q
    return np.array([y, z, x], float)


def _odcinki(os, dlugosc_fali, gestosc):
    wynik = []
    for a, b in zip(os, os[1:]):
        a, b = _obrot(a), _obrot(b)
        ile = max(1, ceil(np.linalg.norm(b - a) / dlugosc_fali * gestosc - 1e-9))
        punkty = a + (b - a) * np.linspace(0, 1, ile + 1)[:, None]
        wynik += list(zip(punkty[:-1], punkty[1:]))
    return wynik


def _krata(boki, dlugosc_fali, gestosc=10):
    """Skończony reflektor jako siatka drutów. Promień 1/(2π) oczka zachowuje powierzchnię metalu."""
    wezly = [np.linspace(-b / 2, b / 2, max(2, ceil(b / dlugosc_fali * gestosc)) + 1) for b in boki]
    ys, zs = wezly
    odcinki = [(np.array([a, z, 0.0]), np.array([b, z, 0.0])) for z in zs for a, b in zip(ys, ys[1:])]
    odcinki += [(np.array([y, a, 0.0]), np.array([y, b, 0.0])) for y in ys for a, b in zip(zs, zs[1:])]
    return odcinki, max(ys[1] - ys[0], zs[1] - zs[0]) / (2 * pi)


class Uklad:
    """Przewody z jednym lub kilkoma wejściami, z reflektorem albo bez. `walce` to metalowy nośnik."""

    def __init__(self, przewody, f0, reflektor=None, gestosc=GESTOSC, walce=(), gestosc_kraty=10):
        d = fala(f0)
        anteny, promienie = [], []
        zasilane = [p for p in przewody if p.port]
        for p in zasilane:
            odcinki = [tuple(_obrot(q) for q in p.port)]
            for os in p.osie:
                odcinki += _odcinki(os, d, gestosc)
            anteny.append(odcinki)
            promienie += [p.srednica / 2] * len(odcinki)
        for p in (p for p in przewody if not p.port):
            odcinki = [o for os in p.osie for o in _odcinki(os, d, gestosc)]
            anteny[-1] = anteny[-1] + odcinki
            promienie += [p.srednica / 2] * len(odcinki)
        if isinstance(reflektor, tuple):
            krata, promien = _krata(reflektor, d, gestosc_kraty)
            anteny[-1] = anteny[-1] + krata
            promienie += [promien] * len(krata)
        self.wejscia, self.znane = len(zasilane), {}
        self.model = Model(anteny, np.array(promienie), masa=reflektor == NIESKONCZONY)
        self.walce = Walce(self.model, walce, d) if walce else None

    def _rozwiaz(self, f):
        """Prądy odcinków przy 1 V kolejno na każdym wejściu, a za nimi momenty dipoli nośnika.

        Macierz układu jest wspólna dla wszystkich wejść, więc liczymy ją raz.
        """
        if f not in self.znane:
            m, k = self.model, 2 * pi * f / C
            macierz, wynik = m._macierz(k), m.prad
            if self.walce:
                dodatek, momenty = self.walce.operatory(k)
                macierz, wynik = macierz + dodatek, np.vstack([m.prad, momenty])
            self.znane[f] = wynik @ np.linalg.solve(macierz, m.prad[m.wejscia].T)
        return self.znane[f]

    def admitancja(self, f):
        """Macierz Y wszystkich wejść."""
        return self._rozwiaz(f)[self.model.wejscia]

    def prady(self, f, napiecia=(1.0,)):
        return self._rozwiaz(f) @ np.asarray(napiecia)

    def pole(self, f, prady, kierunek):
        """Wektor pola dalekiego w układzie konstrukcji, bez wspólnego mnożnika."""
        m, k = self.model, 2 * pi * f / C
        w = _obrot(kierunek)
        w = w / np.linalg.norm(w)
        srodki = (m.a + m.b) / 2
        druty = prady[:len(srodki)]
        e = (druty * np.exp(1j * k * (srodki @ w))) @ m.wektor
        if m.masa:
            e = e - (druty * np.exp(1j * k * ((srodki * LUSTRO) @ w))) @ (m.wektor * LUSTRO)
        if self.walce:
            e = e + self.walce.pole(k, prady[len(srodki):], w)
        e = e - (e @ w) * w
        return np.array([e[2], e[0], e[1]])

    def zysk(self, f, prady, moc, kierunek):
        """dBi względem mocy wejściowej, w obu polaryzacjach razem."""
        k = 2 * pi * f / C
        gestosc = k ** 2 * IMPEDANCJA_PROZNI / (8 * pi) * (abs(self.pole(f, prady, kierunek)) ** 2).sum() / moc
        return 10 * log10(max(gestosc, 1e-6))


# --- Wyniki --------------------------------------------------------------

@dataclass(frozen=True)
class Punkt:
    """Jedna częstotliwość: antena, a potem to, co widzi gniazdo za układem dopasowania."""
    f: float
    z: complex
    z_gniazda: complex
    zysk: float
    tyl: float              # zysk do tyłu; nan, gdy model go nie zna
    ar: float = float("nan")

    @property
    def swr(self):
        return swr(self.z_gniazda)

    @property
    def zysk_realizowany(self):
        """Zysk kierunkowy po uwzględnieniu niedopasowania do 50 Ω; bez strat materiału i kabla."""
        gamma = (self.z_gniazda - KABEL) / (self.z_gniazda + KABEL) if self.z_gniazda.real > 0 else 1
        return self.zysk + 10 * log10(max(1e-12, 1 - abs(gamma)**2))

    @property
    def przod_tyl(self):
        return self.zysk - self.tyl


@dataclass(frozen=True)
class Wynik:
    skan: tuple                 # punkty szerszego zakresu
    pasmo: tuple                # punkty w wymaganym paśmie
    dopasowanie: Dopasowanie
    f0: float
    charakterystyka: tuple      # (kąty w stopniach, zysk) w płaszczyźnie poziomej
    zmiana_odbicia: float
    bez_nosnika: object = None  # Punkt w środku pasma bez metalowego nośnika; None, gdy nośnika nie ma albo nie przewodzi

    aktualny_model: bool = True

    @property
    def swr(self):
        return max(p.swr for p in self.pasmo)

    @property
    def srodek(self):
        return min(self.pasmo, key=lambda p: abs(p.f - self.f0))

    @property
    def zbiezny(self):
        return self.aktualny_model and self.zmiana_odbicia <= ZMIANA_ODBICIA


def czestotliwosci(dol, gora, ile=3):
    if gora / dol - 1 < 1e-4:
        return [(dol + gora) / 2]
    return [float(f) for f in np.linspace(dol, gora, ile)]


# --- Strojenie -----------------------------------------------------------

def szukaj(koszt, start, kroki, zaciesnienia=4):
    """Szukanie po osiach dla dowolnej liczby wymiarów: krok maleje, gdy żaden ruch nie pomaga."""
    znane = {}

    def licz(punkt):
        klucz = tuple(round(x, 7) for x in punkt)
        if klucz not in znane:
            znane[klucz] = koszt(punkt)
        return znane[klucz]

    najlepszy, wartosc, kroki = tuple(start), licz(tuple(start)), list(kroki)
    while zaciesnienia:
        poprzedni = najlepszy
        for i, krok in enumerate(kroki):
            for znak in (1, -1):
                punkt = tuple(x + znak * krok * (n == i) for n, x in enumerate(najlepszy))
                while licz(punkt) < wartosc - 1e-6:
                    najlepszy, wartosc = punkt, licz(punkt)
                    punkt = tuple(x + znak * krok * (n == i) for n, x in enumerate(najlepszy))
        if najlepszy == poprzedni:
            kroki = [k / 2 for k in kroki]
            zaciesnienia -= 1
    return najlepszy, wartosc
