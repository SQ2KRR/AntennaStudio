"""Bryły helisy i spirali: krzyżak, stopa, tarcza, słupek, reflektor i podgląd drutu.

z = 0 to górna powierzchnia reflektora, tak samo jak masa w symulacji.
"""
from qfh_studio.jezyk import T

from math import atan2, ceil, cos, degrees, pi, radians, sin

import FreeCAD as App
import Part
from .odbicie import odbij_x

from . import krzywe, obliczenia as obl
from .mechanika import KATY_REFLEKTORA, M3_PRZELOT, M3_WKRET, Obrys

Z = App.Vector(0, 0, 1)
BLACHA = 1.0            # grubość reflektora w podglądzie
KATY_PLYT = (45, 135)   # początki ramion są pod 0°, 90°, ... więc krzyżak musi je ominąć
SRUBY_SPIRALI = 16.0    # promień śrub podstawy pod reflektorem spirali
KATY_SRUB = KATY_REFLEKTORA
ZA_DRUTEM = 2.5         # tyle płyty zostaje na zewnątrz drutu, żeby wycięcie go trzymało


def _kolowy(r, z_od, z_do, x=0.0, y=0.0):
    return Part.makeCylinder(r, z_do - z_od, App.Vector(x, y, z_od))


def _na_kole(r, stopnie):
    return r * cos(radians(stopnie)), r * sin(radians(stopnie))


def _uprosc(bryla):
    prostsza = bryla.copy().removeSplitter()
    bryla = prostsza if prostsza.isValid() else bryla
    if not bryla.isValid() or len(bryla.Solids) != 1:
        raise RuntimeError(T("OpenCASCADE nie skleił tej części. Zmień lekko jej wymiary."))
    return bryla.Solids[0]


def _skretnosc(p, bryla):
    return bryla if p.prawoskretna else odbij_x(bryla)


def _wieloboczna(punkty, grubosc, stopnie):
    """Płyta z obrysu (promień ze znakiem, z), stojąca w płaszczyźnie osi pod danym kątem."""
    obrys = Part.Face(Part.makePolygon([App.Vector(r, -grubosc / 2, z) for r, z in punkty + punkty[:1]]))
    plyta = obrys.extrude(App.Vector(0, grubosc, 0))
    plyta.rotate(App.Vector(), Z, stopnie)
    return plyta


# --- Helisa --------------------------------------------------------------

def _wymiarowana(p):
    return (krzywe.helisa if p.topologia == obl.HELISA else krzywe.spirala)(p).razy(p.pasma[0].skala)


def _grubosc_plyty(p):
    return max(p.scianka, 2.0)


def grubosc_stopy(p):
    """Stopa musi zmieścić się pod pierwszym zwojem."""
    return obl.przytnij(_wymiarowana(p).trzpien - p.drut / 2 - 0.3, 0.8, 3.0)


def _promien_na(h, z):
    udzial = obl.przytnij((z - h.trzpien) / (h.skok * h.zwoje), 0, 1)
    return h.r_dol + (h.r_gora - h.r_dol) * udzial


def przeciecia(h, stopnie):
    """Wysokości, na których druty przechodzą przez półpłaszczyznę pod danym kątem."""
    wysokosci = []
    for kat in h.katy:
        t = ((radians(stopnie) - kat) / (2 * pi)) % 1
        while t <= h.zwoje + 1e-9:
            wysokosci.append(h.trzpien + h.skok * t)
            t += 1
    return sorted(wysokosci)


def plyta_krzyzaka(p, numer):
    """Jedna z dwóch płaskich płyt; nacięcia do połowy wysokości wchodzą jedno w drugie."""
    h, g = _wymiarowana(p), _grubosc_plyty(p)
    dol, gora = grubosc_stopy(p), h.wysokosc + p.drut + 3
    brzeg = p.drut / 2 + ZA_DRUTEM
    prawy = [(h.r_dol + brzeg, dol), (h.r_dol + brzeg, h.trzpien), (h.r_gora + brzeg, h.wysokosc), (h.r_gora + brzeg, gora)]
    plyta = _wieloboczna(prawy + [(-r, z) for r, z in reversed(prawy)], g, 0)
    odejmij = [_naciecie(g, dol, gora, numer)] + _okna_plyty(p, h, dol, gora, g)
    # Drut przechodzi przez płytę ukosem, więc wycięcie jest odrobinę wyższe od niego.
    wysokosc = p.drut + p.luz_drutu + g * h.skok / (2 * pi * min(h.r_dol, h.r_gora))
    for strona, stopnie in ((1, KATY_PLYT[numer]), (-1, KATY_PLYT[numer] + 180)):
        for z in przeciecia(h, stopnie):
            r = _promien_na(h, z) - p.drut / 2 - 0.1
            pudelko = Part.makeBox(brzeg + p.drut + 5, g + 2, wysokosc, App.Vector(r, -g / 2 - 1, z - wysokosc / 2))
            if strona < 0:
                pudelko.rotate(App.Vector(), Z, 180)
            odejmij.append(pudelko)
    bryla = _uprosc(plyta.cut(odejmij))
    bryla.rotate(App.Vector(), Z, KATY_PLYT[numer])
    return _skretnosc(p, bryla)


def _naciecie(g, dol, gora, numer):
    srodek, szerokosc = (dol + gora) / 2, g + 0.3
    od, do = (srodek, gora + 1) if numer == 0 else (dol - 1, srodek)
    return Part.makeBox(szerokosc, g + 2, do - od, App.Vector(-szerokosc / 2, -g / 2 - 1, od))


def _okna_plyty(p, h, dol, gora, g):
    """Otwory zmniejszające ilość plastiku; zostaje kręgosłup, brzeg i poprzeczki."""
    od_osi, brzeg = g + 5, 5 + p.drut
    # Dolny pas trzyma się gniazda stopy.
    poczatek, koniec = dol + 14, gora - 6
    ile = max(1, ceil((koniec - poczatek) / 45))
    wysokosc = (koniec - poczatek) / ile - 6
    okna = []
    for n in range(ile):
        z = poczatek + n * (koniec - poczatek) / ile + 3
        r = min(_promien_na(h, z), _promien_na(h, z + wysokosc)) - brzeg
        if r - od_osi > 5 and wysokosc > 8:
            for lewy in (od_osi, -r):
                okna.append(Part.makeBox(r - od_osi, g + 2, wysokosc, App.Vector(lewy, -g / 2 - 1, z)))
    return okna


def _promien_srub(h):
    return max(0.6 * h.r_dol, 9.0)


def stopa(p):
    """Płytka na reflektorze: krzyżowe gniazdo na płyty, otwory na druty i cztery śruby M3."""
    h, g, t = _wymiarowana(p), _grubosc_plyty(p), grubosc_stopy(p)
    # Ścianki gniazda kończą się przed drutem pierwszego zwoju.
    zasieg = h.r_dol - p.drut - 2
    krazek = _kolowy(h.r_dol + p.drut + 5, 0, t)
    dodaj, odejmij = [], []
    for stopnie in KATY_PLYT:
        for lista, szerokosc, z_od, z_do, dlugosc in ((dodaj, g + 5, 0.1, t + 10, zasieg),
                                                       (odejmij, g + 0.3, t, t + 11, zasieg + 1)):
            belka = Part.makeBox(2 * dlugosc, szerokosc, z_do - z_od, App.Vector(-dlugosc, -szerokosc / 2, z_od))
            belka.rotate(App.Vector(), Z, stopnie)
            lista.append(belka)
    for kat in h.katy:
        odejmij.append(_kolowy(p.drut / 2 + 0.8, -1, t + 1, *_na_kole(h.r_dol, degrees(kat))))
    for stopnie in KATY_SRUB:
        odejmij.append(_kolowy(M3_PRZELOT / 2, -1, t + 12, *_na_kole(_promien_srub(h), stopnie)))
    return _skretnosc(p, _uprosc(krazek.fuse(dodaj).cut(odejmij)))


# --- Spirala -------------------------------------------------------------

def _glebokosc_rowka(p):
    return p.drut + 0.2


def _grubosc_tarczy(p):
    return _glebokosc_rowka(p) + 1.2


def _spod_tarczy(p, s):
    """Oś drutu ma leżeć dokładnie na wysokości z symulacji."""
    return s.odstep - (_grubosc_tarczy(p) - _glebokosc_rowka(p) + p.drut / 2)


def _promien_slupkow(p, s):
    return s.r_zewn + p.drut + 6


def tarcza(p):
    """Krążek z rowkami na druty, otworami zasilania przy osi i czterema uszami na słupki."""
    s, t = _wymiarowana(p), _grubosc_tarczy(p)
    z = _spod_tarczy(p, s) if s.odstep else 0.0
    uszy = [_na_kole(_promien_slupkow(p, s), stopnie) for stopnie in (45, 135, 225, 315)]
    otwory = [(M3_PRZELOT / 2, x, y) for x, y in uszy]
    otwory += [((p.drut + p.luz_drutu) / 2, *_na_kole(s.r_wewn, degrees(kat))) for kat in s.katy]
    obrys = _kolo(s.r_zewn + p.drut + 4, 0, 0).fuse([_kolo(5.5, x, y) for x, y in uszy]).removeSplitter()
    obrys = obrys.cut([_kolo(r, x, y) for r, x, y in otwory])
    # Rowki wycinamy na płasko i dopiero wyciągamy w górę: to kilka razy szybsze niż cięcie brył.
    gora = obrys
    for kat in s.katy:
        gora = gora.cut(_rowek(p, s, kat))
    dno = t - _glebokosc_rowka(p)
    krazek = obrys.extrude(App.Vector(0, 0, dno)).fuse(_przesun(gora, dno).extrude(App.Vector(0, 0, _glebokosc_rowka(p))))
    return _skretnosc(p, _uprosc(_przesun(krazek, z)))


def _kolo(r, x, y):
    return Part.Face(Part.Wire(Part.makeCircle(r, App.Vector(x, y, 0))))


def _przesun(ksztalt, z):
    kopia = ksztalt.copy()
    kopia.translate(App.Vector(0, 0, z))
    return kopia


def _rowek(p, s, kat):
    """Obrys rowka o stałej szerokości mierzonej prostopadle do krzywej, a nie po promieniu."""
    pol = (p.drut + p.luz_drutu) / 2 + 0.05
    boki = ([], [])
    ile = max(24, round(24 * s.zwoje))
    for n in range(ile + 1):
        k = 2 * pi * s.zwoje * n / ile
        r, dr = s.promien(k), (s.promien(k + 1e-5) - s.promien(k - 1e-5)) / 2e-5
        styczna = atan2(r, dr) + kat + k
        x, y = r * cos(kat + k), r * sin(kat + k)
        for bok, znak in zip(boki, (1, -1)):
            bok.append(App.Vector(x - znak * pol * sin(styczna), y + znak * pol * cos(styczna), 0))
    krawedzie = []
    for bok in boki:
        krzywa = Part.BSplineCurve()
        krzywa.interpolate(bok)
        krawedzie.append(krzywa.toShape())
    konce = [Part.makeLine(boki[0][i], boki[1][i]) for i in (0, -1)]
    obrys = Part.Wire(Part.__sortEdges__([krawedzie[0], konce[1], krawedzie[1], konce[0]]))
    return Part.Face(obrys)


def slupek(p):
    """Tuleja między reflektorem a tarczą; potrzebne są cztery takie same."""
    s = _wymiarowana(p)
    dlugosc = _spod_tarczy(p, s)
    return _uprosc(_kolowy(4.5, 0, dlugosc).cut(_kolowy(M3_WKRET / 2, -1, dlugosc + 1)))


# --- Wspólne -------------------------------------------------------------

def promien_reflektora(p):
    """0,75 najdłuższej fali na średnicy; to praktyka, bo model liczy masę nieskończoną."""
    return 0.375 * obl.dlugosc_fali(p.pasma[0].dol)


def _otwory_reflektora(p):
    """[(średnica, x, y)] do wywiercenia w blasze."""
    s = _wymiarowana(p)
    if p.topologia == obl.HELISA:
        druty = [(p.drut + 3.0, *_na_kole(s.r_dol, degrees(k))) for k in s.katy]
        return druty + [(M3_PRZELOT, *_na_kole(_promien_srub(s), k)) for k in KATY_SRUB]
    slupki = [(M3_PRZELOT, *_na_kole(_promien_slupkow(p, s), k)) for k in (45, 135, 225, 315)]
    kabel = [(p.kabel * s.ramiona / 2 + 1.0, 0.0, 0.0)]
    return kabel + slupki + [(M3_PRZELOT, *_na_kole(SRUBY_SPIRALI, k)) for k in KATY_SRUB]


def reflektor(p):
    """Podgląd blachy. Nie jest częścią do druku."""
    blacha = _kolowy(promien_reflektora(p), -BLACHA, 0)
    return _skretnosc(p, blacha.cut([_kolowy(d / 2, -BLACHA - 1, 1, x, y) for d, x, y in _otwory_reflektora(p)]))


def ma_reflektor(p):
    return p.topologia == obl.HELISA or p.krzywa.reflektor


def druty(p):
    """Podgląd przewodników; służy tylko do oglądania i kontroli kolizji."""
    krzywa, r = _wymiarowana(p), p.drut / 2
    czesci = []
    for kat in krzywa.katy:
        if p.topologia == obl.HELISA:
            punkty = krzywa.punkty(kat, max(16, round(24 * krzywa.zwoje)))
        else:
            punkty = krzywa.punkty(kat, 2) + [0, 0, krzywa.odstep or _wysokosc_osi_bez_reflektora(p)]
        wektory = [App.Vector(*(float(x) for x in q)) for q in punkty]
        linia = Part.BSplineCurve()
        linia.interpolate(wektory)
        styczna = linia.tangent(linia.FirstParameter)[0]
        profil = Part.Wire(Part.makeCircle(r, wektory[0], styczna))
        czesci.append(Part.Wire(linia.toShape()).makePipeShell([profil], True, False))
        dol = wektory[0].z - (krzywa.trzpien if p.topologia == obl.HELISA else 4.0)
        czesci.append(_kolowy(r, dol, wektory[0].z, wektory[0].x, wektory[0].y))
    return _skretnosc(p, Part.makeCompound(czesci))


def _wysokosc_osi_bez_reflektora(p):
    return _grubosc_tarczy(p) - _glebokosc_rowka(p) + p.drut / 2


def obrys(p):
    """Dla podstawy pod reflektorem: cztery śruby zamiast gniazda i miejsce na kable."""
    s = _wymiarowana(p)
    if p.topologia == obl.HELISA:
        zasilanie = tuple(_na_kole(s.r_dol, degrees(k)) for k in s.katy)
        return Obrys(_promien_srub(s) + 5, 0.0, max(s.r_dol, s.r_gora) + p.drut / 2 + ZA_DRUTEM, s.wysokosc + p.drut + 3, p.kabel / 2 * max(1, s.ramiona) + 0.5,
                     _promien_srub(s), zasilanie, p.kabel / 2 + 0.5, not p.prawoskretna)
    return Obrys(SRUBY_SPIRALI + 5, 0.0, _promien_slupkow(p, s) + 5.5, s.odstep + p.drut, p.kabel * s.ramiona / 4 + 0.5, SRUBY_SPIRALI,
                 lustro=not p.prawoskretna)


# --- Szablon 1:1 ---------------------------------------------------------

def szablon_svg(p):
    """Rysunek w skali 1:1 w milimetrach: osie drutów albo otwory w reflektorze."""
    s = _wymiarowana(p)
    promien = max(s.r_zewn + 14 if p.topologia == obl.SPIRALA else s.r_dol + 12, 20)
    znak = 1 if p.prawoskretna else -1
    linie = []
    if p.topologia == obl.SPIRALA:
        for kat in s.katy:
            punkty = " ".join(f"{znak * x:.3f},{-y:.3f}" for x, y, _ in s.punkty(kat, 3))
            linie.append(f'<polyline points="{punkty}" fill="none" stroke="#000" stroke-width="{p.drut:.3f}" stroke-opacity="0.35"/>')
    otwory = _otwory_reflektora(p) if ma_reflektor(p) else []
    for d, x, y in otwory:
        linie.append(f'<circle cx="{znak * x:.3f}" cy="{-y:.3f}" r="{d / 2:.3f}" fill="none" stroke="#c00" stroke-width="0.2"/>')
    # Odcinek kontrolny: drukarki lubią po cichu skalować stronę.
    linie.append(f'<path d="M-10 {promien - 3:.1f}h20" stroke="#000" stroke-width="0.3"/>'
                 f'<text x="0" y="{promien - 4:.1f}" font-size="3" text-anchor="middle">{T("20 mm: sprawdź linijką")}</text>')
    bok = 2 * promien
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{bok:.2f}mm" height="{bok:.2f}mm" '
            f'viewBox="{-promien:.2f} {-promien:.2f} {bok:.2f} {bok:.2f}">{"".join(linie)}</svg>\n')
