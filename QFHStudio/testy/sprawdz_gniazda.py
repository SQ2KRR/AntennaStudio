"""Gniazda w puszce pod QFH, helisą i dipolem Wi-Fi: poprawne bryły i brak kolizji. Uruchamianie jak w sprawdz_konstrukcje.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from qfh_studio import geometria_wifi as gw, mechanika as mech, obliczenia as obl, wifi
from qfh_studio.konstrukcje.zlacza import GNIAZDA

NAJWIEKSZA_KOLIZJA = 0.05   # mm³
QFH = obl.normalizuj(obl.Parametry((obl.pasmo_z_granic(1559, 1610),)))[0]
DWIE = obl.normalizuj(obl.Parametry((obl.pasmo_z_granic(1559, 1610), obl.pasmo_z_granic(1164, 1215))))[0]
HELISA = obl.normalizuj(obl.Parametry((obl.pasmo_z_granic(2400, 2483.5),), topologia=obl.HELISA))[0]
OBRYSY = {"QFH": mech.obrys_anteny(QFH), "dwie QFH": mech.obrys_anteny(DWIE), "helisa": mech.obrys_anteny(HELISA),
          "dipol Wi-Fi": gw.obrys(wifi.domyslna(wifi.DIPOL))}


def sprawdz(nazwa, o, m):
    m, _ = mech.normalizuj(m, o)
    puszka, zlacze = mech.komora(m, o), mech.gniazda(m, o)
    assert puszka.isValid() and len(puszka.Solids) == 1, (nazwa, m.gniazdo_typ, "puszka")
    assert len(zlacze.Solids) == o.kable, (nazwa, m.gniazdo_typ, "liczba gniazd")
    wspolna = puszka.common(zlacze).Volume
    assert wspolna < NAJWIEKSZA_KOLIZJA, (nazwa, m.gniazdo_typ, m.mocowanie, wspolna)
    assert mech.podstawa(m, o).common(zlacze).Volume < NAJWIEKSZA_KOLIZJA, (nazwa, m.gniazdo_typ, "podstawa")
    # Kabel ma dojść od środka: jego koniec jest wewnątrz puszki, a gniazdo wystaje na zewnątrz.
    if m.mocowanie == mech.BRAK:
        assert mech.przewody(m, o).BoundBox.XMax < puszka.BoundBox.XMax < zlacze.BoundBox.XMax, (nazwa, m.gniazdo_typ, "położenie")


for nazwa, o in OBRYSY.items():
    for typ in GNIAZDA:
        for slupki in (False, True):
            for mocowanie in (mech.BRAK, mech.OBEJMA, mech.ZLACZE):
                sprawdz(nazwa, o, mech.Mechanika(komora=True, gniazdo_sma=True, gniazdo_typ=typ, slupki=slupki, mocowanie=mocowanie))
    print(nazwa, "gniazda OK", flush=True)
print("GNIAZDA OK", flush=True)
