"""Rysunki konstrukcji w SVG: złożenie z wykazem, zasilanie wibratora, elementy do cięcia, złącze i szablon blachy.

Widoki powstają z prawdziwych brył złożenia, więc rysunek nie może się rozjechać z modelem.
"""
from qfh_studio.jezyk import T, Tn, znak

import re
from dataclasses import dataclass, replace
from math import ceil, hypot

from ..rysunki import BARWY, CIEMNY, SZARY, Rysunek
from . import opisy, rysunki_czesci, widok, wykaz

ZYLA, EKRAN, TLO, RAMKA = "#C2571A", "#2F6DB5", "#F6F8FA", "#AEB6C0"


def _l(x, miejsca=1):
    return f"{x:.{miejsca}f}".replace(".", znak())


def _przecinki(tekst):
    """Polski zapis liczb w nazwach i opisach części."""
    return re.sub(r"(?<=\d)\.(?=\d)", znak(), tekst)


class Plansza(Rysunek):
    """Rysunek, w którym obok linii są obrazy z rysownika brył."""

    def obraz(self, o, x, y):
        self.elementy.append(f'<image x="{x}" y="{y}" width="{o.szer / 2:.1f}" height="{o.wys / 2:.1f}" xlink:href="data:image/png;base64,{o.dane}"/>')

    def svg(self):
        return super().svg().replace("<svg ", '<svg xmlns:xlink="http://www.w3.org/1999/xlink" ', 1)


class Arkusz(Plansza):
    """Plansza z ramką i tabliczką."""

    def __init__(self, szer, wys, tytul, podtytul, program):
        super().__init__(szer, wys)
        self.prostokat(10, 10, szer - 20, wys - 20, kolor=CIEMNY, grubosc=1.6)
        self.tekst(30, 44, tytul, 24, kotwica="start", grubo=True)
        self.tekst(30, 68, podtytul, 14, SZARY, "start")
        self.tekst(szer - 28, 44, program, 13, SZARY, "end")

    def akapit(self, x, y, tekst, szerokosc, rozmiar=14, kolor=CIEMNY, odstep=1.35):
        """Zawija tekst; zwraca y następnego wiersza."""
        znakow, wiersz = max(8, int(szerokosc / (0.54 * rozmiar))), ""
        for slowo in tekst.split():
            if len(wiersz) + len(slowo) + 1 > znakow:
                self.tekst(x, y, wiersz, rozmiar, kolor, "start")
                y, wiersz = y + rozmiar * odstep, ""
            wiersz = f"{wiersz} {slowo}".strip()
        self.tekst(x, y, wiersz, rozmiar, kolor, "start")
        return y + rozmiar * odstep

    def dymek(self, x, y, x_kola, y_kola, numer):
        self.linia(x, y, x_kola, y_kola, CIEMNY, 0.9)
        self.kolo(x, y, 2.4, CIEMNY)
        self.kolo(x_kola, y_kola, 13, "#FFFFFF", CIEMNY, 1.3)
        self.tekst(x_kola, y_kola + 4.5, numer, 13, grubo=True)

    def etykieta(self, x, y, x2, y2, tekst, kolor=CIEMNY):
        """Podpis z linią odniesienia; tekst stoi po tej stronie, w którą odchodzi linia."""
        self.linia(x, y, x2, y2, kolor, 1.1)
        self.kolo(x, y, 3.2, kolor, kolor)
        w_prawo, szer = x2 >= x, 9.2 * len(tekst) + 12
        # Biała podkładka: na tle modelu sam kolorowy napis ginie.
        self.prostokat(x2 if w_prawo else x2 - szer, y2 - 11, szer, 22, "#FFFFFF", kolor, 0.8)
        self.tekst(x2 + (6 if w_prawo else -6), y2 + 5, tekst, 14, kolor, "start" if w_prawo else "end", True)


def _naglowek(q, co):
    p = q.p
    pasmo = f"{p['dol']:g}-{p['gora']:g} MHz" if p["gora"] - p["dol"] > 1e-6 else f"{p['f']:g} MHz"
    return f"{q.rodzina.NAZWA}: {co}", T("{0}   •   wymiary w mm, w osi drutu   •   skala wykonania {1}").format(pasmo.replace(".", znak()), _l(p.get('skala', 1.0), 3))


# --- Złożenie ------------------------------------------------------------

def zlozenie(q, program=""):
    r = Arkusz(1684, 1190, *_naglowek(q, T("rysunek złożeniowy")), program)
    pozycje = wykaz.pozycje(q)
    _widok_z_dymkami(r, q, pozycje, 90, 90, 900, 600)
    _widok_z_boku(r, q, 40, 730, 640, 360)
    _widok_z_przodu(r, q, 720, 730, 300, 360)
    _tabela(r, pozycje, 1060, 100, 596, 1060)
    for x, kolor, nazwa in ((610, rysunki_czesci.NIEBIESKI, T("drukujesz")), (730, rysunki_czesci.MIEDZ, T("metal do ucięcia")), (900, "#CCD1D9", T("kupujesz gotowe"))):
        r.prostokat(x, 58, 18, 13, kolor, CIEMNY, 0.8)
        r.tekst(x + 25, 69, nazwa, 13, SZARY, "start")
    return r.svg()


@dataclass(frozen=True)
class Zestaw:
    """Najmniej, ile trzeba do rysunku: tytuł i bryły. Tak rysujemy anteny z osobnych edytorów."""
    tytul: str
    podtytul: str
    czesci: list
    zdjete: tuple = ()      # nazwy części, które zasłoniłyby resztę; zostają w wykazie


def zlozenie_zestawu(z, program=""):
    r = Arkusz(1684, 1190, T("{0}: rysunek złożeniowy").format(z.tytul), z.podtytul, program)
    pozycje = wykaz.pozycje(z)
    _widok_z_dymkami(r, z, pozycje, 90, 90, 560, 980)
    for i, (nazwa, kierunek) in enumerate(((T("Z boku"), widok.Z_BOKU), (T("Z góry"), widok.Z_GORY))):
        _widok_z_gabarytem(r, z, nazwa, kierunek, 720, 90 + 520 * i, 300, 420)
    _tabela(r, pozycje, 1060, 100, 596, 1060)
    if z.zdjete:
        r.tekst(40, 1165, T("Na widoku z dymkami zdjęto: {0}.").format(', '.join(Tn(n) for n in z.zdjete).lower()), 13, SZARY, "start")
    return r.svg()


def _widok_z_gabarytem(r, z, nazwa, kierunek, x, y, szer, wys):
    r.tekst(x, y + 6, nazwa, 14, kotwica="start", grubo=True)
    r.obraz(widok.narysuj(z.czesci, kierunek, 2 * szer, 2 * wys), x, y + 14)
    ramka = None
    for c in z.czesci:
        ramka = c.ksztalt.BoundBox if ramka is None else ramka.united(c.ksztalt.BoundBox)
    boki = (ramka.XLength, ramka.ZLength) if kierunek == widok.Z_BOKU else (ramka.XLength, ramka.YLength)
    r.tekst(x + szer / 2, y + wys + 32, T("{0} × {1} (szer. × wys.)").format(_l(boki[0]), _l(boki[1])), 13, SZARY)


def zlacze_zestawu(z, gniazdo, w_srodku=False, program=""):
    """Gdzie siedzi gniazdo: widok od dołu z podświetlonym złączem i wymiary otworów. Schowane w głowicy odsłania wycięta ćwiartka."""
    r = Arkusz(1400, 820, T("{0}: gdzie siedzi złącze").format(z.tytul), z.podtytul, program)
    numery = [i for i, c in enumerate(z.czesci) if c.rodzaj == "zlacze"]
    # Antena bywa kilka razy wyższa od puszki, więc rysujemy samo otoczenie złącza.
    ramka = z.czesci[numery[0]].ksztalt.Solids[0].BoundBox
    czesci = [_bez_cwiartki(c) for c in z.czesci] if w_srodku else z.czesci
    o = widok.narysuj(czesci, OD_DOLU, 1640, 1300, wyroznione=numery, przyblizenie=(tuple(ramka.Center), 1.5 * ramka.DiagonalLength))
    r.obraz(o, 30, 100)
    for i in numery:
        if i in o.widoczne:
            x, y = o.widoczne[i]
            r.etykieta(30 + x / 2, 100 + y / 2, 30 + x / 2 + (70 if x < 800 else -70), max(130, 100 + y / 2 - 70), T("złącze"), ZYLA)
    r.tekst(30, 782, T("Widok od dołu, na część anteny przy złączu.") + (T(" Drukowane części mają wyciętą ćwiartkę.") if w_srodku else ""), 13, SZARY, "start")
    _otwory(r, gniazdo, 880, 110)
    return r.svg()


OD_DOLU = (0.9, 0.55, -0.55)


def _bez_cwiartki(c):
    """Usuwa z drukowanej części ćwiartkę zwróconą do patrzącego."""
    if c.rodzaj != "druk":
        return c
    from .bryly import blok
    dol, gora = c.ksztalt.BoundBox.ZMin - 1, c.ksztalt.BoundBox.ZMax + 1
    return replace(c, ksztalt=c.ksztalt.cut(blok((0, 500), (0, 500), (dol, gora))))


def _widok_z_dymkami(r, q, pozycje, x0, y0, szer, wys):
    import Part
    zdjete = getattr(q, "zdjete", ())
    # Zdjęta część zostaje na liście jako pusta bryła, żeby numery dymków dalej się zgadzały.
    czesci = [replace(c, ksztalt=Part.Shape()) if c.nazwa in zdjete else c for c in q.czesci]
    o = widok.narysuj(czesci, widok.IZOMETRIA, 2 * szer, 2 * wys)
    r.obraz(o, x0, y0)
    punkty = []
    for numer, *_, numery in pozycje:
        widoczne = [o.widoczne[i] for i in numery if i in o.widoczne]
        if widoczne:
            x, y = widoczne[len(widoczne) // 2]
            punkty.append((x0 + x / 2, y0 + y / 2, numer))
    srodek = x0 + szer / 2
    for strona, x_kola in ((-1, x0 - 45), (1, x0 + szer + 30)):
        lista = sorted((p for p in punkty if (p[0] >= srodek) == (strona > 0)), key=lambda p: p[1])
        for (x, y, numer), y_kola in zip(lista, _rozsun([p[1] for p in lista], 31, y0 + 14, y0 + wys - 14)):
            r.dymek(x, y, x_kola, y_kola, numer)


def _rozsun(ys, odstep, od, do):
    """Najmniejsze przesunięcia, przy których kolejne kółka się nie nakładają."""
    wynik, dol = [], od
    for y in ys:
        dol = max(y, dol)
        wynik.append(dol)
        dol += odstep
    nadmiar = wynik[-1] - do if wynik else 0
    if nadmiar > 0:
        # Kolumna wyszła poza rysunek, więc dosuwamy ją od dołu.
        granica = do
        for i in range(len(wynik) - 1, -1, -1):
            wynik[i] = min(wynik[i], granica)
            granica = wynik[i] - odstep
    return wynik


def _polozenia(q):
    """[(nazwa, x)] płaszczyzn elementów wzdłuż nośnika."""
    lista = [("blacha", 0.0)] if getattr(q, "blacha", None) else []
    if q.rodzina.KLUCZ == "lpda":
        return sorted([(f"E{n}", x) for n, (x, _) in zip(range(int(q.w["N"]), 0, -1), q.rodzina.dipole(q.p, q.w))] + [(T("mostek"), -q.w["stub"])], key=lambda z: z[1])
    for e in q.przewody:
        x = min(p[0] for os in e.osie for p in os) if e.znak == "R" else max(p[0] for os in e.osie for p in os)
        if q.rodzina.KLUCZ == "double":
            x = q.w["h"]
        lista.append((e.znak, x))
    return sorted(lista, key=lambda z: z[1])


def _widok_z_boku(r, q, x0, y0, szer, wys):
    if q.rodzina.wisi(q.p, q.w):
        r.tekst(x0 + 4, y0 - 24, T("Drukowane części z bliska"), 15, kotwica="start", grubo=True)
        rysunki_czesci.zblizenia(r, q, x0, y0, szer, wys)
        return
    if q.rodzina.KLUCZ in ("jpole", "qfh_ramiona"):
        r.tekst(x0 + 4, y0 - 24, T("Wysokości"), 15, kotwica="start", grubo=True)
        rysunki_czesci.wymiary_pionowe(r, q, x0, y0, szer, wys)
        return
    r.tekst(x0 + 4, y0 - 24, T("Z boku"), 15, kotwica="start", grubo=True)
    if q.rodzina.KLUCZ in ("gp", "piec_osmych"):
        _wymiary_gp(r, q, x0, y0, szer, wys)
        return
    czesci = [c for c in q.czesci if "Maszt" not in c.nazwa]
    o = widok.narysuj(czesci, widok.Z_BOKU, 2 * szer, 2 * (wys - 70))
    r.obraz(o, x0, y0)
    y = y0 + wys - 58
    miejsca = [(nazwa, x0 + o.piksel((x, 0, 0))[0] / 2, x) for nazwa, x in _polozenia(q)]
    if len(miejsca) < 2:
        return
    for nazwa, px, _ in miejsca:
        r.linia(px, y0 + 6, px, y + 8, SZARY, 0.6, "4 3")
    for i, ((n1, a, xa), (n2, c, xc)) in enumerate(zip(miejsca, miejsca[1:])):
        # Przy gęstych elementach co drugi wymiar schodzi niżej, żeby liczby się nie zlały.
        nizej = 20 * (i % 2) if c - a < 46 else 0
        r.wymiar_poziomy(a, c, y + nizej, _l(xc - xa))
    for i, (nazwa, px, _) in enumerate(miejsca):
        r.tekst(px, y0 + 2 - 13 * (i % 2 if len(miejsca) > 7 else 0), T(nazwa), 12, BARWY[0], grubo=True)
    r.wymiar_poziomy(miejsca[0][1], miejsca[-1][1], y + 48, T("razem {0}").format(_l(miejsca[-1][2] - miejsca[0][2])))


def _wymiary_gp(r, q, x0, y0, szer, wys):
    o = widok.narysuj(q.czesci, widok.Z_BOKU, 2 * szer, 2 * wys)
    r.obraz(o, x0, y0)
    dol, gora = (o.piksel((0, 0, z)) for z in (q.p["szcz_gp"], q.w["l_W"]))
    x = x0 + dol[0] / 2 + 60
    for p in (dol, gora):
        r.linia(x0 + p[0] / 2, y0 + p[1] / 2, x + 8, y0 + p[1] / 2, SZARY, 0.7, "4 3")
    r.wymiar_pionowy(x, y0 + gora[1] / 2, y0 + dol[1] / 2, T("{0} promiennik").format(_l(q.w['l_W'] - q.p['szcz_gp'])))
    r.tekst(x0 + szer - 8, y0 + wys - 12, T("4 przeciwwagi po {0}, {1:.0f}° w dół").format(_l(q.w['l_P'] - q.p['r_kolnierza']), q.p['kat_P']), 14, kotwica="end")


def _widok_z_przodu(r, q, x0, y0, szer, wys):
    if q.rodzina.KLUCZ == "jpole":
        # Z przodu widać tylko dwie kreski, a cała mechanika jest w dolnych piętnastu centymetrach.
        r.tekst(x0 + 4, y0 - 24, T("Dół z bliska"), 15, kotwica="start", grubo=True)
        r.obraz(widok.narysuj(q.czesci, (-1.0, -1.1, 0.5), 2 * szer, 2 * (wys - 40), przyblizenie=((0.0, 0.0, 25.0), 105.0)), x0, y0)
        return
    r.tekst(x0 + 4, y0 - 24, T("Od przodu"), 15, kotwica="start", grubo=True)
    czesci = [c for c in q.czesci if c.rodzaj in ("metal", "druk", "blacha", "zlacze", "nosnik") and "Maszt" not in c.nazwa and "masztu" not in c.nazwa]
    o = widok.narysuj(czesci, widok.Z_PRZODU, 2 * szer, 2 * (wys - 60))
    r.obraz(o, x0, y0)
    pudelko = _pudelko(czesci)
    lewy, prawy = (o.piksel((0, y, 0))[0] / 2 for y in (pudelko.YMin, pudelko.YMax))
    r.wymiar_poziomy(x0 + min(lewy, prawy), x0 + max(lewy, prawy), y0 + wys - 40, T("{0} × {1} (szer. × wys.)").format(_l(pudelko.YLength), _l(pudelko.ZLength)))


def _pudelko(czesci):
    pudelko = None
    for c in czesci:
        if c.ksztalt.isNull():
            continue
        if pudelko is None:
            pudelko = c.ksztalt.BoundBox
        else:
            pudelko.add(c.ksztalt.BoundBox)
    return pudelko


NAGLOWKI = {"metal": T("Do ucięcia i zgięcia"), "druk": T("Do wydrukowania"), "nosnik": T("Nośnik, rury i pręty"), "blacha": T("Reflektor"), "zlacze": T("Złącze"), "kabel": T("Kabel"), "symetryzator": T("Symetryzator"),
            "sruba": T("Śruby")}


def _tabela(r, pozycje, x, y, szer, wys):
    grup = len({p[4] for p in pozycje})
    wiersz = min(30.0, (wys - 30 - 22 * grup) / max(len(pozycje), 1))
    rozmiar = 12 if wiersz >= 24 else max(8.5, wiersz * 0.44)
    r.prostokat(x, y, szer, wys, TLO, RAMKA, 1)
    r.tekst(x + 10, y + 20, T("Wykaz części"), 15, kotwica="start", grubo=True)
    y, poprzedni = y + 30, None
    for numer, nazwa, sztuk, opis, rodzaj, _ in pozycje:
        if rodzaj != poprzedni:
            r.prostokat(x, y, szer, 20, "#E6EBF1", RAMKA, 0.6)
            r.tekst(x + 10, y + 14.5, NAGLOWKI[rodzaj], 12, SZARY, "start", True)
            y, poprzedni = y + 22, rodzaj
        r.tekst(x + 20, y + wiersz * 0.42, numer, rozmiar + 1, grubo=True)
        r.tekst(x + 42, y + wiersz * 0.42, _skroc(_przecinki(nazwa), 60), rozmiar + 0.5, kotwica="start")
        r.tekst(x + szer - 12, y + wiersz * 0.42, T("{0} szt.").format(sztuk), rozmiar + 0.5, kotwica="end", grubo=True)
        r.tekst(x + 42, y + wiersz * 0.86, _skroc(_przecinki(opis), 96), rozmiar - 1.5, SZARY, "start")
        r.linia(x + 6, y + wiersz - 0.5, x + szer - 6, y + wiersz - 0.5, "#DDE2E8", 0.5)
        y += wiersz


def _skroc(tekst, ile):
    return tekst if len(tekst) <= ile else tekst[:ile - 1].rstrip() + "…"


# --- Zasilanie -----------------------------------------------------------

def zasilanie(q, program=""):
    zdania = opisy.zasilanie(q)
    wierszy = sum(ceil(len(z) / 155) for z in zdania)
    r = Arkusz(1400, 640 + 21 * wierszy + 8 * len(zdania), *_naglowek(q, T("zasilanie wibratora")), program)
    r.tekst(40, 104, T("Schemat połączeń"), 16, kotwica="start", grubo=True)
    r.prostokat(30, 116, 660, 430, TLO, RAMKA, 1)
    _schemat(q)(r, q, 360, 318)
    r.tekst(720, 104, T("To samo miejsce w modelu, bez pokrywy"), 16, kotwica="start", grubo=True)
    _zblizenie(r, q, 710, 116, 660, 430)
    y = 584
    r.tekst(40, y, T("Jak podłączyć"), 16, kotwica="start", grubo=True)
    y += 28
    for n, zdanie in enumerate(zdania, 1):
        r.kolo(52, y - 5, 11, "#FFFFFF", CIEMNY, 1.2)
        r.tekst(52, y, n, 13, grubo=True)
        y = r.akapit(76, y, zdanie, 1290, 15) + 8
    return r.svg()


def _schemat(q):
    if q.dopasowanie.toroid:
        return rysunki_czesci.schemat_rdzenia
    return {"gp": _schemat_gp, "piec_osmych": _schemat_gp, "lpda": _schemat_lpda, "petlowy": rysunki_czesci.schemat_petlowy,
            "jpole": rysunki_czesci.schemat_jpole, "qfh_ramiona": rysunki_czesci.schemat_qfh}.get(q.rodzina.KLUCZ, _schemat_przerwy)


STOJACE = ("gp", "piec_osmych", "qfh_ramiona")


def _zblizenie(r, q, x0, y0, szer, wys):
    zasilany = q.zasilany
    p2, p1 = zasilany.port
    klucz = q.rodzina.KLUCZ
    if q.rodzina.wisi(q.p, q.w):
        # Drut anteny kończy się na śrubach w ścianach puszki, a nie w punkcie z modelu obliczeniowego.
        y, z = q.puszka.POL_Y, q.puszka.z_zacisku
        p1, p2 = (0.0, y, z), (0.0, -y, z)
    if klucz == "lpda":
        x = q.rodzina.dipole(q.p, q.w)[0][0]
        odstep = q.rodzina.odstep_rurek(q.p, q.w) / 2
        p1, p2 = (x + 14, 0, odstep), (x + 14, 0, -odstep)
    srodek = tuple((a + c) / 2 for a, c in zip(p1, p2))
    promien = 62.0 if q.rodzina.wisi(q.p, q.w) else {"gp": 30.0, "piec_osmych": 40.0, "qfh_ramiona": 45.0, "jpole": 45.0, "lpda": 5 * q.p.get("fi_linii", 10)}.get(klucz, max(24.0, 3.2 * q.p.get("szcz", 0), 6 * q.d))
    ukryte = ("Pokrywa", "Docisk", "Karkas", "Pętla λ/2", "Nakładka górnego", "Nosek", "Maszt", "Rura masztu", "Nakładka")
    granica = max(p1[0], p2[0]) + q.d + 6
    czesci = [c for c in q.czesci if not c.nazwa.startswith(ukryte) and c.nazwa != "Wkręt 2 × 10" and not c.ksztalt.isNull()
              and (klucz in (*STOJACE, "jpole", "lpda") or c.ksztalt.BoundBox.XMin < granica)]
    o = widok.narysuj(czesci, (1.0, 0.55, 0.45) if klucz not in STOJACE else (0.8, -1.0, 0.5), 2 * szer, 2 * wys, przyblizenie=(srodek, promien * szer / wys))
    r.obraz(o, x0, y0)
    r.prostokat(x0, y0, szer, wys, "none", RAMKA, 1)
    odsuniecie = 40 if q.rodzina.wisi(q.p, q.w) else 120
    for punkt, nazwa, kolor, dx in ((p1, T("P1, żyła"), ZYLA, odsuniecie), (p2, T("P2, ekran"), EKRAN, -odsuniecie)):
        x, y = o.piksel(punkt)
        x, y = x0 + x / 2, y0 + y / 2
        r.etykieta(x, y, x + dx, y - 90 if klucz not in ("biquad", "double", "biquad_yagi") else y - 90 * (1 if dx > 0 else -1), nazwa, kolor)


def _kabel(r, x, y, dlugosc, podpis):
    """Odcinek kabla koncentrycznego w przekroju: ekran z dwóch stron, żyła w środku."""
    for dx, kolor, grubosc in ((-9, EKRAN, 3), (9, EKRAN, 3), (0, ZYLA, 3)):
        r.linia(x + dx, y, x + dx, y + dlugosc, kolor, grubosc)
    r.tekst(x + 22, y + dlugosc / 2 + 5, podpis, 13, kotwica="start")


def _schemat_przerwy(r, q, x, y):
    """Element z przerwą P1-P2 i to, co wisi pod nią, aż do gniazda."""
    osemka = q.rodzina.KLUCZ in wykaz.JEDEN_DRUT
    if osemka:
        p1, p2 = _rysuj_osemke(r, q, x, y - 95)
    else:
        p1, p2 = _rysuj_element(r, q, x, y - 95)
    y_k = y + 5
    if osemka:
        r.lamana([p1, (x + 24, p1[1] + 6), (x + 24, y_k - 22), (x, y_k - 8), (x, y_k)], ZYLA, 3)
        r.lamana([p2, (x - 9, p2[1] + 26), (x - 9, y_k)], EKRAN, 3)
    else:
        r.lamana([p1, (p1[0], y_k - 28), (x, y_k - 14), (x, y_k)], ZYLA, 3)
        r.lamana([p2, (p2[0], y_k - 12), (x - 9, y_k)], EKRAN, 3)
    r.linia(x - 9, y_k, x + 9, y_k, EKRAN, 1.2)
    if q.linia:
        n = q.dopasowanie.kable
        for i in range(n):
            przes = (i - (n - 1) / 2) * 34
            if n > 1:
                r.linia(x, y_k, x + przes, y_k + 8, ZYLA, 2)
            _kabel(r, x + przes, y_k + 8, 74, "" if i < n - 1 else T("{0} × {1}, 75 Ω, ekran {2} mm").format(n, q.linia.nazwa.split(',')[0], _l(opisy.dlugosc_linii(q))) if n > 1
                   else T("{0}, 75 Ω, ekran {1} mm").format(q.linia.nazwa.split(',')[0], _l(opisy.dlugosc_linii(q))))
        r.linia(x - 60, y_k + 90, x + 60, y_k + 90, SZARY, 1, "4 3")
        r.tekst(x + 70, y_k + 94, T("spoina: żyła do żyły, ekran do ekranu"), 12, SZARY, "start")
        _kabel(r, x, y_k + 98, 56, T("kabel 50 Ω"))
        y_g = y_k + 154
    else:
        _kabel(r, x, y_k + 2, 120, "" if q.gniazdo_w_skrzynce else f"{q.kabel.nazwa.split(',')[0]}, 50 Ω")
        y_g = y_k + 122
    _gniazdo(r, q, x, y_g)
    if q.rodzina.KLUCZ == "krzyzowa":
        _trojnik(r, q, 150, 372)
    if not osemka and not (q.linia and q.dopasowanie.kable == 2):
        for i in range(3):
            r.prostokat(x - 17, y_g - 34 - 13 * i, 34, 10, "#8A929C", CIEMNY, 0.8)
        r.tekst(x - 26, y_g - 40, T("koraliki ferrytowe"), 12, SZARY, "end")


def _trojnik(r, q, x, y):
    """Układ łączący obie Yagi krzyżowe: dwie równe linie 75 Ω i trójnik."""
    lt = q.p["vf"] * 299792.458 / q.p["f"] / 4
    for zn, nazwa in ((-1, T("pozioma")), (1, T("pionowa"))):
        r.prostokat(x + zn * 62 - 34, y, 68, 24, "#FFFFFF", CIEMNY, 1)
        r.tekst(x + zn * 62, y + 17, nazwa, 12)
        r.lamana([(x + zn * 62, y + 24), (x + zn * 62, y + 76), (x + zn * 6, y + 76)], ZYLA, 3)
        r.tekst(x + zn * 62 + zn * 6, y + 52, "75 Ω", 12, kotwica="start" if zn > 0 else "end")
    r.kolo(x, y + 76, 7, CIEMNY, CIEMNY)
    r.linia(x, y + 76, x, y + 112, CIEMNY, 4)
    r.tekst(x, y - 10, T("obie linie po {0} mm").format(_l(lt)), 12, SZARY)
    r.tekst(x + 12, y + 104, T("trójnik, dalej 50 Ω"), 12, kotwica="start")


def _gniazdo(r, q, x, y):
    r.prostokat(x - 26, y, 52, 8, "#E7C65A", CIEMNY, 1)
    r.prostokat(x - 12, y + 8, 24, 20, "#E7C65A", CIEMNY, 1)
    nazwa = T(q.gniazdo.nazwa) if q.gniazdo else T("bez gniazda, kabel do urządzenia")
    r.tekst(x + 36, y + 20, nazwa, 13, kotwica="start", grubo=True)


def _rysuj_element(r, q, x, y):
    """Dipol, pętla albo trójkąt z przerwą na dole. Zwraca położenia P1 i P2 widziane od przodu."""
    klucz, s = q.rodzina.KLUCZ, 14
    ksztalty = {"qq": [(150, 0), (150, -88), (-150, -88), (-150, 0)], "delta": [(190, 0), (0, -92), (-190, 0)]}
    p1, p2 = (x + s, y), (x - s, y)
    if klucz in ksztalty:
        naroza = [(x + a, y + c) for a, c in ksztalty[klucz]]
        r.lamana([p1, *naroza, p2], CIEMNY, 5)
        opis = T("pętla W, razem {0} mm drutu").format(_l(q.zasilany.dlugosc))
        r.tekst(x, y - 38, opis, 14)
    else:
        for zn, p in ((1, p1), (-1, p2)):
            r.lamana([p, (x + zn * 230, y)] + ([(x + zn * 230, y - 34)] if klucz == "moxon" else []), CIEMNY, 5)
        polowa = q.zasilany.dlugosc / 2
        r.wymiar_poziomy(x + s, x + 230, y - 52, T("ramię {0}").format(_l(polowa)))
        r.wymiar_poziomy(x - 230, x - s, y - 52, T("ramię {0}").format(_l(polowa)))
    r.wymiar_poziomy(x - s, x + s, y - 18, _l(q.p["szcz"]))
    for p, nazwa, kolor, kotwica, dx in ((p1, "P1", ZYLA, "start", 8), (p2, "P2", EKRAN, "end", -8)):
        r.kolo(*p, 6, kolor, kolor)
        r.tekst(p[0] + dx, p[1] + 24, nazwa, 15, kolor, kotwica, True)
    r.tekst(44, 534, T("widok od przodu anteny"), 12, SZARY, "start")
    return p1, p2


def _rysuj_osemke(r, q, x, y):
    k, s = 62 if q.rodzina.KLUCZ != "double" else 40, 9
    for e in (1, -1):
        if q.rodzina.KLUCZ == "double":
            r.lamana([(x, y - s), (x + e * k, y - k), (x + 2 * e * k, y), (x + 3 * e * k, y + k), (x + 4 * e * k, y)], CIEMNY, 4.5)
            r.lamana([(x + 4 * e * k, y), (x + 3 * e * k, y - k), (x + 2 * e * k + e * 7, y - 7)], CIEMNY, 4.5)
            r.lamana([(x + 2 * e * k - e * 7, y + 7), (x + e * k, y + k), (x, y + s)], CIEMNY, 4.5)
        else:
            r.lamana([(x, y - s), (x + e * k, y - k), (x + 2 * e * k, y), (x + e * k, y + k), (x, y + s)], CIEMNY, 5)
    r.kolo(x, y - s, 6, ZYLA, ZYLA)
    r.kolo(x, y + s, 6, EKRAN, EKRAN)
    r.tekst(x, y - s - 14, "P1", 15, ZYLA, grubo=True)
    # Pod ramionami ósemki, bo tuż przy punkcie podpis leżał na drucie.
    r.tekst(x - 14, y + k + 14, "P2", 15, EKRAN, "end", True)
    r.tekst(44, 534, T("widok od przodu, kabel dochodzi od tyłu przez środek blachy"), 12, SZARY, "start")
    r.tekst(44, 140, T("bok {0} mm").format(_l(q.w.get('bok', q.w.get('b_1', 0)), 2)), 13, kotwica="start")
    return (x, y - s), (x, y + s)


def _schemat_gp(r, q, x, y):
    r.linia(x, y - 20, x, y - 160, ZYLA, 6)
    r.kolo(x, y - 20, 6, ZYLA, ZYLA)
    r.tekst(x + 14, y - 24, "P1", 15, ZYLA, "start", True)
    r.tekst(x + 14, y - 150, T("promiennik {0} mm").format(_l(q.w['l_W'] - q.p['szcz_gp'])), 14, kotwica="start")
    r.prostokat(x - 34, y - 6, 68, 10, "#E7C65A", CIEMNY, 1.2)
    if q.rodzina.KLUCZ == "piec_osmych":
        r.prostokat(x - 11, y - 92, 22, 54, "#FFFFFF", ZYLA, 2)
        r.tekst(x - 20, y - 60, T("cewka {0} µH").format(_l(q.rodzina.cewka(q.p, q.w)[0], 2)), 13, kotwica="end", grubo=True)
    for zn in (1, -1):
        r.lamana([(x + zn * 26, y), (x + zn * 150, y + 110)], EKRAN, 5)
        r.kolo(x + zn * 26, y, 5, EKRAN, EKRAN)
    r.tekst(x + 46, y + 4, T("P2, kołnierz i 4 przeciwwagi"), 15, EKRAN, "start", True)
    r.tekst(x + 160, y + 112, T("po {0} mm").format(_l(q.w['l_P'] - q.p['r_kolnierza'])), 14, kotwica="start")
    r.prostokat(x - 14, y + 4, 28, 34, "#E7C65A", CIEMNY, 1.2)
    r.tekst(x + 24, y + 30, T("złącze {0}").format(q.gniazdo.nazwa.split(',')[0]), 13, kotwica="start", grubo=True)
    _kabel(r, x, y + 40, 150, "")
    r.tekst(x + 26, y + 162, T("kabel 50 Ω w rurze"), 13, kotwica="start")
    for i in range(3):
        r.prostokat(x - 17, y + 140 + 13 * i, 34, 10, "#8A929C", CIEMNY, 0.8)
    r.tekst(x - 26, y + 162, T("koraliki ferrytowe"), 12, SZARY, "end")


def _schemat_lpda(r, q, x, y):
    n = int(q.w["N"])
    x1, x2, gora, dol = x - 230, x + 250, y - 30, y + 30
    r.linia(x1, gora, x2, gora, ZYLA, 6)
    r.linia(x1, dol, x2, dol, EKRAN, 6)
    r.linia(x1, gora, x1, dol, CIEMNY, 5)
    r.tekst(x1 - 6, y - 44, T("mostek"), 13, kotwica="start", grubo=True)
    r.wymiar_poziomy(x1, x1 + 60, dol + 96, f"{_l(q.w['stub'])}")
    kroki = min(n, 7)
    for i in range(kroki):
        # Na schemacie rosną od przodu; na przemian z górnej i dolnej rurki.
        px, l = x2 - 20 - i * (x2 - x1 - 80) / (kroki - 1), 28 + 8 * i
        for zn in (1, -1):
            z = gora if zn * (-1) ** i > 0 else dol
            r.lamana([(px, z), (px + 0.35 * l * zn, z - l * zn)], CIEMNY, 3)
        r.tekst(px, dol + 78, f"E{n - i}" if kroki == n else "", 11, SZARY)
    r.kolo(x2, gora, 6, ZYLA, ZYLA)
    r.kolo(x2, dol, 6, EKRAN, EKRAN)
    r.tekst(x2 + 12, gora + 4, "P1", 15, ZYLA, "start", True)
    r.tekst(x2 + 12, dol + 6, "P2", 15, EKRAN, "start", True)
    r.lamana([(x2 + 2, dol - 4), (x2 + 2, gora + 4)], ZYLA, 2.5)
    r.tekst(x, 146, T("przód anteny z prawej; Z0 linii {0} Ω, odstęp osi rurek {1} mm").format(_l(q.w['Z0']), _l(q.rodzina.odstep_rurek(q.p, q.w), 2)), 13, SZARY)
    r.tekst(x, 512, T("kabel biegnie w dolnej rurce: ekran do P2, żyła do P1 dopiero z przodu"), 13)


# --- Elementy ------------------------------------------------------------

def elementy(q, program=""):
    lista = wykaz.elementy(q)
    rzad, zgiete = 74, [e for e in lista if e.giecia]
    proste = [e for e in lista if not e.giecia]
    wys = 130 + rzad * len(proste) + 270 * len(zgiete) + 40
    r = Arkusz(1400, max(wys, 420), *_naglowek(q, T("elementy do ucięcia i zgięcia")), program)
    y, najdluzszy = 120, max((e.dlugosc for e in proste), default=1)
    for i, e in enumerate(proste):
        _pret(r, e, y + 20, 900 * e.dlugosc / najdluzszy, BARWY[i % len(BARWY)])
        y += rzad
    for i, e in enumerate(zgiete):
        _zgiety(r, e, y, BARWY[(i + len(proste)) % len(BARWY)])
        y += 270
    r.tekst(40, r.h - 28, T("Długości w osi drutu, bez zapasu na lutowanie. Zapas dobierz do skali anteny i usuń nadmiar przy P1/P2. Skontroluj promień gięcia."), 13, SZARY, "start")
    return r.svg()


def _pret(r, e, y, dlugosc, kolor):
    r.tekst(40, y + 5, f"{e.znak}", 18, kolor, "start", True)
    r.tekst(1370, y + 5, f"{e.sztuk} × {_l(e.dlugosc)} mm", 18, kotwica="end", grubo=True)
    r.linia(110, y, 110 + dlugosc, y, kolor, 7)
    r.wymiar_poziomy(110, 110 + dlugosc, y + 24, f"{_l(e.dlugosc)}")
    r.tekst(110, y - 12, f"{Tn(e.nazwa)}, Ø {e.srednica:g} mm".replace(".", znak()), 13, SZARY, "start")


def _zgiety(r, e, y, kolor):
    """Z lewej kształt po zgięciu z długościami boków, z prawej wyprostowany drut ze znakami gięć."""
    xs, ys = zip(*e.punkty)
    skala = min(330 / max(max(xs) - min(xs), 1e-6), 190 / max(max(ys) - min(ys), 1e-6))
    sx, sy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    na = [(230 + (a - sx) * skala, y + 128 - (c - sy) * skala) for a, c in e.punkty]
    r.tekst(40, y + 14, f"{e.znak}: {Tn(e.nazwa)}, Ø {e.srednica:g} mm".replace(".", znak()), 16, kolor, "start", True)
    r.lamana(na, kolor, 4)
    if e.os_3d and max(p[0] for p in e.os_3d)-min(p[0] for p in e.os_3d)>1e-6:
        r.tekst(40, y + 253, T("Rzut YZ; odchylenia X od płaszczyzny: ±{0} mm. Cięcie liczone w 3D.").format(_l((max(p[0] for p in e.os_3d)-min(p[0] for p in e.os_3d))/2)), 13, SZARY, "start")
    r.kolo(*na[0], 5, "#FFFFFF", kolor, 2)
    opisane = set()
    for (a, c), dl in zip(zip(na, na[1:]), e.odcinki):
        klucz = round(dl, 1)
        if klucz not in opisane and hypot(c[0] - a[0], c[1] - a[1]) > 26:
            opisane.add(klucz)
            r.tekst((a[0] + c[0]) / 2 + 8, (a[1] + c[1]) / 2 - 7, _l(dl), 13, kotwica="start")
    x0, dlugosc, yp = 470, 860, y + 110
    r.tekst(x0, yp - 40, T("{0} × {1} mm, wyprostowany").format(e.sztuk, _l(e.dlugosc)), 17, kotwica="start", grubo=True)
    r.linia(x0, yp, x0 + dlugosc, yp, kolor, 6)
    for n, (s, kat) in enumerate(e.giecia):
        x = x0 + dlugosc * s / e.dlugosc
        r.linia(x, yp - 11, x, yp + 11, CIEMNY, 1.4)
        nizej = 20 * (n % 2) if dlugosc / max(len(e.giecia), 1) < 62 else 0
        r.tekst(x, yp + 28 + nizej, _l(s), 12.5)
    katy = sorted({round(k) for _, k in e.giecia})
    r.tekst(x0, yp + 78, T("Znaki gięć od początku drutu. Kąt odgięcia: {0}. Kółko na kształcie to początek").format(', '.join(f'{k}°' for k in katy))
            + (T(" i koniec drutu.") if e.zamkniety else "."), 13, SZARY, "start")


# --- Złącze --------------------------------------------------------------

def zlacze(q, program=""):
    r = Arkusz(1400, 820, *_naglowek(q, T("gdzie siedzi złącze")), program)
    stojaca = q.rodzina.KLUCZ in ("gp", "piec_osmych")
    kierunek = widok.IZOMETRIA if stojaca else widok.Z_TYLU
    czesci = [c for c in q.czesci if not c.nazwa.startswith(("Maszt", "Nakładka masztu", "Wspornik masztu", "Śruba M4"))] if q.rodzina.MIEJSCA == ("blacha",) else q.czesci
    numery = [i for i, c in enumerate(czesci) if c.rodzaj == "zlacze"]
    przyblizenie = None
    if numery and (q.rodzina.wisi(q.p, q.w) or q.rodzina.KLUCZ in ("jpole", "qfh_ramiona")):
        # Na całej antenie gniazdo byłoby kropką.
        kierunek = OD_DOLU if q.rodzina.wisi(q.p, q.w) else widok.Z_TYLU
        przyblizenie = tuple(czesci[numery[0]].ksztalt.BoundBox.Center), 110.0
    o = widok.narysuj(czesci, kierunek, 1640, 1300, wyroznione=numery, przyblizenie=przyblizenie)
    r.obraz(o, 30, 100)
    for i in numery:
        if i in o.widoczne:
            x, y = o.widoczne[i]
            r.etykieta(30 + x / 2, 100 + y / 2, 30 + x / 2 + (70 if x < 800 else -70), max(130, 100 + y / 2 - 70), T("złącze"), ZYLA)
    r.tekst(30, 782, T("Widok od dołu, na część anteny przy złączu.") if q.rodzina.wisi(q.p, q.w) else T("Widok od tyłu anteny.") if not stojaca else T("Złącze siedzi pod promiennikiem, w głowicy."), 13, SZARY, "start")
    if not q.gniazdo:
        r.akapit(880, 140, T("Wybrano „Bez gniazda”: kabel wychodzi z anteny, a wtyk zakładasz na jego końcu."), 480, 16)
        return r.svg()
    _otwory(r, q.gniazdo, 880, 110)
    return r.svg()


def karta_gniazda(g):
    """Mały podgląd do panelu: gniazdo z obu stron i otwory w ścianie."""
    from .bryly import Czesc, bryla_gniazda
    r = Plansza(760, 300)
    czesci = [Czesc(g.nazwa, bryla_gniazda(g, 0.0, plyta=4.0), "zlacze", "")]
    for x, kierunek, opis in ((0, widok.Z_TYLU, T("strona wtyku")), (240, widok.IZOMETRIA, T("strona lutowania"))):
        r.obraz(widok.narysuj(czesci, kierunek, 440, 440), x + 10, 10)
        r.tekst(x + 120, 280, opis, 17, SZARY)
    _obrys_otworow(r, g, 620, 128, 170)
    return r.svg()


def _otwory(r, g, x, y):
    r.tekst(x, y, T(g.nazwa), 18, kotwica="start", grubo=True)
    y = _obrys_otworow(r, g, x + 230, y + 180, 280) + 66
    otwor = T("Otwór na korpus: Ø {0} mm").format(_l(g.przepust)) + (T(", ścięty na płasko do {0} mm").format(_l(g.na_plasko)) if g.na_plasko else "")
    dane = [otwor, *([T("Otwory na wkręty: Ø {0} mm, {1} szt.").format(_l(g.otwor), len(g.miejsca))] if g.miejsca else [T("Nakrętka: klucz ok. {0} mm").format(_l(g.klucz_nakretki))]),
            T("Miejsce na wtyk: Ø {0} × {1:.0f} mm").format(_l(g.wtyk[0]), g.wtyk[1]), g.zrodlo, T("Wymiary gniazd różnią się między producentami. Zmierz swoje przed drukiem.")]
    for zdanie in dane:
        y = r.akapit(x, y, zdanie, 480, 14) + 5


def _obrys_otworow(r, g, sx, sy, bok):
    """Kołnierz i otwory w powiększeniu, z rozstawem. Zwraca dolną krawędź."""
    s = bok / g.obrys
    if g.na_nakretke:
        r.kolo(sx, sy, g.klucz_nakretki / 2 * s, TLO, RAMKA, 1)
    else:
        r.prostokat(sx - g.kolnierz[0] / 2 * s, sy - g.kolnierz[1] / 2 * s, g.kolnierz[0] * s, g.kolnierz[1] * s, TLO, CIEMNY, 1.4)
    r.kolo(sx, sy, g.przepust / 2 * s, "#FFFFFF", ZYLA, 2)
    if g.na_plasko:
        h = (g.na_plasko - g.przepust / 2) * s
        r.linia(sx - g.przepust / 2 * s * 0.75, sy - h, sx + g.przepust / 2 * s * 0.75, sy - h, ZYLA, 2)
    for a, c in g.miejsca:
        r.kolo(sx + a * s, sy - c * s, g.otwor / 2 * s, "#FFFFFF", EKRAN, 2)
    dol = sy + max(g.kolnierz[1], g.przepust, g.klucz_nakretki) / 2 * s + 30
    if g.rozstaw[0]:
        r.wymiar_poziomy(sx - g.rozstaw[0] / 2 * s, sx + g.rozstaw[0] / 2 * s, dol, _l(g.rozstaw[0], 2))
        r.wymiar_poziomy(sx - g.kolnierz[0] / 2 * s, sx + g.kolnierz[0] / 2 * s, dol + 30, T("kołnierz {0}").format(_l(g.kolnierz[0], 2)))
    elif g.rozstaw[1]:
        r.wymiar_pionowy(sx + g.obrys / 2 * s, sy - g.rozstaw[1] / 2 * s, sy + g.rozstaw[1] / 2 * s, _l(g.rozstaw[1], 2))
    return dol


def szablon_blachy(q):
    """Wiercenie reflektora w skali 1:1 albo „” dla konstrukcji bez blachy."""
    if not getattr(q, "blacha", None):
        return ""
    (by, bz), otwory, wyciecie = q.blacha
    kola = "".join(f'<circle cx="{y:.3f}" cy="{-z:.3f}" r="{d / 2:.3f}" fill="none" stroke="#c00" stroke-width="0.25"/>'
                   f'<path d="M{y - 1.5:.2f} {-z:.2f}h3M{y:.2f} {-z - 1.5:.2f}v3" stroke="#c00" stroke-width="0.15"/>' for d, y, z in otwory)
    if wyciecie:
        s, w, y, z = wyciecie
        kola += f'<rect x="{y - s / 2:.3f}" y="{-z - w / 2:.3f}" width="{s:.3f}" height="{w:.3f}" fill="none" stroke="#c00" stroke-width="0.25"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{by + 10:.2f}mm" height="{bz + 18:.2f}mm" viewBox="{-by / 2 - 5:.2f} {-bz / 2 - 5:.2f} {by + 10:.2f} {bz + 18:.2f}">'
            f'<rect x="{-by / 2:.3f}" y="{-bz / 2:.3f}" width="{by:.3f}" height="{bz:.3f}" fill="none" stroke="#000" stroke-width="0.25"/>{kola}'
            f'<path d="M-10 {bz / 2 + 5:.1f}h20" stroke="#000" stroke-width="0.4"/>'
            f'<text x="0" y="{bz / 2 + 10:.1f}" font-size="3.5" text-anchor="middle">{T("20 mm: sprawdź linijką")}. {T("Widok od przodu")}.</text></svg>\n')


RYSUNKI = (("zlozenie", T("Złożenie"), zlozenie), ("drukuj_i_kup", T("Drukuj i kup"), rysunki_czesci.drukuj_i_kup), ("zasilanie", T("Zasilanie"), zasilanie), ("elementy", T("Elementy"), elementy), ("zlacze", T("Złącze"), zlacze))


def wszystkie(q, program=""):
    """[(klucz, nazwa, SVG)]."""
    return [(klucz, nazwa, rysuj(q, program)) for klucz, nazwa, rysuj in RYSUNKI]
