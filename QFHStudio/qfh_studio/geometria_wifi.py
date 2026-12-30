"""Bryły anten Wi-Fi: głowica z gniazdem SMA na wspólnej podstawie, docisk, dystans, listwa i podgląd metalu.

z = 0 to górna powierzchnia talerza podstawy. Zero elektryczne (kołnierz gniazda) leży wyżej o `wysokosc_glowicy`.
"""

from math import cos, radians, sin, sqrt, tan

import FreeCAD as App
import Part

from qfh_studio.jezyk import T
from . import wifi
from .geometria_krzywych import BLACHA
from .konstrukcje.bryly import bryla_gniazda
from .konstrukcje.zlacza import GNIAZDA
from .mechanika import KATY_OSLONY, M3_PRZELOT, Obrys
from .montaz.bryly import na_kole, walec, zloz
from .montaz.definicja import WKRETY

Z = App.Vector(0, 0, 1)
# Gniazdo SMA panelowe z kołnierzem na 4 otwory (rysunki Amphenol RF i Samtec): kołnierz 12,7 mm, grubość 1,65 mm.
KOLNIERZ, GRUBOSC_KOLNIERZA = 12.7, 1.65
KANAL_WTYKU = 5.0       # promień: wtyk SMA z nakrętką 8 mm ma 9,2 mm po narożach
R_TRZONU, R_WKRETOW = 13.0, 9.7
WKRET = 2.0
DOCISK = 2.5
SRUBY_BIQUADU = 18.0
NAD_KOLNIERZEM = 5.0    # izolator i styk gniazda; drut zaczyna się na czubku styku, a nie w jego środku
NAD_PODSTAWA = 22.0     # tyle przewodu wychodzi z tulei dipola, zanim wejdzie w podstawę
W_TULEI = 10.0


def wysokosc_glowicy(a):
    _, _, dol = wifi.gabaryty(a)
    return {wifi.BIQUAD: 0.0, wifi.DIPOL: NAD_PODSTAWA - dol}.get(a.topologia, 4.0 - dol)


def obrys(a):
    """Opis dla wspólnego modułu podstaw i osłon."""
    promien, gora, _ = wifi.gabaryty(a)
    if a.topologia == wifi.BIQUAD:
        # Osłona musi ominąć także nóżki dystansu.
        return Obrys(SRUBY_BIQUADU + 5, 0.0, promien + 4, gora + 2, KANAL_WTYKU, SRUBY_BIQUADU)
    if a.topologia == wifi.KOLINEARNA:
        promien = max(promien, a.mm(a.petla) + 5)     # listwa wystaje poza pętlę fazującą
    przylacze = {wifi.DIPOL: a.tuleja / 2 + 2.5}.get(a.topologia, R_TRZONU)
    return Obrys(przylacze, 0.0, max(promien, przylacze), wysokosc_glowicy(a) + gora + a.drut + 2,
                 a.kabel / 2 + 0.6 if a.topologia == wifi.DIPOL else KANAL_WTYKU,
                 glowica=_maszt(a) if a.topologia == wifi.DIPOL else _trzon(a), przewod=a.kabel)


# --- Monopol i kolinearna ------------------------------------------------

def _katy_przeciwwag(a):
    return [45 + 360 * n / a.przeciwwagi for n in range(a.przeciwwagi)]


def _trzon(a):
    """Słupek z gniazdem na kołnierz SMA; rowki przepuszczają przeciwwagi wkładane od góry."""
    h, pol = wysokosc_glowicy(a), KOLNIERZ / 2 + 0.15
    dodaj = [walec(R_TRZONU, -0.5, h)]
    odejmij = [walec(KANAL_WTYKU, -1, h + 1),
               Part.makeBox(2 * pol, 2 * pol, 3, App.Vector(-pol, -pol, h - GRUBOSC_KOLNIERZA))]
    pilot = WKRETY[WKRET][0]
    odejmij += [walec(pilot / 2, h - GRUBOSC_KOLNIERZA - 9, h + 1, *na_kole(R_WKRETOW, k)) for k in (0, 180)]
    spadek = tan(radians(a.kat_przeciwwag))
    luz, r_od, r_do = a.drut / 2 + 0.5, wifi.KOLNIERZ_SMA - 1.5, R_TRZONU + 1
    for kat in _katy_przeciwwag(a):
        spod = [(r_od, h - GRUBOSC_KOLNIERZA - luz), (r_do, h - GRUBOSC_KOLNIERZA - luz - (r_do - wifi.KOLNIERZ_SMA) * spadek)]
        punkty = [App.Vector(r, -luz, z) for r, z in spod + [(r_do, h + 1), (r_od, h + 1)]]
        rowek = Part.Face(Part.makePolygon(punkty + punkty[:1])).extrude(App.Vector(0, 2 * luz, 0))
        rowek.rotate(App.Vector(), Z, kat)
        odejmij.append(rowek)
    return dodaj, odejmij


def docisk(a):
    """Pokrywka trzymająca kołnierz gniazda; dla kolinearnej ma jeszcze gniazdo na listwę."""
    h = wysokosc_glowicy(a)
    dodaj = [walec(R_TRZONU, h, h + DOCISK)]
    odejmij = [walec(4.5, h - 1, h + 20)]
    odejmij += [walec(2.2, h - 1, h + 1.8, *na_kole(wifi.KOLNIERZ_SMA, k)) for k in _katy_przeciwwag(a)]
    odejmij += [walec(WKRETY[WKRET][1] / 2, h - 1, h + 20, *na_kole(R_WKRETOW, k)) for k in (0, 180)]
    if a.topologia == wifi.KOLINEARNA:
        dodaj.append(Part.makeBox(12, 3, 10, App.Vector(-6, -LISTWA - 3.1, h + DOCISK - 0.1)))
        # Ramka obejmuje listwę z trzech stron; przodem przechodzi drut.
        for x in (-8.1, 5.1):
            dodaj.append(Part.makeBox(3, LISTWA + 3.1, 10, App.Vector(x, -LISTWA - 3.1, h + DOCISK - 0.1)))
    return zloz(dodaj, odejmij)


LISTWA = 3.0            # grubość listwy podtrzymującej drut kolinearnej


def listwa(a):
    """Płaska listwa z rowkiem na drut i pętlę fazującą. Drukuje się na płasko."""
    h = wysokosc_glowicy(a)
    punkty = [App.Vector(*(a.skala * x for x in q)) + App.Vector(0, 0, h) for q in wifi.os_promiennika(a)]
    dol, gora = h + DOCISK, punkty[-1].z - 12
    wysieg, z1, z2 = punkty[2].x, punkty[1].z, punkty[3].z
    dodaj = [Part.makeBox(10, LISTWA, gora - dol, App.Vector(-5, -LISTWA, dol)),
             Part.makeBox(wysieg + 9, LISTWA, z2 - z1 + 10, App.Vector(-5, -LISTWA, z1 - 5))]
    rowek = a.drut / 2 + 0.15
    odejmij = [_rurka(p, q, rowek) for p, q in zip(punkty, punkty[1:])] + [Part.makeSphere(rowek, q) for q in punkty[1:-1]]
    # Przy wejściu listwa omija lutowany styk gniazda.
    odejmij.append(Part.makeCylinder(4.0, 5, App.Vector(0, 0, dol - 1)))
    return zloz(dodaj, odejmij)


def _rurka(p, q, r):
    return Part.makeCylinder(r, (q - p).Length, p, q - p)


# --- Dipol tulejowy ------------------------------------------------------

def _maszt(a):
    """Rurka z podłużną szczeliną: przewód z wtyczką wkłada się z boku, tuleja wchodzi od góry."""
    gora, r = NAD_PODSTAWA + W_TULEI, a.tuleja / 2 + 2.5
    szczelina = a.kabel + 0.5
    return [walec(r, -0.5, gora)], [walec(a.tuleja / 2 + 0.15, NAD_PODSTAWA, gora + 1), walec(a.kabel / 2 + 0.6, -1, gora + 1),
                                    Part.makeBox(r + 1, szczelina, gora + 2, App.Vector(0, -szczelina / 2, 0))]


# --- Biquad --------------------------------------------------------------

def _rog(a):
    """Odległość skrajnego narożnika pętli od osi."""
    return 2 * a.mm(a.bok) / sqrt(2)


def dystans(a):
    """Listwa na reflektorze z dwiema nóżkami; skrajne narożniki pętli wchodzą w nacięcia od góry."""
    rog, z = _rog(a), a.mm(a.odstep)
    dodaj = [Part.makeBox(2 * rog + 8, 8, 2.5, App.Vector(-rog - 4, -4, 0))]
    odejmij = [walec(6.8, -1, 4)] + [walec(M3_PRZELOT / 2, -1, 4, s * rog / 2, 0) for s in (1, -1)]
    dodaj.append(walec(10, 0, 2.5))
    pol = (a.drut + 0.3) / 2
    for strona in (1, -1):
        dodaj.append(Part.makeBox(9, 8, z + a.drut, App.Vector(strona * (rog - 0.5) - 4.5, -4, 0)))
        for kat in (45, -45):
            naciecie = Part.makeBox(30, 2 * pol, 20, App.Vector(-pol, -pol, z - a.drut / 2))
            naciecie.rotate(App.Vector(), Z, (180 if strona > 0 else 0) + kat)
            naciecie.translate(App.Vector(strona * rog, 0, 0))
            odejmij.append(naciecie)
    return zloz(dodaj, odejmij)


def otwory_reflektora(a, m):
    """[(średnica, x, y)] w blasze biquadu."""
    lista = [(6.6, 0.0, 0.0)] + [(M3_PRZELOT, s * _rog(a) / 2, 0.0) for s in (1, -1)]
    lista += [(M3_PRZELOT, *na_kole(SRUBY_BIQUADU, k)) for k in (22.5, 112.5, 202.5, 292.5)]
    if m.oslona:
        r = obrys(a).drut + m.oslona_luz + m.oslona_scianka + 5
        lista += [(M3_PRZELOT, *na_kole(r, k)) for k in KATY_OSLONY]
    return lista


def bok_reflektora(a, m):
    najmniejszy = 2 * (obrys(a).drut + m.oslona_luz + m.oslona_scianka + 10) if m.oslona else 2 * _rog(a) + 10
    return max(a.reflektor, najmniejszy)


def reflektor(a, m):
    bok = bok_reflektora(a, m)
    blacha = Part.makeBox(bok, bok, BLACHA, App.Vector(-bok / 2, -bok / 2, -BLACHA))
    return blacha.cut([walec(d / 2, -BLACHA - 1, 1, x, y) for d, x, y in otwory_reflektora(a, m)])


# --- Metal w podglądzie --------------------------------------------------

def _drut(punkty, r):
    """Łamana z okrągłego drutu; kule wypełniają narożniki."""
    punkty = [App.Vector(*(float(x) for x in q)) for q in punkty]
    return [_rurka(p, q, r) for p, q in zip(punkty, punkty[1:])] + [Part.makeSphere(r, q) for q in punkty[1:-1]]


def druty(a):
    h, r = wysokosc_glowicy(a), a.drut / 2
    def w_gore(punkty):
        return [(x * a.skala, y * a.skala, z * a.skala + h) for x, y, z in punkty]
    if a.topologia == wifi.BIQUAD:
        # Każda połowa jest zamkniętym rombem; odcinek przy osi to miejsce lutowania.
        return Part.makeCompound([s for petla in wifi.os_biquadu(a) for s in _drut(w_gore(petla), r)])
    os = w_gore(wifi.os_promiennika(a))
    if ma_gniazdo(a):
        os[0] = (0.0, 0.0, os[0][2] + NAD_KOLNIERZEM)
    bryly = _drut(os, r)
    if a.topologia == wifi.DIPOL:
        dol = h - a.mm(a.przeciwwaga)
        bryly.append(walec(a.tuleja / 2, dol, h).cut(walec(a.tuleja / 2 - 0.5, dol - 1, h - 0.5)))
        bryly.append(walec(a.kabel / 2, 0, h - 0.5))
        return Part.makeCompound(bryly)
    kat, dlugosc = radians(a.kat_przeciwwag), a.mm(a.przeciwwaga) - wifi.KOLNIERZ_SMA
    for az in (radians(k) for k in _katy_przeciwwag(a)):
        kierunek = App.Vector(cos(az), sin(az), 0)
        start = kierunek * wifi.KOLNIERZ_SMA + App.Vector(0, 0, h - GRUBOSC_KOLNIERZA)
        bryly += _drut([start, start + (kierunek * cos(kat) - Z * sin(kat)) * dlugosc], r)
    return Part.makeCompound(bryly)


def ma_gniazdo(a):
    """Dipol tulejowy jest zakończeniem kabla, więc gniazdo może mieć dopiero w puszce pod spodem."""
    return a.topologia != wifi.DIPOL


def klucz_gniazda(a):
    if a.topologia == wifi.BIQUAD:
        return "sma_n"
    return "rpsma4" if a.rp_sma else "sma4"


def gniazdo(a):
    """Gniazdo w głowicy albo w środku blachy, wtykiem w dół."""
    # Klocki gniazd leżą wzdłuż X, a płyta zaczyna się za kołnierzem; tu ta oś ma patrzeć w górę.
    bryla = bryla_gniazda(GNIAZDA[klucz_gniazda(a)], 0.0, plyta=BLACHA if a.topologia == wifi.BIQUAD else 0.0)
    bryla.rotate(App.Vector(), App.Vector(0, 1, 0), -90)
    bryla.translate(App.Vector(0, 0, -BLACHA if a.topologia == wifi.BIQUAD else wysokosc_glowicy(a)))
    return bryla


def szablon_svg(a, m):
    """Wiercenie reflektora biquadu w skali 1:1."""
    bok = bok_reflektora(a, m)
    kola = "".join(f'<circle cx="{x:.3f}" cy="{-y:.3f}" r="{d / 2:.3f}" fill="none" stroke="#c00" stroke-width="0.2"/>'
                   for d, x, y in otwory_reflektora(a, m))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{bok + 10:.2f}mm" height="{bok + 10:.2f}mm" '
            f'viewBox="{-bok / 2 - 5:.2f} {-bok / 2 - 5:.2f} {bok + 10:.2f} {bok + 10:.2f}">'
            f'<rect x="{-bok / 2:.3f}" y="{-bok / 2:.3f}" width="{bok:.3f}" height="{bok:.3f}" fill="none" stroke="#000" stroke-width="0.2"/>'
            f'{kola}<path d="M-10 {bok / 2 - 4:.1f}h20" stroke="#000" stroke-width="0.3"/>'
            f'<text x="0" y="{bok / 2 - 5:.1f}" font-size="3" text-anchor="middle">{T("20 mm: sprawdź linijką")}</text></svg>\n')
