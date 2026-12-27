"""Próby CAD: kompletne anteny z kupnymi nośnikami i nowe moduły."""
import sys
from pathlib import Path
from itertools import combinations
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import FreeCAD
from qfh_studio import konstrukcje as k
from qfh_studio.konstrukcje import nosnik, rf
from qfh_studio.katalog import FABRYKA, wczytaj, wykonaj, pola

liczba=0
for klucz, pasmo in (("yagi",(2400,2483.5)),("moxon",(430,440)),("qq",(1240,1300)),("delta",(1240,1300)),("dipol",(2400,2483.5)),("biquad_yagi",(2400,2483.5)),("krzyzowa",(430,440))):
    r=k.RODZINY[klucz]
    for typ,fi in (("pret_izol",4),("rurka_izol",8),("rurka_izol",12)):
        p=k.uzupelnij(r,dict(dol=pasmo[0],gora=pasmo[1],nosnik=typ,boom=fi,scianka_rurki=1.0,tworzywo_n="gfrp",dobierz=False))
        w=r.start(p); d=rf.DOPASOWANIA[r.DOPASOWANIA[0]]
        n=nosnik.nosnik(nosnik.Plan(r,p,w,d))
        assert not n.metalowy and n.szer==fi and n.okragly and not r.walce(p,w,d)
        q=k.zloz(r,p,w,d)
        for c in q.czesci:
            if not c.ksztalt.isNull():
                assert c.ksztalt.isValid(),(klucz,typ,fi,c.nazwa)
                if c.druk: assert len(c.ksztalt.Solids)==1,(klucz,typ,fi,c.nazwa)
        kupne=[c for c in q.czesci if c.nazwa=="Nośnik"]
        assert kupne and not kupne[0].druk, (klucz,typ,fi)
        if typ=="rurka_izol":
            import math
            b=kupne[0].ksztalt
            assert abs(b.Volume - math.pi*((fi/2)**2-(fi/2-1)**2)*b.BoundBox.XLength)<0.01
        liczba+=1
        print(klucz,typ,fi,"OK",flush=True)
for id, warianty in (("uchwyt_elementu", ({},{"ile":2,"boom":6,"rozstaw":16},{"zatrzask":True})),
                    ("puszka_wibratora", ({},{"zatrzask":True},{"uszczelka":True}))):
    m=wczytaj(FABRYKA/"wsporniki"/id)
    for wariant in warianty:
        p={x.klucz:x.domyslna for x in pola(m)}|wariant
        czesci,_=wykonaj(m,p)
        for a,b in combinations(czesci,2):
            if "Uszczelka" in a[0] or "Uszczelka" in b[0]: continue
            assert a[1].common(b[1]).Volume < 0.02,(id,wariant,a[0],b[0],a[1].common(b[1]).Volume)
        print(id,wariant,"bez kolizji",flush=True)
print("OK",liczba,"złożeń anten",flush=True)
