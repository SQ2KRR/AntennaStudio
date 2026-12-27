"""Złożenia: z wymiarów anteny powstaje komplet części, od pręta po nakrętkę.

Każda funkcja `buduj_*` zwraca [Czesc] w położeniu montażowym. X biegnie wzdłuż nośnika, do przodu.
"""

from dataclasses import replace
from math import atan2, cos, degrees, hypot, radians, sin

import Part

from . import bryly as b, rf
from .bryly import Czesc
from .wykaz import JEDEN_DRUT
from .zlacza import GNIAZDA, KABLE, LINIE_75

BLACHA = 1.0
KONIEC_NOSNIKA = 12.0       # tyle nośnika wystaje poza ostatni uchwyt
ZAPAS_DRUKU = 0.5
WISZACE = 1200.0            # mm; dłuższe ramię z drutu wiesza się na linkach, zamiast stawiać na uchwytach


class Projekt:
    """Wszystko, czego potrzebuje mechanika: parametry, wymiary wykonania i wybrane złącze."""

    def __init__(self, rodzina, p, w, dopasowanie):
        self.rodzina, self.p, self.w, self.dopasowanie = rodzina, p, w, dopasowanie
        self.przewody = rodzina.przewody(p, w)
        self.d = p["drut"]
        self.r = (p["drut"] + p["luz"]) / 2
        self.gniazdo = _dla_miejsca(GNIAZDA.get(p["gniazdo"]), rodzina)
        self.kabel = KABLE[p["kabel"]]
        self.linia = LINIE_75[p["linia"]] if dopasowanie.zt else None
        self.miejsce = p.get("miejsce", rodzina.MIEJSCA[0])
        self.uwagi, self.czesci = [], []
        if self.linia and self.miejsce == "wibrator":
            self.miejsce = "koniec"
            if self.gniazdo:
                self.uwagi.append("Między anteną a gniazdem jest linia λ/4, więc gniazdo przeniesiono na koniec nośnika.")

    @property
    def zasilany(self):
        return next(x for x in self.przewody if x.port)

    @property
    def przewod_w_skrzynce(self):
        """Średnica tego, co wchodzi do skrzynki: jeden kabel albo wiązka linii ćwierćfalowej."""
        if not self.linia:
            return self.kabel.srednica
        return self.linia.srednica * self.dopasowanie.kable

    @property
    def gniazdo_w_skrzynce(self):
        return self.gniazdo if self.miejsce == "wibrator" else None

    def dodaj(self, nazwa, ksztalt, rodzaj, opis=""):
        self.czesci.append(Czesc(nazwa, ksztalt, rodzaj, opis))

    def druk(self, nazwa, ksztalt, opis="PETG albo ASA"):
        self.dodaj(nazwa, ksztalt, "druk", opis)

    def skrzynka(self, x, z=0.0):
        ramie = max((abs(q[1]) for os in self.zasilany.osie for q in os), default=20.0)
        chwyt = min(max(3 * self.d, 7.0), 14.0, max(0.3 * ramie, 5.0))
        return b.Skrzynka(x, z, self.d, self.r, self.p["szcz"], chwyt, self.gniazdo_w_skrzynce, self.przewod_w_skrzynce)

    def miejsce_na_wtyk(self, wolne):
        """Gdy za skrzynką nie ma miejsca na wtyk, gniazdo idzie na koniec nośnika."""
        if not self.gniazdo_w_skrzynce or wolne >= self.gniazdo.wtyk[1] + 8:
            return
        self.miejsce = "koniec"
        self.uwagi.append(f"Za skrzynką zostaje {max(wolne, 0):.0f} mm, a wtyk potrzebuje {self.gniazdo.wtyk[1] + 8:.0f} mm. "
                          "Gniazdo przeniesiono na koniec nośnika.")

    # --- Rzeczy wspólne ---

    def dodaj_przewody(self):
        for x in self.przewody:
            self.dodaj(f"{x.znak} • {x.nazwa}", b.drut(x.osie, x.srednica), "metal", _opis_drutu(self, x))

    def dodaj_skrzynke(self, s):
        """Pokrywa, wkręty i gniazdo; sam korpus jest częścią większego uchwytu."""
        self.druk("Pokrywa skrzynki", s.pokrywa())
        for w in s.wkrety():
            self.dodaj("Wkręt 2 × 10", w, "sruba", "samogwintujący")
        if s.gniazdo:
            self.dodaj_gniazdo(s.tyl, 0.0, s.z, b.TYL_SKRZYNKI)

    def dodaj_gniazdo(self, x, y, z, plyta):
        self.dodaj(f"Złącze {self.gniazdo.nazwa}", b.bryla_gniazda(self.gniazdo, x, y, z, plyta), "zlacze", self.gniazdo.zrodlo)
        opis = "M3 × 10" if self.gniazdo.otwor > 3 else "2 × 10"
        for w in _pary(b.wkrety_gniazda(self.gniazdo, x, y, z)):
            self.dodaj(f"Wkręt {opis}", w, "sruba", "samogwintujący")

    def dodaj_kabel(self, punkty, opis=""):
        srednica = self.kabel.srednica
        self.dodaj(f"Kabel {self.kabel.nazwa.split(',')[0]}", b.drut([punkty], srednica), "kabel", opis or self.opis_kabla())

    def opis_kabla(self):
        if not self.linia:
            return "50 Ω, od P1 i P2 do gniazda"
        d = self.dopasowanie
        lt = self.p["vf"] * _fala(self.p) / 4
        return f"najpierw {d.kable} × {self.linia.nazwa.split(',')[0]} po {lt:.1f} mm ekranu, dalej 50 Ω"

    def nosnik_gotowy(self, n, x1, x2, osie):
        """Dodaje nośnik: gotowy, drukowany z odcinków albo szpilki."""
        opisy = {"rurka": f"rurka Ø {n.szer:g} mm", "profil": f"profil {n.szer:g} × {n.wys:g} mm"}
        dlugosc = x2 - x1
        if n.rodzaj == "druk":
            self._nosnik_drukowany(n, x1, x2, osie)
        elif n.szpilka:
            for s in n.bryla(x1, x2):
                self.dodaj(f"Pręt gwintowany M{n.sruba}", s, "nosnik", f"M{n.sruba} × {dlugosc:.0f} mm")
        else:
            self.dodaj("Nośnik", n.bryla(x1, x2)[0], "nosnik", f"{opisy[n.rodzaj]}, {dlugosc:.0f} mm")

    def _nosnik_drukowany(self, n, x1, x2, osie):
        limit = max(self.p["x"], self.p["y"]) - ZAPAS_DRUKU
        zajete = [(o - 9 - LACZNIK / 2, o + 9 + LACZNIK / 2) for o in osie]
        konce = _podzial(x1, x2, limit, zajete)
        for i, (a, c) in enumerate(zip(konce, konce[1:]), 1):
            self.druk(f"Nośnik, odcinek {i}", n.bryla(a, c)[0], f"{c - a:.1f} mm, drukuj leżący")
        for x in konce[1:-1]:
            wnetrze = n.szer - 2 * n.scianka - n.luz, n.wys - 2 * n.scianka - n.luz
            if min(wnetrze) < 3:
                raise ValueError("Nośnik drukowany jest za cienki na łącznik w środku. Zwiększ przekrój albo zmniejsz ściankę.")
            self.druk("Łącznik odcinków", b.srodkowy((x - LACZNIK / 2, x + LACZNIK / 2), 0, n.z, *wnetrze), "wklej do połowy w każdy odcinek")

    def obejma(self, n, x):
        o = b.Obejma(n, x, self.p["maszt_fi"], 5 if self.p["maszt_fi"] > 14 else 4)
        self.druk("Obejma masztu, korpus", o.korpus())
        self.druk("Obejma masztu, nakładka", o.nakladka())
        for s in o.sruby():
            self.dodaj(f"Śruba M{o.sruba} × {o.dlugosc_sruby} z nakrętką", s, "sruba", "ściska maszt")
        self.dodaj("Maszt (poglądowo)", o.maszt(max(120.0, 3 * o.pol_z)), "nosnik", f"rura Ø {o.fi:g} mm")

    def blokada_w_wykazie(self, n, ile):
        if n.szpilka:
            return
        for _ in range(ile):
            self.dodaj("Wkręt 2 × 10", Part.Shape(), "sruba", "dociska uchwyt do nośnika")


LACZNIK = 36.0


def _dla_miejsca(gniazdo, rodzina):
    """W blasze gniazdo na dwa wkręty stoi pionowo: w poziomie jego śruby trafiałyby w nogi dystansu ósemki."""
    if not gniazdo or rodzina.MIEJSCA != ("blacha",) or gniazdo.rozstaw[1] or not gniazdo.rozstaw[0]:
        return gniazdo
    return replace(gniazdo, kolnierz=gniazdo.kolnierz[::-1], rozstaw=gniazdo.rozstaw[::-1])


def _opis_drutu(q, x):
    dwa_kawalki = x.port and len(x.osie) == 2 and q.rodzina.KLUCZ not in JEDEN_DRUT
    return f"Ø {x.srednica:g} mm, " + (f"2 × {x.dlugosc / 2:.1f} mm" if dwa_kawalki else f"{x.dlugosc:.1f} mm")


def _fala(p):
    return rf.C / p["f"]


def _pary(lista):
    return [lista[i].fuse(lista[i + 1]) for i in range(0, len(lista), 2)]


def _podzial(x1, x2, limit, zajete):
    """Końce odcinków nośnika. Łącznik nie może wypaść pod uchwytem, bo zablokuje go wkręt."""
    konce = [x1]
    while x2 - konce[-1] > limit:
        x = min(konce[-1] + limit, x2 - LACZNIK)
        for a, c in sorted(zajete, reverse=True):
            if a < x < c:
                x = a
        if x - konce[-1] < LACZNIK:
            raise ValueError("Nie ma miejsca na łączenie odcinków nośnika. Wybierz gotowy profil albo większe pole druku.")
        konce.append(x)
    return konce + [x2]


# --- Pręty nad nośnikiem: Yagi, Moxon, dipol ------------------------------

def _nosnik_pod_pretami(q, skrzynka):
    """Oś nośnika leży tak nisko, żeby zmieściła się skrzynka, a kabel przeszedł obok elementów."""
    n = b.Nosnik(q.p)
    # Tulejki i nakrętki na prętach są od nich grubsze i nie mogą trafić w pokrywę skrzynki.
    zapas = max(3.0, b.NAKRETKI[n.sruba][0] * 0.62 - n.wys / 2 + 0.5) if n.szpilka else 0.0
    odstep = max(skrzynka.pol_z, q.d / 2 + b.SCIANKA + 1) + zapas
    return b.Nosnik(q.p, z=-(odstep + n.wys / 2))


def _uchwyt_preta(q, n, x):
    """Klocek z poprzecznym otworem na pręt; wkręt od góry trzyma pręt, od dołu nośnik."""
    pol, pol_y = max(q.d / 2 + 3.5, 5.5), max(n.polowa, 10.0)
    gora = q.d / 2 + 5.0
    dodaj = [*n.tuleja(x - pol, x + pol), b.blok((x - pol, x + pol), (-pol_y, pol_y), (n.gora, gora))]
    nowe, dziury = n.blokada(x)
    odejmij = [*n.otwor(x - pol, x + pol), b.walec(q.r, (x, -pol_y - 1, 0), (x, pol_y + 1, 0)), *dziury]
    if q.d >= 2:
        odejmij.append(b.walec(b.PILOT_2 / 2, (x, 0, 0), (x, 0, gora + 1)))
    return b.scal(dodaj + nowe, odejmij), pol


def _korpus_skrzynki(s, n, x1=None):
    """Skrzynka zasilania zrośnięta z uchwytem nośnika."""
    x1 = s.tyl if x1 is None else x1
    pol_y = min(s.pol_y, n.polowa)
    dodaj = [*s.dodaj(), *n.tuleja(x1, s.przod), b.blok((x1, s.przod), (-pol_y, pol_y), (n.gora, s.z - s.pol_z + 1))]
    nowe, dziury = n.blokada((x1 + s.przod) / 2)
    return b.scal(dodaj + nowe, [*s.odejmij(), *n.otwor(x1, s.przod), *dziury])


def buduj_yagi(q):
    x_w = q.w["a_R"]
    q.miejsce_na_wtyk(q.skrzynka(x_w).tyl - q.d / 2 - 6)
    s = q.skrzynka(x_w)
    n = _nosnik_pod_pretami(q, s)
    q.dodaj_przewody()
    osie = [(z, x) for z, x, _ in q.rodzina.polozenia(q.p, q.w)]
    _uchwyty_yagi(q, n, s, osie)
    _wspolne_dla_nosnika(q, n, s, [x for _, x in osie])


def _uchwyty_yagi(q, n, s, osie, obrot=lambda k: k, dopisek=""):
    granice = []
    for znak, x in osie:
        if znak == "W":
            korpus, x1, x2 = _korpus_skrzynki(s, n), s.tyl, s.przod
        else:
            korpus, pol = _uchwyt_preta(q, n, x)
            x1, x2 = x - pol, x + pol
        q.druk(f"Uchwyt {znak}{dopisek}" if znak != "W" else f"Skrzynka zasilania{dopisek}", obrot(korpus))
        granice.append((x1, x2))
    for (_, a), (c, _), (znak, _) in zip(granice, granice[1:], osie[1:]):
        if c - a < 0.5:
            raise ValueError(f"Uchwyt {znak} zachodzi na poprzedni. Zmniejsz średnicę pręta albo gniazdo, albo przenieś złącze na koniec nośnika.")
    q.granice = granice
    return granice


def _wspolne_dla_nosnika(q, n, s, osie):
    """Gniazdo, kabel, obejma, tulejki i sam nośnik."""
    q.dodaj_skrzynke(s)
    granice = sorted(q.granice)
    tyl = granice[0][0]
    if s.gniazdo and s.tyl == tyl:
        # Nic nie stoi za skrzynką, więc obejma musi zostawić miejsce na wtyk.
        tyl -= s.gniazdo.wtyk[1]
    if q.p["maszt"]:
        o = b.Obejma(n, 0, q.p["maszt_fi"], 5 if q.p["maszt_fi"] > 14 else 4)
        x_o = tyl - 14 - o.pol_x
        q.obejma(n, x_o)
        granice.insert(0, (x_o - o.pol_x, x_o + o.pol_x))
        tyl = x_o - o.pol_x
    if q.gniazdo and q.miejsce == "koniec":
        tyl = _gniazdo_na_koncu(q, n, s, tyl, granice)
    elif not q.gniazdo or q.miejsce != "wibrator":
        _kabel_wzdluz_nosnika(q, n, s, tyl - 25, 0.0)
    q.blokada_w_wykazie(n, len(granice))
    x1, x2 = tyl - (KONIEC_NOSNIKA if not n.szpilka else 0), granice[-1][1] + (KONIEC_NOSNIKA if not n.szpilka else 0)
    if n.szpilka:
        x1, x2 = _tulejki_i_nakretki(q, n, granice)
    q.nosnik_gotowy(n, x1, x2, osie)


def _gniazdo_na_koncu(q, n, s, tyl, granice):
    """Płytka z gniazdem za wszystkim innym. Zwraca nowy tylny koniec."""
    x = tyl - 16 - 12
    z = n.gora + q.gniazdo.obrys / 2 + 4.0
    q.druk("Płytka złącza", b.wspornik_gniazda(n, q.gniazdo, x, z))
    q.dodaj_gniazdo(x, 0.0, z, b.TYL_SKRZYNKI)
    granice.insert(0, (x, x + 12))
    _kabel_wzdluz_nosnika(q, n, s, x + b.TYL_SKRZYNKI + q.gniazdo.koncowka[1], z)
    return x


def _kabel_wzdluz_nosnika(q, n, s, x_od, z_od):
    """Kabel idzie bokiem nośnika, po przeciwnej stronie niż maszt, i wchodzi w tylną ścianę skrzynki."""
    r = max(q.kabel.srednica, q.przewod_w_skrzynce) / 2
    bok = -(max(n.polowa, 10.0) + 2 + r)
    przed = s.tyl - r - 1
    punkty = [(x_od, 0.0, z_od), (x_od + r + 4, 0.0, z_od), (x_od + r + 4, bok, n.z), (przed, bok, n.z), (przed, 0.0, s.z), (s.tyl + b.TYL_SKRZYNKI + 1, 0.0, s.z)]
    if not q.gniazdo:
        punkty = [(x_od, bok, n.z)] + punkty[3:]
    q.dodaj_kabel(punkty)


def _dodaj_tulejki(q, n, x1, x2):
    for t in b.tulejki(n, x1, x2, q.p["z"] - 5):
        dlugosc = t.BoundBox.XLength
        q.druk(f"Tulejka {dlugosc:.1f} mm", t, f"dystans na pręt M{n.sruba}, {dlugosc:.2f} mm")


def _tulejki_i_nakretki(q, n, granice):
    """Szpilka przechodzi przez wszystkie uchwyty; tulejki trzymają odstępy, a nakrętki ściskają całość."""
    for (_, a), (c, _) in zip(granice, granice[1:]):
        _dodaj_tulejki(q, n, a, c)
    x1, x2 = granice[0][0], granice[-1][1]
    for strona, x in ((-1, x1), (1, x2)):
        for s in _pary(b.nakretki(n, x, strona)):
            q.dodaj(f"Nakrętka M{n.sruba} z podkładką", s, "sruba", "")
    zapas = b.NAKRETKI[n.sruba][1] + 4
    return x1 - zapas, x2 + zapas


def buduj_krzyzowa(q):
    """Obie Yagi na jednym nośniku. Pionowa to ta sama mechanika obrócona o 90° wokół osi nośnika."""
    if q.p["nosnik"] == "szpilka" or (q.p["nosnik"] != "rurka" and q.p["boom"] != q.p["wys"]):
        raise ValueError("Yagi krzyżowa potrzebuje rurki okrągłej albo profilu kwadratowego. Ustaw jednakową szerokość i wysokość.")
    s = q.skrzynka(q.w["a_R"])
    if s.gniazdo and s.tyl - q.d / 2 - 6 < s.gniazdo.wtyk[1] + 8:
        raise ValueError("Za skrzynką nie ma miejsca na wtyk. Wybierz mniejsze złącze albo „Bez gniazda”.")
    n = _nosnik_pod_pretami(q, s)
    # Oś obrotu musi leżeć w środku nośnika, więc elementy obu płaszczyzn są od niej tak samo odsunięte.
    def pion(k):
        k = k.copy()
        k.rotate(b.V(0, 0, n.z), b.X, 90)
        return k
    dx = q.w["dx"]
    yagi = super(type(q.rodzina), q.rodzina)
    for x in yagi.przewody(q.p, q.w):
        q.dodaj(f"{x.znak} • {x.nazwa}", b.drut(x.osie, x.srednica), "metal", _opis_drutu(q, x))
        q.dodaj(f"{x.znak}v • {x.nazwa}, pion", pion(b.drut(x.przesun(dx).osie, x.srednica)), "metal", _opis_drutu(q, x))
    osie = [(z, x) for z, x, _ in yagi.polozenia(q.p, q.w)]
    poziome = _uchwyty_yagi(q, n, s, osie)
    s_v = q.skrzynka(q.w["a_R"] + dx)
    pionowe = _uchwyty_yagi(q, n, s_v, [(z, x + dx) for z, x in osie], pion, " (pion)")
    wszystkie = sorted(poziome + pionowe)
    if any(c - a < 0.5 for (_, a), (c, _) in zip(wszystkie, wszystkie[1:])):
        raise ValueError("Uchwyty obu płaszczyzn zachodzą na siebie. Zmniejsz średnicę pręta, gniazdo albo liczbę elementów.")
    przed = len(q.czesci)
    q.dodaj_skrzynke(s_v)
    if not q.gniazdo:
        _kabel_wzdluz_nosnika(q, n, s_v, wszystkie[0][0] - 60, 0.0)
    for i in range(przed, len(q.czesci)):
        c = q.czesci[i]
        q.czesci[i] = Czesc(c.nazwa, pion(c.ksztalt), c.rodzaj, c.opis)
    q.granice = wszystkie
    _wspolne_dla_nosnika(q, n, s, [x for _, x in osie] + [x + dx for _, x in osie])


def buduj_moxon(q):
    x_w = q.w["B"] + q.w["C"] + q.w["D"]
    q.miejsce_na_wtyk(q.skrzynka(x_w).tyl - q.d / 2 - 6)
    s = q.skrzynka(x_w)
    n = _nosnik_pod_pretami(q, s)
    q.dodaj_przewody()
    _uchwyty_yagi(q, n, s, [("R", 0.0), ("W", x_w)])
    # Końcówki obu elementów wchodzą w jeden klocek, więc krytyczna przerwa C nie zależy od ręki.
    wejscie = min(8.0, 0.4 * q.w["B"], 0.4 * q.w["D"])
    a, c, bok = q.w["D"] - wejscie, q.w["D"] + q.w["C"] + wejscie, q.r + 2.5
    for zn in (1, -1):
        y = zn * q.w["A"] / 2
        klocek = b.scal([b.srodkowy((a, c), y, 0, 2 * bok, 2 * bok)],
                        [b.wzdluz_x(q.r, a - 1, q.w["D"] + 0.05, y), b.wzdluz_x(q.r, q.w["D"] + q.w["C"] - 0.05, c + 1, y)])
        q.druk("Dystans końcówek", klocek, f"trzyma przerwę C = {q.w['C']:.2f} mm")
    _wspolne_dla_nosnika(q, n, s, [0.0, x_w])


def buduj_dipol(q):
    ramie = q.w["l_W"] / 2
    s = q.skrzynka(0.0)
    if ramie > WISZACE:
        _dipol_na_linkach(q, s, ramie)
        return
    n = _nosnik_pod_pretami(q, s)
    q.dodaj_przewody()
    korpus = _korpus_skrzynki(s, n)
    opadanie = radians((180 - q.p["kat"]) / 2)
    if opadanie:
        korpus = _kanaly_ukosne(q, s, korpus, opadanie)
    q.druk("Skrzynka zasilania", korpus)
    q.granice = [(s.tyl, s.przod)]
    _wspolne_dla_nosnika(q, n, s, [0.0])


def _kanaly_ukosne(q, s, korpus, opadanie):
    """Ramiona odwróconego V wychodzą ze skrzynki pod kątem, więc rowki muszą iść za nimi."""
    osie = [((0.0, zn * q.p["szcz"] / 2, 0.0), (0.0, zn * (s.pol_y + 4) , -(s.pol_y + 4 - q.p["szcz"] / 2) * sin(opadanie) / cos(opadanie))) for zn in (1, -1)]
    return b.scal([korpus], b.rowek(osie, q.r, s.przod + 1))


def _dipol_na_linkach(q, s, ramie):
    """Długi drut wisi. Skrzynka ma ucho na linkę u góry, a końce ramion izolatory."""
    q.dodaj_przewody()
    opadanie = radians((180 - q.p["kat"]) / 2)
    q.druk("Skrzynka zasilania z uchem", _skrzynka_z_uchem(s, [90]))
    q.dodaj_skrzynke(s)
    for zn in (1, -1):
        k = cos(opadanie) * zn, -sin(opadanie)
        q.druk("Izolator końcowy", _izolator(q, (ramie * k[0], ramie * k[1]), k), "drut owiń przez otwór, w drugi włóż linkę")
    if q.gniazdo and q.miejsce == "wibrator":
        return
    q.dodaj_kabel([(s.tyl + 1, 0, 0), (s.tyl - 30, 0, 0), (s.tyl - 30, 0, -120)], "50 Ω, w dół od skrzynki")


def _ucho(y, z, kat, r=9.0):
    """Tarcza z otworem na linkę, odsunięta w kierunku `kat`."""
    c, s = cos(radians(kat)), sin(radians(kat))
    return y + r * c, z + r * s


def _skrzynka_z_uchem(s, katy):
    x1, x2 = s.tyl, s.tyl + 8
    dodaj, odejmij = s.dodaj(), s.odejmij()
    for kat in katy:
        y, z = cos(radians(kat)) * s.pol_y, s.z + sin(radians(kat)) * s.pol_z
        y2, z2 = _ucho(y, z, kat, 6.0)
        dodaj += [b.wzdluz_x(8.0, x1, x2, y2, z2), b.blok((x1, x2), sorted((y - 8 * abs(sin(radians(kat))), y2 + 8 * abs(sin(radians(kat))))) if abs(cos(radians(kat))) < 0.1 else sorted((y, y2)),
                                                          sorted((s.z, z2)) if abs(cos(radians(kat))) < 0.1 else (s.z - 8, s.z + 8))]
        odejmij.append(b.wzdluz_x(2.2, x1 - 1, x2 + 1, y2, z2 + 1.5 * sin(radians(kat))))
    return b.scal(dodaj, odejmij)


def _izolator(q, koniec, kierunek):
    """Płytka 40 mm z dwoma otworami: na drut i na linkę."""
    y, z = koniec
    c, s = kierunek
    bryla = b.scal([b.blok((-3, 3), (0, 40), (-7, 7))], [b.wzdluz_x(max(q.r, 1.0) + 0.3, -4, 4, 7, 0), b.wzdluz_x(2.5, -4, 4, 32, 0)])
    bryla.rotate(b.V(), b.X, degrees(atan2(s, c)))
    # Drut przechodzi przez pierwszy otwór, więc izolator zaczyna się tuż przed końcem ramienia.
    bryla.translate(b.V(q.r + 3.5, y - 7 * c, z - 7 * s))
    return bryla


# --- Pętle: quad i delta --------------------------------------------------

class _Krzyz:
    """Uchwyt pętli: piasta, ramiona do naroży i skrzynka w środku dolnego boku."""

    def __init__(self, q, n, x, naroza, skrzynka=None):
        self.q, self.n, self.x, self.naroza, self.s = q, n, x, naroza, skrzynka
        self.przod = x + q.d / 2
        self.grubosc = max(q.d / 2 + q.r + 2.5, 5.0)
        self.r_stopki = max(2 * q.d + 3, 6.0)
        self.tyl = min(self.przod - 12.0, skrzynka.tyl if skrzynka else 0 + self.przod - 12.0)

    @property
    def osie(self):
        h = [*self.naroza, self.naroza[0]]
        return (tuple((self.x, y, z) for y, z in h),)

    def miesci_sie(self):
        """Cały krzyż na stole; długość ramion liczona ze stopkami."""
        ys, zs = zip(*self.naroza)
        szer, wys = max(ys) - min(ys) + 2 * self.r_stopki, max(zs) - min(zs) + 2 * self.r_stopki
        if self.s:
            wys = max(wys, max(zs) + self.r_stopki - self.s.z + self.s.pol_z)
        a, c = sorted((self.q.p["x"], self.q.p["y"]))
        return min(szer, wys) <= a - ZAPAS_DRUKU and max(szer, wys) <= c - ZAPAS_DRUKU

    def _rowki(self):
        return b.rowek(self.osie, self.q.r, self.przod + 1)

    def w_calosci(self):
        x = (self.przod - self.grubosc, self.przod)
        dodaj = [*self.n.tuleja(self.tyl if self.s else self.przod - 12, self.przod)]
        for y, z in self.naroza:
            dlugosc, kat = hypot(y, z), degrees(atan2(z, y))
            ramie = b.blok(x, (0, dlugosc), (-3.5, 3.5))
            ramie.rotate(b.V(), b.X, kat)
            dodaj += [ramie, b.wzdluz_x(self.r_stopki, *x, y, z)]
        odejmij = self._rowki()
        tyl = self.przod - 12
        if self.s:
            dodaj += [*self.s.dodaj(), b.blok(x, (-5, 5), (self.s.z, 0))]
            odejmij += self.s.odejmij()
            tyl = self.tyl
        nowe, dziury = self.n.blokada(self.przod - 6, "bok")
        return b.scal(dodaj + nowe, [*odejmij, *self.n.otwor(tyl, self.przod), *dziury])

    # Wersja z rozpórkami: osobna piasta, stopki naroży i skrzynka na piątej rozpórce.

    @property
    def rr(self):
        return self.q.p["rurka"] / 2

    @property
    def x_rozporki(self):
        return self.przod - self.q.d / 2 - self.q.r - 1.5 - self.rr

    @property
    def r_piasty(self):
        return hypot(self.n.polowa, self.n.wys / 2) + 3.0

    @property
    def wejscie(self):
        return max(14.0, 5 * self.rr)

    def _kierunki(self):
        return [(y, z) for y, z in self.naroza] + ([(0.0, self.s.z)] if self.s else [])

    def z_rozporkami(self):
        r, xr = self.rr + self.q.p["luz"] / 2, self.x_rozporki
        t = r + 2.5
        x1, x2 = xr - t, xr + t
        dodaj, odejmij = [b.wzdluz_x(self.r_piasty, x1, x2), *self.n.tuleja(x1, x2)], []
        for y, z in self._kierunki():
            u = y / hypot(y, z), z / hypot(y, z)
            a, c = self.r_piasty - 2, self.r_piasty + self.wejscie
            dodaj.append(b.walec(t, (xr, a * u[0], a * u[1]), (xr, c * u[0], c * u[1])))
            odejmij.append(b.walec(r, (xr, self.r_piasty * u[0], self.r_piasty * u[1]), (xr, (c + 1) * u[0], (c + 1) * u[1])))
        self.granice = x1, x2
        yield "Piasta rozpórek", b.scal(dodaj, [*odejmij, *self.n.otwor(x1, x2), *_wkret_piasty(self.n, xr, self.r_piasty)]), "druk", "PETG albo ASA"
        for i, (y, z) in enumerate(self.naroza, 1):
            yield from self._ramie(i, y, z, xr, r, t)
        if self.s:
            yield from self._ramie_skrzynki(xr, r, t)

    def _ramie(self, i, y, z, xr, r, t):
        dl = hypot(y, z)
        u = y / dl, z / dl
        koniec = dl - self.q.r - 2.0
        yield self._rozporka(u, koniec, xr)
        a, x = koniec - self.wejscie * 0.8, (xr - t, self.przod)
        stopka = [b.walec(t, (xr, a * u[0], a * u[1]), (xr, (koniec + 1) * u[0], (koniec + 1) * u[1])), b.wzdluz_x(self.r_stopki, *x, y, z)]
        laczenie = b.blok(x, (a, dl), (-min(t, self.r_stopki) * 0.8, min(t, self.r_stopki) * 0.8))
        laczenie.rotate(b.V(), b.X, degrees(atan2(z, y)))
        otwor = b.walec(r, (xr, (a - 1) * u[0], (a - 1) * u[1]), (xr, koniec * u[0], koniec * u[1]))
        yield f"Stopka naroża {i}", b.scal([*stopka, laczenie], [otwor, *self._rowki()]), "druk", "PETG albo ASA"

    def _rozporka(self, u, koniec, xr):
        a = self.r_piasty
        rurka = b.walec(self.rr, (xr, a * u[0], a * u[1]), (xr, koniec * u[0], koniec * u[1]))
        return "Rozpórka", rurka, "nosnik", f"rurka izolacyjna Ø {2 * self.rr:g} mm, {koniec - a:.1f} mm"

    def _ramie_skrzynki(self, xr, r, t):
        s = self.s
        gora = s.z + s.pol_z
        yield self._rozporka((0.0, -1.0), -gora, xr)
        szyjka = b.walec(t, (xr, 0, gora - 1), (xr, 0, gora + self.wejscie * 0.8))
        # Oś rozpórki może wypaść za tylną ścianą skrzynki, więc szyjkę wspiera stopa.
        stopa = b.blok((min(s.tyl, xr - t), s.przod), (-min(t + 2, s.pol_y), min(t + 2, s.pol_y)), (gora - 4, gora + 2))
        yield "Skrzynka zasilania", b.scal([*s.dodaj(), szyjka, stopa], [*s.odejmij(), b.walec(r, (xr, 0, gora), (xr, 0, gora + self.wejscie))]), "druk", "PETG albo ASA"


def _wkret_piasty(n, x, r_piasty):
    if n.szpilka:
        return []
    # Poziomo nie ma żadnego ramienia ani w kwadracie, ani w trójkącie, więc wkręt jest tam dostępny.
    return [b.walec(b.PILOT_2 / 2, (x, n.szer / 2 - 1, 0), (x, n.szer / 2 + 12, 0)), b.walec(2.6, (x, n.szer / 2 + 7.5, 0), (x, r_piasty + 30, 0))]


def _petle_na_nosniku(q, petle, n=None):
    """`petle`: [(znak, x, naroża)]. Dodaje uchwyty i wszystko, co wspólne dla nośnika."""
    n = n or b.Nosnik(q.p)
    q.dodaj_przewody()
    granice, skrzynka = [], None
    if len(petle) > 1:
        q.miejsce_na_wtyk(q.skrzynka(petle[1][1]).tyl - q.d / 2 - 2)
    for znak, x, naroza in petle:
        # Zasilanie jest w środku dolnego boku, czyli na wysokości najniższego naroża.
        s = q.skrzynka(x, min(z for _, z in naroza)) if znak == "W" else None
        skrzynka = s or skrzynka
        k = _Krzyz(q, n, x, naroza, s)
        if k.miesci_sie():
            q.druk(f"Uchwyt pętli {znak}", k.w_calosci())
            granice.append((k.tyl if s else k.przod - 12, k.przod))
            continue
        for nazwa, ksztalt, rodzaj, opis in k.z_rozporkami():
            q.dodaj(nazwa, ksztalt, rodzaj, opis)
        granice.append(k.granice)
    for (_, a), (c, _) in zip(sorted(granice), sorted(granice)[1:]):
        if c - a < 0.5:
            raise ValueError("Pętle są zbyt blisko siebie na te uchwyty. Wybierz cieńszy drut, mniejsze gniazdo albo cieńsze rozpórki.")
    q.granice = granice
    _wspolne_dla_nosnika(q, n, skrzynka, [x for _, x, _ in petle])


def buduj_quad(q):
    from .petlowe import kwadrat
    _petle_na_nosniku(q, [(z, x, kwadrat(bok)) for z, x, bok in q.rodzina.petle(q.p, q.w)])


def buduj_delta(q):
    naroza = q.rodzina.naroza(q.w)
    if max(hypot(*x) for x in naroza) <= WISZACE:
        _petle_na_nosniku(q, [("W", 0.0, naroza)])
        return
    _delta_na_linkach(q, naroza)


def _delta_na_linkach(q, naroza):
    """Trójkąt z linki na trzech odciągach. Naroże to krążek z rowkiem i uchem."""
    q.dodaj_przewody()
    s = q.skrzynka(0.0, naroza[0][1])
    q.druk("Skrzynka zasilania z uchem", _skrzynka_z_uchem(s, [270]))
    q.dodaj_skrzynke(s)
    przod, r = q.d / 2, max(3 * q.d, 9.0)
    osie = (tuple((0.0, y, z) for y, z in [*naroza, naroza[0]]),)
    for i, (y, z) in enumerate(naroza, 1):
        u = y / hypot(y, z), z / hypot(y, z)
        krazek = [b.wzdluz_x(r, przod - q.r - 4, przod, y, z), b.wzdluz_x(6.0, przod - q.r - 4, przod, y + u[0] * (r + 3), z + u[1] * (r + 3))]
        ucho = b.wzdluz_x(2.3, przod - q.r - 5, przod + 1, y + u[0] * (r + 3.5), z + u[1] * (r + 3.5))
        q.druk(f"Izolator naroża {i}", b.scal(krazek, [ucho, *b.rowek(osie, q.r, przod + 1)]), "w ucho idzie linka odciągu")
    if not (q.gniazdo and q.miejsce == "wibrator"):
        q.dodaj_kabel([(s.tyl + 1, 0, s.z), (s.tyl - 30, 0, s.z), (s.tyl - 30, 0, s.z - 150)])


# --- Biquady -------------------------------------------------------------

def _belka_osemki(q, x, bok, zasilana, podwojna=False):
    """([dodaj], [odejmij], tył): belka od rogu do rogu. Drutu dotyka tylko w rogach i w środku, gdzie napięcie jest najmniejsze."""
    przod, polowa = x + q.d / 2, (4 if podwojna else 2) * bok / 2 ** 0.5
    grubosc = max(q.d / 2 + q.r + 2.0, 3.5) + (_odsuniecie(q) if podwojna else 0)
    pol = max(3.0, q.d + 1.5)
    dodaj = [b.blok((przod - grubosc, przod), (-polowa - q.r - 2.5, polowa + q.r + 2.5), (-pol, pol))]
    r_srodka = max(q.p["szcz"] / 2 + q.d + 2.5, q.kabel.srednica / 2 + 2.5) if zasilana else pol
    dodaj.append(b.wzdluz_x(r_srodka, przod - grubosc, przod))
    osie = [os for e in q.przewody if abs(e.osie[0][0][0] - x) < 1e-6 for os in e.osie]
    return dodaj, b.rowek(osie, q.r, przod + 1), przod - grubosc


def _odsuniecie(q):
    """O tyle krzyżujące się druty odchodzą od płaszczyzny ósemki."""
    return max(abs(x - q.w["h"]) for os in q.zasilany.osie for x, _, _ in os)


def _blacha(q, otwory, wyciecie=None):
    """Reflektor z otworami [(średnica, y, z)] i jednym prostokątnym wycięciem (szer, wys, y, z)."""
    by, bz = q.rodzina.reflektor(q.p, q.w)
    narzedzia = [b.wzdluz_x(d / 2, -BLACHA - 1, 1, y, z) for d, y, z in otwory]
    if wyciecie:
        narzedzia.append(b.srodkowy((-BLACHA - 1, 1), wyciecie[2], wyciecie[3], wyciecie[0], wyciecie[1]))
    blacha = b.srodkowy((-BLACHA, 0), 0, 0, by, bz).cut(narzedzia)
    q.blacha = (by, bz), tuple(otwory), wyciecie
    q.dodaj("Reflektor", blacha, "blacha", f"blacha Al albo laminat, {by:.1f} × {bz:.1f} × {BLACHA:g} mm")


def _gniazdo_w_blasze(q):
    """[(średnica, y, z)] otworów w środku reflektora i samo gniazdo z odcinkiem kabla do P1-P2."""
    x_w = q.w["h"]
    if q.gniazdo:
        g = q.gniazdo
        q.dodaj(f"Złącze {g.nazwa}", b.bryla_gniazda(g, -BLACHA, 0, 0, BLACHA), "zlacze", g.zrodlo)
        otwory = [(g.przepust, 0.0, 0.0)] + [(g.otwor, y, z) for y, z in g.miejsca]
        opis = "M3 × 6 z nakrętką" if g.otwor > 3 else "M2 × 6 z nakrętką"
        for y, z in g.miejsca:
            fi = 2.8 if g.otwor > 3 else 1.9
            sruba = b.wzdluz_x(fi / 2, -BLACHA - g.grubosc, 3.0, y, z).fuse([b.wzdluz_x(fi, -BLACHA - g.grubosc - 1.4, -BLACHA - g.grubosc, y, z), b.szesciokat(fi * 1.9, 0, 1.6, y, z)])
            q.dodaj(f"Śruba {opis}", sruba, "sruba", "trzyma gniazdo na blasze")
    else:
        otwory = [(q.kabel.srednica + 0.4, 0.0, 0.0)]
    start = max(0.5, q.gniazdo.koncowka[1] * 0.5) if q.gniazdo else -60.0
    q.dodaj(f"Kabel {q.kabel.nazwa.split(',')[0]}", b.wzdluz_x(q.kabel.srednica / 2, start, x_w - q.d / 2 - 0.5), "kabel",
            f"{x_w - q.d / 2:.1f} mm od blachy do P1 i P2" + (f", potem linia λ/4: {q.opis_kabla()}" if q.linia else ""))
    return otwory


def buduj_biquad(q, podwojna=False):
    x, bok = q.w["h"], q.w["bok"]
    q.dodaj_przewody()
    if q.rodzina.szerokosc(q.w) + 12 > max(q.p["x"], q.p["y"]):
        _duza_osemka(q, x, bok, podwojna)
        return
    dodaj, odejmij, tyl = _belka_osemki(q, x, bok, True, podwojna)
    noga_y = (2.0 if podwojna else 1.0) * bok / 2 ** 0.5 * (1.5 if podwojna else 1.0)
    r_nogi = 4.0
    if tyl < 1.5:
        raise ValueError("Ósemka jest za blisko blachy na taki drut. Wybierz cieńszy drut.")
    if q.gniazdo and q.gniazdo.na_nakretke and tyl < 3.2:
        raise ValueError("Gwint z nakrętką nie mieści się między blachą a ósemką. Wybierz złącze z kołnierzem.")
    dlugosc_m3 = 10 if tyl + 1 >= 8.5 else 5
    for zn in (1, -1):
        dodaj.append(b.wzdluz_x(r_nogi, 0, tyl + 1, zn * noga_y))
        odejmij.append(b.wzdluz_x(b.PILOT_3 / 2, -1, min(tyl + 1.0, 9.5), zn * noga_y))
    if tyl > 9:
        # Kołnierzyk prowadzi kabel prosto do P1 i P2, ale kończy się przed nakrętkami gniazda.
        dodaj.append(b.wzdluz_x(q.kabel.srednica / 2 + 2.5, 8.0, tyl + 1))
    odejmij.append(b.wzdluz_x(q.kabel.srednica / 2 + 0.2, -1, x + q.d / 2 + 1))
    q.druk("Dystans ósemki", b.scal(dodaj, odejmij), "drukuj drutem do stołu")
    otwory = _gniazdo_w_blasze(q) + [(b.PRZELOT_3, zn * noga_y, 0.0) for zn in (1, -1)]
    for zn in (1, -1):
        q.dodaj(f"Wkręt M3 × {dlugosc_m3}", _wkret_m3(-BLACHA, zn * noga_y, 0.0, dlugosc=dlugosc_m3), "sruba", "od tyłu blachy w nogę dystansu")
    otwory += _wspornik_masztu(q, [noga_y])
    _blacha(q, otwory)


def _duza_osemka(q, x, bok, podwojna):
    """Ósemka szersza od stołu: słupek na środku blachy i dwie rozpórki z rurki, a na nich stopki pod naroża."""
    rr, przod, rog = q.p["rurka"] / 2, x + q.d / 2, 2 * bok / 2 ** 0.5
    r, xr = rr + q.p["luz"] / 2, x - q.r - 1.5 - rr - (_odsuniecie(q) if podwojna else 0)
    t, wejscie = r + 2.5, max(14.0, 5 * rr)
    osie = q.zasilany.osie
    pusty = (q.gniazdo.obrys if q.gniazdo else q.kabel.srednica) * 0.75 + 1
    r_stopy, r_slupka = pusty + 11, q.kabel.srednica / 2 + 3
    if xr - t < 12:
        raise ValueError("Rozpórki nie mieszczą się między ósemką a blachą. Wybierz cieńsze rozpórki.")
    slupek = [b.wzdluz_x(r_stopy, 0, 11), b.wzdluz_x(max(r_slupka, t), 10, przod), b.walec(t, (xr, -r_slupka - wejscie, 0), (xr, r_slupka + wejscie, 0)),
              b.wzdluz_x(max(q.p["szcz"] / 2 + q.d + 2.5, r_slupka), x - q.r - 2, przod)]
    katy = [45 + 90 * n for n in range(4)]
    sruby = [((pusty + 6) * cos(radians(k)), (pusty + 6) * sin(radians(k))) for k in katy]
    dziury = [b.wzdluz_x(pusty, -1, 7), b.wzdluz_x(q.kabel.srednica / 2 + 0.2, -1, przod + 1), *b.rowek(osie, q.r, przod + 1),
              *[b.wzdluz_x(b.PILOT_3 / 2, -1, 9.5, y, z) for y, z in sruby],
              *[b.walec(r, (xr, zn * (r_slupka + 1), 0), (xr, zn * 500, 0)) for zn in (1, -1)]]
    q.druk("Słupek środkowy", b.scal(slupek, dziury))
    rogi = [rog, 2 * rog] if podwojna else [rog]
    for zn in (1, -1):
        koniec = rogi[-1] + 4
        q.dodaj("Rozpórka", b.walec(rr, (xr, zn * (r_slupka + 1), 0), (xr, zn * koniec, 0)), "nosnik",
                f"rurka izolacyjna Ø {2 * rr:g} mm, {koniec - r_slupka - 1:.1f} mm")
        for i, y in enumerate(rogi, 1):
            pol = max(3 * q.d, 7.0)
            stopka = [b.walec(t, (xr, zn * (y - 9), 0), (xr, zn * (y + 6), 0)), b.blok((xr, przod), (zn * (y - pol), zn * (y + 4)), (-pol * 0.7, pol * 0.7))]
            q.druk(f"Stopka naroża {i}", b.scal(stopka, [b.walec(r, (xr, zn * (y - max(pol, 9) - 1), 0), (xr, zn * (y + 12), 0)), *b.rowek(osie, q.r, przod + 1)]))
    otwory = _gniazdo_w_blasze(q) + [(b.PRZELOT_3, y, z) for y, z in sruby]
    for y, z in sruby:
        q.dodaj("Wkręt M3 × 10", _wkret_m3(-BLACHA, y, z), "sruba", "od tyłu blachy w słupek")
    _blacha(q, otwory + _wspornik_masztu(q, [], zajete_kolo=pusty + 6))


def _wkret_m3(x, y, z, kierunek=1, dlugosc=10):
    return b.wzdluz_x(1.3, *sorted((x, x + kierunek * dlugosc)), y, z).fuse(b.wzdluz_x(2.75, *sorted((x, x - kierunek * 1.8)), y, z))


def _wspornik_masztu(q, zajete, zajete_kolo=0.0):
    """Ramka za blachą: w środku jest miejsce na wtyk, z tyłu siedzi maszt. Zwraca otwory w blasze."""
    if not q.p["maszt"]:
        return []
    wtyk = q.gniazdo.wtyk if q.gniazdo else (q.kabel.srednica + 4, 12.0)
    rm, wneka = q.p["maszt_fi"] / 2, max(wtyk[0] + 6, q.gniazdo.obrys + 3 if q.gniazdo else 0)
    glebokosc = wtyk[1] + (q.gniazdo.grubosc + 4 if q.gniazdo else 4)
    pol_y, pol_z = max(wneka / 2 + 8, rm + 12), max(wneka / 2 + 5, 14.0)
    if any(abs(y - pol_y) < 8 or y < pol_y for y in zajete):
        # Łby wkrętów dystansu muszą zostać obok ramki albo w jej wnęce.
        pol_y = max(pol_y, max(zajete) + 8)
    if zajete_kolo:
        pol_y, pol_z, wneka = max(pol_y, zajete_kolo + 14), max(pol_z, zajete_kolo + 12), max(wneka, 2 * zajete_kolo + 8)
    by, bz = q.rodzina.reflektor(q.p, q.w)
    if 2 * pol_y > by or 2 * pol_z > bz:
        raise ValueError("Wspornik masztu nie mieści się za tym reflektorem. Zmniejsz średnicę masztu, wybierz mniejsze złącze albo wyłącz obejmę.")
    x1, x2 = -BLACHA - glebokosc, -BLACHA
    x_m = x1 - 4 - rm
    ramka = b.srodkowy((x_m + 0.75, x2), 0, 0, 2 * pol_y, 2 * pol_z)
    odejmij = [b.blok((x1, x2 + 1), (-wneka / 2, wneka / 2), (-pol_z - 1, wneka / 2)), b.walec(rm + 0.2, (x_m, 0, -100), (x_m, 0, 100))]
    odejmij += [b.wzdluz_x(4.0, x2 - 3.2, x2 + 1, zn * y) for y in zajete for zn in (1, -1) if y < pol_y + 4]
    wkrety = [(a * (pol_y - 4), c * (pol_z - 4)) for a in (1, -1) for c in (1, -1)]
    odejmij += [b.wzdluz_x(b.PILOT_3 / 2, x2 - 9.5, x2 + 1, y, z) for y, z in wkrety]
    sruby = [(a * (rm + 5.5), c * (pol_z - 5.5)) for a in (1, -1) for c in (1, -1)]
    # Nakrętki M4 wchodzą od strony blachy, więc trzeba je włożyć przed przykręceniem wspornika.
    odejmij += [b.wzdluz_x(2.25, x_m - 50, x2 + 1, y, z) for y, z in sruby]
    glebokosc_nakretki = x_m + rm + 6
    odejmij += [b.szesciokat(7.3, max(glebokosc_nakretki, x_m + 6), x2 + 1, y, z) for y, z in sruby]
    q.druk("Wspornik masztu", b.scal([ramka], odejmij), "drukuj blachą do stołu")
    nakladka = b.srodkowy((x_m - rm - 5, x_m - 0.75), 0, 0, 2 * (rm + 11), 2 * pol_z)
    q.druk("Nakładka masztu", b.scal([nakladka], [b.walec(rm + 0.2, (x_m, 0, -100), (x_m, 0, 100)),
                                                 *[b.wzdluz_x(2.25, x_m - 60, x_m, y, z) for y, z in sruby]]))
    dlugosc = max(glebokosc_nakretki, x_m + 6) + 3.4 - (x_m - rm - 5)
    handlowa = next(x for x in (20, 25, 30, 35, 40, 45, 50, 60, 70, 80) if x >= dlugosc)
    for y, z in sruby:
        a = x_m - rm - 5
        q.dodaj(f"Śruba M4 × {handlowa} z nakrętką", b.wzdluz_x(2.0, a, a + handlowa, y, z).fuse(
            [b.wzdluz_x(3.6, a - 2.6, a, y, z), b.szesciokat(7.0, max(glebokosc_nakretki, x_m + 6), max(glebokosc_nakretki, x_m + 6) + 3.2, y, z)]), "sruba", "ściska maszt")
    for y, z in wkrety:
        q.dodaj("Wkręt M3 × 10", _wkret_m3(0.0, y, z, -1), "sruba", "od przodu blachy we wspornik")
    q.dodaj("Maszt (poglądowo)", b.walec(rm, (x_m, 0, -max(80, 2.5 * pol_z)), (x_m, 0, max(80, 2.5 * pol_z))), "nosnik", f"rura Ø {2 * rm:g} mm")
    return [(b.PRZELOT_3, y, z) for y, z in wkrety]


def buduj_podwojny(q):
    buduj_biquad(q, True)


def buduj_biquad_yagi(q):
    osemki = q.rodzina.osemki(q.p, q.w)
    boki = [bok for _, _, bok in osemki]
    q_min, q_max = min(boki) / 2 ** 0.5, max(boki) / 2 ** 0.5
    if q.p["nosnik"] == "szpilka":
        # Pręty idą przez środki rombów: tam nie ma drutu, a środek ósemki zostaje wolny na kabel.
        n = b.Nosnik({**q.p, "ile_szpilek": 2}, rozstaw_szpilek=q_min + q_max)
    else:
        n = _nosnik_we_wcieciu(q)
    q.dodaj_przewody()
    granice = []
    for znak, x, bok in osemki:
        dodaj, odejmij, tyl = _belka_osemki(q, x, bok, znak == "W")
        przod = x + q.d / 2
        if n.szpilka:
            dodaj += n.tuleja(tyl, przod)
            dziury = []
        else:
            tyl_tulei = przod - 9.0
            szyjka = b.blok((tyl, przod), (-4, 4), (n.gora, 0))
            nowe, dziury = n.blokada(przod - 4.5)
            dodaj += [*n.tuleja(tyl_tulei, przod), szyjka, *nowe]
            tyl = tyl_tulei
        if znak == "W":
            odejmij.append(b.wzdluz_x(q.kabel.srednica / 2 + 0.2, tyl - 1, przod + 1))
        q.druk(f"Uchwyt ósemki {znak}", b.scal(dodaj, [*odejmij, *n.otwor(tyl, przod), *dziury]), "drukuj tyłem do stołu")
        granice.append((tyl, przod))
    if any(c - a < 0.5 for (_, a), (c, _) in zip([(0.0, 0.0)] + granice, granice)):
        raise ValueError("Ósemki są zbyt blisko siebie na te uchwyty. Wybierz cieńszy drut albo pręty gwintowane zamiast profilu.")
    otwory, wyciecie = _gniazdo_w_blasze(q), None
    if n.szpilka:
        otwory += _szpilki_przez_blache(q, n, granice)
    else:
        otwory += _profil_przez_blache(q, n, granice, [x for _, x, _ in osemki])
        if not n.okragly:
            wyciecie = n.szer + 0.6, n.wys + 0.6, 0.0, n.z
    _blacha(q, otwory, wyciecie)


def _nosnik_we_wcieciu(q):
    """Profil biegnie pod środkiem ósemek, we wcięciu między rombami, z zapasem od drutu."""
    n = b.Nosnik(q.p)
    odstep = n.polowa + n.wys / 2 + b.SCIANKA + 1.5 * q.d + 2.0
    return b.Nosnik(q.p, z=-odstep)


def _szpilki_przez_blache(q, n, granice):
    """Blacha jest jednym z ogniw: tulejka, uchwyt, tulejka, a za blachą nakrętka i wspornik masztu."""
    for (_, a), (c, _) in zip([(0.0, 0.0)] + granice, granice):
        _dodaj_tulejki(q, n, a, c)
    x1, x2 = -BLACHA, granice[-1][1]
    for strona, x in ((-1, x1), (1, x2)):
        for s in _pary(b.nakretki(n, x, strona)):
            q.dodaj(f"Nakrętka M{n.sruba} z podkładką", s, "sruba", "")
    zapas = b.NAKRETKI[n.sruba][1] + 3
    q.nosnik_gotowy(n, x1 - zapas, x2 + zapas, [])
    y = n.osie[0][0]
    otwory = _wspornik_masztu_przy_szpilkach(q, y, zapas)
    return otwory + [(n.szer + 0.4, zn * y, 0.0) for zn in (1, -1)]


def _wspornik_masztu_przy_szpilkach(q, y, wystaje):
    """Ten sam wspornik co w biquadzie, tylko z miejscem na nakrętki szpilek."""
    przed = len(q.czesci)
    otwory = _wspornik_masztu(q, [y])
    na_plasko = b.NAKRETKI[int(q.p["szpilka_m"])][0]
    for i in range(przed, len(q.czesci)):
        c = q.czesci[i]
        if c.nazwa == "Wspornik masztu":
            wneki = [b.wzdluz_x(na_plasko * 0.62 + 0.8, -BLACHA - wystaje - 1.5, 1, zn * y) for zn in (1, -1)]
            q.czesci[i] = Czesc(c.nazwa, b.scal([c.ksztalt], wneki), c.rodzaj, c.opis)
    return otwory


def _profil_przez_blache(q, n, granice, osie):
    """Profil przechodzi przez wycięcie w blasze. Za nią siedzi kołnierz i obejma masztu."""
    kolnierz_x = (-BLACHA - 10.0, -BLACHA)
    pol = n.polowa + 9
    wkrety = [(zn * (pol - 4), n.z) for zn in (1, -1)]
    tuleja = b.scal([*n.tuleja(*kolnierz_x), b.srodkowy((-BLACHA - 5, -BLACHA), 0, n.z, 2 * pol, n.wys + 2 * b.SCIANKA), *n.blokada(-BLACHA - 5)[0]],
                    [*n.otwor(*kolnierz_x), *n.blokada(-BLACHA - 5)[1], *[b.wzdluz_x(b.PILOT_3 / 2, -BLACHA - 11, 1, y, z) for y, z in wkrety]])
    q.druk("Kołnierz nośnika za blachą", tuleja)
    for y, z in wkrety:
        q.dodaj("Wkręt M3 × 10", _wkret_m3(0.0, y, z, -1), "sruba", "od przodu blachy w kołnierz")
    tyl = kolnierz_x[0]
    if q.p["maszt"]:
        wtyk = q.gniazdo.wtyk[1] + q.gniazdo.grubosc + 6 if q.gniazdo else 15
        o = b.Obejma(n, 0, q.p["maszt_fi"], 5 if q.p["maszt_fi"] > 14 else 4)
        x_o = min(tyl - 4, -BLACHA - wtyk) - o.pol_x
        q.obejma(n, x_o)
        tyl = x_o - o.pol_x
    q.blokada_w_wykazie(n, len(granice) + 2)
    q.nosnik_gotowy(n, tyl - KONIEC_NOSNIKA, granice[-1][1] + KONIEC_NOSNIKA, [*osie, -5.0])
    otwory = [(b.PRZELOT_3, y, z) for y, z in wkrety]
    return otwory + [(n.szer + 0.6, 0.0, n.z)] if n.okragly else otwory


# --- Ground Plane --------------------------------------------------------

def _pionowo(ksztalt):
    """Klocki gniazd leżą wzdłuż X; tu ta oś ma patrzeć w górę."""
    ksztalt = ksztalt.copy()
    ksztalt.rotate(b.V(), b.Y, -90)
    return ksztalt


def buduj_gp(q):
    """Głowica na rurę: gniazdo leży kołnierzem w kieszeni, a przeciwwagi wychodzą z jego otworów przez rowki."""
    g, fi = q.gniazdo, q.p["maszt_fi"]
    if g is None or len(g.miejsca) != 4:
        raise ValueError("Ground Plane potrzebuje gniazda z kołnierzem na 4 otwory, bo w nich siedzą przeciwwagi. Wybierz SMA, RP-SMA, N albo UHF.")
    if fi - 4 < g.wtyk[0] + 1:
        raise ValueError(f"Wtyk {g.nazwa.split(',')[0]} ma Ø {g.wtyk[0]:g} mm i musi wejść do rury. Potrzebna rura co najmniej Ø {g.wtyk[0] + 5:.0f} mm.")
    if q.d > g.otwor + 0.5 and g.otwor < 3:
        q.uwagi.append(f"Przeciwwagi Ø {q.d:g} mm nie wejdą w otwory Ø {g.otwor:g} mm. Zeszlifuj końce albo przylutuj je do kołnierza z wierzchu.")
    r_k, spadek = g.promien_otworow, sin(radians(q.p["kat_P"])) / cos(radians(q.p["kat_P"]))
    r_z = max(r_k + g.otwor / 2 + 7.0, fi / 2 + 3.5)
    wys = (r_z - r_k) * spadek + 1.5 * q.r + 5.0 - _poczatek_przeciwwagi(q, g)
    tuleja = 30.0
    _druty_gp(q, g, r_k)
    pol = g.kolnierz[0] / 2 + 0.15
    odejmij = [b.srodkowy((-g.grubosc, 1), 0, 0, 2 * pol, 2 * pol), b.wzdluz_x(g.wtyk[0] / 2 + 0.5, -wys - 1, 1), b.wzdluz_x((fi + q.p["luz"]) / 2, -wys - tuleja - 1, -wys)]
    kat_osi = [45 + 90 * n for n in range(4)]
    odejmij = [_pionowo(x) for x in odejmij] + [_rowek_przeciwwagi(q, g, r_k, r_z, spadek, k) for k in kat_osi]
    katy_wkretow = [0, 90, 180, 270]
    r_w = r_z - 3.2
    odejmij += [b.walec(b.PILOT_2 / 2, (r_w * cos(radians(k)), r_w * sin(radians(k)), -8.5), (r_w * cos(radians(k)), r_w * sin(radians(k)), 1)) for k in katy_wkretow]
    odejmij += [b.walec(b.PILOT_2 / 2, (zn * (fi / 2 - 1), 0, -wys - tuleja / 2), (zn * (r_z + 1), 0, -wys - tuleja / 2)) for zn in (1, -1)]
    q.druk("Głowica na rurę", b.scal([b.walec(r_z, (0, 0, -wys - tuleja), (0, 0, 0))], odejmij), "drukuj górą do stołu")
    docisk = [b.walec(r_z, (0, 0, 0), (0, 0, 3.0))]
    dziury = [b.walec(g.przepust / 2 + 1.0, (0, 0, -1), (0, 0, 4))]
    dziury += [b.walec(g.otwor / 2 + 1.3, (r_k * cos(radians(k)), r_k * sin(radians(k)), -1), (r_k * cos(radians(k)), r_k * sin(radians(k)), 2.0)) for k in kat_osi]
    dziury += [b.walec(b.PRZELOT_2 / 2, (r_w * cos(radians(k)), r_w * sin(radians(k)), -1), (r_w * cos(radians(k)), r_w * sin(radians(k)), 4)) for k in katy_wkretow]
    q.druk("Docisk kołnierza", b.scal(docisk, dziury))
    q.dodaj(f"Złącze {g.nazwa}", _pionowo(b.bryla_gniazda(g, 0.0)), "zlacze", g.zrodlo)
    for k in katy_wkretow:
        w = b.wkret(3.0, 0, 0)
        w = _pionowo(w)
        w.translate(b.V(r_w * cos(radians(k)), r_w * sin(radians(k)), 0))
        q.dodaj("Wkręt 2 × 10", w, "sruba", "docisk do głowicy")
    for _ in (1, 2):
        q.dodaj("Wkręt 2 × 10", Part.Shape(), "sruba", "trzyma głowicę na rurze")
    rura = b.walec(fi / 2, (0, 0, -wys - 150), (0, 0, -wys)).cut(b.walec(fi / 2 - 2, (0, 0, -wys - 151), (0, 0, 1)))
    q.dodaj("Rura masztu", rura, "nosnik", f"rura Ø {fi:g} mm, w środku co najmniej Ø {g.wtyk[0] + 1:.0f} mm")
    q.dodaj_kabel([(0, 0, -g.grubosc - g.wylot - 1), (0, 0, -wys - 145)], "50 Ω, wtyk od dołu, kabel w rurze")


def _druty_gp(q, g, r_k):
    """Promiennik stoi na styku gniazda, a każda przeciwwaga zaczyna się w swoim otworze kołnierza."""
    x, dol, kat = q.przewody[0], q.p["szcz_gp"], radians(q.p["kat_P"])
    q.dodaj("W • promiennik", b.walec(q.d / 2, (0, 0, dol + 3.5), (0, 0, q.w["l_W"])), "metal",
            f"Ø {q.d:g} mm, {q.w['l_W'] - dol:.1f} mm od izolatora do końca")
    dlugosc, start = q.w["l_P"] - r_k, _poczatek_przeciwwagi(q, g)
    for n in range(4):
        az = radians(45 + 90 * n)
        a = r_k * cos(az), r_k * sin(az), start
        c = (r_k + dlugosc * cos(kat)) * cos(az), (r_k + dlugosc * cos(kat)) * sin(az), start - dlugosc * sin(kat)
        q.dodaj("P • przeciwwaga", b.walec(q.d / 2, a, c), "metal", f"Ø {x.srednica:g} mm, {dlugosc:.1f} mm od otworu kołnierza")


def _poczatek_przeciwwagi(q, g):
    """Wysokość osi drutu przy kołnierzu. Za gruby na otwór drut lutuje się pod kołnierzem."""
    return -g.grubosc / 2 - (q.d / 2 + g.grubosc / 2) * (q.d > g.otwor)


def _rowek_przeciwwagi(q, g, r_k, r_z, spadek, kat):
    """Rowek otwarty od góry: drut schodzi w nim od otworu kołnierza na zewnątrz."""
    r, c = q.r + 0.1, r_z + 1
    a, dno = r_k - r - 1.0, _poczatek_przeciwwagi(q, g) - r * (1 + spadek * spadek) ** 0.5 - 0.3
    spod = [(a, dno), (r_k, dno), (c, dno - (c - r_k) * spadek)]
    punkty = [b.V(x, -r, z) for x, z in [*spod, (c, 1.0), (a, 1.0)]]
    bryla = Part.Face(Part.makePolygon(punkty + punkty[:1])).extrude(b.V(0, 2 * r, 0))
    bryla.rotate(b.V(), b.Z, kat)
    return bryla


# --- LPDA ----------------------------------------------------------------

class _DwieRurki(b.Nosnik):
    """Linia zasilająca jako nośnik: dwie rurki jedna nad drugą."""

    def __init__(self, q, odstep):
        p = {**q.p, "nosnik": "rurka", "boom": q.p["fi_linii"], "wys": q.p["fi_linii"], "scianka_n": 1.0, "szpilka_m": 4, "ile_szpilek": 1}
        super().__init__(p)
        self.osie, self.wys, self.odstep = ((0.0, odstep / 2), (0.0, -odstep / 2)), odstep + self.szer, odstep

    def tuleja(self, x1, x2):
        return [b.srodkowy((x1, x2), 0, 0, 2 * self.polowa, self.wys + 2 * b.SCIANKA)]


def buduj_lpda(q):
    d_linii, scianka = q.p["fi_linii"], 1.0
    if q.d > 0.6 * d_linii:
        raise ValueError("Elementy są za grube na te rurki. Zwiększ średnicę rurek nośnika albo zmniejsz średnicę pręta.")
    if q.kabel.srednica > d_linii - 2 * scianka - 0.3:
        raise ValueError(f"Kabel Ø {q.kabel.srednica:g} mm nie wejdzie do rurki Ø {d_linii:g} mm ze ścianką 1 mm. Wybierz cieńszy kabel albo grubsze rurki.")
    n = _DwieRurki(q, q.rodzina.odstep_rurek(q.p, q.w))
    dipole, stub = q.rodzina.dipole(q.p, q.w), q.w["stub"]
    _elementy_lpda(q, n, dipole)
    x_przod, x_zwarcia = dipole[0][0], -stub
    nos = (x_przod + q.d / 2 + 4, x_przod + q.d / 2 + 22)
    q.druk("Nosek zasilania", _nosek(q, n, nos), "chroni połączenie kabla z rurkami")
    granice = [nos, *_dystanse(q, n, [x for x, _ in dipole], x_zwarcia)]
    q.dodaj("Mostek zwierający", b.srodkowy((x_zwarcia - 3, x_zwarcia), 0, 0, 6, n.odstep - n.szer + 0.4), "metal", "blaszka albo śruba łącząca obie rurki")
    tyl = x_zwarcia - 8
    if q.p["maszt"]:
        o = b.Obejma(n, 0, q.p["maszt_fi"], 5 if q.p["maszt_fi"] > 14 else 4)
        q.obejma(n, tyl - o.pol_x)
        granice.append((tyl - 2 * o.pol_x, tyl))
        tyl -= 2 * o.pol_x + 4
    q.blokada_w_wykazie(n, len(granice))
    koniec = tyl - 14 if q.gniazdo and q.miejsce == "tyl_linii" else tyl - 10
    for nazwa, (_, z) in zip(("górna", "dolna"), n.osie):
        rurka = b.wzdluz_x(d_linii / 2, koniec, nos[0] + 8, 0, z).cut(b.wzdluz_x(d_linii / 2 - scianka, koniec - 1, nos[1], 0, z))
        q.dodaj(f"Rurka linii, {nazwa}", rurka, "metal", f"rurka Ø {d_linii:g} × {scianka:g} mm, {nos[0] + 8 - koniec:.1f} mm")
    _kabel_lpda(q, n, koniec, nos)


def _elementy_lpda(q, n, dipole):
    """Połówki elementów na przemian w górnej i dolnej rurce. To jest odwrócenie fazy, którego wymaga teoria."""
    for i, (x, l) in enumerate(dipole):
        numer = len(dipole) - i
        strony = ("górnej", "dolnej") if i % 2 == 0 else ("dolnej", "górnej")
        for zn in (1, -1):
            z = zn * (-1) ** i * n.odstep / 2
            wejscie = n.szer / 2 - 1.5
            q.dodaj(f"E{numer} • połówka dipola", b.walec(q.d / 2, (x, zn * wejscie, z), (x, zn * l / 2, z)), "metal",
                    f"Ø {q.d:g} mm, {l / 2 - wejscie:.1f} mm; od przodu prawa w {strony[0]}, lewa w {strony[1]} rurce")


def _dystanse(q, n, osie, x_zwarcia):
    """Klocki utrzymujące odstęp rurek: co ok. 150 mm, w przerwach między elementami."""
    punkty = sorted([*osie, x_zwarcia])
    przerwy = [(a, c) for a, c in zip(punkty, punkty[1:]) if c - a > q.d + 13]
    wybrane, ostatni = [], osie[0]
    for a, c in reversed(przerwy):
        srodek = (a + c) / 2
        if ostatni - srodek >= 90 or (a, c) == przerwy[0]:
            wybrane.append(srodek)
            ostatni = srodek
    for x in wybrane:
        nowe, dziury = n.blokada(x)
        q.druk("Dystans rurek", b.scal(n.tuleja(x - 5, x + 5) + nowe, [*n.otwor(x - 5, x + 5), *dziury]), f"odstęp osi {n.odstep:.2f} mm")
    return [(x - 5, x + 5) for x in wybrane]


def _nosek(q, n, nos):
    x1, x2 = nos
    wneka = b.srodkowy((x1 + 8, x2 - 2.5), 0, 0, n.szer, n.wys - 1)
    return b.scal([b.srodkowy(nos, 0, 0, 2 * n.polowa, n.wys + 2 * b.SCIANKA)],
                  [wneka, *[b.wzdluz_x((n.szer + n.luz) / 2, x1 - 1, x1 + 8.1, y, z) for y, z in n.osie]])


def _kabel_lpda(q, n, koniec, nos):
    """Kabel biegnie w dolnej rurce i dlatego nie zakłóca anteny. Ekran łączy się z rurką dopiero na przodzie."""
    z = -n.odstep / 2
    przod = nos[0] + 10
    if not (q.gniazdo and q.miejsce == "tyl_linii"):
        q.dodaj_kabel([(koniec - 60, 0, z), (przod, 0, z)], "50 Ω, w dolnej rurce aż do noska")
        return
    g = q.gniazdo
    pol = max(g.obrys / 2 + 2, n.polowa)
    x1 = koniec - 26
    spod, gora = min(z - g.obrys / 2 - 2, -n.wys / 2 - 3), n.wys / 2 + 3
    dodaj = [b.blok((x1, koniec + 12), (-pol, pol), (spod, max(gora, z + g.obrys / 2 + 2)))]
    odejmij = [*n.otwor(koniec, koniec + 12), b.blok((x1 + b.TYL_SKRZYNKI, koniec + 0.5), (-pol + 3, pol + 1), (spod + 3, gora - 3)),
               *b.otwory_gniazda(g, x1, 0, z, b.TYL_SKRZYNKI)]
    q.druk("Kubek złącza", b.scal(dodaj, odejmij), "drukuj gniazdem do stołu")
    q.dodaj_gniazdo(x1, 0, z, b.TYL_SKRZYNKI)
    q.dodaj_kabel([(x1 + b.TYL_SKRZYNKI + g.koncowka[1], 0, z), (przod, 0, z)], "50 Ω, w dolnej rurce aż do noska")
