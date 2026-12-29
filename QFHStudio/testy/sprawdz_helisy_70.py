"""Porównanie geometrii helis przy ręcznym wpisie. Solver ma idealną masę."""
from math import atan,degrees,pi
from qfh_studio import obliczenia as obl,krzywe,symulacja,teoria_edytorow
for f,D,S,N in ((2425,43,42,13),(5800,18.25,11.8,8)):
    p=obl.Parametry((obl.Pasmo(f,20),),topologia=obl.HELISA,drut=1,
        krzywa=krzywe.Krzywa(obwod=pi*D/obl.dlugosc_fali(f),kat=degrees(atan(S/(pi*D))),zwoje=N))
    p,uwagi=obl.normalizuj(p)
    h=krzywe.helisa(p)
    assert abs(h.r_dol*2-D)<1e-8 and abs(h.skok-S)<1e-8 and h.zwoje==N
    html=teoria_edytorow.strona_qfh(p)
    assert "Mictronics" in html and "Hecker" in html
    o=symulacja.Antena(p,0).policz(f)
    print(f,"D",D,"S",S,"N",N,"Z",o.impedancja,"zysk dBic",o.zysk_zgodny,"uwagi",uwagi,flush=True)
