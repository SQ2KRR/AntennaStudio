"""Próba rzeczywistego zapisu, ponownego otwarcia i eksportu drukowanych nowych części."""
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import FreeCAD as App
import Mesh
from qfh_studio import konstrukcje as k, projekt_modulu as pm
from qfh_studio.konstrukcje import zapis

r=k.RODZINY["yagi"]
p=k.uzupelnij(r,dict(dol=2400,gora=2483.5,nosnik="rurka_izol",boom=8,scianka_rurki=1,obejmy_n="dzielone",pokrycie_w="tpu",dobierz=False))
w,d,o=k.policz(r,p)
q=k.zloz(r,p,w,d)
with tempfile.TemporaryDirectory() as temp:
    folder=Path(temp)
    grupa=pm.zapisz(zapis.do_slownika(r,p,w,d,o),r.NAZWA,q.czesci,[])
    nazwa=grupa.Name
    grupa.Document.saveAs(str(folder/"model.FCStd"))
    App.closeDocument(grupa.Document.Name)
    doc=App.openDocument(str(folder/"model.FCStd"))
    grupa=doc.getObject(nazwa)
    r2,p2,w2,d2,o2=zapis.ze_slownika(pm.odczytaj(grupa))
    assert p2["obejmy_n"]=="dzielone" and p2["pokrycie_w"]=="tpu" and r2.KLUCZ==r.KLUCZ
    assert any(o.Nazwa=="Uszczelka pokrywy TPU" for o in pm.drukowane(grupa))
    assert any(o.Nazwa.startswith("Dolna obejma ") for o in pm.drukowane(grupa))
    assert not any(o.Nazwa=="Nośnik" or o.Nazwa.startswith("Śruba nylonowa") for o in pm.drukowane(grupa))
    pliki=pm.eksportuj_stl(grupa,folder)
    assert pliki and all(Mesh.Mesh(plik).isSolid() for plik in pliki)
    pliki_3mf=pm.eksportuj_3mf(grupa,folder)
    assert len(pliki_3mf)==2 and "uszczelki_TPU" in pliki_3mf[1]
    for plik in pliki_3mf:
        with ZipFile(plik) as z:
            assert z.testzip() is None and "3D/3dmodel.model" in z.namelist()
    assert len(pm.eksportuj_step(grupa,folder))==1
    App.closeDocument(doc.Name)
    print("ZAPIS, STL, 3MF, STEP OK",len(pliki),flush=True)
