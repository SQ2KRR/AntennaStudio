"""Klocki, z których powstaje każda konstrukcja: nośnik, uchwyty, skrzynka zasilania, gniazda i obejma masztu.

Każdy uchwyt drukuje się tylną ścianą (-X) na stole. Kieszenie i rowki otwierają się do przodu, więc nie potrzebują podpór.
"""
from qfh_studio.jezyk import T

from dataclasses import dataclass
from math import ceil, sqrt

import FreeCAD as App
import Part

from ..montaz.bryly import zloz
from ..siatka import czysta
from . import krawedzie, nosnik
from .nosnik import NAKRETKI, TYL_SKRZYNKI

V = App.Vector
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)

# Wkręt 2 × 10 w otworze 1,8 mm trzyma w wydruku najlepiej; M3 × 10 sam nacina otwór 2,6 mm.
PILOT_2, PRZELOT_2, PILOT_3, PRZELOT_3 = 1.8, 2.3, 2.6, 3.4
POKRYWA = 2.5
KLUCZ_NASADOWY = 8.6         # mm, zewnętrzna średnica nasadki 5,5 mm na nakrętkę M3
DLUGOSCI_SRUB = (10, 12, 16, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100, 120, 140, 160)
NAJDLUZSZA_SRUBA = 80        # mm; dłuższą zastępuje kawałek pręta gwintowanego


@dataclass(frozen=True)
class Czesc:
    """Jedna pozycja złożenia. Tylko `druk` trafia do STL."""
    nazwa: str
    ksztalt: object
    rodzaj: str             # druk, metal, nosnik, zlacze, kabel, blacha, sruba
    opis: str = ""          # materiał i wymiar do wykazu
    material: str = ""      # jawna klasyfikacja materiału w audycie złożenia
    os: tuple = ()          # (łamane, średnica) cienkiego drutu; z daleka rysujemy go jako linię, bo sama bryła znika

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


def klin(x, gora, dol, pol_gora, pol_dol):
    """Trapez wyciągnięty wzdłuż X: szeroki u góry, węższy u dołu. Podpiera szeroką część bez podpór w druku."""
    rogi = [V(x[0], y, z) for y, z in ((-pol_gora, gora), (pol_gora, gora), (pol_dol, dol), (-pol_dol, dol))]
    return Part.Face(Part.makePolygon(rogi + rogi[:1])).extrude(X * (x[1] - x[0]))


def slup(punkty, z1, z2):
    """Wielokąt z punktów (x, y) wyciągnięty w górę."""
    rogi = [V(x, y, z1) for x, y in punkty]
    return Part.Face(Part.makePolygon(rogi + rogi[:1])).extrude(Z * (z2 - z1))


def grzbiet(pol, wys, z1, z2, kat, punkt):
    """Trapezowe wzmocnienie na płaskiej ścianie. `kat` to kierunek, w którym wystaje, a `punkt` to jego środek na ścianie."""
    wys = min(wys, 0.7 * pol)
    bryla = slup([(-0.5, -pol), (0, -pol), (wys, -pol + wys), (wys, pol - wys), (0, pol), (-0.5, pol)], z1, z2)
    bryla.rotate(V(), Z, kat)
    bryla.translate(V(*punkt, 0))
    return bryla


def pletwy(r1, r2, grubosc, z1, z2, katy, skos=0.0):
    """Pionowe żebra wokół osi Z. `skos` ścina ich zewnętrzny róg przy z2, żeby nie wisiał w druku."""
    lista = []
    for kat in katy:
        rogi = [V(x, -grubosc / 2, z) for x, z in ((r1, z1), (r2, z1), (r2, z2 - (skos if z2 > z1 else -skos)), (r1, z2))]
        zebro = Part.Face(Part.makePolygon(rogi + rogi[:1])).extrude(Y * grubosc)
        zebro.rotate(V(), Z, kat)
        lista.append(zebro)
    return lista


def sruba_przelotowa(m, od, do):
    """(nazwa, bryła) śruby z łbem przy `od` i nakrętką przy `do`; bardzo długą robi się z pręta gwintowanego."""
    na_plasko, wysokosc = NAKRETKI[m]
    od, do = V(*od), V(*do)
    chwyt = (do - od).Length
    u = (do - od) * (1 / chwyt)
    nakretka = Part.makeCylinder(0.55 * na_plasko, wysokosc, do, u)
    if chwyt > NAJDLUZSZA_SRUBA:
        zapas = wysokosc + 2
        trzpien = Part.makeCylinder(m / 2, chwyt + 2 * zapas, od - u * zapas, u)
        return f"Szpilka M{m} × {chwyt + 2 * zapas:.0f} z nakrętkami", trzpien.fuse([nakretka, Part.makeCylinder(0.55 * na_plasko, wysokosc, od - u * wysokosc, u)])
    dlugosc = next(x for x in DLUGOSCI_SRUB if x >= chwyt + wysokosc + 0.5)
    trzpien = Part.makeCylinder(m / 2, dlugosc, od, u)
    return f"Śruba M{m} × {dlugosc} z nakrętką", trzpien.fuse([nakretka, Part.makeCylinder(0.9 * m, 0.7 * m, od - u * (0.7 * m), u)])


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
        # Zamknięta pętla zgina się także tam, gdzie się zaczyna.
        zgiecia = punkty[1:] if (punkty[0] - punkty[-1]).Length < 1e-6 else punkty[1:-1]
        narzedzia += [Part.makeCylinder(1.1 * r, przod - q.x + 1.02 * r, V(q.x - 1.02 * r, q.y, q.z), X) for q in zgiecia]
    return narzedzia


# --- Nośnik --------------------------------------------------------------

class Nosnik(nosnik.Nosnik):
    """Wymiary z `nosnik.py` zamienione w bryły."""

    def ksztalty(self, x1, x2, powieksz=0.0):
        """Przekrój wyciągnięty wzdłuż X, powiększony z każdej strony."""
        if self.okragly:
            return [wzdluz_x(self.szer / 2 + powieksz, x1, x2, y, z) for y, z in self.osie]
        return [srodkowy((x1, x2), y, z, self.szer + 2 * powieksz, self.wys + 2 * powieksz) for y, z in self.osie]

    def tuleja(self, x1, x2):
        """Obejmujący materiał uchwytu."""
        if self.w_pionie:
            return [srodkowy((x1, x2), 0, self.z, 2 * self.polowa, self.wys + 2 * self.scianka_uchwytu)]
        return self.ksztalty(x1, x2, self.scianka_uchwytu)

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
        if self.rodzaj == "rurka_izol":
            return [ksztalty[0].cut(wzdluz_x(self.szer / 2 - self.scianka, x1 - 1, x2 + 1, 0, self.z))]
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

class Skrzynka(nosnik.Skrzynka):
    """Puszka z `nosnik.py` zamieniona w bryły."""

    @property
    def pol_wneki(self):
        styk = self.pol_nakretki or (self.gniazdo.promien_otworow - 1.0 if self.gniazdo else self.kabel / 2)
        return max(self.szcz / 2 + 4, styk, 5.0)

    @property
    def pol_y(self):
        # Śruby na wylot wychodzą z tyłu, więc muszą ominąć kołnierz gniazda.
        obok_gniazda = 7.5 if self.na_wylot else 1.5
        return max(self.pol_wneki + self.chwyt + self.pogrubienie, (self.gniazdo.obrys / 2 + obok_gniazda) if self.gniazdo else 0)

    @property
    def na_wylot(self):
        return self.moc.sruby and self.pokrycie != "zatrzask"

    @property
    def grubosc_pokrywy(self):
        return POKRYWA if self.pokrycie == "zatrzask" else min(self.moc.grubosc(POKRYWA), POKRYWA + 1.0)

    def katy(self):
        """(y, z) wkrętów pokrywy, poza rowkiem na drut."""
        brzeg = 3.8 if self.na_wylot else 3.2
        return [(a * (self.pol_y - brzeg), self.z + b * (self.pol_z - brzeg)) for a in (1, -1) for b in (1, -1)]

    def dodaj(self):
        return [blok((self.tyl, self.przod), (-self.pol_y, self.pol_y), (self.z - self.pol_z, self.z + self.pol_z))]

    def _zatrzaski(self):
        """Boczne języki ponad przewodnikiem. Kieszeń nie przebija ściany."""
        z = self.z + self.pol_z - 4.0
        for znak in (-1, 1):
            y = znak * self.pol_y
            yield (znak, y, z)

    def odejmij(self):
        bez = self.pol_z - self.pogrubienie
        scianka_boczna = min(bez - 2.0, max(self.r + 3.0, bez - 6.4, self.pol_nakretki))
        wneka = blok((self.tyl + TYL_SKRZYNKI, self.przod + 1), (-self.pol_wneki, self.pol_wneki), (self.z - scianka_boczna, self.z + scianka_boczna))
        rowki = rowek((((self.x, -self.pol_y - 1, self.z), (self.x, self.pol_y + 1, self.z)),), self.r, self.przod + 1)
        if self.pokrycie == "zatrzask":
            wkrety = [blok((self.przod - 7.3, self.przod - 4.7), (y - znak*0.9, y + znak*0.2), (z-2.7,z+2.7)) for znak,y,z in self._zatrzaski()]
            # Języki idą po zewnętrznej stronie ścian, a w jednoczęściowym uchwycie pętli jest tam plastik.
            wkrety += [blok((self.przod - 7.5, self.przod + 1), (y, y + znak*2.3), (z-3, z+3)) for znak,y,z in self._zatrzaski()]
        elif self.na_wylot:
            wkrety = [wzdluz_x(PRZELOT_3 / 2, self.tyl - 1, self.przod + 1, y, z) for y, z in self.katy()]
            # Do nakrętki z tyłu musi wejść klucz nasadowy, nawet gdy obok wyrasta uchwyt. Węższy otwór byłby styczny do boku i zostawiał ściankę o grubości zero.
            wkrety += [wzdluz_x(KLUCZ_NASADOWY / 2, self.tyl - 40, self.tyl, y, z) for y, z in self.katy()]
        else:
            wkrety = [wzdluz_x(PILOT_2 / 2, self.przod - 8.5, self.przod + 1, y, z) for y, z in self.katy()]
        if self.gniazdo:
            return [wneka, *rowki, *wkrety, *otwory_gniazda(self.gniazdo, self.tyl, 0, self.z, TYL_SKRZYNKI)]
        return [wneka, *rowki, *wkrety, wzdluz_x(self.kabel / 2 + 0.2, self.tyl - 1, self.tyl + TYL_SKRZYNKI + 1, 0, self.z)]

    @property
    def odstep_pokrywy(self):
        return 1.0 if self.pokrycie == "tpu" else 0.0

    def uszczelka(self):
        if self.pokrycie != "tpu":
            return None
        a, c = self.przod, self.przod + self.odstep_pokrywy
        # Płaska uszczelka na obwodzie; przejścia śrub pozostają wolne.
        brzeg = krawedzie.zlagodz(blok((a,c), (-self.pol_y,self.pol_y),(self.z-self.pol_z,self.z+self.pol_z)), promien=2.0, faza=0)
        otwor = blok((a-1,c+1),(-self.pol_y+2.2,self.pol_y-2.2),(self.z-self.pol_z+2.2,self.z+self.pol_z-2.2))
        return brzeg.cut([otwor, *[wzdluz_x(self._przelot, a-1,c+1,y,z) for y,z in self.katy()]]).removeSplitter()

    @property
    def _przelot(self):
        return (PRZELOT_3 if self.na_wylot else PRZELOT_2) / 2

    def pokrywa(self):
        a = self.przod + self.odstep_pokrywy
        plytka = blok((a, a + self.grubosc_pokrywy), (-self.pol_y, self.pol_y), (self.z - self.pol_z, self.z + self.pol_z))
        if self.pokrycie == "zatrzask":
            jezyki = []
            for znak,y,z in self._zatrzaski():
                jezyk = blok((a-7,a+POKRYWA), (y+znak*0.25,y+znak*1.85),(z-2.5,z+2.5))
                most = blok((a+0.1,a+POKRYWA), (y-znak*0.5,y+znak*1.85),(z-2.5,z+2.5))
                zaczep = blok((a-7,a-5), (y-znak*0.65,y+znak*0.45),(z-2,z+2))
                jezyki += [jezyk,most,zaczep]
            return zloz([plytka,*jezyki],[])
        return scal([plytka], [wzdluz_x(self._przelot, a - 1, a + 9, y, z) for y, z in self.katy()])

    def wkrety(self):
        """[(nazwa, bryła)]"""
        if self.pokrycie == "zatrzask":
            return []
        x = self.przod + self.odstep_pokrywy + self.grubosc_pokrywy
        if self.na_wylot:
            return [sruba_przelotowa(3, (x, y, z), (self.tyl, y, z)) for y, z in self.katy()]
        return [("Wkręt 2 × 10", wkret(x, y, z)) for y, z in self.katy()]


def wkret(x, y, z, dlugosc=10.0, kierunek=-1):
    """Wkręt 2 × 10 z łbem od strony przeciwnej do kierunku wkręcania."""
    trzpien = wzdluz_x(0.85, *sorted((x, x + kierunek * dlugosc)), y, z)
    return trzpien.fuse(wzdluz_x(1.9, *sorted((x, x - kierunek * 1.4)), y, z))


# --- Uchwyty wspólne -----------------------------------------------------

def poprawna(ksztalt):
    """Sprawdzana w środku układu: osiem metrów dalej samo zaokrąglanie liczb zgłasza błędy, których w bryle nie ma."""
    k = ksztalt.copy()
    k.translate(-k.BoundBox.Center)
    return k.isValid()


def najgladsza(sposoby):
    """Pierwsza bryła z czystą siatką. Sposoby idą od najładniejszego, a ostatni to zwykłe ostre krawędzie. None, gdy żaden nie dał bryły."""
    wynik = None
    for sposob in sposoby:
        try:
            wynik = sposob()
        except RuntimeError:
            continue
        if czysta(wynik):
            break
    return wynik


def _obrobione(dodaj, os, **jak):
    """Kawałki o stałym zarysie skleja przed obróbką, żeby faza biegła dookoła całości, a nie każdego z osobna."""
    proste = [k for k in dodaj if krawedzie.warstwowa(k, os)]
    if not proste:
        return dodaj
    razem = proste[0].fuse(proste[1:]).removeSplitter() if len(proste) > 1 else proste[0]
    return [krawedzie.zlagodz(k, os, **jak) for k in razem.Solids] + [k for k in dodaj if not any(k is x for x in proste)]


def scal(dodaj, odejmij=(), os=X):
    """Jak `zloz`, ale z obrobionymi krawędziami i z komunikatem, który mówi, co zmienić.

    `os` to kierunek, w którym rosną warstwy. None zostawia krawędzie bez zmian: tak składa się część z kawałków już obrobionych.
    """
    obrobki = ({}, {"ostroznie": True}, {"ostroznie": True, "faza": 0.0}) if os else ()
    wynik = najgladsza([*(lambda jak=jak: zloz(_obrobione(dodaj, os, **jak), odejmij) for jak in obrobki), lambda: zloz(dodaj, odejmij)])
    if wynik is None:
        raise ValueError(T("Uchwyt rozpada się na części. Zmniejsz nośnik, gniazdo albo średnicę drutu."))
    return wynik


def wspornik_gniazda(n, g, x, z):
    """Płytka na końcu nośnika. Gniazdo patrzy do tyłu, a kabel biegnie wzdłuż nośnika."""
    pol = g.obrys / 2 + n.moc.scianka(2.0)
    dodaj = [*n.tuleja(x, x + 12), blok((x, x + TYL_SKRZYNKI), (-pol, pol), (z - pol, z + pol)),
             blok((x, x + TYL_SKRZYNKI), (-min(pol, n.polowa), min(pol, n.polowa)), sorted((z, n.z)))]
    if n.moc.zebra:
        dodaj.append(klin((x, x + 12), n.gora + 1, n.z, min(pol, n.polowa + n.moc.zebro[0]), n.polowa))
    nowe, dziury = n.blokada(x + 7)
    return scal(dodaj + nowe, [*n.otwor(x, x + 12), *otwory_gniazda(g, x, 0, z, TYL_SKRZYNKI), *dziury])


def tulejki(n, x1, x2, limit=200.0):
    """Drukowane dystanse na szpilki między dwoma uchwytami. Długi odstęp dzieli się na równe kawałki."""
    ile = ceil((x2 - x1) / limit)
    krok = (x2 - x1) / ile
    return [t for i in range(ile) for t in _para_tulejek(n, x1 + i * krok, x1 + (i + 1) * krok)]


def _para_tulejek(n, x1, x2):
    return [wzdluz_x(n.promien_tulejki, x1, x2, y, z).cut(wzdluz_x((n.szer + n.luz + 0.1) / 2, x1 - 1, x2 + 1, y, z)) for y, z in n.osie]


def nakretki(n, x, strona):
    """Nakrętka z podkładką po stronie +1 albo -1 od płaszczyzny x."""
    na_plasko, wysokosc = NAKRETKI[n.sruba]
    lista = []
    for y, z in n.osie:
        a, b = sorted((x, x + strona * 1.0))
        c, d = sorted((x + strona * 1.0, x + strona * (1.0 + wysokosc)))
        lista.append(wzdluz_x(n.promien_podkladki, a, b, y, z).cut(wzdluz_x(n.szer / 2 + 0.2, a - 1, b + 1, y, z)))
        lista.append(szesciokat(na_plasko, c, d, y, z).cut(wzdluz_x(n.szer / 2, c - 1, d + 1, y, z)))
    return lista


@dataclass(frozen=True)
class Obejma:
    """Zacisk na pionowy maszt obok nośnika: korpus, a na maszcie nakładka na cztery śruby albo dwa stalowe cybanty."""
    n: Nosnik
    x: float
    fi: float
    stalowe: bool = True

    @property
    def moc(self):
        return self.n.moc

    @property
    def cybanty(self):
        """Z poliamidu się ich nie robi, więc wtedy zostaje nakładka."""
        return self.moc.sruby and self.stalowe

    @property
    def sruba(self):
        return min(self.moc.sruba(5 if self.fi > 14 else 4), 6)

    @property
    def r(self):
        return self.fi / 2

    @property
    def y(self):
        return self.n.polowa + 1 + self.r

    @property
    def pol_x(self):
        return self.r + self.sruba + 7 + self.moc.scianka(0.0)

    @property
    def pol_z(self):
        """Dłuższy chwyt na maszcie, bo to on przeciwstawia się przechylaniu anteny."""
        return self.moc.dlugosc(self.n.wys / 2 + self.sruba + 9)

    @property
    def _obok_masztu(self):
        return self.sruba / 2 + (2.0 if self.cybanty else 2.5)

    @property
    def grzbiet(self):
        """y zewnętrznej strony nakładki przy śrubach."""
        return self.y + self.r + self.moc.grubosc(6.0)

    def miejsca(self):
        return [(self.x + a * (self.r + self._obok_masztu), self.n.z + b * (self.pol_z - self.sruba / 2 - 3)) for a in (1, -1) for b in (1, -1)]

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
        z1, z2 = self.n.z - self.pol_z, self.n.z + self.pol_z
        dodaj = [blok((self.x - self.pol_x, self.x + self.pol_x), (self.y + 0.75, self.grzbiet), (z1, z2))]
        if self.moc.zebra:
            # Łuk grubszy w środku: nakładka zgina się między śrubami, więc tam potrzebuje plastiku.
            pol = self.r + self._obok_masztu - self.sruba - 1.0
            dodaj.append(grzbiet(pol, self.moc.zebro[0], z1, z2, 90, (self.x, self.grzbiet)))
        return scal(dodaj, self._wspolne(), Z)

    def sruby(self):
        """[(nazwa, bryła)]"""
        spod = -self.n.polowa - 1
        if self.cybanty:
            return [self._cybant(z, spod) for z in sorted({z for _, z in self.miejsca()})]
        return [sruba_przelotowa(self.sruba, (x, self.grzbiet, z), (x, spod, z)) for x, z in self.miejsca()]

    def _cybant(self, z, spod):
        m, rozstaw = self.sruba, self.r + self._obok_masztu
        na_plasko, wysokosc = NAKRETKI[m]
        # Szczyt łuku dotyka masztu, a ramiona biegną obok niego.
        y = self.y + self.r + m / 2 - rozstaw
        czesci = [Part.makeTorus(rozstaw, m / 2, V(self.x, y, z), Z, 0, 360, 180)]
        for zn in (1, -1):
            x = self.x + zn * rozstaw
            czesci += [walec(m / 2, (x, spod - wysokosc - 4, z), (x, y, z)), walec(na_plasko * 0.55, (x, spod - wysokosc, z), (x, spod, z))]
        return f"Cybant M{m} na rurę Ø {self.fi:g}", czesci[0].fuse(czesci[1:])

    def maszt(self, dlugosc=160.0):
        return walec(self.r, (self.x, self.y, self.n.z - dlugosc / 2), (self.x, self.y, self.n.z + dlugosc / 2))
