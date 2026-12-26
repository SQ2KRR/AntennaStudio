"""Helisa nad reflektorem i spirala płaska: krzywe r(φ), z(φ), długości i wzory empiryczne.

Wszystkie wymiary dotyczą osi drutu. Kąty rosną przeciwnie do zegara (wersja RHCP).
"""

from dataclasses import dataclass, replace
from math import asinh, atan, cos, degrees, exp, hypot, log, log10, pi, radians, sin, sqrt, tan

import numpy as np

ODCINKI_NA_ZWOJ = 32
ARCHIMEDES, LOGARYTMICZNA = "archimedes", "logarytmiczna"


@dataclass(frozen=True)
class Krzywa:
    """Ustawienia użytkownika, w długościach fali, żeby zmiana pasma skalowała antenę."""
    ramiona: int = 1            # helisa 1, 2 albo 4; spirala 2 albo 4
    zwoje: float = 6.0
    kat: float = 13.0           # helisa: pochylenie zwoju, stopnie
    obwod: float = 1.05         # helisa: dolny obwód / fala środka pasma
    stozek: float = 1.0         # helisa: promień górny / dolny
    rodzaj: str = ARCHIMEDES    # spirala
    obwod_zewn: float = 1.4     # spirala: zewnętrzny obwód / najdłuższa fala
    srednica_wewn: float = 0.05     # spirala: odstęp punktów zasilania / najkrótsza fala
    reflektor: bool = True      # spirala; helisa ma go zawsze
    odstep: float = 0.25        # spirala: wysokość nad reflektorem / fala środka pasma


# Pola, które dobiera program; reszta zostaje przy użytkowniku.
STROJONE = {"helisa": ("obwod", "kat"), "spirala": ("obwod_zewn", "odstep", "srednica_wewn")}


# --- Helisa --------------------------------------------------------------

@dataclass(frozen=True)
class Helisa:
    r_dol: float
    r_gora: float
    skok: float
    zwoje: float
    trzpien: float      # wysokość pierwszego zwoju nad masą
    ramiona: int

    def razy(self, skala):
        return replace(self, r_dol=self.r_dol * skala, r_gora=self.r_gora * skala, skok=self.skok * skala,
                       trzpien=self.trzpien * skala)

    @property
    def katy(self):
        return [2 * pi * n / self.ramiona for n in range(self.ramiona)]

    @property
    def wysokosc(self):
        return self.trzpien + self.skok * self.zwoje

    def polozenie(self, t, kat):
        """Punkt po `t` zwojach."""
        r = self.r_dol + (self.r_gora - self.r_dol) * t / self.zwoje
        return np.array([r * cos(kat + 2 * pi * t), r * sin(kat + 2 * pi * t), self.trzpien + self.skok * t])

    def punkty(self, kat, ile):
        """Łamana o długości krzywej, a nie krótsza od niej jak wielokąt wpisany."""
        promieniowo = np.array([_wyrownanie(2 * pi * self.zwoje / ile)] * 2 + [1.0])
        return np.array([self.polozenie(t, kat) for t in np.linspace(0, self.zwoje, ile + 1)]) * promieniowo

    @property
    def dlugosc(self):
        """Długość jednego drutu. Stożek to spirala Archimedesa rozciągnięta w pionie."""
        b = (self.r_gora - self.r_dol) / (2 * pi * self.zwoje)
        # Pionowa składowa dokłada się do promieniowej: ds² = (r² + b² + c²) dφ².
        c = hypot(b, self.skok / (2 * pi))
        if abs(b) < 1e-9:
            return self.trzpien + 2 * pi * self.zwoje * hypot(self.r_dol, c)
        return self.trzpien + abs(_pierwotna(self.r_gora, c) - _pierwotna(self.r_dol, c)) / abs(b)


def _wyrownanie(krok):
    """Ile razy powiększyć promień, żeby cięciwa miała długość łuku o kącie `krok`."""
    return (krok / 2) / sin(krok / 2)


def _pierwotna(r, c):
    """Całka z sqrt(r² + c²) dr."""
    return (r * hypot(r, c) + c ** 2 * asinh(r / c)) / 2


def helisa(p):
    """Helisa z ustawień; pochylenie i obwód liczone przy dolnym zwoju."""
    k, fala = p.krzywa, _fala(p.pasma[0].f)
    r_dol = k.obwod * fala / (2 * pi)
    return Helisa(r_dol, r_dol * k.stozek, k.obwod * fala * tan(radians(k.kat)), k.zwoje,
                  max(0.015 * fala, 2.5 * p.drut), k.ramiona)


@dataclass(frozen=True)
class SzacunekKrausa:
    """Wzory 5.9-5.12 dla jednoprzewodowej helisy osiowej. To oszacowanie, nie symulacja."""
    opor: float
    kierunkowosc: float     # dBi, bez strat i niedopasowania
    wiazka: float           # stopnie, szerokość połowy mocy
    zera: float             # stopnie, szerokość między pierwszymi zerami
    poza_zakresem: tuple    # powody, dla których wzoru nie wolno stosować


def szacunek_krausa(obwod, kat, zwoje, ramiona=1, stozek=1.0):
    """`obwod` w długościach fali, `kat` w stopniach."""
    skok = obwod * tan(radians(kat))
    czynnik = obwod * sqrt(zwoje * skok)
    powody = []
    if not 12 <= kat <= 15:
        powody.append(f"pochylenie {kat:.1f}° poza 12-15°")
    if not 0.75 <= obwod <= 1.33:
        powody.append(f"obwód {obwod:.2f} λ poza 0,75-1,33")
    if zwoje <= 3:
        powody.append("potrzeba więcej niż 3 zwojów")
    if ramiona != 1 or stozek != 1:
        powody.append("wzór dotyczy jednego przewodu na walcu")
    return SzacunekKrausa(140 * obwod, 10 * log10(15 * obwod ** 2 * zwoje * skok), 52 / czynnik, 115 / czynnik, tuple(powody))


# --- Spirala płaska ------------------------------------------------------

@dataclass(frozen=True)
class Spirala:
    r_wewn: float
    r_zewn: float
    zwoje: float
    ramiona: int
    rodzaj: str
    odstep: float       # nad reflektorem; 0 = bez reflektora
    drut: float

    def razy(self, skala):
        return replace(self, r_wewn=self.r_wewn * skala, r_zewn=self.r_zewn * skala, odstep=self.odstep * skala)

    @property
    def katy(self):
        return [2 * pi * n / self.ramiona for n in range(self.ramiona)]

    @property
    def wzrost(self):
        """b: mm na radian w spirali Archimedesa, bezwymiarowe w logarytmicznej."""
        if self.rodzaj == LOGARYTMICZNA:
            return log(self.r_zewn / self.r_wewn) / (2 * pi * self.zwoje)
        return (self.r_zewn - self.r_wewn) / (2 * pi * self.zwoje)

    def promien(self, kat):
        """Promień po obrocie o `kat` radianów od początku ramienia."""
        if self.rodzaj == LOGARYTMICZNA:
            return self.r_wewn * exp(self.wzrost * kat)
        return self.r_wewn + self.wzrost * kat

    def punkty(self, kat, gestosc=1):
        """Odcinki podobnej długości, gęstsze w środku, gdzie ramię najmocniej skręca."""
        katy = np.linspace(0, 2 * pi * self.zwoje, 4000)
        promienie = np.array([self.promien(k) for k in katy])
        srednie, przyrost = (promienie[1:] + promienie[:-1]) / 2, np.diff(katy)
        luk = np.hypot(np.diff(promienie), srednie * przyrost)
        miara = np.r_[0, np.cumsum(np.hypot(luk, 0.4 * self.r_zewn * przyrost))]
        ile = max(8, round(gestosc * miara[-1] / (2 * pi * self.r_zewn / ODCINKI_NA_ZWOJ)))
        wybrane = np.interp(np.linspace(0, miara[-1], ile + 1), miara, katy)
        kroki = np.gradient(wybrane)
        return np.array([[self.promien(k) * _wyrownanie(d) * cos(kat + k), self.promien(k) * _wyrownanie(d) * sin(kat + k), 0.0]
                         for k, d in zip(wybrane, kroki)])

    @property
    def dlugosc(self):
        """Długość ramienia ze wzoru zamkniętego."""
        b = self.wzrost
        if self.rodzaj == LOGARYTMICZNA:
            return sqrt(1 + b ** 2) * (self.r_zewn - self.r_wewn) / b
        return (_pierwotna(self.r_zewn, b) - _pierwotna(self.r_wewn, b)) / b

    @property
    def najmniejszy_odstep(self):
        """Odległość promieniowa osi sąsiednich ramion w najciaśniejszym miejscu, czyli przy środku."""
        krok = 2 * pi / self.ramiona
        return self.promien(krok) - self.r_wewn

    @property
    def kat_stycznej(self):
        """Stopnie między styczną a promieniem na obrzeżu."""
        b = self.wzrost if self.rodzaj == LOGARYTMICZNA else self.wzrost / self.r_zewn
        return degrees(atan(1 / b))


def spirala(p):
    k, b = p.krzywa, p.pasma[0]
    r_wewn = k.srednica_wewn * _fala(b.gora) / 2
    r_zewn = max(k.obwod_zewn * _fala(b.dol) / (2 * pi), 1.5 * r_wewn)
    return Spirala(r_wewn, r_zewn, k.zwoje, k.ramiona, k.rodzaj, k.odstep * _fala(b.f) if k.reflektor else 0.0, p.drut)


def gabaryty(p):
    """(średnica, wysokość) w osi drutu, bez reflektora i szkieletu."""
    if p.topologia == "helisa":
        h = helisa(p)
        return 2 * max(h.r_dol, h.r_gora), h.wysokosc
    s = spirala(p)
    return 2 * s.r_zewn, s.odstep


def promien_aktywny(f):
    """λ / 2π: gdzie dwuramienna spirala promieniuje. To nie jest zalecany promień końca."""
    return _fala(f) / (2 * pi)


# --- Zakresy -------------------------------------------------------------

def normalizuj(k, topologia_spiralna, p):
    """Zwraca (krzywa, uwagi) z wartościami, które da się zbudować i policzyć."""
    uwagi = []
    k = replace(k, zwoje=_przytnij(k.zwoje, 0.5, 20), kat=_przytnij(k.kat, 4, 40), obwod=_przytnij(k.obwod, 0.4, 2.0),
                stozek=_przytnij(k.stozek, 0.4, 1.8), obwod_zewn=_przytnij(k.obwod_zewn, 0.8, 4.0),
                srednica_wewn=_przytnij(k.srednica_wewn, 0.02, 0.25), odstep=_przytnij(k.odstep, 0.05, 0.5),
                rodzaj=k.rodzaj if k.rodzaj in (ARCHIMEDES, LOGARYTMICZNA) else ARCHIMEDES)
    if not topologia_spiralna:
        return replace(k, ramiona=k.ramiona if k.ramiona in (1, 2, 4) else 1), tuple(uwagi)
    k = replace(k, ramiona=4 if k.ramiona == 4 else 2)
    # Druty muszą się minąć w plastiku i mieścić w zakresie modelu cienkiego drutu.
    potrzeba = 2.5 * p.drut
    s = spirala(replace(p, krzywa=k))
    if 2 * s.r_wewn < potrzeba:
        k = replace(k, srednica_wewn=potrzeba / _fala(p.pasma[0].gora))
        s = spirala(replace(p, krzywa=k))
    if s.najmniejszy_odstep < potrzeba:
        nowe = k.zwoje
        while nowe > 0.5 and spirala(replace(p, krzywa=replace(k, zwoje=nowe))).najmniejszy_odstep < potrzeba:
            nowe -= 0.05
        uwagi.append(f"Liczba zwojów zmniejszona do {nowe:.2f}, bo przy tym drucie sąsiednie ramiona są za blisko.")
        k = replace(k, zwoje=nowe)
    return k, tuple(uwagi)


def _fala(f):
    return 299_792.458 / f


def _przytnij(x, od, do):
    return max(od, min(do, x))
