"""Zapis, ponowne otwarcie, przebudowa i pliki do druku, a na końcu projekty z prawdziwej wersji 1.3. Uruchamianie jak w sprawdz_konstrukcje.py."""
import json
import sys
import tempfile
from pathlib import Path

DOM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DOM))

import FreeCAD as App
import Mesh
from qfh_studio import konstrukcje as k, obiekty, obiekty_wifi, projekt_modulu as pm, wifi
from qfh_studio.konstrukcje import zapis

STOL = 220.1


def zbuduj(klucz, dol, gora, grupa=None, **zmiany):
    r = k.RODZINY[klucz]
    p = k.uzupelnij(r, {"dol": dol, "gora": gora, "dobierz": False, **zmiany})
    w, d, o = k.policz(r, p)
    q = k.zloz(r, p, w, d)
    dane = {**zapis.do_slownika(r, p, w, d, o), "zastosowanie": "", "pasmo": ""}
    return pm.zapisz(dane, r.NAZWA, q.czesci, ["wykaz"], grupa), q


def nowe(folder):
    grupa, q = zbuduj("biquad", 2400, 2483.5)
    ile = len(grupa.Wytworzone)
    grupa.Document.saveAs(str(folder / "model.FCStd"))
    nazwa = grupa.Name
    App.closeDocument(grupa.Document.Name)
    doc = App.openDocument(str(folder / "model.FCStd"))
    grupa = doc.getObject(nazwa)
    assert len(grupa.Wytworzone) == ile and len(pm.zlacza(grupa)) == 1
    r, p, w, d, o = zapis.ze_slownika(pm.odczytaj(grupa))
    assert r.KLUCZ == "biquad" and o.swr < 10
    sprawdz_pliki(grupa, folder)
    zbuduj("biquad", 2400, 2483.5, grupa, gniazdo="sma2", maszt=False)
    assert "2 otwory" in pm.zlacza(grupa)[0].Nazwa and not any("Maszt" in x.Label for x in grupa.Group)
    assert len(grupa.Group) == len(grupa.Wytworzone)
    App.closeDocument(doc.Name)
    print("ZAPIS OK", flush=True)


def sprawdz_pliki(grupa, folder):
    stl = pm.eksportuj_stl(grupa, folder)
    assert len(stl) == len({(x.Nazwa, round(x.Shape.Volume, 1)) for x in pm.drukowane(grupa)})
    for plik in stl:
        siatka = Mesh.Mesh(plik)
        ramka = siatka.BoundBox
        assert siatka.isSolid() and abs(ramka.ZMin) < 1e-3 and max(ramka.XLength, ramka.YLength) < STOL, plik
    assert Path(pm.eksportuj_3mf(grupa, folder)[0]).stat().st_size > 10_000
    assert Path(pm.eksportuj_step(grupa, folder)[0]).stat().st_size > 100_000


def stare():
    """Grupy z 1.3 oddają ustawienia, a dawne anteny z osobnych edytorów przebudowują się bez zmiany wymiarów."""
    doc = App.openDocument(str(DOM / "testy" / "dane" / "projekty_1_3.FCStd"))
    grupy = [o for o in doc.Objects if hasattr(o, "ProjektAnteny")]
    assert len(grupy) == 5
    for g in grupy:
        dane = json.loads(g.ProjektAnteny)
        assert pm.drukowane(g), g.Label
        if dane["id"] in k.RODZINY:
            p = zapis.z_dawnego(dane, 430, 440) if dane["id"] != "lpda" else zapis.z_dawnego(dane, 470, 694)
            assert p["drut"] > 0
            print(" ", g.Label, "->", k.RODZINY[dane["id"]].NAZWA, flush=True)
    for projekt in [o for o in doc.Objects if o.Name.startswith("Antena")]:
        if obiekty.jest_wifi(projekt):
            a, m = obiekty_wifi.odczytaj(projekt), obiekty.odczytaj_mechanike(projekt)
            obiekty_wifi.buduj(a, m, projekt)
            assert obiekty.zlacza(projekt), projekt.Label
            assert a.topologia in wifi.TOPOLOGIE
        else:
            p, m = obiekty.odczytaj(projekt), obiekty.odczytaj_mechanike(projekt)
            przed = {(o.Rodzaj, o.Numer, o.Segment): o.Shape.Volume for o in obiekty.drukowane(projekt) if o.Rodzaj != "komora"}
            obiekty.buduj(p, m, projekt=projekt)
            po = {(o.Rodzaj, o.Numer, o.Segment): o.Shape.Volume for o in obiekty.drukowane(projekt) if o.Rodzaj != "komora"}
            assert all(abs(po[x] - v) < 1e-3 * v for x, v in przed.items()), (projekt.Label, przed, po)
        print(" ", projekt.Label, "OK", flush=True)
    App.closeDocument(doc.Name)
    print("PROJEKTY Z 1.3 OK", flush=True)


with tempfile.TemporaryDirectory() as roboczy:
    nowe(Path(roboczy))
stare()
