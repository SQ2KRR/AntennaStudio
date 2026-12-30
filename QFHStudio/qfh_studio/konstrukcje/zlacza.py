"""Gniazda antenowe i kable: wymiary do otworów i podglądu. Bez FreeCAD-a, wszystko w mm.

Układ gniazda: płyta leży w płaszczyźnie x = 0, wtyk przychodzi od strony -X, a końcówka do lutowania wystaje w +X.
Wymiary pochodzą z kart katalogowych różnych producentów. Przed drukiem zmierz swoje gniazdo suwmiarką.
"""
from qfh_studio.jezyk import T

from dataclasses import dataclass
from math import hypot


@dataclass(frozen=True)
class Gniazdo:
    klucz: str
    nazwa: str
    kolnierz: tuple         # (y, z); (0, 0) dla gniazd na nakrętkę
    grubosc: float
    rozstaw: tuple          # (y, z) między osiami otworów
    otwor: float            # w kołnierzu
    przepust: float         # otwór w płycie
    na_plasko: float        # wymiar otworu D; 0 = okrągły
    gwint: float            # średnica części pod wtyk
    wylot: float            # jej długość
    wtyk: tuple             # (średnica, długość) miejsca na wtyk
    koncowka: tuple         # (średnica, długość) styku do lutowania
    f_max: float            # MHz, do tylu ma sens w antenie
    zrodlo: str

    @property
    def na_nakretke(self):
        return not self.kolnierz[0]

    @property
    def klucz_nakretki(self):
        """Wymiar pod klucz; nakrętka siedzi po stronie lutowania."""
        return round(self.gwint * 1.26 + 0.2, 1) if self.na_nakretke else 0.0

    @property
    def obrys(self):
        """Bok kwadratu, który gniazdo zajmuje na płycie."""
        return max(*self.kolnierz, self.klucz_nakretki * 1.16 + 1)

    @property
    def miejsca(self):
        """(y, z) otworów na wkręty."""
        y, z = self.rozstaw
        if not (y or z):
            return ()
        return tuple((a * y / 2, b * z / 2) for a in ((1, -1) if y else (0,)) for b in ((1, -1) if z else (0,)))

    @property
    def promien_otworow(self):
        """Od osi do otworów kołnierza; tam w antenie GP zaczynają się przeciwwagi."""
        return hypot(*self.rozstaw) / 2 or self.klucz_nakretki / 2


_SMA = dict(gwint=6.35, wylot=9.5, wtyk=(9.4, 28.0), koncowka=(1.27, 4.0), f_max=6500.0)
_DUZE = dict(kolnierz=(25.4, 25.4), rozstaw=(18.24, 18.24), otwor=3.2, na_plasko=0.0, koncowka=(3.0, 6.0))
KABEL_BEZ_GNIAZDA = "kabel"

GNIAZDA = {g.klucz: g for g in (
    Gniazdo("sma4", "SMA, kołnierz na 4 otwory", (12.7, 12.7), 1.65, (8.64, 8.64), 2.6, 5.0, 0.0, **_SMA,
            zrodlo=T("Rysunki Amphenol RF 901-9204 i Samtec SMA-J-C4: kołnierz 12,7 mm, otwory co 8,64 mm.")),
    Gniazdo("sma2", "SMA, kołnierz na 2 otwory", (15.88, 5.64), 1.65, (12.22, 0.0), 2.6, 5.0, 0.0, **_SMA,
            zrodlo=T("Rysunki Amphenol RF: kołnierz 15,88 × 5,64 mm, otwory co 12,22 mm.")),
    Gniazdo("sma_n", "SMA na nakrętkę 1/4\"-36", (0.0, 0.0), 0.0, (0.0, 0.0), 0.0, 6.6, 6.0, **_SMA,
            zrodlo=T("Karty Radiall 9030-1023-006 i Samtec SMA-J-C-X-ST-BH1: otwór 6,5-6,6 mm, na płasko 5,9-6,1 mm.")),
    Gniazdo("rpsma4", "RP-SMA, kołnierz na 4 otwory", (12.7, 12.7), 1.65, (8.64, 8.64), 2.6, 5.0, 0.0, **_SMA,
            zrodlo=T("Kołnierz jak SMA. RP-SMA ma odwrócony styk: skręci się z SMA, ale nie połączy żyły. Tak mają routery Wi-Fi.")),
    Gniazdo("n4", "N, kołnierz na 4 otwory", grubosc=2.0, przepust=16.0, gwint=15.88, wylot=17.0, wtyk=(21.0, 45.0), f_max=3000.0, **_DUZE,
            zrodlo=T("Fairview FMCN5243 i TE: kołnierz 25,4 mm, otwory 3,2 mm co 18,24 mm (0,718 cala).")),
    Gniazdo("uhf4", "UHF (SO-239), kołnierz na 4 otwory", grubosc=2.0, przepust=16.0, gwint=15.88, wylot=14.0, wtyk=(19.0, 42.0), f_max=150.0, **_DUZE,
            zrodlo=T("Kołnierz jak gniazdo N. Ma niestałą impedancję, więc powyżej 150 MHz wybierz N, BNC albo SMA.")),
    Gniazdo("bnc", "BNC na nakrętkę 3/8\"-32", (0.0, 0.0), 0.0, (0.0, 0.0), 0.0, 9.8, 9.0, gwint=9.53, wylot=14.0, wtyk=(14.5, 36.0),
            koncowka=(1.5, 5.0), f_max=1000.0, zrodlo=T("Rosenberger J01001A0614: gwint 3/8-32 UNEF, otwór 9,7 mm. Istnieje też odmiana 1/2-28.")),
    Gniazdo("f", "F na nakrętkę 3/8\"-32", (0.0, 0.0), 0.0, (0.0, 0.0), 0.0, 9.8, 0.0, gwint=9.53, wylot=11.0, wtyk=(13.0, 25.0),
            koncowka=(1.2, 5.0), f_max=2200.0, zrodlo=T("Gwint 3/8-32 UNEF jak w sprzęcie TV-SAT. Kabel ma 75 Ω, więc SWR czytaj względem 75 Ω.")),
)}


@dataclass(frozen=True)
class Kabel:
    klucz: str
    nazwa: str
    srednica: float
    vf: float
    z0: float


KABLE = {k.klucz: k for k in (
    Kabel("rg316", "RG-316, PTFE, Ø 2,5 mm", 2.5, 0.695, 50), Kabel("rg174", "RG-174, Ø 2,8 mm", 2.8, 0.66, 50),
    Kabel("rg402", "RG-402, półsztywny, Ø 3,6 mm", 3.6, 0.695, 50), Kabel("rg58", "RG-58, Ø 5 mm", 5.0, 0.66, 50),
    Kabel("aircell5", "Aircell 5, Ø 5 mm", 5.0, 0.82, 50), Kabel("aircell7", "Aircell 7, Ø 7,3 mm", 7.3, 0.83, 50),
    Kabel("rg213", "RG-213, Ø 10,3 mm", 10.3, 0.66, 50))}
# Kable linii ćwierćfalowych. Pierwszy pasuje do pasm od ok. 1 GHz, następne do UKF.
LINIE_75 = {k.klucz: k for k in (
    Kabel("rg179", "RG-179, PTFE, Ø 2,5 mm", 2.5, 0.695, 75), Kabel("rg59", "RG-59, Ø 6,1 mm", 6.1, 0.66, 75),
    Kabel("rg6", "RG-6 / TV-SAT, Ø 6,9 mm", 6.9, 0.82, 75))}


def domyslne_gniazdo(f):
    return "sma4" if f > 300 else "n4" if f > 100 else "uhf4"


def domyslny_kabel(f):
    return "rg316" if f > 1000 else "rg58" if f > 30 else "rg213"


def domyslna_linia(f):
    return "rg179" if f > 700 else "rg59"
