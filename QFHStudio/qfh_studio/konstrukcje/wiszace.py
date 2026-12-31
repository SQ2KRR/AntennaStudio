"""Anteny z drutu na linkach: puszka z symetryzatorem i izolatory, które naprawdę trzymają drut.

Drut nie wisi na lutowaniu: przechodzi przez grube ucho, a dopiero jego koniec idzie do śruby zaciskowej.
"""
from qfh_studio.jezyk import T

from dataclasses import dataclass
from math import atan2, cos, degrees, hypot, pi, radians, sin

import Part

from . import bryly as b

RDZEN = (61.0, 35.55, 12.7)     # FT240-43: średnica zewnętrzna, wewnętrzna i wysokość
GRUBOSC_UCHA = 12.0
KRAWEDZ_UCHA = 6.0
NAJGRUBSZY_DRUT = 6.0
LINKA = 4.0
ZAPAS_NA_OCZKA = 200.0          # mm drutu na każde oczko i wyprowadzenie do zacisku


@dataclass(frozen=True)
class Oczko:
    """Pętla z drutu albo linki przewleczona przez otwór i owinięta wokół krawędzi ucha."""
    d: float
    grubosc: float = GRUBOSC_UCHA
    krawedz: float = KRAWEDZ_UCHA

    @property
    def promien(self):
        return hypot(self.grubosc / 2, self.krawedz / 2) + self.d / 2 + 0.5

    @property
    def otwor(self):
        """Promień otworu, w którym pętla mieści się z luzem."""
        return max(4.0, (self.promien - self.krawedz / 2 + self.d / 2) / 2 + 0.6)

    @property
    def od_brzegu(self):
        """Odległość środka otworu od brzegu ucha."""
        return self.krawedz + self.otwor

    def bryla(self, y_brzegu, strona=1):
        """`strona` = 1, gdy materiał ucha leży po stronie +Y od brzegu."""
        return Part.makeTorus(self.promien, self.d / 2, b.V(0, y_brzegu + strona * self.krawedz / 2, 0), b.Z)


def _obroc(ksztalt, y, z, kat):
    ksztalt.rotate(b.V(), b.X, kat)
    ksztalt.translate(b.V(0, y, z))
    return ksztalt


# --- Puszka --------------------------------------------------------------

class Puszka:
    """Prostopadłościan na rdzeń, z gniazdem w dnie, uszami na drut po bokach i uchem na linkę u góry."""
    TYL, PRZOD, POL_Y, SCIANKA, DNO = -18.0, 14.0, 40.0, 4.0, 6.0
    NAD, POD = 20.0, 76.0       # ile puszki jest nad i pod osią drutu
    WNEKA_Y = POL_Y - SCIANKA

    def __init__(self, z, drut, gniazdo, kabel, z_rdzeniem):
        self.z, self.gniazdo, self.kabel, self.z_rdzeniem = z, gniazdo, kabel, z_rdzeniem
        self.oczko = Oczko(drut)
        self.linka = Oczko(LINKA)

    @property
    def z_rdzenia(self):
        return self.z - 20.5

    @property
    def z_zacisku(self):
        return self.z - 56.5

    @property
    def koniec_ucha(self):
        return self.POL_Y + 2 * self.oczko.otwor + KRAWEDZ_UCHA + 4.0

    @property
    def srodek_x(self):
        return (self.TYL + self.PRZOD) / 2

    def rogi(self):
        return [(y, z) for y in (-self.POL_Y + 4, self.POL_Y - 4) for z in (self.z + self.NAD - 4, self.z - self.POD + 4)]

    def korpus(self):
        x, z = (self.TYL, self.PRZOD), self.z
        bryla = b.blok(x, (-self.POL_Y, self.POL_Y), (z - self.POD, z + self.NAD))
        wneka = b.blok((self.TYL + self.SCIANKA, self.PRZOD + 1), (-self.WNEKA_Y, self.WNEKA_Y), (z - self.POD + self.DNO, z + self.NAD - self.SCIANKA))
        wneka = wneka.cut([b.srodkowy((self.TYL, self.PRZOD + 2), y, zr, 9, 9) for y, zr in self.rogi()])
        dodaj, dziury = [bryla.cut(wneka)], []
        for kat, brzeg, oczko in ((0, self.koniec_ucha, self.oczko), (180, self.koniec_ucha, self.oczko)):
            self._ucho(dodaj, dziury, oczko, kat, 0.0, z, self.POL_Y - 1, brzeg)
        self._ucho(dodaj, dziury, self.linka, 90, 0.0, z + self.NAD, -1.0, 2 * self.linka.otwor + KRAWEDZ_UCHA + 4)
        dziury += [b.wzdluz_x(b.PILOT_2 / 2, self.PRZOD - 9, self.PRZOD + 1, y, zr) for y, zr in self.rogi()]
        dziury += [b.walec(2.65, (0, zn * (self.WNEKA_Y - 1), self.z_zacisku), (0, zn * (self.POL_Y + 1), self.z_zacisku)) for zn in (1, -1)]
        # Skropliny muszą mieć którędy wyjść, bo puszka wisi na dworze.
        dziury.append(b.walec(1.5, (self.srodek_x, 24, z - self.POD - 1), (self.srodek_x, 24, z - self.POD + self.DNO + 1)))
        dziury += self._otwor_kabla()
        if self.z_rdzeniem:
            slupek = b.wzdluz_x(9.5, self.TYL + 1, 9.6, 0, self.z_rdzenia)
            dodaj.append(slupek)
            dziury.append(b.wzdluz_x(b.PILOT_3 / 2, -4, 11, 0, self.z_rdzenia))
        return b.scal(dodaj, dziury)

    @staticmethod
    def _ucho(dodaj, dziury, oczko, kat, y, z, od, brzeg):
        pol, g = oczko.otwor + 9.0, GRUBOSC_UCHA / 2
        plyta = b.blok((-g, g), (od, brzeg), (-pol, pol))
        # Ścięte naroża: drut i linka nie zaczepiają o ostry róg.
        naroza = [Part.makeBox(2 * g + 2, 9, 9, b.V(-g - 1, -4.5, -4.5)) for _ in (1, -1)]
        for n, zn in zip(naroza, (1, -1)):
            n.rotate(b.V(), b.X, 45)
            n.translate(b.V(0, brzeg, zn * pol))
        dodaj.append(_obroc(plyta.cut(naroza), y, z, kat))
        dziury.append(_obroc(b.wzdluz_x(oczko.otwor, -g - 1, g + 1, brzeg - oczko.od_brzegu, 0), y, z, kat))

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

    def pokrywa(self):
        a = self.PRZOD
        plyta = b.blok((a, a + 3), (-self.POL_Y, self.POL_Y), (self.z - self.POD, self.z + self.NAD))
        return b.scal([plyta], [b.wzdluz_x(b.PRZELOT_2 / 2, a - 1, a + 4, y, z) for y, z in self.rogi()])

    def wkrety(self):
        return [b.wkret(self.PRZOD + 3, y, z) for y, z in self.rogi()]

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

    def oczka(self):
        """Pętle drutu w obu uszach i wyprowadzenia do zacisków."""
        lista = []
        for zn in (1, -1):
            k = self.oczko.bryla(zn * self.koniec_ucha, -zn)
            k.translate(b.V(0, 0, self.z))
            lista.append(k)
            y = zn * (self.POL_Y + 3.5)
            x = GRUBOSC_UCHA / 2 + self.oczko.d / 2 + 0.6
            lista.append(b.drut([((x, zn * (self.koniec_ucha - self.oczko.krawedz / 2), self.z), (x, y, self.z - 26), (x, y, self.z_zacisku))], self.oczko.d))
        return lista

    @property
    def poczatek_drutu(self):
        """|y|, od którego drut biegnie już swobodnie."""
        return self.koniec_ucha - self.oczko.krawedz / 2 + self.oczko.promien


def dodaj_puszke(q, z):
    rdzen = bool(q.dopasowanie.toroid)
    gniazdo = q.gniazdo if rdzen or not q.linia else None
    p = Puszka(z, q.d, gniazdo, max(q.kabel.srednica, q.przewod_w_skrzynce), rdzen)
    q.druk("Puszka zasilania z uszami", p.korpus(), T("PETG albo ASA, pełne wypełnienie w uszach"))
    q.druk("Pokrywa puszki", p.pokrywa(), T("PETG albo ASA; brzeg uszczelnij silikonem"))
    for w in p.wkrety():
        q.dodaj("Wkręt 2 × 10", w, "sruba", T("samogwintujący"))
    for s in p.zaciski():
        q.dodaj("Śruba M5 × 16 z nakrętką", s, "sruba", T("nierdzewna; zacisk drutu anteny"))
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

def _linka(brzeg, oczko, y, z, kat):
    """Kawałek linki odciągowej, żeby było widać, w który otwór idzie."""
    od = brzeg - oczko.krawedz / 2 + oczko.promien
    k = Part.makeCompound([oczko.bryla(brzeg, -1), b.walec(oczko.d / 2, (0, od, 0), (0, od + 120, 0))])
    return _obroc(k, y, z, kat)


def _izolator_koncowy(oczko, linka):
    """Wzdłuż +Y: brzeg w zerze, otwór na drut, 45 mm izolacji i otwór na linkę. Zwraca (bryła, długość)."""
    y1 = oczko.od_brzegu
    y2 = y1 + 45.0
    dlugosc, pol, g = y2 + linka.od_brzegu, max(oczko.otwor, linka.otwor) + 9.0, GRUBOSC_UCHA / 2
    return b.scal([b.blok((-g, g), (0, dlugosc), (-pol, pol))],
                  [b.wzdluz_x(oczko.otwor, -g - 1, g + 1, y1, 0), b.wzdluz_x(linka.otwor, -g - 1, g + 1, y2, 0)]), dlugosc


def dodaj_koniec(q, y, z, kat):
    """Izolator na końcu ramienia: zgięcie drutu w otworze wypada dokładnie w punkcie (y, z)."""
    oczko, linka = Oczko(q.d), Oczko(LINKA)
    bryla, dlugosc = _izolator_koncowy(oczko, linka)
    cofniecie = oczko.krawedz / 2 + oczko.promien
    y0, z0 = y - cofniecie * cos(radians(kat)), z - cofniecie * sin(radians(kat))
    q.druk("Izolator końcowy", _obroc(bryla, y0, z0, kat), T("PETG albo ASA, pełne wypełnienie"))
    q.dodaj("Oczka i końcówki drutu", _obroc(oczko.bryla(0.0), y0, z0, kat), "metal", T("z tego samego drutu, wlicz w zapas"))
    q.dodaj("Linka odciągowa", _linka(dlugosc, linka, y0, z0, kat), "nosnik", T("poliestrowa Ø {0:g} mm, długość według miejsca").format(LINKA), "izolator")
    return 2 * oczko.promien


def dodaj_naroze(q, numer, y, z, osie):
    """Drut przechodzi przez kanał w środku klocka i sam się układa; linka ciągnie za drugi koniec."""
    kat, g, pol, linka = degrees(atan2(z, y)), 8.0, 17.0, Oczko(LINKA, 16.0, 10.0)
    brzeg = 22.0 + linka.od_brzegu + linka.otwor
    bryla = _obroc(b.blok((-g, g), (-24.0, brzeg), (-pol, pol)), y, z, kat)
    otwor = _obroc(b.wzdluz_x(linka.otwor, -g - 1, g + 1, brzeg - linka.od_brzegu, 0), y, z, kat)
    # Wystarczą dwa odcinki przy tym narożu; cały trójkąt tylko spowalniałby wycinanie.
    kanal = b.drut([_przy_narozu(osie, y, z)], q.d + 2.4)
    q.druk(f"Izolator naroża {numer}", b.scal([bryla], [otwor, *kanal.Solids]), T("PETG albo ASA, pełne wypełnienie"))
    q.dodaj("Linka odciągowa", _linka(brzeg, linka, y, z, kat), "nosnik", T("poliestrowa Ø {0:g} mm, długość według miejsca").format(LINKA), "izolator")


def _przy_narozu(naroza, y, z, zasieg=60.0):
    i = min(range(len(naroza)), key=lambda n: hypot(naroza[n][0] - y, naroza[n][1] - z))
    punkty = []
    for sasiad in (naroza[i - 1], naroza[(i + 1) % len(naroza)]):
        dl = hypot(sasiad[0] - y, sasiad[1] - z)
        punkty.append((0.0, y + (sasiad[0] - y) * zasieg / dl, z + (sasiad[1] - z) * zasieg / dl))
    return punkty[0], (0.0, y, z), punkty[1]


# --- Całe anteny ---------------------------------------------------------

def _sprawdz(q):
    if q.d > NAJGRUBSZY_DRUT:
        raise ValueError(T("Antena tej wielkości wisi na linkach, więc potrzebuje drutu do Ø {0:g} mm. Zmniejsz średnicę drutu.").format(NAJGRUBSZY_DRUT))


def _drut(q, osie, dlugosc):
    x = q.zasilany
    q.dodaj(f"{x.znak} • {x.nazwa}", b.drut(osie, q.d), "metal",
            T("Ø {0:g} mm, {1} mm i {2:.0f} mm zapasu na każde oczko").format(q.d, dlugosc, ZAPAS_NA_OCZKA), os=(tuple(osie), q.d))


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


def buduj_delta(q, naroza):
    _sprawdz(q)
    z = naroza[0][1]
    p = dodaj_puszke(q, z)
    y0 = p.poczatek_drutu
    _drut(q, [((0.0, y0, z), *((0.0, y, h) for y, h in naroza), (0.0, -y0, z))], f"{q.zasilany.dlugosc:.0f}")
    for i, (y, h) in enumerate(naroza, 1):
        dodaj_naroze(q, i, y, h, naroza)
