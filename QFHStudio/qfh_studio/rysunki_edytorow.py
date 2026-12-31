"""Komplet rysunków anten z osobnych edytorów: złożenie i złącze z brył dokumentu, a widoki, rozwinięcie i schemat z obliczeń."""
from qfh_studio.jezyk import T, znak

from . import geometria_wifi, mechanika as mech, obiekty, obiekty_wifi, obliczenia as obl, rysunki, wifi
from .konstrukcje import rysunki as arkusze
from .konstrukcje.bryly import Czesc
from .konstrukcje.zlacza import GNIAZDA
from .program import PODPIS

RODZAJE = {"druty": "metal", "reflektor": "blacha", "zlacze": "zlacze", "przewod": "kabel", "oring": "sruba", "oring_stopki": "sruba", "oring_gniazda": "sruba"}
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
    lista = _komplet(projekt, obl.NAZWY_ANTEN[p.topologia], T("{0} MHz   •   gabaryty w mm").format(pasma).replace(".", znak()), gniazdo, rysunki.dla_anteny(p))
    if m.stopka_m:
        talerz = mech._grubosc_talerza(m, mech.obrys_anteny(p))
        lista.insert(1, ("stopka", T("Połączenie szkieletu z talerzem"), lambda: przekroj_stopki(m, talerz)))
    return lista


def dla_wifi(projekt):
    a, m, _ = obiekty_wifi.przygotuj(obiekty_wifi.odczytaj(projekt), obiekty.odczytaj_mechanike(projekt))
    w_glowicy = geometria_wifi.klucz_gniazda(a) if geometria_wifi.ma_gniazdo(a) else ""
    gniazdo = w_glowicy or (m.gniazdo_typ if m.komora and m.gniazdo_sma else "")
    return _komplet(projekt, wifi.NAZWY[a.topologia], T("{0:g}-{1:g} MHz   •   gabaryty w mm").format(a.dol, a.gora).replace(".", znak()), gniazdo, rysunki.dla_wifi(a), bool(w_glowicy))


def przekroj_stopki(m, talerz=11.0):
    """Schemat osiowy połączenia szkieletu z talerzem. Gwint jest narysowany umownie; wymiary pochodzą z tej samej tabeli co bryły."""
    from . import teren
    g, zazebienie, r, k = teren.wymiary(m)
    d, nakretka = g.srednica, m.obrotowa
    dlugosc = teren.dlugosc_trzpienia(m, talerz)
    wewn, sznur = teren.oring(m.stopka_m)
    zwoje = teren.ZWOJE_NAKRETKI if nakretka else teren.ZWOJE
    rys = rysunki.Rysunek(960, 490)
    granat, stal, miedz, zielony = "#1e374e", "#769abc", "#a55621", "#157155"
    os_x, czolo, skala = 245, 190, min(7.0, 200 / (r + 4))

    def napis(x, y, tekst, rozmiar=16, kolor=granat):
        rys.tekst(x, y, tekst, rozmiar, kolor, "start")

    def wymiar(wzor, *liczby):
        return wzor.format(*liczby).replace(".", znak())

    def para(od, do, z, wysokosc, kolor):
        for x in (os_x - do * skala, os_x + od * skala):
            rys.prostokat(x, czolo + z * skala, (do - od) * skala, wysokosc * skala, kolor, "white", 0.5)

    napis(32, 40, T("QFH   /   Połączenie szkieletu z talerzem"), 24)
    napis(32, 69, T("Przekrój schematyczny   ·   wymiary w mm   ·   gwint prawy"), 14)
    para(k, r, -teren.KOLNIERZ, teren.KOLNIERZ, granat)             # kołnierz
    para(k, d / 2, 0, dlugosc, granat)                              # trzpień
    para(k, d / 2, -teren.KOLNIERZ - 7, 7, granat)                  # rura szkieletu nad kołnierzem
    para(d / 2 + 0.25, r + 8, 0, talerz if nakretka else dlugosc + 3, stal)
    if nakretka:
        para(d / 2, teren.promien_nakretki(m.stopka_m), talerz, zwoje * g.skok, miedz)
        napis(62, 382, T("Nakrętka od spodu talerza"), 16, miedz)
    else:
        napis(62, 382, T("Gwint w gnieździe talerza"), 16)
    for i in range(zwoje):
        z = czolo + skala * ((talerz if nakretka else 0) + i * g.skok)
        for strona in (-1, 1):
            x = os_x + strona * d * skala / 2
            rys.linia(x - strona * 4, z + 6, x + strona * 4, z, "white", 1.3)
    for strona in (-1, 1):
        rys.kolo(os_x + strona * (wewn + sznur) / 2 * skala, czolo + teren.ROWEK[1] * skala / 2, sznur * skala / 2, zielony, "white")
    rys.linia(os_x, 99, os_x, 363, "#a9b5c2", 1, "6,5")
    rys.wymiar_poziomy(os_x - k * skala, os_x + k * skala, 105, wymiar("Ø {0:g}", 2 * k))
    napis(475, 115, wymiar(T("M{0:g} × {1:g}    /    długość gwintu trzpienia {2:g}"), d, g.skok, dlugosc), 20)
    napis(475, 154, wymiar(T("Kołnierz Ø {0:g}   ·   kanał kabla Ø {1:g}"), 2 * r, 2 * k))
    napis(475, 188, wymiar(T("Luz gwintu na średnicy {0:.2f} mm"), m.luz_stopki))
    napis(475, 226, wymiar(T("O-ring {0:g} × {1:g}   ·   rowek {2:g} × {3:g}"), wewn, sznur, *teren.ROWEK), 17, zielony)
    kroki = (T("1. Przełóż wolny koniec przewodu przez talerz."), T("2. Osadź O-ring w czystym rowku."),
             T("3. Przytrzymaj szkielet i dokręć nakrętkę.") if nakretka else T("3. Wkręć szkielet, zanim podłączysz przewód."),
             T("4. Dopiero teraz podłącz przewód."))
    for i, krok in enumerate(kroki):
        napis(475, 273 + 32 * i, krok)
    napis(32, 454, T("Sprawdź pasowanie na próbce. Nie dokręcaj przez skrzydła ani przez drut anteny."), 15)
    return rys.svg()
