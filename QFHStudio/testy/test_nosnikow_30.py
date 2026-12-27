import unittest
from unittest.mock import patch
from qfh_studio import konstrukcje as k
from qfh_studio.konstrukcje import nosnik, rf

class NoweNosniki(unittest.TestCase):
    def test_wlasciwosci(self):
        r=k.RODZINY["yagi"]
        for typ in nosnik.OKRAGLE_IZOLACYJNE:
            p=k.uzupelnij(r,dict(dol=2400,gora=2483.5,nosnik=typ,boom=4,material_n="metal"))
            self.assertEqual(nosnik.material(r,p),nosnik.IZOLATOR)
            n=nosnik.nosnik(nosnik.Plan(r,p,r.start(p),rf.DOPASOWANIA["wprost"]))
            self.assertTrue(n.okragly)
            self.assertEqual(n.szer,4)
            self.assertFalse(n.metalowy)
    def test_niedozwolona_scianka(self):
        r=k.RODZINY["yagi"]
        p=k.uzupelnij(r,dict(dol=2400,gora=2483.5,nosnik="rurka_izol",boom=4,scianka_rurki=2))
        with self.assertRaises(ValueError):
            nosnik.Nosnik(p)
    def test_zysk_realizowany(self):
        self.assertAlmostEqual(rf.Punkt(2400,50+0j,50+0j,10,0).zysk_realizowany,10)
        self.assertAlmostEqual(rf.Punkt(2400,100+0j,100+0j,10,0).zysk_realizowany,9.4884748)
    def test_krok_z_reflektorem(self):
        r=k.RODZINY["biquad"]
        p=k.uzupelnij(r,dict(dol=2400,gora=2483.5,dokladny_reflektor=True))
        w=r.start(p); d=rf.DOPASOWANIA["wprost"]
        # Weryfikacja rzeczywistego wywołania oceny ze skończoną blachą.
        wywolania=[]
        def ocena(p,w,d,gestosc,skonczony=False):
            wywolania.append(skonczony)
            return 1.0
        with patch.object(r,"_ocena",side_effect=ocena):
            r._dostroj_do(p,w,d,lambda u:None)
        self.assertIn(True,wywolania)
        self.assertIn(False,wywolania)
