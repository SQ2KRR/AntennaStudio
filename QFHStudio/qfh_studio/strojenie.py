"""Dobór wymiarów do pasma i sprawdzenie, gdzie wymagania są naprawdę spełnione."""

from dataclasses import dataclass, replace

import numpy as np

from . import krzywe, obliczenia as obl
from .symulacja import Antena, zagniezdzone

SIATKA_SMUKLOSCI = (0.35, 0.44, 0.55, 0.7, 0.85)
SIATKA_SKRETU = (0.3, 0.35, 0.42, 0.5, 0.6)
OBWOD_OD, OBWOD_DO = 0.95, 1.3
ROZSTROJENIE_OD, ROZSTROJENIE_DO = 0.003, 0.15
ODRZUCONE = 1e9
ZAPAS_CELU = 0.15   # dB
# Spełnienie AR i zysku jest ważniejsze niż dalsze poprawianie SWR, które już mieści się w celu.
WAGA_CELU = 4
# Tyle wolno zmienić się wynikowi po dwukrotnym zagęszczeniu siatki, żeby uznać go za zbieżny.
ZMIANA_ODBICIA, ZMIANA_DB = 0.06, 0.7


class Przerwano(Exception):
    """Użytkownik kliknął „Przerwij"."""


@dataclass(frozen=True)
class Swoboda:
    """Co wolno zmieniać przy szukaniu i jak duża może być antena (0 = bez ograniczeń)."""
    smuklosc: bool = True
    skret: bool = True
    srednica_max: float = 0.0
    wysokosc_max: float = 0.0


def _bez_postepu(ulamek):
    pass


# --- Ocena ---------------------------------------------------------------

def czestotliwosci(pasmo):
    """Próbki do strojenia. Szerokie okno ma ich więcej, bo SWR potrafi w nim falować."""
    if pasmo.szerokosc <= 0:
        return (pasmo.f,)
    punkty = []
    for od, do in pasmo.okna:
        ile = int(obl.przytnij(3 + 2 * round((do - od) / pasmo.f / 0.06), 3, 9))
        punkty += list(np.linspace(od, do, ile))
    return tuple(punkty)


def _koszt(p, wyniki):
    """Najgorszy punkt pasma decyduje. Kary działają dopiero przy celu, z małym zapasem na gęstszy skan."""
    if any(w.status != "ok" for w in wyniki):
        return ODRZUCONE
    return max(min(w.swr, 1e3) + WAGA_CELU * _braki(p, w) + (0 if w.dobra_skretnosc else 20)
               + 10 * max(0.0, w.sprzezenie - 0.1) for w in wyniki)


def _braki(p, w):
    """Ile dB brakuje do celów AR i zysku."""
    return (max(0.0, min(w.osiowosc, 60) - p.osiowosc_cel + ZAPAS_CELU)
            + max(0.0, p.zysk_cel + ZAPAS_CELU - w.zysk_realizowany))


def _ocena_osobno(p, i):
    antena = Antena(replace(p, pasma=(p.pasma[i],)), 0)
    return _koszt(p, [antena.policz(f) for f in czestotliwosci(p.pasma[i])])


def _ocena_razem(p, i):
    if not zagniezdzone(p):
        return ODRZUCONE
    antena = Antena(p, i)
    return _koszt(p, [antena.policz(f) for f in czestotliwosci(p.pasma[i])])


# --- Szukanie ------------------------------------------------------------

def _szukaj(funkcja, start, kroki, zaciesnienia):
    """Przeszukiwanie po siatce 3×3 wokół najlepszego punktu; krok maleje, gdy środek wygrywa."""
    znane = {}

    def licz(*punkt):
        klucz = tuple(round(x, 7) for x in punkt)
        if klucz not in znane:
            znane[klucz] = funkcja(*punkt)
        return znane[klucz]

    najlepszy, koszt = start, licz(*start)
    while zaciesnienia:
        x0, y0 = najlepszy
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                punkt = (x0 + dx * kroki[0], y0 + dy * kroki[1])
                nowy = licz(*punkt)
                if nowy < koszt - 1e-6:
                    najlepszy, koszt = punkt, nowy
        if najlepszy == (x0, y0):
            kroki = (kroki[0] / 2, kroki[1] / 2)
            zaciesnienia -= 1
    return najlepszy, koszt


def _z_pasmem(p, i, dlugosc, rozstrojenie):
    pasma = list(p.pasma)
    pasma[i] = replace(pasma[i], dlugosc=dlugosc, rozstrojenie=rozstrojenie)
    return replace(p, pasma=tuple(pasma))


def _dostroj_pasmo(p, i, ocena, kroki, zaciesnienia=4):
    """Dobiera obwód i rozstrojenie pętli. Zwraca (parametry, koszt)."""
    def koszt(dlugosc, rozstrojenie):
        if not (OBWOD_OD < dlugosc < OBWOD_DO and ROZSTROJENIE_OD < rozstrojenie < ROZSTROJENIE_DO):
            return ODRZUCONE
        return ocena(_z_pasmem(p, i, dlugosc, rozstrojenie), i)
    b = p.pasma[i]
    start = (b.dlugosc, b.rozstrojenie)
    if not b.dlugosc:
        start = obl.wspolczynniki_kalkulatora(b.f, p.drut, p.promien_giecia)
        # Szerokie pasmo potrzebuje mocniej rozsuniętych rezonansów obu pętli.
        start = (start[0], start[1] + 0.12 * b.wzgledna / 100)
    # Tabela kalkulatora jest w mm, więc na krańcach zakresu start może być poza siatką.
    start = (obl.przytnij(start[0], 1.0, 1.2), obl.przytnij(start[1], 0.01, 0.1))
    najlepszy, wartosc = _szukaj(koszt, start, kroki, zaciesnienia)
    return _z_pasmem(p, i, *najlepszy), wartosc


def _za_duza(p, swoboda):
    if not p.qfh:
        srednica, wysokosc = krzywe.gabaryty(p)
        return bool(swoboda.srednica_max and srednica * p.pasma[0].skala > swoboda.srednica_max
                    or swoboda.wysokosc_max and wysokosc * p.pasma[0].skala > swoboda.wysokosc_max)
    for b in p.pasma:
        petle = obl.petle_w_powietrzu(p, b).razy(b.skala)
        if swoboda.srednica_max and 2 * petle.promien + p.drut > swoboda.srednica_max:
            return True
        if swoboda.wysokosc_max and petle.duza > swoboda.wysokosc_max:
            return True
    return False


def _dobierz_ksztalt(p, swoboda, postep):
    """Zgrubny przegląd D/H i skrętu, potem dokładniej wokół zwycięzcy."""
    smuklosci = SIATKA_SMUKLOSCI if swoboda.smuklosc else (p.smuklosc,)
    skrety = SIATKA_SKRETU if swoboda.skret else (p.skret,)
    kandydaci = [(sm, sk) for sm in smuklosci for sk in skrety]
    ocenione = []
    for n, (sm, sk) in enumerate(kandydaci):
        postep(0.6 * n / len(kandydaci))
        ocenione.append(_ocen_ksztalt(replace(p, smuklosc=sm, skret=sk), swoboda))
    koszt, najlepszy = min(ocenione, key=lambda para: para[0])
    if len(kandydaci) == 1:
        return najlepszy
    for krok in (0.05, 0.025):
        for d_sm, d_sk in ((krok, 0), (-krok, 0), (0, krok), (0, -krok)):
            postep(0.65)
            sm = obl.przytnij(najlepszy.smuklosc + d_sm * swoboda.smuklosc, obl.SMUKLOSC_MIN, obl.SMUKLOSC_MAX)
            sk = obl.przytnij(najlepszy.skret + d_sk * swoboda.skret, obl.SKRET_MIN, obl.SKRET_MAX)
            nowy = _ocen_ksztalt(replace(najlepszy, smuklosc=sm, skret=sk), swoboda)
            if nowy[0] < koszt - 1e-3:
                koszt, najlepszy = nowy
    return najlepszy


def _ocen_ksztalt(p, swoboda):
    koszt = 0.0
    for i in range(len(p.pasma)):
        p, wartosc = _dostroj_pasmo(p, i, _ocena_osobno, (0.03, 0.015), 2)
        koszt = max(koszt, wartosc)
    if _za_duza(p, swoboda):
        koszt += ODRZUCONE
    elif len(p.pasma) == 2 and not _da_sie_zagniezdzic(p):
        # Dwie osobne anteny też działają, ale jedna w drugiej jest celem tego układu.
        koszt += 100
    return koszt, p


def _da_sie_zagniezdzic(p):
    if zagniezdzone(p):
        return True
    return p.na_rurze and any(zagniezdzone(replace(p, obrot=float(kat))) for kat in range(0, 180, 5))


def _ustaw_wzajemnie(p):
    """Obrót i opuszczenie anteny wewnętrznej decydują, ile mocy ucieka do sąsiadki."""
    def koszt(kandydat):
        return sum(_koszt(p, [Antena(kandydat, i).policz(b.f)]) for i, b in enumerate(kandydat.pasma))
    fala = obl.dlugosc_fali(p.pasma[0].f)
    od, do = obl.zakres_obnizenia(*(obl.petle_w_powietrzu(p, b) for b in p.pasma), p.drut)
    kandydaci = [replace(p, obnizenie=h / fala, obrot=float(kat))
                 for h in np.linspace(od, do, 5) for kat in range(0, 180, 5 if p.na_rurze else 15)
                 # Przy 0° i 90° dolne druty obu anten idą jeden nad drugim.
                 if 20 <= kat % 90 <= 70]
    kandydaci = [k for k in kandydaci if zagniezdzone(k)]
    return min(kandydaci, key=koszt) if kandydaci else p


def _dostroj_krzywa(p, swoboda, postep):
    """Helisa: obwód i pochylenie. Spirala: obwód zewnętrzny oraz odstęp od reflektora albo średnica środka."""
    if not swoboda.smuklosc:
        return p
    k = p.krzywa
    if p.topologia == obl.HELISA:
        pola, zakresy, kroki = ("obwod", "kat"), ((0.7, 1.4), (6, 22)), (0.08, 2.0)
    elif k.reflektor:
        pola, zakresy, kroki = ("obwod_zewn", "odstep"), ((1.0, 2.6), (0.1, 0.4)), (0.15, 0.04)
    else:
        pola, zakresy, kroki = ("obwod_zewn", "srednica_wewn"), ((1.0, 2.6), (0.02, 0.25)), (0.15, 0.03)
    policzone = 0

    def z_krzywa(*wartosci):
        return replace(p, krzywa=replace(k, **dict(zip(pola, wartosci))))

    def koszt(*wartosci):
        nonlocal policzone
        policzone += 1
        postep(min(0.9, policzone / 60))
        if not all(od <= x <= do for x, (od, do) in zip(wartosci, zakresy)):
            return ODRZUCONE
        kandydat, _ = obl.normalizuj(z_krzywa(*wartosci))
        return ODRZUCONE if _za_duza(kandydat, swoboda) else _ocena_osobno(kandydat, 0)
    start = tuple(obl.przytnij(getattr(k, pole), *zakres) for pole, zakres in zip(pola, zakresy))
    if koszt(*start) >= ODRZUCONE:
        # Przy limicie wymiarów punkt wyjścia bywa za duży; zaczynamy od najmniejszej anteny.
        start = (zakresy[0][0], start[1])
    najlepszy, _ = _szukaj(koszt, start, kroki, 3)
    # Koszt liczono po normalizacji (np. zwojów), więc wynik też musi przez nią przejść.
    return obl.normalizuj(z_krzywa(*najlepszy))[0]


def _dostroj_keena(p, swoboda, postep):
    """Najmniejsze D/H, które według wzoru daje żądane pasmo, a według symulacji także zysk i AR."""
    if not swoboda.smuklosc:
        return _w_rezonansie(p)
    od = obl.przytnij(p.pasma[0].wzgledna / obl.pasmo_keena(1.0), *obl.SMUKLOSC_KEENA)
    najlepszy, koszt = None, 2 * ODRZUCONE
    for n, smuklosc in enumerate(np.linspace(od, obl.SMUKLOSC_KEENA[1], 9)):
        postep(n / 9)
        kandydat = _w_rezonansie(replace(p, smuklosc=float(smuklosc)))
        antena = Antena(kandydat, 0)
        wyniki = [antena.policz(f) for f in czestotliwosci(kandydat.pasma[0])]
        nowy = _koszt(kandydat, wyniki) + (ODRZUCONE if _za_duza(kandydat, swoboda) else 0)
        if nowy < koszt:
            najlepszy, koszt = kandydat, nowy
        if nowy < ODRZUCONE and all(spelnia(kandydat, w) for w in wyniki):
            break
    return najlepszy


def _w_rezonansie(p):
    """Długość ramienia, przy której reaktancja w środku pasma jest zerowa."""
    def reaktancja(dlugosc):
        return Antena(_z_pasmem(p, 0, dlugosc, 0.0), 0).policz(p.pasma[0].f).impedancja.imag
    # Dłuższe ramię przechodzi też przez antyrezonans, więc bierzemy pierwsze przejście przez zero.
    dlugosci = np.arange(0.9, 1.5, 0.02)
    poprzednia = reaktancja(dlugosci[0])
    for od, do in zip(dlugosci, dlugosci[1:]):
        nastepna = reaktancja(do)
        if poprzednia < 0 <= nastepna:
            break
        poprzednia = nastepna
    else:
        return _z_pasmem(p, 0, 1.0, 0.0)
    for _ in range(12):
        srodek = (od + do) / 2
        od, do = (srodek, do) if reaktancja(srodek) < 0 else (od, srodek)
    return _z_pasmem(p, 0, float(od + do) / 2, 0.0)


def dostroj(p, swoboda=Swoboda(False, False), postep=_bez_postepu):
    """Zwraca parametry z wymiarami dobranymi do pasm. `postep` może przerwać, rzucając Przerwano."""
    p = replace(p, pasma=tuple(replace(b, dlugosc=0.0, rozstrojenie=0.0) for b in p.pasma))
    if p.keen:
        return _dostroj_keena(p, swoboda, postep)
    if not p.qfh:
        return _dostroj_krzywa(p, swoboda, postep)
    if swoboda.smuklosc or swoboda.skret:
        p = _dobierz_ksztalt(p, swoboda, postep)
    z_kalkulatora = replace(p, pasma=tuple(replace(b, dlugosc=0.0, rozstrojenie=0.0) for b in p.pasma))
    for i in range(len(p.pasma)):
        postep(0.7)
        p, _ = _dostroj_pasmo(p, i, _ocena_osobno, (0.02, 0.008))
    # Bliskie pasma (np. GLONASS L1+L2) mieszczą się na styk i strojenie osobno
    # potrafi je rozdzielić. Wtedy stroimy od razu razem, od wymiarów z kalkulatora.
    osobno = p
    if not zagniezdzone(p) and zagniezdzone(z_kalkulatora):
        p = z_kalkulatora
    if len(p.pasma) == 2:
        p = _ustaw_wzajemnie(p)
    if not zagniezdzone(p):
        return osobno
    # Sąsiadka przesuwa rezonans, więc po ustawieniu każdą antenę poprawiamy w jej obecności.
    for n, i in enumerate((1, 0, 1)):
        postep(0.75 + 0.05 * n)
        p, _ = _dostroj_pasmo(p, i, _ocena_razem, (0.01, 0.004))
    return p


# --- Sprawdzenie końcowe -------------------------------------------------

def skanuj(p, i, postep=_bez_postepu):
    """Gęsty wykres [(f, Wynik)] szerszy od pasma, zagęszczony tam, gdzie SWR przecina cel."""
    b = p.pasma[i]
    zapas = max(0.06 * b.f, 0.25 * b.szerokosc)
    antena = Antena(p, i)
    siatka = set(np.linspace(b.dol - zapas, b.gora + zapas, 61))
    siatka.update(granica for okno in b.okna for granica in okno)
    punkty = {f: antena.policz(f) for f in sorted(siatka)}
    for _ in range(3):
        postep(0.95)
        kolejne = sorted(punkty)
        for od, do in zip(kolejne, kolejne[1:]):
            if _przecina_cel(p, punkty[od], punkty[do]):
                punkty[(od + do) / 2] = antena.policz((od + do) / 2)
    return sorted(punkty.items())


def _przecina_cel(p, a, b):
    return ((a.swr > p.swr_cel) != (b.swr > p.swr_cel)
            or (a.osiowosc > p.osiowosc_cel) != (b.osiowosc > p.osiowosc_cel))


def spelnia(p, wynik):
    return (wynik.status == "ok" and wynik.swr <= p.swr_cel and wynik.osiowosc <= p.osiowosc_cel
            and wynik.dobra_skretnosc and wynik.zysk_realizowany >= p.zysk_cel)


def przedzialy(skan, warunek):
    """Rozłączne zakresy (od, do) w MHz, w których warunek jest spełniony w każdej próbce."""
    zakresy, od = [], None
    for n, (f, wynik) in enumerate(skan):
        dobry = warunek(wynik)
        if dobry and od is None:
            od = f
        if od is not None and (not dobry or n == len(skan) - 1):
            zakresy.append((od, f if dobry else skan[n - 1][0]))
            od = None
    return zakresy


def w_oknach(pasmo, skan):
    """Próbki, których dotyczą wymagania."""
    return [w for f, w in skan if any(od - 1e-6 <= f <= do + 1e-6 for od, do in pasmo.okna)]


# --- Zbieżność -----------------------------------------------------------

@dataclass(frozen=True)
class Zbieznosc:
    """Największa zmiana wyniku po dwukrotnym zagęszczeniu siatki."""
    odbicie: float      # |ΔΓ|; SWR nie nadaje się, bo daleko od dopasowania zmienia się skokowo
    osiowosc: float     # dB
    zysk: float         # dB

    @property
    def dobra(self):
        return self.odbicie <= ZMIANA_ODBICIA and self.osiowosc <= ZMIANA_DB and self.zysk <= ZMIANA_DB


def zbieznosc(p, i):
    zwykla, gesta = Antena(p, i), Antena(p, i, gestosc=2)
    # Impedancję odniesienia trzeba utrzymać tę samą, inaczej porównywalibyśmy dwa różne pytania.
    gesta.opor = zwykla.opor
    zmiany = []
    for od, do in p.pasma[i].okna:
        for f in {od, (od + do) / 2, do}:
            a, b = zwykla.policz(f), gesta.policz(f)
            zmiany.append((abs(_gamma(a) - _gamma(b)), abs(min(a.osiowosc, 60) - min(b.osiowosc, 60)),
                           abs(a.zysk_zgodny - b.zysk_zgodny)))
    return Zbieznosc(*(float(max(z)) for z in zip(*zmiany)))


def _gamma(w):
    return (w.impedancja - w.opor) / (w.impedancja + w.opor)
