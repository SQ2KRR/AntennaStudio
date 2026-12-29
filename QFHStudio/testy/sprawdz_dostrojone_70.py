"""Wybrane dostrojone bryły, w tym LPDA (nie pomiar)."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import FreeCAD
from itertools import combinations
from qfh_studio import konstrukcje as k

for typ,dol,gora,drut,extra in [
    ("moxon",431.3325,435.6675,2,{"wzorzec_moxon":"s59ekl_433"}),
    ("delta",144.42425,145.87575,2,{"wzorzec_delta":"pd8jo_145"}),
    ("gp",2388,2412,1,{"wzorzec_gp":"m0ukd_gp"}),
    ("qq",2388,2412,1,{"ile":4}),
    ("lpda",400,800,5,{"tau":.826,"sigma":.15}),
]:
    r=k.RODZINY[typ]
    p=k.uzupelnij(r,{x.klucz:x.domyslna for x in k.pola_nowego_projektu(r,(dol+gora)/2)}|
        dict(dol=dol,gora=gora,drut=drut,dobierz=True)|extra)
    w,d,o=k.policz(r,p)
    q=k.zloz(r,p,w,d)
    assert all(c.ksztalt.isValid() and len(c.ksztalt.Solids)==1 for c in q.czesci if c.druk)
    kol=[]
    for a,b in combinations(q.czesci,2):
        if not (a.druk or b.druk) or any(c.rodzaj in ("sruba","kabel") for c in (a,b)):
            continue
        if a.ksztalt.BoundBox.intersect(b.ksztalt.BoundBox):
            v=a.ksztalt.common(b.ksztalt).Volume
            if v>0.02:kol.append((a.nazwa,b.nazwa,round(v,3)))
    assert not kol,(typ,kol)
    print(typ,dol,gora,"SWR max",round(max(x.swr for x in o.pasmo),3),"zmiana odbicia",round(o.zmiana_odbicia,4),
          "CAD OK",len(q.czesci),flush=True)
print("KONIEC 5/5",flush=True)
