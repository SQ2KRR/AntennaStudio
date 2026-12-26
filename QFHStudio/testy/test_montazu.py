"""Wspólna definicja złącza: zapis, odczyt, odrzucanie błędnych plików i zgodność stron. Bez FreeCAD-a."""

import json
import os
import sys
import unittest
from dataclasses import replace
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from qfh_studio.montaz import definicja as d


class Definicja(unittest.TestCase):
    def test_zapis_i_odczyt(self):
        for z in (d.Zlacze(), d.Zlacze(montaz=d.WKRECANY, rozmiar="G 3/4"), d.Zlacze(d.KOLNIERZ_2), d.Zlacze(d.KOLNIERZ_4, wkret=2.0),
                  d.Zlacze(d.BAGNET), d.Zlacze(d.OBEJMA, zazebienie=25)):
            self.assertEqual(d.z_json(d.do_json(z)), z)

    def test_odrzuca_obce_pliki(self):
        dobry = json.loads(d.do_json(d.Zlacze()))
        for zmiana in ({"format": "inny"}, {"wersja": "2.0"}, {"jednostki": "cal"}, {"zlacze": None},
                       {"zlacze": {**dobry["zlacze"], "kolor": "czerwony"}}, {"zlacze": {**dobry["zlacze"], "rozmiar": "NPT 1/2"}},
                       {"zlacze": {**dobry["zlacze"], "scianka": "gruba"}}, {"zlacze": {**dobry["zlacze"], "luz_promieniowy": float("nan")}},
                       {"pochodne": {**dobry["pochodne"], "promien_otworu": 12.0}}):
            with self.assertRaises(d.BladDefinicji, msg=str(zmiana)):
                d.z_json(json.dumps({**dobry, **zmiana}))
        with self.assertRaises(d.BladDefinicji):
            d.z_json("to nie json")

    def test_nowsza_wersja_podrzedna_przechodzi(self):
        dane = json.loads(d.do_json(d.Zlacze()))
        self.assertEqual(d.z_json(json.dumps({**dane, "wersja": "1.7"})), d.Zlacze())

    def test_wymiary_gwintu_zgodne_z_norma(self):
        with mock.patch.dict(sys.modules, FreeCAD=mock.Mock(), Part=mock.Mock()):
            from qfh_studio.montaz import gwinty
        for rozmiar, (srednica, skok, zarys) in d.ROZMIARY.items():
            g = gwinty.GWINTY[rozmiar]
            self.assertAlmostEqual(g.srednica, srednica, places=3)
            self.assertAlmostEqual(g.skok, skok, places=3)
        self.assertAlmostEqual(d.ROZMIARY["G 1/2"][0] - 2 * d.ROZMIARY["G 1/2"][2], 18.631, places=2)

    def test_zla_sciana_przy_kanale(self):
        bledy, _ = d.uwagi(d.Zlacze(kanal=17.0))
        self.assertTrue(bledy)

    def test_wtyczka_wieksza_od_kanalu_to_ostrzezenie(self):
        bledy, ostrzezenia = d.uwagi(d.Zlacze(kanal=8.0))
        self.assertFalse(bledy)
        self.assertTrue(any("wtyczka" in o for o in ostrzezenia))

    def test_niezgodnosci(self):
        z = d.Zlacze()
        self.assertEqual(d.niezgodnosci(z, z), [])
        self.assertEqual(d.niezgodnosci(z, replace(z, scianka=2.4)), [])      # dłuższy gwint sięgnie przez cieńszą ściankę
        for inna in (replace(z, rozmiar="G 3/4"), replace(z, montaz=d.WKRECANY), replace(z, scianka=5.0), replace(z, luz_promieniowy=0.1),
                     d.Zlacze(d.BAGNET), replace(z, kanal=2.0)):
            self.assertTrue(d.niezgodnosci(z, inna), inna)

    def test_gwint_bspp_nie_jest_npt(self):
        self.assertNotAlmostEqual(d.ROZMIARY["G 1/2"][0], 21.336, places=1)
        self.assertFalse(any("NPT" in n for n in d.ROZMIARY))


if __name__ == "__main__":
    unittest.main()
