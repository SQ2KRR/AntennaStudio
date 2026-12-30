"""Komplet rysunków anten z osobnych edytorów: złożenie i złącze z brył dokumentu, a widoki, rozwinięcie i schemat z obliczeń."""
from qfh_studio.jezyk import T, znak

from . import geometria_wifi, obiekty, obiekty_wifi, obliczenia as obl, rysunki, wifi
from .konstrukcje import rysunki as arkusze
from .konstrukcje.bryly import Czesc
from .konstrukcje.zlacza import GNIAZDA
from .program import PODPIS

RODZAJE = {"druty": "metal", "reflektor": "blacha", "zlacze": "zlacze", "przewod": "kabel", "oring": "sruba"}
POMOCNICZE = ("szablon_", "para_", "probka", "zacisk", "slupek")      # stoją obok anteny, nie w niej
NAZWY = {"widoki": T("Widoki i wymiary drutów"), "rozwiniecie": T("Druty do ucięcia i zgięcia"), "schemat": T("Zasilanie, schemat połączeń")}
OPISY = {"metal": T("wymiary na rysunku drutów"), "blacha": T("szablon wiercenia w raporcie"), "druk": T("PETG albo ASA"), "kabel": T("od anteny do gniazda"), "sruba": T("część kupna")}


def _zestaw(projekt, tytul, podtytul):
    czesci = []
    for o in obiekty.czesci(projekt):
        ksztalt = obiekty.ksztalt_czesci(o)
        if o.Rodzaj.startswith(POMOCNICZE) or ksztalt.isNull():
            continue
        rodzaj = RODZAJE.get(o.Rodzaj, "druk")
        opis = "TPU" if o.Rodzaj in obiekty.MIEKKIE else OPISY.get(rodzaj, "")
        # Dwie anteny jedna w drugiej mają dwa gniazda w jednym obiekcie, a w wykazie mają być dwie sztuki.
        bryly = ksztalt.Solids if rodzaj == "zlacze" else [ksztalt]
        czesci += [Czesc(_nazwa_czesci(projekt, o), b, rodzaj, opis) for b in bryly]
    oslony = tuple(_nazwa_czesci(projekt, o) for o in obiekty.czesci(projekt) if o.Rodzaj == "oslona")
    return arkusze.Zestaw(tytul, podtytul, czesci, oslony)


def _nazwa_czesci(projekt, o):
    """Etykieta w drzewie miewa dopisany przez FreeCAD numer, a na rysunku ma być sama nazwa."""
    return obiekty._etykieta(projekt, o.Rodzaj, o.Numer, o.Segment)


def _komplet(projekt, tytul, podtytul, gniazdo, pozostale, w_srodku=False):
    """[(klucz, nazwa, funkcja bez argumentów oddająca SVG)]; bryły rysujemy dopiero na życzenie."""
    lista = [("zlozenie", T("Złożenie z wykazem części"), lambda: arkusze.zlozenie_zestawu(_zestaw(projekt, tytul, podtytul), PODPIS))]
    if gniazdo:
        lista.append(("zlacze", T("Złącze: miejsce i otwory"), lambda: arkusze.zlacze_zestawu(_zestaw(projekt, tytul, podtytul), GNIAZDA[gniazdo], w_srodku, PODPIS)))
    return lista + [(nazwa, _nazwa(nazwa), lambda svg=svg: svg) for nazwa, svg in pozostale]


def _nazwa(klucz):
    rodzaj, _, numer = klucz.partition("_")
    return NAZWY[rodzaj] + (T(", antena {0}").format(numer) if numer else "")


def dla_qfh(projekt):
    p, m, _ = obiekty.przygotuj(obiekty.odczytaj(projekt), obiekty.odczytaj_mechanike(projekt))
    pasma = T(" i ").join(f"{b.dol:g}-{b.gora:g}" for b in p.pasma)
    gniazdo = m.gniazdo_typ if m.komora and m.gniazdo_sma else ""
    return _komplet(projekt, obl.NAZWY_ANTEN[p.topologia], T("{0} MHz   •   gabaryty w mm").format(pasma).replace(".", znak()), gniazdo, rysunki.dla_anteny(p))


def dla_wifi(projekt):
    a, m, _ = obiekty_wifi.przygotuj(obiekty_wifi.odczytaj(projekt), obiekty.odczytaj_mechanike(projekt))
    w_glowicy = geometria_wifi.klucz_gniazda(a) if geometria_wifi.ma_gniazdo(a) else ""
    gniazdo = w_glowicy or (m.gniazdo_typ if m.komora and m.gniazdo_sma else "")
    return _komplet(projekt, wifi.NAZWY[a.topologia], T("{0:g}-{1:g} MHz   •   gabaryty w mm").format(a.dol, a.gora).replace(".", znak()), gniazdo, rysunki.dla_wifi(a), bool(w_glowicy))
