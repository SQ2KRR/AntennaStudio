"""Obudowa rurowa: wymiary i sprawdzanie, bez FreeCAD-a."""

import sys
import unittest
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from qfh_studio import rura as rr


class TestKonca(unittest.TestCase):
    def test_definicja_wraca_z_json(self):
        k = rr.Koniec(promien_wewn=33.0, scianka=3.6)
        self.assertEqual(rr.koniec_z_json(rr.koniec_do_json(k)), k)

    def test_pusta_definicja_to_domyslna(self):
        self.assertEqual(rr.koniec_z_json(""), rr.Koniec())

    def test_uszkodzona_definicja_ma_czytelny_blad(self):
        for zly in ("{", "[]", '{"format": "inny"}', rr.koniec_do_json(rr.Koniec()).replace('"1.0"', '"9.0"'),
                    rr.koniec_do_json(rr.Koniec()).replace("29.5", "null"), rr.koniec_do_json(rr.Koniec()).replace("29.5", "-3")):
            with self.assertRaises(ValueError):
                rr.koniec_z_json(zly)

    def test_uszczelka_miesci_sie_w_rowku_po_scisnieciu(self):
        k = rr.Koniec()
        (od, do, glebokosc), (u_od, u_do, wysokosc) = k.rowek, k.uszczelka
        self.assertTrue(od < u_od < u_do < do)
        wypelnienie = (u_do ** 2 - u_od ** 2) * wysokosc / ((do ** 2 - od ** 2) * glebokosc)
        self.assertLess(wypelnienie, 0.95)
        self.assertAlmostEqual(1 - glebokosc / wysokosc, 0.25)

    def test_wkret_nie_przebija_rowka_ani_ucha(self):
        k = rr.Koniec()
        self.assertGreater(k.promien_srub - k.pilot / 2 - k.rowek[1], 2.0)
        self.assertGreater(k.promien_ucha - k.pilot / 2, 2.0)
        self.assertGreater(k.promien_obreczy, k.rowek[1] + 1.5)


class TestRury(unittest.TestCase):
    def test_domyslna_nie_wymaga_poprawek(self):
        self.assertEqual(rr.sprawdz(rr.Rura()), (rr.Rura(), ()))

    def test_za_ciasna_rura(self):
        with self.assertRaisesRegex(ValueError, "nie mieszczą"):
            rr.sprawdz(rr.Rura(promien_wewn=27.0))

    def test_za_krotka_rura_wydluza_sie(self):
        r, uwagi = rr.sprawdz(rr.Rura(dlugosc=60, siodlo=False))
        self.assertGreaterEqual(r.dlugosc, rr.potrzebna_dlugosc(r))
        self.assertTrue(uwagi)

    def test_siodlo_nie_wchodzi_w_dlawik(self):
        r, uwagi = rr.sprawdz(rr.Rura(wysokosc_siodla=41))
        self.assertGreater(r.wysokosc_siodla, 41)
        self.assertIn("Siodło", uwagi[0])

    def test_dlawik_pod_plytkami(self):
        for wysokosc in (5, 33):
            with self.assertRaisesRegex(ValueError, "Dławik"):
                rr.sprawdz(rr.Rura(wysokosc_dlawika=wysokosc))
        with self.assertRaisesRegex(ValueError, "Nieznany"):
            rr.sprawdz(rr.Rura(dlawik="PG99"))

    def test_kazdy_dlawik_miesci_sie_w_domyslnej_rurze(self):
        for nazwa in rr.DLAWIKI:
            rr.sprawdz(rr.Rura(dlawik=nazwa))

    def test_liczby_spoza_zakresu(self):
        for zla in (float("nan"), float("inf"), -1.0):
            with self.assertRaises(ValueError):
                rr.sprawdz(replace(rr.Rura(), dlugosc=zla))


if __name__ == "__main__":
    unittest.main()
