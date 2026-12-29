"""Dwa przeciwległe ślepe otwory ustalają szczelinę między końcami przewodników."""
from FreeCAD import Vector as V
import Part

def buduj(p):
    r = (p["element"]+p["luz"])/2
    g, l = p["szczelina"],p["glebokosc"]
    L = 2*l+g
    korpus = Part.makeCylinder(r+p["scianka"],L)
    otwory = [Part.makeCylinder(r,l+1,V(0,0,-1)),
              Part.makeCylinder(r,l+1,V(0,0,L+1),V(0,0,-1))]
    korpus = korpus.cut(otwory).removeSplitter()
    return [("Izolator końcówek",korpus,True)], [
        f"Długość {L:g} mm; otwory Ø{2*r:g} mm; odstęp metal–metal {g:g} mm po wsunięciu do dna.",
        "Wsuń proste końcówki do oporu i zabezpiecz przed wysunięciem; zmierz odstęp przed złożeniem.",
        "Nie stosuj przewodzącego kleju ani metalowego łącznika. Dielektryk i wilgoć mogą zmienić strojenie; sprawdź pomiarem."]
