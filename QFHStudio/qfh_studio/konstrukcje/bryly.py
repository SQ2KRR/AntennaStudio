"""Klocki, z których powstaje każda konstrukcja: nośnik, uchwyty, skrzynka zasilania, gniazda i obejma masztu.

Każdy uchwyt drukuje się tylną ścianą (-X) na stole. Kieszenie i rowki otwierają się do przodu, więc nie potrzebują podpór.
"""

from dataclasses import dataclass
from math import ceil, sqrt

import FreeCAD as App
import Part

from ..montaz.bryly import zloz

V = App.Vector
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)

# Wkręt 2 × 10 w otworze 1,8 mm trzyma w wydruku najlepiej; M3 × 10 sam nacina otwór 2,6 mm.
PILOT_2, PRZELOT_2, PILOT_3, PRZELOT_3 = 1.8, 2.3, 2.6, 3.4
SCIANKA = 3.0
TYL_SKRZYNKI = 6.0      # w nią wchodzą wkręty kołnierza gniazda
POKRYWA = 2.5
NAKRETKI = {3: (5.5, 2.4), 4: (7.0, 3.2), 5: (8.0, 4.7), 6: (10.0, 5.2), 8: (13.0, 6.8)}    # na płasko, wysokość


@dataclass(frozen=True)
class Czesc:
    """Jedna pozycja złożenia. Tylko `druk` trafia do STL."""
    nazwa: str
    ksztalt: object
    rodzaj: str             # druk, metal, nosnik, zlacze, kabel, blacha, sruba
    opis: str = ""          # materiał i wymiar do wykazu

    @property
    def druk(self):
        return self.rodzaj == "druk"


# --- Proste bryły --------------------------------------------------------

def blok(x, y, z):
    """Prostopadłościan z trzech par granic."""
    (x1, x2), (y1, y2), (z1, z2) = (sorted(q) for q in (x, y, z))
    return Part.makeBox(x2 - x1, y2 - y1, z2 - z1, V(x1, y1, z1))


def srodkowy(x, y0, z0, szer, wys):
    return blok(x, (y0 - szer / 2, y0 + szer / 2), (z0 - wys / 2, z0 + wys / 2))


def walec(r, a, b):
    a, b = V(*a), V(*b)
    return Part.makeCylinder(r, (b - a).Length, a, b - a)


def wzdluz_x(r, x1, x2, y=0.0, z=0.0):
    return walec(r, (x1, y, z), (x2, y, z))


def szesciokat(na_plasko, x1, x2, y=0.0, z=0.0):
    r = na_plasko / sqrt(3)
    rogi = [V(x1, y + r * a, z + r * b) for a, b in ((1, 0), (0.5, 0.8660254), (-0.5, 0.8660254), (-1, 0), (-0.5, -0.8660254), (0.5, -0.8660254))]
    return Part.Face(Part.makePolygon(rogi + rogi[:1])).extrude(X * (x2 - x1))


def drut(osie, d):
    """Podgląd zagiętego przewodu; kule wypełniają narożniki."""
    bryly = []
    for os in osie:
        punkty = [V(*q) for q in os]
        bryly += [Part.makeCylinder(d / 2, (b - a).Length, a, b - a) for a, b in zip(punkty, punkty[1:]) if (b - a).Length > 1e-6]
        bryly += [Part.makeSphere(d / 2, q) for q in punkty[1:-1]]
    return Part.makeCompound(bryly)


def rowek(osie, r, x_przod):
    """Narzędzia rowka otwartego do przodu.

    Dno jest wielokątem opisanym na drucie, a nie łukiem: same płaszczyzny sklejają się pewnie i drukują bez schodków.
    """
    przod = max(x_przod, max(q[0] for os in osie for q in os) + r + 0.5)
    narzedzia = []
    for os in osie:
        punkty = [V(*q) for q in os]
        for a, b in zip(punkty, punkty[1:]):
            w = V(0, b.y - a.y, b.z - a.z)
            if w.Length < 1e-6:
                continue
            w.normalize()
            bok = V(0, -w.z, w.y)
            profil = [(-r, -0.4142 * r), (-0.4142 * r, -r), (przod - min(a.x, b.x), -r), (przod - min(a.x, b.x), r), (-0.4142 * r, r), (-r, 0.4142 * r)]
            rogi = [a + X * x + bok * h for x, h in profil]
            narzedzia.append(Part.Face(Part.makePolygon(rogi + rogi[:1])).extrude(b - a))
        # Wiercenie w narożu jest odrobinę szersze od rowka, bo styczne ścianki psują sklejanie brył.
        narzedzia += [Part.makeCylinder(1.1 * r, przod - q.x + 1.02 * r, V(q.x - 1.02 * r, q.y, q.z), X) for q in punkty[1:-1]]
    return narzedzia


# --- Nośnik --------------------------------------------------------------

class Nosnik:
    """Rurka, profil albo szpilki. (y, z) to położenie osi względem środka elementów."""

    def __init__(self, p, z=0.0, rozstaw_szpilek=None):
        self.rodzaj, self.luz, self.z = p["nosnik"], p["luz"], z
        self.szpilka = self.rodzaj == "szpilka"
        self.sruba = int(p["szpilka_m"])
        if self.szpilka:
            self.szer = self.wys = float(self.sruba)
            pol = (self.sruba + 7.0) / 2 if rozstaw_szpilek is None else rozstaw_szpilek / 2
            self.osie = ((pol, z), (-pol, z)) if int(p["ile_szpilek"]) == 2 or rozstaw_szpilek else ((0.0, z),)
        else:
            self.szer = p["boom"]
            self.wys = p["boom"] if self.rodzaj == "rurka" else p["wys"]
            self.osie = ((0.0, z),)
        self.scianka = p["scianka_n"] if self.rodzaj == "druk" else 0.0

    @property
    def okragly(self):
        return self.rodzaj in ("rurka", "szpilka")

    @property
    def polowa(self):
        """Pół szerokości razem ze ścianką uchwytu."""
        return max(abs(y) for y, _ in self.osie) + self.szer / 2 + SCIANKA

    @property
    def gora(self):
        return self.z + self.wys / 2

    @property
    def dol(self):
        return self.z - self.wys / 2

    def ksztalty(self, x1, x2, powieksz=0.0):
        """Przekrój wyciągnięty wzdłuż X, powiększony z każdej strony."""
        if self.okragly:
            return [wzdluz_x(self.szer / 2 + powieksz, x1, x2, y, z) for y, z in self.osie]
        return [srodkowy((x1, x2), y, z, self.szer + 2 * powieksz, self.wys + 2 * powieksz) for y, z in self.osie]

    def tuleja(self, x1, x2):
        """Obejmujący materiał uchwytu."""
        if self.szpilka and len(self.osie) == 2 and abs(self.osie[0][0]) < self.szer + 2 * SCIANKA:
            return [srodkowy((x1, x2), 0, self.z, 2 * self.polowa, self.szer + 2 * SCIANKA)]
        return self.ksztalty(x1, x2, SCIANKA)

    def otwor(self, x1, x2):
        return self.ksztalty(x1 - 1, x2 + 1, self.luz / 2)

    def blokada(self, x, kierunek=-1):
        """([dodaj], [odejmij]) wkrętu 2 × 10, który dociska nośnik. Szpilkę trzymają nakrętki."""
        if self.szpilka:
            return [], []
        y, z = self.osie[0]
        if kierunek == "bok":
            krawedz = self.szer / 2
            return ([blok((x - 4, x + 4), (krawedz - 0.5, krawedz + 7), (z - 4, z + 4))],
                    [walec(PILOT_2 / 2, (x, krawedz - 1, z), (x, krawedz + 8, z))])
        krawedz = self.dol
        return ([blok((x - 4, x + 4), (y - 4, y + 4), (krawedz - 7, krawedz + 0.5))],
                [walec(PILOT_2 / 2, (x, y, krawedz - 8), (x, y, krawedz + 1))])

    def bryla(self, x1, x2):
        """Sam nośnik; drukowany jest w środku pusty."""
        ksztalty = self.ksztalty(x1, x2)
        if not self.scianka:
            return ksztalty
        return [ksztalty[0].cut(srodkowy((x1 - 1, x2 + 1), 0, self.z, self.szer - 2 * self.scianka, self.wys - 2 * self.scianka))]


# --- Gniazda -------------------------------------------------------------

def otwory_gniazda(g, x_tyl, y, z, grubosc):
    """Co wyciąć w ścianie, żeby gniazdo weszło od tyłu (-X), a końcówka była dostępna od przodu."""
    odejmij = [_przepust(g, x_tyl, x_tyl + grubosc, y, z)]
    zostaje = 2.0 if not g.na_nakretke else 2.5
    if grubosc > zostaje + 0.2:
        r = g.klucz_nakretki / sqrt(3) + 0.6 if g.na_nakretke else max(g.promien_otworow - 1.9, g.przepust / 2)
        odejmij.append(wzdluz_x(r, x_tyl + zostaje, x_tyl + grubosc + 1, y, z))
    pilot = PILOT_3 if g.otwor > 3 else PILOT_2
    return odejmij + [wzdluz_x(pilot / 2, x_tyl - 1, x_tyl + grubosc + 1, y + a, z + b) for a, b in g.miejsca]


def _przepust(g, x1, x2, y, z):
    otwor = wzdluz_x(g.przepust / 2, x1 - 1, x2 + 1, y, z)
    if not g.na_plasko:
        return otwor
    return otwor.common(blok((x1 - 2, x2 + 2), (y - 20, y + 20), (z - 20, z - g.przepust / 2 + g.na_plasko + 0.1)))


def bryla_gniazda(g, x, y=0.0, z=0.0, plyta=0.0):
    """Podgląd gniazda, którego płyta zaczyna się w `x`. Do przodu sięga tylko końcówka."""
    d, dlugosc = g.koncowka
    if g.na_nakretke:
        sruba, na_plasko = plyta + 3.0, g.klucz_nakretki
        gwint = wzdluz_x(g.gwint / 2, x, x + sruba, y, z)
        if g.na_plasko:
            gwint = gwint.common(blok((x - 1, x + sruba + 1), (y - 20, y + 20), (z - 20, z - g.przepust / 2 + g.na_plasko)))
        czesci = [wzdluz_x(g.gwint / 2, x - g.wylot, x, y, z), gwint, szesciokat(na_plasko, x + min(plyta, 2.5), x + min(plyta, 2.5) + 2.2, y, z),
                  szesciokat(na_plasko, x - 2.0, x, y, z), wzdluz_x(d / 2, x + sruba, x + sruba + dlugosc, y, z)]
        return czesci[0].fuse(czesci[1:])
    kolnierz = srodkowy((x - g.grubosc, x), y, z, *g.kolnierz)
    kolnierz = kolnierz.cut([wzdluz_x(g.otwor / 2, x - g.grubosc - 1, x + 1, y + a, z + b) for a, b in g.miejsca])
    r_izolatora = min(g.przepust / 2 - 0.3, 6.0)
    izolator = max(plyta, 0.8)      # tyle wystaje nawet w gnieździe przykręconym do cienkiej blachy
    czesci = [wzdluz_x(g.gwint / 2, x - g.grubosc - g.wylot, x - g.grubosc, y, z), wzdluz_x(r_izolatora, x, x + izolator, y, z),
              wzdluz_x(d / 2, x + izolator, x + izolator + dlugosc, y, z)]
    otwor_wtyku = wzdluz_x(g.gwint * 0.36, x - g.grubosc - g.wylot - 1, x - g.grubosc - 1, y, z)
    return kolnierz.fuse(czesci).cut(otwor_wtyku)


def wkrety_gniazda(g, x, y=0.0, z=0.0):
    fi = 3.0 if g.otwor > 3 else 2.0
    czesci = []
    for a, b in g.miejsca:
        czesci += [wzdluz_x(fi / 2 - 0.15, x - g.grubosc, x - g.grubosc + 10, y + a, z + b), wzdluz_x(fi * 0.95, x - g.grubosc - fi * 0.7, x - g.grubosc, y + a, z + b)]
    return czesci


# --- Skrzynka zasilania --------------------------------------------------

@dataclass(frozen=True)
class Skrzynka:
    """Puszka przy przerwie P1-P2 w poziomym odcinku drutu. Przód ma w płaszczyźnie `przod`."""
    x: float                # oś drutu
    z: float
    d: float
    r: float                # promień rowka
    szcz: float
    chwyt: float
    gniazdo: object         # Gniazdo albo None
    kabel: float            # średnica przewodu, gdy gniazdo jest gdzie indziej

    @property
    def przod(self):
        return self.x + self.d / 2

    @property
    def tyl(self):
        return self.przod - max(self.d / 2 + self.r + 7, 10.0) - TYL_SKRZYNKI

    @property
    def pol_nakretki(self):
        """Tyle wolnego miejsca od osi potrzebuje nakrętka gniazda, żeby dało się ją obrócić."""
        return self.gniazdo.klucz_nakretki / sqrt(3) + 0.6 if self.gniazdo and self.gniazdo.na_nakretke else 0.0

    @property
    def pol_z(self):
        nakretka = self.pol_nakretki + 6.4 if self.pol_nakretki else 0.0
        return max((self.gniazdo.obrys if self.gniazdo else self.kabel + 6) / 2 + 1.5, self.r + 7.0, nakretka)

    @property
    def pol_wneki(self):
        styk = self.pol_nakretki or (self.gniazdo.promien_otworow - 1.0 if self.gniazdo else self.kabel / 2)
        return max(self.szcz / 2 + 4, styk, 5.0)

    @property
    def pol_y(self):
        return max(self.pol_wneki + self.chwyt, (self.gniazdo.obrys / 2 + 1.5) if self.gniazdo else 0)

    def katy(self):
        """(y, z) wkrętów pokrywy, poza rowkiem na drut."""
        return [(a * (self.pol_y - 3.2), self.z + b * (self.pol_z - 3.2)) for a in (1, -1) for b in (1, -1)]

    def dodaj(self):
        return [blok((self.tyl, self.przod), (-self.pol_y, self.pol_y), (self.z - self.pol_z, self.z + self.pol_z))]

    def odejmij(self):
        scianka_boczna = min(self.pol_z - 2.0, max(self.r + 3.0, self.pol_z - 6.4, self.pol_nakretki))
        wneka = blok((self.tyl + TYL_SKRZYNKI, self.przod + 1), (-self.pol_wneki, self.pol_wneki), (self.z - scianka_boczna, self.z + scianka_boczna))
        rowki = rowek((((self.x, -self.pol_y - 1, self.z), (self.x, self.pol_y + 1, self.z)),), self.r, self.przod + 1)
        wkrety = [wzdluz_x(PILOT_2 / 2, self.przod - 8.5, self.przod + 1, y, z) for y, z in self.katy()]
        if self.gniazdo:
            return [wneka, *rowki, *wkrety, *otwory_gniazda(self.gniazdo, self.tyl, 0, self.z, TYL_SKRZYNKI)]
        return [wneka, *rowki, *wkrety, wzdluz_x(self.kabel / 2 + 0.2, self.tyl - 1, self.tyl + TYL_SKRZYNKI + 1, 0, self.z)]

    def pokrywa(self):
        plytka = blok((self.przod, self.przod + POKRYWA), (-self.pol_y, self.pol_y), (self.z - self.pol_z, self.z + self.pol_z))
        return zloz([plytka], [wzdluz_x(PRZELOT_2 / 2, self.przod - 1, self.przod + 9, y, z) for y, z in self.katy()])

    def wkrety(self):
        return [wkret(self.przod + POKRYWA, y, z) for y, z in self.katy()]


def wkret(x, y, z, dlugosc=10.0, kierunek=-1):
    """Wkręt 2 × 10 z łbem od strony przeciwnej do kierunku wkręcania."""
    trzpien = wzdluz_x(0.85, *sorted((x, x + kierunek * dlugosc)), y, z)
    return trzpien.fuse(wzdluz_x(1.9, *sorted((x, x - kierunek * 1.4)), y, z))


# --- Uchwyty wspólne -----------------------------------------------------

def scal(dodaj, odejmij):
    """Jak `zloz`, ale z komunikatem, który mówi, co zmienić."""
    try:
        return zloz(dodaj, odejmij)
    except RuntimeError:
        raise ValueError("Uchwyt rozpada się na części. Zmniejsz nośnik, gniazdo albo średnicę drutu.") from None


def wspornik_gniazda(n, g, x, z):
    """Płytka na końcu nośnika. Gniazdo patrzy do tyłu, a kabel biegnie wzdłuż nośnika."""
    pol = g.obrys / 2 + 2.0
    dodaj = [*n.tuleja(x, x + 12), blok((x, x + TYL_SKRZYNKI), (-pol, pol), (z - pol, z + pol)),
             blok((x, x + TYL_SKRZYNKI), (-min(pol, n.polowa), min(pol, n.polowa)), sorted((z, n.z)))]
    nowe, dziury = n.blokada(x + 7)
    return scal(dodaj + nowe, [*n.otwor(x, x + 12), *otwory_gniazda(g, x, 0, z, TYL_SKRZYNKI), *dziury])


def tulejki(n, x1, x2, limit=200.0):
    """Drukowane dystanse na szpilki między dwoma uchwytami. Długi odstęp dzieli się na równe kawałki."""
    ile = ceil((x2 - x1) / limit)
    krok = (x2 - x1) / ile
    return [t for i in range(ile) for t in _para_tulejek(n, x1 + i * krok, x1 + (i + 1) * krok)]


def _para_tulejek(n, x1, x2):
    return [wzdluz_x(n.szer / 2 + 2.5, x1, x2, y, z).cut(wzdluz_x((n.szer + n.luz + 0.1) / 2, x1 - 1, x2 + 1, y, z)) for y, z in n.osie]


def nakretki(n, x, strona):
    """Nakrętka z podkładką po stronie +1 albo -1 od płaszczyzny x."""
    na_plasko, wysokosc = NAKRETKI[n.sruba]
    lista = []
    for y, z in n.osie:
        a, b = sorted((x, x + strona * 1.0))
        c, d = sorted((x + strona * 1.0, x + strona * (1.0 + wysokosc)))
        lista.append(wzdluz_x(na_plasko * 0.62, a, b, y, z).cut(wzdluz_x(n.szer / 2 + 0.2, a - 1, b + 1, y, z)))
        lista.append(szesciokat(na_plasko, c, d, y, z).cut(wzdluz_x(n.szer / 2, c - 1, d + 1, y, z)))
    return lista


@dataclass(frozen=True)
class Obejma:
    """Zacisk na pionowy maszt obok nośnika: korpus, nakładka i cztery śruby."""
    n: Nosnik
    x: float
    fi: float
    sruba: int = 5

    @property
    def r(self):
        return self.fi / 2

    @property
    def y(self):
        return self.n.polowa + 1 + self.r

    @property
    def pol_x(self):
        return self.r + self.sruba + 7

    @property
    def pol_z(self):
        return self.n.wys / 2 + self.sruba + 9

    def miejsca(self):
        return [(self.x + a * (self.r + self.sruba / 2 + 2.5), self.n.z + b * (self.pol_z - self.sruba / 2 - 3)) for a in (1, -1) for b in (1, -1)]

    def _wspolne(self):
        maszt = walec(self.r + 0.2, (self.x, self.y, self.n.z - 100), (self.x, self.y, self.n.z + 100))
        return [maszt] + [walec(self.sruba / 2 + 0.25, (x, -200, z), (x, 200, z)) for x, z in self.miejsca()]

    def korpus(self):
        granice = (self.x - self.pol_x, self.x + self.pol_x)
        bryla = blok(granice, (-self.n.polowa - 1, self.y - 0.75), (self.n.z - self.pol_z, self.n.z + self.pol_z))
        _, dziury = self.n.blokada(self.x)
        return scal([bryla], [*self._wspolne(), *self.n.otwor(*granice), *dziury,
                              *[walec(3.2, (self.x, 0, self.n.dol - 6.5), (self.x, 0, self.n.dol - 60)) for _ in dziury]])

    def nakladka(self):
        bryla = blok((self.x - self.pol_x, self.x + self.pol_x), (self.y + 0.75, self.y + self.r + 6), (self.n.z - self.pol_z, self.n.z + self.pol_z))
        return scal([bryla], self._wspolne())

    @property
    def dlugosc_sruby(self):
        calosc = self.y + self.r + 6 + self.n.polowa + 1 + 1.3 * self.sruba + 2
        return next((x for x in (25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100, 120, 140, 160) if x >= calosc), round(calosc))

    def sruby(self):
        na_plasko, wysokosc = NAKRETKI[self.sruba]
        y1, y2 = -self.n.polowa - 1, self.y + self.r + 6
        lista = []
        for x, z in self.miejsca():
            lista.append(walec(self.sruba / 2, (x, y2 - self.dlugosc_sruby, z), (x, y2, z)).fuse(
                [walec(na_plasko * 0.52, (x, y2, z), (x, y2 + 0.65 * self.sruba, z)), walec(na_plasko * 0.55, (x, y1 - wysokosc, z), (x, y1, z))]))
        return lista

    def maszt(self, dlugosc=160.0):
        return walec(self.r, (self.x, self.y, self.n.z - dlugosc / 2), (self.x, self.y, self.n.z + dlugosc / 2))
