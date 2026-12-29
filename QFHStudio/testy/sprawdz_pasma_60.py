"""Porównanie po strojeniu całych pasm i kontrola zbieżności.

Python: wyniki RF. FreeCAD (tryb konsoli): także bryły, kolizje.
To nie pomiary i nie niezależny solver.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from itertools import combinations
from qfh_studio import konstrukcje as k
try:
    import FreeCAD
except ImportError:
    FreeCAD = None

PRZYPADKI = [
    ("yagi",430,440,4,"dk7zb_4",{}),
    ("yagi",430,440,6,"dg7ybn_6",{}),
    ("biquad",2400,2483.5,1.6,"marty_2400",{}),
    ("biquad",5725,5875,.59,"kraus_5750",{}),
]
for typ,dol,gora,drut,ref,extra in PRZYPADKI:
    r=k.RODZINY[typ]; f=(dol+gora)/2
    p=k.uzupelnij(r,{x.klucz:x.domyslna for x in k.pola_nowego_projektu(r,f)}|
        dict(dol=dol,gora=gora,ile=5,drut=drut,dobierz=True)|{"wzorzec_"+typ:ref}|extra)
    w,d,o=k.policz(r,p)
    print(ref,dol,gora,"SWR max",round(o.swr,3),"SWR środek",round(o.srodek.swr,3),
          "zysk",round(o.srodek.zysk,3),"delta",round(o.zmiana_odbicia,4),"zbieżny",o.zbiezny,"wymiary",w,flush=True)
    if FreeCAD:
        q=k.zloz(r,p,w,d)
        assert all(c.ksztalt.isValid() and len(c.ksztalt.Solids)==1 for c in q.czesci if c.druk)
        kol=[]
        for a,b in combinations(q.czesci,2):
            if not (a.druk or b.druk) or any(c.rodzaj in ("sruba","kabel") for c in (a,b)):
                continue
            if a.ksztalt.BoundBox.intersect(b.ksztalt.BoundBox):
                v=a.ksztalt.common(b.ksztalt).Volume
                if v>0.02:kol.append((a.nazwa,b.nazwa,v))
        assert not kol,kol
        print("Dostrojone",ref,"CAD OK",len(q.czesci),flush=True)
