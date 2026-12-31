"""Buduje paczkę modeli wydania przez prawdziwy panel: FCStd, JSON, STL, 3MF, STEP, rysunki, próbki i wykaz części.

Uruchom `freecad docs/zbuduj_paczke_modeli.py` (bez ekranu: pod xvfb-run) ze zmienną CEL wskazującą pusty katalog.
Każdy projekt jest potem zamykany, otwierany z pliku i budowany od nowa; dziennik `Kontrola_paczki.txt` mówi, czy wyszedł ten sam model.
Skrypt niczego nie mierzy na antenie: „sprawdzone w CAD” znaczy poprawne bryły, siatki, brak kolizji i zgodne wymiary drutu.
"""
import os
import shutil
import sys
import time
import traceback
from dataclasses import asdict, replace
from pathlib import Path

DOM = Path(__file__).resolve().parents[1] if "__file__" in globals() else Path(os.environ["DODATEK"])
sys.path.insert(0, str(DOM))
CEL = Path(os.environ["CEL"])
WZORCE = DOM / "qfh_studio" / "wzorce"
SPRAWDZONE = ("RTK_95", "RTK_100", "RTK_105", "Teren_95", "Teren_100", "Teren_105")
DO_STROJENIA = ("L1", "L5", "Helisa", "Pogodowa")
FOLDERY = {"probki": "0_Najpierw_probki_M20", "sprawdzone": "1_Sprawdzone_w_CAD", "strojenie": "2_Wzorce_do_strojenia"}

import FreeCAD as App  # noqa: E402
import Mesh  # noqa: E402

try:
    from PySide6 import QtCore, QtWidgets
except ImportError:
    from PySide2 import QtCore, QtWidgets

DZIENNIK = None


def napisz(*tekst):
    print(*tekst, file=DZIENNIK)


def zdarzenia(ile=10):
    for _ in range(ile):
        QtWidgets.QApplication.processEvents()
        time.sleep(0.01)


def zbuduj(panel, limit=600):
    panel.rozpocznij()
    poczatek = time.time()
    while panel.obliczenia_trwaja and time.time() - poczatek < limit:
        zdarzenia(1)
    zdarzenia()
    assert panel._projekt_istnieje(), panel.stan.text()


def stan(panel):
    return {"antena": asdict(panel.odczytaj()), "mechanika": asdict(panel.odczytaj_mechanike()), "strojenie": asdict(panel.odczytaj_swobode())}


def rozne(a, c, sciezka=""):
    """Pola, którymi różnią się dwa stany panelu. Dokument FCStd zapisuje liczby z 16 cyframi, stąd dopuszczalna różnica 1e-12."""
    wynik = []
    for klucz, x in a.items():
        y = c[klucz]
        if isinstance(x, dict):
            wynik += rozne(x, y, f"{sciezka}{klucz}.")
        elif isinstance(x, (list, tuple)) and x and isinstance(x[0], dict):
            for i, (u, v) in enumerate(zip(x, y)):
                wynik += rozne(u, v, f"{sciezka}{klucz}[{i}].")
        elif isinstance(x, float) and isinstance(y, (int, float)):
            if abs(x - y) > 1e-12 * max(1.0, abs(x)):
                wynik.append(f"{sciezka}{klucz}: {x!r} i {y!r}")
        elif x != y:
            wynik.append(f"{sciezka}{klucz}: {x!r} i {y!r}")
    return wynik


def objetosci(projekt):
    from qfh_studio import obiekty
    return {c.Rodzaj: obiekty.ksztalt_czesci(c).Volume for c in obiekty.czesci(projekt)}


def wykaz(projekt, folder, nazwa):
    """Tabela wszystkich części modelu z podziałem na druk sztywny, druk z TPU i części kupne."""
    from qfh_studio import obiekty
    grupy = {"Druk z tworzywa sztywnego (PETG albo ASA)": [], "Druk z TPU": [], "Do kupienia albo przygotowania": []}
    for czesc in obiekty.czesci(projekt):
        if czesc.Rodzaj in obiekty.METALOWE:
            grupy["Do kupienia albo przygotowania"].append((czesc.Label, ""))
        else:
            plik = f"STL/{obiekty._nazwa_pliku(projekt, czesc)}.stl"
            objetosc = f"{obiekty.ksztalt_czesci(czesc).Volume / 1000 * obiekty.ile_sztuk(czesc):.1f} cm³".replace(".", ",")
            grupy["Druk z TPU" if czesc.Rodzaj in obiekty.MIEKKIE else "Druk z tworzywa sztywnego (PETG albo ASA)"].append((czesc.Label, f"`{plik}`, {objetosc}"))
    wiersze = [f"# Wykaz części: {nazwa}", ""]
    for tytul, pozycje in grupy.items():
        wiersze += [f"## {tytul}", "", "| Część | Plik i objętość |", "|---|---|", *[f"| {a} | {b} |" for a, b in pozycje], ""]
    m = obiekty.odczytaj_mechanike(projekt)
    wiersze += ["## Drobne części złączne", "", "| Część | Sztuk | Uwagi |", "|---|---|---|",
                "| Wkręt do tworzywa 3 × 8 mm | 3 | osłona do talerza; dobierz długość na próbie |"]
    if m.komora:
        wiersze.append("| Wkręt do tworzywa 3 × 20 mm | 4 | talerz do komory; talerz ma 11 mm, otwór prowadzący w słupku 12 mm |")
    wiersze += ["", "Długości wkrętów to punkt startowy z wymiarów modelu. Sprawdź je na częściach przed dokręceniem.", ""]
    (folder / "Wykaz_czesci.md").write_text("\n".join(wiersze), encoding="utf-8")


def eksport(panel, folder, nazwa):
    from qfh_studio import obiekty, projekt_json as pj
    projekt = panel.projekt
    (folder / "STL").mkdir(parents=True)
    (folder / "Rysunki_i_raport").mkdir()
    dokument = projekt.Document
    dokument.saveAs(str(folder / f"{nazwa}.FCStd"))
    pj.zapisz_plik(folder / f"{nazwa}.json", panel.teren.tekst() + "\n")
    stl = obiekty.eksportuj_stl(projekt, str(folder / "STL"))
    obiekty.eksportuj_3mf(projekt, str(folder))
    obiekty.eksportuj_step(projekt, str(folder))
    panel._raport(str(folder / "Rysunki_i_raport"))
    wykaz(projekt, folder, nazwa)
    zle = [os.path.basename(x) for x in stl if not Mesh.Mesh(x).isSolid() or Mesh.Mesh(x).hasSelfIntersections()]
    assert not zle, f"{nazwa}: siatki z błędami: {zle}"
    return len(stl)


def model(panel, nazwa):
    """Buduje wzorzec przez panel, zapisuje komplet plików, a potem sprawdza go po ponownym otwarciu."""
    from qfh_studio import obiekty, projekt_json as pj
    poczatek = time.time()
    folder = CEL / FOLDERY["sprawdzone"] / nazwa
    App.newDocument(nazwa)
    panel.teren.wczytaj(WZORCE / f"{nazwa}.json")
    zdarzenia()
    zbuduj(panel)
    ile = eksport(panel, folder, nazwa)
    przed, zapisany = objetosci(panel.projekt), stan(panel)
    wymiary = pj.pomiar(obiekty.odczytaj(panel.projekt))
    App.closeDocument(panel.projekt.Document.Name)
    panel._nowy()
    # Ponowne otwarcie: projekt z pliku ma dać ten sam stan panelu, a przebudowa te same bryły.
    dokument = App.openDocument(str(folder / f"{nazwa}.FCStd"))
    projekt = next(o for o in dokument.Objects if isinstance(getattr(o, "Proxy", None), obiekty.Projekt))
    panel.otworz(projekt)
    zdarzenia()
    assert not rozne(stan(panel), zapisany), f"{nazwa}: po otwarciu panel pokazuje inne ustawienia: {rozne(stan(panel), zapisany)}"
    assert not panel.sprawdz_aktualnosc(), f"{nazwa}: otwarty projekt jest oznaczony jako nieaktualny"
    zbuduj(panel)
    po = objetosci(panel.projekt)
    roznice = {n: (round(przed[n], 3), round(po.get(n, 0), 3)) for n in przed if abs(przed[n] - po.get(n, 0)) > 1e-6 * max(1.0, przed[n])}
    assert not roznice and sorted(przed) == sorted(po), f"{nazwa}: po przebudowie z pliku inne bryły: {roznice}"
    App.closeDocument(dokument.Name)
    panel._nowy()
    napisz(f"OK  {nazwa}: wymiary drutu {wymiary} mm, {len(przed)} części, {ile} plików STL o zamkniętych siatkach; po zapisie, zamknięciu, otwarciu i przebudowie "
           f"te same ustawienia i objętości brył ({time.time() - poczatek:.0f} s)")
    return wymiary


def probki(panel):
    """Próbka trzpienia, nakrętki i gwintu do masztu: to drukuje się przed całą anteną."""
    from qfh_studio import obiekty, projekt_json as pj
    folder = CEL / FOLDERY["probki"]
    folder.mkdir(parents=True)
    App.newDocument("Probki")
    p, m, s = pj.wczytaj((WZORCE / "Teren_100.json").read_text(encoding="utf-8"))
    panel._nowy()
    panel.ustaw(p, replace(m, probka=True), s)
    panel.przyjmij_wymiary(p)
    zdarzenia()
    zbuduj(panel)
    nazwy = []
    for czesc in obiekty.czesci(panel.projekt):
        if czesc.Rodzaj.startswith("probka"):
            plik = folder / f"{czesc.Rodzaj}.stl"
            obiekty.siatka_do_druku(czesc).write(str(plik))
            assert Mesh.Mesh(str(plik)).isSolid(), f"próbka {czesc.Rodzaj}: siatka nie jest zamknięta"
            nazwy.append(f"{plik.name} ({czesc.Label})")
    App.closeDocument(panel.projekt.Document.Name)
    panel._nowy()
    napisz(f"OK  próbki pasowania: {', '.join(nazwy)}")


def wzorce_do_strojenia():
    folder = CEL / FOLDERY["strojenie"]
    folder.mkdir(parents=True)
    for nazwa in DO_STROJENIA:
        shutil.copy(WZORCE / f"{nazwa}.json", folder / f"{nazwa}.json")
    (folder / "CZYTAJ.md").write_text(
        "# Wzorce do strojenia\n\nTo punkty startowe, a nie sprawdzone anteny. Wczytaj plik przyciskiem **Wczytaj projekt JSON…** i kliknij **Zbuduj antenę**: "
        "program dobierze wymiary drutu w symulacji. Wynik symulacji dotyczy samego drutu w powietrzu i nie zastępuje pomiaru.\n\n"
        "Tych projektów nie budowano do tej paczki, więc nie ma tu brył ani plików do druku.\n", encoding="utf-8")
    napisz(f"OK  wzorce do strojenia: {', '.join(DO_STROJENIA)} (same projekty JSON, bez brył)")


CZYTAJ = """# Modele QFH RTK i Teren, {podpis}

Paczka powstała skryptem `docs/zbuduj_paczke_modeli.py` przez panel dodatku w FreeCAD {freecad}. Nikt tych części jeszcze nie wydrukował ani nie zmierzył.

## Co jest w środku

| Folder | Zawartość | Co o tym wiadomo |
|---|---|---|
| `0_Najpierw_probki_M20` | próbka trzpienia, próbka nakrętki, próbka gwintu do masztu | siatki zamknięte, gwint w siatce; **pasowanie wymaga wydruku** |
| `1_Sprawdzone_w_CAD` | sześć modeli: RTK i Teren w skali 95, 100 i 105% | bryły, siatki, kolizje, wymiary drutu i ponowne otwarcie sprawdzone w CAD; **bez wydruku i bez pomiaru RF** |
| `2_Wzorce_do_strojenia` | projekty JSON: L1, L5, helisa 2,4 GHz, QFH 137 MHz | punkty startowe; nie były budowane do tej paczki |

W folderze każdego modelu:

- `<model>.FCStd` – dokument FreeCAD-a, otwiera się po zainstalowaniu dodatku 12.0;
- `<model>.json` – projekt do wczytania przyciskiem **Wczytaj projekt JSON…**;
- `STL/` – każda drukowana część osobno; `QFH_do_druku.3mf` – części sztywne; `QFH_uszczelki_TPU.3mf` – uszczelki z TPU, osobno, bo to inny materiał;
- `QFH_zlozenie.step` – całe złożenie z drutami, do dalszego projektowania;
- `Wykaz_czesci.md` – co wydrukować, z czego i co kupić;
- `Rysunki_i_raport/` – rysunek złożeniowy, przekrój połączenia szkieletu z talerzem, druty do ucięcia i zgięcia, schemat zasilania, instrukcja PDF, wyniki symulacji.

Drutów, O-ringów, gniazda i kabla nie ma w plikach do druku.

**Nie mieszaj części z różnych folderów.** Wyjątek sprawdzony w CAD: szkielety 95% i 100% pasują do talerza, nakrętki i osłony modelu Teren_105 (opis w `RTK_TEREN.md`).

## Kolejność

1. Wydrukuj próbki z folderu `0_Najpierw_probki_M20` i przejdź etap 1 z `KARTA_WARSZTATOWA.md`.
2. Wybierz jeden model. Wydrukuj części według jego `Wykaz_czesci.md`: sztywne z PETG albo ASA, uszczelki z TPU.
3. Składaj według `Rysunki_i_raport/QFH_instrukcja.pdf` i rozdziału „Kolejność” w `RTK_TEREN.md`.
4. Wypełniaj `KARTA_WARSZTATOWA.md`: najpierw pusta komora i próba szczelności, potem kompletna antena, na końcu porównanie A–B–A.

## Wymiary drutu w modelach

| Model | Ø po zewnętrznej stronie drutu | Duża ramka | Mała ramka |
|---|---:|---:|---:|
{wymiary}

Wymiary w mm, wysokości ramek w osi drutu Ø 1,784 mm. Odczytane z gotowych modeli, nie z drutu.

`Kontrola_paczki.txt` to dziennik budowy. `wykaz_stl.txt` to jawny wykaz plików do druku; sprawdza go `testy/sprawdz_teren.py <folder paczki>`.
"""


def opis_paczki(wymiary):
    from qfh_studio.program import PODPIS
    wiersze = "\n".join(f"| {nazwa} | {d:g} | {h:g} | {l:g} |".replace(".", ",") for nazwa, (d, h, l) in wymiary.items())
    (CEL / "CZYTAJ.md").write_text(CZYTAJ.format(podpis=PODPIS, freecad=".".join(App.Version()[:3]), wymiary=wiersze), encoding="utf-8")
    for dokument in ("KARTA_WARSZTATOWA.md", "RTK_TEREN.md", "FORMAT_JSON.md"):
        shutil.copy(DOM / "docs" / dokument, CEL / dokument)


def calosc():
    global DZIENNIK
    CEL.mkdir(parents=True, exist_ok=True)
    DZIENNIK = open(CEL / "Kontrola_paczki.txt", "w", encoding="utf-8", buffering=1)
    try:
        from qfh_studio import panel as modul
        from qfh_studio.program import PODPIS
        napisz(f"{PODPIS}. FreeCAD {'.'.join(App.Version()[:3])}, Qt {QtCore.qVersion()}, Python {sys.version.split()[0]}.")
        panel = modul.pokaz()
        zdarzenia(30)
        panel.teren.pytaj = False
        probki(panel)
        wymiary = {nazwa: model(panel, nazwa) for nazwa in SPRAWDZONE}
        wzorce_do_strojenia()
        opis_paczki(wymiary)
        # Jawny wykaz plików do druku: testy/sprawdz_teren.py porównuje z nim zawartość paczki.
        (CEL / "wykaz_stl.txt").write_text("\n".join(sorted(p.relative_to(CEL).as_posix() for p in CEL.rglob("*.stl"))) + "\n", encoding="utf-8")
        napisz("PACZKA OK")
    except Exception:
        napisz(traceback.format_exc())
    finally:
        DZIENNIK.close()
        os._exit(0)


QtCore.QTimer.singleShot(3000, calosc)
