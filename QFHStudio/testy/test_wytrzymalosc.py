"""Stopnie i style wzmocnienia oraz szacunek sił. Bez FreeCAD-a; bryły sprawdza `PELNA=moc` w sprawdz_konstrukcje.py."""
import unittest

from qfh_studio import konstrukcje as k
from qfh_studio.konstrukcje import wytrzymalosc as w
from qfh_studio.konstrukcje.nosnik import Nosnik


def ustawienia(klucz, dol, gora, **zmiany):
    return k.uzupelnij(k.RODZINY[klucz], {"dol": dol, "gora": gora, **zmiany})


class Stopnie(unittest.TestCase):
    def test_kazdy_stopien_jest_grubszy_w_kazdym_stylu(self):
        for styl, _ in w.STYLE:
            grubosci = [(m.scianka(3.0), m.grubosc(3.0), m.dlugosc(20.0)) for m in (w.Moc(n, styl) for n in range(3))]
            for slabsza, mocniejsza in zip(grubosci, grubosci[1:]):
                self.assertTrue(all(a < c for a, c in zip(slabsza, mocniejsza)), styl)

    def test_zwykly_stopien_nie_zmienia_wymiarow(self):
        for styl, _ in w.STYLE:
            m = w.Moc(0, styl)
            self.assertEqual((m.scianka(3.0), m.grubosc(6.0), m.dlugosc(30.0), m.sruba(5)), (3.0, 6.0, 30.0, 5))
            self.assertFalse(m.zebra or m.sruby)

    def test_szereg_srub_ma_koniec(self):
        self.assertEqual([w.Moc(2).sruba(m) for m in (3, 5, 8)], [5, 8, 8])


class Pola(unittest.TestCase):
    def test_kazda_antena_ma_wybor_wytrzymalosci(self):
        for r in k.RODZINY.values():
            klucze = {x.klucz for x in k.pola_konstrukcji(r, sum(r.ZAKRES) / 2)}
            self.assertLessEqual({"moc", "styl"}, klucze, r.KLUCZ)

    def test_izolator_wybiera_sie_tylko_dla_anten_na_linkach(self):
        def ma(klucz, f):
            return "izolator" in {x.klucz for x in k.pola_konstrukcji(k.RODZINY[klucz], f)}
        self.assertTrue(ma("dipol", 7.1) and ma("delta", 6.05))
        self.assertFalse(ma("dipol", 145) or ma("delta", 145) or ma("yagi", 145))

    def test_pole_izolatora_jest_zawsze_gdy_antena_wisi(self):
        for klucz in k.NA_LINKACH:
            r = k.RODZINY[klucz]
            for f in range(int(r.ZAKRES[0]) + 1, 80):
                p = ustawienia(klucz, f, f + 0.2)
                if r.wisi(p, r.start(p)):
                    self.assertIn("izolator", p, (klucz, f))

    def test_nowa_antena_na_linkach_zaczyna_od_wzmocnionej(self):
        def domyslna(klucz, f):
            return next(x.domyslna for x in k.pola_nowego_projektu(k.RODZINY[klucz], f) if x.klucz == "moc")
        self.assertEqual((domyslna("dipol", 7.1), domyslna("yagi", 145)), ("mocna", "zwykla"))

    def test_starszy_projekt_bez_nowych_pol(self):
        p = ustawienia("yagi", 144, 146)
        self.assertEqual(w.moc(p).stopien, 0)
        stary = {klucz: x for klucz, x in p.items() if klucz not in ("moc", "styl", "izolator")}
        self.assertEqual(Nosnik(stary).polowa, Nosnik(p).polowa)


class Obliczenia(unittest.TestCase):
    def test_przy_izolacyjnym_nosniku_wystarczy_zlozyc_od_nowa(self):
        r = k.RODZINY["yagi"]
        klucze = {k.klucz_obliczen(r, ustawienia("yagi", 144, 146, nosnik="rurka_izol", moc=m)) for m in ("zwykla", "pancerna")}
        self.assertEqual(len(klucze), 1)

    def test_przy_metalu_grubsza_skrzynka_przesuwa_nosnik(self):
        r = k.RODZINY["yagi"]
        klucze = {k.klucz_obliczen(r, ustawienia("yagi", 144, 146, nosnik="profil", moc=m)) for m in ("zwykla", "pancerna")}
        self.assertEqual(len(klucze), 2)


class Sily(unittest.TestCase):
    def test_naciag_dipola_na_80_m(self):
        # Ręcznie: drut 2,26 mm waży 0,353 N/m, wiatr 30 m/s daje 1,398 N/m, razem 1,442; 1,442·40/(8·0,03) + 25/(4·0,03).
        self.assertAlmostEqual(w.naciag(40000, 2.26, 25.0), 240.3 + 208.3, delta=1.0)

    def test_dluzszy_drut_ciagnie_mocniej(self):
        self.assertLess(w.naciag(10000, 2.26), w.naciag(20000, 2.26))

    def test_wiekszy_luk_trzyma_wiecej(self):
        self.assertLess(w.nosnosc(10, 2.26), w.nosnosc(18, 2.26))
        self.assertEqual(w.nosnosc(10, 2.0, 2), 400.0)


if __name__ == "__main__":
    unittest.main()
