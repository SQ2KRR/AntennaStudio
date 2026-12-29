"""Próby CAD osprzętu, z rzeczywistymi długościami i materiałami."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import FreeCAD
from qfh_studio import konstrukcje as k
from qfh_studio.konstrukcje import rf
from qfh_studio.konstrukcje.audyt_montazu import blisko_pol_fali

def zloz(klucz,dol,gora,nowy=True,**zmiany):
    r=k.RODZINY[klucz]
    p=k.uzupelnij(r,({x.klucz:x.domyslna for x in k.pola_nowego_projektu(r,(dol+gora)/2)} if nowy else {})|dict(dol=dol,gora=gora)|zmiany)
    q=k.zloz(r,p,r.start(p),rf.DOPASOWANIA[r.DOPASOWANIA[0]])
    assert all(c.ksztalt.isValid() and len(c.ksztalt.Solids)==1 for c in q.czesci if c.druk)
    assert all(c.material in ("stal","pa") and ("stal" in c.opis or "poliamid" in c.opis) for c in q.czesci if c.rodzaj=="sruba")
    return q

# Dokładny przypadek z audytu: geometria 5.0, świadoma stal w 5.1.
q=zloz("yagi",2400,2483.5,maszt_fi=20,material_masztu="metal",material_srub_masztu="stal")
sruby=[c for c in q.czesci if "ściska maszt" in c.opis]
assert len(sruby)==4
for c in sruby:
    dl=c.ksztalt.BoundBox.YLength
    assert dl>c.ksztalt.BoundBox.XLength and blisko_pol_fali(dl,2400,2483.5)
    assert any(c.nazwa in u and "λ/2" in u for u in q.uwagi)
print("Stalowe śruby 2,4 GHz:",sruby[0].nazwa,dl,"mm, ostrzeżenie OK")
assert any("metalowy maszt poza symulacją" in u for u in q.uwagi)
for klucz,dol,gora in [("yagi",2400,2483.5),("yagi",863,870),("biquad_yagi",2400,2483.5),("biquad",2400,2483.5),("gp",2400,2483.5)]:
    q=zloz(klucz,dol,gora)
    maszty=[c for c in q.czesci if "masztu" in c.nazwa.lower() or c.nazwa=="Maszt (poglądowo)"]
    assert any(c.material=="gfrp" for c in maszty)
    assert all(c.material=="pa" for c in q.czesci if "ściska maszt" in c.opis)
    # Porównanie z tą samą anteną na starym przekroju masztu, bez kabli i śrub (zamierzone styki).
    from itertools import combinations
    def kolizje(z):
        wynik={}
        for a,b in combinations(z.czesci,2):
            if not (a.druk or b.druk) or any(c.rodzaj in ("sruba","kabel") for c in (a,b)):
                continue
            if a.ksztalt.isNull() or b.ksztalt.isNull() or not a.ksztalt.BoundBox.intersect(b.ksztalt.BoundBox):
                continue
            v=a.ksztalt.common(b.ksztalt).Volume
            if v>0.02:
                klucz=tuple(sorted((a.nazwa,b.nazwa)))
                wynik[klucz]=max(v,wynik.get(klucz,0))
        return wynik
    stare=zloz(klucz,dol,gora,maszt_fi=20 if (dol+gora)/2>1000 else 32,material_masztu="metal",material_srub_masztu="stal")
    a,b=kolizje(stare),kolizje(q)
    assert not {x:v for x,v in b.items() if v>a.get(x,0)+0.02}, (klucz,b,a)
    print("Domyślne",klucz,dol,"OK")
q=zloz("yagi",863,870,nowy=False,nosnik="szpilka",material_n="izolator")
assert any(c.nazwa.startswith("Nakrętka") for c in q.czesci)
assert all(c.material=="pa" for c in q.czesci if c.nazwa.startswith("Nakrętka"))
assert q.p["material_masztu"]=="metal" and q.p["material_srub_masztu"]=="stal"
print("MASTY 5.1 OK")
