"""Jedna tulejka kołnierzowa; dwie sztuki izolują element od dwóch ścian boomu."""
from qfh_studio.jezyk import T
from FreeCAD import Vector as V
import Part

from qfh_studio.konstrukcje.krawedzie import zlagodz


def buduj(p):
    rw = (p["element"] + p["luz_wew"]) / 2
    rz = (p["otwor"] - p["luz_zew"]) / 2
    rk = p["kolnierz"] / 2
    g, l, s = p["grubosc"], p["glebokosc"], p["minimum"]
    if rz-rw < s or rk-max(rz,p["otwor"]/2) < s:
        raise ValueError(T("Za cienka tulejka lub za mały kołnierz: zwiększ otwór lub kołnierz."))
    korpus = Part.makeCylinder(rk,g).fuse(Part.makeCylinder(rz,l,V(0,0,g)))
    # Faza na końcu części wsuwanej ułatwia też trafienie w otwór boomu.
    korpus = zlagodz(korpus,V(0,0,1),faza=min(0.35*(rz-rw),0.3*g))
    korpus = korpus.cut(Part.makeCylinder(rw,g+l+2,V(0,0,-1))).removeSplitter()
    return [(T("Tulejka izolacyjna (wydrukuj 2 szt.)"),korpus,True)], [
        T("Otwór wewnętrzny Ø{0:g} mm; część wsuwana Ø{1:g} mm; ścianka {2:.2f} mm.").format(2*rw, 2*rz, rz-rw),
        T("Dwie tulejki, od przeciwnych stron boomu; sprawdź, czy element nigdzie nie dotyka metalu."),
        T("Ustal osiowość i zabezpiecz element przed przesunięciem; pasowanie zweryfikuj próbą."),
        T("Tulejki nie wyznaczają korekty długości dla metalowego boomu; zmierz gotową antenę.")]
