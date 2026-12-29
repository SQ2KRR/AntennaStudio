"""Jedna tulejka kołnierzowa; dwie sztuki izolują element od dwóch ścian boomu."""
from FreeCAD import Vector as V
import Part

def buduj(p):
    rw = (p["element"] + p["luz_wew"]) / 2
    rz = (p["otwor"] - p["luz_zew"]) / 2
    rk = p["kolnierz"] / 2
    g, l, s = p["grubosc"], p["glebokosc"], p["minimum"]
    if rz-rw < s or rk-max(rz,p["otwor"]/2) < s:
        raise ValueError("Za cienka tulejka lub za mały kołnierz: zwiększ otwór lub kołnierz.")
    korpus = Part.makeCylinder(rk,g).fuse(Part.makeCylinder(rz,l,V(0,0,g)))
    korpus = korpus.cut(Part.makeCylinder(rw,g+l+2,V(0,0,-1))).removeSplitter()
    return [("Tulejka izolacyjna (wydrukuj 2 szt.)",korpus,True)], [
        f"Otwór wewnętrzny Ø{2*rw:g} mm; część wsuwana Ø{2*rz:g} mm; ścianka {rz-rw:.2f} mm.",
        "Dwie tulejki, od przeciwnych stron boomu; sprawdź, czy element nigdzie nie dotyka metalu.",
        "Ustal osiowość i zabezpiecz element przed przesunięciem; pasowanie zweryfikuj próbą.",
        "Tulejki nie wyznaczają korekty długości dla metalowego boomu; zmierz gotową antenę."]
