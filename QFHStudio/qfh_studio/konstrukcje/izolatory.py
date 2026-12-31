"""Izolatory do anten na linkach i łuk, na którym leży drut. Antena ciągnie w -Y, linka w +Y, grubość biegnie wzdłuż X.

O nośności decyduje docisk cienkiego drutu do plastiku, a maleje on z promieniem łuku. Dlatego drut nigdzie nie opiera się o krawędź otworu.
"""
from dataclasses import dataclass
from math import cos, degrees, pi, sin

import Part

from . import bryly as b, wytrzymalosc as w

LUZ = 0.6                   # mm na stronę
LUZ_PRZEWLEKANIA = 2.5      # mm wolnego miejsca po nieobciążonej stronie łuku; w ciasny nie da się wepchnąć drutu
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
        return self.szczyt_linki + self.linka.promien + self.linka.glowa

    @property
    def poczatek(self):
        """Najdalszy punkt bryły po stronie anteny."""
        if self.ksztalt == w.JAJKO:
            return self.szczyt_linki - self.linka.r - LUZ_PRZEWLEKANIA - self.margines
        return self.drut.srodek - self.drut.glowa

    # --- Bryły ---

    def bryla(self):
        korpus = {w.JAJKO: self._jajko, w.ZEBROWANY: self._zebrowany, w.PLYTKA: self._plytka}[self.ksztalt]()
        return b.scal(korpus, [*self.drut.kanal(), *(self._na_strone_linki(k) for k in self.linka.kanal()), *self._otwarcie()])

    def _na_strone_linki(self, ksztalt):
        """Linka ciągnie w przeciwną stronę niż drut, a w jajku leży też w prostopadłej płaszczyźnie."""
        if self.ksztalt == w.JAJKO:
            ksztalt.rotate(b.V(), b.Y, 90)
        ksztalt.rotate(b.V(), b.X, 180)
        ksztalt.translate(b.Y * self.szczyt_linki)
        return ksztalt

    def _jajko(self):
        y1, y2 = self.poczatek, self.koniec
        r_max = self.promien + 0.6 * max(self.drut.r, self.linka.r) + 0.7 * self.margines
        r_kon = 0.6 * r_max
        luk = Part.Arc(b.V(0, y1, r_kon), b.V(0, (y1 + y2) / 2, r_max), b.V(0, y2, r_kon)).toShape()
        boki = [Part.makeLine(b.V(0, y1, 0), b.V(0, y1, r_kon)), luk, Part.makeLine(b.V(0, y2, r_kon), b.V(0, y2, 0)), Part.makeLine(b.V(0, y2, 0), b.V(0, y1, 0))]
        return [Part.Face(Part.Wire(boki)).revolve(b.V(), b.Y, 360)]

    def _otwarcie(self):
        """W jajku ramiona biegną po powierzchni, więc kanał musi być tam otwartym rowkiem."""
        if self.ksztalt != w.JAJKO:
            return []
        r, y = self.linka.r, self.szczyt_linki - self.linka.srodek
        rowki = [b.blok((zn * self.promien, zn * 60), (y, 90), (-r, r)) for zn in (1, -1)]
        if not self.polkat:
            r = self.drut.r
            rowki += [b.blok((-r, r), (-90, self.drut.srodek), (zn * self.promien, zn * 60)) for zn in (1, -1)]
        return rowki

    @property
    def _pol_x(self):
        return max(self.drut.pol_x, self.linka.pol_x)

    def _glowy(self):
        return [b.wzdluz_x(self.drut.glowa, -self._pol_x, self._pol_x, self.drut.srodek),
                b.wzdluz_x(self.linka.glowa, -self._pol_x, self._pol_x, self.szczyt_linki - self.linka.srodek)]

    def _zebrowany(self):
        """Zaokrąglone talerze wydłużają drogę wody po powierzchni. Od spodu bryła jest ścięta, żeby drukować ją na leżąco."""
        pol_x, krok, do = self._pol_x, self.krok_zeber, self.szczyt_linki
        talerz, obrzeze = pol_x + 0.7 * krok, 0.28 * krok
        czesci = [*self._glowy(), b.walec(pol_x + 1.0, (0, 0, 0), (0, do, 0))]
        for n in range(5):
            y = do / 2 + (n - 2) * krok
            czesci += [b.walec(talerz - obrzeze, (0, y - obrzeze, 0), (0, y + obrzeze, 0)), Part.makeTorus(talerz - obrzeze, obrzeze, b.V(0, y, 0), b.Y)]
        return [czesci[0].fuse(czesci[1:]).cut(b.blok((-60, -pol_x), (-90, do + 90), (-60, 60)))]

    def _plytka(self):
        waska = min(self.drut.glowa, self.linka.glowa)
        return [*self._glowy(), b.blok((-self._pol_x, self._pol_x), (self.drut.srodek, self.szczyt_linki - self.linka.srodek), (-waska, waska))]

    # --- To, co przez izolator przechodzi ---

    def bryla_linki(self, zapas=110.0):
        # `wylot` jest liczony w układzie łuku, czyli przed odwróceniem na stronę linki.
        wylot = -(self.koniec - self.szczyt_linki + 3.0)
        skret = self.linka.skret(wylot)
        return self._na_strone_linki(Part.makeCompound([self.linka.petla(wylot), b.walec(self.linka.d / 2, (0, skret, 0), (0, skret - zapas, 0))]))

    @property
    def nosnosc(self):
        return min(self.drut.nosnosc, self.linka.nosnosc)
