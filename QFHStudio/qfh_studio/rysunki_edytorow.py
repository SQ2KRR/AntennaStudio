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
    lista = _komplet(projekt, obl.NAZWY_ANTEN[p.topologia], T("{0} MHz   •   gabaryty w mm").format(pasma).replace(".", znak()), gniazdo, rysunki.dla_anteny(p))
    if m.stopka_m:
        lista.insert(1,("stopka","Stopka i uszczelnienie",lambda: przekroj_stopki(m)))
    return lista


def dla_wifi(projekt):
    a, m, _ = obiekty_wifi.przygotuj(obiekty_wifi.odczytaj(projekt), obiekty.odczytaj_mechanike(projekt))
    w_glowicy = geometria_wifi.klucz_gniazda(a) if geometria_wifi.ma_gniazdo(a) else ""
    gniazdo = w_glowicy or (m.gniazdo_typ if m.komora and m.gniazdo_sma else "")
    return _komplet(projekt, wifi.NAZWY[a.topologia], T("{0:g}-{1:g} MHz   •   gabaryty w mm").format(a.dol, a.gora).replace(".", znak()), gniazdo, rysunki.dla_wifi(a), bool(w_glowicy))


def przekroj_stopki(m):
    """Schemat osiowy. Na rysunku gwint przedstawiono umownie."""
    from .teren import wymiary
    g,h,r,k=wymiary(m)
    nakretka=m.obrotowa
    wys=11+6*g.skok if nakretka else h
    rys=rysunki.Rysunek(960,490)
    granat,stal,miedz,zielony="#1e374e","#769abc","#a55621","#157155"
    def napis(x,y,t,rozmiar=16,kolor=granat):
        rys.tekst(x,y,t,rozmiar,kolor,"start")
    napis(32,40,"QFH   /   Połączenie szkieletu z talerzem",24)
    napis(32,69,"Przekrój schematyczny   ·   wymiary w mm   ·   gwint prawy",14)
    d=g.srednica
    skala=7
    def para(od,do,z,wysokosc,kolor):
        for x in (245-do*skala,245+od*skala):
            rys.prostokat(x,190+z*skala,(do-od)*skala,wysokosc*skala,kolor,"white",0.5)
    para(k,r,-4,4,granat)
    para(k,d/2,0,wys,granat)
    para(k,d/2,-11,7,granat)
    para(d/2+0.25,28,0,11 if nakretka else wys+3,stal)
    if nakretka:
        para(d/2,r,11,5*g.skok,miedz)
        napis(62,382,"Nakrętka od spodu talerza",16,miedz)
    else:
        napis(62,382,"Gwint bezpośrednio w gnieździe",16)
    for i in range(5 if nakretka else 8):
        z=190+skala*((11 if nakretka else 0)+i*g.skok)
        for strona in (-1,1):
            x=245+strona*d*skala/2
            rys.linia(x-strona*4,z+6,x+strona*4,z,"white",1.3)
    for strona in (-1,1):
        rys.kolo(245+strona*(r-2)*skala,195.6,6,zielony,"white")
    rys.linia(245,99,245,363,"#a9b5c2",1,"6,5")
    rys.wymiar_poziomy(245-k*skala,245+k*skala,105,f"Ø {2*k:g}")
    napis(475,115,f"M{d:g} × {g.skok:g}    /    długość trzpienia {wys:g}",20)
    napis(475,154,f"Kołnierz Ø{2*r:g}   ·   przelot Ø{2*k:g}")
    napis(475,188,f"Luz promieniowy {m.luz_stopki:.2f} mm")
    napis(475,226,f"O-ring {2*r-6:g} × 2   ·   rowek 2,6 × 1,6",17,zielony)
    napis(475,273,"1. Przełóż wolny koniec przewodu przez talerz.")
    napis(475,305,"2. Osadź O-ring w czystym rowku.")
    napis(475,337,"3. Przytrzymaj formę i dokręć nakrętkę." if nakretka else "3. Wkręć szkielet bez skręcania przewodu.")
    napis(475,369,"4. Dopiero teraz podłącz przewód.")
    napis(32,454,"Sprawdź pasowanie na próbce. Nie dokręcaj przez skrzydła ani przez drut anteny.",15)
    return rys.svg()
