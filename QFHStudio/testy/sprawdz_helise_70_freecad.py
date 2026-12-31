"""Model 5,8 GHz, geometria z porównania; nie odtwarza reflektora i paska autora."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import FreeCAD  # noqa: F401  uruchamia jądro CAD
from math import atan,degrees,pi
from qfh_studio.siatka import szczelna
from qfh_studio import obliczenia as obl,krzywe,obiekty,mechanika as mech
f,D,S,N=5800,18.25,11.8,8
p=obl.Parametry((obl.Pasmo(f,20),),topologia=obl.HELISA,drut=1,
    krzywa=krzywe.Krzywa(obwod=pi*D/obl.dlugosc_fali(f),kat=degrees(atan(S/(pi*D))),zwoje=N))
p,m,uwagi=obiekty.przygotuj(p,mech.Mechanika())
for rodzaj,nr,seg in obiekty.potrzebne_czesci(p,m):
    b=obiekty._ksztalt(p,m,rodzaj,nr,seg)
    if rodzaj not in obiekty.METALOWE:
        assert b.isValid() and len(b.Solids)==1 and b.Volume>0,rodzaj
        siatka=szczelna(b)
        assert siatka.isSolid(),rodzaj
        print(rodzaj,"bryła i siatka OK",flush=True)
print("HELISA 5800 CAD OK",uwagi,flush=True)
