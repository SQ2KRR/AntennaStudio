"""Prawdziwe gwinty 3D. Wymiary liczone z zarysu normy, nie z samej średnicy nominalnej."""

from dataclasses import dataclass
from math import radians, tan

import FreeCAD as App
import Part


@dataclass(frozen=True)
class Gwint:
    """Gwint walcowy. G to BSPP (ISO 228); nie jest zgodny ze stożkowymi R/BSPT ani z NPT."""
    nazwa: str
    srednica: float     # zewnętrzna nominalna
    skok: float
    calowy: bool = False

    @property
    def glebokosc(self):
        # Whitworth 55°: 0,640327 P; ISO metryczny 60° (zewnętrzny, do d3): 0,61343 P.
        return (0.640327 if self.calowy else 0.61343) * self.skok

    @property
    def srednica_podzialowa(self):
        return self.srednica - (0.640327 if self.calowy else 0.649519) * self.skok

    @property
    def srednica_rdzenia(self):
        return self.srednica - 2 * self.glebokosc

    @property
    def srednica_otworu(self):
        """Rdzeń gwintu wewnętrznego (D1)."""
        return self.srednica - (1.280654 if self.calowy else 1.082532) * self.skok


def _bspp(nazwa, srednica, zwojow_na_cal):
    return Gwint(nazwa, srednica, 25.4 / zwojow_na_cal, True)


GWINTY = {g.nazwa: g for g in (
    _bspp("G 1/4", 13.157, 19), _bspp("G 3/8", 16.662, 19), _bspp("G 1/2", 20.955, 14), _bspp("G 3/4", 26.441, 14),
    _bspp("G 1", 33.249, 11),
    Gwint("M16x1,5", 16, 1.5), Gwint("M20x1,5", 20, 1.5), Gwint("M22x1,5", 22, 1.5),
    Gwint("M25x1,5", 25, 1.5), Gwint("M30x2", 30, 2.0))}


def _zarys(gwint, r_rdzenia, r_szczytu):
    """Połowy szerokości zwoju przy rdzeniu i przy szczycie, od linii podziałowej (tam P/2)."""
    nachylenie = tan(radians(27.5 if gwint.calowy else 30))
    r_podzialowy = gwint.srednica_podzialowa / 2
    return tuple(gwint.skok / 4 + (r_podzialowy - r) * nachylenie for r in (r_rdzenia, r_szczytu))


def bryla(gwint, dlugosc, luz, wewnetrzny=False):
    """Pręt z gwintem od z = 0 w górę. Dla gwintu wewnętrznego to narzędzie do wycięcia.

    `luz` jest na średnicy: zwęża gwint zewnętrzny albo poszerza wewnętrzny.
    """
    przesuniecie = luz / 2 if wewnetrzny else -luz / 2
    r_rdzenia = (gwint.srednica_otworu if wewnetrzny else gwint.srednica_rdzenia) / 2
    r_szczytu = gwint.srednica / 2
    dol, gora = _zarys(gwint, r_rdzenia, r_szczytu)
    r_rdzenia, r_szczytu = r_rdzenia + przesuniecie, r_szczytu + przesuniecie
    zwoj = _zwoj(gwint.skok, dlugosc, r_rdzenia, r_szczytu, dol, gora)
    rdzen = Part.makeCylinder(r_rdzenia, dlugosc + 2 * gwint.skok, App.Vector(0, 0, -gwint.skok))
    # Szwy walców odsuwamy od początku zwoju: leżące w jednej płaszczyźnie psuły sklejanie.
    rdzen.rotate(App.Vector(), App.Vector(0, 0, 1), 37)
    # Fazy na końcach ułatwiają wkręcenie i usuwają ostre początki zwoju.
    return rdzen.fuse(zwoj).common(_obwiednia(r_rdzenia, r_szczytu, dlugosc, wewnetrzny)).Solids[0]


def _zwoj(skok, dlugosc, r_rdzenia, r_szczytu, dol, gora):
    linia = Part.makeLongHelix(skok, dlugosc + 2 * skok, r_rdzenia, 0, False)
    linia.translate(App.Vector(0, 0, -skok))
    # Boki zwoju biegną prosto w głąb rdzenia. Krawędź leżąca dokładnie na rdzeniu psuła sklejanie.
    w_glab = 0.06 * skok
    szerzej = dol + (dol - gora) / (r_szczytu - r_rdzenia) * w_glab
    rogi = [(r_rdzenia - w_glab, -szerzej), (r_szczytu, -gora), (r_szczytu, gora), (r_rdzenia - w_glab, szerzej)]
    profil = Part.makePolygon([App.Vector(r, 0, z - skok) for r, z in rogi + rogi[:1]])
    return Part.Wire(linia.Edges).makePipeShell([profil], True, True)


def _obwiednia(r_rdzenia, r_szczytu, dlugosc, wewnetrzny):
    faza = r_szczytu - r_rdzenia + 0.2
    if wewnetrzny:
        # Otwór rozszerza się tylko u wlotu (z = 0).
        punkty = [(0, 0), (r_szczytu + 0.3, 0), (r_szczytu + 0.3, dlugosc), (0, dlugosc)]
    else:
        punkty = [(0, 0), (r_szczytu - faza, 0), (r_szczytu + 0.01, faza + 0.01),
                  (r_szczytu + 0.01, dlugosc), (0, dlugosc)]
    obrys = Part.Face(Part.makePolygon([App.Vector(r, 0, z) for r, z in punkty + punkty[:1]]))
    obrys.rotate(App.Vector(), App.Vector(0, 0, 1), 71)
    return obrys.revolve(App.Vector(), App.Vector(0, 0, 1), 360)


def minimalna_scianka(gwint, luz, otwor):
    """Ile plastiku zostaje między dnem gwintu a kanałem kabla."""
    return (gwint.srednica_rdzenia - luz - otwor) / 2

