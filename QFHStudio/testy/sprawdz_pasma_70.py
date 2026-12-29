"""Porównanie teorii z dostrojeniem; nie pomiar sprzętu."""
from qfh_studio import konstrukcje as k
for typ,f,drut,ref in [
    ("moxon",433.5,2,"s59ekl_433"),("dipol",435,2,"rsgb_435"),
    ("delta",145.15,2,"pd8jo_145"),("delta",435,1,"pd8jo_145"),
    ("gp",435,1.6,"m0ukd_gp"),("gp",2400,1,"m0ukd_gp")]:
    r=k.RODZINY[typ]
    p=k.uzupelnij(r,{x.klucz:x.domyslna for x in k.pola_nowego_projektu(r,f)}|
        dict(dol=f*.995,gora=f*1.005,drut=drut,dobierz=True)|{"wzorzec_"+typ:ref})
    w,d,o=k.policz(r,p)
    print(typ,f,d.klucz,"SWR max",round(max(x.swr for x in o.pasmo),3),
          "zysk",round(o.srodek.zysk,3),"zmiana odbicia",round(o.zmiana_odbicia,4),
          "wymiary",w,flush=True)
