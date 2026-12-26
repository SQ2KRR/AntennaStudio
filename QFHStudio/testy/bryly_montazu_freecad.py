"""Nowe bryły z 0.3.2 w prawdziwym FreeCAD-zie: freecadcmd testy/bryly_montazu_freecad.py

Wspólne złącze (z luzem zmierzonym promieniem), osłony, anteny Wi-Fi, uchwyty SMA, kanały, gniazdo w obudowie,
zapis i odczyt FCStd oraz eksport bez metalu. Trwa kilka minut.
"""

import itertools
import os
import sys
import tempfile
import zipfile
from dataclasses import replace
from math import atan2, cos, degrees, hypot, radians, sin

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import FreeCAD as App
import Mesh
import MeshPart
import Part

from qfh_studio import (geometria_uchwytow as gu, gniazdo, krzywe, mechanika as mech, obiekty, obiekty_uchwytow, obiekty_wifi,
                        obliczenia as obl, uchwyty as uch, wifi)
from qfh_studio.montaz import bryly, definicja as d

V = App.Vector
BLEDY, WYKONANE = [], []


def zapisz(nazwa, dobra, opis=""):
    print("ok " if dobra else "BŁĄD", nazwa, opis, flush=True)
    WYKONANE.append(nazwa)
    if not dobra:
        BLEDY.append(nazwa)


def bryla_ok(nazwa, bryla, siatka=True):
    dobra = bryla.isValid() and len(bryla.Solids) == 1 and bryla.Volume > 0
    if dobra and siatka:
        try:
            m = obiekty._szczelna_siatka(MeshPart, bryla)
        except RuntimeError as blad:
            zapisz(nazwa, False, str(blad))
            return
        dobra = m.isSolid() and abs(m.Volume / bryla.Volume - 1) < 0.04
    zapisz(nazwa, dobra, f"{bryla.Volume / 1000:.2f} cm³")


def kolizja(nazwa, a, b, dopuszczalna=0.1):
    wspolne = a.common(b).Volume
    zapisz(f"{nazwa}: kolizja", wspolne < dopuszczalna, f"{wspolne:.2f} mm³")


# --- Złącze --------------------------------------------------------------

ZLACZA = (d.Zlacze(), d.Zlacze(montaz=d.WKRECANY), d.Zlacze(rozmiar="G 3/4", montaz=d.WKRECANY), d.Zlacze(rozmiar="G 1"),
          d.Zlacze(rozmiar="M20x1,5", kanal=10, wtyczka=9.2), d.Zlacze(rozmiar="M25x1,5", montaz=d.WKRECANY), d.Zlacze(d.KOLNIERZ_2),
          d.Zlacze(d.KOLNIERZ_4), d.Zlacze(d.KOLNIERZ_4, wkret=2.0, uszczelka=d.ORING), d.Zlacze(d.BAGNET), d.Zlacze(d.OBEJMA, zazebienie=25))


def najmniejszy_luz(trzpien, obudowa, zakres_z, r_max):
    """Najmniejsza odległość promieniowa między powierzchniami, mierzona promieniami z osi.

    Część wspólna brył nie wystarczy: dla dwóch gwintów OpenCASCADE potrafi zwrócić zero mimo kolizji.
    """
    promienie, z = [], zakres_z[0]
    while z < zakres_z[1]:
        promienie += [(z, kat) for kat in range(0, 360, 90)]
        z += 0.37
    linie = Part.makeCompound([Part.makeLine(V(0, 0, z), V(r_max * cos(radians(k)), r_max * sin(radians(k)), z)) for z, k in promienie])

    def punkty(bryla):
        """{(z, kąt): odległości od osi}; jedna operacja na wszystkich promieniach jest setki razy szybsza niż osobne."""
        odleglosci = {}
        for w in bryla.common(linie).Vertexes:
            kat = round(degrees(atan2(w.Y, w.X)) / 90) * 90 % 360
            odleglosci.setdefault((round(w.Z, 3), kat), []).append(hypot(w.X, w.Y))
        return odleglosci
    zewn, wewn = punkty(trzpien), punkty(obudowa)
    return min(min(wewn[k]) - max(zewn[k]) for k in zewn.keys() & wewn.keys())


def zlacza():
    pudelko = Part.makeBox(90, 90, 50, V(-45, -45, -50)).cut(Part.makeBox(84, 84, 44, V(-42, -42, -47)))
    for z in ZLACZA:
        nazwa = f"złącze {z.rodzaj} {z.rozmiar if z.rodzaj == d.GWINT else ''} {z.montaz if z.rodzaj == d.GWINT else ''}"
        obudowa = bryly.osadz(pudelko, App.Placement(), z)
        bryla_ok(f"{nazwa}: obudowa", obudowa)
        if z.rodzaj == d.OBEJMA:
            continue
        antena = bryly.zloz(*bryly.strona_anteny(z))
        bryla_ok(f"{nazwa}: antena", antena)
        zlozona = antena.copy()
        zlozona.translate(V(0, 0, z.luz_osiowy if z.rodzaj == d.BAGNET else 0))
        kolizja(nazwa, zlozona, obudowa)
        for strona, probka in zip(("antena", "obudowa"), bryly.probka_pary(z)):
            bryla_ok(f"{nazwa}: próbka, {strona}", probka)
        if z.uszczelka != d.BEZ_USZCZELKI:
            bryla_ok(f"{nazwa}: uszczelka", bryly.uszczelka(z))
        if z.rodzaj == d.GWINT and z.montaz == d.WKRECANY:
            zakres = (-z.zazebienie + 2 * z.gwint[1], -2 * z.gwint[1])
            luz = najmniejszy_luz(antena, obudowa, zakres, z.gwint[0])
            zapisz(f"{nazwa}: luz", abs(luz - z.luz_promieniowy) < 0.03, f"{luz:.3f} mm")
            przesunieta = antena.copy()
            przesunieta.translate(V(0, 0, z.gwint[1] / 2))
            zapisz(f"{nazwa}: gwint trzyma", najmniejszy_luz(przesunieta, obudowa, zakres, z.gwint[0]) < -0.3, "po przesunięciu o pół skoku")
        if z.rodzaj == d.GWINT and z.montaz == d.NAKRETKA:
            bryla_ok(f"{nazwa}: nakrętka", bryly.nakretka(z))


def przejsciowki():
    for cel in (d.Zlacze(d.KOLNIERZ_4), d.Zlacze(d.KOLNIERZ_2), d.Zlacze(d.BAGNET), d.Zlacze(rozmiar="G 3/4")):
        obiekt = gniazdo.wykonaj_przejsciowke(d.Zlacze(), cel)
        bryla_ok(f"przejściówka G 1/2 na {cel.rodzaj} {cel.rozmiar}", obiekt.Shape)
    App.closeDocument(App.ActiveDocument.Name)


# --- Anteny --------------------------------------------------------------

def zestaw(nazwa, ksztalty):
    """`ksztalty`: [(rodzaj, bryła)] w położeniu złożenia."""
    for rodzaj, bryla in ksztalty:
        if rodzaj not in obiekty.METALOWE:
            bryla_ok(f"{nazwa} / {rodzaj}", bryla)
    zlozone = [(r, b) for r, b in ksztalty if r not in ("para_antena", "para_obudowa", "probka", "zacisk", "slupek", "uszczelka", "oring")]
    for (ra, a), (rb, b) in itertools.combinations(zlozone, 2):
        if a.common(b).Volume > 2:
            zapisz(f"{nazwa}: {ra} i {rb}: kolizja", False, f"{a.common(b).Volume:.1f} mm³")
    zapisz(f"{nazwa}: złożenie", True)


def anteny_wifi():
    for topologia in wifi.TOPOLOGIE:
        for oslona, mocowanie, rodzaj in ((False, mech.ZLACZE, d.GWINT), (True, mech.ZLACZE, d.BAGNET), (True, mech.OBEJMA, d.GWINT)):
            m = mech.Mechanika(mocowanie=mocowanie, oslona=oslona, oslona_luz=6.0, probka=True, zlacze=d.do_json(d.Zlacze(rodzaj)))
            a, m, _ = obiekty_wifi.przygotuj(wifi.domyslna(topologia), m)
            zestaw(f"Wi-Fi {topologia} {mocowanie} {rodzaj}{' z osłoną' * oslona}",
                   [(r, obiekty_wifi._ksztalt(a, m, r)) for r, *_ in obiekty_wifi.potrzebne_czesci(a, m)])


def oslony():
    qfh = obl.Parametry((obl.Pasmo(1584.5, 51),))
    helisa = obl.Parametry((obl.Pasmo(1584.5, 51),), topologia=obl.HELISA, krzywa=krzywe.Krzywa(zwoje=3.0, ramiona=2), prawoskretna=False)
    mocowania = (mech.NA_WKRETY, mech.NA_BAGNET, mech.NA_ZATRZASK, mech.NA_GWINT)
    przypadki = [("QFH", qfh, k, s) for k in (mech.OSLONA_WALEC, mech.OSLONA_KOPULA, mech.OSLONA_STOZEK) for s in mocowania]
    przypadki += [("helisa LHCP", helisa, k, mech.NA_WKRETY) for k in (mech.OSLONA_WALEC, mech.OSLONA_KOPULA, mech.OSLONA_STOZEK)]
    for nazwa, p, ksztalt, sposob in przypadki:
        m = mech.Mechanika(mocowanie=mech.ZLACZE, oslona=True, oslona_luz=8.0, oslona_ksztalt=ksztalt, oslona_mocowanie=sposob,
                           uszczelka=True, odplyw=True, wentylacja=True)
        gotowe_p, gotowe_m, _ = obiekty.przygotuj(p, m)
        zestaw(f"{nazwa}, osłona {ksztalt}, {sposob}", [(k[0], obiekty._ksztalt(gotowe_p, gotowe_m, *k)) for k in obiekty.potrzebne_czesci(p, m)])


def znaki_ramion():
    p = obl.normalizuj(obl.Parametry((obl.Pasmo(1584.5, 51),)))[0]
    from qfh_studio import geometria
    for prawa in (True, False):
        gladki = geometria.forma(replace(p, prawoskretna=prawa), 0)
        znaczony = geometria.forma(replace(p, prawoskretna=prawa, znaki=True), 0)
        bryla_ok(f"znaki ramion {'RHCP' if prawa else 'LHCP'}", znaczony)
        zapisz("znaki ramion: 1 + 2 + 3 + 4 nacięcia", len(gladki.cut(znaczony).Solids) == 10)


# --- Uchwyty i kanały ----------------------------------------------------

def uchwyty_sma():
    pominiete = 0
    for zlacze, konstrukcja, tyl, kat, wkret in itertools.product(uch.ZLACZA, uch.KONSTRUKCJE, uch.TYLY, (0.0, 45.0), (2.0, 2.7, 3.0)):
        if wkret != 2.0 and (kat or tyl != uch.PRZEWOD):
            continue
        u = replace(uch.dla_wkreta(uch.dla_zlacza(uch.Uchwyt(), zlacze), wkret), konstrukcja=konstrukcja, tyl=tyl, kat=kat)
        try:
            u, _ = uch.sprawdz(u)
        except ValueError:
            pominiete += 1      # połączenie odrzucane z komunikatem, np. płytka wsuwana z boku
            continue
        nazwa = f"uchwyt {zlacze} {konstrukcja} {tyl} {kat:.0f}° wkręt {wkret:g}"
        funkcje = {"uchwyt": gu.uchwyt, "pokrywa": gu.pokrywa, "zawleczka": gu.zawleczka, "proba": gu.proba, "zlacze": gu.zlacze}
        czesci = {r: funkcje[r](u) for r in uch.czesci_uchwytu(u)}
        for rodzaj, bryla in czesci.items():
            if rodzaj != "zlacze":
                bryla_ok(f"{nazwa} / {rodzaj}", bryla, siatka=wkret == 2.0 and not kat)
        czesci.pop("proba")
        for (ra, a), (rb, b) in itertools.combinations(czesci.items(), 2):
            kolizja(f"{nazwa} {ra}-{rb}", a, b)
    print(f"Odrzucone połączenia uchwytów: {pominiete}")


def zlacze_nie_wypada():
    """Uchwyt musi zatrzymać złącze pociągnięte do przodu, wepchnięte do tyłu, uniesione i obrócone."""
    u, _ = uch.sprawdz(uch.Uchwyt())
    m = gu._Miejsca(u)
    calosc = gu.uchwyt(u).fuse(gu.zawleczka(u))
    kolnierz = Part.makeBox(u.kolnierz_x, u.grubosc, u.kolnierz_z, V(-u.kolnierz_x / 2, m.kieszen[0] + u.luz, u.podstawa + u.podwyzszenie))
    for nazwa, ruch in (("do przodu", V(0, 1, 0)), ("do tyłu", V(0, -1, 0)), ("w górę", V(0, 0, 1.5)), ("w bok", V(1, 0, 0))):
        przesuniety = kolnierz.copy()
        przesuniety.translate(ruch)
        zapisz(f"złącze zatrzymane {nazwa}", przesuniety.common(calosc).Volume > 1)
    obrocony = kolnierz.copy()
    obrocony.rotate(V(0, 0, u.podstawa + u.z_osi), V(0, 1, 0), 15)
    zapisz("złącze nie obraca się o 15°", obrocony.common(calosc).Volume > 1)


def kanaly():
    plaskie = ("0 0; 40 0; 40 30", "0 0; 60 0", "0 0; 40 0; 70 30; 70 80; 20 80", "0 0; -40 0; -40 -30")
    for przekroj in uch.PRZEKROJE:
        for punkty in plaskie + (("0 0 0; 40 0 0; 40 30 0; 40 30 40",) if przekroj == uch.RURKA else ()):
            k = uch.Kanal(punkty=punkty, przekroj=przekroj)
            trasa, _ = uch.sprawdz_kanal(k)
            bryla, przewod = gu.kanal(k, trasa), gu.przewod(k, trasa)
            bryla_ok(f"kanał {przekroj} {punkty}", bryla)
            kolizja(f"kanał {przekroj} {punkty} i przewód", bryla, przewod)
            dlugosc = gu.os_kanalu(trasa, k.promien).Length
            zapisz(f"kanał {przekroj} {punkty}: długość", abs(dlugosc - uch.dlugosc_trasy(trasa, k.promien)) < 1e-6, f"{dlugosc:.2f} mm")
            if przekroj == uch.ZAKRYTY:
                pokrywa = gu.pokrywa_kanalu(k, trasa)
                bryla_ok(f"pokrywa kanału {punkty}", pokrywa)
                kolizja(f"pokrywa kanału {punkty}", bryla, pokrywa)
    mur, podloga = Part.makeBox(10, 60, 30, V(35, -20, 0)), Part.makeBox(300, 300, 3, V(-100, -150, -3))
    k = uch.Kanal(punkty="0 0; 80 0", automat=True)
    trasa = gu.omin(k, uch.czytaj_punkty(k.punkty), [mur, podloga])
    kolizja("trasa automatyczna", gu.kanal(k, trasa), mur)
    try:
        gu.omin(k, uch.czytaj_punkty(k.punkty), [Part.makeBox(10, 1000, 300, V(35, -500, 0))])
        zapisz("trasa bez przejścia", False)
    except ValueError:
        zapisz("trasa bez przejścia daje komunikat", True)


# --- Dokument ------------------------------------------------------------

def _obudowa(dokument):
    """Korpus z pokrywą w jednym zestawie i na skos: tak wygląda wynik innego dodatku."""
    ksztalt = Part.makeBox(160, 90, 40).cut(Part.makeBox(155, 85, 37.6, V(2.5, 2.5, 0)))
    ksztalt.rotate(V(), V(1, 1, 0), 25)
    obiekt = dokument.addObject("Part::Feature", "Obudowa")
    obiekt.Shape = Part.makeCompound([ksztalt, Part.makeBox(5, 5, 5, V(300, 0, 0))])
    dokument.recompute()
    gora = App.Rotation(V(1, 1, 0), 25).multVec(V(0, 0, 1))
    sciana = max((f for f in obiekt.Shape.Faces if f.Area > 5000), key=lambda f: f.CenterOfMass.dot(gora))
    return obiekt, sciana


def stacja():
    for rodzaj in (d.GWINT, d.BAGNET, d.KOLNIERZ_4):
        dokument = App.newDocument("stacja")
        obudowa, sciana = _obudowa(dokument)
        objetosc = obudowa.Shape.Volume
        styk = gniazdo.styk_na_scianie(sciana, -30, 0)
        m = mech.Mechanika(mocowanie=mech.ZLACZE, zlacze=d.do_json(d.Zlacze(rodzaj)))
        gnss = obiekty.buduj(obl.Parametry((obl.Pasmo(1584.5, 51),)), m)
        z = gniazdo.dopasuj_scianke(obudowa, styk, gniazdo.definicja_anteny(gnss))
        zapisz(f"stacja {rodzaj}: zmierzona ścianka", rodzaj == d.KOLNIERZ_4 or abs(z.scianka - 2.4) < 0.05, f"{z.scianka} mm")
        gotowa = gniazdo.wykonaj(obudowa, styk, z)
        zapisz(f"stacja {rodzaj}: oryginał nietknięty", abs(obudowa.Shape.Volume - objetosc) < 1e-6)
        # Obie anteny na tym samym gnieździe, bez zmiany obudowy.
        antena_wifi = obiekty_wifi.buduj(wifi.domyslna(wifi.MONOPOL), m)
        for antena in (gnss, antena_wifi):
            grupa, uwagi = gniazdo.zloz(gotowa, antena)
            zapisz(f"stacja {rodzaj} z {antena.Label}", not uwagi and len(grupa.Group) > 3, str(uwagi))
        with tempfile.TemporaryDirectory() as katalog:
            pliki = gniazdo.zapisz_interfejs(z, katalog) + gniazdo.zapisz_bryly(gotowa.Shape, katalog, "obudowa")
            zapisz(f"stacja {rodzaj}: pliki", all(os.path.getsize(p) for p in pliki), f"{len(pliki)} plików")
            zapisz(f"stacja {rodzaj}: JSON wraca bez zmian", gniazdo.wczytaj_interfejs(pliki[0]) == z)
            _zapis_i_odczyt(dokument, katalog, f"stacja {rodzaj}")


def _zapis_i_odczyt(dokument, katalog, nazwa):
    objetosci = {o.Name: o.Shape.Volume for o in dokument.Objects if hasattr(o, "Shape")}
    plik = os.path.join(katalog, "projekt.FCStd")
    dokument.saveAs(plik)
    App.closeDocument(dokument.Name)
    dokument = App.openDocument(plik)
    dokument.recompute(None, True)
    rozne = [n for n, v in objetosci.items() if abs(dokument.getObject(n).Shape.Volume - v) > 1e-3 * max(v, 1)]
    zapisz(f"{nazwa}: zapis, odczyt, przeliczenie", not rozne and not [o for o in dokument.Objects if "Invalid" in o.State], str(rozne))
    App.closeDocument(dokument.Name)


def eksport_bez_metalu():
    """Metal, złącza i przewody nie mogą trafić do druku ani naszym przyciskiem, ani poleceniem FreeCAD-a."""
    for nazwa, budowa in (("Wi-Fi biquad", lambda: obiekty_wifi.buduj(wifi.domyslna(wifi.BIQUAD))),
                          ("Wi-Fi kolinearna ze złączem", lambda: obiekty_wifi.buduj(wifi.domyslna(wifi.KOLINEARNA), mech.Mechanika(mocowanie=mech.ZLACZE))),
                          ("uchwyt", lambda: obiekty_uchwytow.buduj(uch.Uchwyt(), App.Placement(V(10, 20, 30), App.Rotation(30, 20, 10)))[0]),
                          ("kanał", lambda: obiekty_uchwytow.buduj(uch.Kanal(przekroj=uch.ZAKRYTY))[0])):
        dokument = App.newDocument("eksport")
        projekt = budowa()
        sztuk = sum(obiekty.ile_sztuk(c) for c in obiekty.drukowane(projekt))
        with tempfile.TemporaryDirectory() as katalog:
            plik = os.path.join(katalog, "wszystko.3mf")
            Mesh.export(dokument.Objects, plik)
            przyciskiem = sum(_ile_w_3mf(p) for p in obiekty.eksportuj_3mf(projekt, katalog))
            zapisz(f"3MF bez metalu, przycisk, {nazwa}", przyciskiem == sztuk, f"{przyciskiem} z {len(obiekty.czesci(projekt))}")
            zapisz(f"3MF bez metalu, polecenie FreeCAD-a, {nazwa}", _ile_w_3mf(plik) == len(obiekty.drukowane(projekt)))
            for p in obiekty.eksportuj_stl(projekt, katalog):
                siatka = Mesh.Mesh(p)
                zapisz(f"STL {nazwa} {os.path.basename(p)}", siatka.isSolid() and abs(siatka.BoundBox.ZMin) < 1e-3)
            _zapis_i_odczyt(dokument, katalog, nazwa)


def _ile_w_3mf(plik):
    with zipfile.ZipFile(plik) as paczka:
        return paczka.read("3D/3dmodel.model").count(b"<object ")


PROBY = (zlacza, przejsciowki, znaki_ramion, uchwyty_sma, zlacze_nie_wypada, kanaly, eksport_bez_metalu, stacja, anteny_wifi, oslony)
# PROBY=stacja,oslony w środowisku uruchamia tylko wybrane.
wybrane = os.environ.get("PROBY", "").split(",")
for proba in PROBY:
    if wybrane == [""] or proba.__name__ in wybrane:
        proba()
print(f"Sprawdzeń: {len(WYKONANE)}, błędów: {len(BLEDY)}", BLEDY)
