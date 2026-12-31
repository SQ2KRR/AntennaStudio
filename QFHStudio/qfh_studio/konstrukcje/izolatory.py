"""Izolatory do anten na linkach i łuk, na którym leży drut. Antena ciągnie w -Y, linka w +Y, grubość biegnie wzdłuż X.

O nośności decyduje docisk cienkiego drutu do plastiku, a maleje on z promieniem łuku. Dlatego drut nigdzie nie opiera się o krawędź otworu.
"""
from dataclasses import dataclass, replace
from functools import lru_cache
from math import cos, degrees, pi, radians, sin, sqrt, tan

import Part

from . import bryly as b, krawedzie, wytrzymalosc as w

LUZ = 0.6                   # mm na stronę
LUZ_PRZEWLEKANIA = 2.5      # mm wolnego miejsca po nieobciążonej stronie łuku; w ciasny nie da się wepchnąć drutu
ROZWARCIE = 27.0            # stopnie, o tyle odchylają się boki wylotów i rowków
ODCINKOW = 10               # na tyle części dzieli się łuk w podglądzie


@dataclass(frozen=True)
class Luk:
    """Drut zawrócony na plastiku. Szczyt łuku leży w zerze, a oba ramiona wychodzą w stronę -Y.

    `polkat` to połowa kąta między ramionami: 0 dla zwykłej pętli, ok. 30° w narożu trójkąta.
    """
    promien: float          # do osi drutu
    d: float
    margines: float         # plastik poza kanałem
    polkat: float = 0.0

    @property
    def r(self):
        return self.d / 2 + LUZ

    @property
    def srodek(self):
        return -self.promien

    @property
    def glowa(self):
        """Promień walca, w którym mieści się cały łuk."""
        return self.promien + self.r + LUZ_PRZEWLEKANIA + self.margines

    @property
    def pol_x(self):
        return self.r + self.margines

    def punkty(self):
        """(y, z) osi drutu od ramienia +Z do ramienia -Z."""
        kres = pi / 2 - self.polkat
        katy = [kres * (1 - 2 * n / ODCINKOW) for n in range(ODCINKOW + 1)]
        return [(self.srodek + self.promien * cos(k), self.promien * sin(k)) for k in katy]

    def kanal(self):
        """Narzędzia: łuk i dwa proste wyloty."""
        kres, r = pi / 2 - self.polkat, self.r
        pocz = b.V(0, self.srodek + self.promien * cos(kres), -self.promien * sin(kres))
        # Przekrój jest wydłużony na zewnątrz łuku, więc strona, na której leży drut, zostaje bez zmian.
        na_zewnatrz = (pocz - b.V(0, self.srodek, 0)).normalize()
        dalej, bok = pocz + na_zewnatrz * LUZ_PRZEWLEKANIA, b.X * r
        obrys = [Part.makeLine(pocz + bok, dalej + bok), Part.Arc(dalej + bok, dalej + na_zewnatrz * r, dalej - bok).toShape(),
                 Part.makeLine(dalej - bok, pocz - bok), Part.Arc(pocz - bok, pocz - na_zewnatrz * r, pocz + bok).toShape()]
        luk = Part.Face(Part.Wire(obrys)).revolve(b.V(0, self.srodek, 0), b.X, 2 * degrees(kres))
        return [luk, *(b.walec(r, (0, pocz.y, zn * self.promien * sin(kres)),
                               (0, pocz.y - 90 * cos(self.polkat), zn * (self.promien * sin(kres) + 90 * sin(self.polkat)))) for zn in (1, -1))]

    def lejki(self, wyjscie):
        """Rozwarte wyloty: ostra krawędź otworu przecina drut przy każdym poruszeniu na wietrze. `wyjscie` to długość prostego ramienia w plastiku."""
        kres = pi / 2 - self.polkat
        od, do, lista = wyjscie - 0.8 * self.margines, wyjscie + 12.0, []
        for zn in (1, -1):
            u = b.V(0, -cos(self.polkat), zn * sin(self.polkat))
            start = b.V(0, self.srodek + self.promien * cos(kres), zn * self.promien * sin(kres)) + u * od
            lista.append(Part.makeCone(self.r, self.r + (do - od) * tan(radians(ROZWARCIE)), do - od, start, u))
        return lista

    def wyjscie(self, glowa):
        """Długość ramienia w okrągłej głowie, współśrodkowej z łukiem."""
        return sqrt(glowa ** 2 - self.promien ** 2)

    def petla(self, wylot):
        """Koniec drutu wraca i jest skręcony ze sobą. `wylot` to y, na którym pętla opuściła już plastik."""
        skret = self.skret(wylot)
        punkty = [(0, skret, 0), (0, wylot, self.promien), *((0, y, z) for y, z in self.punkty()), (0, wylot, -self.promien), (0, skret, 0)]
        return b.drut([punkty], self.d)

    def skret(self, wylot):
        return wylot - 1.6 * self.promien

    @property
    def nosnosc(self):
        """N przy stałym obciążeniu. W pętli siłę dzielą oba ramiona."""
        return w.nosnosc(self.promien, self.d, 1 if self.polkat else 2)


@lru_cache(maxsize=16)
def _zbudowany(izolator):
    """Trzy naroża Delta Loop to ten sam izolator, a po zmianie drutu albo puszki zostaje bez zmian."""
    return izolator.zbuduj()


@dataclass(frozen=True)
class Izolator:
    """Szczyt łuku drutu leży w zerze, więc izolator stawia się wprost w punkcie anteny."""
    ksztalt: str
    srednica: float
    polkat: float = 0.0
    stopien: int = 0

    @property
    def margines(self):
        return (4.5, 6.0, 8.0)[self.stopien]

    @property
    def promien(self):
        return ((7.0, 9.0, 11.0) if self.ksztalt == w.PLYTKA else (10.0, 14.0, 18.0))[self.stopien]

    @property
    def drut(self):
        return Luk(self.promien, self.srednica, self.margines, self.polkat)

    @property
    def linka(self):
        return Luk(self.promien, w.LINKI[self.stopien], self.margines)

    @property
    def szczyt_linki(self):
        """y szczytu łuku linki. W jajku linka zachodzi za drut, więc plastik między nimi jest ściskany."""
        miedzy = {w.JAJKO: -2.25 * self.promien, w.ZEBROWANY: 5 * self.krok_zeber + 2 * (self.margines + LUZ_PRZEWLEKANIA), w.PLYTKA: 24.0 + 8 * self.stopien}
        return miedzy[self.ksztalt]

    @property
    def krok_zeber(self):
        return (8.0, 9.0, 10.0)[self.stopien]

    @property
    def koniec(self):
        """Najdalszy punkt bryły po stronie linki."""
        if self.ksztalt == w.JAJKO:
            return self.drut.r + LUZ_PRZEWLEKANIA + self.margines
        return self.szczyt_linki + self.linka.promien + self._glowy[1]

    @property
    def poczatek(self):
        """Najdalszy punkt bryły po stronie anteny."""
        if self.ksztalt == w.JAJKO:
            return self.szczyt_linki - self.linka.r - LUZ_PRZEWLEKANIA - self.margines
        return self.drut.srodek - self._glowy[0]

    # --- Bryły ---

    def bryla(self):
        return _zbudowany(replace(self, polkat=round(self.polkat, 6))).copy()

    def zbuduj(self):
        korpus = {w.JAJKO: self._jajko, w.ZEBROWANY: self._zebrowany, w.PLYTKA: self._plytka}[self.ksztalt]()
        return b.scal([korpus], [*self.drut.kanal(), *(self._na_strone_linki(k) for k in self.linka.kanal()), *self._wyloty()], None)

    def _na_strone_linki(self, ksztalt):
        """Linka ciągnie w przeciwną stronę niż drut, a w jajku leży też w prostopadłej płaszczyźnie."""
        if self.ksztalt == w.JAJKO:
            ksztalt.rotate(b.V(), b.Y, 90)
        ksztalt.rotate(b.V(), b.X, 180)
        ksztalt.translate(b.Y * self.szczyt_linki)
        return ksztalt

    def _obrys_jajka(self):
        """(y1, y2, promień w pasie, promień na końcach, faza)"""
        r_max = self.promien + 0.6 * max(self.drut.r, self.linka.r) + 0.7 * self.margines
        return self.poczatek, self.koniec, r_max, 0.66 * r_max, 0.16 * r_max

    def _jajko(self):
        y1, y2, r_max, r_kon, faza = self._obrys_jajka()
        # Oba końce mają szeroką fazę: na jednym jajko stoi w druku, a drugi wygląda tak samo.
        luk = Part.Arc(b.V(r_kon, y1 + faza, 0), b.V(r_max, (y1 + y2) / 2, 0), b.V(r_kon, y2 - faza, 0)).toShape()
        rogi = [b.V(r_kon, y2 - faza, 0), b.V(r_kon - faza, y2, 0), b.V(0, y2, 0), b.V(0, y1, 0), b.V(r_kon - faza, y1, 0), b.V(r_kon, y1 + faza, 0)]
        return Part.Face(Part.Wire([luk, *Part.makePolygon(rogi).Edges])).revolve(b.V(), b.Y, 360)

    def _wyloty(self):
        """W jajku ramiona biegną po powierzchni, więc zamiast lejków są tam otwarte rowki o rozchylonych bokach."""
        if self.ksztalt != w.JAJKO:
            r1, r2 = self._glowy
            return [*self.drut.lejki(self.drut.wyjscie(r1)), *(self._na_strone_linki(k) for k in self.linka.lejki(self.linka.wyjscie(r2)))]
        rowki = [self._na_strone_linki(self._rowek(self.linka, zn)) for zn in (1, -1)]
        if self.polkat:
            return rowki + self.drut.lejki(self._droga_w_jajku())
        return rowki + [self._rowek(self.drut, zn) for zn in (1, -1)]

    @staticmethod
    def _rowek(luk, zn):
        """Rowek wzdłuż ramienia, na końcu okrągły. Boki są styczne do kanału, więc przejście jest gładkie."""
        s, c, dalej = sin(radians(ROZWARCIE)), cos(radians(ROZWARCIE)), 60.0
        z1, x1 = luk.promien - luk.r * s, luk.r * c
        z2, x2 = z1 + dalej * c, x1 + dalej * s
        rogi = [b.V(x, luk.srodek, zn * z) for x, z in ((x1, z1), (x2, z2), (-x2, z2), (-x1, z1))]
        rowek = Part.Face(Part.makePolygon(rogi + rogi[:1])).extrude(b.Y * -90)
        return rowek.fuse(Part.makeCone(x1, x2, z2 - z1, b.V(0, luk.srodek, zn * z1), b.Z * zn))

    def _droga_w_jajku(self):
        """Ile mm rozchylone ramię biegnie w plastiku, zanim przebije bok jajka."""
        y1, y2, r_max, r_kon, faza = self._obrys_jajka()
        pol, wysokosc = (y2 - y1) / 2 - faza, r_max - r_kon
        r_luku = (pol ** 2 + wysokosc ** 2) / (2 * wysokosc)
        kres, t = pi / 2 - self.polkat, 0.0
        while t < 80.0:
            y = self.drut.srodek + self.promien * cos(kres) - t * cos(self.polkat)
            z = self.promien * sin(kres) + t * sin(self.polkat)
            od_srodka = abs(y - (y1 + y2) / 2)
            if od_srodka >= pol or z >= r_max - r_luku + sqrt(r_luku ** 2 - od_srodka ** 2):
                break
            t += 0.25
        return t

    @property
    def _pol_x(self):
        return max(self.drut.pol_x, self.linka.pol_x)

    @property
    def _glowy(self):
        """Promienie głów po stronie drutu i linki. Płytka ma obie takie same, bo jej boki są proste."""
        r1, r2 = self.drut.glowa, self.linka.glowa
        return (max(r1, r2),) * 2 if self.ksztalt == w.PLYTKA else (r1, r2)

    def _kosc(self, polowa, przejscie=0.0):
        """Dwie okrągłe głowy i trzon o podanej połowie szerokości, bez ostrych krawędzi."""
        (r1, r2), pol_x, y1, y2 = self._glowy, self._pol_x, self.drut.srodek, self.szczyt_linki - self.linka.srodek
        czesci = [b.wzdluz_x(r1, -pol_x, pol_x, y1), b.wzdluz_x(r2, -pol_x, pol_x, y2), b.blok((-pol_x, pol_x), (y1, y2), (-polowa, polowa))]
        return krawedzie.zlagodz(b.scal(czesci, os=None), promien=przejscie, faza=0.25 * pol_x, luk=0.5 * pol_x)

    def _zebrowany(self):
        """Zaokrąglone talerze wydłużają drogę wody po powierzchni. Od spodu są ścięte, żeby drukować izolator na leżąco."""
        pol_x, krok, do = self._pol_x, self.krok_zeber, self.szczyt_linki
        trzon, talerz = pol_x + 1.0, pol_x + 0.75 * krok
        poczatek, koniec = do / 2 - 2.5 * krok, do / 2 + 2.5 * krok
        # Walec talerzy kończy się w głowach, tam gdzie są od niego szersze; brzeg pod kątem 45° przecina ich wierzch czysto.
        punkty = [(poczatek - 5.5, 0, 0), (poczatek - 5.5, trzon - 2.0, 0), (poczatek - 3.5, trzon, 0)]
        for n in range(5):
            y = do / 2 + (n - 2) * krok
            # Boki talerza są pochylone, a doliny okrągłe: deszcz je płucze, a wydruk nie ma karbów.
            punkty += [(y + a * krok, x, r * krok) for a, x, r in ((-0.33, trzon, 0.18), (-0.2, talerz, 0.17), (0.2, talerz, 0.17), (0.33, trzon, 0.18))]
        punkty += [(koniec + 3.5, trzon, 0), (koniec + 5.5, trzon - 2.0, 0), (koniec + 5.5, 0, 0)]
        talerze = Part.Face(krawedzie.profil(punkty)).revolve(b.V(), b.Y, 360).cut(b.blok((-90, -pol_x), (-90, do + 90), (-90, 90)))
        # Trzon kości chowa się w walcu talerzy; styczne powierzchnie zostawiłyby w bryle strzępy.
        return b.scal([self._kosc(0.55 * pol_x, 0.25 * self.drut.glowa), talerze], os=None)

    def _plytka(self):
        return self._kosc(self._glowy[0])

    # --- To, co przez izolator przechodzi ---

    def bryla_linki(self, zapas=110.0):
        # `wylot` jest liczony w układzie łuku, czyli przed odwróceniem na stronę linki.
        wylot = -(self.koniec - self.szczyt_linki + 3.0)
        skret = self.linka.skret(wylot)
        return self._na_strone_linki(Part.makeCompound([self.linka.petla(wylot), b.walec(self.linka.d / 2, (0, skret, 0), (0, skret - zapas, 0))]))

    @property
    def nosnosc(self):
        return min(self.drut.nosnosc, self.linka.nosnosc)
