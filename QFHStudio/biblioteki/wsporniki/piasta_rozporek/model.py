"""Promieniowe, ślepe gniazda rozpórek z osobnym otworem centralnym."""
from math import cos,sin,radians
from FreeCAD import Vector as V
import Part

def buduj(p):
    r = (p["rozporka"]+p["luz"])/2
    rm = (p["maszt"]+p["luz"])/2
    s, l = p["scianka"], p["glebokosc"]
    if p["ile"] not in (3,4):
        raise ValueError("Wybierz trzy lub cztery rozpórki.")
    a = p["kat"]
    katy = (0,120,240) if p["ile"] == 3 else (a,180-a,180+a,360-a)
    odstep = 120 if p["ile"] == 3 else min(2*a,180-2*a)
    # Otwory nie stykają się przy wewnętrznych końcach, nawet przy ostrym X.
    wew = max(rm+s,(r+s/2)/sin(radians(odstep/2)))
    zew = wew+l
    gr = 2*(r+s)
    korpus = Part.makeCylinder(wew+s,gr,V(0,0,-gr/2))
    otwory = []
    for kat in katy:
        os = V(cos(radians(kat)),sin(radians(kat)),0)
        korpus = korpus.fuse(Part.makeCylinder(r+s,l+s,os*(wew-s),os))
        otwory.append(Part.makeCylinder(r,l+1,os*wew,os))
    korpus = korpus.cut(otwory+[Part.makeCylinder(rm,gr+2,V(0,0,-gr/2-1))]).removeSplitter()
    return [("Piasta rozpórek",korpus,True)], [
        f"Gniazda Ø{2*r:g} mm × {l:g} mm; kąty: {', '.join(str(x) for x in katy)}°.",
        f"Otwór centralny Ø{2*rm:g} mm; zasięg osi gniazd {zew:.1f} mm.",
        "Rozpórki i piastę zabezpiecz przed zsuwaniem niezależnie od pasowania; nie używaj jako elementu nośnego masztu.",
        "Kąty i położenie drutu wynikają z projektu anteny. Piasta nie dobiera geometrii RF."]
