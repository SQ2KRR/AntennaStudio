"""Regresje wzorców: liczby źródłowe, skalowanie, format i zachowanie modeli 5.2."""
import unittest
from qfh_studio import konstrukcje as k
from qfh_studio.konstrukcje import rf, teoria, wzorce, zapis
from qfh_studio.konstrukcje.pretowe import Yagi

class Wzorce(unittest.TestCase):
    def p(self,r,f,**extras):
        return k.uzupelnij(r,{x.klucz:x.domyslna for x in k.pola_nowego_projektu(r,f)}|dict(dol=f,gora=f)|extras)

    def test_polozenia_dk7zb(self):
        r=k.RODZINY["yagi"]
        p=self.p(r,435,ile=5,drut=4,wzorzec_yagi="dk7zb_4")
        self.assertEqual(r.polozenia(p,r.start(p)),[("R",0,334),("W",155,325),("D1",238,303),("D2",420,301),("D3",590,292)])
        self.assertEqual([x.klucz for x in r._dopasowania(p)],["wprost"])
        w=r.start(p)
        d=rf.DOPASOWANIA["wprost"]
        o=r.punkt(r.uklad(p,w,None,44),435,p,d)
        self.assertLess(o.swr,1.3)
        self.assertAlmostEqual(o.zysk,10.85,delta=.4)

    def test_polozenia_dg7ybn(self):
        r=k.RODZINY["yagi"]
        p=self.p(r,432,ile=5,drut=6,wzorzec_yagi="dg7ybn_6")
        self.assertEqual(r.polozenia(p,r.start(p)),[("R",0,336),("W",91,323),("D1",133,311.5),("D2",266,302.5),("D3",480,277)])
        self.assertIn("Średnica odpowiadająca",teoria.strona(r,p))

    def test_skala_nierownomierna(self):
        r=k.RODZINY["yagi"]
        p=self.p(r,870,ile=5,drut=2,wzorzec_yagi="dk7zb_4")
        self.assertEqual(r.start(p)["a_2"],91)
        self.assertEqual(r.start(p)["a_3"],85)
        self.assertEqual(r.polozenia(p,r.start(p))[-1],("D3",295,146))
        self.assertIn("poza okolicą pasma",teoria.strona(r,p))

    def test_nbs_i_krzyzowa(self):
        r=k.RODZINY["yagi"]
        p=self.p(r,435,ile=5)
        w=r.start(p)
        self.assertNotIn("a_2",w)
        self.assertEqual(w,r.start({**p,"ile":5,"wzorzec_yagi":"nbs"}))
        p=self.p(r,435,ile=3,wzorzec_yagi="dk7zb_4")
        self.assertNotIn("a_2",r.start(p))
        r=k.RODZINY["krzyzowa"]
        p=self.p(r,435,ile=5,wzorzec_yagi="dk7zb_4")
        self.assertNotIn("a_2",r.start(p))
        self.assertNotIn("wzorzec_yagi",{x.klucz for x in r.pola()})

    def test_biquad(self):
        r=k.RODZINY["biquad"]
        for klucz,bok,h,f in (("marty_2400",30.5,15,2400),("dg5ygi_2442",30.9,16.38,2442),("kraus_5750",12.7,6.5,5750)):
            p=self.p(r,f,wzorzec_biquad=klucz)
            self.assertEqual(r.start(p),{"bok":bok,"h":h})
            self.assertIn("Trzy źródła",teoria.strona(r,p))
            self.assertEqual(r.reflektor(p,r.start(p)),wzorce.BIQUAD[klucz].reflektor)
            self.assertNotEqual(r.reflektor({**p,"blacha_wzorcowa":False},r.start(p)),wzorce.BIQUAD[klucz].reflektor)
        for klucz in ("double","biquad_yagi"):
            self.assertNotIn("wzorzec_biquad",{x.klucz for x in k.RODZINY[klucz].pola()})
        self.assertAlmostEqual(r.start(self.p(r,5750))["bok"],.258*299792.458/5750)
        self.assertIn("5650 MHz",teoria.strona(r,self.p(r,5750,wzorzec_biquad="kraus_5750")))

    def test_zapis_migracja(self):
        r=k.RODZINY["yagi"]
        p=self.p(r,435,ile=5,wzorzec_yagi="dk7zb_4")
        w=r.start(p); d=rf.DOPASOWANIA["wprost"]
        x=rf.Punkt(435,50+0j,50+0j,10,-10)
        o=rf.Wynik((x,),(x,),d,435,((),()),0)
        dane=zapis.do_slownika(r,p,w,d,o)
        self.assertEqual(dane["silnik"],zapis.SILNIK)
        self.assertEqual(zapis.ze_slownika(dane)[2],w)
        p=self.p(r,435,ile=5)
        w=r.start(p)
        dane=zapis.do_slownika(r,p,w,d,o)
        dane["silnik"]=2; del dane["p"]["wzorzec_yagi"]
        _,p2,w2,_,_=zapis.ze_slownika(dane)
        self.assertEqual(p2["wzorzec_yagi"],"nbs")
        self.assertEqual(r.polozenia(p2,w2),r.polozenia(p,w))
