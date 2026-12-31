"""Anteny z drutu na linkach: puszka z symetryzatorem i izolatory, które naprawdę trzymają drut.

Drut nie wisi na lutowaniu: zawraca na łuku w grubym uchu, a dopiero jego koniec idzie do śruby zaciskowej.
"""
from qfh_studio.jezyk import T

from math import atan2, cos, degrees, hypot, radians, sin

import Part

from . import bryly as b, wytrzymalosc
from .izolatory import Izolator
from .puszka import Puszka

NAJGRUBSZY_DRUT = 6.0
ZAPAS_NA_OCZKA = 200.0          # mm drutu na każde oczko i wyprowadzenie do zacisku
PEWNOSC = 2.0                   # tyle razy nośność ma przewyższać naciąg


def _obroc(ksztalt, y, z, kat):
    ksztalt.rotate(b.V(), b.X, kat)
    ksztalt.translate(b.V(0, y, z))
    return ksztalt


# --- Puszka --------------------------------------------------------------

def dodaj_puszke(q, z):
    rdzen = bool(q.dopasowanie.toroid)
    gniazdo = q.gniazdo if rdzen or not q.linia else None
    wiazka = bool(q.linia) and q.dopasowanie.kable > 1
    p = q.puszka = Puszka(z, q.d, gniazdo, max(q.kabel.srednica, q.przewod_w_skrzynce), rdzen, q.moc, q.p.get("pokrycie_w") == "tpu", wiazka)
    q.druk("Puszka zasilania z uszami", p.korpus(), T("PETG albo ASA, wypełnienie 100%, tylną ścianą do stołu"))
    q.druk("Pokrywa puszki", p.pokrywa(), T("PETG albo ASA, gładką stroną do stołu") + ("" if p.szczelna else "; " + T("brzeg uszczelnij silikonem")))
    for nazwa, s in p.sruby_pokrywy():
        q.dodaj(nazwa, s, "sruba", T("nierdzewna; na wylot, ściska warstwy druku") if p.moc.sruby else T("samogwintujący"))
    nazwa, sruby = p.zaciski()
    for s in sruby:
        q.dodaj(nazwa, s, "sruba", T("nierdzewna; zacisk drutu anteny, 2 podkładki, zewnętrzna szeroka Ø 15 mm"))
    if p.szczelna:
        _dodaj_uszczelki(q, p)
    if rdzen:
        q.druk("Docisk rdzenia", p.docisk())
        q.dodaj("Rdzeń FT240-43", p.rdzen(), "symetryzator", T("ferryt, Ø 61 × 35,6 × 12,7 mm"))
        q.dodaj("Uzwojenie symetryzatora", p.uzwojenie(), "symetryzator", opis_uzwojenia(q.dopasowanie))
        q.dodaj("Wkręt M3 × 10", p.wkret_docisku(), "sruba", T("samogwintujący"))
    if gniazdo:
        q.dodaj(f"Złącze {gniazdo.nazwa}", p.bryla_gniazda(), "zlacze", gniazdo.zrodlo)
        for w in p.wkrety_gniazda():
            q.dodaj("Wkręt M3 × 10" if gniazdo.otwor > 3 else "Wkręt 2 × 10", w, "sruba", T("samogwintujący"))
    if p.dlawik:
        q.dodaj(p.dlawik.nazwa, p.bryla_dlawika(), "zlacze", T("na kabel Ø {0:g}-{1:g} mm, z nakrętką; wymiary: {2}").format(p.dlawik.kabel_od, p.dlawik.kabel_do, p.dlawik.zrodlo))
    q.dodaj("Oczka i końcówki drutu", Part.makeCompound(p.oczka()), "metal", T("z tego samego drutu, wlicz w zapas"))
    dol = p.spod - gniazdo.grubosc - gniazdo.wtyk[1] if gniazdo else p.zd
    q.dodaj_kabel([(p.srodek_x, 0, dol), (p.srodek_x, 0, min(dol, p.spod) - 150)], T("50 Ω, w dół od puszki") if rdzen or not q.linia else "")
    return p


def _dodaj_uszczelki(q, p):
    q.druk("Uszczelka pokrywy TPU", p.uszczelka(), T("TPU 95A, wypełnienie 100%, płaskim spodem do stołu"))
    for u in p.uszczelki_zaciskow():
        q.druk("Uszczelka zacisku TPU", u, T("TPU 95A, pod szeroką podkładkę śruby M5"))
    if p.pierscien_gniazda:
        q.druk("Uszczelka gniazda TPU", p.uszczelka_gniazda(), T("TPU 95A, pod kołnierz gniazda"))
    elif p.gniazdo:
        q.uwagi.append(T("Pod tym gniazdem nie ma miejsca na drukowaną uszczelkę. Załóż O-ring z zestawu albo nałóż silikon bezkwasowy."))
    elif not p.dlawik:
        q.uwagi.append(T("Z puszki wychodzi wiązka kabli, a dławik uszczelnia tylko jeden. Zalej otwór silikonem bezkwasowym."))
    elif p.kabel < p.dlawik.kabel_od:
        q.uwagi.append(T("Kabel Ø {0:g} mm jest cieńszy, niż chwyta dławik M{1}. Załóż na niego koszulkę termokurczliwą, aż będzie miał co najmniej {2:g} mm.").format(p.kabel, p.dlawik.gwint, p.dlawik.kabel_od))
    q.uwagi.append(T("Uszczelka puszki jest policzona na 15% ścisku, ale szczelności nikt nie zmierzył. Zanim zawiesisz antenę, zamknij w puszce suchą chusteczkę i zanurz ją na 30 minut w wodzie."))


def opis_uzwojenia(d):
    a, c = d.toroid
    if d.klucz == "tor1":
        return T("{0} zwojów kabla RG-316 przewleczonych przez rdzeń").format(a)
    return T("{0} zwojów od kabla i osobno {1} zwojów od anteny, drut emaliowany 1 mm").format(a, c)


# --- Izolatory -----------------------------------------------------------

def _linka(q, izolator, y, z, kat):
    q.dodaj("Linka odciągowa", _obroc(izolator.bryla_linki(), y, z, kat), "nosnik",
            T("poliestrowa Ø {0:g} mm, długość według miejsca").format(izolator.linka.d), "izolator")


def dodaj_koniec(q, y, z, kat):
    """Izolator na końcu ramienia: zgięcie drutu wypada dokładnie w punkcie (y, z). Zwraca długość samej pętli."""
    k = Izolator(q.p.get("izolator", wytrzymalosc.JAJKO), q.d, 0.0, q.moc.stopien)
    wylot = k.poczatek - 3.0
    q.druk("Izolator końcowy", _obroc(k.bryla(), y, z, kat), _druk_izolatora(k))
    q.dodaj("Oczka i końcówki drutu", _obroc(k.drut.petla(wylot), y, z, kat), "metal", T("z tego samego drutu, wlicz w zapas"))
    _linka(q, k, y, z, kat)
    q.izolator = k
    return -k.drut.skret(wylot)


def dodaj_naroze(q, numer, y, z, sasiedzi):
    """Drut przechodzi łukiem przez izolator i sam się układa. Zwraca punkty drutu w tym narożu."""
    (y1, z1), (y2, z2) = [((a - y) / hypot(a - y, c - z), (c - z) / hypot(a - y, c - z)) for a, c in sasiedzi]
    kat = atan2(-z1 - z2, -y1 - y2)
    polkat = atan2(abs(y1 * z2 - z1 * y2), y1 * y2 + z1 * z2) / 2
    k = Izolator(q.p.get("izolator", wytrzymalosc.JAJKO), q.d, polkat, q.moc.stopien)
    # Łuk jest styczny do obu boków, więc jego szczyt leży trochę bliżej środka trójkąta niż samo naroże.
    cofniecie = k.promien * (1 / sin(polkat) - 1)
    y, z = y - cofniecie * cos(kat), z - cofniecie * sin(kat)
    q.druk(f"Izolator naroża {numer}", _obroc(k.bryla(), y, z, degrees(kat)), _druk_izolatora(k))
    _linka(q, k, y, z, degrees(kat))
    q.izolator = k
    punkty = [(0.0, y + a * cos(kat) - c * sin(kat), z + a * sin(kat) + c * cos(kat)) for a, c in k.drut.punkty()]
    do_pierwszego = hypot(punkty[0][1] - sasiedzi[0][0], punkty[0][2] - sasiedzi[0][1]) < hypot(punkty[-1][1] - sasiedzi[0][0], punkty[-1][2] - sasiedzi[0][1])
    return punkty if do_pierwszego else punkty[::-1]


def _druk_izolatora(k):
    jak = T("na sztorc, płaskim końcem do stołu") if k.ksztalt == wytrzymalosc.JAJKO else T("na leżąco, płaskim bokiem do stołu")
    return T("PETG albo ASA, wypełnienie 100%, {0}").format(jak)


# --- Całe anteny ---------------------------------------------------------

def _sprawdz(q):
    if q.d > NAJGRUBSZY_DRUT:
        raise ValueError(T("Antena tej wielkości wisi na linkach, więc potrzebuje drutu do Ø {0:g} mm. Zmniejsz średnicę drutu.").format(NAJGRUBSZY_DRUT))


def _drut(q, osie, dlugosc):
    x = q.zasilany
    q.dodaj(f"{x.znak} • {x.nazwa}", b.drut(osie, q.d), "metal",
            T("Ø {0:g} mm, {1} mm i {2:.0f} mm zapasu na każde oczko").format(q.d, dlugosc, ZAPAS_NA_OCZKA), os=(tuple(osie), q.d))


def _uwagi_o_sile(q, sila):
    """Szacunek, a nie próba wytrzymałości, i tak trzeba go podpisać."""
    q.sila = sila
    nosnosc = min(q.izolator.nosnosc, q.puszka.ucho.nosnosc)
    q.uwagi.append(T("Siły, szacunek: przy wietrze 108 km/h i zwisie {0:.0f}% drut ciągnie z siłą ok. {1:.0f} N, a izolatory i ucha w tej grubości trzymają na stałe ok. {2:.0f} N. To obliczenie dla pełnego wydruku, nie próba: przed zawieszeniem obciąż izolator na ziemi.").format(100 * wytrzymalosc.ZWIS, sila, nosnosc))
    if nosnosc < PEWNOSC * sila:
        q.uwagi.append(T("UWAGA: zapas wytrzymałości jest mniejszy niż {0:g} razy. Wybierz mocniejsze części albo grubszy drut, a linki zostaw z większym zwisem.").format(PEWNOSC))


def buduj_dipol(q, ramie, opadanie):
    _sprawdz(q)
    p = dodaj_puszke(q, 0.0)
    osie = []
    for zn in (1, -1):
        koniec = zn * ramie * cos(opadanie), -ramie * sin(opadanie)
        start = zn * p.poczatek_drutu, 0.0
        kat = degrees(atan2(koniec[1] - start[1], koniec[0] - start[0]))
        krotszy = dodaj_koniec(q, *koniec, kat)
        osie.append(((0.0, *start), (0.0, koniec[0] - krotszy * cos(radians(kat)), koniec[1] - krotszy * sin(radians(kat)))))
    _drut(q, osie, f"2 × {ramie:.0f}")
    _uwagi_o_sile(q, wytrzymalosc.naciag(2 * ramie * cos(opadanie), q.d, wytrzymalosc.CIEZAR_PUSZKI))


def buduj_delta(q, naroza):
    _sprawdz(q)
    z = naroza[0][1]
    p = dodaj_puszke(q, z)
    y0, luki = p.poczatek_drutu, []
    for i, (y, h) in enumerate(naroza):
        luki += dodaj_naroze(q, i + 1, y, h, (naroza[i - 1], naroza[(i + 1) % len(naroza)]))
    _drut(q, [((0.0, y0, z), *luki, (0.0, -y0, z))], f"{q.zasilany.dlugosc:.0f}")
    _uwagi_o_sile(q, wytrzymalosc.naciag(max(hypot(a[0] - c[0], a[1] - c[1]) for a, c in zip(naroza, naroza[1:])), q.d))
