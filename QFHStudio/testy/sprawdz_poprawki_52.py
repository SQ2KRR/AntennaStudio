"""Próby pełnego złożenia i RF; FreeCAD 1.0, bez GUI."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import FreeCAD
from itertools import combinations
from qfh_studio import konstrukcje as k
from qfh_studio.konstrukcje import nosnik, rf, wykaz
for klucz,dol,gora in [("biquad_yagi",5760,5762),("biquad_yagi",2400,2483.5),("krzyzowa",430,440),("double",5760,5762)]:
    r=k.RODZINY[klucz]; f=(dol+gora)/2
    p=k.uzupelnij(r,{x.klucz:x.domyslna for x in k.pola_nowego_projektu(r,f)}|dict(dol=dol,gora=gora))
    w,d=r.dostroj(p)
    o=r.punkt(r.uklad(p,w,r.reflektor(p,w),r.SIATKI[1],r.walce(p,w,d)),f,p,d)
    q=k.zloz(r,p,w,d)
    assert all(c.ksztalt.isValid() and len(c.ksztalt.Solids)==1 for c in q.czesci if c.druk)
    kol=[]
    for a,b in combinations(q.czesci,2):
        if not (a.druk or b.druk) or any(c.rodzaj in ("sruba","kabel") for c in (a,b)):
            continue
        if a.ksztalt.BoundBox.intersect(b.ksztalt.BoundBox):
            v=a.ksztalt.common(b.ksztalt).Volume
            if v>0.02:kol.append((a.nazwa,b.nazwa,v))
    assert not kol, kol
    if klucz=="krzyzowa":
        for x in r.przewody_przy_nosniku(p,w,r.walce(p,w,d)):
            c=next(c for c in q.czesci if c.nazwa.startswith(x.znak+" •"))
            bb=c.ksztalt.BoundBox
            for i,axis in enumerate("XYZ"):
                low=min(v[i] for os in x.osie for v in os);high=max(v[i] for os in x.osie for v in os)
                assert abs((getattr(bb,axis+"Min")+getattr(bb,axis+"Max"))/2-(low+high)/2)<1e-5,(x.znak,axis)
    print(klucz, f, "SWR środka", round(o.swr,3), "AR",o.ar, "CAD OK",len(q.czesci),"części",flush=True)
