import unittest
from qfh_studio import konstrukcje as k
from qfh_studio.konstrukcje.audyt_montazu import blisko_pol_fali

class AudytMontazu(unittest.TestCase):
    def test_pol_fali(self):
        self.assertTrue(blisko_pol_fali(63.25,2400,2483.5))
        self.assertFalse(blisko_pol_fali(10,2400,2483.5))
        self.assertTrue(blisko_pol_fali(175,863,870))
        self.assertFalse(blisko_pol_fali(63.25,863,870))

    def test_domyslne_i_migracja(self):
        r=k.RODZINY["yagi"]
        for f,fi in ((868,16),(2400,12)):
            nowy={x.klucz:x.domyslna for x in k.pola_nowego_projektu(r,f)}
            p=k.uzupelnij(r,dict(dol=f,gora=f))
            self.assertEqual((nowy["maszt_fi"],nowy["material_masztu"],nowy["material_srub_masztu"]),(fi,"gfrp","pa"))
            self.assertEqual((p["material_masztu"],p["material_srub_masztu"]),("metal","stal"))
            self.assertEqual(k.klucz_obliczen(r,p),k.klucz_obliczen(r,p|{"material_masztu":"gfrp","material_srub_masztu":"pa"}))

    def test_gp_zachowuje_srednice(self):
        r=k.RODZINY["gp"]
        stare={x.klucz:x.domyslna for x in k.pola_konstrukcji(r,2400)}
        nowy={x.klucz:x.domyslna for x in k.pola_nowego_projektu(r,2400)}
        self.assertEqual(stare["maszt_fi"],nowy["maszt_fi"])
        self.assertEqual(nowy["material_masztu"],"gfrp")
