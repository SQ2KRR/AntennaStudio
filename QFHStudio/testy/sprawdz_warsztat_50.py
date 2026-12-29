"""Kontrola wymiarów i drożności rzeczywistych brył, testy CAD FreeCAD."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from math import pi
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import FreeCAD
from FreeCAD import Vector as V
from qfh_studio import katalog, konstrukcje as k
from qfh_studio.konstrukcje import rf

with TemporaryDirectory() as tmp:
    moduly, bledy = katalog.katalog(Path(tmp))
assert not bledy

def buduj(klucz, **zmiany):
    m = moduly[klucz]
    p = {x.klucz:x.domyslna for x in katalog.pola(m)} | {"f":435} | zmiany
    czesci, opis = katalog.wykonaj(m,p)
    b = czesci[0][1]
    assert b.isValid() and len(b.Solids)==1 and b.Volume>0
    return b

def wewn(b, p):
    return b.isInside(V(*p), 1e-5, False)

t = buduj("tulejka_bomu")
assert abs(t.BoundBox.ZLength-4)<1e-6
assert abs(t.Volume-(pi*(5**2-2.1**2)*2+pi*(2.95**2-2.1**2)*2))<1e-5
assert not wewn(t,(0,0,1))
assert wewn(t,(2.5,0,3))
d = buduj("dystans_moxona")
assert abs(d.BoundBox.ZLength-34)<1e-6
assert not wewn(d,(0,0,11.9)) and wewn(d,(0,0,12.1))
assert wewn(d,(0,0,21.9)) and not wewn(d,(0,0,22.1))
for okragly in (False,True):
    w = buduj("wzornik_wiercenia",okragly=okragly,rozstaw=20)
    for x in (-10,10):
        assert not wewn(w,(x,13,0))
        assert wewn(w,(x,13,3))
    assert wewn(w,(0,13,0))
    assert not wewn(w,(0,0,-4))
for ile in (3,4):
    p = buduj("piasta_rozporek",ile=ile)
    assert not wewn(p,(0,0,0))
    if ile==3:
        assert not wewn(p,(20,0,0))
        assert wewn(p,(20,0,5))
    else:
        assert not wewn(p,(20,20,0))
        assert wewn(p,(20,20,5))
for id,zm in [("tulejka_bomu",{"element":8}),("wzornik_wiercenia",{"rozstaw":39}),("wzornik_wiercenia",{"rozstaw":2}),("piasta_rozporek",{"ile":3.5})]:
    try:buduj(id,**zm)
    except ValueError:pass
    else:raise AssertionError((id,zm))
for id,dol,gora in [("yagi",144,146),("yagi",430,440),("yagi",2400,2483.5),("krzyzowa",430,440),("biquad_yagi",2400,2483.5)]:
    r=k.RODZINY[id]
    stare=k.uzupelnij(r,dict(dol=dol,gora=gora))
    nowe=k.uzupelnij(r,{x.klucz:x.domyslna for x in k.pola_nowego_projektu(r,(dol+gora)/2)}|dict(dol=dol,gora=gora))
    assert stare["nosnik"]==r.NOSNIK and stare["obejmy_n"]=="wsuwane"
    assert nowe["nosnik"]=="rurka_izol" and nowe["obejmy_n"]==("dzielone" if dol>300 else "wsuwane")
    q=k.zloz(r,nowe,r.start(nowe),rf.DOPASOWANIA[r.DOPASOWANIA[0]])
    assert any("dielektrykami" in x for x in q.uwagi)
    assert any(c.nazwa.startswith("Dolna obejma") for c in q.czesci) == (dol>300)
    assert all(c.ksztalt.isValid() and len(c.ksztalt.Solids)==1 for c in q.czesci if c.druk)
    print("NOWY DOMYŚLNY",id,dol,gora,"OK")
# Eksport i ponowne odczytanie geometrycznej części.
with TemporaryDirectory() as tmp:
    import Part
    f=str(Path(tmp)/"tulejka.step")
    t.exportStep(f)
    b=Part.read(f)
    assert b.isValid() and abs(t.Volume-b.Volume)<1e-5
print("WARSZTAT 5.0 OK")
