"""Anteny Wi-Fi 2,4 GHz: monopol, dipol tulejowy, biquad i kolinearna. Bez zależności od FreeCAD-a.

Żaden wzór z anten QFH nie jest tu używany. Wymiary w długościach fali w wolnej przestrzeni są punktem
odniesienia, a nie gotową odpowiedzią: długości rezonansowe dobiera symulacja tych samych drutów.
Układ: wejście w z = 0, promiennik w górę. Biquad leży w płaszczyźnie z = odstęp nad reflektorem z = 0.
"""
from qfh_studio.jezyk import T

from dataclasses import dataclass, replace
from math import cos, hypot, log10, pi, radians, sin, sqrt

import numpy as np

from . import obliczenia as obl, strojenie
from .symulacja import Model, _lamana, _podziel

MONOPOL, DIPOL, BIQUAD, KOLINEARNA = "monopol", "dipol", "biquad", "kolinearna"
TOPOLOGIE = (MONOPOL, DIPOL, BIQUAD, KOLINEARNA)
NAZWY = {MONOPOL: T("Monopol z przeciwwagami"), DIPOL: T("Dipol tulejowy"), BIQUAD: T("Biquad z reflektorem"),
         KOLINEARNA: T("Kolinearna z pętlą fazującą")}
PASMO = (2400.0, 2483.5)    # MHz
F_DOL, F_GORA = 2300.0, 2600.0
KLATKA = 8                  # tyle drutów udaje w modelu ściankę rurki dipola
KOLNIERZ_SMA = 8.64 / sqrt(2)    # mm od osi do otworów w kołnierzu 12,7 mm; tam zaczynają się przeciwwagi
ZASILANIE = 1.5             # mm, stała szczelina wejścia; zależna od siatki nie dałaby zbieżności


@dataclass(frozen=True)
class AntenaWifi:
    """Długości w falach środka pasma, wymiary gotowych elementów w mm."""
    topologia: str = MONOPOL
    dol: float = PASMO[0]
    gora: float = PASMO[1]
    drut: float = 1.384             # mm, goła średnica
    skala: float = 1.0              # wykonanie / symulacja; 1 = bez kalibracji
    promiennik: float = 0.235       # monopol, dipol: górne ramię; kolinearna: dolny odcinek
    przeciwwaga: float = 0.25       # monopol i kolinearna: długość jednej przeciwwagi; dipol: tuleja
    przeciwwagi: int = 4
    kat_przeciwwag: float = 45.0    # stopnie poniżej poziomu
    tuleja: float = 8.0             # mm, zewnętrzna średnica rurki dipola
    bok: float = 0.25               # biquad: bok kwadratu
    odstep: float = 0.125           # biquad: wysokość nad reflektorem
    gorny: float = 0.48             # kolinearna: górny odcinek półfalowy
    petla: float = 0.23             # kolinearna: długość zwartego odcinka fazującego
    rozstaw: float = 5.0            # mm, między przewodami pętli fazującej
    kabel: float = 2.5              # mm, średnica przewodu koncentrycznego
    reflektor: float = 130.0        # mm, bok kwadratowej blachy biquadu; model liczy ją jako nieskończoną
    rp_sma: bool = False            # gniazdo RP-SMA: ten sam kołnierz, odwrócony styk
    opor: float = 50.0
    swr_cel: float = 2.0

    @property
    def f(self):
        return (self.dol + self.gora) / 2

    @property
    def fala(self):
        return obl.dlugosc_fali(self.f)

    @property
    def okna(self):
        return ((self.dol, self.gora),)

    def mm(self, ulamek):
        """Wymiar do wykonania."""
        return ulamek * self.fala * self.skala


# Co dobiera strojenie: pola i ich dozwolone zakresy.
STROJONE = {MONOPOL: {"promiennik": (0.18, 0.28), "przeciwwaga": (0.18, 0.34)},
            DIPOL: {"promiennik": (0.16, 0.28), "przeciwwaga": (0.16, 0.28)},
            BIQUAD: {"bok": (0.2, 0.32), "odstep": (0.07, 0.22)},
            KOLINEARNA: {"promiennik": (0.15, 0.6), "petla": (0.1, 0.3)}}

STROJONE_DODATKOWO = {"gorny": (0.35, 0.6), "przeciwwaga": (0.15, 0.34)}


def domyslna(topologia):
    """Dobry punkt startowy strojenia: kolinearna ma dolny odcinek bliski połowie fali, a nie ćwierci."""
    return AntenaWifi(topologia, promiennik=0.43 if topologia == KOLINEARNA else 0.235)


def kanal(numer):
    """Granice kanału 20 MHz: środek 2407 + 5 n MHz, a dla kanału 14 równo 2484 MHz (IEEE 802.11)."""
    srodek = 2484.0 if numer == 14 else 2407.0 + 5 * numer
    return srodek - 10, srodek + 10


def normalizuj(a):
    """Zwraca (antena, uwagi) w zakresie, który da się policzyć i zbudować."""
    uwagi = []
    if a.topologia not in TOPOLOGIE:
        a = replace(a, topologia=MONOPOL)
    dol = obl.przytnij(min(a.dol, a.gora), F_DOL, F_GORA)
    gora = obl.przytnij(max(a.dol, a.gora), dol + 1, F_GORA + 1)
    if (dol, gora) != (a.dol, a.gora):
        uwagi.append(T("Zakres ustawiony na {0:.0f}-{1:.0f} MHz; ten moduł obejmuje {2:.0f}-{3:.0f} MHz.").format(dol, gora, F_DOL, F_GORA))
    a = replace(a, dol=dol, gora=gora)
    drut = obl.przytnij(a.drut, 0.5, 0.02 * a.fala)
    if drut != a.drut:
        uwagi.append(T("Drut ustawiony na {0:.2f} mm: grubszego model cienkiego drutu nie opisuje.").format(drut))
    a = replace(a, drut=drut, skala=obl.przytnij(a.skala, 0.7, 1.2), przeciwwagi=int(obl.przytnij(a.przeciwwagi, 3, 8)),
                kat_przeciwwag=obl.przytnij(a.kat_przeciwwag, 0, 60), kabel=obl.przytnij(a.kabel, 1.0, 6.0),
                rozstaw=obl.przytnij(a.rozstaw, 3 * drut, 12))
    a = replace(a, tuleja=obl.przytnij(a.tuleja, a.kabel + 3, 16),
                gorny=obl.przytnij(a.gorny, *STROJONE_DODATKOWO["gorny"]),
                **{pole: obl.przytnij(getattr(a, pole), *zakres) for pole, zakres in STROJONE[a.topologia].items()})
    return a, tuple(uwagi)


# --- Siatki --------------------------------------------------------------

def _odcinek(a, b, fala, gestosc):
    """Łamana z odcinkami do ok. 1/40 fali."""
    a, b = np.array(a, float), np.array(b, float)
    return _lamana(_podziel(a, b, max(2, round(gestosc * 40 * np.linalg.norm(b - a) / fala))))


def _przeciwwagi(a, fala, gestosc, dlugosc):
    kat = radians(a.kat_przeciwwag)
    odcinki = []
    for n in range(a.przeciwwagi):
        az = 2 * pi * n / a.przeciwwagi + pi / 4
        # Do otworu prąd płynie poziomo po kołnierzu gniazda, dopiero dalej jest drut odgięty w dół.
        brzeg = KOLNIERZ_SMA * np.array([cos(az), sin(az), 0])
        koniec = brzeg + (dlugosc - KOLNIERZ_SMA) * np.array([cos(kat) * cos(az), cos(kat) * sin(az), -sin(kat)])
        odcinki += _odcinek((0, 0, 0), brzeg, fala, gestosc) + _odcinek(brzeg, koniec, fala, gestosc)
    return odcinki


def os_promiennika(a):
    """Punkty załamania drutu promiennika w długościach symulacji [mm], od wejścia w górę."""
    fala = a.fala
    if a.topologia != KOLINEARNA:
        return [(0, 0, 0), (0, 0, a.promiennik * fala)]
    z, wysieg = a.promiennik * fala, a.petla * fala
    return [(0, 0, 0), (0, 0, z), (wysieg, 0, z), (wysieg, 0, z + a.rozstaw), (0, 0, z + a.rozstaw),
            (0, 0, z + a.rozstaw + a.gorny * fala)]


def os_biquadu(a):
    """Dwie pętle: każda zaczyna się i kończy przy wejściu, po przeciwnych stronach szczeliny."""
    p = a.bok * a.fala / sqrt(2)
    z, s = a.odstep * a.fala, ZASILANIE / 2
    return [[(0, s, z), (znak * p, p, z), (2 * znak * p, 0, z), (znak * p, -p, z), (0, -s, z)] for znak in (1, -1)]


def _siatka(a, gestosc, przewod):
    """(odcinki, promienie, masa). Pierwszy odcinek to wejście."""
    fala, drut = a.fala, a.drut / 2
    if a.topologia == BIQUAD:
        petle = os_biquadu(a)
        odcinki = [(np.array(petle[0][-1], float), np.array(petle[0][0], float))]
        for petla in petle:
            for p, q in zip(petla, petla[1:]):
                odcinki += _odcinek(p, q, fala, gestosc)
        return odcinki, np.full(len(odcinki), drut), True
    punkty = os_promiennika(a)
    wejscie = (0, 0, ZASILANIE)
    odcinki = [(np.zeros(3), np.array(wejscie, float))]
    for p, q in zip([wejscie] + punkty[1:], punkty[1:]):
        if p != q:
            odcinki += _odcinek(p, q, fala, gestosc)
    if a.topologia == DIPOL:
        odcinki += _tuleja(a, fala, gestosc)
    else:
        odcinki += _przeciwwagi(a, fala, gestosc, a.przeciwwaga * fala)
    promienie = [drut] * len(odcinki)
    if przewod:
        ekran = _odcinek((0, 0, 0), (0, 0, -przewod * fala), fala, gestosc)
        odcinki, promienie = odcinki + ekran, promienie + [a.kabel / 2] * len(ekran)
    return odcinki, np.array(promienie), False


def _tuleja(a, fala, gestosc):
    """Rurka jako klatka drutów połączona u góry z ekranem przewodu."""
    r, dlugosc = a.tuleja / 2, a.przeciwwaga * fala
    odcinki = []
    for n in range(KLATKA):
        x, y = r * cos(2 * pi * n / KLATKA), r * sin(2 * pi * n / KLATKA)
        odcinki += _lamana(_podziel(np.zeros(3), np.array([x, y, 0.0]), 2)) + _odcinek((x, y, 0), (x, y, -dlugosc), fala, gestosc)
    return odcinki


# --- Wyniki --------------------------------------------------------------

@dataclass(frozen=True)
class WynikWifi:
    """Jedna częstotliwość. Zysk w dBi, w obu polaryzacjach razem, bez strat w metalu i plastiku."""
    impedancja: complex
    swr: float
    s11_db: float
    zysk: float             # największy, uśredniony po azymucie dla anten dookólnych
    elewacja: float         # stopnie, kierunek największego zysku
    status: str

    @property
    def zysk_realizowany(self):
        return self.zysk + 10 * log10(max(1 - 10 ** (self.s11_db / 10), 1e-9))


class Uklad:
    """Model jednej anteny. `przewod` to długość kabla pod anteną w falach, 0 = bez kabla."""

    def __init__(self, a, gestosc=1, przewod=None):
        self.a = a
        if przewod is None:
            # W dipolu tulejowym kabel jest częścią układu: razem z tuleją tworzy dławik ćwierćfalowy.
            przewod = 0.5 if a.topologia == DIPOL else 0.0
        odcinki, promienie, masa = _siatka(a, gestosc, przewod)
        self.model = Model([odcinki], promienie, masa)

    @property
    def elewacje(self):
        return np.arange(0, 91, 5.0) if self.a.topologia == BIQUAD else np.arange(-60, 86, 5.0)

    def policz(self, f):
        prady = self.model.prady(f, (1.0,))
        prad = prady[0]
        z = complex(1 / prad)
        if not z.real > 0:
            return WynikWifi(z, float("inf"), 0.0, float("nan"), float("nan"), "niepasywny")
        odbicie = abs((z - self.a.opor) / (z + self.a.opor))
        charakterystyka = self.charakterystyka(f, self.elewacje, prady)
        n = int(np.argmax(charakterystyka))
        return WynikWifi(z, (1 + odbicie) / (1 - odbicie), 20 * log10(max(odbicie, 1e-6)), float(charakterystyka[n]),
                         float(self.elewacje[n]), "ok")

    def charakterystyka(self, f, elewacje, prady=None):
        """Zysk [dBi] względem mocy wejściowej, średnia po azymucie."""
        prady = self.model.prady(f, (1.0,)) if prady is None else prady
        zgodny, przeciwny = self.model.zyski(f, prady, prady[0].real / 2, elewacje)
        return 10 * np.log10(10 ** (zgodny / 10) + 10 ** (przeciwny / 10))


def czestotliwosci(a):
    return tuple(np.linspace(a.dol, a.gora, 3))


def _koszt(a):
    uklad = Uklad(a)
    wyniki = [uklad.policz(f) for f in czestotliwosci(a)]
    if any(w.status != "ok" for w in wyniki):
        return strojenie.ODRZUCONE
    # W kolinearnej samo SWR nie wystarcza: źle dobrana pętla fazująca kieruje moc w górę zamiast w horyzont.
    horyzont = min(uklad.charakterystyka(a.f, np.array([0.0]))) if a.topologia == KOLINEARNA else 0.0
    return max(w.swr for w in wyniki) - 0.8 * float(horyzont)


def dostroj(a, postep=strojenie._bez_postepu):
    """Dobiera dwa najważniejsze wymiary danej anteny do SWR w całym paśmie."""
    a = _dostroj_pare(a, STROJONE[a.topologia], postep)
    if a.topologia == KOLINEARNA:
        # Górny odcinek i przeciwwagi poprawiamy dopiero, gdy pętla fazuje; potem jeszcze raz pierwsza para.
        for para in (STROJONE_DODATKOWO, STROJONE[KOLINEARNA]):
            a = _dostroj_pare(a, para, postep)
    return a


def _dostroj_pare(a, para, postep):
    (pole_x, zakres_x), (pole_y, zakres_y) = para.items()
    policzone = 0

    def koszt(x, y):
        nonlocal policzone
        policzone += 1
        postep(min(0.9, policzone / 70))
        if not (zakres_x[0] <= x <= zakres_x[1] and zakres_y[0] <= y <= zakres_y[1]):
            return strojenie.ODRZUCONE
        return _koszt(replace(a, **{pole_x: x, pole_y: y}))
    kroki = tuple((g - d) / 8 for d, g in (zakres_x, zakres_y))
    (x, y), _ = strojenie._szukaj(koszt, (getattr(a, pole_x), getattr(a, pole_y)), kroki, 4)
    return replace(a, **{pole_x: x, pole_y: y})


@dataclass(frozen=True)
class WynikiWifi:
    skan: list              # [(f, WynikWifi)]
    w_pasmie: list
    charakterystyka: tuple  # (elewacje, zysk) dla środka pasma
    zmiana_odbicia: float   # po dwukrotnym zagęszczeniu siatki
    kable: list             # [(długość kabla w falach, największe SWR w paśmie)]

    @property
    def zbiezny(self):
        return self.zmiana_odbicia <= strojenie.ZMIANA_ODBICIA

    @property
    def swr(self):
        return max(w.swr for w in self.w_pasmie)


def oblicz(a, postep=strojenie._bez_postepu):
    uklad, gesty = Uklad(a), Uklad(a, 2)
    skan = []
    siatka = sorted(set(np.linspace(a.dol - 120, a.gora + 120, 41)) | {a.dol, a.gora})
    for f in siatka:
        postep(0.95)
        skan.append((float(f), uklad.policz(f)))
    zmiana = max(abs(_gamma(uklad.policz(f), a) - _gamma(gesty.policz(f), a)) for f in czestotliwosci(a))
    kable = []
    if a.topologia != BIQUAD:
        # Prąd płynący po ekranie zależy od długości kabla. Rozrzut SWR pokazuje, jak bardzo to przeszkadza.
        for przewod in (0.5, 0.75, 1.0, 1.25):
            z_kablem = Uklad(a, przewod=przewod)
            kable.append((przewod, max(z_kablem.policz(f).swr for f in czestotliwosci(a))))
    elewacje = uklad.elewacje
    return WynikiWifi(skan, [w for f, w in skan if a.dol - 1e-6 <= f <= a.gora + 1e-6],
                      (elewacje, uklad.charakterystyka(a.f, elewacje)), float(zmiana), kable)


def _gamma(w, a):
    return (w.impedancja - a.opor) / (w.impedancja + a.opor)


# --- Wymiary do wykonania ------------------------------------------------

def druty(a):
    """[(oznaczenie, nazwa, sztuk, długość w mm)] po osi, w skali wykonania, bez zapasu na lutowanie."""
    if a.topologia == BIQUAD:
        return [("A", T("pętla biquadu z jednego drutu"), 1, 8 * a.mm(a.bok))]
    punkty = [np.array(p) * a.skala for p in os_promiennika(a)]
    lista = [("A", "promiennik", 1, float(sum(np.linalg.norm(q - p) for p, q in zip(punkty, punkty[1:]))))]
    if a.topologia == DIPOL:
        return lista + [("T", T("tuleja, rurka Ø {0:g} mm").format(a.tuleja), 1, a.mm(a.przeciwwaga))]
    return lista + [("P", T("przeciwwaga od otworu w kołnierzu"), a.przeciwwagi, a.mm(a.przeciwwaga) - KOLNIERZ_SMA)]


def gabaryty(a):
    """(promień, najwyższy punkt, najniższy punkt) metalu w skali wykonania."""
    if a.topologia == BIQUAD:
        return hypot(2 * a.mm(a.bok) / sqrt(2), 0) + a.drut, a.mm(a.odstep) + a.drut, 0.0
    gora = max(p[2] for p in os_promiennika(a)) * a.skala
    if a.topologia == DIPOL:
        return a.tuleja / 2, gora, -a.mm(a.przeciwwaga)
    kat = radians(a.kat_przeciwwag)
    drut = a.mm(a.przeciwwaga) - KOLNIERZ_SMA
    promien = KOLNIERZ_SMA + drut * cos(kat)
    if a.topologia == KOLINEARNA:
        promien = max(promien, a.mm(a.petla))
    return promien + a.drut, gora, -drut * sin(kat)
