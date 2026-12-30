"""Rysunki wykonawcze w SVG: widoki osi drutów, rozwinięcie do cięcia i schemat połączeń. Bez FreeCAD-a.

Widoki pokazują prawdziwe krzywe przestrzenne z modelu, a nie płaską pętlę. Rozwinięcie to wyprostowany drut.
"""
from qfh_studio.jezyk import T, znak

from math import cos, radians, sin

import numpy as np

from . import druty, obliczenia as obl, wifi

BARWY = ("#C2571A", "#2F6DB5", "#7A3E9D", "#2E8B57", "#B03060", "#8A6D00", "#006D77", "#5A5A5A")
CIEMNY, SZARY, JASNY = "#1D2228", "#69727D", "#C9CFD6"
CZCIONKA = 'font-family="DejaVu Sans, Arial, sans-serif"'


def _liczba(x, miejsca=1):
    return f"{x:.{miejsca}f}".replace(".", znak())


class Rysunek:
    def __init__(self, szerokosc, wysokosc):
        self.w, self.h, self.elementy = szerokosc, wysokosc, []

    def linia(self, x1, y1, x2, y2, kolor=CIEMNY, grubosc=1.2, kreski=""):
        kreskowanie = f' stroke-dasharray="{kreski}"' if kreski else ""
        self.elementy.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{kolor}" '
                             f'stroke-width="{grubosc}"{kreskowanie}/>')

    def lamana(self, punkty, kolor, grubosc=2.2):
        opis = " ".join(f"{x:.2f},{y:.2f}" for x, y in punkty)
        self.elementy.append(f'<polyline points="{opis}" fill="none" stroke="{kolor}" stroke-width="{grubosc}" '
                             'stroke-linejoin="round" stroke-linecap="round"/>')

    def kolo(self, x, y, r, wypelnienie="none", kolor=CIEMNY, grubosc=1.2):
        self.elementy.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{wypelnienie}" stroke="{kolor}" stroke-width="{grubosc}"/>')

    def prostokat(self, x, y, w, h, wypelnienie="none", kolor=CIEMNY, grubosc=1.2):
        self.elementy.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{wypelnienie}" '
                             f'stroke="{kolor}" stroke-width="{grubosc}"/>')

    def tekst(self, x, y, napis, rozmiar=13, kolor=CIEMNY, kotwica="middle", grubo=False):
        napis = str(napis).replace("&", "&amp;").replace("<", "&lt;")
        self.elementy.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{rozmiar}" fill="{kolor}" text-anchor="{kotwica}" '
                             f'{CZCIONKA}{" font-weight=" + chr(34) + "bold" + chr(34) if grubo else ""}>{napis}</text>')

    def wymiar_poziomy(self, x1, x2, y, napis):
        for x, znak in ((x1, 1), (x2, -1)):
            self.linia(x, y - 6, x, y + 6, SZARY, 0.9)
            self.lamana([(x + znak * 6, y - 3), (x, y), (x + znak * 6, y + 3)], SZARY, 0.9)
        self.linia(x1, y, x2, y, SZARY, 0.9)
        self.tekst((x1 + x2) / 2, y - 5, napis, 12)

    def wymiar_pionowy(self, x, y1, y2, napis):
        for y, znak in ((y1, 1), (y2, -1)):
            self.linia(x - 6, y, x + 6, y, SZARY, 0.9)
            self.lamana([(x - 3, y + znak * 6), (x, y), (x + 3, y + znak * 6)], SZARY, 0.9)
        self.linia(x, y1, x, y2, SZARY, 0.9)
        self.tekst(x + 9, (y1 + y2) / 2 + 4, napis, 12, kotwica="start")

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">'
                f'<rect width="{self.w}" height="{self.h}" fill="#FFFFFF"/>{"".join(self.elementy)}</svg>\n')


# --- Widoki --------------------------------------------------------------

def _rzut(q, widok):
    """Współrzędne na rysunku; y rośnie w dół."""
    x, y, z = q.T
    if widok == "góra":
        return np.c_[x, -y]
    if widok == "bok":
        return np.c_[x, -z]
    return np.c_[(x - y) * cos(radians(30)), -z + (x + y) * sin(radians(30))]


def widoki(krzywe, tytul, skretnosc=""):
    """Z góry, z boku i izometrycznie, w jednej skali; `krzywe`: [(znak, punkty)]."""
    r = Rysunek(980, 430)
    r.tekst(20, 26, tytul, 16, kotwica="start", grubo=True)
    rzuty = {w: [(znak, _rzut(q, w)) for znak, q in krzywe] for w in (T("góra"), "bok", "izometria")}
    ramki = {w: (np.vstack([q for _, q in lista]).min(0), np.vstack([q for _, q in lista]).max(0)) for w, lista in rzuty.items()}
    skala = min(min(235 / max(b[0] - a[0], 1), 270 / max(b[1] - a[1], 1)) for a, b in ramki.values())
    for n, (widok, opis) in enumerate(((T("góra"), T("Widok z góry")), ("bok", T("Widok z boku")), ("izometria", T("Izometria")))):
        a, b = ramki[widok]
        srodek = np.array([165 + 320 * n, 215.0])
        def na_kartke(q):
            return (q - (a + b) / 2) * skala + srodek
        r.tekst(srodek[0], 58, opis, 13, SZARY)
        for k, (znak, q) in enumerate(rzuty[widok]):
            r.lamana(na_kartke(q), BARWY[k % len(BARWY)])
        if widok == "góra":
            _opisy_ramion(r, rzuty[widok], na_kartke, srodek)
        lewy, prawy = na_kartke(a), na_kartke(b)
        if widok != "izometria":
            # W widoku z góry wymiar schodzi niżej, żeby minąć opisy ramion.
            r.wymiar_poziomy(lewy[0], prawy[0], prawy[1] + (46 if widok == "góra" else 28), T("{0} mm w osi").format(_liczba(b[0] - a[0])))
        if widok == "bok":
            r.wymiar_pionowy(prawy[0] + 14, lewy[1], prawy[1], f"{_liczba(b[1] - a[1])}")
            _wymiar_malej_petli(r, rzuty[widok], na_kartke, prawy[0] + 62)
    for k, (znak, _) in enumerate(krzywe):
        r.linia(20 + 90 * k, 412, 42 + 90 * k, 412, BARWY[k % len(BARWY)], 3)
        r.tekst(48 + 90 * k, 417, znak, 13, kotwica="start")
    if skretnosc:
        r.tekst(960, 26, skretnosc, 13, SZARY, "end")
    return r.svg()


def _wymiar_malej_petli(r, rzuty, na_kartke, x):
    mala = [q for znak, q in rzuty if znak.startswith("B")]
    if mala:
        a, b = np.vstack(mala).min(0), np.vstack(mala).max(0)
        r.wymiar_pionowy(x, na_kartke(a)[1], na_kartke(b)[1], f"{_liczba(b[1] - a[1])} (B)")


def _opisy_ramion(r, rzuty, na_kartke, srodek):
    """Znak stoi przy końcu górnego ramienia, czyli tam, gdzie drut schodzi z osi na walec."""
    for k, (znak, q) in enumerate(rzuty):
        daleko = int(np.argmax(np.linalg.norm(q, axis=1) > 0.93 * np.linalg.norm(q, axis=1).max()))
        x, y = na_kartke(q[daleko])
        d = np.array([x, y]) - srodek
        d = d / max(np.linalg.norm(d), 1e-6) * 14
        r.tekst(x + d[0], y + d[1] + 4, znak, 12, BARWY[k % len(BARWY)], grubo=True)


# --- Rozwinięcie ---------------------------------------------------------

def rozwiniecie(lista):
    """Wyprostowane druty z miejscami gięć. Jeden wiersz na każdy inny wymiar."""
    grupy = {}
    for d in lista:
        grupy.setdefault((round(d.ciecie, 2), d.nazwa, d.pasmo), []).append(d)
    r = Rysunek(980, 60 + 92 * len(grupy))
    r.tekst(20, 26, T("Cięcie i zaznaczenie gięć (drut wyprostowany, nie w skali między wierszami)"), 15, kotwica="start", grubo=True)
    for n, ((ciecie, nazwa, pasmo), druty_grupy) in enumerate(grupy.items()):
        d, y = druty_grupy[0], 82 + 92 * n
        x0, dlugosc = 40.0, 780.0
        skala = dlugosc / ciecie
        znaki = ", ".join(x.znak for x in druty_grupy)
        r.tekst(x0, y - 24, T("{0}: {1}, {2}, {3} szt.").format(znaki, nazwa, pasmo, len(druty_grupy)), 13, kotwica="start", grubo=True)
        r.linia(x0, y, x0 + dlugosc, y, BARWY[n % len(BARWY)], 4)
        for poczatek, zapas in ((0.0, d.zapasy[0]), (ciecie - d.zapasy[1], d.zapasy[1])):
            if zapas:
                r.linia(x0 + poczatek * skala, y, x0 + (poczatek + zapas) * skala, y, JASNY, 4)
        for polozenie, _ in d.giecia:
            x = x0 + polozenie * skala
            r.linia(x, y - 9, x, y + 9, CIEMNY, 1.4)
            r.tekst(x, y + 22, _liczba(polozenie), 11)
        r.tekst(x0, y + 22, "0", 11)
        r.tekst(x0 + dlugosc + 12, y + 5, f"{_liczba(ciecie)} mm", 14, kotwica="start", grubo=True)
        if len(d.giecia) <= 2:
            r.tekst(x0, y + 40, "; ".join(f"{T(o.rodzaj)} {_liczba(o.dlugosc)}" for o in d.odcinki)
                    + (T("; zapas {0}").format(_liczba(sum(d.zapasy))) if sum(d.zapasy) else ""), 11, SZARY, "start")
    return r.svg()


# --- Schematy połączeń ---------------------------------------------------

def schemat(p):
    """Połączenia u góry i na dole, zgodne z siatką symulacji. Widok z góry, od strony nieba."""
    if p.topologia == obl.KLASYCZNA:
        return _schemat_klasycznej(p)
    if p.keen:
        return _schemat_ramion(p, T("Antena Keena: cztery ramiona, każde zasilane osobno"), 4, T("dolne końce otwarte, odizolowane od siebie"))
    ile = p.krzywa.ramiona
    if p.topologia == obl.HELISA and druty.polozenie_wejsc(p)[0]:
        return _schemat_helisy(p)
    if p.topologia == obl.HELISA:
        return _schemat_ramion(p, T("Helisa: ramiona wychodzą przez reflektor"), ile, T("górne końce otwarte; ekran każdego kabla do reflektora"))
    return _schemat_ramion(p, T("Spirala: zasilanie przy osi"), ile, T("zewnętrzne końce otwarte"))


def _schemat_klasycznej(p):
    r = Rysunek(980, 400)
    r.tekst(20, 26, T("Schemat połączeń, {0}").format('RHCP' if p.prawoskretna else 'LHCP'), 16, kotwica="start", grubo=True)
    znak = 1 if p.prawoskretna else -1
    for x, tytul in ((180, T("Góra: zasilanie")), (490, T("Dół: zwarcie w osi"))):
        r.tekst(x, 60, T("{0} (patrząc z góry)").format(tytul), 13, SZARY)
        r.kolo(x, 210, 110, kolor=JASNY, grubosc=1.5)
    # Kąty zgodne z siatka_anteny(): A1 pod 0°, B1 90° dalej zgodnie z zegarem.
    ramiona = (("A1", 0, 0), ("B1", -90, 1), ("A2", 180, 0), ("B2", 90, 1))
    for nazwa, kat, barwa in ramiona:
        kx, ky = znak * cos(radians(kat)), -sin(radians(kat))
        x, y = 180 + 110 * kx, 210 + 110 * ky
        zyla = nazwa.endswith("1")
        wezel = (180 + 13 * znak * cos(radians(-45)) * (1 if zyla else -1), 210 - 13 * sin(radians(-45)) * (1 if zyla else -1))
        r.lamana([(x, y), (180 + 30 * kx, 210 + 30 * ky), wezel], BARWY[barwa], 4)
        r.tekst(180 + 130 * kx, 215 + 130 * ky, nazwa, 15, BARWY[barwa], grubo=True)
        # Na dole ramiona są obrócone o skręt anteny.
        obrot = kat + 360 * p.skret
        dx, dy = znak * cos(radians(obrot)), -sin(radians(obrot))
        if barwa == 0:
            r.lamana([(490 + 110 * dx, 210 + 110 * dy), (490, 210)], BARWY[0], 4)
        else:
            # Przerwa pokazuje skrzyżowanie bez styku: mała pętla przechodzi wyżej.
            r.lamana([(490 + 110 * dx, 210 + 110 * dy), (490 + 12 * dx, 210 + 12 * dy)], BARWY[1], 4)
            r.lamana([(490 + 12 * dx, 210 + 12 * dy), (490, 210)], BARWY[1], 1.5)
        r.tekst(490 + 130 * dx, 215 + 130 * dy, nazwa, 15, BARWY[barwa], grubo=True)
    for znak_wezla, opis in ((1, "P1"), (-1, "P2")):
        x, y = 180 + 13 * znak * cos(radians(-45)) * znak_wezla, 210 - 13 * sin(radians(-45)) * znak_wezla
        r.kolo(x, y, 6, CIEMNY if znak_wezla > 0 else "#FFFFFF")
    opisy = [T("P1 (pełna kropka): żyła kabla + A1 + B1"), T("P2 (pusta kropka): ekran kabla + A2 + B2"),
             T("Dół: A1 z A2 oraz B1 z B2, w osi"), T("Pętla A i pętla B nie mogą się dotykać:"),
             T("na dole krzyżują się na różnej wysokości"), T("Nawijanie z góry na dół, patrząc z góry:"),
             f"{T('przeciwnie do zegara') if p.prawoskretna else 'zgodnie z zegarem'}",
             T("Zamiana P1 z P2 nie szkodzi; zamiana"), T("samego A1 z A2 odwraca wiązkę w dół")]
    for n, opis in enumerate(opisy):
        r.tekst(655, 110 + 24 * n, opis, 13, kotwica="start")
    if len(p.pasma) == 2:
        r.tekst(655, 110 + 24 * len(opisy) + 8, T("Ten sam schemat dla obu anten: znaki a i b"), 13, SZARY, "start")
    return r.svg()


def _schemat_helisy(p):
    """Tor od gniazda do drutu z linią ćwierćfalową, widok z boku."""
    r = Rysunek(980, 400)
    r.tekst(20, 26, T("Helisa: zasilanie przez linię λ/4, {0}").format('RHCP' if p.prawoskretna else 'LHCP'), 16, kotwica="start", grubo=True)
    drut, ekran, x, blacha = BARWY[0], BARWY[1], 330, 170
    zwoje = [(x - 110 * (1 - cos(k / 10)), blacha - 12 - 3.4 * k) for k in range(26)]
    r.lamana([(x, blacha + 10), *zwoje], drut, 4)
    r.tekst(x + 14, 74, T("drut helisy, górny koniec otwarty"), 13, drut, "start")
    r.linia(60, blacha, x - 12, blacha, ekran, 5)
    r.linia(x + 12, blacha, 480, blacha, ekran, 5)
    r.tekst(60, blacha - 10, T("reflektor"), 13, ekran, "start")
    r.kolo(x, blacha + 10, 5, CIEMNY)
    r.tekst(x + 12, blacha + 22, "P1", 14, drut, "start", True)
    r.tekst(x - 14, blacha + 22, "P2", 14, ekran, "end", True)
    for dy, wys, opis in ((22, 96, T("kabel 75 Ω, ekran {0} mm").format(_liczba(druty.dlugosc_linii_75(p)))), (136, 40, T("gniazdo, 50 Ω"))):
        for dx, kolor in ((-9, ekran), (0, drut), (9, ekran)):
            r.linia(x + dx, blacha + dy, x + dx, blacha + dy + wys, kolor, 3)
        r.tekst(x + 26, blacha + dy + wys / 2 + 12, opis, 14, kotwica="start", grubo=True)
    r.prostokat(x - 24, blacha + 176, 48, 10, "#E7C35A")
    r.prostokat(x - 11, blacha + 186, 22, 22, "#E7C35A")
    opisy = [T("P1: żyła kabla 75 Ω i początek drutu"), T("P2: ekran kabla 75 Ω i reflektor, tuż przy otworze"),
             T("Drugi koniec: żyła do styku gniazda, ekran do gniazda"), T("Kabel zwiń w puszce pod reflektorem"),
             T("Nawijanie z dołu do góry, patrząc z góry:"), f"{T('przeciwnie do zegara') if p.prawoskretna else 'zgodnie z zegarem'}",
             T("Bez linii λ/4 SWR wynosi ok. 2,5-3")]
    for n, opis in enumerate(opisy):
        r.tekst(600, 110 + 24 * n, opis, 13, kotwica="start")
    return r.svg()


def _schemat_ramion(p, tytul, ile, koniec):
    r = Rysunek(980, 380)
    r.tekst(20, 26, f"{tytul}, {'RHCP' if p.prawoskretna else 'LHCP'}", 16, kotwica="start", grubo=True)
    r.tekst(190, 60, T("Patrząc z góry"), 13, SZARY)
    r.kolo(190, 205, 110, kolor=JASNY, grubosc=1.5)
    znak = 1 if p.prawoskretna else -1
    for n in range(ile):
        kat = 360 / ile * n
        kx, ky = znak * cos(radians(kat)), -sin(radians(kat))
        r.lamana([(190 + 22 * kx, 205 + 22 * ky), (190 + 110 * kx, 205 + 110 * ky)], BARWY[n], 4)
        r.kolo(190 + 22 * kx, 205 + 22 * ky, 6, BARWY[n], BARWY[n])
        r.tekst(190 + 133 * kx, 210 + 133 * ky, f"R{n + 1}", 15, BARWY[n], grubo=True)
        r.tekst(420, 110 + 26 * n, T("R{0}: opóźnienie {1}°").format(n + 1, 360 // ile * n) if ile > 1 else T("R1: żyła kabla (P1), ekran do reflektora (P2)"),
                14, kotwica="start")
    gotowy, brak = druty.polozenie_wejsc(p)
    r.tekst(420, 110 + 26 * ile + 14, T("Końce: {0}").format(koniec), 13, kotwica="start")
    if not gotowy:
        r.prostokat(410, 110 + 26 * ile + 34, 550, 62, "#FFF6E5", "#B26A00")
        r.tekst(424, 110 + 26 * ile + 58, T("Schemat niekompletny: układ zasilania dobierz osobno"), 13, "#8A5200", "start", True)
        for n, wiersz in enumerate(_zlam(brak, 78)[:2]):
            r.tekst(424, 110 + 26 * ile + 75 + 15 * n, wiersz, 11, "#8A5200", "start")
    return r.svg()


def _zlam(tekst, szerokosc):
    wiersze = [""]
    for slowo in tekst.split():
        if len(wiersze[-1]) + len(slowo) + 1 > szerokosc:
            wiersze.append("")
        wiersze[-1] = f"{wiersze[-1]} {slowo}".strip()
    return wiersze


def schemat_wifi(a):
    r = Rysunek(980, 380)
    r.tekst(20, 26, T("{0}: połączenia (widok z boku)").format(wifi.NAZWY[a.topologia]), 16, kotwica="start", grubo=True)
    opisy = {
        wifi.MONOPOL: [T("P1: styk środkowy gniazda SMA i promiennik A"), T("P2: kołnierz gniazda i wszystkie przeciwwagi"),
                       T("Przeciwwagi lutuj w otworach kołnierza"), T("Koniec promiennika i przeciwwag: otwarty")],
        wifi.DIPOL: [T("P1: żyła kabla i promiennik A"), T("P2: ekran kabla i górna krawędź tulei T, na całym obwodzie"),
                     T("Dolna krawędź tulei nie dotyka ekranu:"), T("przestrzeń w środku działa jak dławik ćwierćfalowy")],
        wifi.BIQUAD: [T("P1: styk środkowy i oba początki pętli"), T("P2: ekran i oba końce pętli"),
                      T("Między reflektorem a pętlą prowadź kabel, nie goły drut"), T("Polaryzacja jest prostopadła do długiego boku ósemki")],
        wifi.KOLINEARNA: [T("P1: styk środkowy gniazda i promiennik A, jeden drut do końca"), T("P2: kołnierz gniazda i przeciwwagi"),
                          T("Pętla fazująca jest zwarta na końcu i otwarta przy osi"), T("Nie lutuj jej w poprzek przy osi")]}[a.topologia]
    for n, opis in enumerate(opisy):
        r.tekst(470, 120 + 26 * n, opis, 13, kotwica="start")
    gniazdo = "RP-SMA" if a.rp_sma else "SMA"
    r.tekst(470, 120 + 26 * len(opisy) + 12, T("Gniazdo {0}, {1:.0f} Ω").format(gniazdo, a.opor), 13, SZARY, "start")
    _rysunek_wifi(r, a)
    return r.svg()


def _rysunek_wifi(r, a):
    x, y, m, e = 220, 230, BARWY[0], BARWY[1]
    if a.topologia == wifi.BIQUAD:
        for s in (1, -1):
            r.lamana([(x, y - 8), (x + s * 70, y - 78), (x + s * 140, y), (x + s * 70, y + 78), (x, y + 8)], m, 4)
        r.kolo(x, y - 8, 5, CIEMNY)
        r.kolo(x, y + 8, 5, "#FFFFFF")
        r.tekst(x + 14, y - 16, "P1", 13, kotwica="start", grubo=True)
        r.tekst(x + 14, y + 26, "P2", 13, kotwica="start", grubo=True)
        r.tekst(x, y + 110, T("widok od przodu, reflektor z tyłu"), 12, SZARY)
        return
    r.kolo(x, y - 6, 5, CIEMNY)
    r.tekst(x - 14, y - 6, "P1", 13, kotwica="end", grubo=True)
    if a.topologia == wifi.KOLINEARNA:
        r.lamana([(x, y - 6), (x, y - 75), (x + 60, y - 75), (x + 60, y - 88), (x, y - 88), (x, y - 175)], m, 4)
        r.tekst(x + 68, y - 78, T("pętla fazująca"), 12, SZARY, "start")
    else:
        r.lamana([(x, y - 6), (x, y - 120)], m, 4)
    r.tekst(x + 10, y - 125, "A", 14, m, "start", True) if a.topologia != wifi.KOLINEARNA else r.tekst(x + 10, y - 165, "A", 14, m, "start", True)
    if a.topologia == wifi.DIPOL:
        for s in (1, -1):
            r.lamana([(x + 4 * s, y + 6), (x + 18 * s, y + 6), (x + 18 * s, y + 100)], e, 4)
        r.lamana([(x, y + 6), (x, y + 140)], CIEMNY, 6)
        r.tekst(x + 28, y + 60, "T", 14, e, "start", True)
        r.tekst(x + 14, y + 138, T("kabel do złącza"), 12, SZARY, "start")
    else:
        r.prostokat(x - 24, y + 2, 48, 8, "#E7D9A8")
        for s in (1, -1):
            r.lamana([(x + 18 * s, y + 6), (x + 85 * s, y + 73)], e, 4)
        r.prostokat(x - 12, y + 10, 24, 40, "#E7D9A8")
        r.tekst(x + 20, y + 48, "SMA", 12, SZARY, "start")
        r.tekst(x + 95, y + 80, "C1…", 13, e, "start", True)
    r.kolo(x + (4 if a.topologia == wifi.DIPOL else -20), y + 6, 5, "#FFFFFF")
    r.tekst(x - 34, y + 14, "P2", 13, kotwica="end", grubo=True)


def dla_anteny(p):
    """[(nazwa pliku, SVG)] kompletu rysunków anteny GNSS."""
    skretnosc = "RHCP" if p.prawoskretna else "LHCP"
    rysunki = []
    for i, b in enumerate(p.pasma):
        koncowka = f"_{i + 1}" if len(p.pasma) > 1 else ""
        zakres = T(" i ").join(f"{od:.0f}-{do:.0f}" for od, do in b.okna)
        rysunki.append((f"widoki{koncowka}", widoki(druty.krzywe_osi(p, i), f"{obl.NAZWY_ANTEN[p.topologia]}, {zakres} MHz", skretnosc)))
    return rysunki + [("rozwiniecie", rozwiniecie(druty.wykaz(p))), ("schemat", schemat(p))]


def dla_wifi(a):
    return [("widoki", widoki(druty.krzywe_osi_wifi(a), wifi.NAZWY[a.topologia])),
            ("rozwiniecie", rozwiniecie([d for d in druty.wykaz_wifi(a)])), ("schemat", schemat_wifi(a))]
