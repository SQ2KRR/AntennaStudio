"""Bryły obudowy rurowej. Koniec rury i płyta głowicy mają ten sam obrys, uszczelkę i wkręty."""
from qfh_studio.jezyk import T

from math import cos, radians, sin

import FreeCAD as App
import Part

from . import rura as rr
from .montaz import definicja, gwinty
from .montaz.bryly import na_kole, strona_obudowy, walec, zloz

V = App.Vector
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)


def _pudlo(x1, x2, y1, y2, z1, z2):
    return Part.makeBox(x2 - x1, y2 - y1, z2 - z1, V(x1, y1, z1))


def _obrotowa(punkty):
    """Bryła obrotowa z zamkniętego obrysu [(promień, z)]."""
    return Part.Face(Part.makePolygon([V(r, 0, z) for r, z in punkty + punkty[:1]])).revolve(V(), Z, 360)


def obrys_konca(k, z_od, z_do):
    """Pełny krążek z czterema uszami na wkręty."""
    uszy = [walec(k.promien_ucha, z_od, z_do, *na_kole(k.promien_srub, kat)) for kat in rr.KATY_SRUB]
    return walec(k.promien_obreczy, z_od, z_do).fuse(uszy)


def pierscien(r_od, r_do, z_od, z_do):
    return walec(r_do, z_od, z_do).cut(walec(r_od, z_od - 1, z_do + 1))


# --- Rura ----------------------------------------------------------------

def rura(r):
    k, h = r.koniec, r.dlugosc
    dodaj = [walec(k.promien_zewn, 0, h)] + _konce(r) + _zebra(r)
    odejmij = [walec(k.promien_wewn, -1, h + 1)]
    d, o, gwint = _gniazdo_dlawika(r)
    dodaj += d
    odejmij += o
    if r.siodlo:
        d, o = _stopa_siodla(r)
        dodaj += d
        odejmij += o
    r_od, r_do, glebokosc = k.rowek
    for z_od, z_do in ((-1, glebokosc), (h - glebokosc, h + 1)):
        odejmij.append(pierscien(r_od, r_do, z_od, z_do))
    for kat in rr.KATY_SRUB:
        x, y = na_kole(k.promien_srub, kat)
        odejmij += [walec(k.pilot / 2, -1, k.glebokosc_pilota, x, y), walec(k.pilot / 2, h - k.glebokosc_pilota, h + 1, x, y)]
    calosc = zloz([zloz(dodaj, odejmij)] + _prowadnice(r))
    # Gwint na końcu, już po scaleniu ścian: scalona ściana ze zwojami jest poprawna, ale FreeCAD nie umie jej dalej ciąć.
    calosc = calosc.cut(gwint)
    if len(calosc.Solids) != 1 or not calosc.isValid():
        raise RuntimeError(T("Gwint dławika nie dał się wyciąć. Zmień lekko luz gwintu albo wysokość dławika."))
    return calosc.Solids[0]


def _konce(r):
    """Obręcz z uszami przechodzi w ściankę stożkiem 45°, więc górny koniec nie potrzebuje podpór."""
    k, prosty, caly = r.koniec, r.wysokosc_konca, r.koniec_uszu
    obwiednia = _obrotowa([(0, 0), (k.najszerszy + 1, 0), (k.najszerszy + 1, prosty - 1), (k.promien_zewn - 0.5, caly + 0.5), (0, caly + 0.5)])
    dolny = obrys_konca(k, 0, caly + 0.5).common(obwiednia)
    gorny = dolny.copy()
    gorny.rotate(V(), X, 180)
    gorny.translate(V(0, 0, r.dlugosc))
    return [dolny, gorny]


def _zebra(r):
    """Wąskie żebra usztywniają ściankę i dają chwyt. Z tyłu ustępują siodłu, z przodu dławikowi."""
    k, zebra = r.koniec, []
    for n in range(r.zebra):
        kat = 360 * (n + 0.5) / r.zebra
        if not -0.7 <= sin(radians(kat)) <= 0.9:
            continue
        zebro = _pudlo(k.promien_zewn - 1, k.promien_zewn + 1.8, -1.5, 1.5, 5, r.dlugosc - 5)
        zebro.rotate(V(), Z, kat)
        zebra.append(zebro)
    return zebra


def _prowadnice(r):
    """Dwie pary listew po bokach. Obie płyty sanek stoją w tym samym rowku plecami do siebie."""
    rowek = r.plyta_sanek + r.luz_sanek
    r_w = r.promien_wewn
    listwy = []
    for s in (1, -1):
        for t in (1, -1):
            x = sorted((s * (r_w - 4.0), s * (r_w + 0.6)))
            y = sorted((t * rowek, t * (rowek + 2.0)))
            listwa = _pudlo(*x, *y, 0, r.dlugosc).common(walec(r_w + 0.6, 0, r.dlugosc))
            listwy.append(listwa)
    return listwy


def _gniazdo_dlawika(r):
    """Pogrubienie z prawdziwym gwintem PG, po stronie przeciwnej do masztu. Sięga stołu, więc nie ma nawisu.

    Do wersji 7.2 dławik był pod siodłem i jego nakrętka trafiała w prosty maszt.
    """
    srednica, skok, _ = rr.DLAWIKI[r.dlawik]
    promien, z = srednica / 2 + 4.0, r.wysokosc_dlawika
    grubosc = r.lico - r.promien_wewn
    blok = _pudlo(-promien, promien, -r.lico, -r.promien_wewn + 6, 0, z)
    os = Part.makeCylinder(promien, r.lico - r.promien_wewn + 6, V(0, -r.lico, z), Y)
    gwint = gwinty.bryla(gwinty.Gwint(r.dlawik, srednica, skok), grubosc - 2, r.luz_gwintu, wewnetrzny=True)
    faza = Part.makeCone(srednica / 2 + 0.6, srednica / 2 - 0.9, 1.5, V(0, 0, -0.01))
    # Przy krągłej ściance otwór jest gładki, żeby zwoje nie kończyły się ostrzem na łuku.
    wylot = walec(srednica / 2 + r.luz_gwintu, grubosc - 2.4, grubosc + 6)
    for narzedzie in (gwint, faza, wylot):
        narzedzie.rotate(V(), X, -90)
        narzedzie.translate(V(0, -r.lico, z))
    for bryla in (blok, os, faza, wylot, gwint):
        bryla.rotate(V(), Z, 180)
    return [blok, os], [faza, wylot], gwint


def _stopa_siodla(r):
    pol, z = 23.0, r.wysokosc_siodla
    lico, gleb = r.lico, r.lico - r.promien_wewn - 1.0
    # Od dołu skos 45° zamiast nawisu.
    boki = [(-lico, z - pol), (-lico, z + pol), (-lico + gleb + 15, z + pol), (-lico + gleb + 15, z - pol - gleb - 15)]
    stopa = Part.Face(Part.makePolygon([V(-pol, y, h) for y, h in boki + boki[:1]])).extrude(V(2 * pol, 0, 0))
    piloty = [Part.makeCylinder(r.pilot / 2, r.koniec.glebokosc_pilota + 1, V(x, -lico - 1, z + dz), Y)
              for x in (-rr.WZOR_SIODLA, rr.WZOR_SIODLA) for dz in (-rr.WZOR_SIODLA, rr.WZOR_SIODLA)]
    return [stopa], piloty


def uszczelka(k, z=0.0):
    r_od, r_do, wysokosc = k.uszczelka
    return pierscien(r_od, r_do, z, z + wysokosc)


# --- Siodło masztu -------------------------------------------------------

def siodlo(r):
    """Podkładka z rowkiem V i tunelami na dwie opaski ślimakowe. Obrócona o 90° pasuje do poziomego ramienia."""
    pol, wzor, k = 25.0, rr.WZOR_SIODLA, r.koniec
    tyl, przod = -r.lico, -r.lico - 18.5
    dodaj = [_pudlo(-pol, pol, przod, tyl, -pol, pol)]
    v = [V(-10.5, przod - 0.5, -pol - 1), V(10.5, przod - 0.5, -pol - 1), V(0, przod + 10, -pol - 1)]
    odejmij = [Part.Face(Part.makePolygon(v + v[:1])).extrude(V(0, 0, 2 * pol + 2))]
    for z in (-7.5, 7.5):
        odejmij.append(_pudlo(-pol - 1, pol + 1, tyl - 6.1, tyl - 3.0, z - 6.5, z + 6.5))
    for x in (-wzor, wzor):
        for z in (-wzor, wzor):
            odejmij.append(Part.makeCylinder(k.przelot / 2, 20, V(x, tyl + 1, z), V(0, -1, 0)))
            odejmij.append(Part.makeCylinder(k.leb / 2, 20, V(x, tyl - k.pod_lbem, z), V(0, -1, 0)))
    bryla = zloz(dodaj, odejmij)
    bryla.translate(V(0, 0, r.wysokosc_siodla))
    return bryla


# --- Sanki ---------------------------------------------------------------

def _plyta_sanek(r, strona):
    """`strona`: 1 dla ESP (+y), -1 dla odbiornika.

    Okna przepuszczają przewody między stronami. Są otwarte aż do krawędzi, bo przewód anteny wychodzi
    z głowicy w osi rury, czyli dokładnie w płaszczyźnie obu płyt, i musi mieć gdzie skręcić.
    """
    pol, h = r.polowa_sanek, r.dlugosc - 0.6
    y = sorted((0.05 * strona, strona * r.plyta_sanek))
    plyta = _pudlo(-pol, pol, *y, 0.3, 0.3 + h)
    okna = [_pudlo(-14, 14, -5, 5, -1, r.dol_plytek - 6)]
    gora = r.dol_plytek + rr.ESP.dlugosc + 8
    okna.append(_pudlo(-14, 14, -5, 5, gora, r.dlugosc + 1))
    # Pary szczelin na opaskę 2,5 mm: na dole kabel z dławika, na górze przewód anteny.
    for z in (r.dol_plytek - 12, r.dlugosc - 12):
        okna += [_pudlo(x, x + 1.8, -5, 5, z - 1.7, z + 1.7) for x in (17.0, 22.0)]
    return plyta, okna


def sanki_esp(r):
    """Płytka leży na dwóch listwach między rzędami goldpinów; w rogach trzymają ją noski 0,5 mm i ograniczniki boczne."""
    e, t = rr.ESP, r.plyta_sanek
    plyta, okna = _plyta_sanek(r, 1)
    z0 = r.dol_plytek + e.wtyk_ipex

    def klocek(px, py, ph):
        """Prostopadłościan w układzie płytki: x od gniazda USB, y od boku GND, h od płyty sanek."""
        return _pudlo(e.szerokosc / 2 - py[1], e.szerokosc / 2 - py[0], t - 0.5 + ph[0], t + ph[1], z0 + e.dlugosc - px[1], z0 + e.dlugosc - px[0])
    dodaj = [plyta]
    for y in ((4.0, 6.4), (e.szerokosc - 6.4, e.szerokosc - 4.0)):
        dodaj.append(klocek((5, e.dlugosc - 4), y, (0, e.pod_plytka)))
    for x in (7.0, e.dlugosc - 9.0):
        dodaj.append(klocek((x, x + 2.0), (4.0, e.szerokosc - 4.0), (0, e.pod_plytka - 3)))
    luz = e.luz_zatrzasku
    laminat = e.pod_plytka + e.laminat + 0.2
    boki = (((-2.5, 3.2), (-2.5, -luz)), ((e.szerokosc - 3.2, e.szerokosc + 2.5), (e.szerokosc + luz, e.szerokosc + 2.5)))
    konce = (((-3.7, -luz), (-0.3, 0.5), (-luz, 3.2)),
             ((e.dlugosc + luz, e.dlugosc + 2.6), (e.dlugosc - 0.5, e.dlugosc + 0.3), (e.dlugosc - 3.2, e.dlugosc + luz)))
    for slupek, nosek, bok in konce:
        for y, ogranicznik in boki:
            dodaj.append(klocek(slupek, y, (0, laminat + 1.6)))
            dodaj.append(_nosek(klocek(nosek, y, (laminat + 0.5, laminat + 1.6)), slupek[0] < 0, z0, e))
            # Bez niego płytka przesuwa się na boki, aż zsunie się z listew i schowa przed noskiem.
            dodaj.append(klocek(bok, ogranicznik, (0, laminat)))
    return zloz(dodaj, okna)


def _nosek(bryla, od_usb, z0, e):
    """Skos u góry prowadzi płytkę przy wciskaniu."""
    y = bryla.BoundBox.YMax
    krawedz = z0 + e.dlugosc - 0.5 if od_usb else z0 + 0.5
    w_glab = 1 if od_usb else -1
    klin = [V(-40, y + 0.01, krawedz - 0.01 * w_glab), V(-40, y + 0.01, krawedz + 0.8 * w_glab), V(-40, y - 0.8, krawedz - 0.01 * w_glab)]
    return bryla.cut(Part.Face(Part.makePolygon(klin + klin[:1])).extrude(V(80, 0, 0)))


def _x_gnss(y):
    return rr.GNSS.szerokosc / 2 - y


def sanki_gnss(r):
    """Dwa słupki pod wkręty 2 x 10 i podparcie przy gnieździe SMA."""
    g, t = rr.GNSS, r.plyta_sanek
    plyta, okna = _plyta_sanek(r, -1)
    dodaj, z0, spod = [plyta], r.dol_plytek, -t - g.pod_plytka
    brzeg = (g.szerokosc - g.rozstaw) / 2
    for y in (brzeg, g.szerokosc - brzeg):
        miejsce = V(_x_gnss(y), spod, z0 + g.otwor_od_krawedzi)
        dodaj.append(Part.makeCylinder(3.0, g.pod_plytka + 0.5, miejsce, Y))
        okna.append(Part.makeCylinder(r.otwor_wkreta / 2, 30, miejsce - Y, Y))
    dodaj.append(_pudlo(_x_gnss(8.5), _x_gnss(1.5), spod, -t + 0.5, z0 + 25.5, z0 + 29.5))
    return zloz(dodaj, okna)


# --- Podgląd elektroniki -------------------------------------------------

def elektronika(r):
    """Uproszczone płytki z przewodami i wtykiem; tylko podgląd i sprawdzanie kolizji."""
    e, g, t = rr.ESP, rr.GNSS, r.plyta_sanek
    z0 = r.dol_plytek + e.wtyk_ipex
    spod = t + e.pod_plytka
    pol = e.szerokosc / 2
    bryly = [_pudlo(-pol, pol, spod, spod + e.laminat, z0, z0 + e.dlugosc),
             _pudlo(-9, 9, spod + e.laminat, spod + e.laminat + e.nad_laminatem, z0 + 0.5, z0 + 19.7),
             _pudlo(-3.75, 3.75, spod + e.laminat, spod + e.laminat + 2.7, z0 + e.dlugosc - 5, z0 + e.dlugosc + e.usb),
             _pudlo(pol - e.os_ipex - 1.5, pol - e.os_ipex + 1.5, spod + e.laminat, spod + 5.0, z0 - e.wtyk_ipex, z0 + 3.5)]
    # Dwa rzędy goldpinów, a pod nimi miejsce na przylutowane przewody.
    bryly += [_pudlo(*sorted((s * (pol - 0.1), s * (pol - 2.7))), t + 0.6, spod, z0 + 1, z0 + e.dlugosc - 1) for s in (1, -1)]
    dol = -t - g.pod_plytka
    z1, x = r.dol_plytek, _x_gnss(g.os_sma)
    bryly += [_pudlo(-g.szerokosc / 2, g.szerokosc / 2, dol - g.laminat, dol, z1, z1 + g.dlugosc),
              _pudlo(_x_gnss(17.4), _x_gnss(1.9), dol - g.laminat - 2.4, dol - g.laminat, z1 + 10.9, z1 + 22.6),
              _pudlo(_x_gnss(16.9), _x_gnss(3.6), dol - g.wysokosc_przewodow, dol - g.laminat - 0.01, z1 - 2, z1 + 4.6),
              Part.makeCylinder(3.175, 10, V(x, dol - g.os_sma_nad_spodem, z1 + g.dlugosc), Z),
              Part.makeCylinder(4.65, g.wtyk, V(x, dol - g.os_sma_nad_spodem, z1 + g.dlugosc + g.nakretka_od), Z)]
    return Part.makeCompound(bryly)


# --- Próbka i głowica ze złączem Studio ----------------------------------

def probka(r):
    """Krótki kawałek końca rury z jednym uchem, gwintem dławika i rowkiem; drukuje się w kilkanaście minut."""
    k = r.koniec
    x, y = na_kole(k.promien_srub, 45)
    srednica, skok, _ = rr.DLAWIKI[r.dlawik]
    promien, grubosc = srednica / 2 + 4.0, r.lico - r.promien_wewn
    r_od, r_do, glebokosc = k.rowek
    h = k.glebokosc_pilota + 1.2
    luk = obrys_konca(k, 0, h).cut([walec(k.promien_wewn, -1, h + 1), pierscien(r_od, r_do, h - glebokosc, h + 1),
                                    walec(k.pilot / 2, h - k.glebokosc_pilota, h + 1, x, y)])
    luk = luk.common(_pudlo(12, 60, 12, 60, -1, h + 1))
    gwint = gwinty.bryla(gwinty.Gwint(r.dlawik, srednica, skok), grubosc + 1, r.luz_gwintu, wewnetrzny=True)
    gniazdo = walec(promien, 0, grubosc).cut(gwint)
    gniazdo.translate(V(k.promien_obreczy + promien + 14, 20, 0))
    return Part.makeCompound([luk.removeSplitter().Solids[0], gniazdo.Solids[0]])


def glowica_uniwersalna(k, z=None):
    """Płyta z gniazdem Złącza Studio: na ten sam koniec rury wejdzie każda antena z tym złączem. Styk z rurą w z = 0."""
    z = z or definicja.Zlacze(montaz=definicja.WKRECANY)
    dodaj, odejmij = strona_obudowy(z)
    # Gniazdo stoi nad płytą, bo pod nią zaczynają się sanki.
    styk = max(k.plyta, -min(bryla.BoundBox.ZMin for bryla in dodaj))
    for bryla in dodaj + odejmij:
        bryla.translate(V(0, 0, styk))
    return zloz([obrys_konca(k, 0, k.plyta)] + dodaj, odejmij + wkrety_plyty(k, 0))


def wkrety_plyty(k, z):
    """Otwory na cztery wkręty M3 x 10 z zagłębieniem na łeb; `z` to spód płyty."""
    otwory = []
    for kat in rr.KATY_SRUB:
        x, y = na_kole(k.promien_srub, kat)
        otwory += [walec(k.przelot / 2, z - 1, z + k.plyta + 1, x, y), walec(k.leb / 2, z + k.pod_lbem, z + k.plyta + 60, x, y)]
    return otwory


def glowica_pod_antene(k, z, promien, r_kanalu):
    """([dodaj], [odejmij]) płyty na koniec rury pod talerzem anteny o danym promieniu; `z` to spód talerza."""
    skos = max(k.promien_obreczy - promien, 0.0)
    gora_plyty = z - skos
    dol = gora_plyty - k.plyta
    dodaj = [obrys_konca(k, dol, gora_plyty)]
    odejmij = [walec(r_kanalu, dol - 1, z + 1)] + wkrety_plyty(k, dol)
    if skos > 0.01:
        dodaj.append(Part.makeCone(k.promien_obreczy, promien, skos, V(0, 0, gora_plyty)))
    if skos > 6:
        wneka, sciecia = _wneka(k, dol, z, promien, r_kanalu)
        odejmij += [wneka] + sciecia
    return dodaj, odejmij


def _wneka(k, dol, z, promien, r_kanalu):
    """Pusty stożek oszczędza plastik; w osi zostaje rurka na przewód, a dwa otwory wypuszczają skropliny na zewnątrz."""
    # Na pierścieniu przy ściance stoją sanki, stąd 3 mm oparcia.
    r_dol, wysokosc = k.promien_wewn - 3.0, z - 3.0 - dol
    r_gora = max(r_dol - wysokosc, r_kanalu + 6)
    wneka = Part.makeCone(r_dol, r_gora, r_dol - r_gora, V(0, 0, dol)) if r_dol - r_gora >= wysokosc - 1e-6 else _obrotowa(
        [(0, dol), (r_dol, dol), (r_gora, dol + r_dol - r_gora), (r_gora, dol + wysokosc), (0, dol + wysokosc)])
    wneka = wneka.cut(walec(r_kanalu + 3.0, dol - 1, z))
    odplywy = [Part.makeCylinder(1.25, 60, V(cos(radians(a)) * (r_gora - 2), sin(radians(a)) * (r_gora - 2), z - 4.4),
                                 V(cos(radians(a)), sin(radians(a)), 0)) for a in (0, 180)]
    return wneka, odplywy


def spod_glowicy(k, z, promien):
    return z - max(k.promien_obreczy - promien, 0.0) - k.plyta
