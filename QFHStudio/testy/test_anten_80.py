"""Anteny i zasady dodane w 8.0. Bez FreeCAD-a."""

import cmath
import unittest
from math import pi

from qfh_studio import katalog, konstrukcje as k
from qfh_studio.konstrukcje import rf, teoria
from qfh_studio.konstrukcje.pionowe import zwoje_cewki

FM = (88.0, 108.0)


def policz(klucz, dol, gora, **zmiany):
    r = k.RODZINY[klucz]
    p = k.uzupelnij(r, {"dol": dol, "gora": gora, **zmiany})
    return r, p, *k.policz(r, p)


class CoJestNaLiscie(unittest.TestCase):
    def test_radio_fm_ma_proste_anteny(self):
        """Zgłoszenie: w paśmie FM była tylko LPDA."""
        for klucz in ("dipol", "petlowy", "petla", "qq", "gp", "piec_osmych", "jpole", "qfh_ramiona", "lpda"):
            self.assertEqual(k.pasuje(k.RODZINY[klucz], *FM, odbior=True), "", klucz)

    def test_nadajnik_nadal_wymaga_dopasowania(self):
        self.assertTrue(k.pasuje(k.RODZINY["dipol"], *FM))
        self.assertNotIn("Krótkofalarstwo", katalog.ODBIORCZE)
        self.assertLessEqual(katalog.ODBIORCZE, set(katalog.PASMA))

    def test_ocena_odbioru_podaje_ubytek(self):
        *_, o = policz("dipol", *FM)
        self.assertGreater(o.swr, 2)
        self.assertEqual(teoria.ocena(o, 2.0, True)[2], "ok")
        self.assertEqual(teoria.ocena(o, 2.0)[2], "uwaga")
        self.assertLess(teoria.ubytek_na_brzegach(o), 3)


class NoweAnteny(unittest.TestCase):
    def test_dopasowanie_w_srodku_pasma(self):
        for klucz, dol, gora in (("petlowy", 144, 146), ("petla", 144, 146), ("piec_osmych", 144, 146), ("jpole", 144, 146), ("qfh_ramiona", 136.5, 138.5)):
            *_, o = policz(klucz, dol, gora)
            self.assertLess(o.srodek.swr, 1.6, klucz)
            self.assertTrue(o.zbiezny, klucz)

    def test_dipol_petlowy_ma_cztery_razy_wiekszy_opor(self):
        *_, o = policz("petlowy", 145, 145)
        self.assertAlmostEqual(o.srodek.z.real, 4 * 73, delta=35)

    def test_qfh_ma_polaryzacje_kolowa_w_zenicie(self):
        for strona in ("RHCP", "LHCP"):
            r, p, w, _, o = policz("qfh_ramiona", 136.5, 138.5, skretnosc=strona)
            self.assertLess(o.srodek.ar, 3)
            u = r.uklad(p, w)
            x, y, _ = u.pole(p["f"], u.prady(p["f"]), (0, 0, 1))
            # Czas exp(+jωt), fala biegnie w +Z: prawoskrętna ma Ey opóźnione o 90°.
            self.assertEqual(abs(x + 1j * y) > abs(x - 1j * y), strona == "RHCP")

    def test_piec_osmych_nie_obiecuje_zysku_ktorego_nie_ma(self):
        *_, dluga = policz("piec_osmych", 144, 146)
        *_, krotka = policz("gp", 144, 146)
        self.assertLess(dluga.srodek.zysk, krotka.srodek.zysk)

    def test_strojenie_szerokiego_pasma_trafia_w_srodek(self):
        for klucz in ("dipol", "petlowy", "petla", "gp", "jpole"):
            *_, o = policz(klucz, *FM)
            self.assertLess(o.srodek.swr, 1.7, klucz)


class Symetryzatory(unittest.TestCase):
    def test_petla_polfalowa_dzieli_przez_cztery(self):
        for z in (292 + 0j, 200 + 80j):
            self.assertAlmostEqual(abs(rf.za_linia(z, rf.DOPASOWANIA["petla4"], 98.0, 98.0) - z / 4), 0, places=6)

    def test_petla_polfalowa_nie_traci_mocy(self):
        """Bezstratny układ oddaje całą moc: opór na wejściu ma dawać dokładnie moc wydzieloną w antenie."""
        z, f = 250 + 40j, 90.0
        kat = pi * f / 98.0
        we = rf.za_petla_polfalowa(z, f, 98.0)
        c, js = cmath.cos(kat), 1j * 50 * cmath.sin(kat)
        u = (c + js / z) / (1 + js / z)
        self.assertAlmostEqual((abs(u) ** 2 / we.conjugate()).real, abs((u - 1) / z) ** 2 * z.real, places=9)

    def test_rdzen_tylko_dla_anten_na_linkach(self):
        for klucz, rdzen in (("dipol", "tor1"), ("delta", "tor2")):
            r = k.RODZINY[klucz]
            self.assertEqual(r._dopasowania(k.uzupelnij(r, {"dol": 5.9, "gora": 6.2}))[0].klucz, rdzen)
            self.assertFalse(r._dopasowania(k.uzupelnij(r, {"dol": 144, "gora": 146}))[0].toroid)

    def test_uzwojenie_ma_dosc_duza_indukcyjnosc(self):
        """Reaktancja uzwojenia od strony kabla ma być co najmniej 4 razy większa od 50 Ω (AL = 1075 nH, FT240-43)."""
        zwoje = rf.DOPASOWANIA["tor2"].toroid[0]
        self.assertGreater(2 * pi * 3.5 * 1.075 * zwoje ** 2, 4 * 50)


class Cewka(unittest.TestCase):
    def test_wzor_wheelera_w_obie_strony(self):
        srednica, skok, zwoje = 21.5, 3.0, 4.0
        d, dl = srednica / 25.4, zwoje * skok / 25.4
        self.assertAlmostEqual(zwoje_cewki(d * d * zwoje ** 2 / (18 * d + 40 * dl), srednica, skok), zwoje, places=6)


if __name__ == "__main__":
    unittest.main()
