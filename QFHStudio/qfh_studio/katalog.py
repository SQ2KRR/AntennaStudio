"""Pasma i rejestr modułów użytkownika. Skanowanie czyta tylko dane, nigdy kod."""
from qfh_studio.jezyk import T

import json
import re
import runpy
import tempfile
import zipfile
from math import isfinite
from pathlib import Path

from .konstrukcje import RODZINY as KONSTRUKCJE
from .konstrukcje.podstawy import Pole

FABRYKA = Path(__file__).resolve().parents[1] / 'biblioteki'
GNSS = 'Nawigacja satelitarna GNSS'
CZESCI = 'Części i moduły'
# Zakresy krótkofalarskie to plan IARU dla Regionu 1. O tym, co wolno nadawać, decyduje pozwolenie.
PASMA = {
    GNSS: {'RTK • L1 + L5 (dwie QFH)': (1164, 1610), 'GPS L1 / Galileo E1': (1559, 1591), 'GLONASS G1': (1598, 1606),
           'L2 / G2': (1215, 1255), 'L5 / E5a': (1164, 1189), 'BeiDou B1I': (1559, 1563)},
    'Wi-Fi': {'2,4 GHz': (2400, 2483.5), '5 GHz • kanały 36-64': (5150, 5350), '5 GHz • kanały 100-140': (5470, 5725)},
    'Bluetooth': {'2,4 GHz': (2400, 2483.5)},
    'Krótkofalarstwo': {
        '70 cm': (430, 440), '2 m': (144, 146), '23 cm': (1240, 1300), '13 cm': (2320, 2322), '6 cm': (5760, 5762), '4 m': (70, 70.5), '6 m': (50, 52),
        '10 m': (28, 29.7), '12 m': (24.89, 24.99), '15 m': (21, 21.45), '17 m': (18.068, 18.168), '20 m': (14, 14.35),
        '30 m': (10.1, 10.15), '40 m': (7, 7.2), '80 m': (3.5, 3.8)},
    'LoRa i ISM': {'433 MHz': (433.05, 434.79), '868 MHz': (863, 870)},
    'Telewizja cyfrowa DVB-T/T2': {'UHF': (470, 694), 'VHF III': (174, 230)},
    'Radiofonia FM': {'88-108 MHz': (88, 108)},
    'Lotnictwo AM': {'VHF': (118, 136.975)},
    'Radiofonia AM': {'Krótkie • 49 m': (5.9, 6.2)},
    'Satelity meteorologiczne': {'137 MHz': (136.5, 138.5)},
    CZESCI: {'Bez pasma': (435, 435)}}
# W tych zastosowaniach tylko się słucha, więc antena może być węższa od pasma: SWR nie zaszkodzi tu nadajnikowi.
ODBIORCZE = {'Radiofonia FM', 'Radiofonia AM', 'Telewizja cyfrowa DVB-T/T2', 'Lotnictwo AM', 'Satelity meteorologiczne'}
SILNIKI = {"python", "obejma", "krzyzak", "izolator"}
ZASTRZEZONE = ("f", "vf", "linia", "opor")      # te dane program dokłada sam
PLIKI_MODULU = ("manifest.json", "model.py", "README.md", "test_model.py")
NAJWIEKSZY_MODUL = 2_000_000    # bajtów po rozpakowaniu


# --- Odczyt --------------------------------------------------------------

def wczytaj(folder):
    """Sprawdzony manifest jednego modułu. Kod modułu uruchamia dopiero budowa modelu."""
    m = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    if m.get("silnik") in KONSTRUKCJE:
        raise ValueError(T("ta konstrukcja jest od wersji 2.0 w programie, z teorią i zasilaniem; własne ustawienia zapisz jako zestaw"))
    _sprawdz_opis(m, folder)
    for klucz, opis_pola in m["pola"].items():
        _sprawdz_pole(klucz, *opis_pola)
    _sprawdz_zgodnosc_z_wzorem(m, folder)
    m["folder"] = folder
    return _w_jezyku(m)


def _w_jezyku(m):
    """Moduły wbudowane mają opisy po polsku; cudzy moduł bez tłumaczenia pokazuje swój oryginał."""
    pola = {klucz: [T(x) if n in (0, 5) else x for n, x in enumerate(p)] for klucz, p in m["pola"].items()}
    return {**m, **{k: T(m[k]) for k in ("nazwa", "zrodlo", "zasilanie")}, "pola": pola}


def _sprawdz_opis(m, folder):
    if m["api"] != 1 or m["silnik"] not in SILNIKI or not re.fullmatch("[a-z][a-z0-9_]{1,48}", m["id"]):
        raise ValueError(T("Niezgodny identyfikator, silnik lub API"))
    for klucz in ("nazwa", "wersja", "zrodlo", "zasilanie"):
        if not isinstance(m[klucz], str) or not m[klucz].strip():
            raise ValueError(T("Puste pole {0}").format(klucz))
    if m["silnik"] == "python" and not (folder / "model.py").is_file():
        raise ValueError(T("Brak model.py"))


def _sprawdz_pole(klucz, opis, jednostka, od, do, domyslna, podpowiedz):
    if klucz in ZASTRZEZONE:
        raise ValueError(T("Pole zastrzeżone {0}").format(klucz))
    napisy = klucz.isidentifier() and klucz.isascii() and all(isinstance(x, str) for x in (opis, jednostka, podpowiedz)) and podpowiedz
    if not (napisy and all(isfinite(x) for x in (od, do, domyslna)) and od <= domyslna <= do):
        raise ValueError(T("Błąd pola {0}").format(klucz))


def _sprawdz_zgodnosc_z_wzorem(m, folder):
    """Odmiana wbudowanej części musi mieć te same pola, w tych samych jednostkach i w dopuszczonych granicach."""
    wzorce = [x for x in FABRYKA.glob(f"*/{m['silnik']}/manifest.json") if x.parent != folder]
    if not wzorce:
        return
    for klucz, (_, jednostka, od, do, *_) in json.loads(wzorce[0].read_text(encoding="utf-8"))["pola"].items():
        pole = m["pola"].get(klucz)
        if not pole or pole[1] != jednostka or pole[2] < od or pole[3] > do:
            raise ValueError(T("Brak lub niezgodny zakres pola {0}").format(klucz))


def pola(m):
    """Ustawienia modułu API 1 w tej samej postaci co pola anten."""
    lista = []
    for klucz, (opis, jednostka, od, do, domyslna, podpowiedz) in m["pola"].items():
        przelacznik = jednostka == "szt." and do == 1
        lista.append(Pole(klucz, opis, bool(domyslna) if przelacznik else domyslna, podpowiedz, "tak" if przelacznik else jednostka, od, do, T("Wymiary")))
    return tuple(lista)


def katalog(dom):
    """({identyfikator: manifest}, [opisy błędów]). Jeden zły moduł nie psuje pozostałych."""
    wyniki, bledy = {}, []
    for baza in (FABRYKA, dom):
        for plik in sorted(baza.glob("*/*/manifest.json")):
            try:
                m = wczytaj(plik.parent)
                if m["id"] in wyniki:
                    poprzedni = wyniki[m["id"]]
                    if poprzedni["folder"].is_relative_to(FABRYKA) and _ten_sam_modul(poprzedni, m):
                        # Moduł wcześniej doinstalowany przez użytkownika wszedł do pakietu.
                        # Nie usuwamy jego kopii i nie zgłaszamy fałszywego konfliktu.
                        continue
                    raise ValueError(T("Powtórzony identyfikator — pozostawiono pierwszą wersję; kopia na dysku bez zmian"))
                wyniki[m["id"]] = m
            except Exception as blad:
                bledy.append(f"{plik.parent.name}: {blad}")
    return wyniki, bledy


def _ten_sam_modul(a, b):
    """Tożsamość manifestu i wykonywanego kodu, niezależnie od dokumentacji."""
    if {k: v for k, v in a.items() if k != "folder"} != {k: v for k, v in b.items() if k != "folder"}:
        return False
    return a["silnik"] != "python" or (a["folder"] / "model.py").read_bytes() == (b["folder"] / "model.py").read_bytes()


# --- Instalacja ----------------------------------------------------------

def instaluj(plik, dom, zezwol=False):
    """Pakiet ma manifest w korzeniu. Wymiana następuje dopiero po sprawdzeniu całości."""
    baza = dom / "lokalne"
    baza.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=baza) as roboczy:
        folder = Path(roboczy) / "nowy"
        _rozpakuj(plik, folder)
        m = wczytaj(folder)
        _sprawdz_kod(m, folder, zezwol)
        zajety = katalog(dom)[0].get(m["id"])
        if zajety and zajety["folder"] != baza / m["id"]:
            raise ValueError(T("Identyfikator zajęty przez inny moduł"))
        _podstaw(folder, baza / m["id"], Path(roboczy) / "stary")
    return baza / m["id"]


def _rozpakuj(plik, folder):
    folder.mkdir()
    with zipfile.ZipFile(plik) as z:
        if sum(i.file_size for i in z.infolist()) > NAJWIEKSZY_MODUL:
            raise ValueError(T("Przekroczono limit 2 MB"))
        for nazwa in z.namelist():
            if nazwa not in PLIKI_MODULU:
                raise ValueError(T("Nieobsługiwany plik {0}").format(nazwa))
            (folder / nazwa).write_bytes(z.read(nazwa))


def _sprawdz_kod(m, folder, zezwol):
    if m["silnik"] != "python":
        return
    if not zezwol:
        raise PermissionError(T("Kod Python uzyska uprawnienia FreeCAD. Ufasz autorowi i chcesz zainstalować moduł?"))
    compile((folder / "model.py").read_bytes(), "model.py", "exec")


def _podstaw(nowy, cel, kopia):
    if cel.exists():
        cel.rename(kopia)
    try:
        nowy.rename(cel)
    except Exception:
        if kopia.exists():
            kopia.rename(cel)
        raise


def wykonaj(m, p):
    """(części, opis) modułu dla podanych ustawień."""
    if m["silnik"] == "python":
        return runpy.run_path(str(m["folder"] / "model.py"))["buduj"](p)
    # Import dopiero tutaj, bo reszta tego pliku działa bez FreeCAD-a.
    from .warsztat import buduj
    return buduj(m["silnik"], p)
