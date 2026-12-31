"""Dokumenty FCStd zapisane przez wydanie 11.0: otwarcie, zmiana jednego parametru, cofnięcie, przebudowa, zapis i ponowne otwarcie.

Uruchom w Pythonie FreeCAD-a z katalogiem dodatku na ścieżce, tak jak testy/polaczenia_freecad.py. Trwa około trzech minut.
Pliki w testy/dane/fcstd_11_0 powstały z kodu 11.0 bez żadnych zmian; projekty JSON obok, w testy/dane/json_1, są z tej samej paczki.
"""
import os
import tempfile
from dataclasses import asdict, replace
from pathlib import Path

import FreeCAD

from qfh_studio import obiekty as b, projekt_json as pj

DANE = Path(globals().get("__file__", "testy/stare_projekty_freecad.py")).resolve().parent / "dane"
# Objętości części w dokumentach 11.0, w mm³. Drut i części, których 12.0 nie zmienia, muszą po przebudowie wyjść takie same.
BEZ_ZMIAN = ("druty", "oslona", "uszczelka_oslony", "zlacze")
# Te części 12.0 buduje inaczej: kołnierz Ø 31 zamiast 28 i rowek pod O-ring 24 × 2 (szkielet, talerz), wybranie pod O-ring gniazda (komora).
ZMIENIONE = ("walec", "podstawa", "komora", "docisk", "przewod", "uszczelka_komory")


def projekt_w(dokument):
    return next(o for o in dokument.Objects if isinstance(getattr(o, "Proxy", None), b.Projekt))


def objetosci(projekt):
    return {c.Rodzaj: b.ksztalt_czesci(c).Volume for c in b.czesci(projekt)}


def rozne_ustawienia(a, c, sciezka=""):
    """Pola, którymi różnią się dwa zestawy ustawień. Dokument FCStd zapisuje liczby z 16 cyframi, stąd dopuszczalna różnica 1e-12."""
    wynik = []
    for klucz, x in a.items():
        y = c[klucz]
        if isinstance(x, dict):
            wynik += rozne_ustawienia(x, y, f"{sciezka}{klucz}.")
        elif isinstance(x, (list, tuple)) and x and isinstance(x[0], dict):
            for i, (u, v) in enumerate(zip(x, y)):
                wynik += rozne_ustawienia(u, v, f"{sciezka}{klucz}[{i}].")
        elif isinstance(x, float) and isinstance(y, (int, float)):
            if abs(x - y) > 1e-12 * max(1.0, abs(x)):
                wynik.append(f"{sciezka}{klucz}: {x!r} i {y!r}")
        elif x != y:
            wynik.append(f"{sciezka}{klucz}: {x!r} i {y!r}")
    return wynik


def ustawienia(p, m, s):
    return {"antena": asdict(p), "mechanika": asdict(m), "strojenie": asdict(s)}


def te_same(a, c, czesci=None):
    return all(abs(a[n] - c[n]) < 1e-6 * max(1.0, a[n]) for n in (czesci or a))


def proba(nazwa):
    dokument = FreeCAD.openDocument(str(DANE / "fcstd_11_0" / f"{nazwa}_11_0.FCStd"))
    projekt = projekt_w(dokument)
    z_11 = objetosci(projekt)
    p, m, s = b.odczytaj(projekt), b.odczytaj_mechanike(projekt), b.odczytaj_swobode(projekt)
    # 1. Dokument 11.0 daje te same ustawienia co projekt JSON z tej samej paczki; nowe pola mają wartości „jak w 11.0”.
    wzor = pj.wczytaj((DANE / "json_1" / f"{nazwa}.json").read_text(encoding="utf-8"))
    rozne = rozne_ustawienia(ustawienia(p, m, s), ustawienia(*wzor))
    assert not rozne, f"{nazwa}: dokument 11.0 i projekt JSON 11.0 dają różne ustawienia: {rozne}"
    assert (p.rura_scianka, m.jednoczesciowa) == (0.0, False)
    # 2. Zmiana jednego parametru i przebudowa.
    b.buduj(p, replace(m, oslona_luz=m.oslona_luz + 1.0), s, projekt)
    zmieniony = objetosci(projekt)
    assert abs(zmieniony["oslona"] - z_11["oslona"]) > 1.0, f"{nazwa}: większy odstęp osłony nie zmienił osłony"
    assert te_same(zmieniony, z_11, ("druty",)), f"{nazwa}: zmiana mechaniki zmieniła drut"
    # 3. Cofnij i ponów z historii dokumentu.
    cofniecie = "pominięte: dokument bez historii zmian"
    if dokument.UndoCount:
        dokument.undo()
        dokument.recompute()
        assert not rozne_ustawienia(asdict(b.odczytaj_mechanike(projekt)), asdict(m)), f"{nazwa}: cofnięcie nie przywróciło parametrów"
        dokument.redo()
        dokument.recompute()
        assert b.odczytaj_mechanike(projekt).oslona_luz == m.oslona_luz + 1.0, f"{nazwa}: ponowienie nie przywróciło zmiany"
        cofniecie = "cofnij i ponów przywracają parametry"
    # 4. Powrót do ustawień z pliku i porównanie z projektem zbudowanym od zera w osobnym dokumencie.
    b.buduj(p, m, s, projekt)
    przebudowany = objetosci(projekt)
    nowy_dokument = FreeCAD.newDocument("OdZera")
    od_zera = objetosci(b.buduj(p, m, s))
    FreeCAD.closeDocument(nowy_dokument.Name)
    assert sorted(przebudowany) == sorted(od_zera) and te_same(przebudowany, od_zera), f"{nazwa}: przebudowany dokument 11.0 różni się od projektu zbudowanego od zera"
    # 5. Względem brył zapisanych przez 11.0: drut i niezmieniane części te same, różnią się tylko części, które 12.0 buduje inaczej.
    assert te_same(z_11, przebudowany, [n for n in BEZ_ZMIAN if n in z_11]), f"{nazwa}: zmieniła się część, której 12.0 nie powinna ruszać"
    inne = sorted(n for n in z_11 if not te_same(z_11, przebudowany, (n,)))
    assert set(inne) <= set(ZMIENIONE), f"{nazwa}: nieoczekiwanie zmienione części {inne}"
    nowe = sorted(set(przebudowany) - set(z_11))
    # 6. Zapis, zamknięcie, otwarcie i ponowne przeliczenie.
    with tempfile.TemporaryDirectory() as folder:
        plik = os.path.join(folder, f"{nazwa}_12_0.FCStd")
        dokument.saveAs(plik)
        FreeCAD.closeDocument(dokument.Name)
        dokument = FreeCAD.openDocument(plik)
        projekt = projekt_w(dokument)
        dokument.recompute()
        po_otwarciu = ustawienia(b.odczytaj(projekt), b.odczytaj_mechanike(projekt), b.odczytaj_swobode(projekt))
        assert not rozne_ustawienia(po_otwarciu, ustawienia(p, m, s)), f"{nazwa}: po zapisie i otwarciu inne ustawienia"
        assert te_same(objetosci(projekt), przebudowany), f"{nazwa}: po zapisie i otwarciu inne bryły"
        zachowaj = os.environ.get("ZACHOWAJ")
        if zachowaj:
            dokument.saveAs(os.path.join(zachowaj, f"{nazwa}_12_0.FCStd"))
    FreeCAD.closeDocument(dokument.Name)
    print(f"OK  {nazwa} z 11.0: ustawienia jak w projekcie JSON 11.0; {cofniecie}; po przebudowie model jak zbudowany od zera; "
          f"bez zmian względem 11.0: {[n for n in BEZ_ZMIAN if n in z_11]}; zbudowane inaczej: {inne}; nowe części: {nowe}; zapis i ponowne otwarcie zgodne", flush=True)


for wzorzec in ("RTK_100", "Teren_100"):
    proba(wzorzec)
print("Dokumenty 11.0 otwierają się i przebudowują w 12.0.", flush=True)
