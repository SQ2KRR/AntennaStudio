"""Regresja utraty położenia części podczas lustrzanego odbicia w FreeCAD 1.0."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import FreeCAD as App
import Part
from qfh_studio import geometria_krzywych as geo, krzywe, obliczenia as obl
from qfh_studio.odbicie import odbij_x

bryla = Part.makeBox(1,2,3)
bryla.rotate(App.Vector(),App.Vector(0,0,1),90)
bryla.translate(App.Vector(10,20,30))
srodek = odbij_x(bryla).CenterOfMass
assert (srodek-App.Vector(-9,20.5,31.5)).Length < 1e-6
for ustawienia in ({},dict(ramiona=4,zwoje=1.0,kat=18.0),dict(stozek=0.7,zwoje=4.0)):
    p = obl.Parametry((obl.Pasmo(1584.5,51),),topologia=obl.HELISA,prawoskretna=False,krzywa=krzywe.Krzywa(**ustawienia))
    p = obl.normalizuj(p)[0]
    a,b = (geo.plyta_krzyzaka(p,i) for i in (0,1))
    stopa = geo.stopa(p)
    v = a.common(b).Volume+a.common(stopa).Volume+b.common(stopa).Volume
    print(ustawienia,v,flush=True)
    assert abs(v)<0.001
print('ODBICIE OK')
