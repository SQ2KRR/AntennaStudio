"""Próby CAD wzorców; bez fizycznych pomiarów."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import FreeCAD
from itertools import combinations
from qfh_studio import konstrukcje as k
from qfh_studio.konstrukcje import rf, wzorce
for typ,f,d,ref,extra in [
    ("yagi",435,4,"dk7zb_4",{}),("yagi",435,6,"dk7zb_6",{}),("yagi",432,6,"dg7ybn_6",{}),
    ("yagi",1296,1.343,"dk7zb_4",{}),("biquad",2400,1.6,"marty_2400",{}),
    ("biquad",2442,1.5,"dg5ygi_2442",{}),("biquad",5750,.59,"kraus_5750",{}),
]:
    r=k.RODZINY[typ]
    p=k.uzupelnij(r,{x.klucz:x.domyslna for x in k.pola_nowego_projektu(r,f)}|dict(dol=f,gora=f,drut=d,ile=5,dobierz=False)|{"wzorzec_"+typ:ref}|extra)
    w=r.start(p); dop=rf.DOPASOWANIA["wprost"]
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
                if v>0.02:kol.append((a.nazwa,b.nazwa,v))
        assert not kol, kol
        print(ref,f,"SWR",round(o.swr,3),"zysk",round(o.zysk,3),"CAD OK",len(q.czesci),flush=True)
    except Exception as e:
        print(ref,f,"SWR",round(o.swr,3),"zysk",round(o.zysk,3),"CAD BŁĄD:",str(e),flush=True)
        raise

# Rzeczywisty plik FreeCAD, zapis i ponowne otwarcie rozstawów źródłowych.
from tempfile import TemporaryDirectory
from qfh_studio import projekt_modulu as pm
from qfh_studio.konstrukcje import zapis
r=k.RODZINY["yagi"]
p=k.uzupelnij(r,{x.klucz:x.domyslna for x in k.pola_nowego_projektu(r,435)}|dict(dol=435,gora=435,ile=5,drut=4,wzorzec_yagi="dk7zb_4",dobierz=False))
w,d,o=k.policz(r,p)
q=k.zloz(r,p,w,d)
with TemporaryDirectory() as temp:
    grupa=pm.zapisz(zapis.do_slownika(r,p,w,d,o),r.NAZWA,q.czesci,[])
    nazwa=grupa.Name; path=str(Path(temp)/"wzorzec.FCStd")
    grupa.Document.saveAs(path)
    FreeCAD.closeDocument(grupa.Document.Name)
    doc=FreeCAD.openDocument(path)
    r2,p2,w2,_,_=zapis.ze_slownika(pm.odczytaj(doc.getObject(nazwa)))
    assert p2["wzorzec_yagi"]=="dk7zb_4" and r2.polozenia(p2,w2)==r.polozenia(p,w)
    FreeCAD.closeDocument(doc.Name)
    print("ZAPIS FCStd I ODCZYT WZORCA OK",flush=True)
