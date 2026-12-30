"""Stacja w rurze: poprawne bryły, kolizje, montaż, eksport, zapis. Uruchom w Pythonie FreeCAD-a.

freecadcmd testy/bryly_rury_freecad.py
"""

import os
import sys
import tempfile
from dataclasses import replace
from itertools import combinations

import FreeCAD as App
import Mesh
import MeshPart
import Part

try:
    KATALOG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
except NameError:       # uruchomienie przez exec()
    KATALOG = "/home/claude/QFHStudio"
sys.path.insert(0, KATALOG)
from qfh_studio import geometria_rury as geo, mechanika as mech, obiekty, obiekty_rury as stacja, obliczenia as obl, rura as rr  # noqa: E402

wyniki = []


def sprawdz(opis, prawda):
    wyniki.append(bool(prawda))
    if not prawda:
        print("BŁĄD:", opis, flush=True)


def sprawna(opis, bryla, ile=1):
    sprawdz(f"{opis}: {ile} poprawna bryła", len(bryla.Solids) == ile and bryla.isValid() and bryla.Volume > 0)
    try:
        szczelna = obiekty._szczelna_siatka(MeshPart, bryla).isSolid()
    except RuntimeError:
        szczelna = False
    sprawdz(f"{opis}: szczelna siatka", szczelna)


def czesci_rury(r):
    return {"rura": geo.rura(r), "sanki_esp": geo.sanki_esp(r), "sanki_gnss": geo.sanki_gnss(r), "siodlo": geo.siodlo(r),
            "elektronika": geo.elektronika(r)}


def bez_kolizji(opis, bryly):
    for (a, x), (b, y) in combinations(bryly.items(), 2):
        if x.BoundBox.intersect(y.BoundBox):
            wspolne = x.common(y).Volume
            sprawdz(f"{opis}: {a} wchodzi w {b} ({wspolne:.2f} mm³)", wspolne < 0.05)


def proba_wymiarow():
    zestawy = [rr.Rura(dlawik=d) for d in rr.DLAWIKI]
    zestawy += [rr.Rura(siodlo=False, zebra=0), rr.Rura(promien_wewn=33, scianka=2.6, zebra=16), rr.Rura(dlugosc=180, wysokosc_siodla=110),
                rr.Rura(promien_wewn=45, scianka=4, dol_plytek=50, plyta_sanek=2.6), rr.Rura(scianka=5, luz_sanek=0.4, pilot=2.5)]
    for r in zestawy:
        r, _ = rr.sprawdz(r)
        opis = f"{r.dlawik} R{r.promien_wewn:g} L{r.dlugosc:g} s{r.scianka:g}"
        bryly = czesci_rury(r)
        for nazwa in ("rura", "sanki_esp", "sanki_gnss", "siodlo"):
            sprawna(f"{opis} {nazwa}", bryly[nazwa])
        # Bryła, którą da się dalej ciąć w FreeCAD-zie: połówki muszą dać razem całość.
        polowa = Part.makeBox(200, 400, 700, App.Vector(0.37, -200, -300))
        razem = bryly["rura"].cut(polowa).Volume + bryly["rura"].common(polowa).Volume
        sprawdz(f"{opis}: rurę da się przeciąć", abs(razem / bryly["rura"].Volume - 1) < 1e-3)
        sprawna(f"{opis} próbka", geo.probka(r), 2)
        sprawna(f"{opis} głowica G 1/2", geo.glowica_uniwersalna(r.koniec))
        sprawna(f"{opis} uszczelka", geo.uszczelka(r.koniec))
        bez_kolizji(opis, bryly)


def proba_wsuwania():
    """Sanki z płytkami i wtykiem mają przejść przez całą rurę od góry, a nie tylko pasować na miejscu."""
    r, _ = rr.sprawdz(rr.Rura())
    bryly = czesci_rury(r)
    wsad = Part.makeCompound([bryly["sanki_esp"], bryly["sanki_gnss"], bryly["elektronika"]])
    for skok in (3, 15, 40, 70, 100):
        kopia = wsad.copy()
        kopia.translate(App.Vector(0, 0, skok))
        sprawdz(f"wsuwanie {skok} mm", kopia.common(bryly["rura"]).Volume < 0.05)
    # Próba kontrolna: ten sam pomiar musi wykryć wsad przesunięty w bok, inaczej zera nic nie znaczą.
    kopia = wsad.copy()
    kopia.translate(App.Vector(1.5, 0, 0.7))
    sprawdz("pomiar wykrywa kolizję", kopia.common(bryly["rura"]).Volume > 1)
    # Sanki muszą się opierać o obie głowice, ale mieć luz w osi.
    pudlo = bryly["sanki_esp"].BoundBox
    sprawdz("luz osiowy sanek", 0.2 <= pudlo.ZMin and pudlo.ZMax <= r.dlugosc - 0.2)


def proba_masztu():
    """Prosty maszt biegnie wzdłuż całej rury, a dławik z nakrętką i kablem musi go minąć."""
    for r in (rr.Rura(), rr.Rura(dlawik="PG13,5"), rr.Rura(promien_wewn=45, scianka=4, dol_plytek=50, plyta_sanek=2.6)):
        r, _ = rr.sprawdz(r)
        _, _, klucz = rr.DLAWIKI[r.dlawik]
        # Strona przeciwna do siodła; nakrętka sześciokątna z luzem na klucz, dalej łuk kabla.
        dlawik = Part.makeCylinder(klucz / 2 * 1.16 + 3, 60, App.Vector(0, r.lico + 0.1, r.wysokosc_dlawika), App.Vector(0, 1, 0))
        rura = geo.rura(r)
        sprawdz(f"{r.dlawik}: miejsce na dławik i klucz", dlawik.common(rura).Volume < 0.05)
        gniazdo = Part.makeCylinder(3, 20, App.Vector(0, r.promien_wewn - 2, r.wysokosc_dlawika), App.Vector(0, 1, 0))
        sprawdz(f"{r.dlawik}: otwór dławika jest naprzeciw siodła", gniazdo.common(rura).Volume < 0.05)
        for srednica in (25, 32, 48):
            maszt = Part.makeCylinder(srednica / 2, 600, App.Vector(0, -r.lico - 18.5 - srednica / 2 + 6, -200))
            sprawdz(f"maszt {srednica} mm mija rurę", maszt.common(rura).Volume < 0.05)
            sprawdz(f"maszt {srednica} mm mija dławik", maszt.common(dlawik).Volume == 0)


def _przewod(r, gora, strona):
    """Przewód 3,5 mm wychodzi z kanału głowicy w osi rury i skręca łukiem 8 mm na jedną ze stron sanek."""
    znak, z = (-1, r.dlugosc) if gora else (1, 0.0)
    luk, dlugosc = 8.0, 3.0
    poczatek, zakret = App.Vector(0, 0, z), App.Vector(0, 0, z + znak * dlugosc)
    srodek = App.Vector(0, strona * luk * (1 - 0.5 ** 0.5), zakret.z + znak * luk * 0.5 ** 0.5)
    koniec = App.Vector(0, strona * luk, zakret.z + znak * luk)
    os = Part.Wire([Part.makeLine(poczatek, zakret), Part.Arc(zakret, srodek, koniec).toShape(),
                    Part.makeLine(koniec, koniec + App.Vector(0, strona * 4, 0))])
    przekroj = Part.Wire(Part.makeCircle(1.75, poczatek, App.Vector(0, 0, znak)))
    return os.makePipeShell([przekroj], True, True)


def proba_przewodow():
    """Do wersji 7.2 płyty sanek zasłaniały kanał głowicy i przewodu anteny nie dało się wyprowadzić."""
    for r in (rr.Rura(), rr.Rura(dlugosc=180, wysokosc_siodla=110), rr.Rura(promien_wewn=45, scianka=4, dol_plytek=50, plyta_sanek=2.6)):
        r, _ = rr.sprawdz(r)
        przeszkody = [geo.sanki_esp(r), geo.sanki_gnss(r), geo.rura(r)]
        for gora in (True, False):
            for strona in (1, -1):
                przewod = _przewod(r, gora, strona)
                wspolne = sum(przewod.common(x).Volume for x in przeszkody)
                sprawdz(f"L{r.dlugosc:g} przewód {'górny' if gora else 'dolny'} w stronę {strona}: {wspolne:.1f} mm³", wspolne < 0.05)


def proba_polek():
    """Płytki leżą na podporach: przesunięte o 0,3 mm w stronę płyty muszą w nie wejść."""
    r, _ = rr.sprawdz(rr.Rura())
    e, g = rr.ESP, rr.GNSS
    esp = geo._pudlo(-e.szerokosc / 2, e.szerokosc / 2, r.plyta_sanek + e.pod_plytka, r.plyta_sanek + e.pod_plytka + e.laminat,
                     r.dol_plytek + e.wtyk_ipex, r.dol_plytek + e.wtyk_ipex + e.dlugosc)
    gnss = geo._pudlo(-g.szerokosc / 2, g.szerokosc / 2, -r.plyta_sanek - g.pod_plytka - g.laminat, -r.plyta_sanek - g.pod_plytka,
                      r.dol_plytek, r.dol_plytek + g.dlugosc)
    for nazwa, plytka, sanki, znak in (("ESP", esp, geo.sanki_esp(r), -1), ("GNSS", gnss, geo.sanki_gnss(r), 1)):
        plytka.translate(App.Vector(0, 0.3 * znak, 0))
        sprawdz(f"{nazwa} ma podparcie", plytka.common(sanki).Volume > 5)
        plytka.translate(App.Vector(0, -1.0 * znak, 0))
        sprawdz(f"{nazwa}: noski trzymają", nazwa == "GNSS" or plytka.common(sanki).Volume > 0.5)


def proba_oslony():
    """Ostrołuk: stała ścianka, żadnego nawisu ponad 45° i odstęp od drutu."""
    for p in (stacja.antena_gnss(), stacja.antena_wifi(), replace(stacja.antena_wifi(), smuklosc=0.4)):
        for luz in (3.0, 8.0):
            m = mech.Mechanika(mocowanie=mech.ZLACZE, oslona=True, oslona_ksztalt=mech.OSLONA_OSTROLUK, oslona_luz=luz)
            p2, m2, _ = obiekty.przygotuj(p, m)
            o = mech.obrys_anteny(p2)
            klosz = mech.oslona(m2, o)
            sprawna(f"ostrołuk {o.drut:.0f}/{luz:g}", klosz)
            druty = geometria_druty(p2)
            odstep = klosz.distToShape(druty)[0]
            sprawdz(f"odstęp drutu od ostrołuku {odstep:.1f} mm", odstep > 0.25 * luz)
            punkty = mech._profil_oslony(m2, o.drut + luz, o.wysokosc + luz, o.wysokosc, o.drut)
            nachylenia = [(z2 - z1) / max(r1 - r2, 1e-9) for (r1, z1), (r2, z2) in zip(punkty, punkty[1:-1])]
            sprawdz("nawis do 45°", min(nachylenia) > 0.95)


def geometria_druty(p):
    from qfh_studio import geometria
    return geometria.druty(p, obl.uloz(p), 0)


def proba_stacji():
    projekt, uwagi = stacja.buduj_stacje()
    sprawdz(f"stacja bez uwag {uwagi}", not uwagi)
    gorna, dolna = stacja.anteny(projekt)
    bryly, luzne = {}, ("probka_rury", "uszczelka_rury", "uszczelka_oslony")
    for x in (projekt, gorna, dolna):
        for c in obiekty.czesci(x):
            ksztalt = obiekty.ksztalt_czesci(c)
            sprawdz(f"{c.Label} poprawna", ksztalt.isValid() and not ksztalt.isNull())
            if c.Rodzaj not in luzne:
                bryly[c.Label] = ksztalt
    druty = [n for n in bryly if n.startswith("Druty")]
    # Druty w rowkach sprawdza regresja anten; tutaj liczy się reszta złożenia.
    bez_kolizji("stacja", {n: b for n, b in bryly.items() if n not in druty})
    for n in druty:
        inne = {k: b for k, b in bryly.items() if not k.startswith(("Druty", "Wsporniki"))}
        bez_kolizji("stacja", {n: bryly[n], **{k: b for k, b in inne.items() if bryly[n].BoundBox.intersect(b.BoundBox)}})
    sprawdz("antena GNSS nad rurą", min(bryly[n].BoundBox.ZMin for n in druty if "1164" in n) > projekt.RDlugosc)
    sprawdz("antena Wi-Fi pod rurą", max(bryly[n].BoundBox.ZMax for n in druty if "2442" in n) < 0)
    proba_szczelnosci(projekt, gorna, dolna)
    proba_zapisu(projekt)


def proba_szczelnosci(projekt, gorna, dolna):
    """Czoła rury i głowic stykają się na całym obwodzie po obu stronach uszczelki."""
    r = stacja.odczytaj(projekt)
    od, do, _ = r.koniec.rowek
    rura = obiekty.ksztalt_czesci(next(c for c in obiekty.czesci(projekt) if c.Rodzaj == "rura"))
    for antena, z, znak in ((gorna, r.dlugosc, 1), (dolna, 0.0, -1)):
        glowica = obiekty.ksztalt_czesci(next(c for c in obiekty.czesci(antena) if c.Rodzaj == "podstawa"))
        for promien in (od - 0.6, do + 0.8):
            obwod = Part.Wire(Part.makeCircle(promien, App.Vector(0, 0, z - 0.05 * znak)))
            sprawdz(f"czoło rury z={z:g} r={promien:g}", abs(obwod.common(rura).Length / obwod.Length - 1) < 1e-3)
            obwod.translate(App.Vector(0, 0, 0.1 * znak))
            sprawdz(f"czoło głowicy z={z:g} r={promien:g}", abs(obwod.common(glowica).Length / obwod.Length - 1) < 1e-3)
        for kat in rr.KATY_SRUB:
            x, y = geo.na_kole(r.koniec.promien_srub, kat)
            wkret = Part.makeCylinder(1.3, 9.9, App.Vector(x, y, z + znak * r.koniec.pod_lbem), App.Vector(0, 0, -znak))
            sprawdz(f"wkręt {kat} przechodzi na wylot", wkret.common(rura).Volume + wkret.common(glowica).Volume < 0.05)


def proba_zapisu(projekt):
    with tempfile.TemporaryDirectory() as katalog:
        stl, trojki, step = (f(projekt, katalog) for f in (stacja.eksportuj_stl, stacja.eksportuj_3mf, stacja.eksportuj_step))
        sprawdz("nazwy plików się nie powtarzają", len(set(stl + trojki)) == len(stl + trojki))
        for plik in stl:
            siatka = Mesh.Mesh(plik)
            sprawdz(f"{os.path.basename(plik)} szczelny i na stole", siatka.isSolid() and abs(siatka.BoundBox.ZMin) < 1e-3)
        sprawdz("bez metalu", not any(slowo in plik for plik in stl for slowo in ("druty", "elektronika")))
        sprawdz("STEP nie jest pusty", os.path.getsize(step[0]) > 10000)
        objetosci = {c.Label: obiekty.ksztalt_czesci(c).Volume for x in [projekt] + stacja.anteny(projekt) for c in obiekty.czesci(x)}
        plik = os.path.join(katalog, "stacja.FCStd")
        dokument, nazwa = projekt.Document, projekt.Name
        dokument.saveAs(plik)
        App.closeDocument(dokument.Name)
        dokument = App.openDocument(plik)
        projekt = dokument.getObject(nazwa)
        nowe = {c.Label: obiekty.ksztalt_czesci(c).Volume for x in [projekt] + stacja.anteny(projekt) for c in obiekty.czesci(x)}
        sprawdz("po odczycie ta sama stacja", nowe.keys() == objetosci.keys() and all(abs(nowe[k] / v - 1) < 1e-6 for k, v in objetosci.items()))
        proba_zmian(projekt)
        App.closeDocument(dokument.Name)


def _styki_ok(projekt):
    r = stacja.odczytaj(projekt)
    ok = True
    for antena, z, strona in ((projekt.AntenaGorna, r.dlugosc, "ZMin"), (projekt.AntenaDolna, 0.0, "ZMax")):
        if antena:
            glowica = obiekty.ksztalt_czesci(next(c for c in obiekty.czesci(antena) if c.Rodzaj == "podstawa"))
            ok = ok and abs(getattr(glowica.BoundBox, strona) - z) < 0.01
    return ok


def proba_zmian(projekt):
    """Zmiana rury przesuwa anteny, zmiana anteny jej głowicę; antenę można zdjąć i wrócić."""
    sprawdz("styki po odczycie", _styki_ok(projekt))
    gorna, dolna = projekt.AntenaGorna, projekt.AntenaDolna
    projekt, _ = stacja.buduj(replace(stacja.odczytaj(projekt), dlugosc=150, promien_wewn=31), gorna, dolna, projekt)
    sprawdz("styki po wydłużeniu rury", _styki_ok(projekt) and projekt.RDlugosc == 150)
    sprawdz("głowica zna nowy promień", rr.koniec_z_json(gorna.MRura).promien_wewn == 31)
    m = replace(obiekty.odczytaj_mechanike(dolna), oslona_luz=5.0)
    obiekty.buduj(obiekty.odczytaj(dolna), m, obiekty.odczytaj_swobode(dolna), dolna)
    sprawdz("styki po zmianie anteny", _styki_ok(projekt))
    projekt, _ = stacja.buduj(stacja.odczytaj(projekt), gorna, None, projekt)
    rodzaje = [c.Rodzaj for c in obiekty.czesci(projekt)]
    sprawdz("zamiast anteny głowica G 1/2", rodzaje.count("glowica_zlacza") == 1 and "Miejsce" not in dolna.PropertiesList)
    projekt, _ = stacja.buduj(stacja.odczytaj(projekt), gorna, dolna, projekt)
    sprawdz("powrót anteny", _styki_ok(projekt) and "glowica_zlacza" not in [c.Rodzaj for c in obiekty.czesci(projekt)])
    for zle in ((gorna, gorna), (projekt, None)):
        try:
            stacja.buduj(stacja.odczytaj(projekt), *zle, projekt)
            sprawdz("zła antena przeszła", False)
        except ValueError:
            sprawdz("zła antena odrzucona", projekt.AntenaGorna == gorna)


PROBY = {"wymiary": proba_wymiarow, "wsuwanie": proba_wsuwania, "maszt": proba_masztu, "przewody": proba_przewodow, "polki": proba_polek,
         "oslona": proba_oslony, "stacja": proba_stacji}
for nazwa_proby in os.environ.get("PROBY", ",".join(PROBY)).split(","):
    PROBY[nazwa_proby]()
    print(nazwa_proby, f"{sum(wyniki)}/{len(wyniki)}", flush=True)
print("RAZEM", f"{sum(wyniki)}/{len(wyniki)}")
