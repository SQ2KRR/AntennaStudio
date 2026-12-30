"""Bryły obu stron złącza w układzie z `definicja`: z = 0 to płaszczyzna styku, +z w stronę anteny."""
from qfh_studio.jezyk import T

from math import cos, radians, sin

import FreeCAD as App
import Part

from . import definicja as d, gwinty

Z = App.Vector(0, 0, 1)
LUZ_KATA = 2.0      # stopnie zapasu bagnetu z każdej strony występu
KAT_BLOKADY = 60.0


def walec(r, z_od, z_do, x=0.0, y=0.0):
    return Part.makeCylinder(r, z_do - z_od, App.Vector(x, y, z_od))


def na_kole(r, stopnie):
    return r * cos(radians(stopnie)), r * sin(radians(stopnie))


def zloz(dodaj, odejmij=()):
    """Jedna poprawna bryła albo wyjątek; nigdy uszkodzona część."""
    bryla = dodaj[0].fuse(list(dodaj[1:])) if len(dodaj) > 1 else dodaj[0]
    if odejmij:
        bryla = bryla.cut(list(odejmij))
    prostsza = bryla.copy().removeSplitter()
    bryla = prostsza if prostsza.isValid() else bryla
    if len(bryla.Solids) != 1 or not bryla.isValid():
        raise RuntimeError(T("OpenCASCADE nie skleił tej części. Zmień lekko jej wymiary."))
    return bryla.Solids[0]


def _wycinek(r_od, r_do, z_od, z_do, kat_od, kat_do):
    """Fragment pierścienia między dwoma kątami."""
    bryla = Part.makeCylinder(r_do, z_do - z_od, App.Vector(0, 0, z_od), Z, kat_do - kat_od)
    bryla.rotate(App.Vector(), Z, kat_od)
    return bryla.cut(walec(r_od, z_od - 1, z_do + 1)) if r_od else bryla


def _gwint(z):
    return gwinty.GWINTY[z.rozmiar]


def _w_fazie(gwintowana, z, zaglebienie):
    """Opuszcza gwint tak, żeby szczyt zwoju pod kątem 0° wypadł w z = 0.

    Obie strony mają wtedy tę samą fazę: złożenie w CAD nie ma nakładających się zwojów, a antena
    dokręcona do oporu zawsze patrzy w tę samą stronę.
    """
    gwintowana.translate(App.Vector(0, 0, -zaglebienie))
    gwintowana.rotate(App.Vector(), Z, -360 * zaglebienie / z.gwint[1])
    return gwintowana


# --- Strona anteny -------------------------------------------------------

def strona_anteny(z):
    """([dodaj], [odejmij]): kołnierz od z = 0 w górę i to, co wchodzi w obudowę."""
    d.sprawdzone(z)
    if z.rodzaj == d.OBEJMA:
        raise d.BladDefinicji(T("Obejmę po stronie anteny buduje podstawa anteny."))
    r_kanalu, gora = z.kanal / 2, z.grubosc_kolnierza
    dodaj = [walec(z.promien_kolnierza, 0, gora)]
    odejmij = [walec(r_kanalu, -z.dlugosc_trzpienia - 1, gora + 1)]
    if z.uszczelka != d.BEZ_USZCZELKI:
        r_od, r_do, glebokosc = z.rowek
        odejmij.append(walec(r_do, -1, glebokosc).cut(walec(r_od, -2, glebokosc + 1)))
    if z.rodzaj == d.GWINT:
        trzpien = gwinty.bryla(_gwint(z), z.dlugosc_trzpienia + 0.5, z.luz_promieniowy)
        dodaj.append(_w_fazie(trzpien, z, z.dlugosc_trzpienia))
    elif z.rodzaj == d.BAGNET:
        dol, r = -z.dlugosc_trzpienia, z.srednica_czopa / 2
        dodaj.append(walec(r, dol, 0.5))
        dodaj += [_wycinek(r - 1.5, r + z.wystep, dol, dol + 3.0, k - d.KAT_WYSTEPU / 2, k + d.KAT_WYSTEPU / 2)
                  for k in _katy_wystepow()]
    odejmij += _wkrety_w_kolnierzu(z)
    return dodaj, odejmij


def _katy_wystepow():
    return [360 * n / d.WYSTEPY for n in range(d.WYSTEPY)]


def _miejsca_wkretow(z):
    if z.rodzaj == d.BAGNET:
        return [na_kole(z.promien_blokady, KAT_BLOKADY)]
    return [na_kole(z.promien_wkretow, k) for k in z.katy_wkretow]


def _wkrety_w_kolnierzu(z):
    _, przelot, leb = d.WKRETY[z.wkret]
    gora = z.grubosc_kolnierza
    otwory = []
    for x, y in _miejsca_wkretow(z):
        otwory += [walec(przelot / 2, -1, gora + 1, x, y), walec(leb / 2 + 0.2, gora - d.ZAGLEBIENIE_LBA, gora + 30, x, y)]
    return otwory


# --- Strona obudowy ------------------------------------------------------

def strona_obudowy(z):
    """([wzmocnienia], [narzędzia do wycięcia]). Wzmocnienia leżą w środku obudowy, poza rurą obejmy."""
    d.sprawdzone(z)
    dol = -z.glebokosc_obudowy - 1
    if z.rodzaj == d.GWINT and z.montaz == d.NAKRETKA:
        return [], [walec(z.promien_otworu, dol, 1)]
    if z.rodzaj == d.GWINT:
        return _gniazdo_gwintowane(z)
    if z.rodzaj == d.BAGNET:
        return _gniazdo_bagnetu(z, dol)
    if z.rodzaj == d.OBEJMA:
        return [walec(z.srednica_rury / 2, -z.scianka, z.zazebienie)], [walec(z.kanal / 2, dol, z.zazebienie + 1)]
    return _gniazdo_wkretow(z, [walec(z.kanal / 2, dol, 1)])


def _gniazdo_gwintowane(z):
    glebokosc = z.zazebienie + z.luz_osiowy
    narzedzie = gwinty.bryla(_gwint(z), glebokosc + 1, z.luz_promieniowy, wewnetrzny=True)
    narzedzie = _w_fazie(narzedzie, z, glebokosc + 1)
    r, h = z.gwint[0] / 2 + z.luz_promieniowy / 2, z.gwint[2]
    wlot = Part.makeCone(r - h, r + 0.4, h + 0.4, App.Vector(0, 0, -h - 0.4 + 0.01))
    return [walec(z.gwint[0] / 2 + 4, -glebokosc, 0)], [narzedzie, wlot]


def _gniazdo_wkretow(z, odejmij):
    pilot = d.WKRETY[z.wkret][0]
    miejsca = _miejsca_wkretow(z)
    slupki = [walec(z.wkret / 2 + 2.6, -z.glebokosc_pilota - 1.5, 0, x, y) for x, y in miejsca]
    return slupki, odejmij + [walec(pilot / 2, -z.glebokosc_pilota, 1, x, y) for x, y in miejsca]


def _gniazdo_bagnetu(z, dol):
    r, luz, polka = z.srednica_czopa / 2, z.luz_promieniowy, z.polka
    r_wystepu, pol = r + z.wystep + luz, d.KAT_WYSTEPU / 2 + LUZ_KATA
    odejmij = [walec(r + luz, dol, 1)]
    for k in _katy_wystepow():
        # Wejście jest obrócone o KAT_OBROTU: antenę wkłada się obok i obraca zgodnie z zegarem.
        odejmij.append(_wycinek(r - 1, r_wystepu, dol, 1, k + d.KAT_OBROTU - pol, k + d.KAT_OBROTU + pol))
        odejmij.append(_wycinek(r - 1, r_wystepu, dol, -polka, k - pol, k + d.KAT_OBROTU + pol))
    slupki, odejmij = _gniazdo_wkretow(z, odejmij)
    return [walec(r_wystepu + 2.4, -z.glebokosc_obudowy, 0)] + slupki, odejmij


# --- Części luźne --------------------------------------------------------

def nakretka(z):
    """Nakrętka z podkładką, dokręcana od środka obudowy. Pasuje też zwykła nakrętka G z blachy."""
    wysokosc, srednica = z.nakretka_wysokosc, z.gwint[0]
    r = d.promien_szesciokata(srednica + 9)
    rogi = [App.Vector(*na_kole(r, 60 * n), 0) for n in range(6)]
    szesciokat = Part.Face(Part.makePolygon(rogi + rogi[:1])).extrude(App.Vector(0, 0, wysokosc))
    narzedzie = gwinty.bryla(_gwint(z), wysokosc + 2, z.luz_promieniowy, wewnetrzny=True)
    narzedzie.translate(App.Vector(0, 0, -1))
    return zloz([szesciokat, walec(r + 0.8, 0, 2)], [narzedzie])


def uszczelka(z):
    """Płaski pierścień z TPU albo kształt kupnego O-ringu; stoi na z = 0."""
    if z.uszczelka == d.ORING:
        r = z.przekroj / 2
        return Part.makeTorus((z.uszczelka_wewn + z.uszczelka_zewn) / 2, r, App.Vector(0, 0, r))
    return zloz([walec(z.uszczelka_zewn, 0, z.przekroj)], [walec(z.uszczelka_wewn, -1, z.przekroj + 1)])


def probka_pary(z):
    """(strona anteny, strona obudowy) w najmniejszym wykonaniu, do sprawdzenia pasowania."""
    krazek = walec(z.promien_kolnierza + 3, -z.scianka, 0)
    dodaj, odejmij = strona_obudowy(z)
    return zloz(*strona_anteny(z)), zloz([krazek] + dodaj, odejmij)


def przejsciowka(gorne, dolne):
    """Wymienny adapter: od góry gniazdo jednego złącza, od dołu strona anteny drugiego."""
    if gorne.rodzaj == d.GWINT and gorne.montaz == d.NAKRETKA:
        raise d.BladDefinicji(T("Górna strona adaptera musi mieć gwint w ściance: do nakrętki nie byłoby dostępu."))
    wysokosc = gorne.glebokosc_obudowy + 2
    r = max(gorne.promien_kolnierza, dolne.promien_kolnierza)
    if dolne.katy_wkretow:
        # Korpus zwęża się, żeby łby dolnych wkrętów i śrubokręt miały miejsce.
        r = min(r, dolne.promien_wkretow - d.WKRETY[dolne.wkret][2] / 2 - 1)
        if r < gorne.promien_kolnierza:
            raise d.BladDefinicji(T("Dolny rozstaw wkrętów musi wynosić co najmniej {0:.0f} mm, żeby zmieścić gniazdo.").format(d.najmniejszy_rozstaw(dolne, gorne.promien_kolnierza)))
    dodaj_g, odejmij_g = strona_obudowy(gorne)
    przesuniecie = App.Vector(0, 0, dolne.grubosc_kolnierza + wysokosc)
    for bryla in dodaj_g + odejmij_g:
        bryla.translate(przesuniecie)
    dodaj, odejmij = strona_anteny(dolne)
    korpus = walec(r, dolne.grubosc_kolnierza - 0.01, przesuniecie.z)
    przelot = walec(min(gorne.kanal, dolne.kanal) / 2, -dolne.dlugosc_trzpienia - 1, przesuniecie.z + 1)
    return zloz(dodaj + [korpus] + dodaj_g, odejmij + odejmij_g + [przelot])


# --- Wykonanie w gotowej obudowie ----------------------------------------

def zmierz_scianke(bryla, polozenie, z):
    """(najcieńsza, najgrubsza) ścianka pod kołnierzem w mm; 0 oznacza, że kołnierz wisi nad krawędzią."""
    grubosci = []
    for r in (z.promien_otworu + 0.5, z.promien_kolnierza - 0.5):
        for n in range(12):
            x, y = na_kole(r, 30 * n + 5)
            od, do = (polozenie.multVec(App.Vector(x, y, h)) for h in (0.05, -80))
            wspolne = bryla.common(Part.makeLine(od, do))
            odcinki = sorted((min((od - v.Point).Length for v in e.Vertexes), e.Length) for e in wspolne.Edges)
            # Liczy się pierwsza warstwa plastiku od zewnątrz, a nie przeciwległa ściana obudowy.
            grubosci.append(odcinki[0][1] if odcinki and odcinki[0][0] < 0.1 else 0.0)
    return min(grubosci), max(grubosci)


def osadz(bryla, polozenie, z):
    """Wykonuje stronę obudowy w dowolnej bryle. `polozenie`: z = 0 na ściance, +z na zewnątrz."""
    dodaj, odejmij = strona_obudowy(z)
    for czesc in dodaj + odejmij:
        czesc.Placement = polozenie.multiply(czesc.Placement)
    return zloz([bryla] + dodaj, odejmij)

