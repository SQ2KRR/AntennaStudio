"""Uruchom w FreeCADCmd: test brył, siatek, kolizji i odczytu projektu."""
import sys
import json
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
import FreeCAD as App
import MeshPart
import Part

DOM=Path(__file__).resolve().parent
sys.path.insert(0,str(DOM))
from model import buduj,wymiary,walec_z
manifest=json.loads((DOM/"manifest.json").read_text(encoding="utf-8"))
domyslne={k:v[4] for k,v in manifest["pola"].items()}
warianty=[
    {},
    {"przelot":1},
    {"szer_bomu":12,"wys_bomu":12,"scianka_bomu":1,"element":3,"scianka_elementu":0,"sruba_bomu":3,"odstep":5.5},
    {"szer_bomu":15,"wys_bomu":15,"element":6,"scianka_elementu":1,"sruba_bomu":3,"przelot":1},
    {"szer_bomu":20,"wys_bomu":30,"element":8,"scianka_elementu":1.5,"odstep":10},
    {"szer_bomu":25,"wys_bomu":25,"element":10,"scianka_elementu":1.5,"przelot":1,"sruba_bomu":5},
    {"szer_bomu":30,"wys_bomu":30,"element":12,"scianka_elementu":2,"przelot":1,"sruba_bomu":6,"prowadzenie":0},
    {"szer_bomu":40,"wys_bomu":25,"element":12,"scianka_elementu":2,"sruba_docisku":4,"otwor_wkladki":5.3,"glebokosc_wkladki":7,"odstep":10},
    {"szer_bomu":60,"wys_bomu":60,"element":20,"scianka_elementu":3,"scianka":5,"sruba_bomu":6,"sruba_docisku":5,"otwor_wkladki":7,"glebokosc_wkladki":10,"odstep":25,"prowadzenie":10},
    {"szer_bomu":60,"wys_bomu":60,"element":20,"scianka_elementu":3,"scianka":5,"sruba_bomu":6,"przelot":1,"odstep":25,"prowadzenie":10},
    {"szer_bomu":12,"wys_bomu":20,"element":2,"scianka_elementu":0,"sruba_bomu":3,"sruba_docisku":3,"odstep":8,"luz_elementu":0.1},
    {"podglad":0},
    {"luz_bomu":0,"luz_elementu":0},
    {"luz_bomu":2,"luz_elementu":1,"odstep":8},
]
for i,e in enumerate(warianty,1):
    p={**domyslne,**e}
    w=wymiary(p)
    cz,opis=buduj(p)
    assert len(cz)==(4 if p["podglad"] else 2) and len(opis)>=6
    for nazwa,b,druk in cz:
        assert b.isValid() and len(b.Solids)==1 and b.Volume>0,(i,nazwa)
        if druk:
            mesh=MeshPart.meshFromShape(Shape=b,LinearDeflection=0.07,AngularDeflection=0.15,Relative=False)
            assert mesh.isSolid() and abs(mesh.Volume/b.Volume-1)<0.04,(i,nazwa,"siatka")
    for a,b in combinations(cz,2):
        assert a[1].common(b[1]).Volume<0.02,(i,a[0],b[0],"kolizja")
    # Śruby nie przecinają izolowanego elementu; w centralnym przechodzą przez wszystkie cztery części.
    if p["podglad"]:
        if p["przelot"]:
            os=walec_z(p["sruba_bomu"],0,0,-p["wys_bomu"]-1,w["gora"]+1)
            assert all(b.common(os).Volume<0.02 for _,b,_ in cz),(i,"otwór centralny")
        else:
            for x in w["x_bom"]:
                os=walec_z(p["sruba_bomu"],x,0,-p["wys_bomu"]-1,w["gr_flanszy"]+5)
                assert cz[0][1].common(os).Volume<0.02 and cz[2][1].common(os).Volume<0.02 and cz[3][1].common(os).Volume<0.02
    print(f"{i:02} OK: {p['szer_bomu']}x{p['wys_bomu']}, Ø{p['element']}, {'przelot' if p['przelot'] else 'izolowany'}",flush=True)

for e in (
    {"element":3,"scianka_elementu":1,"przelot":1},
    {"element":4,"scianka_elementu":2},
    {"szer_bomu":10,"scianka_bomu":5},
    {"odstep":2.5,"scianka":3},
    {"element":3,"scianka_elementu":0,"odstep":4,"glebokosc_wkladki":10},
    {"element":float("nan")},
):
    try:
        buduj({**domyslne,**e})
    except ValueError:
        pass
    else:
        raise AssertionError(("Nie odrzucono",e))
print("6/6 niedozwolonych nastaw odrzucono",flush=True)
print("14/14 geometrie i siatki OK",flush=True)
