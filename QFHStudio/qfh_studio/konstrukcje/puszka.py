"""Terenowa puszka zasilania anteny na linkach: korona z trzema uchami, a pod nią szczelna skrzynka na symetryzator.

Drut i linka ciągną wyłącznie koronę, czyli jedną płytę drukowaną płasko na stole. Skrzynka wisi pod nią i nie przenosi naciągu.
Wymiary uszczelki to sprawdzony przekrój daszkowy 2,2 × 2,6 mm z TPU, ściśnięty o 15%.
"""
from dataclasses import dataclass
from functools import lru_cache
from math import cos, pi, radians, sin, sqrt

import Part

from . import bryly as b, krawedzie, wytrzymalosc
from .izolatory import LUZ_PRZEWLEKANIA, Luk

RDZEN = (61.0, 35.55, 12.7)     # FT240-43: średnica zewnętrzna, wewnętrzna i wysokość

# Wnęka. Szerokość i głębokość wynikają z nawiniętego rdzenia, wysokość z rdzenia, zacisków i miejsca na lutowanie.
POL_Y, WYSOKOSC, GLEBOKOSC, PROMIEN = 36.0, 90.0, 30.0, 5.0
PACHWINA = 1.6                  # skos przy dnie; ostry karb pękałby pierwszy
COKOL, KOLNIERZ = 5.0, 6.0      # mm wzdłuż X, na których ściana ma pełną szerokość brzegu

# Brzeg od wnęki na zewnątrz: wpust, rowek uszczelki, ścianka. Odległości liczone od krawędzi wnęki.
WPUST, WPUST_WYS, LUZ_WPUSTU = 1.2, 1.5, 0.25
OS_USZCZELKI, ROWEK_SZER, ROWEK_GL = 3.3, 2.5, 2.21
USZCZELKA_SZER, USZCZELKA_WYS, GRZBIET = 2.2, 2.6, 0.35
BRZEG = 5.95

MIN_POD_LBEM, LUZ_LBA = 2.5, 0.3
MOLET = 4.8                     # podziałka ostrosłupów na pokrywie
PIERSCIEN, WGLEBIENIE = 1.5, 1.2        # grubość płaskiego pierścienia TPU i głębokość jego gniazda, czyli 20% ścisku
SRUBA_M5 = dict(leb=4.4, wys_lba=3.2, podkladka=7.5, wys_podkladki=1.2, nakretka=4.6, wys_nakretki=4.0)


@dataclass(frozen=True)
class Dlawik:
    """Dławnica kablowa poliamidowa z gwintem metrycznym. Uszczelnia jeden okrągły kabel."""
    gwint: int
    kabel_od: float
    kabel_do: float
    klucz: float
    zrodlo: str = "Lapp SKINTOP ST-M"

    @property
    def nazwa(self):
        return f"Dławik kablowy M{self.gwint} × 1,5"


DLAWIKI = (Dlawik(12, 3.5, 7.0, 15.0), Dlawik(16, 4.5, 10.0, 19.0), Dlawik(20, 7.0, 13.0, 25.0))


def dlawik(kabel):
    """Najmniejszy pasujący albo None, gdy wychodzi wiązka i trzeba ją zalać silikonem."""
    return next((x for x in DLAWIKI if kabel <= x.kabel_do), None)


@lru_cache(maxsize=16)
def _zbudowane(czesc, *nastawy):
    """Dwie największe bryły liczą się po kilka sekund, a przy zmianie długości drutu zostają te same."""
    return getattr(Puszka(0.0, *nastawy), czesc)()


class Puszka:
    """Układ jak w całej antenie: drut leży w x = 0 na wysokości `z`, a tylna ściana (-X) leży w druku na stole."""

    def __init__(self, z, drut, gniazdo, kabel, z_rdzeniem, moc, szczelna=True, wiazka=False):
        self.nastawy = drut, gniazdo, kabel, z_rdzeniem, moc, szczelna, wiazka
        self.z, self.gniazdo, self.kabel, self.z_rdzeniem, self.moc, self.szczelna = z, gniazdo, kabel, z_rdzeniem, moc, szczelna
        self.scianka = moc.scianka(4.0)
        self.brzeg = max(BRZEG, self.scianka + 2.0)
        promien, margines = (8.0, 11.0, 14.0)[moc.stopien], (4.5, 6.0, 8.0)[moc.stopien]
        self.ucho, self.ucho_linki = Luk(promien, drut, margines), Luk(promien, wytrzymalosc.LINKI[moc.stopien], margines)
        self.pol_x = max(self.ucho.pol_x, self.ucho_linki.pol_x)
        self.TYL = -self.pol_x                      # korona leży na stole całą płaszczyzną
        self.dno = self.TYL + self.scianka
        self.PRZOD = self.dno + GLEBOKOSC
        self.zg = z - self.ucho.glowa - self.brzeg  # strop wnęki
        self.zd = self.zg - WYSOKOSC
        self.POL_Y = POL_Y + self.scianka
        self.pokrywa_g = (5.0, 5.0, 6.0)[moc.stopien]
        self.sruba_m, self.od_sruby, self.pol_slupa = (4, 8.2, 5.2) if moc.sruby else (3, 7.6, 4.6)
        self.dlawik = dlawik(kabel) if szczelna and not (gniazdo or wiazka) else None

    # --- Położenia ---

    @property
    def z_rdzenia(self):
        return self.zg - 41.5

    @property
    def z_zacisku(self):
        return self.zg - 15.0

    @property
    def x_zacisku(self):
        """Środek gładkiego pola bocznej ściany, między cokołem a kołnierzem."""
        return (self.TYL + COKOL + self.PRZOD - KOLNIERZ) / 2

    @property
    def srodek_x(self):
        return (self.TYL + self.PRZOD) / 2

    @property
    def spod(self):
        """z dolnej płaszczyzny, do której przykręca się gniazdo."""
        return self.zd - self.brzeg

    @property
    def dol_slupow(self):
        return self.zd - self.od_sruby - self.pol_slupa

    @property
    def y_ucha(self):
        """|y| środka łuku drutu. Między kanałem drutu a kanałem linki zostaje pełny margines plastiku."""
        kanal, kanal_linki = (x.promien + x.r + LUZ_PRZEWLEKANIA for x in (self.ucho, self.ucho_linki))
        return max(POL_Y + self.brzeg - 4.0, kanal_linki + self.ucho.margines + kanal)

    @property
    def z_ucha(self):
        """Środek łuku linki; leży tuż nad drutem, żeby siły spotykały się prawie w jednym punkcie."""
        return self.z + 6.0

    def sruby(self):
        """[(y, z, kąt)] śrub pokrywy; kąt mówi, w którą stronę słup odstaje od ściany."""
        r = (PROMIEN + self.od_sruby) / sqrt(2) - PROMIEN
        bok, zs = POL_Y + self.od_sruby, (self.zg + self.zd) / 2
        rogi = [(a * (POL_Y + r), (self.zg + r) if c > 0 else (self.zd - r), {(1, 1): 45, (-1, 1): 135, (-1, -1): 225, (1, -1): 315}[(a, c)]) for a in (1, -1) for c in (1, -1)]
        # U dołu są dwie śruby zamiast jednej: środek zajmuje gniazdo, a słupy osłaniają je przed uderzeniem.
        return [*rogi, (bok, zs, 0), (-bok, zs, 180), (0.0, self.zg + self.od_sruby, 90), (22.0, self.zd - self.od_sruby, 270), (-22.0, self.zd - self.od_sruby, 270)]

    # --- Przekroje ---

    def _obrys(self, o, x):
        """Zaokrąglony prostokąt wnęki odsunięty o `o` na zewnątrz."""
        r, y, z1, z2 = PROMIEN + o, POL_Y + o, self.zd - o, self.zg + o
        s = r * (1 - 1 / sqrt(2))
        p = [b.V(x, *q) for q in ((y, z1 + r), (y, z2 - r), (y - s, z2 - s), (y - r, z2), (r - y, z2), (s - y, z2 - s), (-y, z2 - r), (-y, z1 + r), (s - y, z1 + s), (r - y, z1), (y - r, z1), (y - s, z1 + s))]
        return Part.Wire([Part.makeLine(p[0], p[1]), Part.Arc(p[1], p[2], p[3]).toShape(), Part.makeLine(p[3], p[4]), Part.Arc(p[4], p[5], p[6]).toShape(),
                          Part.makeLine(p[6], p[7]), Part.Arc(p[7], p[8], p[9]).toShape(), Part.makeLine(p[9], p[10]), Part.Arc(p[10], p[11], p[0]).toShape()])

    def _bryla(self, *przekroje):
        """Bryła z par (odsunięcie, x); między nimi są proste ściany albo skosy."""
        return Part.makeLoft([self._obrys(o, x) for o, x in przekroje], True, True)

    def _obwodka(self, od, do, x1, x2):
        return self._bryla((do, x1), (do, x2)).cut(self._bryla((od, x1 - 1), (od, x2 + 1)))

    def _slup(self, y, z, kat, x1, x2, faza):
        """Trapezowy słup śruby. Szeroka podstawa chowa się w ścianie. Fazę ma tam, gdzie jest krawędź: u spodu (x1) albo u wierzchu (x2)."""
        h, k = self.pol_slupa, radians(kat)

        def obrys(x, mniej):
            c = h - mniej
            uv = [(-9.0, -c - 5), (0.5, -c), (c - 2.6, -c), (c, 2.6 - c), (c, c - 2.6), (c - 2.6, c), (0.5, c), (-9.0, c + 5)]
            rogi = [b.V(x, y + u * cos(k) - v * sin(k), z + u * sin(k) + v * cos(k)) for u, v in uv]
            return Part.makePolygon(rogi + rogi[:1])
        przekroje = [obrys(x1, faza), obrys(x1 + faza, 0), obrys(x2, 0)] if x1 < self.PRZOD else [obrys(x1, 0), obrys(x2 - faza, 0), obrys(x2, faza)]
        return Part.makeLoft(przekroje, True, True)

    # --- Korpus ---

    def korpus(self):
        return self._na_wysokosci(_zbudowane("_korpus", *self.nastawy))

    def pokrywa(self):
        return self._na_wysokosci(_zbudowane("_pokrywa", *self.nastawy))

    def _na_wysokosci(self, ksztalt):
        kopia = ksztalt.copy()
        kopia.translate(b.Z * self.z)
        return kopia

    def _korpus(self):
        s, pas = self.scianka, self.brzeg
        wciecie = pas - s
        plaszcz = self._bryla((pas - 1.2, self.TYL), (pas, self.TYL + 1.2), (pas, self.TYL + COKOL), (s, self.TYL + COKOL + wciecie),
                              (s, self.PRZOD - KOLNIERZ - wciecie), (pas, self.PRZOD - KOLNIERZ), (pas, self.PRZOD))
        wneka = self._bryla((-PACHWINA, self.dno), (0, self.dno + PACHWINA), (0, self.PRZOD + 1))
        stopa_gniazda = b.blok((self.TYL + 1.2, self.PRZOD), (-22, 22), (self.spod, self.zd - 1))
        slupy = [self._slup(*q, self.TYL, self.PRZOD, 1.2) for q in self.sruby()]
        czesci = [plaszcz, self._korona(), stopa_gniazda, *slupy, *self._zebra()]
        dodaj, dziury = [b.scal(czesci, [wneka], None)], self._kanaly()
        if self.szczelna:
            # Wpust ustawia pokrywę i zasłania uszczelkę od środka.
            wpust = self._bryla((WPUST, self.PRZOD - 1), (WPUST, self.PRZOD + 1), (WPUST - 0.4, self.PRZOD + WPUST_WYS))
            dodaj.append(wpust.cut(self._bryla((0, self.PRZOD - 2), (0, self.PRZOD + 5))))
            dziury.append(self._obwodka(OS_USZCZELKI - ROWEK_SZER / 2, OS_USZCZELKI + ROWEK_SZER / 2, self.PRZOD - ROWEK_GL, self.PRZOD + 1))
        else:
            # Bez uszczelki do środka wejdzie woda, więc musi mieć którędy wyjść.
            dziury.append(b.walec(1.5, (self.srodek_x, 30, self.spod - 1), (self.srodek_x, 30, self.zd + 1)))
        dziury += [self._otwor_sruby(y, z) for y, z, _ in self.sruby()]
        dziury += self._otwory_zaciskow()
        dodane, wyciete = self._wyjscie_kabla()
        dodaj, dziury = dodaj + dodane, dziury + wyciete
        if self.z_rdzeniem:
            dodaj.append(b.wzdluz_x(9.5, self.dno - 1, self.dno + 23.6, 0, self.z_rdzenia))
            dziury.append(b.wzdluz_x(b.PILOT_3 / 2, self.dno + 10, self.dno + 25, 0, self.z_rdzenia))
        return b.scal(dodaj, dziury, None)

    def _korona(self):
        x, y, z = (self.TYL, self.pol_x), self.y_ucha, self.z
        r, r_linki, dol = self.ucho.glowa, self.ucho_linki.glowa, self.zg + 1.3
        czesci = [b.blok(x, (-POL_Y - self.brzeg, POL_Y + self.brzeg), (dol, z + r)), b.blok(x, (-y, y), (z - r, z + r)),
                  *(b.wzdluz_x(r, *x, zn * y, z) for zn in (1, -1)),
                  b.wzdluz_x(r_linki, *x, 0, self.z_ucha), b.blok(x, (-r_linki, r_linki), (z, self.z_ucha))]
        return krawedzie.zlagodz(b.scal(czesci, os=None), promien=8.0, faza=2.2)

    def _zebra(self):
        """W stylu żebrowanym pola bocznych ścian dostają pionowe żebra. Omijają podkładki zacisków."""
        if not self.moc.zebra:
            return []
        x = self.TYL + 3, self.PRZOD - 3
        wysokosci = [self.z_zacisku - 17 - 9 * n for n in range(2)] + [self.zd + 12 + 9 * n for n in range(3)]
        return [b.blok(x, (zn * (POL_Y + 1), zn * (POL_Y + self.brzeg - 0.4)), (z - 1.6, z + 1.6)) for zn in (1, -1) for z in wysokosci]

    def _kanaly(self):
        lista = []
        for luk, srodek, kat in ((self.ucho, self.y_ucha, 0), (self.ucho, self.y_ucha, 180), (self.ucho_linki, self.z_ucha - self.z, 90)):
            lista += [self._na_ucho(luk, k, srodek, kat) for k in (*luk.kanal(), *luk.lejki(luk.wyjscie(luk.glowa)))]
        return lista

    def _na_ucho(self, luk, ksztalt, srodek, kat):
        """Łuk ciągnie w -Y, a ucho wystaje w +Y, więc łuk się odwraca."""
        ksztalt.rotate(b.V(), b.X, 180)
        ksztalt.translate(b.Y * (srodek - luk.promien))
        ksztalt.rotate(b.V(), b.X, kat)
        ksztalt.translate(b.V(0, 0, self.z))
        return ksztalt

    def _otwor_sruby(self, y, z):
        """Otwór jest ślepy i leży na zewnątrz uszczelki, więc woda po śrubie nie wejdzie do środka."""
        if self.moc.sruby:
            return b.wzdluz_x(self.sruba_m / 2 + 0.25, self.TYL - 1, self.PRZOD + 1, y, z)
        return b.wzdluz_x(b.PILOT_3 / 2, self.PRZOD - 10 + MIN_POD_LBEM - 0.8, self.PRZOD + 1, y, z)

    def _otwory_zaciskow(self):
        x, z, lista = self.x_zacisku, self.z_zacisku, []
        for zn in (1, -1):
            lista.append(b.walec(2.65, (x, zn * (POL_Y - 1), z), (x, zn * (self.POL_Y + 1), z)))
            # Miejsce na szeroką podkładkę także tam, gdzie zachodzi na nią skos kołnierza albo słupa.
            lista.append(b.walec(SRUBA_M5["podkladka"] + 0.6, (x, zn * self.POL_Y, z), (x, zn * (self.POL_Y + 20), z)))
            if self.szczelna:
                lista.append(b.walec(6.2, (x, zn * (self.POL_Y - WGLEBIENIE), z), (x, zn * (self.POL_Y + 1), z)))
        return lista

    # --- Dno: gniazdo albo dławik ---

    def _wyjscie_kabla(self):
        """([dodaj], [odejmij]) opisane wzdłuż X, jak gniazdo, i położone na dnie."""
        g, grubosc = self.gniazdo, self.brzeg
        if not g:
            if not self.dlawik:
                return [], [self._w_dnie(b.wzdluz_x(self.kabel / 2 + 0.2, -1, grubosc + 1))]
            # Nakrętka dławika chwyta tylko cienką ścianę, stąd wybranie od środka.
            return [], [self._w_dnie(x) for x in (b.wzdluz_x(self.dlawik.gwint / 2 + 0.2, -1, grubosc + 1), b.wzdluz_x(self.dlawik.klucz * 0.58 + 0.8, 4.0, max(grubosc + 1, 9.5)))]
        if g.na_nakretke:
            return [], [self._w_dnie(x) for x in b.otwory_gniazda(g, 0, 0, 0, grubosc)]
        pilot, gleboko = (b.PILOT_3, b.PILOT_2)[g.otwor <= 3], 10.5 - g.grubosc
        wybranie = b.wzdluz_x(max(g.promien_otworow - pilot / 2 - 1.4, g.przepust / 2), self.plyta_gniazda, gleboko + 3, 0, 0)
        nadlewki = [b.wzdluz_x(pilot / 2 + 2.4, grubosc - 1, gleboko + 1.5, *q) for q in g.miejsca]
        dziury = [b.wzdluz_x(g.przepust / 2, -1, grubosc + 1), wybranie, *(b.wzdluz_x(pilot / 2, -1, gleboko, *q) for q in g.miejsca)]
        if self.pierscien_gniazda:
            r1, r2 = self.pierscien_gniazda
            dziury.append(b.wzdluz_x(r2 + 0.2, -1, WGLEBIENIE))
        return [self._w_dnie(x.cut(wybranie)) for x in nadlewki], [self._w_dnie(x) for x in dziury]

    @property
    def plyta_gniazda(self):
        """Tyle plastiku zostaje pod kołnierzem gniazda; grubsza płyta schowałaby końcówkę do lutowania."""
        return 3.7 if self.gniazdo and not self.gniazdo.na_nakretke else self.brzeg

    @property
    def pierscien_gniazda(self):
        """(promień wewnętrzny, zewnętrzny) uszczelki pod kołnierzem albo None, gdy się tam nie mieści."""
        g = self.gniazdo
        if not (self.szczelna and g) or g.na_nakretke:
            return None
        pilot = b.PILOT_3 if g.otwor > 3 else b.PILOT_2
        r1, r2 = g.przepust / 2 + 0.3, min(g.promien_otworow - pilot / 2 - 0.7, min(g.kolnierz) / 2 - 0.4)
        return (r1, r2) if r2 - r1 >= 1.0 else None

    def _w_dnie(self, ksztalt):
        """Gniazdo jest opisane wzdłuż X; w dnie puszki patrzy w dół."""
        k = ksztalt.copy()
        k.rotate(b.V(), b.Y, -90)
        k.translate(b.V(self.srodek_x, 0, self.spod))
        return k

    def bryla_gniazda(self):
        return self._w_dnie(b.bryla_gniazda(self.gniazdo, 0.0, plyta=self.plyta_gniazda))

    def wkrety_gniazda(self):
        wkrety = b.wkrety_gniazda(self.gniazdo, 0.0)
        return [self._w_dnie(trzpien.fuse(leb)) for trzpien, leb in zip(wkrety[::2], wkrety[1::2])]

    def bryla_dlawika(self):
        d = self.dlawik
        czesci = [b.wzdluz_x(d.gwint / 2, -1, 9), b.szesciokat(d.klucz, -6, 0), b.wzdluz_x(d.klucz * 0.5, -22, -6), b.szesciokat(d.klucz, 4.0, 8.5)]
        return self._w_dnie(czesci[0].fuse(czesci[1:]).cut(b.wzdluz_x(self.kabel / 2 + 0.05, -30, 20)))

    # --- Pokrywa i uszczelki ---

    def _pokrywa(self):
        a, g, pas = self.PRZOD, self.pokrywa_g, self.brzeg
        plyta = self._bryla((pas, a), (pas, a + g - 1.4), (pas - 1.4, a + g))
        slupy = [self._slup(*q, a, a + g, 1.2) for q in self.sruby()]
        pole = self._bryla((-2.0, a + g - 0.5), (-2.0, a + g + 0.4), (-3.1, a + g + 1.5))
        r = 1.7 if self.sruba_m == 3 else 2.25
        r_lba = (5.7 if self.sruba_m == 3 else 7.2) / 2 + LUZ_LBA
        dziury = [b.wzdluz_x(r, a - 1, a + g + 1, y, z) for y, z, _ in self.sruby()]
        dziury += [b.wzdluz_x(r_lba, a + MIN_POD_LBEM, a + g + 1, y, z) for y, z, _ in self.sruby()]
        if self.szczelna:
            dziury.append(self._obwodka(-LUZ_WPUSTU, WPUST + LUZ_WPUSTU, a - 1, a + WPUST_WYS + 0.3))
        return b.scal([plyta, *slupy, pole], [*dziury, *self._molet(a + g + 1.5)], None)

    def _molet(self, x):
        """Rzędy ściętych ostrosłupów na wypukłym polu. Środek zostaje gładki, na podpis pasma albo naklejkę."""
        pol_y, srodek, lista = 6 * MOLET, (self.zg + self.zd) / 2, []

        def rowek(kierunek, dlugosc, y, z):
            bok = b.Z if kierunek is b.Y else b.Y
            rogi = [b.V(x, y, z) + b.X * glebiej + bok * v for glebiej, v in ((0.5, -1.5), (-1.0, 0), (0.5, 1.5))]
            return Part.Face(Part.makePolygon(rogi + rogi[:1])).extrude(kierunek * dlugosc)
        for dol in (srodek - 7.5 * MOLET, srodek + 2.5 * MOLET):
            lista += [rowek(b.Y, 2 * pol_y, -pol_y, dol + n * MOLET) for n in range(6)]
            lista += [rowek(b.Z, 5 * MOLET, -pol_y + n * MOLET, dol) for n in range(13)]
        return lista

    def uszczelka(self):
        """Pierścień o przekroju daszka, w stanie swobodnym na dnie rowka. Płaskim spodem leży w druku na stole."""
        x, d, h = self.PRZOD - ROWEK_GL, USZCZELKA_SZER / 2, USZCZELKA_WYS
        g, o = d * GRZBIET, OS_USZCZELKI
        zewn = self._bryla((o + d, x), (o + d, x + h / 2), (o + g, x + h))
        # Narzędzie wychodzi ponad grzbiet po tym samym skosie, żeby nie dzielić z nim ściany.
        skos = (d - g) / (h / 2)
        return zewn.cut(self._bryla((o - d, x - 1), (o - d, x + h / 2), (o - g + 0.5 * skos, x + h + 0.5)))

    def uszczelka_gniazda(self):
        r1, r2 = self.pierscien_gniazda
        return self._w_dnie(b.wzdluz_x(r2, WGLEBIENIE - PIERSCIEN, WGLEBIENIE).cut(b.wzdluz_x(r1, -5, 5)))

    def uszczelki_zaciskow(self):
        x, z, lista = self.x_zacisku, self.z_zacisku, []
        for zn in (1, -1):
            od, do = zn * (self.POL_Y - WGLEBIENIE), zn * (self.POL_Y - WGLEBIENIE + PIERSCIEN)
            lista.append(b.walec(6.0, (x, od, z), (x, do, z)).cut(b.walec(2.55, (x, od - zn, z), (x, do + zn, z))))
        return lista

    def sruby_pokrywy(self):
        """[(nazwa, bryła)]"""
        x = self.PRZOD + MIN_POD_LBEM
        if self.moc.sruby:
            return [b.sruba_przelotowa(self.sruba_m, (x, y, z), (self.TYL, y, z)) for y, z, _ in self.sruby()]
        return [("Wkręt M3 × 10", b.wzdluz_x(1.5, x - 10, x, y, z).fuse(b.wzdluz_x(2.85, x, x + 1.65, y, z))) for y, z, _ in self.sruby()]

    # --- Wnętrze ---

    def docisk(self):
        x = self.dno + 23.8
        return b.scal([b.wzdluz_x(20, x, x + 3, 0, self.z_rdzenia)], [b.wzdluz_x(1.7, x - 1, x + 4, 0, self.z_rdzenia)])

    def wkret_docisku(self):
        return b.wkret(self.dno + 26.8, 0, self.z_rdzenia)

    def rdzen(self):
        zewn, wewn, wys = RDZEN
        x = self.dno + 12.0
        return b.wzdluz_x(zewn / 2, x - wys / 2, x + wys / 2, 0, self.z_rdzenia).cut(b.wzdluz_x(wewn / 2, x - wys, x + wys, 0, self.z_rdzenia))

    def uzwojenie(self, zwoje=12):
        sredni, lista = (RDZEN[0] + RDZEN[1]) / 4, []
        for n in range(zwoje):
            kat = 2 * pi * n / zwoje
            srodek = b.V(self.dno + 12.0, sredni * cos(kat), self.z_rdzenia + sredni * sin(kat))
            lista.append(Part.makeTorus(10.2, 1.1, srodek, b.V(0, -sin(kat), cos(kat))))
        return Part.makeCompound(lista)

    def zaciski(self):
        """(nazwa, [bryły]) śrub M5 w bocznych ścianach: w środku uzwojenie, na zewnątrz koniec drutu między nakrętkami."""
        m, x, z, lista = SRUBA_M5, self.x_zacisku, self.z_zacisku, []
        poza = m["wys_podkladki"] + 2 * m["wys_nakretki"] + self.ucho.d + 0.5
        dlugosc = next(q for q in b.DLUGOSCI_SRUB if q >= self.scianka + m["wys_podkladki"] + poza)
        for zn in (1, -1):
            def tarcza(r, od, grubosc):
                return b.walec(r, (x, zn * od, z), (x, zn * (od + grubosc), z))
            leb = POL_Y - m["wys_podkladki"]
            nakretka = self.POL_Y + m["wys_podkladki"]
            czesci = [tarcza(m["leb"], leb - m["wys_lba"], m["wys_lba"]), tarcza(5.0, leb, m["wys_podkladki"]), tarcza(m["podkladka"], self.POL_Y, m["wys_podkladki"]),
                      tarcza(m["nakretka"], nakretka, m["wys_nakretki"]), tarcza(m["nakretka"], nakretka + m["wys_nakretki"] + self.ucho.d, m["wys_nakretki"])]
            lista.append(tarcza(2.5, leb, dlugosc).fuse(czesci))
        return f"Śruba M5 × {dlugosc} z 2 nakrętkami", lista

    # --- Drut ---

    @property
    def _wylot(self):
        """y w układzie łuku, na którym drut opuszcza ucho."""
        return -self.ucho.promien - self.ucho.glowa - 3.0

    def oczka(self):
        """Pętle drutu w obu uszach i wyprowadzenia do zacisków."""
        y = self.POL_Y + SRUBA_M5["wys_podkladki"] + SRUBA_M5["wys_nakretki"] + self.ucho.d / 2
        lista = []
        for kat, zn in ((0, 1), (180, -1)):
            lista.append(self._na_ucho(self.ucho, self.ucho.petla(self._wylot), self.y_ucha, kat))
            lista.append(b.drut([((0, zn * self.poczatek_drutu, self.z), (self.x_zacisku, zn * (y + 14), self.z - self.ucho.glowa - 8),
                                  (self.x_zacisku, zn * y, self.z_zacisku + 2.5 + self.ucho.d / 2))], self.ucho.d))
        return lista

    @property
    def poczatek_drutu(self):
        """|y|, od którego drut biegnie już swobodnie."""
        return self.y_ucha - self.ucho.promien - self.ucho.skret(self._wylot)
