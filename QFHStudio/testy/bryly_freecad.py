"""Bryły w prawdziwym FreeCAD-zie: freecadcmd testy/bryly_freecad.py

Sprawdza każdy szkielet, mocowanie i wyposażenie: jedna poprawna bryła, szczelna
siatka, brak kolizji części między sobą i z drutem. Trwa kilka minut.
"""

import os
import sys
import tempfile
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import FreeCAD as App
import Mesh
import MeshPart
import Part

from qfh_studio import krzywe, mechanika as mech, obiekty, obliczenia as obl
from qfh_studio.montaz import gwinty

BLEDY = []


def sprawdz(nazwa, bryla):
    siatka = obiekty._szczelna_siatka(MeshPart, bryla)
    dobra = (bryla.isValid() and len(bryla.Solids) == 1 and bryla.Volume > 0 and siatka.isSolid()
             and abs(siatka.Volume / bryla.Volume - 1) < 0.04)
    _zapisz(nazwa, dobra, f"{bryla.Volume / 1000:.1f} cm³")


def _zapisz(nazwa, dobra, opis):
    print("ok " if dobra else "BŁĄD", nazwa, opis, flush=True)
    if not dobra:
        BLEDY.append(nazwa)


def bez_kolizji(nazwa, bryly):
    wspolne = sum(_czesc_wspolna(a, b) for n, a in enumerate(bryly) for b in bryly[:n])
    # Dla spiral OpenCASCADE zawyża część wspólną nawet o 2 mm³ (te same siatki dają 0,1 mm³).
    _zapisz(f"{nazwa}: kolizje", wspolne < 3, f"{wspolne:.2f} mm³")


def _czesc_wspolna(a, b):
    """Podejrzany wynik liczymy drugi raz w dwóch połówkach. Prawdziwa kolizja zostaje, błąd rachunku znika."""
    objetosc = a.common(b).Volume
    return objetosc if objetosc < 1 else min(objetosc, sum(_polowa(a, b, strona) for strona in (0, 180)))


def _polowa(a, b, strona):
    pol = Part.makeBox(1000, 2000, 4000, App.Vector(0, -1000, -2000))
    pol.rotate(App.Vector(), App.Vector(0, 0, 1), strona)
    return a.common(pol).common(b.common(pol)).Volume


def parametry(*pasma, **reszta):
    return obl.Parametry(tuple(obl.Pasmo(*b) for b in pasma), **reszta)


def zestaw(nazwa, p, m):
    p, m, _ = obiekty.przygotuj(p, m)
    bryly = []
    for rodzaj, numer, segment in obiekty.potrzebne_czesci(p, m):
        bryla = obiekty._ksztalt(p, m, rodzaj, numer, segment)
        if rodzaj not in obiekty.METALOWE:
            sprawdz(f"{nazwa} / {rodzaj} {numer + 1}.{segment + 1}", bryla)
        if rodzaj == "uszczelka_oslony":
            _scisk_uszczelki(nazwa, m, mech.obrys_anteny(p), bryla)
        elif not rodzaj.startswith(("zacisk", "probka", "szablon")):
            bryly.append(bryla)
    bez_kolizji(nazwa, bryly)


def _scisk_uszczelki(nazwa, m, o, uszczelka):
    """Uszczelka z TPU ma być celowo za gruba: wchodzi w osłonę o 10-25% swojej objętości, a w podstawę wcale."""
    scisk = uszczelka.common(mech.oslona(m, o)).Volume / uszczelka.Volume
    _zapisz(f"{nazwa}: ścisk uszczelki", 0.1 < scisk < 0.25, f"{100 * scisk:.0f}%")
    _zapisz(f"{nazwa}: uszczelka w rowku", uszczelka.common(mech.podstawa(m, o)).Volume < 0.05, "")


def szkielety():
    l1, l5 = (1584.5, 51), (1189.5, 51)
    for szkielet in (obl.WALEC, obl.AZUROWY, obl.SKRZYDLA, obl.WSPORNIKI):
        zestaw(f"pojedyncza {szkielet}", parametry(l1, szkielet=szkielet, smuklosc=0.65, skret=0.35), mech.Mechanika())
        zestaw(f"Keen {szkielet}", parametry(l1, szkielet=szkielet, topologia=obl.KEEN, smuklosc=0.8), mech.Mechanika())
        na_rurze = szkielet in (obl.SKRZYDLA, obl.WSPORNIKI)
        zestaw(f"podwójna {szkielet}", parametry(l1, l5, szkielet=szkielet, obrot=125.0 if na_rurze else 45.0,
                                                 obnizenie=0.035), mech.Mechanika(mocowanie=mech.KROCIEC, oslona=True))
    zestaw("rowek wcięty LHCP", parametry(l1, rowek_wciety=True, prawoskretna=False), mech.Mechanika(szablony=True))
    zestaw("137 MHz w segmentach", parametry((137.5, 2), drut=6.0, segmenty=4), mech.Mechanika())
    zestaw("6 GHz", parametry((6000, 100), drut=0.5, promien_giecia=1.0, kabel=1.2), mech.Mechanika())


def krzywe_nad_reflektorem():
    gnss, l1 = (1387, 446), (1584.5, 51)
    for nazwa, topologia, pasmo, reszta in (
            ("helisa 1 ramię", obl.HELISA, l1, {}), ("helisa 4 ramiona", obl.HELISA, l1, dict(ramiona=4, zwoje=1.0, kat=18.0)),
            ("helisa stożkowa", obl.HELISA, l1, dict(stozek=0.7, zwoje=4.0)), ("helisa 433 MHz", obl.HELISA, (433, 5), dict(zwoje=3.0)),
            ("spirala 2 ramiona", obl.SPIRALA, gnss, dict(ramiona=2, zwoje=3.0)),
            ("spirala 4 ramiona", obl.SPIRALA, gnss, dict(ramiona=4, zwoje=1.0)),
            ("spirala bez reflektora", obl.SPIRALA, gnss, dict(ramiona=2, zwoje=2.0, reflektor=False)),
            ("spirala logarytmiczna", obl.SPIRALA, gnss, dict(ramiona=4, zwoje=0.9, rodzaj=krzywe.LOGARYTMICZNA, obwod_zewn=2.0))):
        for m in (mech.Mechanika(), mech.Mechanika(mocowanie=mech.GWINT_ZEWNETRZNY, komora=True)):
            zestaw(f"{nazwa}{' z komorą' * m.komora}",
                   parametry(pasmo, topologia=topologia, prawoskretna=not m.komora, krzywa=krzywe.Krzywa(**reszta)), m)


def podpory_omijaja_drut():
    """Z tych wymiarów w 0.3 wychodziła podpora przecinająca drut drugiej anteny."""
    pasma = (obl.Pasmo(1584.5, 51, dlugosc=1.11624, rozstrojenie=0.03371), obl.Pasmo(1189.5, 51, dlugosc=1.0782, rozstrojenie=0.02615))
    for kat in range(0, 180, 15):
        p = obl.Parametry(pasma, szkielet=obl.WSPORNIKI, smuklosc=0.575, skret=0.35, obnizenie=0.037, obrot=float(kat))
        if obl.uloz(obl.normalizuj(p)[0]).miesci_sie:
            zestaw(f"podpory, obrót {kat}°", p, mech.Mechanika())


def mocowania():
    for szkielet in (obl.WALEC, obl.WSPORNIKI):
        for rodzaj in mech.MOCOWANIA[1:]:
            for komora in (False, True):
                m = mech.Mechanika(mocowanie=rodzaj, komora=komora, gniazdo_sma=komora, oslona=not komora,
                                   uszczelka=not komora, odplyw=True, wylot_boczny=not komora, zacisk=True, probka=True)
                zestaw(f"{szkielet} {rodzaj}{' z komorą' * komora}", parametry((1584.5, 51), szkielet=szkielet), m)


def gwinty_pasuja():
    for gwint in gwinty.GWINTY.values():
        for wewnetrzny in (False, True):
            sprawdz(f"gwint {gwint.nazwa} {'wewn.' if wewnetrzny else 'zewn.'}", gwinty.bryla(gwint, 15, 0.3, wewnetrzny))
        trzpien, otwor = gwinty.bryla(gwint, 10, 0.3), gwinty.bryla(gwint, 10, 0.3, True)
        # Trzpień musi zmieścić się w wycięciu, inaczej para by się nie skręciła.
        wystaje = trzpien.cut(otwor).Volume
        _zapisz(f"gwint {gwint.nazwa}: para", wystaje < 0.01 * trzpien.Volume, f"wystaje {wystaje:.2f} mm³")


def eksport_bez_metalu():
    """Druty i reflektor nie mogą trafić do 3MF ani naszym przyciskiem, ani poleceniem FreeCAD-a."""
    p = parametry((1584.5, 51), topologia=obl.HELISA)
    projekt = obiekty.buduj(p, mech.Mechanika())
    do_druku = len(obiekty.drukowane(projekt))
    with tempfile.TemporaryDirectory() as katalog:
        plik = os.path.join(katalog, "wszystko.3mf")
        Mesh.export(projekt.Document.Objects, plik)
        for nazwa, sciezka in (("polecenie FreeCAD-a", plik), ("przycisk", obiekty.eksportuj_3mf(projekt, katalog)[0])):
            with zipfile.ZipFile(sciezka) as paczka:
                ile = paczka.read("3D/3dmodel.model").count(b"<object ")
            _zapisz(f"3MF bez metalu, {nazwa}", ile == do_druku, f"{ile} z {len(obiekty.czesci(projekt))} części")
    App.closeDocument(projekt.Document.Name)


eksport_bez_metalu()
gwinty_pasuja()
szkielety()
krzywe_nad_reflektorem()
podpory_omijaja_drut()
mocowania()
print(f"Błędów: {len(BLEDY)}", BLEDY)
