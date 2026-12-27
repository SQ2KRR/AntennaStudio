"""Części pomocnicze i przykład z SDK: poprawne bryły w ustawieniach domyślnych i skrajnych. Uruchamianie jak w sprawdz_konstrukcje.py."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

DOM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DOM))

import FreeCAD  # noqa: F401  uruchamia jądro CAD
from qfh_studio.katalog import katalog, pola, wczytaj, wykonaj


def sprawdz(m, zmiany):
    p = {x.klucz: x.domyslna for x in pola(m)} | {"f": 435.0} | zmiany
    czesci, opis = wykonaj(m, p)
    assert czesci and opis, m["id"]
    for nazwa, bryla, druk in czesci:
        assert bryla.isValid() and (not druk or len(bryla.Solids) == 1), (m["id"], nazwa, zmiany)


with TemporaryDirectory() as roboczy:
    moduly, bledy = katalog(Path(roboczy))
assert not bledy, bledy
WARIANTY = {"obejma": ({}, {"fi": 60, "sruba": 6, "klucz": 10}, {"nakretki": False}), "krzyzak": ({}, {"wys": 0}, {"rurka": 12, "boom": 25, "wys": 25}),
            "izolator": ({}, {"drut": 6}),
            "uchwyt_elementu": ({}, {"boom":4,"drut":1,"sruba":2}, {"ile":2,"boom":6,"rozstaw":16}, {"zatrzask":True,"boom":6}, {"boom":12,"drut":6,"odstep":8}),
            "puszka_wibratora": ({}, {"zatrzask":True}, {"uszczelka":True}, {"przepust_gniazda":6.5,"rozstaw_gniazda":12}, {"dlugosc":65,"szerokosc":55,"wysokosc":35,"drut":8,"kabel":10})}
for klucz, m in moduly.items():
    for zmiany in WARIANTY[klucz]:
        sprawdz(m, zmiany)
    print(klucz, "OK")
sprawdz(wczytaj(DOM / "SDK" / "SZABLON_WSPORNIKA"), {})
print("MODELE OK")
