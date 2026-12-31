"""Terenowa puszka anten na linkach: szczelność zarysu, ścisk uszczelek i krawędzie. Uruchamianie jak w sprawdz_konstrukcje.py.

Szczelność sprawdzamy tak: po sklejeniu wszystkich części w środku ma zostać zamknięta pustka, z której nic nie prowadzi na zewnątrz.
To dowód, że żaden otwór nie omija uszczelki, a nie próba wodoszczelności wydruku.
"""
import itertools
import os
import sys
from math import pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import FreeCAD  # noqa: F401  uruchamia jądro CAD
import MeshPart
import Part
from qfh_studio.konstrukcje import bryly as b, krawedzie
from qfh_studio.konstrukcje.izolatory import Izolator
from qfh_studio.konstrukcje.puszka import DLAWIKI, Puszka, dlawik
from qfh_studio.konstrukcje.wytrzymalosc import IZOLATORY, STYLE, Moc
from qfh_studio.konstrukcje.zlacza import GNIAZDA

SCISK = 0.10, 0.25              # część objętości uszczelki, która ma się ugiąć
KABEL = 6.1


def wspolna(a, c):
    return sum(x.common(y).Volume for x in a.Solids for y in c.Solids if x.BoundBox.intersect(y.BoundBox))


def czesci_szczelne(p):
    """Wszystko, co zamyka wnękę."""
    czesci = [p.korpus(), p.pokrywa(), *p.zaciski()[1]]
    if p.gniazdo:
        czesci.append(p.bryla_gniazda())
        if p.gniazdo.na_nakretke:
            # Szparę wokół gwintu wypełnia O-ring z zestawu.
            czesci.append(p._w_dnie(b.wzdluz_x(p.gniazdo.klucz_nakretki / 2, -0.5, 0.5)))
    else:
        # Kabel wypełnia dławik.
        czesci += [p.bryla_dlawika(), p._w_dnie(b.wzdluz_x(p.kabel / 2 + 0.05, -20, 5)), p._w_dnie(b.wzdluz_x(p.dlawik.klucz / 2, -0.5, 0.5))]
    return czesci


def zamknieta_pustka(p):
    czesci = czesci_szczelne(p)
    calosc = czesci[0].fuse(czesci[1:])
    srodek = b.V(p.dno + 1.0, 30.0, p.zd + 3.0)
    return any(Part.Solid(s).isInside(srodek, 1e-3, False) for s in _wewnetrzne(calosc))


def _wewnetrzne(calosc):
    najwieksza = max(calosc.Solids, key=lambda s: s.BoundBox.DiagonalLength)
    powloki = sorted(najwieksza.Shells, key=lambda s: s.BoundBox.DiagonalLength)
    return [s if Part.Solid(s).Volume > 0 else s.reversed() for s in powloki[:-1]]


def sprawdz_szczelnosc():
    for stopien, (styl, _), zlacze in itertools.product(range(3), STYLE, ("uhf4", "sma4", "bnc", "")):
        p = Puszka(0.0, 2.26, GNIAZDA.get(zlacze), KABEL, True, Moc(stopien, styl))
        assert zamknieta_pustka(p), (stopien, styl, zlacze, "woda ma którędy wejść")
    otwarta = Puszka(0.0, 2.26, GNIAZDA["uhf4"], KABEL, True, Moc(1), szczelna=False)
    assert not zamknieta_pustka(otwarta), "puszka bez uszczelki ma mieć odpływ, a próba go nie widzi"


def sprawdz_uszczelki():
    for stopien in range(3):
        p = Puszka(0.0, 2.26, GNIAZDA["n4"], KABEL, True, Moc(stopien))
        korpus, sruby = p.korpus(), Part.makeCompound(p.zaciski()[1])
        for nazwa, u, dociska in (("pokrywy", p.uszczelka(), p.pokrywa()), ("gniazda", p.uszczelka_gniazda(), p.bryla_gniazda()), *(("zacisku", x, sruby) for x in p.uszczelki_zaciskow())):
            assert b.poprawna(u) and len(u.Solids) == 1, (stopien, nazwa)
            assert wspolna(korpus, u) < 0.02, (stopien, nazwa, "nie mieści się w swoim rowku")
            czesc = wspolna(dociska, u) / u.Volume
            assert SCISK[0] < czesc < SCISK[1] or nazwa == "pokrywy" and 0.05 < czesc < SCISK[1], (stopien, nazwa, czesc)


def sprawdz_sruby():
    for stopien, (styl, _) in itertools.product(range(3), STYLE):
        p = Puszka(0.0, 2.26, GNIAZDA["uhf4"], KABEL, True, Moc(stopien, styl))
        miejsca = [(y, z) for y, z, _ in p.sruby()]
        # Dalej niż co 50 mm pokrywa 5 mm ugina się bardziej, niż wybacza uszczelka.
        for y, z in miejsca:
            sasiednie = sorted(((y - a) ** 2 + (z - c) ** 2) ** 0.5 for a, c in miejsca)
            assert sasiednie[1] < 50.0, (stopien, styl, y, z)
        luzne = p.pokrywa()
        for _, sruba in p.sruby_pokrywy():
            assert wspolna(luzne, sruba) < 0.02, (stopien, styl, "śruba nie wchodzi w pokrywę")


def sprawdz_dlawiki():
    assert [dlawik(x).gwint for x in (2.5, 6.1, 10.0, 10.3)] == [12, 12, 16, 20] and dlawik(20.0) is None
    assert all(x.kabel_od < x.kabel_do < x.gwint for x in DLAWIKI)


def sprawdz_krawedzie():
    kostka = Part.makeBox(20, 30, 40)
    gladka = krawedzie.zlagodz(kostka)
    promienie = {round(s.Surface.Radius, 3) for s in gladka.Faces if isinstance(s.Surface, Part.Cylinder)}
    assert promienie == {krawedzie.PROMIEN}, promienie
    # Ręcznie: cztery naroża (1 − π/4)·2,5²·20 mm oraz dwie fazy o przekroju 0,72 mm², których środek ciężkości biegnie 0,4 mm od brzegu.
    ubylo = kostka.Volume - gladka.Volume
    assert abs(ubylo - 107.3 - 2 * 0.72 * (120 + 2 * pi * 2.1)) < 0.1, ubylo
    for nazwa, bryla, os_warstw in _trudne_ksztalty():
        gladka = krawedzie.zlagodz(bryla, os_warstw)
        assert gladka.isValid() and len(gladka.Solids) == 1 and len(gladka.Faces) > len(bryla.Faces), (nazwa, "bez obróbki")
        assert all(abs(a - c) < 1e-6 for a, c in zip(_wymiary(gladka), _wymiary(bryla))), (nazwa, "obróbka nie może zmieniać wymiarów")
        siatka = MeshPart.meshFromShape(Shape=gladka, LinearDeflection=0.05, AngularDeflection=0.3)
        assert siatka.isSolid() and not siatka.hasSelfIntersections(), (nazwa, "siatka do druku przecina sama siebie")


def _wymiary(bryla):
    return [getattr(bryla.BoundBox, q) for q in ("XMin", "XMax", "YMin", "YMax", "ZMin", "ZMax")]


def _trudne_ksztalty():
    """Wśród nich krzyż z tarczami: na takim zarysie zaokrąglanie z OpenCASCADE zamykało cały program."""
    blok, walec = b.srodkowy, b.wzdluz_x
    tarcze = [walec(14, -5, 1), *(walec(9, -5, 1, *q) for q in ((90, 90), (90, -90), (-90, 90), (-90, -90)))]
    ramiona = []
    for kat in (45, 135):
        ramie = blok((-5, 1), 0, 0, 2 * 90 * 2 ** 0.5, 8)
        ramie.rotate(b.V(), b.X, kat)
        ramiona.append(ramie)
    yield "krzyż", tarcze[0].fuse([*tarcze[1:], *ramiona, blok((-10, 0), 0, 0, 19.6, 19.6), walec(4, -10, 1, 13, 9)]).removeSplitter(), b.X
    yield "schodek", blok((0, 20), 0, 0, 30, 40).fuse(blok((0, 8), 30, 0, 40, 40)).removeSplitter(), b.X
    yield "ucho", walec(12, 0, 20).fuse(blok((0, 20), 0, 20, 10, 40)).removeSplitter(), b.X
    yield "ramka", blok((0, 10), 0, 0, 60, 60).cut(blok((-1, 11), 0, 0, 40, 40)), b.X
    yield "walec", Part.makeCylinder(10, 30), b.Z
    # Szyjka szerokości dwóch faz: brzegi po odsunięciu schodzą się w jedną linię.
    yield "szyjka", walec(12, 0, 10).fuse([walec(12, 0, 10, 40), blok((0, 10), 20, 0, 40, 2 * krawedzie.FAZA)]).removeSplitter(), b.X


def sprawdz_izolatory():
    """Lejek na wylocie: przy powierzchni otwór ma być szerszy niż sam kanał, inaczej krawędź przecina drut."""
    for (ksztalt, _), stopien, d in itertools.product(IZOLATORY, range(3), (1.0, 2.26, 6.0)):
        k = Izolator(ksztalt, d, 0.0, stopien)
        bryla = k.bryla()
        assert b.poprawna(bryla) and len(bryla.Solids) == 1, (ksztalt, stopien, d)
        z = k.promien + k.drut.r + 0.25
        y = k.drut.srodek - k.drut.wyjscie(k._glowy[0]) + 0.6
        assert not bryla.isInside(b.V(0, y, z), 1e-3, True), (ksztalt, stopien, d, "ostry wylot")


if __name__ == "__main__":
    for proba in (sprawdz_dlawiki, sprawdz_krawedzie, sprawdz_izolatory, sprawdz_uszczelki, sprawdz_sruby, sprawdz_szczelnosc):
        if os.environ.get("PROBY", proba.__name__).find(proba.__name__) < 0:
            continue
        proba()
        print(f"{proba.__name__}: OK", flush=True)
