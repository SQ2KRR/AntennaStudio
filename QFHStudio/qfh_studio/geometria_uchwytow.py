"""Bryły uchwytów SMA i kanałów na przewód."""
from qfh_studio.jezyk import T

from math import cos, radians, sin

import FreeCAD as App
import Part

from . import uchwyty as uch
from .montaz.bryly import zloz

V = App.Vector
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
WYLOT = 9.5             # tyle gwintu wystaje w podglądzie złącza
PALEC = 2.0             # policzki prowadzące płytkę


def _prostopadloscian(x1, x2, y1, y2, z1, z2):
    return Part.makeBox(x2 - x1, y2 - y1, z2 - z1, V(x1, y1, z1))


def _walec(r, start, os, dlugosc):
    return Part.makeCylinder(r, dlugosc, start, os)


# --- Głowica w układzie, w którym złącze leży poziomo --------------------

class _Miejsca:
    """Położenia wspólne dla głowicy, pokrywy, zawleczki i podglądu. y = 0 to najdalszy tył głowicy."""

    def __init__(self, u):
        self.za_kolnierzem = u.plytka_dlugosc + u.luz + PALEC if u.na_plytce else u.scianka
        if u.konstrukcja not in uch.KIESZENIOWE:
            self.za_kolnierzem = max(12.0, 0.6 * (u.podwyzszenie + u.h)) if u.zebra else 0.0
        self.przod = self.za_kolnierzem + (u.g if u.konstrukcja in uch.KIESZENIOWE else 0) + u.scianka
        self.kieszen = self.za_kolnierzem, self.za_kolnierzem + u.g
        self.srodek_kieszeni = sum(self.kieszen) / 2
        self.gora_kolnierza = u.podwyzszenie + u.h
        zapas = uch.ZAWLECZKA + 2 * uch.LUZ_ZAWLECZKI + 2.0 if u.zawleczka else 0.0
        self.gora = {uch.OD_GORY: self.gora_kolnierza + zapas, uch.Z_BOKU: self.gora_kolnierza + u.scianka,
                     uch.DZIELONY: self.gora_kolnierza}.get(u.konstrukcja, 0.0)
        self.bok = u.w / 2 + u.scianka
        self.prawy = u.w / 2 + zapas if u.konstrukcja == uch.Z_BOKU else self.bok
        # Zawleczka omija płytkę za kołnierzem. Otwór styczny do jej wycięcia dawałby siatkę nie do druku.
        self.y_kolka = max(self.srodek_kieszeni, self.kieszen[0] + u.luz + uch.ZAWLECZKA / 2 + 0.5)
        self.kolek = uch.ZAWLECZKA / 2 + uch.LUZ_ZAWLECZKI      # od krawędzi kołnierza do osi zawleczki
        self.slupek = u.pilot / 2 + u.wokol_pilota
        self.x_slupka = self.bok + self.slupek - 0.5


def _kieszen(u, m):
    """([dodaj], [odejmij]) gniazda na kołnierz."""
    y1, y2 = m.kieszen
    tyl = 0.0 if not u.na_plytce else y1
    dodaj = [_prostopadloscian(-m.bok, m.prawy, tyl, m.przod, 0, m.gora)]
    daleko, dno, r = 60.0, u.podwyzszenie, u.promien_przodu
    tylny = min(u.w / 2 - uch.WARGA, max(u.gwint, u.kabel + 1) / 2)
    if u.konstrukcja == uch.Z_BOKU:
        odejmij = [_prostopadloscian(-u.w / 2, daleko, y1, y2, dno, m.gora_kolnierza),
                   _prostopadloscian(0, daleko, y2 - 1, daleko, u.z_osi - r, u.z_osi + r), _walec(r, V(0, y2 - 1, u.z_osi), Y, daleko),
                   _prostopadloscian(0, daleko, -1, y1 + 1, u.z_osi - tylny, u.z_osi + tylny), _walec(tylny, V(0, -1, u.z_osi), Y, y1 + 2)]
        if u.zawleczka:
            odejmij.append(_walec(uch.ZAWLECZKA / 2 + uch.LUZ_ZAWLECZKI / 2, V(u.w / 2 + m.kolek, m.y_kolka, dno - 2), Z, daleko))
        return dodaj, odejmij
    odejmij = [_prostopadloscian(-u.w / 2, u.w / 2, y1 if not u.na_plytce else y1 - 1, y2, dno, daleko),
               _prostopadloscian(-r, r, y2 - 1, daleko, u.z_osi, daleko), _walec(r, V(0, y2 - 1, u.z_osi), Y, daleko)]
    if u.na_plytce:
        pd, po = _plytka(u, m)
        dodaj += pd
        odejmij += po
    else:
        odejmij += [_prostopadloscian(-tylny, tylny, -1, y1 + 1, u.z_osi, daleko), _walec(tylny, V(0, -1, u.z_osi), Y, y1 + 2)]
    if u.konstrukcja == uch.OD_GORY and u.zawleczka:
        odejmij.append(_walec(uch.ZAWLECZKA / 2 + uch.LUZ_ZAWLECZKI / 2, V(-daleko, m.y_kolka, m.gora_kolnierza + m.kolek), X, 2 * daleko))
    if u.konstrukcja == uch.DZIELONY:
        for s in (1, -1):
            dodaj.append(_walec(m.slupek, V(s * m.x_slupka, m.srodek_kieszeni, 0), Z, m.gora))
            dodaj.append(_prostopadloscian(*sorted((s * (m.bok - 1), s * m.x_slupka)), m.srodek_kieszeni - m.slupek,
                                           m.srodek_kieszeni + m.slupek, 0, m.gora))
            odejmij.append(_walec(u.pilot / 2, V(s * m.x_slupka, m.srodek_kieszeni, m.gora - u.glebokosc_pilota), Z, daleko))
    return dodaj, odejmij


def _plytka(u, m):
    """Podparcie płytki. Tylny zderzak przejmuje nacisk od wkręcania kabla, więc nie idzie on przez lutowanie."""
    y1, koniec = m.kieszen[0], PALEC
    if u.tyl == uch.PLYTKA:
        gora = u.z_osi - u.os_nad_plytka
        spod, pol = gora - u.plytka_grubosc, u.plytka_szerokosc / 2 + u.luz
        dodaj = [_prostopadloscian(-pol - PALEC, pol + PALEC, 0, max(y1, m.kieszen[1]), 0, gora + 1)]
        odejmij = [_prostopadloscian(-pol, pol, koniec, y1 + u.luz + 0.05, spod, 60),
                   # Od spodu płytki wystają luty, więc podparte są tylko brzegi.
                   _prostopadloscian(-pol + 1.5, pol - 1.5, koniec, y1 + 0.01, min(1.0, spod - 0.5), 60)]
        return dodaj, odejmij
    lewa, prawa = _szczelina_plytki(u)
    spod = u.z_osi - u.plytka_szerokosc / 2 - u.luz
    dodaj = [_prostopadloscian(lewa - PALEC, prawa + PALEC, 0, y1 + 0.5, 0, u.z_osi)]
    return dodaj, [_prostopadloscian(lewa, prawa, koniec, y1 + 1, spod, 60)]


def _szczelina_plytki(u):
    prawa = -u.os_nad_plytka + u.luz
    return prawa - u.plytka_grubosc - 2 * u.luz, prawa


def _plyta(u, m):
    """([dodaj], [odejmij]) pionowej płyty na gwint albo kołnierz."""
    y1, y2 = m.przod - u.scianka, m.przod
    pol = max(u.w, u.rozstaw_x + u.otwor + 2, 2 * u.promien_przodu + 4) / 2 + (u.scianka if u.zebra else 1.5)
    gora = u.z_osi + max(u.h, u.rozstaw_z + u.otwor + 2, 2 * u.promien_przodu + 4) / 2 + 1.5
    otwor = _walec(u.promien_przodu, V(0, y1 - 1, u.z_osi), Y, u.scianka + 2)
    if u.na_plasko:
        otwor = otwor.common(_prostopadloscian(-50, 50, y1 - 2, y2 + 2, u.z_osi - 50, u.z_osi - u.gwint / 2 + u.na_plasko + u.luz))
    dodaj, odejmij = [_prostopadloscian(-pol, pol, y1, y2, 0, gora)], [otwor]
    if u.konstrukcja == uch.KOLNIERZ:
        for x in (1, -1):
            for z in ((1, -1) if u.rozstaw_z else (0,)):
                odejmij.append(_walec(u.otwor / 2, V(x * u.rozstaw_x / 2, y1 - 1, u.z_osi + z * u.rozstaw_z / 2), Y, u.scianka + 2))
    if u.zebra:
        for x in (-pol, pol - u.scianka):
            boki = [V(x, 0, 0), V(x, y1 + 0.5, 0), V(x, y1 + 0.5, gora - 1), V(x, 0, 1.5)]
            dodaj.append(Part.Face(Part.makePolygon(boki + boki[:1])).extrude(V(u.scianka, 0, 0)))
    return dodaj, odejmij


def _pochyl(bryla, u):
    """Obrót wokół tylnej dolnej krawędzi: przód unosi się nad podstawę."""
    bryla = bryla.copy()
    if u.kat:
        bryla.rotate(V(), X, u.kat)
    bryla.translate(V(0, 0, u.podstawa))
    return bryla


def uchwyt(u):
    m = _Miejsca(u)
    dodaj, odejmij = _kieszen(u, m) if u.konstrukcja in uch.KIESZENIOWE else _plyta(u, m)
    glowica = zloz(dodaj, odejmij)
    if len(glowica.Solids) != 1:
        raise ValueError(T("Uchwyt rozpada się na części. Zwiększ ścianki albo podwyższenie."))
    glowica = _pochyl(glowica, u)
    ramka = glowica.BoundBox
    czesci = [glowica]
    if u.kat:
        a, b = dodaj[0].BoundBox.XMin, dodaj[0].BoundBox.XMax
        przod, gora = m.przod * cos(radians(u.kat)), m.przod * sin(radians(u.kat))
        klin = [V(a, 0, -0.5), V(a, przod, -0.5), V(a, przod, gora), V(a, 0, 0)]
        klin = Part.Face(Part.makePolygon(klin + klin[:1])).extrude(V(b - a, 0, 0))
        klin.translate(V(0, 0, u.podstawa + 0.01))
        # Wycięcia głowicy obowiązują też klin, bo pochylone wychodzą poza jej dawny spód.
        czesci.append(klin.cut([_pochyl(o, u) for o in odejmij]))
    ucho = u.leb / 2 + 1.5 if u.uszy else 0.0
    x1, x2 = ramka.XMin - 2 * ucho, ramka.XMax + 2 * ucho
    # Pochylona głowica przewraca się nad tył podstawy, więc siodełko ustępuje jej miejsca.
    tyl = -(m.gora + (u.pokrywa if u.konstrukcja == uch.DZIELONY else 0) + 1) * sin(radians(u.kat)) if u.konstrukcja in uch.KIESZENIOWE \
        else -(u.z_osi + u.h) * sin(radians(u.kat))
    y1, y2 = tyl - uch.ODCIAZENIE if u.odciazenie else 0.0, m.przod * cos(radians(u.kat)) if u.kat else ramka.YMax
    if y2 - y1 < 2 * ucho:
        y2 = y1 + 2 * ucho
    czesci.append(_prostopadloscian(x1, x2, y1, y2, 0, u.podstawa + 0.01))
    otwory = []
    if u.uszy:
        miejsca = [(y1 + y2) / 2] if y2 - y1 < 30 else [y1 + ucho + 1, y2 - ucho - 1]
        otwory = [_walec(u.przelot / 2, V(x, y, -1), Z, u.podstawa + 2) for x in (x1 + ucho, x2 - ucho) for y in miejsca]
    if u.odciazenie:
        d, o = _siodelko(u.kabel, min(u.podstawa + u.z_osi * cos(radians(u.kat)) - u.kabel / 2, u.podstawa + 10), y1)
        czesci += d
        otwory += o
    return zloz(czesci, otwory)


def _siodelko(kabel, wysokosc, y):
    """Słupek z rowkiem na przewód i tunelem na opaskę zaciskową."""
    pol, srodek = kabel / 2 + 2.2, y + 4.0
    szer, wys = uch.OPASKA
    dodaj = [_prostopadloscian(-pol, pol, y, y + 8, 0, wysokosc + 0.8)]
    return dodaj, [_walec(kabel / 2, V(0, y - 1, wysokosc + kabel / 2), Y, 9.5),
                   _prostopadloscian(-pol - 1, pol + 1, srodek - szer / 2, srodek + szer / 2, wysokosc - wys - 1.4, wysokosc - 1.4)]


def pokrywa(u):
    m = _Miejsca(u)
    x = m.x_slupka + m.slupek
    y1, y2 = m.kieszen
    a, b = min(m.srodek_kieszeni - m.slupek, y1 - (0 if u.na_plytce else u.scianka)), max(m.przod, m.srodek_kieszeni + m.slupek)
    dodaj = [_prostopadloscian(-x, x, a, b, m.gora, m.gora + u.pokrywa),
             # Występ dociska kołnierz do dna kieszeni.
             _prostopadloscian(-u.w / 2 + 0.3, u.w / 2 - 0.3, y1 + 0.15, y2 - 0.15, m.gora - 2 * u.luz, m.gora + 1)]
    odejmij = [_walec(u.przelot / 2, V(s * m.x_slupka, m.srodek_kieszeni, m.gora - 1), Z, u.pokrywa + 2) for s in (1, -1)]
    # Gwint bywa wyższy od kołnierza, a pionowa płytka wystaje ponad uchwyt.
    odejmij.append(_walec(u.promien_przodu, V(0, y2 - 0.2, u.z_osi), Y, 60))
    if u.tyl == uch.PLYTKA_PIONOWA:
        lewa, prawa = _szczelina_plytki(u)
        odejmij.append(_prostopadloscian(lewa, prawa, -60, y1 + u.luz + 0.1, 0, 99))
    return _pochyl(zloz(dodaj, odejmij), u)


def zawleczka(u):
    m, r = _Miejsca(u), uch.ZAWLECZKA / 2
    if u.konstrukcja == uch.Z_BOKU:
        start, os, dlugosc, w_bok = V(u.w / 2 + m.kolek, m.y_kolka, u.podwyzszenie - 1.8), Z, m.gora - u.podwyzszenie + 1.8, X
    else:
        start, os, dlugosc, w_bok = V(-m.bok - 0.5, m.y_kolka, m.gora_kolnierza + m.kolek), X, 2 * m.bok + 0.5, Z
    kolek = _walec(r, start, os, dlugosc + 2).fuse(_walec(2.6, start + os * dlugosc, os, 2))
    # Płaski bok ułatwia druk na leżąco.
    pol = Part.makeBox(20, 20, dlugosc + 8)
    pol.translate(V(-10, r - 0.4, -4))
    kolek = kolek.removeSplitter()
    obrot = App.Rotation(w_bok.cross(os), w_bok, os, "ZYX")
    pol.Placement = App.Placement(start, obrot).multiply(pol.Placement)
    return _pochyl(kolek.cut(pol), u)


def proba(u):
    """Płytka 4 mm do sprawdzenia kieszeni, gwintu i wkręta przed drukiem całego uchwytu."""
    r = u.promien_przodu
    x_gwintu = u.w / 2 + 3 + r
    prawy = x_gwintu + r + 3
    wys = max(2 * r, u.g, u.leb) + 6
    dodaj = [_prostopadloscian(-u.w / 2 - 3, prawy + u.leb + 5, -wys / 2, wys / 2, 0, 4)]
    odejmij = [_prostopadloscian(-u.w / 2, u.w / 2, -u.g / 2, u.g / 2, -1, 5), _walec(r, V(x_gwintu, 0, -1), Z, 6)]
    odejmij += [_walec(d / 2, V(prawy + u.leb / 2, y, -1), Z, 6) for d, y in ((u.pilot, -wys / 4), (u.przelot, wys / 4))]
    return zloz(dodaj, odejmij)


def zlacze(u):
    """Uproszczone złącze z przewodem albo płytką. Tylko podgląd i sprawdzanie kolizji."""
    m = _Miejsca(u)
    y = m.kieszen[0] + u.luz if u.konstrukcja in uch.KIESZENIOWE else m.przod - u.scianka - u.grubosc
    z = u.z_osi
    bryly = [_prostopadloscian(-u.kolnierz_x / 2, u.kolnierz_x / 2, y, y + u.grubosc, z - u.kolnierz_z / 2, z + u.kolnierz_z / 2)]
    gwint = _walec(u.gwint / 2, V(0, y + u.grubosc, z), Y, WYLOT)
    if u.na_plasko:
        gwint = gwint.common(_prostopadloscian(-50, 50, 0, 200, z - 50, z - u.gwint / 2 + u.na_plasko))
    bryly.append(gwint)
    if u.na_plytce:
        gora, d = z - u.os_nad_plytka, u.plytka_dlugosc
        plyt = _prostopadloscian(-u.plytka_szerokosc / 2, u.plytka_szerokosc / 2, y - d, y, gora - u.plytka_grubosc, gora)
        if u.tyl == uch.PLYTKA_PIONOWA:
            plyt.rotate(V(0, 0, z), Y, 90)
        bryly.append(plyt)
    else:
        # Za pochylonym złączem przewód się wygina, a podgląd pokazuje tylko prosty początek.
        poczatek = 0.0 if u.kat else -uch.ODCIAZENIE - 5
        bryly.append(_walec(u.kabel / 2, V(0, poczatek, z), Y, y - poczatek))
    return _pochyl(Part.makeCompound(bryly), u)


# --- Kanał ---------------------------------------------------------------

def os_kanalu(punkty, promien):
    """Łamana z łukami o promieniu gięcia przewodu, jako jeden drut."""
    styczne = uch.sprawdz_trase(punkty, promien)
    q = [V(*p) for p in punkty]
    krawedzie, poprzedni = [], q[0]
    for n, s in enumerate(styczne, 1):
        a, b = (q[n] - q[n - 1]).normalize(), (q[n + 1] - q[n]).normalize()
        if s < 1e-6:
            continue
        p1, p2 = q[n] - a * s, q[n] + b * s
        w_srodek = (b - a).normalize()
        srodek = q[n] + w_srodek * (promien ** 2 + s ** 2) ** 0.5
        if (p1 - poprzedni).Length > 1e-6:
            krawedzie.append(Part.makeLine(poprzedni, p1))
        krawedzie.append(Part.Arc(p1, srodek - w_srodek * promien, p2).toShape())
        poprzedni = p2
    if (q[-1] - poprzedni).Length > 1e-6:
        krawedzie.append(Part.makeLine(poprzedni, q[-1]))
    return Part.Wire(krawedzie)


def _wzdluz(trasa, profil):
    """Przeciąga profil [(w bok, w górę)] po płaskiej trasie. Góra profilu zawsze patrzy w +z."""
    e = trasa.Edges[0]
    start = trasa.OrderedVertexes[0].Point
    t = e.tangentAt(e.FirstParameter)
    if (e.valueAt(e.FirstParameter) - start).Length > 1e-6:
        t = -e.tangentAt(e.LastParameter)
    bok = t.cross(Z)
    punkty = [start + bok * x + Z * z for x, z in profil]
    rura = Part.BRepOffsetAPI.MakePipeShell(trasa)
    rura.setBiNormalMode(Z)
    rura.add(Part.makePolygon(punkty + punkty[:1]))
    rura.build()
    rura.makeSolid()
    bryla = rura.shape()
    if bryla.Volume < 0:
        bryla.reverse()
    return bryla


def _prostokat(pol, z1, z2):
    return [(-pol, z1), (pol, z1), (pol, z2), (-pol, z2)]


def _rura(trasa, r):
    e = trasa.OrderedEdges[0]
    start = trasa.OrderedVertexes[0].Point
    od_poczatku = (e.valueAt(e.FirstParameter) - start).Length < 1e-6
    t = e.tangentAt(e.FirstParameter if od_poczatku else e.LastParameter)
    return trasa.makePipeShell([Part.Wire(Part.makeCircle(r, start, t))], True, True)


def kanal(k, punkty):
    trasa = os_kanalu(punkty, k.promien)
    if k.przekroj == uch.RURKA:
        r = k.wnetrze / 2
        # Zewnętrzna rura jest dłuższa niż otwór tylko pozornie: końce obu leżą w tych samych płaszczyznach.
        return _rura(trasa, r + k.scianka).cut(_rura(trasa, r))
    pol = k.wnetrze / 2
    dodaj = [_wzdluz(trasa, _prostokat(pol + k.scianka, 0, k.wysokosc))]
    odejmij = [_wzdluz(trasa, _prostokat(pol, k.dno, k.wysokosc + 1))]
    if k.uszy:
        d, o = _uszy(k, punkty)
        dodaj += d
        odejmij = odejmij + o
    if k.odciazenie:
        odejmij += _tunele(k, punkty)
    return zloz(dodaj, odejmij)


def _kierunki(punkty):
    """[(środek odcinka, kierunek, długość)] w płaszczyźnie kanału."""
    q = [V(*p) for p in punkty]
    return [((a + b) * 0.5, (b - a).normalize(), (b - a).Length) for a, b in zip(q, q[1:])]


def _obrocony(bryla, miejsce, kierunek):
    bryla.Placement = App.Placement(miejsce, App.Rotation(X, kierunek)).multiply(bryla.Placement)
    return bryla


def _uszy(k, punkty):
    """Ucho przy środku każdego odcinka, na przemian z lewej i prawej."""
    dodaj, odejmij = [], []
    promien = k.leb / 2 + 1.5
    for n, (srodek, kierunek, dlugosc) in enumerate(_kierunki(punkty)):
        if dlugosc < 2 * promien + 8:
            continue
        strona = 1 if n % 2 == 0 else -1
        y = strona * (k.szerokosc / 2 + promien)
        grubosc = min(k.dno, 3.0)
        ucho = _walec(promien, V(0, y, 0), Z, grubosc).fuse(
            _prostopadloscian(-promien, promien, *sorted((strona * (k.szerokosc / 2 - k.scianka / 2), y)), 0, grubosc))
        dodaj.append(_obrocony(ucho, srodek, kierunek))
        odejmij.append(_obrocony(_walec(k.przelot / 2, V(0, y, -1), Z, 20), srodek, kierunek))
    return dodaj, odejmij


def _tunele(k, punkty):
    """Opaska przechodzi pod dnem i nad przewodem, dlatego nad tunelem nie ma ścianek."""
    szer, wys = uch.OPASKA
    q = [V(*p) for p in punkty]
    tunele = []
    for koniec, sasiad in ((q[0], q[1]), (q[-1], q[-2])):
        kierunek = (sasiad - koniec).normalize()
        for z1, z2 in ((0.8, 0.8 + wys), (k.dno + 0.01, k.wysokosc + 1)):
            tunele.append(_obrocony(_prostopadloscian(5, 5 + szer, -k.szerokosc, k.szerokosc, z1, z2), koniec, kierunek))
    return tunele


def pokrywa_kanalu(k, punkty):
    trasa = os_kanalu(punkty, k.promien)
    pol, gora = k.wnetrze / 2 - 0.1, k.wysokosc
    return zloz([_wzdluz(trasa, _prostokat(k.szerokosc / 2, gora, gora + 1.6)), _wzdluz(trasa, _prostokat(pol, gora - 1.3, gora + 0.5))], [])


def przewod(k, punkty):
    z = 0 if k.przekroj == uch.RURKA else k.dno + k.kabel / 2
    return _rura(os_kanalu([(x, y, h + z) for x, y, h in punkty], k.promien), k.kabel / 2)


def omin(k, punkty, przeszkody):
    """Najkrótsza trasa, która nie dotyka przeszkód. Przeszkody są w układzie kanału."""
    potrzeba = k.szerokosc / 2 + k.odstep
    srodek = V(0, 0, 0 if k.przekroj == uch.RURKA else k.wysokosc / 2)
    # Kanał stoi na ściance, więc styk spodem z obudową nie jest kolizją: sprawdzamy bryłę uniesioną o 0,2 mm.
    for trasa in uch.kandydaci(punkty[0], punkty[-1], k.promien):
        drut = os_kanalu(trasa, k.promien)
        drut.translate(srodek)
        if all(drut.distToShape(p)[0] > 1e-6 and (drut.distToShape(p)[0] >= potrzeba or _wolny(k, trasa, p)) for p in przeszkody):
            return trasa
    raise ValueError(T("Nie znalazłem trasy bez kolizji. Podaj punkty pośrednie ręcznie albo wybierz rurkę przestrzenną."))


def _wolny(k, trasa, przeszkoda):
    os = os_kanalu(trasa, k.promien)
    if k.przekroj == uch.RURKA:
        obwiednia = _rura(os, k.szerokosc / 2 + k.odstep)
    else:
        obwiednia = _wzdluz(os, _prostokat(k.szerokosc / 2 + k.odstep, 0.2, k.wysokosc + k.odstep))
    return obwiednia.common(przeszkoda).Volume < 1e-3
