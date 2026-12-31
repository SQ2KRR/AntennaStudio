"""Wymiary anteny QFH i ułożenie dwóch anten jedna w drugiej. Bez zależności od FreeCAD-a."""
from qfh_studio.jezyk import T

from dataclasses import dataclass, replace
from math import atan, hypot, pi, radians, sin, sqrt

import numpy as np

from . import krzywe

PREDKOSC_SWIATLA = 299_792.458  # mm·MHz

F_MIN, F_MAX = 88.0, 6000.0
SZEROKOSC_MAX = 0.6     # część częstotliwości środkowej
SCIANKA_MIN, SCIANKA_MAX = 1.0, 3.0
SKRET_MIN, SKRET_MAX = 0.25, 0.75
SMUKLOSC_MIN, SMUKLOSC_MAX = 0.25, 1.35

ZAPAS_NA_WLOZENIE = 0.4   # ręcznie gięty drut odstaje od walca
KOLNIERZ = 2.4            # wysokość pierścienia ustalającego u podstawy
NAD_DRUTEM = 2.0          # materiał ponad osią górnego drutu
# Rodzaje anteny i szkieletu; te nazwy trafiają do plików FCStd, więc ich nie zmieniamy.
KLASYCZNA, KEEN, HELISA, SPIRALA = "klasyczna", "keen", "helisa", "spirala"
TOPOLOGIE = (KLASYCZNA, KEEN, HELISA, SPIRALA)
NAZWY_ANTEN = {KLASYCZNA: T("Antena QFH"), KEEN: T("Antena QFH Keena"), HELISA: T("Helisa osiowa"), SPIRALA: T("Spirala płaska")}
WALEC, AZUROWY, SKRZYDLA, WSPORNIKI = "walec", "azurowy", "skrzydla", "wsporniki"
SKRET_KEENA = 0.5
SMUKLOSC_KEENA = (0.382, 1.32)   # zakres D/H zbadany w publikacji

LUZ_PRZY_PODPORZE = 0.2
SCIANKA_TUNELU = 0.8      # plastik wokół poziomego ramienia w skrzydle


@dataclass(frozen=True)
class Pasmo:
    """Jedno pasmo pracy. Zerowy współczynnik oznacza „weź z kalkulatora"."""
    f: float                    # MHz, środek
    szerokosc: float = 20.0     # MHz
    skala: float = 1.0          # wymiar wydruku / wymiar w symulacji; 1 = bez kalibracji
    dlugosc: float = 0.0        # średni obwód pętli / długość fali
    rozstrojenie: float = 0.0   # ± różnica obwodów dużej i małej pętli
    # Dwa rozłączne okna (np. L5 i L1) to jedno pasmo z przerwą, w której nic nie wymagamy.
    przerwa_od: float = 0.0
    przerwa_do: float = 0.0

    @property
    def dol(self):
        return self.f - self.szerokosc / 2

    @property
    def gora(self):
        return self.f + self.szerokosc / 2

    @property
    def okna(self):
        """Zakresy (od, do), w których antena ma spełniać wymagania."""
        if self.dol < self.przerwa_od < self.przerwa_do < self.gora:
            return (self.dol, self.przerwa_od), (self.przerwa_do, self.gora)
        return ((self.dol, self.gora),)

    @property
    def wzgledna(self):
        """Szerokość w procentach: 200 (f2 - f1) / (f2 + f1)."""
        return 100 * self.szerokosc / self.f


def pasmo_z_granic(dol, gora, **reszta):
    return Pasmo((dol + gora) / 2, gora - dol, **reszta)


@dataclass(frozen=True)
class Parametry:
    pasma: tuple
    drut: float = 1.784
    scianka: float = 2.0
    rowek_wciety: bool = False
    luz_drutu: float = 0.3
    luz_pasowania: float = 0.2
    promien_giecia: float = 3.0
    smuklosc: float = 0.44      # średnica / wysokość
    skret: float = 0.5          # obrót spirali od dołu do góry
    topologia: str = KLASYCZNA
    szkielet: str = WALEC
    rura: float = 0.45          # promień rury / promień anteny, dla skrzydeł i wsporników
    wsporniki: int = 3          # ile pięter podpór ma szkielet ze wspornikami
    segmenty: int = 1           # na ile części pociąć formę wyższą niż drukarka
    stopka: float = 0.0         # przedłużenie w dół, za które trzyma podstawa
    kabel: float = 2.5
    kanal: bool = True
    prawoskretna: bool = True
    obnizenie: float = 0.042    # w długościach fali anteny wewnętrznej
    obrot: float = 45.0
    opor: float = 50.0          # impedancja odniesienia dla SWR, omy
    swr_cel: float = 2.0
    osiowosc_cel: float = 3.0   # dB
    zysk_cel: float = 1.0       # dBic, zysk realizowany w zenicie
    elewacja_cel: float = 90.0  # najniższa elewacja, od której zysk ma być spełniony; 90 = tylko zenit
    krzywa: krzywe.Krzywa = krzywe.Krzywa()
    znaki: bool = False         # nacięcia na brzegu walca, które odróżniają ramiona A1, B1, A2, B2
    rura_scianka: float = 0.0   # mm, ścianka rury w osi; 0 = jak ścianka formy, ale najwyżej 2 mm (tak było do 11.0)

    @property
    def na_rurze(self):
        """Szkielety z cienką rurą w osi; dwie anteny mogą dzielić jedną."""
        return self.szkielet in (SKRZYDLA, WSPORNIKI)

    @property
    def keen(self):
        return self.topologia == KEEN

    @property
    def qfh(self):
        """Anteny z pętli lub ramion na walcu; reszta to krzywe z modułu `krzywe`."""
        return self.topologia in (KLASYCZNA, KEEN)


@dataclass(frozen=True)
class Petle:
    """Dwie pętle na wspólnym walcu; wymiary w osi drutu."""
    promien: float
    duza: float
    mala: float
    skret: float = 0.5

    def razy(self, skala):
        return Petle(self.promien * skala, self.duza * skala, self.mala * skala, self.skret)

    @property
    def droga_w_poziomie(self):
        """Rzut spirali na podstawę walca."""
        return 2 * pi * self.promien * self.skret


@dataclass(frozen=True)
class Uklad:
    """Wszystko, czego potrzebuje geometria: promienie i wysokości nad stołem."""
    petle: tuple
    z_gory: tuple
    promien_zewnetrzny: tuple
    scianka: tuple
    glebokosc_rowka: float
    miesci_sie: bool
    promien_rury: float
    uwagi: tuple


def przytnij(wartosc, od, do):
    return max(od, min(do, wartosc))


def dlugosc_fali(f):
    return PREDKOSC_SWIATLA / f


def normalizuj(p):
    """Sprowadza ustawienia do zakresu, w którym da się coś zbudować.

    Zwraca (parametry, uwagi). Panel ma działać dalej, a nie wyświetlać błąd,
    ale o każdej zmianie wartości użytkownik się dowiaduje.
    """
    uwagi = []
    if p.topologia not in TOPOLOGIE:
        p = replace(p, topologia=KLASYCZNA)
    if p.szkielet not in (WALEC, AZUROWY, SKRZYDLA, WSPORNIKI):
        p = replace(p, szkielet=WALEC)
    if p.keen:
        p = _normalizuj_keena(p, uwagi)
    if not p.qfh:
        # Helisa i spirala są pojedyncze; szkielet mają własny.
        p = replace(p, pasma=p.pasma[:1])
    pasma = tuple(_normalizuj_pasmo(b, uwagi) for b in p.pasma)
    # Wyższa częstotliwość to mniejszy walec, więc zawsze jest w środku.
    pasma = tuple(sorted(pasma, key=lambda b: -b.f))
    fala = dlugosc_fali(pasma[0].f)
    drut = przytnij(p.drut, 0.3, 0.02 * fala)
    if abs(drut - p.drut) > 1e-6:
        uwagi.append(T("Drut ograniczony do {0:.2f} mm: dla grubszego symulacja nie jest wiarygodna.").format(drut))
    giecie = przytnij(p.promien_giecia, drut / 2, 0.03 * fala)
    p = replace(p, pasma=pasma, drut=drut, promien_giecia=giecie,
                scianka=przytnij(p.scianka, SCIANKA_MIN, SCIANKA_MAX),
                smuklosc=przytnij(p.smuklosc, SMUKLOSC_MIN, SMUKLOSC_MAX),
                skret=przytnij(p.skret, SKRET_MIN, SKRET_MAX), rura=przytnij(p.rura, 0.3, 0.7),
                wsporniki=int(przytnij(p.wsporniki, 1, 12)), segmenty=int(przytnij(p.segmenty, 1, 8)),
                stopka=przytnij(p.stopka, 0.0, 400.0), elewacja_cel=przytnij(p.elewacja_cel, 0.0, 90.0),
                rura_scianka=przytnij(p.rura_scianka, SCIANKA_MIN, RURA_SCIANKA_MAX) if p.rura_scianka else 0.0)
    if not p.qfh:
        krzywa, uwagi_krzywej = krzywe.normalizuj(p.krzywa, p.topologia == SPIRALA, p)
        p = replace(p, krzywa=krzywa)
        uwagi += uwagi_krzywej
    return p, tuple(uwagi)


def _normalizuj_keena(p, uwagi):
    """Publikacja opisuje jedną antenę, pół obrotu i ograniczony zakres D/H."""
    if len(p.pasma) > 1:
        uwagi.append(T("Antena Keena jest pojedyncza, więc drugie pasmo pominięto."))
    smuklosc = przytnij(p.smuklosc, *SMUKLOSC_KEENA)
    if smuklosc != p.smuklosc:
        uwagi.append(T("D/H ustawione na {0:.2f}: publikacja Keena bada tylko {1}-{2}.").format(smuklosc, SMUKLOSC_KEENA[0], SMUKLOSC_KEENA[1]))
    return replace(p, pasma=p.pasma[:1], smuklosc=smuklosc, skret=SKRET_KEENA)


def _normalizuj_pasmo(b, uwagi):
    f = przytnij(b.f, F_MIN, F_MAX)
    if f != b.f:
        uwagi.append(T("Częstotliwość {0:.2f} MHz jest poza zakresem {1:.0f}-{2:.0f} MHz; przyjęto {3:.0f} MHz.").format(b.f, F_MIN, F_MAX, f))
    szerokosc = przytnij(b.szerokosc, 0.0, SZEROKOSC_MAX * f)
    if szerokosc != b.szerokosc:
        uwagi.append(T("Szerokość pasma ograniczona do {0:.0f} MHz ({1:.0f}% częstotliwości).").format(szerokosc, 100 * SZEROKOSC_MAX))
    return replace(b, f=f, szerokosc=szerokosc, skala=przytnij(b.skala, 0.6, 1.3))


# --- Pętle ---------------------------------------------------------------

def wspolczynniki_kalkulatora(f, drut, promien_giecia):
    """Stałe kalkulatora J. Coppensa (ON6JC) jako (średni obwód / fala, rozstrojenie)."""
    tabela = (1.045, 1.053, 1.060, 1.064, 1.068, 1.070, 1.070, 1.071, 1.071, 1.070,
              1.070, 1.070, 1.070, 1.069, 1.069, 1.068, 1.067)
    d = przytnij(drut, 0, 15)
    i = int(d)
    grubosc = tabela[i] + (tabela[i + 1] - tabela[i]) * (d - i)
    giecia = 4 * promien_giecia * (2 - pi / 2) / dlugosc_fali(f)
    srednia = grubosc * (1.026 + 0.975) / 2 + giecia
    return srednia, grubosc * (1.026 - 0.975) / 2 / srednia


def petle_z_wspolczynnikow(f, dlugosc, rozstrojenie, smuklosc, skret=0.5):
    """Kalkulator daje pętlom różne średnice, a walec ma jedną.

    Bierzemy średnią i dobieramy wysokości tak, by obwody zostały bez zmian.
    """
    obwody = [dlugosc_fali(f) * dlugosc * (1 + znak * rozstrojenie) for znak in (1, -1)]
    srednica = sum(obwody) / 4 / (1 + sqrt(1 / smuklosc ** 2 + (pi * skret) ** 2))
    wysokosci = [sqrt((o / 2 - srednica) ** 2 - (pi * srednica * skret) ** 2) for o in obwody]
    return Petle(srednica / 2, *wysokosci, skret)


def petle_keena(f, dlugosc, smuklosc):
    """Cztery ramiona 0,75 fali: promień r i spirala s, s + r = 0,75 fali (Keen 2010, wzór 1).

    H = sqrt(s² - (pi r)²) przy zadanym D/H daje równanie kwadratowe na H.
    """
    ramie, a = 0.75 * dlugosc * dlugosc_fali(f), smuklosc / 2
    kwadrat = 1 - a ** 2 + (pi * a) ** 2
    h = ramie * (sqrt(a ** 2 + kwadrat) - a) / kwadrat
    return Petle(a * h, h, h, SKRET_KEENA)


def pasmo_keena(smuklosc):
    """Szerokość pasma w procentach dla SWR 1,5 (Keen 2010, wzór 3). Tylko dla tej topologii."""
    return 19 * smuklosc


def petle_w_powietrzu(p, pasmo):
    if p.keen:
        return petle_keena(pasmo.f, pasmo.dlugosc or 1.0, p.smuklosc)
    dlugosc, rozstrojenie = pasmo.dlugosc, pasmo.rozstrojenie
    if not dlugosc:
        dlugosc, rozstrojenie = wspolczynniki_kalkulatora(pasmo.f, p.drut, p.promien_giecia)
    return petle_z_wspolczynnikow(pasmo.f, dlugosc, rozstrojenie, p.smuklosc, p.skret)


def dlugosci_drutow(p, petle):
    """[(nazwa, sztuk, długość w mm)] po wyprostowaniu, bez zapasu na lutowanie."""
    if p.keen:
        ramie = petle.promien + hypot(petle.duza, petle.droga_w_poziomie) - p.promien_giecia * (2 - pi / 2)
        return [(T("ramię"), 4, ramie)]
    return [(nazwa, 2, dlugosc_drutu(petle, h, p.promien_giecia))
            for nazwa, h in ((T("duża pętla"), petle.duza), (T("mała pętla"), petle.mala))]


def dlugosc_drutu(petle, wysokosc, promien_giecia):
    """Jeden z dwóch drutów pętli: ramię, spirala, ramię; łuki skracają drogę."""
    spirala = hypot(wysokosc, petle.droga_w_poziomie)
    return 2 * petle.promien + spirala - 2 * promien_giecia * (2 - pi / 2)


# --- Ułożenie ------------------------------------------------------------

def zakres_obnizenia(wewnatrz, zewnatrz, drut):
    """O ile można opuścić górę anteny wewnętrznej, by druty nigdzie się nie zetknęły."""
    odstep = drut + 2.0
    return odstep, zewnatrz.mala - wewnatrz.duza - odstep


def uloz(p):
    """Liczy ułożenie dla znormalizowanych parametrów."""
    petle = tuple(petle_w_powietrzu(p, b).razy(b.skala) for b in p.pasma)
    z_podstawy = p.stopka + p.drut / 2 + KOLNIERZ + 0.7
    # Krawędź skrzydła jest zbyt wąska na wcięcie, tam rowek zawsze tworzą żebra.
    wciety = p.rowek_wciety and not p.na_rurze
    glebokosc = min(p.drut / 2, p.scianka - 0.8) if wciety else 0.0
    promienie = tuple(a.promien - p.drut / 2 + glebokosc for a in petle)
    if len(petle) == 1:
        return Uklad(petle, (z_podstawy + petle[0].duza,), promienie, (p.scianka,),
                     glebokosc, True, _promien_rury(p, petle[0], 1), _uwagi_rowka(p, glebokosc))
    if p.na_rurze:
        return _uloz_na_rurze(p, petle, z_podstawy, promienie)
    return _uloz_podwojna(p, petle, z_podstawy, glebokosc, promienie)


def _uwagi_rowka(p, glebokosc):
    if glebokosc and glebokosc < p.drut / 2 - 0.05:
        return (T("Rowek ma {0:.1f} mm głębokości, bo ścianka jest cienka; drut wystaje ponad połowę - dociśnij go klejem.").format(glebokosc),)
    return ()


def _uloz_podwojna(p, petle, z_podstawy, glebokosc, promienie):
    wewnatrz, zewnatrz = petle
    uwagi = list(_uwagi_rowka(p, glebokosc))
    miejsce = promienie[1] - wewnatrz.promien - p.drut / 2 - ZAPAS_NA_WLOZENIE
    minimalna = max(SCIANKA_MIN, glebokosc + 0.8)
    od, do = zakres_obnizenia(wewnatrz, zewnatrz, p.drut)
    miesci_sie = miejsce >= minimalna and do >= od
    scianka = p.scianka
    if miesci_sie and miejsce < scianka:
        scianka = miejsce
        uwagi.append(T("Ścianka zewnętrznego walca zmniejszona do {0:.1f} mm, żeby wszedł w niego wewnętrzny.").format(scianka))
    if not miesci_sie:
        uwagi.append(T("Te walce nie wejdą jeden w drugi: częstotliwości są za blisko albo drut jest za gruby. "
                     "Stoją obok siebie jako dwie osobne anteny."))
        return _obok_siebie(p, petle, z_podstawy, glebokosc, promienie, uwagi)
    if miejsce_na_nosek(p, promienie, scianka) > najwyzszy_skos(wewnatrz):
        uwagi.append(T("Między walcami jest dużo miejsca, więc cztery noski centrujące u góry wymagają podpór."))
    return Uklad(petle, _z_gory_podwojnej(p, petle, z_podstawy), promienie,
                 (p.scianka, scianka), glebokosc, True, _promien_rury(p, wewnatrz, 2), tuple(uwagi))


def _z_gory_podwojnej(p, petle, z_podstawy):
    od, do = zakres_obnizenia(*petle, p.drut)
    obnizenie = przytnij(p.obnizenie * dlugosc_fali(p.pasma[0].f) * p.pasma[1].skala, od, do)
    return z_podstawy + petle[1].duza - obnizenie, z_podstawy + petle[1].duza


def _obok_siebie(p, petle, z_podstawy, glebokosc, promienie, uwagi):
    return Uklad(petle, tuple(z_podstawy + a.duza for a in petle), promienie, (p.scianka,) * 2,
                 glebokosc, False, _promien_rury(p, petle[0], 1), tuple(uwagi))


# --- Skrzydła ------------------------------------------------------------

def _promien_rury(p, petle, kable):
    """Rura musi pomieścić kable, ale zostawić skrzydłu choć trochę wysięgu."""
    na_kable = p.kabel * kable / 2 + p.luz_drutu + min(p.scianka, 2.0)
    return min(max(p.rura * petle.promien, na_kable), 0.8 * petle.promien)


RURA_SCIANKA_MAX = 4.0


def scianka_rury(p, uklad):
    """W rurze musi zostać miejsce na kabel, więc ścianka nigdy nie przekracza połowy promienia."""
    if p.rura_scianka:
        return min(p.rura_scianka, 0.5 * uklad.promien_rury)
    return min(p.scianka, 2.0, 0.5 * uklad.promien_rury)


def _uloz_na_rurze(p, petle, z_podstawy, promienie):
    """Obie anteny na jednej rurze: skrzydła wewnętrznej między skrzydłami zewnętrznej."""
    od, do = zakres_obnizenia(*petle, p.drut)
    if do < od or petle[1].promien < petle[0].promien + p.drut:
        return _obok_siebie(p, petle, z_podstawy, 0.0, promienie,
                            [T("Częstotliwości są za blisko na wspólną rurę, więc anteny stoją obok siebie. Spróbuj kształtu „Walec”.")])
    z_gory = _z_gory_podwojnej(p, petle, z_podstawy)
    if odstep_od_skrzydel(p, petle, z_gory) < p.scianka / 2 + p.drut / 2 + SCIANKA_TUNELU:
        return _obok_siebie(p, petle, z_podstawy, 0.0, promienie,
                            [T("Skrzydła jednej anteny przecięłyby drut drugiej, więc stoją obok siebie. "
                             "Kształt „Walec” pozwala włożyć jedną w drugą; pomaga też mniejszy skręt.")])
    return Uklad(petle, z_gory, promienie, (p.scianka,) * 2, 0.0, True, _promien_rury(p, petle[0], 2), ())


def odstep_od_skrzydel(p, petle, z_gory):
    """Najmniejsza odległość (mm, po łuku) drutu wewnętrznego od osi skrzydła zewnętrznego."""
    wewnatrz, zewnatrz = petle
    obnizenie = z_gory[1] - z_gory[0]
    najmniej = 45.0
    for h_w in (wewnatrz.duza, wewnatrz.mala):
        for h_z in (zewnatrz.duza, zewnatrz.mala):
            # Mała pętla jest obrócona o 90° względem dużej, stąd inne przesunięcie mieszanych par.
            mieszana = (h_w == wewnatrz.duza) != (h_z == zewnatrz.duza)
            for i in range(41):
                w_dol = h_w * i / 40
                kat = (p.obrot + (90 if mieszana else 0)
                       + 360 * p.skret * (w_dol / h_w - (w_dol + obnizenie) / h_z)) % 180
                najmniej = min(najmniej, kat, 180 - kat)
    odstep = radians(najmniej) * wewnatrz.promien
    if p.szkielet != WSPORNIKI:
        return odstep
    # Obok podpory drut tylko przechodzi, bez tunelu, więc wystarczy mu mniejszy luz.
    return min(odstep, radians(_kat_od_podpor(p, petle, z_gory)) * wewnatrz.promien + SCIANKA_TUNELU - LUZ_PRZY_PODPORZE)


def _kat_od_podpor(p, petle, z_gory):
    """Stopnie między drutem wewnętrznym a podporami zewnętrznego.

    Podpora jest pionową płytą schodzącą do rury pod kątem 45°, więc odsuwa się od spirali swojego drutu.
    """
    wewnatrz, zewnatrz = petle
    r = (p.drut + p.luz_drutu) / 2 + SCIANKA_TUNELU
    pod_podpora = 0.8 * r + zewnatrz.promien - wewnatrz.promien + p.drut / 2
    nad_podpora = max(5.0, 2.5 * p.drut) / 2 + p.drut / 2
    katy = [90.0]
    for h_z, start_z in ((zewnatrz.duza, 0), (zewnatrz.mala, 90)):
        for ulamek in np.linspace(0, 1, p.wsporniki + 2):
            kat_podpory, z = start_z - 360 * p.skret * ulamek, z_gory[1] - h_z * (1 - ulamek)
            for h_w, start_w in ((wewnatrz.duza, p.obrot), (wewnatrz.mala, p.obrot + 90)):
                # Odcinek drutu na wysokości podpory, liczony od jego dolnego końca.
                dol, gora = (z + dz - z_gory[0] + h_w for dz in (-pod_podpora, nad_podpora))
                if gora < 0 or dol > h_w:
                    continue
                for w in np.linspace(max(dol, 0), min(gora, h_w), 9):
                    kat = (start_w - 360 * p.skret * w / h_w - kat_podpory) % 180
                    katy.append(min(kat, 180 - kat))
    return min(katy)


def miejsce_na_nosek(p, promienie, scianka_zewnetrznego):
    return promienie[1] - scianka_zewnetrznego - p.luz_pasowania - promienie[0]


def najwyzszy_skos(petle):
    """Na tej wysokości drut zdąży podejść spiralą najwyżej o ok. 20° w stronę noska."""
    return max(petle.mala * 20 / (360 * petle.skret) - 2, 1.0)


def szerokosc_zebra(p, petle):
    """Żebro zwęża się, gdy cztery druty ledwo mieszczą się na małym walcu."""
    pochylenie = atan(petle.mala / petle.droga_w_poziomie)
    na_drut = 2 * pi * petle.promien / 4 * sin(pochylenie)
    return przytnij((na_drut - p.drut - p.luz_drutu) / 2, 0.8, 1.6)


# --- Połączenie z podstawą -----------------------------------------------

GNIAZDO = 8.0   # tak głęboko stopka wchodzi w podstawę


def promien_przylacza(p, uklad):
    """Promień tego, co stoi na podstawie: rury w osi albo zewnętrznego walca."""
    if p.na_rurze:
        return uklad.promien_rury
    return uklad.promien_zewnetrzny[-1] if uklad.miesci_sie else uklad.promien_zewnetrzny[0]


def wolna_wysokosc(p, uklad):
    """Ile stopki nad stołem jest gładkie, bez drutów i skosów podpierających ramiona."""
    if not p.na_rurze:
        return p.stopka + KOLNIERZ - 0.2
    tunel = (p.drut + p.luz_drutu) / 2 + SCIANKA_TUNELU
    dolne_ramie = min(z - a.duza for z, a in zip(uklad.z_gory, uklad.petle))
    return max(0.0, dolne_ramie - tunel - (max(uklad.promien_zewnetrzny) - uklad.promien_rury) - 0.5)


def ze_stopka(p):
    """Wydłuża stopkę tyle, żeby podstawa miała za co trzymać."""
    brakuje = GNIAZDO - wolna_wysokosc(p, uloz(p))
    if brakuje <= 0:
        return p
    # Krótką stopkę skos ramion zjada w całości, stąd druga próba.
    p = replace(p, stopka=p.stopka + brakuje)
    return replace(p, stopka=p.stopka + max(0.0, GNIAZDO - wolna_wysokosc(p, uloz(p))))
