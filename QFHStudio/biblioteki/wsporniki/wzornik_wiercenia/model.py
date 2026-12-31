"""Otwarty od dołu wzornik z parami współosiowych prowadnic poprzecznych."""
from qfh_studio.jezyk import T
from FreeCAD import Vector as V
import Part

from qfh_studio.konstrukcje.krawedzie import zlagodz


def buduj(p):
    b = p["szer"] + p["luz"]
    h = b if p["okragly"] else p["wys"] + p["luz"]
    s, l, a = p["scianka"], p["dlugosc"], p["rozstaw"]
    r = (p["wiertlo"]+p["luz_wiertla"])/2
    if l/2-a/2-r < 2 or (a and a < 2*r+2) or h/2+s-r < 2:
        raise ValueError(T("Za mało materiału wokół prowadnic: zmień długość, rozstaw lub grubość."))
    w = b+2*s
    # Dolne ramiona sięgają poniżej osi: prowadnica jest pełnym otworem.
    dol = -max(h/2, r+2)
    korpus = zlagodz(Part.makeBox(l,w,h/2+s-dol,V(-l/2,-w/2,dol)),V(0,0,1),min(2.5,0.6*s),0.3*s)
    if p["okragly"]:
        kanal = Part.makeCylinder(b/2,l+2,V(-l/2-1,0,0),V(1,0,0))
        otwarcie = Part.makeBox(l+2,b,-dol+0.01,V(-l/2-1,-b/2,dol-0.01))
        kanal = kanal.fuse(otwarcie)
    else:
        kanal = Part.makeBox(l+2,b,h/2-dol+1,V(-l/2-1,-b/2,dol-1))
    korpus = korpus.cut(kanal)
    for x in (-a/2,a/2) if a else (0,):
        korpus = korpus.cut(Part.makeCylinder(r,w+2,V(x,-w/2-1,0),V(0,1,0)))
    return [(T("Wzornik wiercenia"),korpus.removeSplitter(),True)], [
        T("Prowadnice Ø{0:g} mm; rozstaw osi {1:g} mm.").format(2*r, a),
        T("Załóż od góry, ustal położenie wzdłuż boomu i unieruchom wzornik osobnym zaciskiem."),
        T("Drukowana prowadnica służy do znakowania lub próbnego wiercenia; do powtarzalnej pracy użyj metalowych tulei wiertarskich."),
        T("Nie trzymaj przyrządu ręką podczas wiercenia; nie osłabiaj boomu otworami bez sprawdzenia nośności.")]
