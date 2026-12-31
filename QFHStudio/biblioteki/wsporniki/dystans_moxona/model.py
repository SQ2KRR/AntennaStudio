"""Dwa przeciwległe ślepe otwory ustalają szczelinę między końcami przewodników."""
from qfh_studio.jezyk import T
from FreeCAD import Vector as V
import Part

from qfh_studio.konstrukcje.krawedzie import zlagodz


def buduj(p):
    r = (p["element"]+p["luz"])/2
    g, l = p["szczelina"],p["glebokosc"]
    L = 2*l+g
    korpus = zlagodz(Part.makeCylinder(r+p["scianka"],L),V(0,0,1),faza=0.4*p["scianka"])
    otwory = [Part.makeCylinder(r,l+1,V(0,0,-1)),
              Part.makeCylinder(r,l+1,V(0,0,L+1),V(0,0,-1))]
    korpus = korpus.cut(otwory).removeSplitter()
    return [(T("Izolator końcówek"),korpus,True)], [
        T("Długość {0:g} mm; otwory Ø{1:g} mm; odstęp metal–metal {2:g} mm po wsunięciu do dna.").format(L, 2*r, g),
        T("Wsuń proste końcówki do oporu i zabezpiecz przed wysunięciem; zmierz odstęp przed złożeniem."),
        T("Nie stosuj przewodzącego kleju ani metalowego łącznika. Dielektryk i wilgoć mogą zmienić strojenie; sprawdź pomiarem.")]
