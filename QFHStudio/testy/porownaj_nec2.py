"""Anteny z 8.0 wobec niezależnego NEC2. Wymaga: pip install pynec. Uruchom: python testy/porownaj_nec2.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from math import hypot
from PyNEC import nec_context
from qfh_studio import konstrukcje as k
for kl,dol,gora in (("petlowy",144,146),("petla",144,146),("piec_osmych",144,146),("jpole",144,146),("qfh_ramiona",136.5,138.5),("petlowy",88,108),("jpole",88,108),("piec_osmych",88,108),("qfh_ramiona",88,108)):
    r=k.RODZINY[kl]; p=k.uzupelnij(r,{"dol":dol,"gora":gora,"drut":2.0,"szcz":40.0,"fi_promiennika":2.0,"odstep_J":50.0,"wys_petli":60.0})
    if kl=="piec_osmych": p["szcz_gp"]=30.0
    w,d,o=k.policz(r,p); f=p["f"]
    c=nec_context(); g=c.get_geometry(); tag=1
    pr=r.przewody(p,w); port=pr[0].port; m=1000
    g.wire(1,1,*[x/m for x in port[0]],*[x/m for x in port[1]],pr[0].srednica/2/m,1,1)
    for x in pr:
        for os in x.osie:
            for a,b in zip(os,os[1:]):
                tag+=1; L=hypot(*(q-s for q,s in zip(a,b))); n=max(1,round(L/40))
                g.wire(tag,n,*[q/m for q in a],*[q/m for q in b],x.srednica/2/m,1,1)
    c.geometry_complete(0); c.set_extended_thin_wire_kernel(False)
    c.gn_card(-1,0,0,0,0,0,0,0); c.ex_card(0,1,1,0,1,0,0,0,0,0); c.fr_card(0,1,f,0)
    kier=(0,0) if kl=="qfh_ramiona" else (90,0)
    c.rp_card(0,1,1,0,0,0,0,*kier,0,0,0,0)
    z=c.get_input_parameters(0).get_impedance()[0]; G=c.get_radiation_pattern(0).get_gain()[0][0]
    s=o.srodek; z0=s.z-(1j*w["X_L"] if kl=="piec_osmych" else 0)
    print(f"{kl:12}{f:6.1f} MHz  nasz {z0:.0f} {s.zysk:.1f} dBi   NEC2 {z:.0f} {G:.1f} dBi")
