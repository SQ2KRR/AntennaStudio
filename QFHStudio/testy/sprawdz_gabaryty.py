"""Uruchom w freecadcmd. Pomiary gotowych kształtów i zapis etykiety pasma."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import FreeCAD as App
from qfh_studio import gabaryty as g,obiekty,obliczenia as obl,mechanika as mech,informacje
from types import SimpleNamespace
d=App.newDocument()
p=obl.Parametry((obl.pasmo_z_granic(2400,2483.5),),szkielet=obl.SKRZYDLA)
a=obiekty.buduj(obl.normalizuj(p)[0],mech.Mechanika(szablony=True))
d.recompute()
model,druk=g.pomiar(a)
print(g.rozmiar(model),druk,flush=True)
assert len(druk)==3 and max(model)<150
assert g.ocena((45,22,10),(30,50,12)).startswith('Obróć')
assert g.ocena((45,22,10),(50,50,9)).startswith('Poza')
assert g.ocena((45,22,10),(45,22,10))=='OK'
assert all(g.ocena(w,(220,220,220))=='OK' for _,w in druk)
for c in obiekty.drukowane(a):
    w=g.wymiary(g.ramka(obiekty.bryla_do_druku(c)))
    siatka=g.wymiary(obiekty.siatka_do_druku(c).BoundBox)
    assert max(abs(x-y) for x,y in zip(w,siatka))<0.25,(w,siatka)
print('GABARYTY OK',flush=True)
srednica=g.srednica_qfh(a)
print('Średnica',srednica,flush=True)
assert 10<srednica<50
from unittest.mock import patch
with patch.object(informacje,'odswiez',return_value=('Bluetooth','2,4 GHz')):
    informacje.zapisz(SimpleNamespace(projekt=a))
nazwa=a.Name
with TemporaryDirectory() as tmp:
    plik=str(Path(tmp)/'radio.FCStd')
    d.saveAs(plik)
    App.closeDocument(d.Name)
    d=App.openDocument(plik)
    a=d.getObject(nazwa)
    assert a.ZastosowanieAS=='Bluetooth' and a.PasmoAS=='2,4 GHz'
    App.closeDocument(d.Name)
print('ZAPIS PASMA OK',flush=True)
