"""Połączenie szkieletu z talerzem i profile konstrukcji: wymiary, odmowy z powodem i brak cichych zmian.

Same liczby i sprawdzenie projektu, bez budowy brył. Bryły sprawdza testy/polaczenia_freecad.py.
"""
import os
import sys
import unittest
from dataclasses import replace
from math import pi
from pathlib import Path

DODATEK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(DODATEK))
os.environ.setdefault("SQ2KRR_JEZYK", "pl")

try:
    from qfh_studio import mechanika as mech, obiekty, obliczenia as obl, profile, projekt_json as pj, teren
    BRAK_FREECAD = False
except ImportError:
    BRAK_FREECAD = True


def wzorzec(nazwa):
    return pj.wczytaj((DODATEK / "qfh_studio" / "wzorce" / f"{nazwa}.json").read_text(encoding="utf-8"))


@unittest.skipIf(BRAK_FREECAD, "brak FreeCAD-a na ścieżce Pythona")
class Wymiary(unittest.TestCase):
    def test_cztery_konstrukcje_wynikaja_z_pol_i_wracaja_do_nich(self):
        m = mech.Mechanika()
        for rodzaj in teren.KONSTRUKCJE:
            with self.subTest(rodzaj=rodzaj):
                self.assertEqual(teren.konstrukcja(replace(m, **teren.pola_konstrukcji(rodzaj, 24))), rodzaj)
        self.assertEqual(teren.pola_konstrukcji(teren.GWINT, 24)["stopka_m"], 24)
        self.assertEqual(teren.pola_konstrukcji(teren.WSUWANA, 24)["stopka_m"], 0)

    def test_tabela_gwintow_ma_m10_i_m12(self):
        self.assertEqual((teren.ROZMIARY[10], teren.ROZMIARY[12], teren.ROZMIARY[20]), (1.0, 1.5, 1.5))

    def test_scianki_przy_rowku_oringu(self):
        """Między rowkiem a gwintem i między rowkiem a brzegiem kołnierza zostaje co najmniej OBOK_ROWKA, także przy największym luzie."""
        szerokosc, _ = teren.ROWEK
        for d in teren.ROZMIARY:
            with self.subTest(gwint=d):
                wewn, sznur = teren.oring(d)
                srodek = (wewn + sznur) / 2
                od_gwintu = srodek - szerokosc / 2 - (d + teren.LUZ_MAX) / 2
                od_brzegu = teren.promien_kolnierza(d) - (srodek + szerokosc / 2)
                self.assertGreaterEqual(od_gwintu, teren.OBOK_ROWKA)
                self.assertGreaterEqual(od_brzegu, teren.OBOK_ROWKA - 1e-9)

    def test_scisk_i_wypelnienie_rowka(self):
        szerokosc, glebokosc = teren.ROWEK
        scisk = 1 - glebokosc / teren.SZNUR_ORINGU
        wypelnienie = pi * (teren.SZNUR_ORINGU / 2) ** 2 / (szerokosc * glebokosc)
        self.assertAlmostEqual(scisk, 0.20)
        self.assertLess(wypelnienie, 0.85)      # sznur ma się gdzie rozpłynąć na boki

    def test_m20_z_nakretka_ma_wymiary_z_dokumentu(self):
        m = replace(mech.Mechanika(), stopka_m=20, obrotowa=True)
        gwint, _, _, kanal = teren.wymiary(m)
        self.assertEqual((gwint.srednica, gwint.skok, 2 * kanal), (20, 1.5, 12.0))
        self.assertAlmostEqual(teren.dlugosc_trzpienia(m, 11.0), 20.0)                    # przez talerz 11 mm i nakrętkę
        self.assertAlmostEqual(teren.ZWOJE_NAKRETKI * gwint.skok, 7.5)
        self.assertAlmostEqual(teren.dlugosc_trzpienia(replace(m, obrotowa=False), 11.0), 12.0)     # 8 zwojów


@unittest.skipIf(BRAK_FREECAD, "brak FreeCAD-a na ścieżce Pythona")
class Sprawdzenie(unittest.TestCase):
    def odmowa(self, p, m):
        with self.assertRaises(ValueError) as zlapany:
            obiekty.przygotuj(p, m)
        return str(zlapany.exception)

    def test_wzorce_daja_sie_przygotowac_i_zachowuja_gwint(self):
        for nazwa in ("RTK_95", "RTK_100", "RTK_105", "Teren_95", "Teren_100", "Teren_105"):
            with self.subTest(wzorzec=nazwa):
                p, m, _ = wzorzec(nazwa)
                gotowe = obiekty.przygotuj(p, m)[1]
                self.assertEqual((m.stopka_m, gotowe.stopka_m), (20, 20))

    def test_gwintu_nie_zmienia_zadna_odmowa(self):
        """Zestaw, którego nie da się zbudować, jest odrzucany. Program nie podmienia rozmiaru po cichu."""
        p, m, _ = wzorzec("RTK_100")
        for d in teren.ROZMIARY:
            try:
                self.assertEqual(obiekty.przygotuj(p, replace(m, stopka_m=d))[1].stopka_m, d)
            except ValueError as blad:
                self.assertIn(f"M{d}", str(blad))

    def test_powody_odmowy(self):
        p, m, _ = wzorzec("RTK_100")
        t = wzorzec("Teren_100")[1]
        self.assertIn("Kołnierz", self.odmowa(p, replace(m, stopka_m=36)))
        self.assertIn("kabel", self.odmowa(p, replace(m, stopka_m=10)))
        self.assertIn("M16, M20 i M24", self.odmowa(p, replace(t, stopka_m=12)))
        self.assertIn("nie jest w tabeli", self.odmowa(p, replace(m, stopka_m=22)))
        self.assertIn("jednej bryle", self.odmowa(p, replace(m, jednoczesciowa=True)))
        self.assertIn("komorę", self.odmowa(p, replace(t, uszczelniona_komora=False)))
        self.assertIn("gwintu trzpienia", self.odmowa(p, replace(t, stopka_m=0)))
        self.assertIn("forma bez podziału", self.odmowa(replace(p, segmenty=2), m))
        self.assertIn("osłona", self.odmowa(p, replace(m, oslona=False)))
        self.assertIn("Luz gwintu", self.odmowa(p, replace(m, luz_stopki=0.9)))
        self.assertIn("Profil konstrukcji", self.odmowa(p, replace(m, teren=5)))

    def test_komora_terenowa_wymienia_wszystkie_braki(self):
        p, t, _ = wzorzec("Teren_100")
        komunikat = self.odmowa(p, replace(t, slupki=True, mocowanie=mech.BRAK, obrotowa=False))
        self.assertIn("bez słupków", komunikat)
        self.assertIn("gwintem wewnętrznym", komunikat)

    def test_podniesiona_komora_trafia_do_uwag(self):
        p, t, _ = wzorzec("Teren_100")
        _, gotowe, uwagi = obiekty.przygotuj(p, replace(t, komora_wysokosc=20.0))
        self.assertEqual(gotowe.komora_wysokosc, obiekty.KOMORA_TERENOWA)
        self.assertTrue(any("36 mm" in u and "20 mm" in u for u in uwagi), uwagi)

    def test_wpisane_i_wykonane(self):
        p, t, _ = wzorzec("Teren_100")
        niska = replace(t, komora_wysokosc=20.0)
        gotowe_p, gotowe_m, _ = obiekty.przygotuj(p, niska)
        dobrane, uwagi = obiekty.zmiany(obl.normalizuj(p)[0], niska, gotowe_p, gotowe_m)
        self.assertTrue(any(x.startswith("antena.stopka = ") for x in dobrane), dobrane)
        self.assertEqual(len(uwagi), 1)
        self.assertIn("mechanika.komora_wysokosc: 20 → 36", uwagi[0])
        # Projekt, który niczego nie wymusza, nie ma czego zgłaszać.
        self.assertEqual(obiekty.zmiany(gotowe_p, gotowe_m, gotowe_p, gotowe_m), ([], ()))

    def test_wzorce_nie_sa_poprawiane_przy_budowie(self):
        for nazwa in ("RTK_100", "Teren_100"):
            with self.subTest(wzorzec=nazwa):
                p, m, _ = wzorzec(nazwa)
                gotowe_p, gotowe_m, _ = obiekty.przygotuj(p, m)
                self.assertEqual(obiekty.zmiany(obl.normalizuj(p)[0], m, gotowe_p, gotowe_m)[1], ())


@unittest.skipIf(BRAK_FREECAD, "brak FreeCAD-a na ścieżce Pythona")
class Profile(unittest.TestCase):
    def test_kazdy_kolejny_profil_jest_co_najmniej_tak_gruby(self):
        for nazwa, tabela in (("QFH", profile.QFH), ("uchwyt", profile.UCHWYT), ("kanał", profile.KANAL), ("rura", profile.RURA)):
            for pole, wartosci in tabela.items():
                with self.subTest(tabela=nazwa, pole=pole):
                    self.assertEqual(len(wartosci), len(profile.NAZWY))
                    self.assertEqual(list(wartosci), sorted(wartosci))

    def test_wzorce_rtk_maja_wymiary_profilu_pancernego(self):
        for nazwa in ("RTK_100", "Teren_100"):
            p, m, _ = wzorzec(nazwa)
            self.assertEqual(m.teren, profile.PANCERNA)
            self.assertEqual((p.scianka, p.rura_scianka, m.oslona_scianka),
                             tuple(profile.QFH[pole][profile.PANCERNA] for pole in ("scianka", "rura_scianka", "oslona_scianka")))

    def test_scianka_rury(self):
        p, _, _ = wzorzec("RTK_100")
        uklad = obl.uloz(obl.normalizuj(p)[0])
        self.assertAlmostEqual(obl.scianka_rury(p, uklad), 3.0)
        self.assertAlmostEqual(obl.scianka_rury(replace(p, rura_scianka=0.0), uklad), 2.0)      # jak w 11.0
        self.assertGreater(uklad.promien_rury - obl.scianka_rury(p, uklad), p.kabel / 2)         # kabel nadal się mieści


if __name__ == "__main__":
    unittest.main()
