"""Próby CAD nowych opcji i porównanie z dotychczasowym montażem."""
import sys
from pathlib import Path
from itertools import combinations
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import FreeCAD
from qfh_studio import konstrukcje as k
from qfh_studio.konstrukcje import rf

PASMA = {"yagi":(2400,2483.5),"moxon":(430,440),"dipol":(2400,2483.5),"krzyzowa":(430,440),
         "biquad_yagi":(2400,2483.5),"qq":(1240,1300),"delta":(1240,1300)}


def kolizje(q):
    wynik={}
    for a,b in combinations(q.czesci,2):
        if not (a.druk or b.druk) or "kabel" in (a.rodzaj,b.rodzaj):
            continue
        if a.ksztalt.isNull() or b.ksztalt.isNull() or "Wkręt" in a.nazwa or "Wkręt" in b.nazwa:
            continue
        if not a.ksztalt.BoundBox.intersect(b.ksztalt.BoundBox):
            continue
        v=a.ksztalt.common(b.ksztalt).Volume
        if v>0.02:
            wynik[tuple(sorted((a.nazwa,b.nazwa)))]=v
    return wynik

def sprawdz(klucz, zmiany):
    r=k.RODZINY[klucz]; dol,gora=PASMA[klucz]
    p=k.uzupelnij(r,dict(dol=dol,gora=gora,nosnik="rurka_izol",boom=8,scianka_rurki=1,dobierz=False)|zmiany)
    stare={**p,"obejmy_n":"wsuwane","pokrycie_w":"wkrety"}
    w=r.start(p); d=rf.DOPASOWANIA[r.DOPASOWANIA[0]]
    q0=k.zloz(r,stare,w,d); q=k.zloz(r,p,w,d)
    assert q.przewody==q0.przewody
    assert k.klucz_obliczen(r,p)==k.klucz_obliczen(r,stare)
    for c in q.czesci:
        if c.druk:
            assert c.ksztalt.isValid() and len(c.ksztalt.Solids)==1,(klucz,zmiany,c.nazwa)
    if zmiany.get("obejmy_n")=="dzielone":
        assert any(c.nazwa.startswith("Dolna obejma ") for c in q.czesci)
    if zmiany.get("pokrycie_w")=="tpu":
        assert any(c.nazwa=="Uszczelka pokrywy TPU" for c in q.czesci)
    a,b=kolizje(q0),kolizje(q)
    nowe={k:v for k,v in b.items() if v>a.get(k,0)+0.02}
    assert not nowe,(klucz,zmiany,nowe)
    print("OK",klucz,zmiany,flush=True)

liczba=0
for klucz in PASMA:
    pola={x.klucz for x in k.pola_konstrukcji(k.RODZINY[klucz],sum(PASMA[klucz])/2)}
    warianty=[]
    if "obejmy_n" in pola: warianty.append({"obejmy_n":"dzielone"})
    if "pokrycie_w" in pola: warianty.extend({"pokrycie_w":m} for m in ("tpu","zatrzask"))
    if {"obejmy_n","pokrycie_w"}<=pola: warianty.append({"obejmy_n":"dzielone","pokrycie_w":"tpu"})
    for zmiany in warianty:
        sprawdz(klucz,zmiany); liczba+=1
for klucz in ("yagi","moxon","dipol","krzyzowa","biquad_yagi"):
    for typ,fi in (("pret_izol",4),("rurka_izol",12)):
        sprawdz(klucz, {"obejmy_n":"dzielone","nosnik":typ,"boom":fi})
        liczba+=1
print("OK —",liczba,"wariantów",flush=True)
