"""Podstawa, mocowania i wyposażenie. Wszystko stoi pod anteną (z < 0) albo wokół niej.

Moduł nie wie nic o falach: dostaje promień przyłącza, promień drutów i wysokość.
"""
from qfh_studio.jezyk import T

from dataclasses import dataclass, replace
from math import acos, atan2, cos, degrees, hypot, pi, radians, sin

import FreeCAD as App
import Part

from . import obliczenia as obl, rura as rury
from .konstrukcje import bryly
from .konstrukcje.zlacza import GNIAZDA
from .montaz import bryly as zlacza, definicja, gwinty

Z = App.Vector(0, 0, 1)
BRAK, GWINT_ZEWNETRZNY, GWINT_WEWNETRZNY = "brak", "gwint_zewnetrzny", "gwint_wewnetrzny"
OBEJMA, DWIE_SRUBY, CZTERY_SRUBY, KROCIEC = "obejma", "dwie_sruby", "cztery_sruby", "krociec"
ZLACZE = "zlacze"       # wspólna definicja z Enclosure Studio, przez przykręcany adapter
RURA = "rura"           # głowica na koniec obudowy rurowej
MOCOWANIA = (BRAK, ZLACZE, RURA, GWINT_ZEWNETRZNY, GWINT_WEWNETRZNY, OBEJMA, DWIE_SRUBY, CZTERY_SRUBY, KROCIEC)
RURY = {"3/8 cala": 17.2, "1/2 cala": 21.3, "3/4 cala": 26.9, "1 cal": 33.7, "1 1/4 cala": 42.4, "1 1/2 cala": 48.3}
# Śruba: (otwór przelotowy, nakrętka na płasko, wysokość nakrętki)
SRUBY = {3: (3.4, 5.5, 2.4), 4: (4.5, 7.0, 3.2), 5: (5.5, 8.0, 4.7), 6: (6.6, 10.0, 5.2)}

OSLONA_WALEC, OSLONA_KOPULA, OSLONA_STOZEK, OSLONA_OSTROLUK = "walec", "kopula", "stozek", "ostroluk"
NA_WKRETY, NA_BAGNET, NA_ZATRZASK, NA_GWINT = "wkrety", "bagnet", "zatrzask", "gwint"
GRUBOSC_STOPY = 9.0     # w nią wchodzą wkręty 10 mm trzymające adapter złącza

SCIANKA_GNIAZDA = 2.4
TALERZ = 4.0            # grubość talerza bez osłony
WARGA_OSLONY = 8.0      # tak głęboko osłona nachodzi na talerz
KOLNIERZ_OSLONY = 3.0
DNO = 3.0
M3_PRZELOT, M3_WKRET = 3.4, 2.6     # wkręt sam nacina plastik
SZNUR, ROWEK_SZNURA = 2.0, 1.5      # uszczelka: średnica sznura i głębokość rowka


@dataclass(frozen=True)
class Mechanika:
    mocowanie: str = BRAK
    stopka: bool = True             # False: podstawa do anteny już wydrukowanej bez stopki
    gwint: str = "G 1/2"            # nazwa z tabeli albo "wlasny"
    gwint_srednica: float = 20.0
    gwint_skok: float = 1.5
    luz_gwintu: float = 0.3
    dlugosc: float = 16.0           # gwintu, obejmy albo króćca
    srednica_rury: float = 21.3     # masztu w obejmie albo samego króćca
    sruba: int = 5
    rozstaw: float = 50.0
    grubosc: float = 5.0
    wylot_boczny: bool = False
    oslona: bool = False
    oslona_scianka: float = 1.6
    oslona_luz: float = 2.0
    uszczelka: bool = False
    odplyw: bool = False
    komora: bool = False
    plytka_dlugosc: float = 40.0
    plytka_szerokosc: float = 25.0
    komora_wysokosc: float = 20.0
    gniazdo_sma: bool = False
    zacisk: bool = False
    szablony: bool = False
    probka: bool = False
    zlacze: str = ""                # definicja JSON z pakietu `montaz`; pusta = domyślne G 1/2 na nakrętkę
    oslona_ksztalt: str = OSLONA_WALEC
    oslona_mocowanie: str = NA_WKRETY
    oslona_zapas: float = 0.0       # dodatkowa wysokość nad anteną
    wentylacja: bool = False
    rura: str = ""                  # definicja JSON końca rury; pusta = domyślna
    odwrocona: bool = False         # antena wisi pod obudową: odpływ jest w szczycie osłony
    gniazdo_typ: str = "sma_n"      # klucz z `konstrukcje.zlacza`; działa razem z `gniazdo_sma`
    slupki: bool = True             # słupki pod płytkę LNA; bez nich komora jest tylko puszką na gniazdo

    stopka_m: int = 0               # gwint trzpienia szkieletu w mm; 0 = stopka wsuwana
    luz_stopki: float = 0.15        # mm na średnicy tego gwintu
    teren: int = 0                  # profil 0-2: zwykły, wzmocniony, pancerny
    molet_klosza: bool = False
    molet_podstawy: bool = False
    suwmiarka: bool = False         # wymiary anteny wpisano z pomiaru, program ich nie stroi
    po_zewnatrz: bool = False       # wysokości ramek podane po zewnętrznej stronie drutu
    obrotowa: bool = False          # trzpień przechodzi przez talerz i trzyma go nakrętka od spodu
    romby_klosza: bool = False
    romby_bazy: bool = False
    podzialka: float = 6.0
    wypuklosc: float = 0.65
    uszczelniona_komora: bool = False   # komora z zamkniętym dnem, uszczelką TPU i gniazdem z boku
    jednoczesciowa: bool = False    # szkielet i talerz w jednej bryle


from . import teren as detale


def kompletna(f):
    """Punkt wyjścia nowego projektu: antena na rurze, z gniazdem, do którego da się od razu podłączyć kabel."""
    return Mechanika(mocowanie=OBEJMA, komora=True, gniazdo_sma=True, slupki=False, gniazdo_typ="sma_n" if f > 300 else "bnc")


@dataclass(frozen=True)
class Obrys:
    """To, co podstawa musi wiedzieć o antenie."""
    przylacze: float    # promień stopki
    gniazdo: float      # głębokość gniazda
    drut: float         # promień po zewnętrznej stronie drutów i żeber
    wysokosc: float
    kanal: float        # promień kanału na kable
    sruby: float = 0.0          # promień czterech śrub przez reflektor; 0 = antena stoi w gnieździe
    zasilanie: tuple = ()       # (x, y) początków drutów poza osią
    kabel: float = 1.75         # promień otworu na pojedynczy kabel
    lustro: bool = False        # antena LHCP: otwory pod reflektorem są odbite, ale gwint zostaje prawy
    glowica: tuple = ()         # ([dodaj], [odejmij]) zamiast gniazda na stopkę: uchwyt anteny Wi-Fi
    kable: int = 1              # tyle kabli schodzi z anteny i tyle gniazd dostaje puszka
    przewod: float = 2.5        # średnica jednego z nich


def obrys_anteny(p):
    if not p.qfh:
        from . import geometria_krzywych   # tamten moduł korzysta z klasy Obrys
        return geometria_krzywych.obrys(p)
    uklad = obl.uloz(p)
    najszersza = max(a.promien for a in uklad.petle) if uklad.miesci_sie else uklad.petle[0].promien
    kable = 2 if len(uklad.petle) == 2 and uklad.miesci_sie or p.keen else 1
    return Obrys(obl.promien_przylacza(p, uklad), min(obl.GNIAZDO, obl.wolna_wysokosc(p, uklad)),
                 najszersza + p.drut / 2 + 0.5,
                 (max(uklad.z_gory) if uklad.miesci_sie else uklad.z_gory[0]) + p.drut + 2,
                 p.kabel * kable / 2 + 0.5, kable=kable, przewod=p.kabel)


def potrzebna_podstawa(m):
    return m.mocowanie != BRAK or m.oslona or m.komora


def wybrany_gwint(m):
    return gwinty.GWINTY.get(m.gwint) or gwinty.Gwint("wlasny", m.gwint_srednica, m.gwint_skok)


def normalizuj(m, o):
    """Dopasowuje wymiary do siebie, żeby zawsze powstała cała część. Zwraca (m, uwagi)."""
    uwagi = []
    if m.mocowanie not in MOCOWANIA:
        m = replace(m, mocowanie=BRAK)
    sruba = min(SRUBY, key=lambda s: abs(s - m.sruba))
    m = replace(m, sruba=sruba, gwint_skok=obl.przytnij(m.gwint_skok, 0.5, 6),
                gwint_srednica=obl.przytnij(m.gwint_srednica, 6, 120),
                dlugosc=obl.przytnij(m.dlugosc, 6, 120), srednica_rury=obl.przytnij(m.srednica_rury, 8, 120),
                oslona_scianka=obl.przytnij(m.oslona_scianka, 0.8, 5), grubosc=obl.przytnij(m.grubosc, 3, 20))
    if m.komora and m.gniazdo_sma and m.komora_wysokosc < _wysokosc_na_gniazdo(m):
        m = replace(m, komora_wysokosc=_wysokosc_na_gniazdo(m))
        if m.slupki:
            uwagi.append(T("Komora podwyższona do {0:.0f} mm, żeby zmieściło się gniazdo.").format(m.komora_wysokosc))
    if m.mocowanie == GWINT_ZEWNETRZNY:
        scianka = gwinty.minimalna_scianka(wybrany_gwint(m), m.luz_gwintu, 2 * o.kanal)
        if scianka < 1.5:
            uwagi.append(T("W gwincie {0} zostaje tylko {1:.1f} mm ścianki przy kanale kabla. Wybierz większy gwint albo cieńszy kabel.").format(wybrany_gwint(m).nazwa, max(scianka, 0)))
    if m.mocowanie in (DWIE_SRUBY, CZTERY_SRUBY):
        m = _dopasuj_plyte(m, o, uwagi)
    if m.mocowanie == ZLACZE:
        m = _dopasuj_zlacze(m, o, uwagi)
    if m.mocowanie == RURA:
        m = _dopasuj_do_rury(m, o, uwagi)
    return m, tuple(uwagi)


def _dopasuj_do_rury(m, o, uwagi):
    k = rury.koniec_z_json(m.rura)
    if m.komora:
        uwagi.append(T("Puszkę z gniazdem i komorę LNA pominięto: elektronika jest w rurze."))
        m = replace(m, komora=False)
    if m.odplyw and not m.odwrocona:
        uwagi.append(T("Odpływ pominięto: prowadziłby wodę do elektroniki."))
        m = replace(m, odplyw=False)
    najwiekszy = k.promien_srub - k.leb / 2 - 0.5
    if _promien_talerza(m, o) > najwiekszy:
        raise ValueError(T("Osłona zasłoniłaby wkręty głowicy. Zmniejsz odstęp osłony o co najmniej {0:.1f} mm albo weź szerszą rurę.").format(_promien_talerza(m, o) - najwiekszy))
    return replace(m, rura=rury.koniec_do_json(k))


def definicja_zlacza(m):
    return definicja.z_json(m.zlacze) if m.zlacze else definicja.Zlacze()


def _dopasuj_zlacze(m, o, uwagi):
    """Dopisuje do definicji to, co wynika z anteny: średnicę kołnierza i miejsce na wkręty."""
    z = definicja_zlacza(m)
    if z.kabel > z.kanal or o.kanal > z.kanal / 2 + 0.01:
        uwagi.append(T("Antena prowadzi przewody w kanale {0:.1f} mm, a złącze ma {1:g} mm.").format(2 * o.kanal, z.kanal))
    if z.rodzaj == definicja.OBEJMA:
        return replace(m, zlacze=definicja.do_json(z))
    kolnierz = 2 * (_promien_wkretow_adaptera(z) + definicja.WKRETY[z.wkret][2] / 2 + 1.5)
    if z.katy_wkretow:
        rozstaw = definicja.najmniejszy_rozstaw(z, max(promien_dolu(m, o), kolnierz / 2))
        if z.rozstaw < rozstaw:
            z = replace(z, rozstaw=float(round(rozstaw + 0.5)))
            uwagi.append(T("Rozstaw wkrętów złącza zwiększony do {0:.0f} mm, żeby łby minęły podstawę.").format(z.rozstaw))
    elif z.kolnierz < kolnierz:
        z = replace(z, kolnierz=round(kolnierz + 0.05, 1))
    _, ostrzezenia = definicja.uwagi(z)
    uwagi += ostrzezenia
    return replace(m, zlacze=definicja.do_json(z))


def _promien_wkretow_adaptera(z):
    return z.uszczelka_zewn + definicja.WKRETY[z.wkret][2] / 2 + 1.2


def _dopasuj_plyte(m, o, uwagi):
    # Łeb śruby i podkładka muszą zmieścić się obok podstawy.
    promien = promien_dolu(m, o) + 1.2 * SRUBY[m.sruba][1]
    najmniejszy = 2 * promien / (1 if m.mocowanie == DWIE_SRUBY else 2 ** 0.5)
    if m.rozstaw < najmniejszy:
        uwagi.append(T("Rozstaw śrub zwiększony z {0:.0f} do {1:.0f} mm, żeby łby minęły podstawę.").format(m.rozstaw, najmniejszy))
        m = replace(m, rozstaw=round(najmniejszy + 0.5))
    if m.wylot_boczny and m.grubosc < 2 * o.kanal + 1.5:
        m = replace(m, grubosc=2 * o.kanal + 1.5)
        uwagi.append(T("Płyta pogrubiona do {0:.1f} mm, żeby zmieścił się boczny wylot kabla.").format(m.grubosc))
    return m


# --- Wymiary wspólne -----------------------------------------------------

def _promien_oslony(m, o):
    return o.drut + m.oslona_luz


def _promien_komory(m, o):
    """Wewnętrzny: płytka po przekątnej, a obok niej cztery słupki na wkręty pokrywy. Sama puszka mieści gniazdo i łuk kabla."""
    # Helisa ma wejście daleko od osi, a jej kabel musi zejść do wnętrza obok słupka.
    wejscie = hypot(*o.zasilanie[0]) + o.kabel + 7.0 if o.zasilanie else 0.0
    if not m.slupki:
        # Nakrętka trzpienia musi się zmieścić między słupkami wkrętów, które wchodzą 6,5 mm w głąb komory.
        na_nakretke = detale.promien_nakretki(m.stopka_m) + 1.4 + 6.5 if m.obrotowa and m.stopka_m else 0.0
        return max(22.0 if m.uszczelniona_komora else 16.0, GNIAZDA[m.gniazdo_typ].obrys / 2 + 8.0, wejscie, na_nakretke)
    a, b = m.plytka_dlugosc, m.plytka_szerokosc
    return max(hypot(a, b) / 2 + 1, max(a, b) / 2 + 7.5, wejscie)


def _promien_slupkow(m, o):
    # Słupek o promieniu 3,5 mm musi wchodzić w ściankę, a nie tylko jej dotykać.
    return _promien_komory(m, o) - 3.0


def _promien_talerza(m, o):
    promien = o.przylacze + SCIANKA_GNIAZDA + 0.3
    if o.zasilanie:
        promien = max(promien, hypot(*o.zasilanie[0]) + o.kabel + 4)
    if m.oslona and not o.sruby:
        promien = max(promien, _promien_oslony(m, o) + m.oslona_scianka)
    if m.komora:
        promien = max(promien, _promien_komory(m, o) + 2.0)
    return promien


def _grubosc_talerza(m, o):
    if o.zasilanie and not m.komora:
        return TALERZ + 2 * o.kabel     # kable idą w poprzecznych rowkach pod reflektorem
    return WARGA_OSLONY + KOLNIERZ_OSLONY if m.oslona and not o.sruby else TALERZ


def promien_dolu(m, o):
    return _promien_komory(m, o) + 2.0 if m.komora else _promien_talerza(m, o)


# --- Klocki --------------------------------------------------------------

def _walec(r, z_od, z_do):
    return Part.makeCylinder(r, z_do - z_od, App.Vector(0, 0, z_od))


def _na_promieniu(r, kat, z):
    return App.Vector(r * cos(radians(kat)), r * sin(radians(kat)), z)


def _otwor_promieniowy(srednica, r_od, r_do, kat, z):
    return Part.makeCylinder(srednica / 2, r_do - r_od, _na_promieniu(r_od, kat, z), _na_promieniu(1, kat, 0))


def _pionowe(srednica, promien, katy, z_od, z_do):
    return [Part.makeCylinder(srednica / 2, z_do - z_od, _na_promieniu(promien, k, z_od)) for k in katy]


def _stozek(r_dol, r_gora, z_gora):
    """Przejście pod 45° bez podpór: od węższego dołu do szerszej góry. Kończy się na z_gora."""
    wysokosc = r_gora - r_dol
    if wysokosc < 0.2:
        return _walec(r_gora, z_gora - 0.2, z_gora), z_gora - 0.2
    return Part.makeCone(r_dol, r_gora, wysokosc, App.Vector(0, 0, z_gora - wysokosc)), z_gora - wysokosc


_zloz = zlacza.zloz


# --- Podstawa i osłona ---------------------------------------------------

KATY_WKRETOW = (0, 90, 180, 270)
KATY_OSLONY = (30, 150, 270)
KATY_REFLEKTORA = (22.5, 112.5, 202.5, 292.5)


def podstawa(m, o):
    """Talerz z gniazdem na stopkę anteny; bez komory ma od razu mocowanie."""
    dodaj, odejmij = _talerz(m, o)
    if o.glowica:
        dodaj, odejmij = dodaj + list(o.glowica[0]), odejmij + list(o.glowica[1])
    if m.komora:
        odejmij += _pionowe(M3_PRZELOT, _promien_slupkow(m, o), KATY_WKRETOW, -_grubosc_talerza(m, o) - 1, 1)
    else:
        nowe, dziury = _mocowanie(m, o, -_grubosc_talerza(m, o), _promien_talerza(m, o))
        dodaj, odejmij = dodaj + nowe, odejmij + dziury
    if m.molet_podstawy and not o.sruby and not m.komora:
        dol = -_grubosc_talerza(m, o)
        dodaj.append(detale.molet(_promien_talerza(m, o), dol + 0.3, dol + 2.7, True, 0.65))
    return _zloz(dodaj, odejmij)


def _talerz(m, o):
    if o.sruby:
        return _talerz_plaski(m, o)
    promien, dol = _promien_talerza(m, o), -_grubosc_talerza(m, o)
    r_gniazda = o.przylacze + 0.25
    dodaj = [_walec(promien, dol, dol + (KOLNIERZ_OSLONY if m.oslona else TALERZ))]
    odejmij = [_walec(o.kanal, dol - 1, 1)]
    if m.stopka_m:
        nowe, dziury = detale.gniazdo(m)
        dodaj += nowe
        odejmij += dziury
    elif m.jednoczesciowa:
        # Zamiast gniazda pełny cokół, w który wrasta rura szkieletu. Stożek rozkłada zginanie na talerz.
        dodaj.append(Part.makeCone(r_gniazda + SCIANKA_GNIAZDA + 3.0, r_gniazda + SCIANKA_GNIAZDA, o.gniazdo + 0.5, App.Vector(0, 0, -0.5)))
        # Cokół jest pełny, więc kanał kabla trzeba przez niego przeprowadzić aż do rury szkieletu.
        odejmij.append(_walec(o.kanal, 0, o.gniazdo + 1))
    elif not o.glowica:
        dodaj.append(_walec(r_gniazda + SCIANKA_GNIAZDA, -0.5, o.gniazdo))
        odejmij.append(_walec(r_gniazda, 0, o.gniazdo + 1))
    if o.gniazdo > 5 and not o.glowica and not m.stopka_m and not m.jednoczesciowa:
        odejmij += [_otwor_promieniowy(M3_PRZELOT, r_gniazda - 1, r_gniazda + SCIANKA_GNIAZDA + 1, k, o.gniazdo / 2)
                    for k in (45, 225)]
    if m.oslona:
        r_wargi = _promien_oslony(m, o) - 0.25
        nowe, dziury = _warga(m, r_wargi, dol)
        dodaj, odejmij = dodaj + nowe, odejmij + dziury
        if m.uszczelka and m.oslona_mocowanie == NA_WKRETY:
            szerokosc = SZNUR * 1.25 + 0.45*m.teren
            odejmij.append(_walec(r_wargi + 1, -szerokosc - 0.8, -0.8).cut(
                _walec(r_wargi - ROWEK_SZNURA - 0.35*m.teren, -szerokosc - 1.8, 0.2)))
    if m.odplyw and not m.komora:
        r_odplywu = (r_gniazda + SCIANKA_GNIAZDA + (_promien_oslony(m, o) if m.oslona else promien)) / 2
        if m.mocowanie != RURA:
            odejmij += _pionowe(3, r_odplywu, (90, 270), dol - 60, 1)
    return dodaj, odejmij


def _talerz_plaski(m, o):
    """Pod reflektor: cztery śruby M3 i droga dla kabli do początków drutów."""
    dol = -_grubosc_talerza(m, o)
    dodaj = [_walec(_promien_talerza(m, o), dol, 0)]
    odejmij = [_walec(o.kanal, dol - 1, 1)]
    # Wkręty wchodzą od góry i same nacinają plastik, bo od spodu dostęp zasłania mocowanie.
    znak = -1 if o.lustro else 1
    odejmij += _pionowe(M3_WKRET, o.sruby, [90 - znak * (90 - k) for k in KATY_REFLEKTORA], dol + 0.8, 1)
    for x, y in ((znak * a, b) for a, b in o.zasilanie):
        if m.komora:
            odejmij.append(Part.makeCylinder(o.kabel, 2 - dol, App.Vector(x, y, dol - 1)))
            continue
        promien = hypot(x, y)
        rowek = Part.makeBox(promien + o.kabel, 2 * o.kabel, 2 * o.kabel + 1, App.Vector(0, -o.kabel, -2 * o.kabel))
        rowek.rotate(App.Vector(), Z, degrees(atan2(y, x)))
        odejmij.append(rowek)
    return dodaj, odejmij


def _warga(m, r, dol):
    """Pionowy brzeg talerza, na który wchodzi osłona, z elementami wybranego mocowania."""
    srodek = -6.0 if m.teren and m.oslona_mocowanie == NA_WKRETY else -WARGA_OSLONY / 2
    if m.oslona_mocowanie == NA_BAGNET:
        return [_walec(r, dol, 0)] + [Part.makeCylinder(1.9, m.oslona_scianka + 3, _na_promieniu(r - 2.5, k, srodek - 1.5),
                                                        _na_promieniu(1, k, 0)) for k in KATY_OSLONY], []
    if m.oslona_mocowanie == NA_ZATRZASK:
        # Rowek o przekroju V: zatrzask wchodzi z oporem, a osłonę da się zdjąć bez narzędzi.
        rowek = _pierscien_v(r, ZATRZASK + 0.15, srodek)
        return [_walec(r, dol, 0)], [rowek]
    if m.oslona_mocowanie == NA_GWINT:
        gwint = _gwint_oslony(m, r)
        zwoje = gwinty.bryla(gwint, -dol, LUZ_GWINTU_OSLONY)
        zwoje.translate(App.Vector(0, 0, dol))
        return [zwoje], []
    return [_walec(r, dol, 0)], [_otwor_promieniowy(M3_WKRET, r - 7, r + 1, k, srodek) for k in KATY_OSLONY]


ZATRZASK = 0.6              # mm, wysokość wypustki na promieniu
# Przy luzie 0,5 mm szczyt zwoju leżałby dokładnie na wewnętrznej ścianie klosza i psuł sklejanie.
SKOK_OSLONY, LUZ_GWINTU_OSLONY = 2.0, 0.7


def _gwint_oslony(m, r_wargi):
    return gwinty.Gwint("oslona", 2 * r_wargi, SKOK_OSLONY)


def _pierscien_v(r, wysokosc, z):
    """Pierścień o trójkątnym przekroju skierowany do środka od promienia r."""
    rogi = [(r + 0.2, z - wysokosc - 0.2), (r - wysokosc, z), (r + 0.2, z + wysokosc + 0.2)]
    return Part.Face(Part.makePolygon([App.Vector(x, 0, h) for x, h in rogi + rogi[:1]])).revolve(App.Vector(), Z, 360)


def _profil_oslony(m, r, gora, szczyt_drutu, r_drutu):
    """[(promień, z)] wnętrza klosza od krawędzi cylindra do osi."""
    if m.oslona_ksztalt == OSLONA_STOZEK:
        return [(r, gora), (0.25 * r, gora + 0.75 * r), (0, gora + 0.75 * r)]
    if m.oslona_ksztalt == OSLONA_OSTROLUK:
        return _ostroluk(r, szczyt_drutu + m.oslona_zapas, min(r_drutu + 0.3 * m.oslona_luz, 0.98 * r))
    if m.oslona_ksztalt == OSLONA_KOPULA:
        # Czasza ma promień klosza; jej środek jest tak nisko, żeby róg anteny jeszcze się w niej mieścił.
        srodek = max(szczyt_drutu + m.oslona_zapas - (r ** 2 - min(r_drutu + 0.3 * m.oslona_luz, 0.98 * r) ** 2) ** 0.5, 0.0)
        return [(r * cos(radians(k)), srodek + r * sin(radians(k))) for k in range(0, 90, 6)] + [(0, srodek + r)]
    faza = min(4.0, r / 3)
    # Faza u góry: klosz drukuje się do góry dnem i pierwsza warstwa się nie odkleja.
    return [(r, gora - faza), (r - faza, gora), (0, gora)]


def _ostroluk(r, szczyt_drutu, r_drutu):
    """Łuk o promieniu 1,3 r aż do nachylenia 45°, dalej stożek. Nigdzie nie wisi, więc drukuje się bez podpór."""
    duzy = 1.3 * r
    # Łuk zaczyna się tak nisko, żeby na wysokości końca drutów był jeszcze szerszy od nich.
    kat_drutu = min(acos(1 - (r - r_drutu) / duzy), radians(45))
    start = max(szczyt_drutu - duzy * sin(kat_drutu), 0.0)
    luk = [(r - duzy * (1 - cos(radians(k))), start + duzy * sin(radians(k))) for k in range(0, 46, 5)]
    r_konca, z_konca = luk[-1]
    czubek = 0.1 * r
    return luk + [(czubek, z_konca + r_konca - czubek), (0, z_konca + r_konca - czubek)]


def oslona(m, o):
    """Klosz zdejmowany od góry. Nad reflektorem ma własny kołnierz przykręcany do blachy."""
    r, t = _promien_oslony(m, o), m.oslona_scianka
    gora = o.wysokosc + m.oslona_luz + m.oslona_zapas
    dol = 0.0 if o.sruby else -WARGA_OSLONY
    wnetrze = _profil_oslony(m, r, gora, o.wysokosc, o.drut)
    zewnetrze = _profil_oslony(m, r + t, gora + t, o.wysokosc + t, o.drut)
    if m.oslona_ksztalt == OSLONA_KOPULA:
        zewnetrze = [((r + t) * cos(radians(k)), wnetrze[0][1] + (r + t) * sin(radians(k))) for k in range(0, 90, 6)]
        zewnetrze.append((0, wnetrze[-1][1] + t))
    if m.oslona_ksztalt == OSLONA_OSTROLUK:
        zewnetrze = _odsuniety(wnetrze, t)
    punkty = [(r, dol), (r + t, dol)] + zewnetrze + wnetrze[::-1]
    klosz = Part.Face(Part.makePolygon([App.Vector(x, 0, z) for x, z in punkty + punkty[:1]])).revolve(App.Vector(), Z, 360)
    dodaj, odejmij = _mocowanie_oslony(m, o, r, dol)
    if m.odwrocona and m.odplyw:
        # Osłona wisi, więc skropliny zbierają się w jej szczycie.
        odejmij.append(_walec(1.25, gora, wnetrze[-1][1] + t + 1))
    if m.wentylacja:
        # Szczeliny u dołu, pod okapem ścianki; nie zastępują odpływu.
        odejmij += [_otwor_promieniowy(2.0, r - 1, r + t + 1, k, dol + (4 if o.sruby else WARGA_OSLONY + 3)) for k in range(0, 360, 45)]
    if (m.molet_klosza or m.teren) and zewnetrze[0][1] > 16:
        koniec = zewnetrze[0][1]-3
        start = 7
        if m.romby_klosza and m.molet_klosza:
            pas = min(2*m.podzialka,(koniec-7)*0.45)
            dodaj.append(detale.romby(r+t,7,7+pas,m.podzialka,m.wypuklosc))
            start += pas + 1
        proste = m.molet_klosza and not m.romby_klosza
        if proste or m.teren:
            dodaj.append(detale.molet(r+t,start,koniec,proste,m.wypuklosc,(0,4,8)[m.teren]))
    return _zloz([klosz] + dodaj, odejmij)


def _odsuniety(wnetrze, t):
    """Obrys klosza odsunięty o stałą grubość ścianki, prostopadle do niej."""
    punkty = []
    for n, (x, z) in enumerate(wnetrze[:-1]):
        (x1, z1), (x2, z2) = wnetrze[max(n - 1, 0)], wnetrze[min(n + 1, len(wnetrze) - 2)]
        dlugosc = hypot(x2 - x1, z2 - z1)
        nx, nz = ((z2 - z1) / dlugosc, (x1 - x2) / dlugosc) if n else (1.0, 0.0)
        punkty.append((x + nx * t, z + nz * t))
    szczyt = wnetrze[-1][1] + t
    r_szczytu = punkty[-1][0] - (szczyt - punkty[-1][1])
    # Ostatni stożek ciągniemy pod tym samym kątem do płaskiego czubka.
    return punkty + ([(r_szczytu, szczyt)] if r_szczytu > 0.2 else []) + [(0, szczyt)]


def _mocowanie_oslony(m, o, r, dol):
    t, srodek = m.oslona_scianka, -WARGA_OSLONY / 2
    if m.teren and m.oslona_mocowanie == NA_WKRETY:
        srodek = -6.0
    if o.sruby:
        kolnierz = _walec(r + t + 9, 0, 3).cut(_walec(r, -1, 4))
        return [kolnierz], _pionowe(M3_PRZELOT, r + t + 5, KATY_OSLONY, -1, 4)
    if m.oslona_mocowanie == NA_BAGNET:
        odejmij = []
        for k in KATY_OSLONY:
            odejmij.append(_wycinek(r - 1, r + t + 1, dol - 1, srodek + 0.7, k - 90 / r - 5, k + 90 / r + 5))
            odejmij.append(_wycinek(r - 1, r + t + 1, srodek - 3.7, srodek + 0.7, k - 90 / r - 5, k + 25))
        return [], odejmij
    if m.oslona_mocowanie == NA_ZATRZASK:
        return [_pierscien_v(r, ZATRZASK, srodek)], []
    if m.oslona_mocowanie == NA_GWINT:
        r_wargi = r - 0.25
        wysokosc = _grubosc_talerza(m, o) - KOLNIERZ_OSLONY
        # Zwoje są węższe od wnętrza klosza, więc na wysokości wargi dochodzi pierścień z gwintem.
        pierscien = _walec(r + t, dol, 0.5).cut(_walec(r_wargi - 1.6, dol - 1, 1))
        narzedzie = gwinty.bryla(_gwint_oslony(m, r_wargi), wysokosc + 2, LUZ_GWINTU_OSLONY, wewnetrzny=True)
        narzedzie.translate(App.Vector(0, 0, dol - 1))
        return [pierscien], [narzedzie]
    return [], [_otwor_promieniowy(M3_PRZELOT, r - 1, r + t + 1, k, srodek) for k in KATY_OSLONY]


def _wycinek(r_od, r_do, z_od, z_do, kat_od, kat_do):
    klin = Part.makeCylinder(r_do, z_do - z_od, App.Vector(0, 0, z_od), Z, kat_do - kat_od)
    klin.rotate(App.Vector(), Z, kat_od)
    return klin.cut(_walec(r_od, z_od - 1, z_do + 1))


# --- Komora na wzmacniacz ------------------------------------------------

def komora(m, o):
    """Puszka pod talerzem: słupki pod płytkę, wylot kabla i mocowanie od spodu."""
    r, gora = _promien_komory(m, o), -_grubosc_talerza(m, o)
    dol = gora - m.komora_wysokosc - DNO
    katy, r_slupka = KATY_WKRETOW, _promien_slupkow(m, o)
    dodaj = [_walec(r + 2, dol, gora)]
    if m.uszczelniona_komora:
        dodaj.append(_walec(r+4.5,gora-4,gora))
    wnetrze = _walec(r, dol + DNO, gora + 1).cut(_pionowe(7, r_slupka, katy, dol + DNO - 1, gora + 1))
    odejmij = [wnetrze] + _pionowe(M3_WKRET, r_slupka, katy, gora - 12, gora + 1)
    slupki, dziurki = _slupki_plytki(m, dol + DNO) if m.slupki else ([], [])
    if m.gniazdo_sma:
        plytki, otwory = _lica_gniazd(m, o)
        dodaj, odejmij = dodaj + plytki, odejmij + otwory
    nowe, dziury = _mocowanie(m, o, dol, r + 2)
    if m.uszczelniona_komora:
        odejmij.append(detale.pierscien(r+2.25,gora-1.6,gora+1,2.6))
    else:
        odejmij.append(_walec(o.kanal, dol - 1, dol + DNO + 1))
    # Słupki dokładamy po wydrążeniu puszki.
    if m.molet_podstawy:
        if m.romby_bazy:
            dodaj.append(detale.romby(r+2,dol+0.5,dol+6.5,m.podzialka,m.wypuklosc))
        else:
            dodaj.append(detale.molet(r+2,dol+0.5,dol+3.5,True,m.wypuklosc))
    puszka = _zloz(dodaj + nowe, odejmij + dziury)
    return _zloz([puszka] + slupki, dziurki)


def uszczelka_komory(m, o):
    """Pierścień TPU 1,9 × 2,0 mm w rowku 2,6 × 1,6 mm: 20% ścisku i 91% wypełnienia rowka."""
    r = _promien_komory(m, o)
    z = -_grubosc_talerza(m, o)
    return detale.pierscien(r + 2.25, z - 1.6, z + 0.4, 1.9)


# --- Gniazdo w ściance puszki --------------------------------------------

KATY_GNIAZD = (45, 225)     # między słupkami na wkręty podstawy
LICO = 1.0                  # tyle płaskie lico wystaje poza okrągłą ściankę


def _pol_lica(m):
    return GNIAZDA[m.gniazdo_typ].obrys / 2 + 1.5


def _wysokosc_na_gniazdo(m):
    return round(2 * _pol_lica(m) + 1.5, 1)


def _os_gniazda(m, o):
    """Wysokość osi gniazda i odległość płaskiego lica od osi anteny."""
    return -_grubosc_talerza(m, o) - m.komora_wysokosc / 2, _promien_komory(m, o) + 2.0 + LICO


def _na_miejsce(ksztalt, kat, z, promien):
    """Klocki gniazd mają wtyk od -X i płytę w x = 0. Tu wtyk ma wystawać z puszki na zewnątrz."""
    ksztalt = ksztalt.copy()
    ksztalt.rotate(App.Vector(), Z, 180 + kat)
    ksztalt.translate(_na_promieniu(promien, kat, z))
    return ksztalt


def _grubosc_lica(m, o):
    """Od lica do miejsca, w którym brzeg płaskiej ścianki chowa się w okrągłym wnętrzu."""
    r = _promien_komory(m, o)
    return r + 2.0 + LICO - (r ** 2 - min(_pol_lica(m), 0.9 * r) ** 2) ** 0.5


def _lica_gniazd(m, o):
    (z, promien), g, gleboko = _os_gniazda(m, o), GNIAZDA[m.gniazdo_typ], _grubosc_lica(m, o)
    dodaj, odejmij = [], []
    for kat in KATY_GNIAZD[:o.kable]:
        dodaj.append(_na_miejsce(bryly.srodkowy((0, gleboko), 0, 0, 2 * _pol_lica(m), 2 * _pol_lica(m)), kat, z, promien))
        odejmij += [_na_miejsce(x, kat, z, promien) for x in bryly.otwory_gniazda(g, 0.0, 0, 0, gleboko)]
        if _oring_gniazda(m):
            odejmij.append(_na_miejsce(bryly.wzdluz_x(ORING_GNIAZDA[2], -1, ORING_GNIAZDA[3]), kat, z, promien))
    return dodaj, odejmij


ORING_GNIAZDA = (6.0, 1.0, 4.3, 0.75)      # O-ring 6 × 1 pod sześciokąt gniazda SMA: średnica, przekrój, promień i głębokość wybrania


def _oring_gniazda(m):
    """Gwint gniazda w plastikowej ściance sam nie jest szczelny. Wybranie ściska kupny O-ring o jedną czwartą."""
    return m.uszczelniona_komora and GNIAZDA[m.gniazdo_typ].na_nakretke and GNIAZDA[m.gniazdo_typ].gwint < 7


def oringi_gniazd(m, o):
    """Podgląd O-ringów pod gniazdami, w stanie swobodnym."""
    z, promien = _os_gniazda(m, o)
    srednica, sznur, _, gleboko = ORING_GNIAZDA
    torus = Part.makeTorus(srednica / 2 + sznur / 2, sznur / 2, App.Vector(gleboko - sznur / 2, 0, 0), App.Vector(1, 0, 0))
    return Part.Compound([_na_miejsce(torus, kat, z, promien) for kat in KATY_GNIAZD[:o.kable]])


def gniazda(m, o):
    """Podgląd gniazd na swoich miejscach."""
    z, promien = _os_gniazda(m, o)
    return Part.Compound([_na_miejsce(bryly.bryla_gniazda(GNIAZDA[m.gniazdo_typ], 0.0, plyta=2.5), kat, z, promien) for kat in KATY_GNIAZD[:o.kable]])


def przewody(m, o):
    """Kable od talerza do gniazd. W podglądzie łamią się pod kątem prostym, w naturze idą łukiem."""
    z, promien = _os_gniazda(m, o)
    koniec = promien - 2.5 - sum(GNIAZDA[m.gniazdo_typ].koncowka[1:]) * 0.5 - 2.0
    kable = []
    for n, kat in enumerate(KATY_GNIAZD[:o.kable]):
        x, y = o.zasilanie[0] if o.zasilanie else _na_promieniu(o.przewod / 2 * (o.kable - 1), kat, 0)[:2]
        gora = App.Vector(x, y, 1.0)
        kable.append(bryly.drut([(tuple(gora), (x, y, z), tuple(_na_promieniu(koniec, kat, z)))], o.przewod))
    return Part.Compound(kable)


def _slupki_plytki(m, z):
    x, y = m.plytka_dlugosc / 2 - 3, m.plytka_szerokosc / 2 - 3
    miejsca = [App.Vector(a * x, b * y, z - 0.2) for a in (-1, 1) for b in (-1, 1)]
    return ([Part.makeCylinder(2.6, 5.2, v) for v in miejsca],
            [Part.makeCylinder(1.05, 6, v + App.Vector(0, 0, 0.7)) for v in miejsca])


# --- Mocowania -----------------------------------------------------------

def _mocowanie(m, o, z, promien):
    """(dodaj, odejmij) dla wybranego mocowania pod płaszczyzną z."""
    budowa = {GWINT_ZEWNETRZNY: _gwint_zewnetrzny, GWINT_WEWNETRZNY: _gwint_wewnetrzny, OBEJMA: _obejma,
              DWIE_SRUBY: _plyta_na_sruby, CZTERY_SRUBY: _plyta_na_sruby, KROCIEC: _krociec,
              ZLACZE: _stopa_zlacza, RURA: _glowica_rury}.get(m.mocowanie)
    return budowa(m, o, z, promien) if budowa else ([], [])


def _stopa_zlacza(m, o, z, promien):
    """Płaska stopa pod adapter: rowek na drugą uszczelkę i cztery otwory na wkręty."""
    zl = definicja_zlacza(m)
    if zl.rodzaj == definicja.OBEJMA:
        # Kołnierz obejmy nie potrzebuje adaptera: rura wychodzi z obudowy.
        return _obejma(replace(m, srednica_rury=zl.srednica_rury, dlugosc=zl.zazebienie - 1), o, z, promien)
    r = _promien_stopy(zl)
    stozek, dol = _stozek(r, max(promien, r), z)
    dodaj = [stozek, _walec(r, dol - GRUBOSC_STOPY, dol + 0.01)]
    spod = dol - GRUBOSC_STOPY
    # 10 mm wkręta minus to, co zostaje w kołnierzu adaptera pod łbem, plus 1 mm na końcówkę.
    glebokosc = definicja.DLUGOSC_WKRETA - _pod_lbem(zl) + 1.0
    odejmij = _pionowe(definicja.WKRETY[zl.wkret][0], _promien_wkretow_adaptera(zl), KATY_REFLEKTORA, spod - 1, spod + glebokosc)
    odejmij.append(_walec(min(zl.kanal / 2, max(o.kanal, o.przylacze - SCIANKA_GNIAZDA)), spod - 1, z + 1))
    if zl.uszczelka != definicja.BEZ_USZCZELKI:
        r_od, r_do, rowek = zl.rowek
        odejmij.append(_walec(r_do, spod - 1, spod + rowek).cut(_walec(r_od, spod - 2, spod + rowek + 1)))
    return dodaj, odejmij


def _glowica_rury(m, o, z, promien):
    from . import geometria_rury    # tamten moduł nie zna anten, a ten nie zna wnętrza rury
    return geometria_rury.glowica_pod_antene(rury.koniec_z_json(m.rura), z, promien, o.kanal)


def uszczelka_oslony(m, o):
    """Pierścień TPU do rowka pod wargą osłony. Można go zastąpić sznurem albo O-ringiem 2 mm."""
    if m.teren:
        r = _promien_oslony(m,o) - 0.25 - ROWEK_SZNURA - 0.35*m.teren
        return _walec(_promien_oslony(m,o)+0.4,-2.9-0.45*m.teren,-1.1).cut(_walec(r,-5,0))
    r = _promien_oslony(m, o) - 0.25 - ROWEK_SZNURA
    # Przekrój 2,05 mm w szczelinie 1,75 mm: 15% ścisku, a z góry i z dołu zostaje miejsce na odkształcenie.
    return _walec(r + ROWEK_SZNURA + 0.55, -2.9, -1.1).cut(_walec(r, -4, 0))


def _promien_stopy(zl):
    return _promien_wkretow_adaptera(zl) + definicja.WKRETY[zl.wkret][2] / 2 + 1.5


WYSOKOSC_LBA = 2.4


def _pod_lbem(zl):
    return zl.grubosc_kolnierza - WYSOKOSC_LBA


def spod_mocowania(m, o):
    """Wysokość płaszczyzny styku z obudową w układzie anteny; tu wypada z = 0 definicji złącza."""
    if m.mocowanie == RURA:
        from . import geometria_rury
        return geometria_rury.spod_glowicy(rury.koniec_z_json(m.rura), -_grubosc_talerza(m, o), _promien_talerza(m, o))
    zl = definicja_zlacza(m)
    promien, z = ((_promien_komory(m, o) + 2, -_grubosc_talerza(m, o) - m.komora_wysokosc - DNO) if m.komora
                  else (_promien_talerza(m, o), -_grubosc_talerza(m, o)))
    if zl.rodzaj == definicja.OBEJMA:
        r = zl.srednica_rury / 2 + 0.2 + 4.0
        return _stozek(r, max(promien, r), z)[1] - 3 - zl.zazebienie
    r = _promien_stopy(zl)
    return _stozek(r, max(promien, r), z)[1] - GRUBOSC_STOPY - zl.grubosc_kolnierza


def adapter(m):
    """Wymienna część łącząca stopę anteny z obudową; w układzie definicji złącza, bez podpór w druku."""
    zl = definicja_zlacza(m)
    dodaj, odejmij = zlacza.strona_anteny(zl)
    _, przelot, leb = definicja.WKRETY[zl.wkret]
    r = _promien_wkretow_adaptera(zl)
    odejmij += _pionowe(przelot, r, KATY_REFLEKTORA, -1, zl.grubosc_kolnierza + 1)
    odejmij += _pionowe(leb + 0.4, r, KATY_REFLEKTORA, -1, WYSOKOSC_LBA)
    return _zloz(dodaj, odejmij)


def _gwint_zewnetrzny(m, o, z, promien):
    gwint = wybrany_gwint(m)
    r = gwint.srednica_rdzenia / 2 - m.luz_gwintu / 2
    stozek, dol = _stozek(r, max(promien, r), z)
    trzpien = gwinty.bryla(gwint, m.dlugosc + 0.5, m.luz_gwintu)
    trzpien.translate(App.Vector(0, 0, dol - m.dlugosc))
    kanal = _walec(min(o.kanal, r - 1.0), dol - m.dlugosc - 1, z + 1)
    return [stozek, trzpien], [kanal]


def _gwint_wewnetrzny(m, o, z, promien):
    gwint = wybrany_gwint(m)
    r = gwint.srednica / 2 + 4
    stozek, dol = _stozek(r, max(promien, r), z)
    narzedzie = gwinty.bryla(gwint, m.dlugosc, m.luz_gwintu, wewnetrzny=True)
    narzedzie.translate(App.Vector(0, 0, dol - m.dlugosc))
    r_otworu = gwint.srednica / 2 + m.luz_gwintu / 2
    wlot = Part.makeCone(r_otworu + 0.6, r_otworu - gwint.glebokosc, gwint.glebokosc + 0.6,
                         App.Vector(0, 0, dol - m.dlugosc - 0.01))
    return [stozek, _walec(r, dol - m.dlugosc, dol + 0.01)], [narzedzie, wlot, _walec(o.kanal, dol - 1, z + 1)]


def _krociec(m, o, z, promien):
    r = m.srednica_rury / 2
    stozek, dol = _stozek(r, max(promien, r), z)
    rowki = [_walec(r + 1, h, h + 3).cut(_walec(r - 0.8, h - 1, h + 4))
             for h in (dol - 0.35 * m.dlugosc, dol - 0.75 * m.dlugosc)] if m.dlugosc >= 14 else []
    return [stozek, _walec(r, dol - m.dlugosc, dol + 0.01)], rowki + [_walec(min(o.kanal, r - 1.2), dol - m.dlugosc - 1, z + 1)]


def _obejma(m, o, z, promien):
    """Rozcięta tuleja na maszt, ściągana dwiema śrubami."""
    otwor, na_plasko, nakretka = SRUBY[m.sruba]
    r, dlugosc = m.srednica_rury / 2 + 0.2, max(m.dlugosc, 2.6 * na_plasko + 6)
    # Domyślne 5 mm daje dotychczasową ściankę 4 mm, więc starsze obejmy się nie zmieniają.
    scianka, szczelina, ucho = max(4.0, m.grubosc - 1.0), 3.0, na_plasko + 5
    grubosc_ucha = nakretka + scianka
    stozek, dol = _stozek(r + scianka, max(promien, r + scianka), z)
    # Dach nad masztem oddziela obejmę od talerza i jest ogranicznikiem wsunięcia.
    dach = dol - 3
    z_dolu = dach - dlugosc
    uszy = Part.makeBox(scianka + ucho, 2 * grubosc_ucha + szczelina, dlugosc,
                        App.Vector(r, -grubosc_ucha - szczelina / 2, z_dolu))
    dodaj = [stozek, _walec(r + scianka, z_dolu, dol + 0.01), uszy]
    odejmij = [_walec(r, z_dolu - 1, dach), _walec(o.kanal, dach - 1, z + 1),
               Part.makeBox(r + scianka + ucho + 1, szczelina, dlugosc + 1, App.Vector(0, -szczelina / 2, z_dolu - 1)),
               # Poziome nacięcie uwalnia uszy od dachu, inaczej śruby nie ścisnęłyby góry.
               Part.makeBox(2 * r + 60, 4 * r + 60, 1.5, App.Vector(0, -2 * r - 30, dach - 1.5))]
    x = r + scianka + ucho / 2
    for h in (z_dolu + dlugosc * 0.25, z_dolu + dlugosc * 0.75 - 1):
        odejmij.append(Part.makeCylinder(otwor / 2, 60, App.Vector(x, -30, h), App.Vector(0, 1, 0)))
        odejmij.append(_nakretka(na_plasko + 0.3, nakretka + 1,
                                 App.Vector(x, szczelina / 2 + grubosc_ucha - nakretka, h)))
    return dodaj, odejmij


def _nakretka(na_plasko, wysokosc, miejsce):
    """Sześciokątne gniazdo w osi Y, wierzchołkiem do góry, żeby strop nie wisiał w powietrzu."""
    r = na_plasko / 3 ** 0.5
    rogi = [miejsce + App.Vector(r * sin(pi * n / 3), 0, r * cos(pi * n / 3)) for n in range(6)]
    return Part.Face(Part.makePolygon(rogi + rogi[:1])).extrude(App.Vector(0, wysokosc, 0))


def _plyta_na_sruby(m, o, z, promien):
    otwor, na_plasko, _ = SRUBY[m.sruba]
    r_ucha, dol = na_plasko, z - m.grubosc
    pol = m.rozstaw / 2
    miejsca = [(-pol, 0), (pol, 0)] if m.mocowanie == DWIE_SRUBY else [(a * pol, b * pol) for a in (-1, 1) for b in (-1, 1)]
    dodaj = [_walec(promien, dol, z + 0.01)] + [
        Part.makeCylinder(r_ucha, m.grubosc, App.Vector(x, y, dol)) for x, y in miejsca]
    if m.mocowanie == DWIE_SRUBY:
        dodaj.append(Part.makeBox(m.rozstaw, 2 * r_ucha, m.grubosc, App.Vector(-pol, -r_ucha, dol)))
    else:
        for a, b in ((m.rozstaw, m.rozstaw + 2 * r_ucha), (m.rozstaw + 2 * r_ucha, m.rozstaw)):
            dodaj.append(Part.makeBox(a, b, m.grubosc, App.Vector(-a / 2, -b / 2, dol)))
    odejmij = [Part.makeCylinder(otwor / 2, m.grubosc + 2, App.Vector(x, y, dol - 1)) for x, y in miejsca]
    odejmij.append(_walec(o.kanal, dol - 1, z + 1))
    if m.wylot_boczny:
        odejmij.append(Part.makeBox(2 * o.kanal, 3 * m.rozstaw, 2 * o.kanal + 1, App.Vector(-o.kanal, 0, dol - 1)))
    return dodaj, odejmij


# --- Drobne części -------------------------------------------------------

def zacisk_kabla(m, srednica_kabla):
    """Odciążenie przewodu: rozcięta tulejka ściągana wkrętem M3, przykręcana dwoma wkrętami."""
    r, dlugosc = srednica_kabla / 2, 14.0
    r_zewn, ucho = r + 3.0, 9.0
    os = App.Vector(0, 0, r_zewn + 1.5)
    kierunek = App.Vector(1, 0, 0)
    tulejka = Part.makeCylinder(r_zewn, dlugosc, os + App.Vector(-dlugosc / 2, 0, 0), kierunek)
    stopa = Part.makeBox(dlugosc, 2 * r_zewn + 20, 3, App.Vector(-dlugosc / 2, -r_zewn - 10, 0))
    szyjka = Part.makeBox(dlugosc, 2 * r_zewn, os.z, App.Vector(-dlugosc / 2, -r_zewn, 0))
    uszy = Part.makeBox(dlugosc, 9.5, r_zewn + ucho, App.Vector(-dlugosc / 2, -4.75, os.z))
    odejmij = [Part.makeCylinder(r, dlugosc + 2, os + App.Vector(-dlugosc / 2 - 1, 0, 0), kierunek),
               Part.makeBox(dlugosc + 2, 1.5, 60, App.Vector(-dlugosc / 2 - 1, -0.75, os.z)),
               Part.makeCylinder(M3_PRZELOT / 2, 30, App.Vector(0, -15, os.z + r_zewn + ucho / 2), App.Vector(0, 1, 0))]
    odejmij += [Part.makeCylinder(M3_PRZELOT / 2, 5, App.Vector(0, y, -1)) for y in (-r_zewn - 6, r_zewn + 6)]
    return _zloz([tulejka, stopa, szyjka, uszy], odejmij)


def probka_gwintu(m):
    """Krótki odcinek wybranego gwintu: kwadrans druku zamiast całej podstawy."""
    gwint, wysokosc = wybrany_gwint(m), 6 * wybrany_gwint(m).skok
    if m.mocowanie == GWINT_WEWNETRZNY:
        tuleja = _walec(gwint.srednica / 2 + 4, 0, wysokosc)
        narzedzie = gwinty.bryla(gwint, wysokosc + 2, m.luz_gwintu, wewnetrzny=True)
        narzedzie.translate(App.Vector(0, 0, -1))
        return _zloz([tuleja], [narzedzie])
    trzpien = gwinty.bryla(gwint, wysokosc, m.luz_gwintu)
    trzpien.translate(App.Vector(0, 0, 0))
    leb = _walec(gwint.srednica / 2 + 2, wysokosc - 0.01, wysokosc + 4)
    return _zloz([trzpien, leb], [_walec(gwint.srednica_rdzenia / 2 - 3, -1, wysokosc + 5)])
