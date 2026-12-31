"""Anteny z drutu na linkach: puszka z symetryzatorem i izolatory, które naprawdę trzymają drut.

Drut nie wisi na lutowaniu: zawraca na łuku w grubym uchu, a dopiero jego koniec idzie do śruby zaciskowej.
"""
from qfh_studio.jezyk import T

from math import atan2, cos, degrees, hypot, pi, radians, sin

import Part

from . import bryly as b, wytrzymalosc
from .izolatory import Izolator, Luk

RDZEN = (61.0, 35.55, 12.7)     # FT240-43: średnica zewnętrzna, wewnętrzna i wysokość
NAJGRUBSZY_DRUT = 6.0
ZAPAS_NA_OCZKA = 200.0          # mm drutu na każde oczko i wyprowadzenie do zacisku
PEWNOSC = 2.0                   # tyle razy nośność ma przewyższać naciąg


def _obroc(ksztalt, y, z, kat):
    ksztalt.rotate(b.V(), b.X, kat)
    ksztalt.translate(b.V(0, y, z))
    return ksztalt


# --- Puszka --------------------------------------------------------------

class Puszka:
    """Skrzynka na rdzeń, z gniazdem w dnie. Górę zajmuje pełna belka: drut ciągnie ucho za ucho, a nie za cienką ścianę."""
    PRZOD, WNEKA_Y, DNO = 14.0, 36.0, 6.0

    def __init__(self, z, drut, gniazdo, kabel, z_rdzeniem, moc):
        self.z, self.gniazdo, self.kabel, self.z_rdzeniem, self.moc = z, gniazdo, kabel, z_rdzeniem, moc
        self.scianka = moc.scianka(4.0)
        self.TYL, self.POL_Y = -14.0 - self.scianka, self.WNEKA_Y + self.scianka
        promien, margines = (8.0, 11.0, 14.0)[moc.stopien], (4.5, 6.0, 8.0)[moc.stopien]
        self.ucho, self.ucho_linki = Luk(promien, drut, margines), Luk(promien, wytrzymalosc.LINKI[moc.stopien], margines)
        self.belka = self.ucho.glowa                # pół wysokości belki
        self.NAD, self.POD = self.belka, self.belka + 92.0
        self.pokrywa_g = min(moc.grubosc(3.0), 4.0)

    @property
    def z_rdzenia(self):
        return self.z - self.belka - 36.5

    @property
    def z_zacisku(self):
        return self.z_rdzenia - 36.0

    @property
    def srodek_x(self):
        return (self.TYL + self.PRZOD) / 2

    def rogi(self):
        w = 5.0 if self.moc.sruby else 4.0
        return [(y, z) for y in (-self.POL_Y + w, self.POL_Y - w) for z in (self.z + self.NAD - w, self.z - self.POD + w)]

    def korpus(self):
        x, z = (self.TYL, self.PRZOD), self.z
        pol_x = max(self.ucho.pol_x, self.ucho_linki.pol_x)
        bryla = b.blok(x, (-self.POL_Y, self.POL_Y), (z - self.POD, z + self.NAD))
        wneka = b.blok((self.TYL + self.scianka, self.PRZOD + 1), (-self.WNEKA_Y, self.WNEKA_Y), (z - self.POD + self.DNO, z - self.belka))
        przed_belka = b.blok((pol_x, self.PRZOD + 1), (-self.WNEKA_Y, self.WNEKA_Y), (z - self.belka - 1, z + self.NAD - self.scianka))
        slupki = [b.srodkowy((self.TYL, self.PRZOD + 2), y, zr, *((11, 11) if self.moc.sruby else (9, 9))) for y, zr in self.rogi()]
        wneki = [k.cut(slupki) for k in ((wneka, przed_belka) if self.PRZOD - pol_x > 2 else (wneka,))]
        dodaj, dziury = [bryla.cut(wneki)], []
        for luk, kat, od in ((self.ucho, 0, self.POL_Y), (self.ucho, 180, self.POL_Y), (self.ucho_linki, 90, self.NAD)):
            self._ucho(dodaj, dziury, luk, kat, od)
        dziury += self._otwory_pokrywy(self.TYL if self.moc.sruby else self.PRZOD - 9, self.PRZOD)
        dziury += [b.walec(2.65, (0, zn * (self.WNEKA_Y - 1), self.z_zacisku), (0, zn * (self.POL_Y + 1), self.z_zacisku)) for zn in (1, -1)]
        # Skropliny muszą mieć którędy wyjść, bo puszka wisi na dworze.
        dziury.append(b.walec(1.5, (self.srodek_x, 24, z - self.POD - 1), (self.srodek_x, 24, z - self.POD + self.DNO + 1)))
        dziury += self._otwor_kabla()
        if self.z_rdzeniem:
            dodaj.append(b.wzdluz_x(9.5, self.TYL + 1, 9.6, 0, self.z_rdzenia))
            dziury.append(b.wzdluz_x(b.PILOT_3 / 2, -4, 11, 0, self.z_rdzenia))
        return b.scal(dodaj, dziury)

    def _ucho(self, dodaj, dziury, luk, kat, od):
        """Ucho wystające z belki na zewnątrz; `od` to odległość ściany od osi puszki."""
        g, srodek = luk.pol_x, self._srodek_ucha(od)
        zastrzaly = [_trojkat_z([(self.TYL, od), (-g, od), (-g, od - g - self.TYL)], luk.glowa)] if -g - self.TYL > 1 else []
        if self.moc.zebra and self.PRZOD - g > 1:
            zastrzaly.append(_trojkat_z([(self.PRZOD, od), (g, od), (g, od + self.PRZOD - g)], luk.glowa))
        plyta = [b.wzdluz_x(luk.glowa, -g, g, srodek), b.blok((-g, g), (od - 1, srodek), (-luk.glowa, luk.glowa))]
        # Zastrzał nie może wyjść poza zaokrąglony koniec ucha.
        obrys = plyta[0].fuse(plyta[1])
        granica = b.wzdluz_x(luk.glowa, self.TYL - 1, self.PRZOD + 1, srodek).fuse(b.blok((self.TYL - 1, self.PRZOD + 1), (od - 1, srodek), (-luk.glowa, luk.glowa)))
        dodaj += [_obroc(k, 0, self.z, kat) for k in (obrys, *[k.common(granica) for k in zastrzaly])]
        dziury += [self._na_ucho(k, od, kat) for k in luk.kanal()]

    @staticmethod
    def _srodek_ucha(od):
        return od + 6.0

    def _na_ucho(self, ksztalt, od, kat):
        """Łuk ciągnie w -Y, a ucho wystaje w +Y, więc łuk się odwraca."""
        ksztalt.rotate(b.V(), b.X, 180)
        ksztalt.translate(b.Y * (self._srodek_ucha(od) - self.ucho.promien))
        return _obroc(ksztalt, 0, self.z, kat)

    def _otwor_kabla(self):
        if self.gniazdo:
            return [self._w_dnie(x) for x in b.otwory_gniazda(self.gniazdo, 0, 0, 0, self.DNO)]
        return [self._w_dnie(b.wzdluz_x(self.kabel / 2 + 0.2, -1, self.DNO + 1))]

    def _w_dnie(self, ksztalt):
        """Gniazdo jest opisane wzdłuż X; w dnie puszki patrzy w dół."""
        k = ksztalt.copy()
        k.rotate(b.V(), b.Y, -90)
        k.translate(b.V(self.srodek_x, 0, self.z - self.POD))
        return k

    def _otwory_pokrywy(self, x1, x2):
        r = 2.2 if self.moc.sruby else (b.PILOT_2 if x1 < self.PRZOD - 5 else b.PRZELOT_2) / 2
        return [b.wzdluz_x(r, x1 - 1, x2 + 1, y, z) for y, z in self.rogi()]

    def pokrywa(self):
        a = self.PRZOD
        plyta = b.blok((a, a + self.pokrywa_g), (-self.POL_Y, self.POL_Y), (self.z - self.POD, self.z + self.NAD))
        return b.scal([plyta], self._otwory_pokrywy(a, a + self.pokrywa_g))

    def sruby_pokrywy(self):
        """[(nazwa, bryła, opis)]"""
        x = self.PRZOD + self.pokrywa_g
        if self.moc.sruby:
            return [(*b.sruba_przelotowa(4, (x, y, z), (self.TYL, y, z)), T("nierdzewna; na wylot, ściska warstwy druku")) for y, z in self.rogi()]
        return [("Wkręt 2 × 10", b.wkret(x, y, z), T("samogwintujący")) for y, z in self.rogi()]

    def docisk(self):
        return b.scal([b.wzdluz_x(20, 9.8, 12.8, 0, self.z_rdzenia)], [b.wzdluz_x(1.7, 9, 14, 0, self.z_rdzenia)])

    def rdzen(self):
        zewn, wewn, wys = RDZEN
        x = -2.0
        return b.wzdluz_x(zewn / 2, x - wys / 2, x + wys / 2, 0, self.z_rdzenia).cut(b.wzdluz_x(wewn / 2, x - wys, x + wys, 0, self.z_rdzenia))

    def uzwojenie(self, zwoje=12):
        sredni, lista = (RDZEN[0] + RDZEN[1]) / 4, []
        for n in range(zwoje):
            kat = 2 * pi * n / zwoje
            srodek = b.V(-2.0, sredni * cos(kat), self.z_rdzenia + sredni * sin(kat))
            lista.append(Part.makeTorus(10.2, 1.1, srodek, b.V(0, -sin(kat), cos(kat))))
        return Part.makeCompound(lista)

    def zaciski(self):
        """Śruby M5 w bocznych ścianach: na zewnątrz koniec drutu, w środku uzwojenie."""
        lista = []
        for zn in (1, -1):
            y, z = zn * self.POL_Y, self.z_zacisku
            trzpien = b.walec(2.5, (0, zn * (self.WNEKA_Y - 9), z), (0, y, z))
            leb = b.walec(4.4, (0, y, z), (0, y + zn * 3.2, z))
            nakretka = b.walec(4.5, (0, zn * (self.WNEKA_Y - 4.5), z), (0, zn * self.WNEKA_Y, z))
            lista.append(trzpien.fuse([leb, nakretka]))
        return lista

    @property
    def _wylot(self):
        """y w układzie łuku, na którym drut opuszcza ucho."""
        return -self.ucho.promien - self.ucho.glowa - 3.0

    def oczka(self):
        """Pętle drutu w obu uszach i wyprowadzenia do zacisków."""
        lista = []
        for kat, zn in ((0, 1), (180, -1)):
            lista.append(self._na_ucho(self.ucho.petla(self._wylot), self.POL_Y, kat))
            y = zn * (self.POL_Y + 3.5)
            lista.append(b.drut([((0, zn * self.poczatek_drutu, self.z), (0, y + zn * 8, self.z - self.belka - 8), (0, y, self.z_zacisku))], self.ucho.d))
        return lista

    @property
    def poczatek_drutu(self):
        """|y|, od którego drut biegnie już swobodnie."""
        return self._srodek_ucha(self.POL_Y) - self.ucho.promien - self.ucho.skret(self._wylot)


def _trojkat_z(punkty, pol):
    """Zastrzał z punktów (x, y) wyciągnięty wzdłuż Z."""
    rogi = [b.V(x, y, -pol) for x, y in punkty]
    return Part.Face(Part.makePolygon(rogi + rogi[:1])).extrude(b.Z * (2 * pol))


def dodaj_puszke(q, z):
    rdzen = bool(q.dopasowanie.toroid)
    gniazdo = q.gniazdo if rdzen or not q.linia else None
    p = q.puszka = Puszka(z, q.d, gniazdo, max(q.kabel.srednica, q.przewod_w_skrzynce), rdzen, q.moc)
    q.druk("Puszka zasilania z uszami", p.korpus(), T("PETG albo ASA, wypełnienie 100%"))
    q.druk("Pokrywa puszki", p.pokrywa(), T("PETG albo ASA; brzeg uszczelnij silikonem"))
    for nazwa, s, opis in p.sruby_pokrywy():
        q.dodaj(nazwa, s, "sruba", opis)
    for s in p.zaciski():
        q.dodaj("Śruba M5 × 16 z nakrętką" if p.scianka < 6 else "Śruba M5 × 20 z nakrętką", s, "sruba", T("nierdzewna; zacisk drutu anteny"))
    if rdzen:
        q.druk("Docisk rdzenia", p.docisk())
        q.dodaj("Rdzeń FT240-43", p.rdzen(), "symetryzator", T("ferryt, Ø 61 × 35,6 × 12,7 mm"))
        q.dodaj("Uzwojenie symetryzatora", p.uzwojenie(), "symetryzator", opis_uzwojenia(q.dopasowanie))
        q.dodaj("Wkręt M3 × 10", b.wkret(12.8, 0, p.z_rdzenia), "sruba", T("samogwintujący"))
    if gniazdo:
        q.dodaj(f"Złącze {gniazdo.nazwa}", p._w_dnie(b.bryla_gniazda(gniazdo, 0.0, plyta=p.DNO)), "zlacze", gniazdo.zrodlo)
        wkrety = b.wkrety_gniazda(gniazdo, 0.0)
        for trzpien, leb in zip(wkrety[::2], wkrety[1::2]):
            q.dodaj("Wkręt M3 × 10" if gniazdo.otwor > 3 else "Wkręt 2 × 10", p._w_dnie(trzpien.fuse(leb)), "sruba", T("samogwintujący"))
    q.dodaj("Oczka i końcówki drutu", Part.makeCompound(p.oczka()), "metal", T("z tego samego drutu, wlicz w zapas"))
    dol = z - p.POD - (gniazdo.grubosc + gniazdo.wtyk[1] if gniazdo else -p.DNO)
    q.dodaj_kabel([(p.srodek_x, 0, dol), (p.srodek_x, 0, dol - 150)], T("50 Ω, w dół od puszki") if rdzen or not q.linia else "")
    return p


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
