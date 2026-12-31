"""Arkusz „Drukuj i kup”: każda drukowana część z obrazkiem i zadaniem, a obok lista zakupów."""
from qfh_studio.jezyk import T

from math import ceil, hypot

from . import widok, wykaz

# Po co jest dana część. Klucz to początek nazwy; pierwszy pasujący wygrywa.
CELE = (
    ("Kostka dipola", T("Łączy obie połówki dipola z rurkami i trzyma odstęp rurek.")),
    ("Dystans rurek J", T("Trzyma stały odstęp krótkiej i długiej rurki.")),
    ("Dystans rurek", T("Trzyma stały odstęp rurek między dipolami.")),
    ("Dystans końcówek", T("Trzyma przerwę między końcówkami obu elementów.")),
    ("Nosek zasilania", T("Zamyka przód i chroni połączenie kabla z rurkami.")),
    ("Kubek złącza", T("Osłania koniec rurek i trzyma gniazdo.")),
    ("Kostka złącza", T("Trzyma gniazdo na rurze i prowadzi kabel do środka.")),
    ("Płytka złącza", T("Trzyma gniazdo na końcu nośnika.")),
    ("Obejma masztu", T("Ściska nośnik i maszt.")),
    ("Puszka zasilania", T("Mieści symetryzator i gniazdo. Uszy przejmują ciężar drutu.")),
    ("Pokrywa", T("Zamyka miejsce lutowania.")),
    ("Docisk rdzenia", T("Trzyma rdzeń ferrytowy na słupku.")),
    ("Izolator końcowy", T("Oddziela koniec drutu od linki.")),
    ("Izolator naroża", T("Prowadzi drut w narożu i oddziela go od linki.")),
    ("Skrzynka zasilania", T("Trzyma wibrator, gniazdo i miejsce lutowania.")),
    ("Nakładka górnego pręta", T("Przykręca górny pręt pętli do słupka.")),
    ("Uchwyt", T("Mocuje element na nośniku.")),
    ("Dolna obejma", T("Ściska nośnik od spodu.")),
    ("Głowica na rurę", T("Nasadza antenę na maszt i trzyma gniazdo.")),
    ("Głowica zasilania", T("Trzyma cztery górne ramiona i miejsce lutowania.")),
    ("Docisk kołnierza", T("Dociska gniazdo i podpiera promiennik.")),
    ("Karkas cewki", T("Na nim nawijasz cewkę. Trzyma też promiennik.")),
    ("Podstawa J", T("Ściska rurki i osadza antenę na maszcie.")),
    ("Piasta ramion", T("Mocuje parę ramion na rurze.")),
    ("Końcówka ramienia", T("Trzyma drut w stałej odległości od rury.")),
    ("Piasta rozpórek", T("Środek krzyża z rozpórek.")),
    ("Stopka naroża", T("Trzyma drut na końcu rozpórki.")),
    ("Tulejka", T("Ustala odstęp na pręcie gwintowanym.")),
    ("Kołnierz nośnika", T("Mocuje nośnik do reflektora.")),
    ("Nośnik", T("Odcinek nośnika.")),
    ("Łącznik", T("Łączy odcinki nośnika.")),
    ("Słupek", T("Trzyma ósemkę w stałej odległości od reflektora.")),
    ("Dystans ósemki", T("Trzyma ósemkę w stałej odległości od reflektora.")),
    ("Nakładka masztu", T("Dociska maszt do wspornika.")),
    ("Wspornik masztu", T("Łączy reflektor z masztem.")),
    ("Uszczelka zacisku", T("Uszczelnia śrubę M5 w bocznej ścianie.")),
    ("Uszczelka gniazda", T("Uszczelnia gniazdo pod kołnierzem.")),
    ("Uszczelka", T("Uszczelnia pokrywę.")),
)
ZAKUPY = (("metal", T("Metal do ucięcia")), ("nosnik", T("Nośnik, rury, maszt, linki")), ("blacha", T("Reflektor")), ("zlacze", T("Złącze")),
          ("symetryzator", T("Symetryzator")), ("kabel", T("Kabel")), ("sruba", T("Śruby")))
KOLUMN, KOMORKA_W, KOMORKA_H = 4, 250, 236
NIEBIESKI, MIEDZ = "#9EBDED", "#E08C4D"


def cel(nazwa):
    return next((opis for poczatek, opis in CELE if nazwa.startswith(poczatek)), "")


def drukowane(q):
    """[(numer w wykazie, nazwa po polsku, sztuk, bryła)] różnych części do druku."""
    return [(numer, q.czesci[numery[0]].nazwa, sztuk, q.czesci[numery[0]]) for numer, _, sztuk, _, rodzaj, numery in wykaz.pozycje(q) if rodzaj == "druk"]


def drukuj_i_kup(q, program=""):
    from .rysunki import CIEMNY, RAMKA, SZARY, TLO, Arkusz, _naglowek, _przecinki, _skroc
    czesci, pozycje = drukowane(q), [p for p in wykaz.pozycje(q) if p[4] != "druk"]
    wierszy = ceil(len(czesci) / KOLUMN)
    grupy = [(tytul, [p for p in pozycje if p[4] == rodzaj]) for rodzaj, tytul in ZAKUPY]
    grupy = [(tytul, lista) for tytul, lista in grupy if lista]
    wys = max(170 + wierszy * KOMORKA_H, 190 + sum(28 + 36 * len(lista) for _, lista in grupy))
    r = Arkusz(1684, max(wys + 20, 520), *_naglowek(q, T("co drukować, co kupić")), program)
    r.prostokat(30, 86, 22, 16, NIEBIESKI, CIEMNY, 0.8)
    r.tekst(60, 100, T("Drukujesz: {0} szt.").format(sum(sztuk for _, _, sztuk, _ in czesci)), 17, kotwica="start", grubo=True)
    for i, (numer, nazwa, sztuk, czesc) in enumerate(czesci):
        x, y = 30 + (i % KOLUMN) * (KOMORKA_W + 8), 118 + (i // KOLUMN) * KOMORKA_H
        r.prostokat(x, y, KOMORKA_W, KOMORKA_H - 8, TLO, RAMKA, 1)
        r.obraz(widok.narysuj([czesc], widok.IZOMETRIA, 2 * (KOMORKA_W - 30), 260), x + 15, y + 8)
        r.tekst(x + 10, y + 158, f"{numer}. {_skroc(_przecinki(wykaz.w_jezyku(nazwa)), 25)}", 13.5, kotwica="start", grubo=True)
        r.tekst(x + KOMORKA_W - 8, y + 20, f"× {sztuk}", 16, kotwica="end", grubo=True)
        r.akapit(x + 10, y + 176, cel(nazwa), KOMORKA_W - 24, 12, SZARY)
    x, y = 1080, 100
    r.prostokat(x, 86, 22, 16, MIEDZ, CIEMNY, 0.8)
    r.tekst(x + 30, y, T("Kupujesz osobno, tego nie ma w pliku do druku"), 17, kotwica="start", grubo=True)
    y = 118
    for tytul, lista in grupy:
        r.prostokat(x, y, 574, 22, "#E6EBF1", RAMKA, 0.6)
        r.tekst(x + 10, y + 16, tytul, 13, SZARY, "start", True)
        y += 28
        for numer, nazwa, sztuk, opis, *_ in lista:
            r.tekst(x + 10, y + 13, f"{numer}. {_skroc(_przecinki(nazwa), 46)}", 13.5, kotwica="start")
            r.tekst(x + 566, y + 13, T("{0} szt.").format(sztuk), 13.5, kotwica="end", grubo=True)
            r.tekst(x + 28, y + 28, _skroc(_przecinki(opis), 92), 11, SZARY, "start")
            y += 36
    return r.svg()


# --- Zbliżenia do rysunku złożeniowego -----------------------------------

def zblizenia(r, q, x0, y0, szer, wys):
    """Antena z drutu ma kilkanaście metrów, a część kilka centymetrów, więc zamiast rzutu z boku pokazujemy części z bliska."""
    miejsca = [(T("Puszka zasilania, bez pokrywy"), "Puszka zasilania", 0.52 * (q.puszka.z - q.puszka.dol_slupow) + 22.0), (T("Izolator z linką"), "Izolator", 35.0 + 0.55 * (q.izolator.koniec - q.izolator.poczatek))]
    pol = szer / 2 - 6
    czesci = [c for c in q.czesci if not c.nazwa.startswith(("Pokrywa puszki", "Docisk rdzenia"))]
    for n, (podpis, poczatek, promien) in enumerate(miejsca):
        srodek = next(c for c in q.czesci if c.nazwa.startswith(poczatek)).ksztalt.BoundBox.Center
        blisko = [c for c in czesci if _w_poblizu(c, srodek, 4 * promien)]
        x = x0 + n * (pol + 12)
        r.obraz(widok.narysuj(blisko, (1.0, -0.85, 0.45), round(2 * pol), 2 * (wys - 30), przyblizenie=(tuple(srodek), promien)), x, y0)
        r.prostokat(x, y0, pol, wys - 30, "none", "#AEB6C0", 1)
        r.tekst(x + pol / 2, y0 + wys - 10, podpis, 13)


def _w_poblizu(c, srodek, zasieg):
    if c.ksztalt.isNull():
        return False
    ramka = c.ksztalt.BoundBox
    ramka.enlarge(zasieg)
    return ramka.isInside(srodek)


def wymiary_pionowe(r, q, x0, y0, szer, wys):
    """Antena stojąca: wysokości mierzone tak, jak je odmierzysz na rurze."""
    czesci = [c for c in q.czesci if c.nazwa not in ("Rura masztu",)]
    o = widok.narysuj(czesci, widok.Z_PRZODU, 2 * szer, 2 * wys)
    r.obraz(o, x0, y0)
    wymiary, y_bok = _wysokosci(q)
    lewo = x0 + o.piksel((0, y_bok, 0))[0] / 2 + 50
    for n, (z1, z2, podpis) in enumerate(wymiary):
        x = lewo + 105 * n
        gora, dol = (y0 + o.piksel((0, 0, z))[1] / 2 for z in (z2, z1))
        for y in (gora, dol):
            r.linia(lewo - 30, y, x + 6, y, "#6B7480", 0.6, "4 3")
        r.wymiar_pionowy(x, gora, dol, podpis)


def _wysokosci(q):
    from .rysunki import _l
    w = q.w
    if q.rodzina.KLUCZ == "jpole":
        return [(0, w["h_Z"], T("{0} zasilanie").format(_l(w["h_Z"]))), (0, w["l_S"], _l(w["l_S"])), (0, w["l_W"], _l(w["l_W"]))], 10
    promien, ((_, _, h_a), (_, _, h_b)) = q.rodzina.wymiary(q.p, w)
    return [(-h_b / 2, 0, _l(h_b / 2)), (-h_a / 2, 0, _l(h_a / 2)), (-h_b, 0, _l(h_b)), (-h_a, 0, _l(h_a))], promien


# --- Schematy zasilania nowych anten -------------------------------------

def _punkty(r, p1, p2, dy=24):
    from .rysunki import EKRAN, ZYLA
    for p, nazwa, kolor, kotwica, dx in ((p1, "P1", ZYLA, "start", 9), (p2, "P2", EKRAN, "end", -9)):
        r.kolo(*p, 6, kolor, kolor)
        r.tekst(p[0] + dx, p[1] + dy, nazwa, 15, kolor, kotwica, True)


def schemat_rdzenia(r, q, x, y):
    from .rysunki import CIEMNY, EKRAN, SZARY, ZYLA, _gniazdo
    a, c = q.dopasowanie.toroid
    gora = y - 120
    p1, p2 = (x + 60, y - 60), (x - 60, y - 60)
    if q.rodzina.KLUCZ == "delta":
        r.lamana([(x + 80, gora), (x + 200, gora), (x, gora - 60), (x - 200, gora), (x - 80, gora)], CIEMNY, 5)
    else:
        for zn in (1, -1):
            r.linia(x + zn * 80, gora, x + zn * 280, gora, CIEMNY, 5)
    for zn, p in ((1, p1), (-1, p2)):
        r.kolo(x + zn * 80, gora, 9, "#FFFFFF", CIEMNY, 2)
        r.lamana([(x + zn * 80, gora), p], CIEMNY, 3)
    r.tekst(x + 100, gora + 24, T("ucho puszki"), 12, SZARY, "start")
    r.prostokat(x - 92, y - 88, 184, 220, "none", SZARY, 1.4)
    r.kolo(x, y + 20, 50, "none", "#737B87", 22)
    if q.dopasowanie.klucz == "tor1":
        r.lamana([p1, (x + 44, y - 8)], ZYLA, 3)
        r.lamana([p2, (x - 44, y - 8)], EKRAN, 3)
        opis = T("{0} zwojów RG-316").format(a)
    else:
        r.lamana([p1, (x + 44, y - 8)], ZYLA, 3)
        r.lamana([p2, (x - 44, y - 8)], EKRAN, 3)
        opis = T("{0} zwojów u dołu, {1} u góry").format(a, c)
    r.tekst(x + 104, y + 14, "FT240-43", 15, kotwica="start", grubo=True)
    r.tekst(x + 104, y + 34, opis, 13, SZARY, "start")
    r.lamana([(x + 16, y + 66), (x, y + 104), (x, y + 132)], ZYLA, 3)
    r.lamana([(x - 24, y + 62), (x - 20, y + 132)], EKRAN, 3)
    _punkty(r, p1, p2, -10)
    _gniazdo(r, q, x, y + 132)
    r.tekst(44, 534, T("P1 i P2 to śruby M5 w bocznych ścianach puszki"), 12, SZARY, "start")


def schemat_petlowy(r, q, x, y):
    from .rysunki import CIEMNY, EKRAN, SZARY, ZYLA, _gniazdo, _l
    g, d, s = y - 140, y - 86, 22
    p1, p2 = (x + s, d), (x - s, d)
    r.lamana([p1, (x + 250, d), (x + 250, g), (x - 250, g), (x - 250, d), p2], CIEMNY, 5)
    r.tekst(x, g - 12, T("pętla, razem {0} mm pręta").format(_l(q.zasilany.dlugosc)), 14)
    r.lamana([p1, (x + s, y + 90), (x + 6, y + 110), (x, y + 150)], ZYLA, 3)
    # Pętla λ/2: żyła od P1 do P2, ekran przerwany przy obu końcach.
    r.lamana([(x + s, y + 10), (x + 150, y + 10), (x + 170, y + 30), (x + 170, y + 60), (x + 150, y + 80), (x - 150, y + 80), (x - 170, y + 60), (x - 170, y - 10), (x - 150, y - 30), (x - s, y - 30), p2], ZYLA, 3)
    r.lamana([(x + 46, y + 2), (x + 154, y + 2), (x + 178, y + 26), (x + 178, y + 64), (x + 154, y + 88), (x - 154, y + 88), (x - 178, y + 64), (x - 178, y - 14), (x - 154, y - 38), (x - 46, y - 38)], EKRAN, 3)
    r.lamana([(x - 46, y - 38), (x - 46, y + 120), (x - 20, y + 150)], EKRAN, 2)
    r.lamana([(x + 46, y + 2), (x + 46, y + 120), (x + 20, y + 150)], EKRAN, 2)
    r.tekst(x + 186, y + 44, T("kabel λ/2"), 13, kotwica="start", grubo=True)
    r.tekst(x + 186, y + 62, T("ekran {0} mm").format(_l(q.kabel.vf * 299792.458 / q.p["f"] / 2)), 12, SZARY, "start")
    _punkty(r, p1, p2)
    _gniazdo(r, q, x, y + 150)


def schemat_jpole(r, q, x, y):
    from .rysunki import CIEMNY, EKRAN, SZARY, ZYLA, _gniazdo, _l
    x -= 110        # z prawej musi się zmieścić nazwa gniazda
    dol, gora, h = y + 170, y - 180, y + 70
    r.lamana([(x + 30, gora), (x + 30, dol), (x - 30, dol), (x - 30, y - 20)], CIEMNY, 7)
    r.lamana([(x + 30, h), (x + 6, h), (x + 6, h + 0)], ZYLA, 3)
    r.linia(x - 30, h, x - 6, h, EKRAN, 3)
    r.lamana([(x + 6, h), (x + 6, h + 36), (x + 170, h + 36)], ZYLA, 3)
    r.lamana([(x - 6, h), (x - 6, h + 46), (x + 170, h + 46)], EKRAN, 3)
    _gniazdo(r, q, x + 190, h + 36)
    _punkty(r, (x + 30, h), (x - 30, h), -10)
    r.tekst(x + 44, gora + 30, T("długa rurka {0} mm").format(_l(q.w["l_W"])), 14, kotwica="start")
    r.tekst(x - 44, y - 4, T("krótka rurka {0} mm").format(_l(q.w["l_S"])), 14, kotwica="end")
    r.wymiar_pionowy(x - 90, h, dol, _l(q.w["h_Z"]))
    r.tekst(x + 44, dol + 4, T("mostek; odstęp osi {0} mm").format(_l(q.rodzina.odstep(q.p))), 13, SZARY, "start")


def schemat_qfh(r, q, x, y):
    """Widok z góry na głowicę: które końce drutu spotykają się w którym punkcie."""
    from .rysunki import CIEMNY, EKRAN, SZARY, ZYLA, BARWY
    os = q.zasilany.osie
    skala = 170 / hypot(*os[0][1][:2])
    r.kolo(x, y, 60, "#FFFFFF", SZARY, 1.4)
    for petla, kolor, nazwa in zip(os, (BARWY[2], BARWY[3]), (T("duża pętla"), T("mała pętla"))):
        for kres, sasiad, barwa in ((petla[0], petla[1], ZYLA), (petla[-1], petla[-2], EKRAN)):
            # P1 i P2 rozsunięte dziesięć razy, bo w skali byłyby jedną kropką.
            a = x + kres[0] * 7, y - kres[1] * 7
            c = x + sasiad[0] * skala, y - sasiad[1] * skala
            r.linia(*a, *c, kolor, 5)
            r.kolo(*a, 8, barwa, barwa)
            r.tekst(c[0], c[1] + (22 if c[1] > y + 20 else -12), nazwa, 13, kolor)
    p1, p2 = os[0][0], os[0][-1]
    for p, nazwa, kolor in ((p1, "P1", ZYLA), (p2, "P2", EKRAN)):
        r.tekst(x + p[0] * 7 + (18 if p[0] > 0 else -18), y - p[1] * 7 + 20, nazwa, 15, kolor, grubo=True)
    r.tekst(44, 534, T("widok z góry; kabel dochodzi rurą od dołu"), 12, SZARY, "start")
    r.prostokat(x - 6, y - 6, 12, 12, "none", CIEMNY, 0.8)
