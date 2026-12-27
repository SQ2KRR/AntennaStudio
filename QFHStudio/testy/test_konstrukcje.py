"""Teoria i silnik konstrukcji wobec liczb z literatury. Bez FreeCAD-a."""

import json
import unittest
from math import sqrt

from qfh_studio import katalog, konstrukcje as k
from qfh_studio.konstrukcje import rf, teoria, zapis
from qfh_studio.konstrukcje.podstawy import ZRODLA, Przewod, fala
from qfh_studio.konstrukcje.pretowe import NBS


def policz(klucz, dol, gora, **zmiany):
    r = k.RODZINY[klucz]
    p = k.uzupelnij(r, {"dol": dol, "gora": gora, **zmiany})
    return r, p, *k.policz(r, p)


class Literatura(unittest.TestCase):
    def test_dipol_polfalowy(self):
        """73 + j42,5 Ω i 2,15 dBi dla sinusoidalnego prądu. Prawdziwy cienki drut ma opór o kilka omów większy."""
        f, l = 300.0, fala(300.0) / 2
        os = tuple(((0.0, zn * 1.0, 0.0), (0.0, zn * l / 2, 0.0)) for zn in (1, -1))
        # Bardzo cienki drut ma stromą reaktancję, więc zwykła siatka myliłaby się tu o 10 Ω.
        u = rf.Uklad([Przewod("W", "", os, 0.02, ((0.0, -1.0, 0.0), (0.0, 1.0, 0.0)))], f, gestosc=132)
        z = 1 / u.admitancja(f)[0, 0]
        self.assertAlmostEqual(z.real, 73.1, delta=6)
        self.assertAlmostEqual(z.imag, 42.5, delta=6)
        i = u.prady(f)
        self.assertAlmostEqual(u.zysk(f, i, i[u.model.wejscia[0]].real / 2, (1, 0, 0)), 2.15, delta=0.05)

    def test_yagi_z_tabeli_nbs(self):
        """Zysk wymiarów z NBS TN 688 bez strojenia ma być blisko pomiaru z tej samej tabeli (400 MHz, drut 0,0085 λ)."""
        r = k.RODZINY["yagi"]
        for ile, (*_, pomiar) in NBS.items():
            p = k.uzupelnij(r, {"dol": 400.0, "gora": 400.0, "ile": ile, "drut": 0.0085 * fala(400.0), "dobierz": False})
            w, d = r.dostroj(p)
            punkt = r.punkt(r.uklad(p, w), 400.0, p, d)
            self.assertAlmostEqual(punkt.zysk - 2.15, pomiar, delta=1.0, msg=f"{ile} elementów")

    def test_moxon_ma_50_omow_i_tlumi_tyl(self):
        r = k.RODZINY["moxon"]
        p = k.uzupelnij(r, {"dol": 145.0, "gora": 145.0, "dobierz": False})
        w, d = r.dostroj(p)
        punkt = r.punkt(r.uklad(p, w), 145.0, p, d)
        self.assertLess(punkt.swr, 1.7)
        self.assertGreater(punkt.przod_tyl, 18)

    def test_biquad_zgodny_z_publikacja(self):
        _, p, w, _, o = policz("biquad", 863, 870)
        self.assertAlmostEqual(o.srodek.zysk, 10.5, delta=0.5)
        self.assertAlmostEqual(w["bok"] / fala(p["f"]), 0.258, delta=0.012)

    def test_petla_quad_ma_ok_120_omow(self):
        _, _, _, _, o = policz("qq", 435, 435, ile=1, dopasowanie="wprost")
        self.assertAlmostEqual(o.srodek.z.real, 120, delta=20)

    def test_lpda_trzyma_pasmo_telewizyjne(self):
        _, _, _, _, o = policz("lpda", 470, 694)
        self.assertLess(o.swr, 2.0)
        self.assertGreater(min(x.zysk for x in o.pasmo), 6.5)

    def test_skretnosc_yagi_krzyzowej(self):
        for strona in ("RHCP", "LHCP"):
            r, p, w, _, _ = policz("krzyzowa", 137.5, 137.5, skretnosc=strona)
            u = r.uklad(p, w)
            ar, prawa = r.osiowosc(u, p["f"], u.prady(p["f"], r.napiecia(p)))
            self.assertLess(ar, 1.0)
            self.assertEqual(prawa, strona == "RHCP")


class Dopasowanie(unittest.TestCase):
    def test_linia_cwiercfalowa(self):
        d = rf.DOPASOWANIA["l75"]
        self.assertAlmostEqual(rf.za_linia(112.5 + 0j, d, 435.0, 435.0).real, 50.0, places=3)
        self.assertAlmostEqual(rf.za_linia(100 + 0j, d, 435.0, 435.0).real, d.zt ** 2 / 100, places=3)

    def test_po_polowie_fali_linia_niczego_nie_zmienia(self):
        z = rf.za_linia(30 + 10j, rf.DOPASOWANIA["l75"], 870.0, 435.0)
        self.assertAlmostEqual(abs(z - (30 + 10j)), 0, places=3)

    def test_wlasne_skrocenie_kabla(self):
        r = k.RODZINY["qq"]
        self.assertEqual(k.uzupelnij(r, {"dol": 435, "gora": 435, "vf_wlasne": 0.8})["vf"], 0.8)
        self.assertLess(k.uzupelnij(r, {"dol": 435, "gora": 435})["vf"], 0.8)


class Kompletnosc(unittest.TestCase):
    """Każda proponowana antena ma teorię ze źródłem, złącze i sposób montażu."""

    def test_kazde_pasmo_ma_antene(self):
        for kategoria, pasma in katalog.PASMA.items():
            for nazwa, (dol, gora) in pasma.items():
                if kategoria in (katalog.GNSS, katalog.CZESCI):
                    continue
                self.assertTrue([1 for r in k.RODZINY.values() if not k.pasuje(r, dol, gora)], (kategoria, nazwa))

    def test_wzory_maja_zrodla_i_liczby(self):
        for klucz, r in k.RODZINY.items():
            f = max(min(435.0, r.ZAKRES[1]), r.ZAKRES[0])
            p = k.uzupelnij(r, {"dol": f, "gora": f * (1.4 if klucz == "lpda" else 1.0)})
            wzory = r.wzory(p)
            self.assertGreaterEqual(len(wzory), 3, klucz)
            for x in wzory:
                self.assertIn(x.zrodlo, ZRODLA, (klucz, x.symbol))
                self.assertTrue(x.rownanie and x.podstawienie and x.opis, (klucz, x.symbol))
            self.assertIn(r.NAZWA, teoria.strona(r, p))

    def test_kazda_ma_zlacze_kabel_i_mocowanie(self):
        for klucz, r in k.RODZINY.items():
            f = max(min(435.0, r.ZAKRES[1]), r.ZAKRES[0])
            pola = {x.klucz: x for x in k.pola_konstrukcji(r, f)}
            self.assertGreater(len(pola["gniazdo"].opcje), 2, klucz)
            self.assertTrue(r.MIEJSCA, klucz)
            self.assertTrue("nosnik" in pola or "maszt_fi" in pola, klucz)
            for x in pola.values():
                self.assertGreater(len(x.podpowiedz), 15, (klucz, x.klucz))

    def test_gniazdo_nie_przekracza_swojej_czestotliwosci(self):
        opcje = dict(next(x for x in k.pola_konstrukcji(k.RODZINY["biquad"], 5250) if x.klucz == "gniazdo").opcje)
        self.assertIn("sma4", opcje)
        self.assertNotIn("uhf4", opcje)
        self.assertNotIn("bnc", opcje)

    def test_bez_strojenia_zostaja_wymiary_z_teorii(self):
        r, p, w, _, _ = policz("biquad", 2442, 2442, dobierz=False)
        self.assertEqual(w, r.start(p))
        tekst = teoria.strona(r, p, *k.policz(r, p))
        self.assertIn("bez zmian", tekst)


class Zapis(unittest.TestCase):
    def test_w_obie_strony(self):
        r, p, w, d, o = policz("moxon", 144, 146)
        r2, p2, w2, d2, o2 = zapis.ze_slownika(json.loads(json.dumps(zapis.do_slownika(r, p, w, d, o), allow_nan=False)))
        self.assertEqual((r2.KLUCZ, p2, w2, d2), (r.KLUCZ, p, w, d))
        self.assertAlmostEqual(o2.swr, o.swr)
        self.assertEqual(len(o2.pasmo), len(o.pasmo))

    def test_projekt_z_wersji_1(self):
        stare = {"id": "qq", "p": {"f": 435.0, "boom": 14.0, "wys": 0, "luz": 0.25, "drut": 2.0, "liczba": 3, "druk": 0, "linia": 50, "skrot": 97}}
        p = zapis.z_dawnego(stare, 430, 440)
        self.assertEqual((p["nosnik"], p["boom"], p["ile"], p["drut"], p["luz"]), ("rurka", 14.0, 3, 2.0, 0.25))
        self.assertIn(p["linia"], ("rg59", "rg179", "rg6"))


class Skala(unittest.TestCase):
    def test_skala_zmienia_dlugosci_a_nie_wynik(self):
        r = k.RODZINY["biquad"]
        p = k.uzupelnij(r, {"dol": 2442, "gora": 2442, "skala": 0.95})
        w = r.start(p)
        self.assertAlmostEqual(r.wykonanie(p, w)["bok"], 0.95 * w["bok"])

    def test_przekatna_osemki(self):
        r = k.RODZINY["biquad"]
        p = k.uzupelnij(r, {"dol": 2442, "gora": 2442})
        w = r.start(p)
        skraj = max(abs(q[1]) for x in r.przewody(p, w) for os in x.osie for q in os)
        self.assertAlmostEqual(skraj, sqrt(2) * w["bok"], delta=2.0)


if __name__ == "__main__":
    unittest.main()
