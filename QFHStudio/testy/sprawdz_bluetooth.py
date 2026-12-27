"""Próba budowy QFH Bluetooth bez czasochłonnego strojenia RF."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import FreeCAD as App
from qfh_studio import obiekty,obliczenia as obl,katalog

granice=katalog.PASMA['Bluetooth']['2,4 GHz']
p=obl.Parametry((obl.pasmo_z_granic(*granice),))
p,_=obl.normalizuj(p)
doc=App.newDocument()
projekt=obiekty.buduj(p)
doc.recompute()
pasma=obiekty.odczytaj(projekt).pasma
assert len(pasma)==1 and (pasma[0].dol,pasma[0].gora)==granice,pasma
bryly=[o.Shape for o in doc.Objects if hasattr(o,'Shape')]
assert bryly and all(not b.isNull() and b.isValid() for b in bryly)
print('BLUETOOTH OK',pasma,len(bryly))
App.closeDocument(doc.Name)
