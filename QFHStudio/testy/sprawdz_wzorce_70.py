"""Próby CAD, RF i ponownego otwarcia. Uruchamiać we FreeCADCmd."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import FreeCAD
from itertools import combinations
from tempfile import TemporaryDirectory
from qfh_studio import konstrukcje as k, projekt_modulu as pm
from qfh_studio.konstrukcje import rf, zapis, teoria
PRZYKLADY = [
    ("moxon",433.5,2,"s59ekl_433",{}),
    ("moxon",782,1.628,"dressel_782",{}),
    ("dipol",435,2,"rsgb_435",{}),
    ("dipol",2400,2*435/2400,"rsgb_435",{}),
    ("delta",145.15,2,"pd8jo_145",{}),
    ("delta",435,1,"pd8jo_145",{}),
    ("gp",435,1.6,"m0ukd_gp",{}),
    ("gp",2400,1,"m0ukd_gp",{}),
    ("qq",432.2,2,None,{"ile":4}),
    ("qq",2400,1,None,{"ile":4}),
]
for typ,f,drut,ref,extra in PRZYKLADY:
    r=k.RODZINY[typ]
    p=k.uzupelnij(r,{x.klucz:x.domyslna for x in k.pola_nowego_projektu(r,f)}|
        dict(dol=f,gora=f,drut=drut,dobierz=False)|({"wzorzec_"+typ:ref} if ref else {})|extra)
    w=r.start(p); dop=rf.DOPASOWANIA["l75" if typ=="delta" else "wprost"]
    o=r.punkt(r.uklad(p,w,r.reflektor(p,w),r.SIATKI[1],r.walce(p,w,dop)),f,p,dop)
    try:
        q=k.zloz(r,p,w,dop)
        assert all(c.ksztalt.isValid() and len(c.ksztalt.Solids)==1 for c in q.czesci if c.druk)
        kol=[]
        for a,b in combinations(q.czesci,2):
            if not (a.druk or b.druk) or any(c.rodzaj in ("sruba","kabel") for c in (a,b)):
                continue
            if a.ksztalt.BoundBox.intersect(b.ksztalt.BoundBox):
                v=a.ksztalt.common(b.ksztalt).Volume
                if v>0.02:kol.append((a.nazwa,b.nazwa,round(v,3)))
        assert not kol,kol
        print(typ,ref,f,"SWR",round(o.swr,3),"zysk",round(o.zysk,3),"CAD OK",len(q.czesci),flush=True)
        if typ=="moxon" and f==433.5:
            w,d,o=k.policz(r,p)
            with TemporaryDirectory() as temp:
                grupa=pm.zapisz(zapis.do_slownika(r,p,w,d,o),r.NAZWA,q.czesci,[])
                nazwa=grupa.Name; path=str(Path(temp)/"wzorzec.FCStd")
                grupa.Document.saveAs(path); FreeCAD.closeDocument(grupa.Document.Name)
                doc=FreeCAD.openDocument(path)
                r2,p2,w2,_,_=zapis.ze_slownika(pm.odczytaj(doc.getObject(nazwa)))
                assert p2["wzorzec_moxon"]==ref and w2==w and r2.start(p2)==r.start(p)
                FreeCAD.closeDocument(doc.Name)
                print("FCStd zapis/odczyt OK",flush=True)
    except Exception as e:
        print(typ,ref,f,"CAD BŁĄD:",str(e),flush=True)
        raise
print("KONIEC 10/10",flush=True)
