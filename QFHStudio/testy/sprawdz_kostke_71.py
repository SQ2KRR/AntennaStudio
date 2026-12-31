"""Próba dostępności fabrycznej kostki, FCStd i eksportu (FreeCADCmd)."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from xml.etree import ElementTree as ET

import FreeCAD as App
import Mesh

DOM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DOM))
from qfh_studio import katalog, projekt_modulu as pm

with TemporaryDirectory() as tmp:
    dom = Path(tmp)
    moduly, bledy = katalog.katalog(dom)
    assert not bledy and len(moduly) == 11
    m = moduly["uchwyt_profilu_anteny"]
    assert m["folder"].is_relative_to(katalog.FABRYKA)
    for wariant in (False, True):
        eksport = dom / str(wariant)
        eksport.mkdir()
        p = {x.klucz: x.domyslna for x in katalog.pola(m)}
        p.update(przelot=wariant, f=435.0)
        cz, opis = katalog.wykonaj(m, p)
        dane = {"id":m["id"], "modul":m["wersja"], "p":p}
        grupa = pm.zapisz(dane, m["nazwa"], pm.z_krotek(cz), opis)
        doc = grupa.Document
        nazwa = grupa.Name
        fn = eksport / "kostka.FCStd"
        doc.saveAs(str(fn))
        App.closeDocument(doc.Name)
        doc = App.openDocument(str(fn))
        grupa = doc.getObject(nazwa)
        assert all(pm.odczytaj(grupa)[k] == v for k,v in dane.items())
        assert len(grupa.Wytworzone) == 4 and len(pm.drukowane(grupa)) == 2
        stl = pm.eksportuj_stl(grupa, eksport)
        assert len(stl) == 2 and all(Mesh.Mesh(f).isSolid() for f in stl)
        mf = pm.eksportuj_3mf(grupa, eksport)
        assert len(mf) == 1
        with ZipFile(mf[0]) as z:
            assert z.testzip() is None
            model = ET.fromstring(z.read("3D/3dmodel.model"))
            assert len(model.findall(".//{*}mesh")) == 2
        App.closeDocument(doc.Name)
        print("FCStd, STL, 3MF OK:", wariant, flush=True)
print("KOSTKA WBUDOWANA OK", flush=True)
