"""Złożenia: z wymiarów anteny powstaje komplet części, od pręta po nakrętkę.

Każda funkcja `buduj_*` zwraca [Czesc] w położeniu montażowym. X biegnie wzdłuż nośnika, do przodu.
"""
from qfh_studio.jezyk import T

from dataclasses import replace
from math import atan2, cos, degrees, hypot, radians, sin

import Part

from . import bryly as b, krawedzie, nosnik, rf, stojace, wiszace
from .bryly import Czesc
from .wykaz import JEDEN_DRUT

BLACHA = 1.0
KONIEC_NOSNIKA = 12.0       # tyle nośnika wystaje poza ostatni uchwyt
ZAPAS_DRUKU = 0.5
NA_SRUBY = 8.0              # mm między uchwytami na łeb jednej śruby i nakrętkę drugiej


class Projekt(nosnik.Plan):
    """Plan anteny zamieniony w części."""
    SKRZYNKA = b.Skrzynka

    def __init__(self, rodzina, p, w, dopasowanie):
        super().__init__(rodzina, p, w, dopasowanie)
        self.czesci = []
        nosnik.ustal_zlacze(self)

    def dodaj(self, nazwa, ksztalt, rodzaj, opis="", material="", os=()):
        if rodzaj == "sruba":
            material = material or "stal"
            opis = "; ".join(filter(None, ({"stal": T("stal"), "pa": T("poliamid (nylon)")}[material], opis)))
        self.czesci.append(Czesc(nazwa, ksztalt, rodzaj, opis, material, os))

    def skrec(self, m, od, do, obrot=lambda k: k):
        """Śruba, która ściska warstwy druku. Powyżej 300 MHz stalowa stałaby zbyt blisko drutu, więc jest z poliamidu."""
        nazwa, bryla = b.sruba_przelotowa(m, od, do)
        self.dodaj(nazwa, obrot(bryla), "sruba", T("na wylot, ściska warstwy druku"), "pa" if self.p["f"] > 300 else "stal")

    def material_srub_masztu(self):
        return self.p.get("material_srub_masztu", "stal")

    def dodaj_maszt(self, nazwa, ksztalt, opis):
        material = self.p.get("material_masztu", "metal")
        opis += "; " + (T("laminat szklany GFRP (bez włókna węglowego)") if material == "gfrp" else T("metal (stal lub aluminium)"))
        self.dodaj(nazwa, ksztalt, "nosnik", opis, material)

    def druk(self, nazwa, ksztalt, opis=T("PETG albo ASA")):
        self.dodaj(nazwa, ksztalt, "druk", opis)

    # --- Rzeczy wspólne ---

    def dodaj_przewody(self):
        for x in self.przewody:
            self.dodaj(f"{x.znak} • {x.nazwa}", b.drut(x.osie, x.srednica), "metal", _opis_drutu(self, x), os=(x.osie, x.srednica))

    def dodaj_skrzynke(self, s):
        """Pokrywa, wkręty i gniazdo; sam korpus jest częścią większego uchwytu."""
        self.druk("Pokrywa skrzynki", s.pokrywa(), T("Zatrzaski: PETG/ASA, sprawdź próbkę") if s.pokrycie == "zatrzask" else T("PETG albo ASA"))
        if s.pokrycie == "tpu":
            self.druk("Uszczelka pokrywy TPU", s.uszczelka(), T("TPU, płaska, 1 mm; przepusty zabezpiecz osobno"))
        if s.pokrycie != "wkrety":
            self.uwagi.append(T("Pokrywa alternatywna wymaga fizycznej próby pasowania; puszka nie ma potwierdzonej szczelności."))
        for nazwa, w in s.wkrety():
            self.dodaj(nazwa, w, "sruba", T("na wylot, ściska warstwy druku") if s.na_wylot else T("samogwintujący"), "pa" if s.na_wylot and self.p["f"] > 300 else "")
        if s.gniazdo:
            self.dodaj_gniazdo(s.tyl, 0.0, s.z, nosnik.TYL_SKRZYNKI)

    def dodaj_gniazdo(self, x, y, z, plyta):
        self.dodaj(f"Złącze {self.gniazdo.nazwa}", b.bryla_gniazda(self.gniazdo, x, y, z, plyta), "zlacze", self.gniazdo.zrodlo)
        opis = "M3 × 10" if self.gniazdo.otwor > 3 else "2 × 10"
        for w in _pary(b.wkrety_gniazda(self.gniazdo, x, y, z)):
            self.dodaj(f"Wkręt {opis}", w, "sruba", T("samogwintujący"))

    def dodaj_kabel(self, punkty, opis=""):
        srednica = self.kabel.srednica
        self.dodaj(f"Kabel {self.kabel.nazwa.split(',')[0]}", b.drut([punkty], srednica), "kabel", opis or self.opis_kabla())

    def opis_kabla(self):
        if not self.linia:
            return T("50 Ω, od P1 i P2 do gniazda")
        d = self.dopasowanie
        lt = self.p["vf"] * _fala(self.p) / 4
        return T("najpierw {0} × {1} po {2:.1f} mm ekranu, dalej 50 Ω").format(d.kable, self.linia.nazwa.split(',')[0], lt)

    def nosnik_gotowy(self, n, x1, x2, osie):
        """Dodaje nośnik: gotowy, drukowany z odcinków albo szpilki."""
        opisy = {"rurka": T("rurka Ø {0:g} mm").format(n.szer), "profil": T("profil {0:g} × {1:g} mm").format(n.szer, n.wys)}
        opisy.update({"pret_izol": T("pręt gładki Ø {0:g} mm").format(n.szer), "rurka_izol": T("rurka Ø {0:g}/{1:g} mm").format(n.szer, n.szer - 2*n.scianka)})
        material = n.tworzywo if n.rodzaj in nosnik.OKRAGLE_IZOLACYJNE else "metal" if n.metalowy else T("laminat, PVC albo drewno, nie metal")
        if nosnik.za_gruby(n, self.p["f"]):
            self.uwagi.append(T("Metalowy nośnik ma ponad λ/10 grubości, więc jego wpływ jest policzony tylko w przybliżeniu. Cieńszy będzie pewniejszy."))
        if n.szpilka and n.metalowy:
            self.uwagi.append(T("UWAGA RF: metalowe szpilki to wariant eksperymentalny. Model nie uwzględnia gwintu, nakrętek ani wszystkich prądów wspólnych; porównaj pomiar z nośnikiem izolacyjnym."))
        if not n.metalowy:
            self.uwagi.append(T("UWAGA RF: nośnik i uchwyty są dielektrykami, których przenikalności i strat model nie uwzględnia. Zmierz antenę po złożeniu."))
        if self.rodzina.KLUCZ in ("yagi", "krzyzowa"):
            self.uwagi.append(T("Warsztat: w Częściach i modułach dostępny jest wzornik wiercenia boomu i tulejka izolacyjna; są niezależnymi narzędziami, nie zamiennikami automatycznie wyliczonego złożenia."))
        if self.rodzina.KLUCZ in ("moxon", "qq", "delta"):
            self.uwagi.append(T("Warsztat: piasta rozpórek i izolator końcówek Moxona są dostępne jako niezależne moduły. Dobierz ich wymiary do geometrii przewodników z projektu."))
        dlugosc = x2 - x1
        if n.rodzaj == "druk":
            self._nosnik_drukowany(n, x1, x2, osie)
        elif n.szpilka:
            for s in n.bryla(x1, x2):
                self.dodaj(f"Pręt gwintowany M{n.sruba}", s, "nosnik", f"M{n.sruba} × {dlugosc:.0f} mm, " + (T("stal") if n.metalowy else T("poliamid albo laminat, nie metal")), "metal" if n.metalowy else "izolator")
        else:
            self.dodaj("Nośnik", n.bryla(x1, x2)[0], "nosnik", f"{opisy[n.rodzaj]}, {dlugosc:.0f} mm, {material}", "metal" if n.metalowy else "izolator")

    def _nosnik_drukowany(self, n, x1, x2, osie):
        limit = max(self.p["x"], self.p["y"]) - ZAPAS_DRUKU
        zajete = [(o - 9 - LACZNIK / 2, o + 9 + LACZNIK / 2) for o in osie]
        konce = _podzial(x1, x2, limit, zajete)
        for i, (a, c) in enumerate(zip(konce, konce[1:]), 1):
            self.druk(f"Nośnik, odcinek {i}", n.bryla(a, c)[0], T("{0:.1f} mm, drukuj leżący").format(c - a))
        for x in konce[1:-1]:
            wnetrze = n.szer - 2 * n.scianka - n.luz, n.wys - 2 * n.scianka - n.luz
            if min(wnetrze) < 3:
                raise ValueError(T("Nośnik drukowany jest za cienki na łącznik w środku. Zwiększ przekrój albo zmniejsz ściankę."))
            self.druk("Łącznik odcinków", krawedzie.zlagodz(b.srodkowy((x - LACZNIK / 2, x + LACZNIK / 2), 0, n.z, *wnetrze)), T("wklej do połowy w każdy odcinek"))

    def wymiary_obejmy(self, n, x=0.0):
        return b.Obejma(n, x, self.p["maszt_fi"], self.material_srub_masztu() == "stal")

    def obejma(self, n, x):
        o = self.wymiary_obejmy(n, x)
        self.druk("Obejma masztu, korpus", o.korpus())
        if not o.cybanty:
            self.druk("Obejma masztu, nakładka", o.nakladka(), T("PETG albo ASA; drukuj na sztorc, osią masztu w górę"))
        for nazwa, s in o.sruby():
            opis = T("wewnętrzna szerokość {0:.0f} mm; ściska maszt").format(2 * (o.r + 2.0)) if o.cybanty else T("ściska maszt")
            self.dodaj(nazwa, s, "sruba", opis, self.material_srub_masztu())
        self.dodaj_maszt("Maszt (poglądowo)", o.maszt(max(120.0, 3 * o.pol_z)), T("rura Ø {0:g} mm").format(o.fi))

    def obejmy_dzielone(self, n):
        wybor = n.rodzaj in nosnik.OKRAGLE_IZOLACYJNE and self.p.get("obejmy_n") == "dzielone"
        if wybor and not 4 <= n.szer <= 12:
            raise ValueError(T("Obejmy dzielone sprawdzono dla Ø4–12 mm. Zmień średnicę albo wybierz uchwyty wsuwane."))
        return wybor

    def blokada_w_wykazie(self, n, ile):
        if n.szpilka:
            return
        for _ in range(ile):
            self.dodaj("Wkręt 2 × 10", Part.Shape(), "sruba", T("dociska uchwyt do nośnika"))


LACZNIK = 36.0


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
            raise ValueError(T("Nie ma miejsca na łączenie odcinków nośnika. Wybierz gotowy profil albo większe pole druku."))
        konce.append(x)
    return konce + [x2]


# --- Pręty nad nośnikiem: Yagi, Moxon, dipol ------------------------------

def _blokada(q, n, x):
    return ([], []) if q.obejmy_dzielone(n) else n.blokada(x)


def _obejma_elementu(q, n, korpus, x1, x2, nazwa, obrot=lambda k:k, dodatkowe=()):
    """Dzieli tuleję w osi nośnika, nie ruszając przewodnika ani skrzynki.

    Uszy zaciskają się dwiema śrubami nylonowymi, nie punktowym wkrętem.
    """
    if not q.obejmy_dzielone(n):
        return korpus
    x = (x1+x2)/2
    r = n.szer/2
    z = n.z
    # Nakrętki i łby muszą być dostępne poza materiałem nad i pod uszami.
    bb = korpus.BoundBox
    dostep = korpus.common(b.blok((x1-1,x2+1),(bb.YMin-1,bb.YMax+1),(z+3,z+12)))
    pol_dostepu = max(abs(dostep.BoundBox.YMin),abs(dostep.BoundBox.YMax)) if dostep.Volume > 0 else 0
    y_sr = max(r+6.5,pol_dostepu+3.2)
    szer = y_sr + 3.0
    gap = max(0.6,n.luz+0.2)/2
    # Uszy zachodzą na pierścień i zapewniają ściankę 1,3 mm przy otworze M3.
    pol_ucha = q.moc.grubosc(3.0)
    surowe = b.blok((x1,x2),(-szer,szer),(z-pol_ucha,z+pol_ucha))
    dziury = [b.walec(b.PRZELOT_3/2,(x,y,z-pol_ucha-1),(x,y,z+pol_ucha+1)) for y in (-y_sr,y_sr)]

    def polowki(uszy):
        # Korpus ma już otwór na nośnik. Drugie cięcie tym samym walcem po sklejeniu bywa pomijane, więc uszy dostają swój wcześniej.
        calosc = b.scal([korpus,*uszy.cut(n.otwor(x1,x2)).Solids],[*dziury,*dodatkowe],None)
        bbox = calosc.BoundBox
        zakres = (bbox.XMin-1,bbox.XMax+1),(bbox.YMin-1,bbox.YMax+1)
        return [calosc.common(b.blok(*zakres,zz)).removeSplitter() for zz in ((bbox.ZMin-1,z-gap),(z+gap,bbox.ZMax+1))]
    dolna, gorna = polowki(krawedzie.zlagodz(surowe, b.Z))
    if not (b.czysta(dolna) and b.czysta(gorna)):
        dolna, gorna = polowki(surowe)
    if any(not t.isValid() or len(t.Solids)!=1 for t in (dolna,gorna)):
        raise ValueError(T("Nie można rozdzielić uchwytu na tym nośniku; wybierz mocowanie wsuwane."))
    q.druk("Dolna obejma "+nazwa,obrot(dolna),T("PETG albo ASA; ściskaj lekko"))
    for y in (-y_sr,y_sr):
        dlugosc = 12 if 2*pol_ucha+2.4 <= 12 else 16
        trzpien = b.walec(1.5,(x,y,z-pol_ucha),(x,y,z-pol_ucha+dlugosc))
        leb = b.walec(2.8,(x,y,z-pol_ucha-2),(x,y,z-pol_ucha))
        nakretka = b.walec(3.0,(x,y,z+pol_ucha),(x,y,z+pol_ucha+2.4))
        q.dodaj(f"Śruba nylonowa M3 × {dlugosc} z nakrętką",obrot(trzpien.fuse([leb,nakretka])),"sruba",T("nieprzewodząca, docisk obejmy"), "pa")
    return gorna


def _uchwyt_preta(q, n, x, obrot=lambda k: k):
    """Klocek z poprzecznym otworem na pręt; wkręt od góry trzyma pręt, od dołu nośnik."""
    moc = q.moc
    pol, pol_y = max(q.d / 2 + 3.5, 5.5) + moc.scianka(0.0), moc.dlugosc(max(n.polowa, 10.0)) + 1.5 * moc.zebro[0]
    gora = q.d / 2 + moc.scianka(5.0)
    if moc.sruby:
        # Śruby nad prętem, po obu stronach wkręta: tam pręt najmocniej rozrywa warstwy.
        z_s = q.r + 3.2
        gora = max(gora, z_s + 3.8)
        miejsca = [zn * (pol_y - 4.0) for zn in (1, -1)]
        for y in miejsca:
            q.skrec(3, (x + pol, y, z_s), (x - pol, y, z_s), obrot)
    dodaj = [*n.tuleja(x - pol, x + pol), b.blok((x - pol, x + pol), (-pol_y, pol_y), (n.gora, gora))]
    if moc.zebra and not q.obejmy_dzielone(n):
        dodaj.append(_klin_pod(n, (x - pol, x + pol), n.gora + 0.5, pol_y))
    nowe, dziury = _blokada(q,n,x)
    odejmij = [*n.otwor(x - pol, x + pol), b.walec(q.r, (x, -pol_y - 1, 0), (x, pol_y + 1, 0)), *dziury]
    if q.d >= 2:
        odejmij.append(b.walec(b.PILOT_2 / 2, (x, 0, 0), (x, 0, gora + 1)))
    if moc.sruby:
        odejmij += [b.wzdluz_x(b.PRZELOT_3 / 2, x - pol - 1, x + pol + 1, y, z_s) for y in miejsca]
    return b.scal(dodaj + nowe, odejmij), pol


def _klin_pod(n, x, gora, pol_gora):
    """Zastrzał od szerokiej podpory w dół do ścian uchwytu, pod kątem co najwyżej 45°."""
    dol = max(gora - max(pol_gora - n.polowa, 1.0), n.dol)
    return b.klin(x, gora, dol, pol_gora, min(n.polowa, pol_gora))


def _korpus_skrzynki(s, n, x1=None, q=None):
    """Skrzynka zasilania zrośnięta z uchwytem nośnika."""
    x1 = s.tyl if x1 is None else x1
    pol_y = min(s.pol_y, n.polowa + s.pogrubienie)
    dodaj = [*s.dodaj(), *n.tuleja(x1, s.przod), b.blok((x1, s.przod), (-pol_y, pol_y), (n.gora, s.z - s.pol_z + 1))]
    if s.moc.zebra and not (q and q.obejmy_dzielone(n)):
        dodaj.append(_klin_pod(n, (x1, s.przod), s.z - s.pol_z + 0.5, s.pol_y))
    nowe, dziury = _blokada(q,n,(x1+s.przod)/2) if q else n.blokada((x1+s.przod)/2)
    return b.scal(dodaj + nowe, [*s.odejmij(), *n.otwor(x1, s.przod), *dziury])


def buduj_yagi(q):
    x_w = q.w["a_R"]
    s = q.skrzynka(x_w)
    n = nosnik.nosnik(q, b.Nosnik)
    q.dodaj_przewody()
    osie = [(z, x) for z, x, _ in q.rodzina.polozenia(q.p, q.w)]
    _uchwyty_yagi(q, n, s, osie)
    _wspolne_dla_nosnika(q, n, s, [x for _, x in osie])


def _uchwyty_yagi(q, n, s, osie, obrot=lambda k: k, dopisek=""):
    granice = []
    for znak, x in osie:
        if znak == "W":
            korpus, x1, x2 = _korpus_skrzynki(s, n, q=q), s.tyl, s.przod
        else:
            korpus, pol = _uchwyt_preta(q, n, x, obrot)
            x1, x2 = x - pol, x + pol
        korpus = _obejma_elementu(q,n,korpus,x1,x2,znak+dopisek,obrot)
        q.druk(f"Uchwyt {znak}{dopisek}" if znak != "W" else f"Skrzynka zasilania{dopisek}", obrot(korpus))
        granice.append((x1, x2))
    for (_, a), (c, _), (znak, _) in zip(granice, granice[1:], osie[1:]):
        if q.moc.sruby and 0.5 <= c - a < NA_SRUBY:
            raise ValueError(T("Przy uchwycie {0} nie ma miejsca na łby i nakrętki śrub. Wybierz inny sposób wzmocnienia.").format(znak))
        if c - a < 0.5:
            raise ValueError(T("Uchwyt {0} zachodzi na poprzedni. Zmniejsz średnicę pręta albo gniazdo, albo przenieś złącze na koniec nośnika.").format(znak))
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
        o = q.wymiary_obejmy(n)
        x_o = tyl - 14 - o.pol_x
        q.obejma(n, x_o)
        granice.insert(0, (x_o - o.pol_x, x_o + o.pol_x))
        tyl = x_o - o.pol_x
    if q.gniazdo and q.miejsce == "koniec":
        tyl = _gniazdo_na_koncu(q, n, s, tyl, granice)
    elif not q.gniazdo or q.miejsce != "wibrator":
        _kabel_wzdluz_nosnika(q, n, s, tyl - 25, 0.0)
    q.blokada_w_wykazie(n, len(granice) - sum(c.nazwa.startswith("Dolna obejma ") for c in q.czesci))
    x1, x2 = tyl - (KONIEC_NOSNIKA if not n.szpilka else 0), granice[-1][1] + (KONIEC_NOSNIKA if not n.szpilka else 0)
    if n.szpilka:
        x1, x2 = _tulejki_i_nakretki(q, n, granice)
    q.nosnik_gotowy(n, x1, x2, osie)


def _gniazdo_na_koncu(q, n, s, tyl, granice):
    """Płytka z gniazdem za wszystkim innym. Zwraca nowy tylny koniec."""
    x = tyl - 16 - 12
    z = n.gora + q.gniazdo.obrys / 2 + 4.0
    q.druk("Płytka złącza", b.wspornik_gniazda(n, q.gniazdo, x, z))
    q.dodaj_gniazdo(x, 0.0, z, nosnik.TYL_SKRZYNKI)
    granice.insert(0, (x, x + 12))
    _kabel_wzdluz_nosnika(q, n, s, x + nosnik.TYL_SKRZYNKI + q.gniazdo.koncowka[1], z)
    return x


def _kabel_wzdluz_nosnika(q, n, s, x_od, z_od):
    """Kabel idzie bokiem nośnika, po przeciwnej stronie niż maszt, i wchodzi w tylną ścianę skrzynki."""
    r = max(q.kabel.srednica, q.przewod_w_skrzynce) / 2
    bok = -(max(n.polowa, 10.0) + 2 + r)
    przed = s.tyl - r - 1
    punkty = [(x_od, 0.0, z_od), (x_od + r + 4, 0.0, z_od), (x_od + r + 4, bok, n.z), (przed, bok, n.z), (przed, 0.0, s.z), (s.tyl + nosnik.TYL_SKRZYNKI + 1, 0.0, s.z)]
    if not q.gniazdo:
        punkty = [(x_od, bok, n.z)] + punkty[3:]
    q.dodaj_kabel(punkty)


def _dodaj_tulejki(q, n, x1, x2):
    for t in b.tulejki(n, x1, x2, q.p["z"] - 5):
        dlugosc = t.BoundBox.XLength
        q.druk(f"Tulejka {dlugosc:.1f} mm", t, T("dystans na pręt M{0}, {1:.2f} mm").format(n.sruba, dlugosc))


def _tulejki_i_nakretki(q, n, granice):
    """Szpilka przechodzi przez wszystkie uchwyty; tulejki trzymają odstępy, a nakrętki ściskają całość."""
    for (_, a), (c, _) in zip(granice, granice[1:]):
        _dodaj_tulejki(q, n, a, c)
    x1, x2 = granice[0][0], granice[-1][1]
    for strona, x in ((-1, x1), (1, x2)):
        for s in _pary(b.nakretki(n, x, strona)):
            q.dodaj(f"Nakrętka M{n.sruba} z podkładką", s, "sruba", "", "stal" if n.metalowy else "pa")
    zapas = nosnik.NAKRETKI[n.sruba][1] + 4
    return x1 - zapas, x2 + zapas


def buduj_krzyzowa(q):
    """Obie Yagi na jednym nośniku. Pionowa to ta sama mechanika obrócona o 90° wokół osi nośnika."""
    if q.p["nosnik"] == "szpilka" or (q.p["nosnik"] not in ("rurka", *nosnik.OKRAGLE_IZOLACYJNE) and q.p["boom"] != q.p["wys"]):
        raise ValueError(T("Yagi krzyżowa potrzebuje rurki okrągłej albo profilu kwadratowego. Ustaw jednakową szerokość i wysokość."))
    s = q.skrzynka(q.w["a_R"])
    if s.gniazdo and s.tyl - q.d / 2 - 6 < s.gniazdo.wtyk[1] + 8:
        raise ValueError(T("Za skrzynką nie ma miejsca na wtyk. Wybierz mniejsze złącze albo „Bez gniazda”."))
    n = nosnik.nosnik(q, b.Nosnik)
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
    # Kołnierz gniazda pionowej skrzynki wystaje za nią, w stronę uchwytu z drugiej płaszczyzny.
    # Szerokie obejmy dzielone sięgają dalej, aż pod sam gwint.
    kolnierz = s_v.gniazdo.grubosc + (s_v.gniazdo.wylot if q.moc.stopien and q.obejmy_dzielone(n) else 0.0) if s_v.gniazdo else 0.0
    if any(c - a < 0.5 + (kolnierz if c == s_v.tyl else 0.0) for (_, a), (c, _) in zip(wszystkie, wszystkie[1:])):
        raise ValueError(T("Uchwyty obu płaszczyzn zachodzą na siebie. Zmniejsz średnicę pręta, gniazdo albo liczbę elementów."))
    przed = len(q.czesci)
    q.dodaj_skrzynke(s_v)
    if not q.gniazdo:
        _kabel_wzdluz_nosnika(q, n, s_v, wszystkie[0][0] - 60, 0.0)
    for i in range(przed, len(q.czesci)):
        c = q.czesci[i]
        q.czesci[i] = replace(c, ksztalt=pion(c.ksztalt))
    q.granice = wszystkie
    _wspolne_dla_nosnika(q, n, s, [x for _, x in osie] + [x + dx for _, x in osie])


def buduj_moxon(q):
    x_w = q.w["B"] + q.w["C"] + q.w["D"]
    s = q.skrzynka(x_w)
    n = nosnik.nosnik(q, b.Nosnik)
    q.dodaj_przewody()
    _uchwyty_yagi(q, n, s, [("R", 0.0), ("W", x_w)])
    # Końcówki obu elementów wchodzą w jeden klocek, więc krytyczna przerwa C nie zależy od ręki.
    wejscie = min(8.0, 0.4 * q.w["B"], 0.4 * q.w["D"])
    a, c, bok = q.w["D"] - wejscie, q.w["D"] + q.w["C"] + wejscie, q.r + q.moc.scianka(2.5)
    for zn in (1, -1):
        y = zn * q.w["A"] / 2
        klocek = b.scal([b.srodkowy((a, c), y, 0, 2 * bok, 2 * bok)],
                        [b.wzdluz_x(q.r, a - 1, q.w["D"] + 0.05, y), b.wzdluz_x(q.r, q.w["D"] + q.w["C"] - 0.05, c + 1, y)])
        q.druk("Dystans końcówek", klocek, T("trzyma przerwę C = {0:.2f} mm").format(q.w['C']))
    _wspolne_dla_nosnika(q, n, s, [0.0, x_w])


def buduj_dipol(q):
    ramie = q.w["l_W"] / 2
    s = q.skrzynka(0.0)
    if q.rodzina.wisi(q.p, q.w):
        wiszace.buduj_dipol(q, ramie, radians((180 - q.p["kat"]) / 2))
        return
    n = nosnik.nosnik(q, b.Nosnik)
    q.dodaj_przewody()
    korpus = _korpus_skrzynki(s, n, q=q)
    opadanie = radians((180 - q.p["kat"]) / 2)
    if opadanie:
        korpus = _kanaly_ukosne(q, s, korpus, opadanie)
    _skrzynka_na_nosniku(q, n, s, korpus)


def _skrzynka_na_nosniku(q, n, s, korpus):
    q.druk("Skrzynka zasilania", _obejma_elementu(q, n, korpus, s.tyl, s.przod, "W"))
    q.granice = [(s.tyl, s.przod)]
    _wspolne_dla_nosnika(q, n, s, [0.0])


def buduj_petlowy(q):
    """Jak dipol, ale skrzynka ma słupek, który trzyma górny pręt i stały odstęp pętli."""
    s, n, h = q.skrzynka(0.0), nosnik.nosnik(q, b.Nosnik), q.rodzina.odstep(q.p)
    q.dodaj_przewody()
    plus, r_kabla = s.pogrubienie, q.kabel.srednica / 2 + 0.3
    pol_gora, szer, nakladka_g = q.r + 6.0 + plus, 13.0 + plus, q.moc.grubosc(4.0)
    slupek = [b.blok((s.tyl, s.przod), (-5.0, 5.0), (s.pol_z - 1, h)), b.blok((s.tyl, s.przod), (-szer, szer), (h - pol_gora, h + pol_gora))]
    if q.moc.zebra:
        # Zastrzał pod górnym prętem zostaje tam, gdzie nie przechodzą końce kabla.
        slupek.append(b.klin((s.tyl, s.przod), h - pol_gora + 0.5, max(h - pol_gora - szer + 5.0, s.pol_z + 12), szer, 5.0))
    wkrety = [(y, h + zn * (q.r + 3.0)) for zn in (1, -1) for y in (-8, 8)]
    x_kabla = s.tyl + nosnik.TYL_SKRZYNKI + r_kabla
    dziury = [*b.rowek((((0, -szer - 1, h), (0, szer + 1, h)),), q.r, s.przod + 1), *[b.wzdluz_x(b.PILOT_2 / 2, s.przod - 8.5, s.przod + 1, y, z) for y, z in wkrety]]
    # Oba końce pętli λ/2 wychodzą górą, po bokach słupka; przy dnie zasłaniałby je nośnik.
    y_kabla = max(5.5 + r_kabla, s.pol_wneki - r_kabla)
    dziury += [b.walec(r_kabla, (x_kabla, zn * y_kabla, 0), (x_kabla, zn * y_kabla, s.pol_z + 1)) for zn in (1, -1)]
    q_korpus = b.scal([_korpus_skrzynki(s, n, q=q), krawedzie.zlagodz(b.scal(slupek, os=None))], dziury, None)
    nakladka = b.blok((s.przod, s.przod + nakladka_g), (-szer, szer), (h - pol_gora, h + pol_gora))
    q.druk("Nakładka górnego pręta", b.scal([nakladka], [b.wzdluz_x(b.PRZELOT_2 / 2, s.przod - 1, s.przod + 9, y, z) for y, z in wkrety]))
    for y, z in wkrety:
        q.dodaj("Wkręt 2 × 10", b.wkret(s.przod + nakladka_g, y, z), "sruba", T("samogwintujący"))
    _petla_kabla(q, s, x_kabla, y_kabla)
    _skrzynka_na_nosniku(q, n, s, q_korpus)


def _petla_kabla(q, s, x, y):
    """Symetryzator 4:1 w podglądzie: kabel λ/2 zwinięty za skrzynką."""
    dlugosc = q.kabel.vf * _fala(q.p) / 2
    r = max(20.0, min(dlugosc / 12, 90.0))
    gora = s.pol_z + 12
    osie = [((x, zn * y, 0), (x, zn * y, gora), (x - 25, zn * y, gora), (x - 25, zn * r * 0.6, gora + 0.8 * r), (x - 25, 0, gora + 1.6 * r)) for zn in (1, -1)]
    q.dodaj("Pętla λ/2 symetryzatora", b.drut(osie, q.kabel.srednica), "kabel",
            T("{0}: ekran {1:.1f} mm; oba ekrany razem z ekranem gniazda, żyły do P1 i P2").format(q.kabel.nazwa.split(",")[0], dlugosc))


def _kanaly_ukosne(q, s, korpus, opadanie):
    """Ramiona odwróconego V wychodzą ze skrzynki pod kątem, więc rowki muszą iść za nimi."""
    osie = [((0.0, zn * q.p["szcz"] / 2, 0.0), (0.0, zn * (s.pol_y + 4) , -(s.pol_y + 4 - q.p["szcz"] / 2) * sin(opadanie) / cos(opadanie))) for zn in (1, -1)]
    return b.scal([korpus], b.rowek(osie, q.r, s.przod + 1), None)



# --- Pętle: quad i delta --------------------------------------------------

class _Krzyz:
    """Uchwyt pętli: piasta, ramiona do naroży i skrzynka w środku dolnego boku."""

    def __init__(self, q, n, x, naroza, skrzynka=None):
        self.q, self.n, self.x, self.naroza, self.s = q, n, x, naroza, skrzynka
        self.przod = x + q.d / 2
        self.moc = q.moc
        self.grubosc = min(self.moc.scianka(max(q.d / 2 + q.r + 2.5, 5.0)), 11.0)
        self.r_stopki = max(2 * q.d + 3, 6.0) + self.moc.scianka(0.0) / 2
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
            pol = self.moc.grubosc(3.5)
            ramie = [b.blok(x, (0, dlugosc), (-pol, pol)), *self._zebro_ramienia(dlugosc)]
            for r in ramie:
                r.rotate(b.V(), b.X, kat)
            dodaj += [*ramie, b.wzdluz_x(self.r_stopki, *x, y, z)]
        if self.moc.stopien:
            # Tarcza w środku: tam zbiega się zginanie wszystkich ramion.
            dodaj.append(b.wzdluz_x(self.moc.dlugosc(self.n.polowa + 3.0), *x))
        dodatkowe, odejmij = self._skrecenie()
        dodaj += dodatkowe
        odejmij += self._rowki()
        tyl = self.przod - 12
        if self.s:
            pol = self.moc.grubosc(5.0)
            dodaj += [*self.s.dodaj(), b.blok(x, (-pol, pol), (self.s.z, 0))]
            odejmij += self.s.odejmij()
            tyl = self.tyl
        nowe, dziury = self.n.blokada(self.przod - 6, "bok")
        return b.scal(dodaj + nowe, [*odejmij, *self.n.otwor(tyl, self.przod), *dziury])

    def _zebro_ramienia(self, dlugosc):
        """Żebro z tyłu ramienia, od pełnej głębokości uchwytu do zera przy narożu."""
        if not self.moc.zebra:
            return []
        g, tyl = self.moc.zebro[1] / 2, self.przod - self.grubosc
        rogi = [b.V(x, y, -g) for x, y in ((tyl + 0.5, 0), (self.przod - 12.0, 0), (self.przod - 12.0, self.n.polowa + 2), (tyl, dlugosc), (tyl + 0.5, dlugosc))]
        return [Part.Face(Part.makePolygon(rogi + rogi[:1])).extrude(b.Z * (2 * g))]

    def _skrecenie(self):
        """([dodaj], [odejmij]) kolumienek ze śrubami tuż przy nośniku; w małej pętli nie ma na nie miejsca."""
        odleglosc = hypot(self.n.polowa, self.n.wys / 2 + self.n.scianka_uchwytu) + 5.0
        gorne = [(y / hypot(y, z), z / hypot(y, z)) for y, z in self.naroza if z > 0]
        if not self.moc.sruby or odleglosc + 8.0 > hypot(*self.naroza[0]) - self.r_stopki:
            return [], []
        miejsca = [(odleglosc * a, odleglosc * c) for a, c in gorne]
        for y, z in miejsca:
            self.q.skrec(3, (self.przod, y, z), (self.przod - 12.0, y, z))
        return [b.wzdluz_x(5.0, self.przod - 12.0, self.przod, y, z) for y, z in miejsca], [b.wzdluz_x(b.PRZELOT_3 / 2, self.przod - 13.0, self.przod + 1, y, z) for y, z in miejsca]

    # Wersja z rozpórkami: osobna piasta, stopki naroży i skrzynka na piątej rozpórce.

    @property
    def rr(self):
        return self.q.p["rurka"] / 2

    @property
    def x_rozporki(self):
        return self.przod - self.q.d / 2 - self.q.r - 1.5 - self.rr

    @property
    def r_piasty(self):
        return hypot(self.n.polowa, self.n.wys / 2) + self.moc.scianka(3.0) + (8.0 if self.moc.sruby else 0.0)

    @property
    def wejscie(self):
        """Głębokość gniazda na rozpórkę. Dłuższe trzyma lepiej, ale piasta musi się zmieścić na stole."""
        zwykle = max(14.0, 5 * self.rr)
        stol = min(self.q.p["x"], self.q.p["y"]) / 2 - self.r_piasty - 2.0
        return max(zwykle, min(self.moc.dlugosc(zwykle), stol, self._na_rozporke / 1.8))

    @property
    def _na_rozporke(self):
        """Miejsce między piastą a najbliższą stopką albo skrzynką; mieszczą się w nim oba gniazda rozpórki."""
        dlugosci = [hypot(y, z) - self.q.r - 2.0 for y, z in self.naroza] + ([-self.s.z - self.s.pol_z] if self.s else [])
        return min(dlugosci) - self.r_piasty - 1.0

    def _kierunki(self):
        return [(y, z) for y, z in self.naroza] + ([(0.0, self.s.z)] if self.s else [])

    def z_rozporkami(self):
        r, xr = self.rr + self.q.p["luz"] / 2, self.x_rozporki
        t = r + self.moc.scianka(2.5)
        x1, x2 = xr - t, xr + t
        dodaj, odejmij = [b.wzdluz_x(self.r_piasty, x1, x2), *self.n.tuleja(x1, x2)], []
        for y, z in self._kierunki():
            u = y / hypot(y, z), z / hypot(y, z)
            c = self.r_piasty + self.wejscie
            # Ramiona zaczynają się w osi, a nie w połowie tarczy: ich czoła stykały się tam ze sobą i psuły siatkę.
            dodaj.append(b.walec(t, (xr, 0, 0), (xr, c * u[0], c * u[1])))
            odejmij.append(b.walec(r, (xr, self.r_piasty * u[0], self.r_piasty * u[1]), (xr, (c + 1) * u[0], (c + 1) * u[1])))
        if self.moc.zebra:
            dodaj.append(b.wzdluz_x(self.r_piasty + 0.7 * self.wejscie, x1, x1 + self.moc.zebro[1]))
        if self.moc.sruby:
            m, promien = self.moc.sruba(3), self.r_piasty - 5.0
            for kat in (45, 135, 225, 315):
                y, z = promien * cos(radians(kat)), promien * sin(radians(kat))
                self.q.skrec(m, (x2, y, z), (x1, y, z))
                odejmij.append(b.wzdluz_x(m / 2 + 0.2, x1 - 1, x2 + 1, y, z))
        if self.moc.stopien and self._na_rozporke < 1.8 * self.wejscie:
            raise ValueError(T("Ta pętla jest za mała na tak grube części. Wybierz słabszy stopień wytrzymałości albo cieńsze rozpórki."))
        self.granice = x1, x2
        yield "Piasta rozpórek", b.scal(dodaj, [*odejmij, *self.n.otwor(x1, x2), *_wkret_piasty(self.n, xr, self.r_piasty)]), "druk", T("PETG albo ASA")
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
        yield f"Stopka naroża {i}", b.scal([*stopka, laczenie], [otwor, *self._rowki()]), "druk", T("PETG albo ASA")

    def _rozporka(self, u, koniec, xr):
        a = self.r_piasty
        rurka = b.walec(self.rr, (xr, a * u[0], a * u[1]), (xr, koniec * u[0], koniec * u[1]))
        return T("Rozpórka"), rurka, "nosnik", T("rurka izolacyjna Ø {0:g} mm, {1:.1f} mm").format(2 * self.rr, koniec - a)

    def _ramie_skrzynki(self, xr, r, t):
        s = self.s
        gora = s.z + s.pol_z
        yield self._rozporka((0.0, -1.0), -gora, xr)
        szyjka = b.walec(t, (xr, 0, gora - 1), (xr, 0, gora + self.wejscie * 0.8))
        # Oś rozpórki może wypaść za tylną ścianą skrzynki, więc szyjkę wspiera stopa.
        stopa = b.blok((min(s.tyl, xr - t), s.przod), (-min(t + 2, s.pol_y), min(t + 2, s.pol_y)), (gora - 4, gora + 2))
        # Gruba szyjka nie może wystawać przed skrzynkę, bo przeszkodziłaby pokrywie.
        przed = b.blok((s.przod, s.przod + 40), (-60, 60), (s.z - s.pol_z - 1, gora + 5))
        yield "Skrzynka zasilania", b.scal([*s.dodaj(), szyjka, stopa], [*s.odejmij(), przed, b.walec(r, (xr, 0, gora), (xr, 0, gora + self.wejscie))]), "druk", T("PETG albo ASA")


def _wkret_piasty(n, x, r_piasty):
    if n.szpilka:
        return []
    # Poziomo nie ma żadnego ramienia ani w kwadracie, ani w trójkącie, więc wkręt jest tam dostępny.
    return [b.walec(b.PILOT_2 / 2, (x, n.szer / 2 - 1, 0), (x, n.szer / 2 + 12, 0)), b.walec(2.6, (x, n.szer / 2 + 7.5, 0), (x, r_piasty + 30, 0))]


def _petle_na_nosniku(q, petle):
    """`petle`: [(znak, x, naroża)]. Dodaje uchwyty i wszystko, co wspólne dla nośnika."""
    n = nosnik.nosnik(q, b.Nosnik)
    q.dodaj_przewody()
    granice, skrzynka = [], None
    gora = min(max(z for _, z in naroza) for _, _, naroza in petle)
    if n.szpilka and n.osie[0][1] + n.promien_podkladki > gora - q.d - 1:
        raise ValueError(T("Pręty M{0} nie mieszczą się w tej pętli nad skrzynką zasilania. Wybierz cieńszy gwint albo jeden pręt.").format(n.sruba))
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
        if q.moc.sruby and 0.5 <= c - a < NA_SRUBY:
            raise ValueError(T("Między pętlami nie ma miejsca na łby i nakrętki śrub. Wybierz inny sposób wzmocnienia."))
        if c - a < 0.5:
            raise ValueError(T("Pętle są zbyt blisko siebie na te uchwyty. Wybierz cieńszy drut, mniejsze gniazdo albo cieńsze rozpórki."))
    q.granice = granice
    _wspolne_dla_nosnika(q, n, skrzynka, [x for _, x, _ in petle])


def buduj_quad(q):
    from .petlowe import kwadrat
    _petle_na_nosniku(q, [(z, x, kwadrat(bok)) for z, x, bok in q.rodzina.petle(q.p, q.w)])


def buduj_jpole(q):
    stojace.buduj_jpole(q)


def buduj_qfh(q):
    stojace.buduj_qfh(q)


def buduj_delta(q):
    naroza = q.rodzina.naroza(q.w)
    if q.rodzina.wisi(q.p, q.w):
        wiszace.buduj_delta(q, naroza)
        return
    _petle_na_nosniku(q, [("W", 0.0, naroza)])


# --- Biquady -------------------------------------------------------------

def _belka_osemki(q, x, bok, zasilana, podwojna=False, prety=(), od=5.0):
    """([dodaj], [odejmij], tył): belka od rogu do rogu. Drutu dotyka tylko w rogach i w środku, gdzie napięcie jest najmniejsze.

    `prety` to y prętów nośnika; żebro robi tam przerwę na tulejki. Od x = `od` do belki jest miejsce na żebro.
    """
    przod, polowa = x + q.d / 2, (4 if podwojna else 2) * bok / 2 ** 0.5
    grubosc = max(q.d / 2 + q.r + 2.0, 3.5) + (_odsuniecie(q) if podwojna else 0)
    # Belka grubieje tylko tyle, żeby za nią został prześwit na kabel i nakrętki gniazda.
    grubosc = max(grubosc, min(q.moc.grubosc(grubosc), przod - 6.0))
    pol = max(3.0, q.d + 1.5)
    if przod - grubosc > 4.5:
        # Niżej szersza belka weszłaby na nakrętki gniazda.
        pol = q.moc.grubosc(pol)
    dodaj = [b.blok((przod - grubosc, przod), (-polowa - q.r - 2.5, polowa + q.r + 2.5), (-pol, pol))]
    zebro = min(q.moc.zebro[0], przod - grubosc - od - 1.0)
    if q.moc.zebra and zebro > 1:
        grzbiet = b.blok((przod - grubosc - zebro, przod - grubosc + 0.5), (-polowa, polowa), (-q.moc.zebro[1] / 2, q.moc.zebro[1] / 2))
        przerwy = [b.wzdluz_x(9.0, przod - grubosc - zebro - 1, przod - grubosc, y) for y in prety]
        dodaj.append(grzbiet.cut(przerwy) if przerwy else grzbiet)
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
    q.dodaj("Reflektor", blacha, "blacha", T("blacha Al albo laminat, {0:.1f} × {1:.1f} × {2:g} mm").format(by, bz, BLACHA))


def _gniazdo_w_blasze(q):
    """[(średnica, y, z)] otworów w środku reflektora i samo gniazdo z odcinkiem kabla do P1-P2."""
    x_w = q.w["h"]
    if q.gniazdo:
        g = q.gniazdo
        q.dodaj(f"Złącze {g.nazwa}", b.bryla_gniazda(g, -BLACHA, 0, 0, BLACHA), "zlacze", g.zrodlo)
        otwory = [(g.przepust, 0.0, 0.0)] + [(g.otwor, y, z) for y, z in g.miejsca]
        opis = T("M3 × 6 z nakrętką") if g.otwor > 3 else T("M2 × 6 z nakrętką")
        for y, z in g.miejsca:
            fi = 2.8 if g.otwor > 3 else 1.9
            sruba = b.wzdluz_x(fi / 2, -BLACHA - g.grubosc, 3.0, y, z).fuse([b.wzdluz_x(fi, -BLACHA - g.grubosc - 1.4, -BLACHA - g.grubosc, y, z), b.szesciokat(fi * 1.9, 0, 1.6, y, z)])
            q.dodaj(f"Śruba {opis}", sruba, "sruba", T("trzyma gniazdo na blasze"))
    else:
        otwory = [(q.kabel.srednica + 0.4, 0.0, 0.0)]
    start = max(0.5, q.gniazdo.koncowka[1] * 0.5) if q.gniazdo else -60.0
    q.dodaj(f"Kabel {q.kabel.nazwa.split(',')[0]}", b.wzdluz_x(q.kabel.srednica / 2, start, x_w - q.d / 2 - 0.5), "kabel",
            T("{0:.1f} mm od blachy do P1 i P2").format(x_w - q.d / 2) + (T(", potem linia λ/4: {0}").format(q.opis_kabla()) if q.linia else ""))
    return otwory


def buduj_biquad(q, podwojna=False):
    x, bok = q.w["h"], q.w["bok"]
    q.dodaj_przewody()
    if q.rodzina.szerokosc(q.w) + 12 > max(q.p["x"], q.p["y"]):
        _duza_osemka(q, x, bok, podwojna)
        return
    dodaj, odejmij, tyl = _belka_osemki(q, x, bok, True, podwojna)
    noga_y = (2.0 if podwojna else 1.0) * bok / 2 ** 0.5 * (1.5 if podwojna else 1.0)
    # Noga nie może wejść na nakrętki, które trzymają gniazdo na blasze.
    wolne = noga_y - (max(hypot(*m) for m in q.gniazdo.miejsca) + 4.5 if q.gniazdo and q.gniazdo.miejsca else 12.0)
    r_nogi = max(4.0, min(q.moc.scianka(4.0), wolne))
    na_wylot = q.moc.sruby and noga_y - q.d > 8
    if tyl < 1.5:
        raise ValueError(T("Ósemka jest za blisko blachy na taki drut. Wybierz cieńszy drut."))
    if q.gniazdo and q.gniazdo.na_nakretke and tyl < 3.2:
        raise ValueError(T("Gwint z nakrętką nie mieści się między blachą a ósemką. Wybierz złącze z kołnierzem."))
    dlugosc_m3 = 10 if tyl + 1 >= 8.5 else 5
    for zn in (1, -1):
        dodaj.append(b.wzdluz_x(r_nogi, 0, tyl + 1, zn * noga_y))
        odejmij.append(b.wzdluz_x(b.PRZELOT_3 / 2, -1, x + q.d / 2 + 1, zn * noga_y) if na_wylot else b.wzdluz_x(b.PILOT_3 / 2, -1, min(tyl + 1.0, 9.5), zn * noga_y))
    if tyl > 9:
        # Kołnierzyk prowadzi kabel prosto do P1 i P2, ale kończy się przed nakrętkami gniazda.
        dodaj.append(b.wzdluz_x(q.kabel.srednica / 2 + 2.5, 8.0, tyl + 1))
    odejmij.append(b.wzdluz_x(q.kabel.srednica / 2 + 0.2, -1, x + q.d / 2 + 1))
    q.druk("Dystans ósemki", b.scal(dodaj, odejmij), T("drukuj drutem do stołu"))
    otwory = _gniazdo_w_blasze(q) + [(b.PRZELOT_3, zn * noga_y, 0.0) for zn in (1, -1)]
    for zn in (1, -1):
        if na_wylot:
            q.skrec(3, (-BLACHA, zn * noga_y, 0.0), (x + q.d / 2, zn * noga_y, 0.0))
            continue
        q.dodaj(f"Wkręt M3 × {dlugosc_m3}", _wkret_m3(-BLACHA, zn * noga_y, 0.0, dlugosc=dlugosc_m3), "sruba", T("od tyłu blachy w nogę dystansu"))
    otwory += _wspornik_masztu(q, [noga_y])
    _blacha(q, otwory)


def _duza_osemka(q, x, bok, podwojna):
    """Ósemka szersza od stołu: słupek na środku blachy i dwie rozpórki z rurki, a na nich stopki pod naroża."""
    rr, przod, rog = q.p["rurka"] / 2, x + q.d / 2, 2 * bok / 2 ** 0.5
    r, xr = rr + q.p["luz"] / 2, x - q.r - 1.5 - rr - (_odsuniecie(q) if podwojna else 0)
    t, wejscie = r + q.moc.scianka(2.5), q.moc.dlugosc(max(14.0, 5 * rr))
    osie = q.zasilany.osie
    pusty = (q.gniazdo.obrys if q.gniazdo else q.kabel.srednica) * 0.75 + 1
    r_stopy, r_slupka = pusty + 11 + q.moc.scianka(0.0), q.kabel.srednica / 2 + q.moc.scianka(3.0)
    if xr - t < 12:
        raise ValueError(T("Rozpórki nie mieszczą się między ósemką a blachą. Wybierz cieńsze rozpórki."))
    zebra = []
    if q.moc.zebra:
        # Płetwy liczone są wokół osi Z, a słupek stoi wzdłuż X. Kończą się 1 mm przed brzegiem stopy i poprzeczki: styczne zostawiały strzępy w siatce.
        zebra = b.pletwy(1.0, r_stopy - 1.0, q.moc.zebro[1], 10.5, min(10.5 + 1.2 * r_stopy, xr - t - 1.0), (0, 90, 180, 270))
        for k in zebra:
            k.rotate(b.V(), b.Y, 90)
    slupek = [*zebra, b.wzdluz_x(r_stopy, 0, 11), b.wzdluz_x(max(r_slupka, t), 10, przod), b.walec(t, (xr, -r_slupka - wejscie, 0), (xr, r_slupka + wejscie, 0)),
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
                T("rurka izolacyjna Ø {0:g} mm, {1:.1f} mm").format(2 * rr, koniec - r_slupka - 1))
        for i, y in enumerate(rogi, 1):
            pol = max(3 * q.d, 7.0)
            stopka = [b.walec(t, (xr, zn * (y - 9), 0), (xr, zn * (y + 6), 0)), b.blok((xr, przod), (zn * (y - pol), zn * (y + 4)), (-pol * 0.7, pol * 0.7))]
            q.druk(f"Stopka naroża {i}", b.scal(stopka, [b.walec(r, (xr, zn * (y - max(pol, 9) - 1), 0), (xr, zn * (y + 12), 0)), *b.rowek(osie, q.r, przod + 1)]))
    otwory = _gniazdo_w_blasze(q) + [(b.PRZELOT_3, y, z) for y, z in sruby]
    for y, z in sruby:
        q.dodaj("Wkręt M3 × 10", _wkret_m3(-BLACHA, y, z), "sruba", T("od tyłu blachy w słupek"))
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
    m, plus, g_nakladki = min(q.moc.sruba(4), 6), q.moc.scianka(0.0), q.moc.grubosc(5.0)
    na_plasko, wys_nakretki = nosnik.NAKRETKI[m]
    pol_y, pol_z = max(wneka / 2 + 8, rm + 8 + m), max(wneka / 2 + 5, 10.0 + m)
    if any(abs(y - pol_y) < 8 or y < pol_y for y in zajete):
        # Łby wkrętów dystansu muszą zostać obok ramki albo w jej wnęce.
        pol_y = max(pol_y, max(zajete) + 8)
    if zajete_kolo:
        pol_y, pol_z, wneka = max(pol_y, zajete_kolo + 14), max(pol_z, zajete_kolo + 12), max(wneka, 2 * zajete_kolo + 8)
    by, bz = q.rodzina.reflektor(q.p, q.w)
    # Grubsze ściany tylko tam, gdzie reflektor je jeszcze zakryje.
    pol_y, pol_z = max(pol_y, min(pol_y + plus, by / 2)), max(pol_z, min(q.moc.dlugosc(pol_z), bz / 2))
    if 2 * pol_y > by or 2 * pol_z > bz:
        raise ValueError(T("Wspornik masztu nie mieści się za tym reflektorem. Zmniejsz średnicę masztu, wybierz mniejsze złącze albo wyłącz obejmę."))
    x1, x2 = -BLACHA - glebokosc, -BLACHA
    x_m = x1 - 4 - rm
    ramka = b.srodkowy((x_m + 0.75, x2), 0, 0, 2 * pol_y, 2 * pol_z)
    odejmij = [b.blok((x1, x2 + 1), (-wneka / 2, wneka / 2), (-pol_z - 1, wneka / 2)), b.walec(rm + 0.2, (x_m, 0, -100), (x_m, 0, 100))]
    odejmij += [b.wzdluz_x(4.0, x2 - 3.2, x2 + 1, zn * y) for y in zajete for zn in (1, -1) if y < pol_y + 4]
    wkrety = [(a * (pol_y - 4), c * (pol_z - 4)) for a in (1, -1) for c in (1, -1)]
    odejmij += [b.wzdluz_x(b.PILOT_3 / 2, x2 - 9.5, x2 + 1, y, z) for y, z in wkrety]
    sruby = [(a * (rm + m / 2 + 3.5), c * (pol_z - m / 2 - 3.5)) for a in (1, -1) for c in (1, -1)]
    # Nakrętki wchodzą od strony blachy, więc trzeba je włożyć przed przykręceniem wspornika.
    odejmij += [b.wzdluz_x(m / 2 + 0.25, x_m - 50, x2 + 1, y, z) for y, z in sruby]
    glebokosc_nakretki = x_m + rm + 6
    odejmij += [b.szesciokat(na_plasko + 0.3, max(glebokosc_nakretki, x_m + 6), x2 + 1, y, z) for y, z in sruby]
    q.druk("Wspornik masztu", b.scal([ramka], odejmij), T("drukuj blachą do stołu"))
    pol_nakladki = min(rm + m + 7.0, pol_y)
    nakladka = [b.srodkowy((x_m - rm - g_nakladki, x_m - 0.75), 0, 0, 2 * pol_nakladki, 2 * pol_z)]
    if q.moc.zebra:
        nakladka.append(b.grzbiet(rm + 2.0 - m / 2, q.moc.zebro[0], -pol_z, pol_z, 180, (x_m - rm - g_nakladki, 0)))
    q.druk("Nakładka masztu", b.scal(nakladka, [b.walec(rm + 0.2, (x_m, 0, -100), (x_m, 0, 100)),
                                                 *[b.wzdluz_x(m / 2 + 0.25, x_m - 60, x_m, y, z) for y, z in sruby]], b.Z))
    dlugosc = max(glebokosc_nakretki, x_m + 6) + wys_nakretki + 0.2 - (x_m - rm - g_nakladki)
    handlowa = next(x for x in b.DLUGOSCI_SRUB if x >= dlugosc)
    for y, z in sruby:
        a = x_m - rm - g_nakladki
        q.dodaj(f"Śruba M{m} × {handlowa} z nakrętką", b.wzdluz_x(m / 2, a, a + handlowa, y, z).fuse(
            [b.wzdluz_x(0.9 * m, a - 0.65 * m, a, y, z), b.szesciokat(na_plasko, max(glebokosc_nakretki, x_m + 6), max(glebokosc_nakretki, x_m + 6) + wys_nakretki, y, z)]), "sruba", T("ściska maszt"), q.material_srub_masztu())
    for y, z in wkrety:
        q.dodaj("Wkręt M3 × 10", _wkret_m3(0.0, y, z, -1), "sruba", T("od przodu blachy we wspornik"))
    q.dodaj_maszt("Maszt (poglądowo)", b.walec(rm, (x_m, 0, -max(80, 2.5 * pol_z)), (x_m, 0, max(80, 2.5 * pol_z))), T("rura Ø {0:g} mm").format(2 * rm))
    return [(b.PRZELOT_3, y, z) for y, z in wkrety]


def buduj_podwojny(q):
    buduj_biquad(q, True)


def buduj_biquad_yagi(q):
    osemki = q.rodzina.osemki(q.p, q.w)
    n = nosnik.nosnik(q, b.Nosnik)
    q.dodaj_przewody()
    granice, od = [], 5.0
    for znak, x, bok in osemki:
        dodaj, odejmij, tyl = _belka_osemki(q, x, bok, znak == "W", prety=[y for y, _ in n.osie] if n.szpilka else (), od=od)
        od = przod = x + q.d / 2
        if n.szpilka:
            dodaj += n.tuleja(tyl, przod)
            dziury = []
        else:
            dl_tulei = 6.0 if q.obejmy_dzielone(n) else 9.0
            tyl_tulei = min(tyl, przod - dl_tulei)
            szyjka = b.blok((tyl, przod), (-4, 4), (n.gora, 0))
            nowe, dziury = _blokada(q,n,przod - dl_tulei / 2)
            dodaj += [*n.tuleja(tyl_tulei, przod), szyjka, *nowe]
            tyl = tyl_tulei
        if znak == "W":
            odejmij.append(b.wzdluz_x(q.kabel.srednica / 2 + 0.2, tyl - 1, przod + 1))
        korpus = b.scal(dodaj, [*odejmij, *n.otwor(tyl, przod), *dziury])
        korpus = _obejma_elementu(q,n,korpus,tyl,przod,znak,dodatkowe=odejmij)
        q.druk(f"Uchwyt ósemki {znak}", korpus, T("drukuj tyłem do stołu"))
        granice.append((tyl, przod))
    if any(c - a < 0.5 for (_, a), (c, _) in zip([(0.0, 0.0)] + granice, granice)):
        raise ValueError(T("Ósemki są zbyt blisko siebie na te uchwyty. Wybierz cienki izolacyjny nośnik i obejmy dzielone albo zwiększ odstępy. Nie zastępuj nośnika metalem bez ponownej weryfikacji RF."))
    otwory, wyciecie = _gniazdo_w_blasze(q), None
    if n.szpilka:
        otwory += _szpilki_przez_blache(q, n, granice)
    else:
        otwory += _profil_przez_blache(q, n, granice, [x for _, x, _ in osemki])
        if not n.okragly:
            wyciecie = n.szer + 0.6, n.wys + 0.6, 0.0, n.z
    _blacha(q, otwory, wyciecie)


def _szpilki_przez_blache(q, n, granice):
    """Blacha jest jednym z ogniw: tulejka, uchwyt, tulejka, a za blachą nakrętka i wspornik masztu."""
    promien = n.promien_tulejki
    if q.gniazdo and any(hypot(n.osie[0][0] - a, c) < promien + 2.0 for a, c in q.gniazdo.miejsca):
        raise ValueError(T("Tulejki prętów M{0} zachodzą na śruby gniazda. Wybierz cieńszy gwint.").format(n.sruba))
    for (_, a), (c, _) in zip([(0.0, 0.0)] + granice, granice):
        _dodaj_tulejki(q, n, a, c)
    x1, x2 = -BLACHA, granice[-1][1]
    for strona, x in ((-1, x1), (1, x2)):
        for s in _pary(b.nakretki(n, x, strona)):
            q.dodaj(f"Nakrętka M{n.sruba} z podkładką", s, "sruba", "", "stal" if n.metalowy else "pa")
    zapas = nosnik.NAKRETKI[n.sruba][1] + 3
    q.nosnik_gotowy(n, x1 - zapas, x2 + zapas, [])
    y = n.osie[0][0]
    otwory = _wspornik_masztu_przy_szpilkach(q, y, zapas)
    return otwory + [(n.szer + 0.4, zn * y, 0.0) for zn in (1, -1)]


def _wspornik_masztu_przy_szpilkach(q, y, wystaje):
    """Ten sam wspornik co w biquadzie, tylko z miejscem na nakrętki szpilek."""
    przed = len(q.czesci)
    otwory = _wspornik_masztu(q, [y])
    promien = nosnik.PODKLADKA * nosnik.NAKRETKI[int(q.p["szpilka_m"])][0]
    for i in range(przed, len(q.czesci)):
        c = q.czesci[i]
        if c.nazwa == "Wspornik masztu":
            wneki = [b.wzdluz_x(promien + 0.8, -BLACHA - wystaje - 1.5, 1, zn * y) for zn in (1, -1)]
            q.czesci[i] = Czesc(c.nazwa, b.scal([c.ksztalt], wneki, None), c.rodzaj, c.opis, c.material)
    return otwory


def _profil_przez_blache(q, n, granice, osie):
    """Profil przechodzi przez wycięcie w blasze. Za nią siedzi kołnierz i obejma masztu."""
    kolnierz_x = (-BLACHA - 10.0, -BLACHA)
    pol = n.polowa + 9
    wkrety = [(zn * (pol - 4), n.z) for zn in (1, -1)]
    tuleja = b.scal([*n.tuleja(*kolnierz_x), b.srodkowy((-BLACHA - min(q.moc.grubosc(5.0), 8.0), -BLACHA), 0, n.z, 2 * pol, n.wys + 2 * n.scianka_uchwytu), *n.blokada(-BLACHA - 5)[0]],
                    [*n.otwor(*kolnierz_x), *n.blokada(-BLACHA - 5)[1], *[b.wzdluz_x(b.PILOT_3 / 2, -BLACHA - 11, 1, y, z) for y, z in wkrety]])
    q.druk("Kołnierz nośnika za blachą", tuleja)
    for y, z in wkrety:
        q.dodaj("Wkręt M3 × 10", _wkret_m3(0.0, y, z, -1), "sruba", T("od przodu blachy w kołnierz"))
    tyl = kolnierz_x[0]
    if q.p["maszt"]:
        wtyk = q.gniazdo.wtyk[1] + q.gniazdo.grubosc + 6 if q.gniazdo else 15
        o = q.wymiary_obejmy(n)
        x_o = min(tyl - 4, -BLACHA - wtyk) - o.pol_x
        q.obejma(n, x_o)
        tyl = x_o - o.pol_x
    q.blokada_w_wykazie(n, len(granice) + 2 - sum(c.nazwa.startswith("Dolna obejma ") for c in q.czesci))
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
        raise ValueError(T("Ground Plane potrzebuje gniazda z kołnierzem na 4 otwory, bo w nich siedzą przeciwwagi. Wybierz SMA, RP-SMA, N albo UHF."))
    if fi - 4 < g.wtyk[0] + 1:
        raise ValueError(T("Wtyk {0} ma Ø {1:g} mm i musi wejść do rury. Potrzebna rura co najmniej Ø {2:.0f} mm.").format(g.nazwa.split(',')[0], g.wtyk[0], g.wtyk[0] + 5))
    if q.d > g.otwor + 0.5 and g.otwor < 3:
        q.uwagi.append(T("Przeciwwagi Ø {0:g} mm nie wejdą w otwory Ø {1:g} mm. Zeszlifuj końce albo przylutuj je do kołnierza z wierzchu.").format(q.d, g.otwor))
    r_k, spadek = g.promien_otworow, sin(radians(q.p["kat_P"])) / cos(radians(q.p["kat_P"]))
    moc, m = q.moc, max(4, q.moc.sruba(3))
    r_z = max(r_k + g.otwor / 2 + 7.0, fi / 2 + moc.scianka(3.5))
    if moc.sruby:
        # Szpilki idą obok rury przez całą głowicę.
        r_z = max(r_z, fi / 2 + 2 * m + 5.0)
    wys = (r_z - r_k) * spadek + 1.5 * q.r + 5.0 - _poczatek_przeciwwagi(q, g)
    tuleja = moc.dlugosc(30.0)
    g_docisku = moc.scianka(3.0 if q.rodzina.KLUCZ == "gp" else 4.0)
    if q.rodzina.KLUCZ == "gp":
        _promiennik_gp(q)
    _przeciwwagi_gp(q, g, r_k)
    pol = g.kolnierz[0] / 2 + 0.15
    odejmij = [b.srodkowy((-g.grubosc, 1), 0, 0, 2 * pol, 2 * pol), b.wzdluz_x(g.wtyk[0] / 2 + 0.5, -wys - 1, 1), b.wzdluz_x((fi + q.p["luz"]) / 2, -wys - tuleja - 1, -wys)]
    kat_osi = [45 + 90 * n for n in range(4)]
    odejmij = [_pionowo(x) for x in odejmij] + [_rowek_przeciwwagi(q, g, r_k, r_z, spadek, k) for k in kat_osi]
    katy_wkretow = [0, 90, 180, 270]
    r_w = r_z - 3.2
    odejmij += [b.walec(b.PILOT_2 / 2, (r_w * cos(radians(k)), r_w * sin(radians(k)), -8.5), (r_w * cos(radians(k)), r_w * sin(radians(k)), 1)) for k in katy_wkretow]
    odejmij += [b.walec(b.PILOT_2 / 2, (zn * (fi / 2 - 1), 0, -wys - tuleja / 2), (zn * (r_z + 1), 0, -wys - tuleja / 2)) for zn in (1, -1)]
    dodaj, spod = [b.walec(r_z, (0, 0, -wys - tuleja), (0, 0, 0))], -wys - tuleja
    # Pod kątem 22,5° żebra i szpilki omijają przeciwwagi, wkręty docisku i wkręty boczne.
    miedzy = [22.5 + 45 * n for n in range(8)]
    if moc.zebra:
        dodaj += b.pletwy(r_z - 1.0, r_z + moc.zebro[0], moc.zebro[1], 0.0, spod, miedzy, 2 * moc.zebro[0])
    szpilki = []
    if moc.sruby:
        szpilki = [((r_z - m / 2 - 2.5) * cos(radians(k)), (r_z - m / 2 - 2.5) * sin(radians(k))) for k in miedzy[::2]]
        odejmij += [b.walec(m / 2 + 0.25, (x, y, spod - 1), (x, y, 1)) for x, y in szpilki]
        for x, y in szpilki:
            q.skrec(m, (x, y, g_docisku), (x, y, spod))
    q.druk("Głowica na rurę", b.scal(dodaj, odejmij, b.Z), T("drukuj górą do stołu"))
    dziury_szpilek = [b.walec(m / 2 + 0.25, (x, y, -1), (x, y, g_docisku + 1)) for x, y in szpilki]
    if q.rodzina.KLUCZ == "gp":
        _docisk_gp(q, g, r_z, r_k, r_w, katy_wkretow, kat_osi, g_docisku, dziury_szpilek)
    else:
        stojace.dodaj_karkas(q, r_z, r_k, r_w, katy_wkretow, kat_osi, g_docisku, dziury_szpilek)
    q.dodaj(f"Złącze {g.nazwa}", _pionowo(b.bryla_gniazda(g, 0.0)), "zlacze", g.zrodlo)
    for k in katy_wkretow:
        w = b.wkret(g_docisku, 0, 0)
        w = _pionowo(w)
        w.translate(b.V(r_w * cos(radians(k)), r_w * sin(radians(k)), 0))
        q.dodaj("Wkręt 2 × 10", w, "sruba", T("docisk do głowicy"))
    for _ in (1, 2):
        q.dodaj("Wkręt 2 × 10", Part.Shape(), "sruba", T("trzyma głowicę na rurze"))
    rura = b.walec(fi / 2, (0, 0, -wys - 150), (0, 0, -wys)).cut(b.walec(fi / 2 - 2, (0, 0, -wys - 151), (0, 0, 1)))
    q.dodaj_maszt("Rura masztu", rura, T("rura Ø {0:g} mm, w środku co najmniej Ø {1:.0f} mm").format(fi, g.wtyk[0] + 1))
    q.dodaj_kabel([(0, 0, -g.grubosc - g.wylot - 1), (0, 0, -wys - 145)], T("50 Ω, wtyk od dołu, kabel w rurze"))


PODPORA_OD = 250.0      # mm; dłuższy promiennik kiwałby się na samym styku gniazda


def _docisk_gp(q, g, r_z, r_k, r_w, katy_wkretow, kat_osi, grubosc, dziury_szpilek):
    docisk = [b.walec(r_z, (0, 0, 0), (0, 0, grubosc))]
    # Ponad pinem gniazda musi się jeszcze zmieścić kropla cyny.
    dziury = [b.walec(g.przepust / 2 + 1.0, (0, 0, -1), (0, 0, g.koncowka[1] + 2.5))]
    dziury += [b.walec(g.otwor / 2 + 1.3, (r_k * cos(radians(k)), r_k * sin(radians(k)), -1), (r_k * cos(radians(k)), r_k * sin(radians(k)), 2.0)) for k in kat_osi]
    dziury += [b.walec(b.PRZELOT_2 / 2, (r_w * cos(radians(k)), r_w * sin(radians(k)), -1), (r_w * cos(radians(k)), r_w * sin(radians(k)), grubosc + 1)) for k in katy_wkretow]
    dziury += dziury_szpilek
    if q.w["l_W"] > PODPORA_OD:
        r_p, gora = max(q.d / 2 + 4.0, g.przepust / 2 + 3.0) + q.moc.scianka(0.0), q.moc.dlugosc(37.0) + grubosc
        docisk.append(b.walec(r_p, (0, 0, 2), (0, 0, gora)))
        if q.moc.zebra:
            wysokosc = min(gora - grubosc, 1.8 * (r_z - r_p))
            docisk += b.pletwy(r_p - 1.0, r_z, q.moc.zebro[1], grubosc - 0.5, grubosc + wysokosc, [22.5 + 90 * n for n in range(4)], wysokosc)
        dziury.append(b.walec(q.r, (0, 0, 3), (0, 0, gora + 1)))
    q.druk("Docisk kołnierza", b.scal(docisk, dziury, b.Z), T("PETG albo ASA; tuleja podpiera promiennik") if len(docisk) > 1 else T("PETG albo ASA"))


def _promiennik_gp(q):
    dol = q.p["szcz_gp"]
    q.dodaj("W • promiennik", b.walec(q.d / 2, (0, 0, dol + 3.5), (0, 0, q.w["l_W"])), "metal",
            T("Ø {0:g} mm, {1:.1f} mm od izolatora do końca").format(q.d, q.w['l_W'] - dol))


def _przeciwwagi_gp(q, g, r_k):
    """Każda przeciwwaga zaczyna się w swoim otworze kołnierza."""
    kat = radians(q.p["kat_P"])
    dlugosc, start = q.w["l_P"] - r_k, _poczatek_przeciwwagi(q, g)
    for n in range(4):
        az = radians(45 + 90 * n)
        a = r_k * cos(az), r_k * sin(az), start
        c = (r_k + dlugosc * cos(kat)) * cos(az), (r_k + dlugosc * cos(kat)) * sin(az), start - dlugosc * sin(kat)
        q.dodaj("P • przeciwwaga", b.walec(q.d / 2, a, c), "metal", T("Ø {0:g} mm, {1:.1f} mm od otworu kołnierza").format(q.d, dlugosc))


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
        return [b.srodkowy((x1, x2), 0, 0, 2 * self.polowa, self.wys + 2 * self.scianka_uchwytu)]


def buduj_lpda(q):
    d_linii, scianka = q.p["fi_linii"], 1.0
    if q.d > 0.6 * d_linii:
        raise ValueError(T("Elementy są za grube na te rurki. Zwiększ średnicę rurek nośnika albo zmniejsz średnicę pręta."))
    if q.kabel.srednica > d_linii - 2 * scianka - 0.3:
        raise ValueError(T("Kabel Ø {0:g} mm nie wejdzie do rurki Ø {1:g} mm ze ścianką 1 mm. Wybierz cieńszy kabel albo grubsze rurki.").format(q.kabel.srednica, d_linii))
    n = _DwieRurki(q, q.rodzina.odstep_rurek(q.p, q.w))
    dipole, stub = q.rodzina.dipole(q.p, q.w), q.w["stub"]
    _elementy_lpda(q, n, dipole)
    x_przod, x_zwarcia = dipole[0][0], -stub
    kostki = _miesci_sie_sruba(q, d_linii - 2 * scianka)
    pol_kostki = max(q.d / 2 + 5.0, 9.0) if kostki else q.d / 2 + 3
    if kostki:
        # Najbliższe dipole wyznaczają, ile kostka może urosnąć.
        najblizej = min(a - c for (a, _), (c, _) in zip(dipole, dipole[1:]))
        pol_kostki = max(pol_kostki, min(q.moc.scianka(pol_kostki), najblizej / 2 - 1.0))
    nos = (x_przod + pol_kostki + 1, x_przod + pol_kostki + 19)
    q.druk("Nosek zasilania", _nosek(q, n, nos), T("chroni połączenie kabla z rurkami"))
    if kostki:
        _kostki_dipoli(q, n, dipole, pol_kostki, q.moc.sruby and najblizej > 2 * pol_kostki + 8.0)
    else:
        q.uwagi.append(T("LPDA: elementy cieńsze niż 6 mm wlutuj w otwory mosiężnych rurek. Drukowane kostki ze śrubą są dla elementów od Ø 6 mm."))
    granice = [nos, *_dystanse(q, n, [x for x, _ in dipole], x_zwarcia, pol_kostki if kostki else 0.0)]
    q.dodaj("Mostek zwierający", b.srodkowy((x_zwarcia - 3, x_zwarcia), 0, 0, 6, n.odstep - n.szer + 0.4), "metal", T("blaszka albo śruba łącząca obie rurki"))
    tyl = x_zwarcia - 8
    if q.p["maszt"]:
        o = q.wymiary_obejmy(n)
        q.obejma(n, tyl - o.pol_x)
        granice.append((tyl - 2 * o.pol_x, tyl))
        tyl -= 2 * o.pol_x + 4
    q.blokada_w_wykazie(n, len(granice))
    koniec = tyl - 14 if q.gniazdo and q.miejsce == "tyl_linii" else tyl - 10
    for nazwa, (_, z) in zip(("górna", "dolna"), n.osie):
        rurka = b.wzdluz_x(d_linii / 2, koniec, nos[0] + 8, 0, z).cut(b.wzdluz_x(d_linii / 2 - scianka, koniec - 1, nos[1], 0, z))
        q.dodaj(f"Rurka linii, {nazwa}", rurka, "metal", T("rurka Ø {0:g} × {1:g} mm, {2:.1f} mm").format(d_linii, scianka, nos[0] + 8 - koniec))
    _kabel_lpda(q, n, koniec, nos, (_sruba_elementu(q.d) + q.kabel.srednica) / 2 + 0.3 if kostki else 0.0)


def _sruba_elementu(d):
    return 4 if d >= 8 else 3


def _miesci_sie_sruba(q, srednica_wewnetrzna):
    """Śruba idzie przez środek rurki, a kabel musi się obok niej zmieścić."""
    return q.d >= 6 and srednica_wewnetrzna / 2 - _sruba_elementu(q.d) / 2 >= q.kabel.srednica + 0.3


def _kostki_dipoli(q, n, dipole, pol_x, skrecane):
    """Jedna kostka na dipol: trzyma obie rurki w odstępie, a każdą połówkę elementu w długiej tulei.

    Bez niej pręt trzymałby się tylko milimetrowej ścianki rurki.
    """
    m, wysieg = _sruba_elementu(q.d), n.szer / 2 + q.moc.dlugosc(max(25.0, 2.0 * q.d))
    dlugosc = 5 * int((n.szer + 12) / 5)
    for i, (x, _) in enumerate(dipole):
        dodaj, dziury = n.tuleja(x - pol_x, x + pol_x), n.otwor(x - pol_x, x + pol_x)
        for zn in (1, -1):
            z = zn * (-1) ** i * n.odstep / 2
            pol_z = q.d / 2 + q.moc.scianka(4.0) + (3.5 if skrecane else 0.0)
            dodaj.append(b.blok((x - pol_x, x + pol_x), (0, zn * wysieg), (z - pol_z, z + pol_z)))
            dziury.append(b.walec(q.r, (x, 0, z), (x, zn * (wysieg + 1), z)))
            if q.moc.zebra:
                dodaj.append(_zastrzal_kostki(n, (x - pol_x, x + pol_x), zn, z, pol_z, wysieg))
            if skrecane:
                for zz in (z - q.r - 3.6, z + q.r + 3.6):
                    q.skrec(3, (x + pol_x, zn * (wysieg - 6), zz), (x - pol_x, zn * (wysieg - 6), zz))
                    dziury.append(b.wzdluz_x(b.PRZELOT_3 / 2, x - pol_x - 1, x + pol_x + 1, zn * (wysieg - 6), zz))
            # Łeb opiera się o rurkę, a nie o plastik, więc docisk styku nie słabnie z czasem.
            dziury.append(b.walec(m + 0.4, (x, 0, z), (x, -zn * (n.polowa + 30), z)))
            sruba = b.walec(m / 2, (x, -zn * n.szer / 2, z), (x, zn * (dlugosc - n.szer / 2), z)).fuse(b.walec(0.9 * m, (x, -zn * (n.szer / 2 + 0.7 * m), z), (x, -zn * n.szer / 2, z)))
            q.dodaj(f"Śruba M{m} × {dlugosc}", sruba, "sruba", T("nierdzewna: przez rurkę w nagwintowany koniec elementu; to jest styk elektryczny"))
        numer = len(dipole) - i
        q.druk(f"Kostka dipola {'prawa' if i % 2 == 0 else 'lewa'}", b.scal(dodaj, dziury), T("łączy dipol z obiema rurkami; odstęp osi {0:.2f} mm").format(n.odstep))
        q.kostki = {**getattr(q, "kostki", {}), numer: x}


def _zastrzal_kostki(n, x, zn, z, pol_z, wysieg):
    """Od ramienia do przeciwległego końca klocka: ramię nie wygina się w pionie."""
    ku_srodkowi = -1 if z > 0 else 1
    a, dol = z + ku_srodkowi * (pol_z - 0.5), ku_srodkowi * (n.wys / 2 + n.scianka_uchwytu)
    rogi = [b.V(x[0], zn * y, w) for y, w in ((0, a), (wysieg, a), (n.polowa, dol), (0, dol))]
    return Part.Face(Part.makePolygon(rogi + rogi[:1])).extrude(b.X * (x[1] - x[0]))


def _elementy_lpda(q, n, dipole):
    """Połówki elementów na przemian w górnej i dolnej rurce. To jest odwrócenie fazy, którego wymaga teoria."""
    for i, (x, l) in enumerate(dipole):
        numer = len(dipole) - i
        strony = (T("górnej"), T("dolnej")) if i % 2 == 0 else (T("dolnej"), T("górnej"))
        for zn in (1, -1):
            z = zn * (-1) ** i * n.odstep / 2
            wejscie = n.szer / 2 - 1.5
            q.dodaj(f"E{numer} • połówka dipola", b.walec(q.d / 2, (x, zn * wejscie, z), (x, zn * l / 2, z)), "metal",
                    T("Ø {0:g} mm, {1:.1f} mm; od przodu prawa w {2}, lewa w {3} rurce").format(q.d, l / 2 - wejscie, strony[0], strony[1]))


def _dystanse(q, n, osie, x_zwarcia, pol_kostki=0.0):
    """Klocki utrzymujące odstęp rurek: co ok. 150 mm, w przerwach między elementami."""
    punkty = sorted([*osie, x_zwarcia])
    # Kostki same trzymają odstęp, więc dodatkowy dystans jest potrzebny dopiero w długiej przerwie.
    najmniej = max(200.0, 2 * pol_kostki + 13) if pol_kostki else q.d + 13
    przerwy = [(a, c) for a, c in zip(punkty, punkty[1:]) if c - a > najmniej]
    wybrane, ostatni = [], osie[0]
    for a, c in reversed(przerwy):
        srodek = (a + c) / 2
        if ostatni - srodek >= 90 or (a, c) == przerwy[0]:
            wybrane.append(srodek)
            ostatni = srodek
    for x in wybrane:
        nowe, dziury = n.blokada(x)
        q.druk("Dystans rurek", b.scal(n.tuleja(x - 5, x + 5) + nowe, [*n.otwor(x - 5, x + 5), *dziury]), T("odstęp osi {0:.2f} mm").format(n.odstep))
    return [(x - 5, x + 5) for x in wybrane]


def _nosek(q, n, nos):
    x1, x2 = nos
    wneka = b.srodkowy((x1 + 8, x2 - 2.5), 0, 0, n.szer, n.wys - 1)
    return b.scal([b.srodkowy(nos, 0, 0, 2 * n.polowa, n.wys + 2 * n.scianka_uchwytu)],
                  [wneka, *[b.wzdluz_x((n.szer + n.luz) / 2, x1 - 1, x1 + 8.1, y, z) for y, z in n.osie]])


def _kabel_lpda(q, n, koniec, nos, obok_srub=0.0):
    """Kabel biegnie w dolnej rurce i dlatego nie zakłóca anteny. Ekran łączy się z rurką dopiero na przodzie."""
    z = -n.odstep / 2
    przod = nos[0] + 10
    if not (q.gniazdo and q.miejsce == "tyl_linii"):
        q.dodaj_kabel([(koniec - 60, 0, z - obok_srub), (przod, 0, z - obok_srub)], T("50 Ω, w dolnej rurce aż do noska"))
        return
    g = q.gniazdo
    sc = n.scianka_uchwytu
    pol = max(g.obrys / 2 + sc - 1, n.polowa)
    x1 = koniec - 26
    spod, gora = min(z - g.obrys / 2 - sc + 1, -n.wys / 2 - sc), n.wys / 2 + sc
    dodaj = [b.blok((x1, koniec + 12), (-pol, pol), (spod, max(gora, z + g.obrys / 2 + 2)))]
    odejmij = [*n.otwor(koniec, koniec + 12), b.blok((x1 + nosnik.TYL_SKRZYNKI, koniec + 0.5), (-pol + sc, pol + 1), (spod + sc, gora - sc)),
               *b.otwory_gniazda(g, x1, 0, z, nosnik.TYL_SKRZYNKI)]
    q.druk("Kubek złącza", b.scal(dodaj, odejmij), T("drukuj gniazdem do stołu"))
    q.dodaj_gniazdo(x1, 0, z, nosnik.TYL_SKRZYNKI)
    obok = koniec + 30
    q.dodaj_kabel([(x1 + nosnik.TYL_SKRZYNKI + g.koncowka[1], 0, z), (koniec + 5, 0, z), (obok, 0, z - obok_srub), (przod, 0, z - obok_srub)], T("50 Ω, w dolnej rurce aż do noska"))
