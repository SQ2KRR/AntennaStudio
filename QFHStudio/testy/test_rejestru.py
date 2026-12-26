"""Każdy wzór w rejestrze ma komplet danych i test, który naprawdę istnieje."""

import os
import sys
import unittest
from dataclasses import asdict

KATALOG = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(KATALOG), KATALOG]

import test_montazu
import test_obliczen
import test_wifi
from qfh_studio import obliczenia as obl, rejestr, wifi


class Rejestr(unittest.TestCase):
    def test_zadne_pole_nie_jest_puste(self):
        for m in rejestr.MODELE:
            self.assertFalse([pole for pole, wartosc in asdict(m).items() if not wartosc.strip()], m.klucz)

    def test_podany_test_istnieje(self):
        for m in rejestr.MODELE:
            klasa, metoda = m.test.split(".")
            moduly = test_obliczen, test_wifi, test_montazu
            self.assertTrue(any(hasattr(getattr(modul, klasa, None), metoda) for modul in moduly), m.test)

    def test_kazda_antena_ma_swoje_modele(self):
        for topologia in obl.TOPOLOGIE:
            p = test_obliczen.antena((1575.42,), topologia=topologia)
            self.assertIn(rejestr.WEDLUG_KLUCZA["mom"], rejestr.uzyte(p))
            self.assertGreaterEqual(len(rejestr.uzyte(p)), 2)

    def test_anteny_wifi_nie_uzywaja_wzorow_qfh(self):
        for topologia in wifi.TOPOLOGIE:
            klucze = {m.klucz for m in rejestr.uzyte_wifi(wifi.domyslna(topologia))}
            self.assertFalse(klucze & {"petla", "coppens", "keen_geometria", "keen_pasmo", "kraus"})


if __name__ == "__main__":
    unittest.main()
