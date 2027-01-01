"""Dokumentacja zbudowanego projektu we wspólnym układzie dodatków SQ2KRR. Wymaga FreeCAD.

Pokazuje to, co stoi w dokumencie: części drukowane i metal z wykazem, a do tego kolejność składania i zasilanie,
które podaje panel danego rodzaju anteny. Rysunki wykonawcze drutów, wyniki obliczeń i strojenie zostają w kartach
„Rysunki” i „Wyniki”, bo tam powstają z obliczeń anteny, a nie z brył.
"""
from qfh_studio.jezyk import T

import Part

from . import dokumentacja_wspolna as wspolna
from . import obiekty, projekt_modulu
from .konstrukcje.widok import KOLORY
from .konstrukcje.wykaz import w_jezyku
from .program import NAZWA, WERSJA
from .raport import po_polsku

def _z_grupy(grupa):
    """Projekt z biblioteki konstrukcji: części drukowane mają bryłę, a metal, śruby i złącza kształt poglądowy.
    Jednakowe sztuki (osiem wkrętów) są jedną pozycją, tak jak w wykazie materiałów."""
    pozycje = {}
    for obiekt in grupa.Wytworzone:
        rodzaj = projekt_modulu.rodzaj(obiekt)
        ksztalt = obiekt.Shape if rodzaj == "druk" else getattr(obiekt, "Podglad", None)
        if ksztalt is None or ksztalt.isNull():
            continue
        pozycje.setdefault((getattr(obiekt, "Nazwa", obiekt.Label), rodzaj), []).append((ksztalt, getattr(obiekt, "Opis", "")))
    wynik = []
    for (nazwa, rodzaj), sztuki in pozycje.items():
        bryly = [k for k, _ in sztuki]
        pochodzenie = "druk" if rodzaj == "druk" else "istniejaca" if "poglądowo" in nazwa else "zakup"
        wynik.append(wspolna.Czesc(w_jezyku(nazwa), bryly[0] if len(bryly) == 1 else Part.makeCompound(bryly), projekt_modulu.KOLOR_DRUKU if rodzaj == "druk" else KOLORY.get(rodzaj, wspolna.SZARY),
                                   ilosc=len(bryly), pochodzenie=pochodzenie, uwagi=po_polsku(w_jezyku(sztuki[0][1])), wymiary=wspolna._wymiary(bryly[0])))
    return wynik


BARWY_METALU = {"druty": KOLORY["metal"], "reflektor": KOLORY["blacha"], "zlacze": KOLORY["zlacze"], "przewod": KOLORY["kabel"]}


def _z_lacza(projekt):
    """Antena z osobnym edytorem: części wskazują projekt łączem. Drukowane mają bryłę, a druty, blacha i złącza
    kształt poglądowy, tak jak w bibliotece konstrukcji. Pozycja bez żadnego kształtu zostaje tylko w wykazie."""
    wynik = []
    for c in obiekty.czesci(projekt):
        kupna = c.Rodzaj in obiekty.METALOWE
        ksztalt = c.Shape if "Shape" in c.PropertiesList else getattr(c, "Podglad", None)
        if ksztalt is None or ksztalt.isNull():
            continue
        barwa = BARWY_METALU.get(c.Rodzaj, wspolna.SZARY) if kupna else wspolna._kolor(c)
        wynik.append(wspolna.Czesc(c.Label, ksztalt, barwa, ilosc=1 if kupna else obiekty.ile_sztuk(c), pochodzenie="zakup" if kupna else "druk",
                                   wymiary=wspolna._wymiary(ksztalt)))
    return wynik


def _czesci(projekt):
    return _z_grupy(projekt) if hasattr(projekt, "Wytworzone") else _z_lacza(projekt)


def _wykaz(projekt):
    """Wykaz materiałów zapisany w projekcie przy budowie; anteny z osobnym edytorem mają go w karcie „Wyniki”."""
    wiersze = [(po_polsku(w),) for w in getattr(projekt, "Wykaz", []) if w.strip()]
    return [(T("Wykaz materiałów"), (T("Pozycja"),), wiersze)] if wiersze else []


def _zasilanie(zdania):
    """Podłączenie kabla w osobnej tabeli: to reguły, które trzeba mieć przed oczami przy lutowaniu, a nie kolejne czynności."""
    wiersze = [(str(n), po_polsku(zdanie)) for n, zdanie in enumerate(zdania, 1)]
    return [(T("Zasilanie i podłączenie kabla"), (T("Nr"), T("Co podłączyć")), wiersze)] if wiersze else []


def dokument(projekt, kroki=(), zasilanie=()):
    """`kroki` i `zasilanie` podaje panel: zna je instrukcja danego rodzaju anteny, a nie same bryły."""
    uwagi = [T("Rysunki wykonawcze drutów, wyniki obliczeń i strojenie są w kartach „Rysunki” i „Wyniki”. Ten dokument opisuje złożenie brył."),
             T("Antena nadawcza wymaga pomiaru dopasowania przed podaniem mocy. Wymiary z programu są punktem wyjścia do strojenia, a nie jego wynikiem.")]
    return wspolna.Dokument(tytul=projekt.Label, podtytul=f"{NAZWA} {WERSJA}", czesci=_czesci(projekt),
                            parametry=wspolna.parametry_obiektu(projekt, pomin=("ProjektAnteny", "Wykaz")), kroki=[po_polsku(k) for k in kroki],
                            tabele=_zasilanie(zasilanie) + _wykaz(projekt), uwagi=uwagi)
