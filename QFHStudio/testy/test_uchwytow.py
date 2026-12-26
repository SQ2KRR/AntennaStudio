"""Uchwyty SMA i trasy przewodu: wymiary i błędne dane. Bryły sprawdza bryly_montazu_freecad.py."""

import os
import sys
import unittest
from dataclasses import replace
from math import pi

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from qfh_studio import uchwyty as uch
from qfh_studio.montaz.definicja import WKRETY


class Uchwyty(unittest.TestCase):
    def test_kazde_zlacze_ma_dzialajaca_konstrukcje(self):
        for nazwa in uch.ZLACZA:
            for wkret in WKRETY:
                uch.sprawdz(uch.dla_wkreta(uch.dla_zlacza(uch.Uchwyt(), nazwa), wkret))

    def test_wkrety(self):
        self.assertEqual([WKRETY[w][:2] for w in (2.0, 2.7, 3.0)], [(1.8, 2.3), (2.4, 3.0), (2.7, 3.3)])

    def test_glebokosc_pilota(self):
        self.assertAlmostEqual(uch.Uchwyt(pokrywa=3.0).glebokosc_pilota, 8.0)
        with self.assertRaises(ValueError):
            uch.sprawdz(uch.Uchwyt(konstrukcja=uch.DZIELONY, pokrywa=7.5))

    def test_wkret_nie_przebija_podstawy(self):
        u, uwagi = uch.sprawdz(uch.Uchwyt(konstrukcja=uch.DZIELONY, kolnierz_z=4.0, podwyzszenie=0.5))
        self.assertTrue(uwagi)
        self.assertGreaterEqual(u.podwyzszenie + u.h + u.podstawa, u.glebokosc_pilota + u.margines_dna)

    def test_bledne_dane(self):
        for zmiana in (dict(pilot=2.0), dict(scianka=1.0), dict(kabel=float("nan")), dict(kolnierz_x=-1.0), dict(kat=80.0),
                       dict(kolnierz_x=6.35), dict(konstrukcja=uch.KOLNIERZ), dict(konstrukcja=uch.Z_BOKU, tyl=uch.PLYTKA), dict(na_plasko=2.0),
                       dict(podwyzszenie=0.0, kolnierz_z=4.0, tyl=uch.PLYTKA)):
            with self.assertRaises(ValueError, msg=str(zmiana)):
                uch.sprawdz(replace(uch.Uchwyt(), **zmiana))

    def test_pionowa_plytka_podnosi_zlacze(self):
        u, uwagi = uch.sprawdz(uch.Uchwyt(tyl=uch.PLYTKA_PIONOWA, plytka_szerokosc=40.0))
        self.assertGreater(u.z_osi, 20)
        self.assertTrue(uwagi)


class Trasa(unittest.TestCase):
    def test_punkty(self):
        self.assertEqual(uch.czytaj_punkty("0 0; 40,5 0\n40.5 30 5"), [(0, 0, 0), (40.5, 0, 0), (40.5, 30, 5)])
        self.assertEqual(uch.czytaj_punkty(uch.zapisz_punkty([(0, 0, 0), (1.5, 2, 3)])), [(0, 0, 0), (1.5, 2, 3)])
        for zly in ("0 0", "a b; 1 1", "0; 1", "0 0; inf 1"):
            with self.assertRaises(ValueError, msg=zly):
                uch.czytaj_punkty(zly)

    def test_dlugosc_z_lukiem(self):
        # Dwa odcinki po 40 mm z łukiem 90° o promieniu 10 mm: 30 + 30 + 5π.
        self.assertAlmostEqual(uch.dlugosc_trasy([(0, 0, 0), (40, 0, 0), (40, 40, 0)], 10), 60 + 5 * pi, places=6)

    def test_za_ciasny_luk_i_zawracanie(self):
        for punkty in ([(0, 0, 0), (8, 0, 0), (8, 8, 0)], [(0, 0, 0), (40, 0, 0), (0, 0, 0)], [(0, 0, 0), (0, 0, 0)]):
            with self.assertRaises(ValueError):
                uch.sprawdz_trase(punkty, 12)

    def test_kanal_otwarty_musi_byc_plaski(self):
        with self.assertRaises(ValueError):
            uch.sprawdz_kanal(uch.Kanal(punkty="0 0 0; 40 0 0; 40 40 20"))
        uch.sprawdz_kanal(uch.Kanal(punkty="0 0 0; 40 0 0; 40 40 20", przekroj=uch.RURKA))

    def test_kandydaci_od_najkrotszej(self):
        trasy = uch.kandydaci((0, 0, 0), (80, 0, 0), 12)
        dlugosci = [uch.dlugosc_trasy(t, 12) for t in trasy]
        self.assertEqual(dlugosci, sorted(dlugosci))
        self.assertAlmostEqual(dlugosci[0], 80)


if __name__ == "__main__":
    unittest.main()
