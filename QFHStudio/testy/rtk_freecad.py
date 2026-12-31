"""Uruchom w środowisku Pythona FreeCAD z katalogiem dodatku na ścieżce."""
from pathlib import Path
import FreeCAD
from qfh_studio import projekt_json as j, obiekty as b, siatka

for numer, srednica in ((95,47.5892),(100,50.),(105,52.4108)):
    plik = Path(__file__).resolve().parents[1]/"qfh_studio"/"wzorce"/f"RTK_{numer}.json"
    p,m,s = j.wczytaj(plik.read_text(encoding="utf-8"))
    assert j.pomiar(p)[0] == srednica
    assert j.pomiar(j.wczytaj(j.zapisz(p,m,s))[0]) == j.pomiar(p)
    dokument = FreeCAD.newDocument("ProbaRTK")
    try:
        projekt = b.buduj(p,m,s)
        bryly = {c.Rodzaj:b.ksztalt_czesci(c) for c in b.czesci(projekt)}
        for nazwa in ("walec","podstawa","komora","oslona","uszczelka_oslony"):
            ksztalt = bryly[nazwa]
            assert ksztalt.isValid() and len(ksztalt.Solids)==1
            model = siatka.szczelna(ksztalt)
            assert model.isSolid() and not model.hasSelfIntersections()
        assert bryly["walec"].common(bryly["podstawa"]).Volume < 1e-5
    finally:
        FreeCAD.closeDocument(dokument.Name)
