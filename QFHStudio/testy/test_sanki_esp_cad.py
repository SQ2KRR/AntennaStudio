"""Kontrola sanek NodeMCU z rzeczywistymi wymiarami laminatu (FreeCAD/Part). Bez FreeCAD-a na ścieżce Pythona test jest pomijany."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
try:
    import FreeCAD as App
    from qfh_studio import rura as rr, geometria_rury as geo
    BRAK_FREECAD = False
except ImportError:
    BRAK_FREECAD = True


@unittest.skipIf(BRAK_FREECAD, "brak FreeCAD-a na ścieżce Pythona")
class TestSankiEsp(unittest.TestCase):
    def test_plytka_i_ograniczniki(self):
        r, e = rr.Rura(), rr.ESP
        self.assertAlmostEqual(e.szerokosc, 25.6)
        self.assertAlmostEqual(e.dlugosc, 48.3)
        sanki = geo.sanki_esp(r)
        self.assertTrue(sanki.isValid())
        self.assertEqual(len(sanki.Solids), 1)
        dol = r.dol_plytek + e.wtyk_ipex
        spod = r.plyta_sanek + e.pod_plytka
        laminat = geo._pudlo(-e.szerokosc / 2, e.szerokosc / 2,
                             spod, spod + e.laminat, dol, dol + e.dlugosc)
        for dx, dz in ((0, 0), (0.19, 0), (-0.19, 0), (0, 0.19), (0, -0.19),
                       (0.25, 0), (-0.25, 0), (0, 0.25), (0, -0.25)):
            with self.subTest(dx=dx, dz=dz):
                plytka = laminat.copy()
                plytka.translate(App.Vector(dx, 0, dz))
                objetosc = plytka.common(sanki).Volume
                if max(abs(dx), abs(dz)) < e.luz_zatrzasku:
                    self.assertLess(objetosc, 1e-6)
                else:
                    self.assertGreater(objetosc, 0.01)
        self.assertLess(sanki.common(geo.sanki_gnss(r)).Volume, 1e-6)
        self.assertAlmostEqual(sanki.BoundBox.XLength, 2 * r.polowa_sanek)
        self.assertAlmostEqual(sanki.BoundBox.ZLength, r.dlugosc - 0.6)


if __name__ == "__main__":
    unittest.main()
