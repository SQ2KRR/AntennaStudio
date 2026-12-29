"""Weryfikacja liczb z publikacji, źródeł i zgodności starych projektów."""
import math
import unittest
from qfh_studio import konstrukcje as k
from qfh_studio.konstrukcje import literatura, rf, teoria, wzorce, zapis
from qfh_studio.konstrukcje.podstawy import ZRODLA

class Wzorce70(unittest.TestCase):
    def p(self,typ,f,**extras):
        r=k.RODZINY[typ]
        p=k.uzupelnij(r,{x.klucz:x.domyslna for x in k.pola_nowego_projektu(r,f)}|dict(dol=f,gora=f)|extras)
        return r,p

    def test_wymiary_moxon(self):
        r,p=self.p("moxon",433.5,drut=2,wzorzec_moxon="s59ekl_433")
        self.assertEqual(r.start(p),{"A":248,"B":31.9,"C":12.5,"D":47.9})
        w=r.start(p)
        w2=r.start({**p,"f":867})
        self.assertEqual(w2,{k:v/2 for k,v in w.items()})
        self.assertAlmostEqual(r.przewody(p,w)[1].dlugosc,343.8)
        self.assertIn("Średnica odpowiadająca",teoria.strona(r,p))
        self.assertIn("ponad 5%",teoria.strona(r,{**p,"drut":3}))
        self.assertIn("poza okolicą pasma",teoria.strona(r,{**p,"f":867}))

    def test_wybor_i_zrodla(self):
        for ref in wzorce.GEOMETRIE.values():
            with self.subTest(ref=ref.klucz):
                r,p=self.p(ref.rodzina,ref.f,**{"wzorzec_"+ref.rodzina:ref.klucz})
                self.assertIn(ref.klucz,ZRODLA)
                self.assertIn(ref.url,teoria.strona(r,p))
                if ref.wybieralny:
                    self.assertEqual(r.start(p),ref.wymiary(ref.f))
                    self.assertTrue(all(c.dlugosc>0 for c in r.przewody(p,r.start(p))))
                    self.assertIn(ref.klucz,dict(next(x.opcje for x in r.pola() if x.klucz=="wzorzec_"+ref.rodzina)))
                else:
                    self.assertIsNone(wzorce.dla_rodziny(ref.rodzina,p))
                for f in (0,-1,float("nan"),float("inf")):
                    with self.assertRaises(ValueError): ref.wymiary(f)

    def test_gp_i_dipol(self):
        r,p=self.p("gp",435,wzorzec_gp="m0ukd_gp")
        w=r.start(p)
        self.assertAlmostEqual(w["l_P"]/w["l_W"],1.12)
        c=r.przewody(p,w)[0]
        self.assertAlmostEqual(c.dlugosc,w["l_W"]-p["szcz_gp"]+4*w["l_P"])
        r,p=self.p("dipol",435,wzorzec_dipol="rsgb_435")
        self.assertEqual(r.start(p),{"l_W":326})
        self.assertAlmostEqual(r.przewody(p,r.start(p))[0].dlugosc,326-p["szcz"])
        self.assertEqual(r.start({**p,"kat":120}),r.start({**p,"kat":120,"wzorzec_dipol":"wzory"}))

    def test_delta_i_quad(self):
        r,p=self.p("delta",145.15,wzorzec_delta="pd8jo_145")
        w=r.start(p);self.assertAlmostEqual(w["obwod"]*w["k_a"],703)
        r,p=self.p("qq",432.2,ile=4)
        self.assertIn("gamma",teoria.strona(r,p))
        self.assertNotIn("wzorzec_qq",{x.klucz for x in r.pola()})
        w=wzorce.GEOMETRIE["hb9v_432"].wymiary(432.2)
        self.assertAlmostEqual(w["o_W"]*w["k_R"],726)
        self.assertAlmostEqual(w["o_W"]*w["k_D"],688)

    def test_domyslne_i_zapis(self):
        for typ in ("moxon","dipol","gp","delta"):
            r,p=self.p(typ,435)
            pole="wzorzec_"+typ
            stare={k:v for k,v in p.items() if k!=pole}
            self.assertEqual(r.start(p),r.start(stare))
            x=rf.Punkt(435,50+0j,50+0j,1,-1)
            d=rf.DOPASOWANIA["wprost"];o=rf.Wynik((x,),(x,),d,435,((),()),0)
            dane=zapis.do_slownika(r,stare,r.start(stare),d,o)
            dane["silnik"]=3
            _,p2,w2,_,_=zapis.ze_slownika(dane)
            self.assertEqual(p2[pole],"wzory")
            self.assertEqual(w2,r.start(p))
            ref=next(x for x in wzorce.GEOMETRIE.values() if x.rodzina==typ and x.wybieralny)
            p[pole]=ref.klucz;w=r.start(p)
            _,p2,w2,_,_=zapis.ze_slownika(zapis.do_slownika(r,p,w,d,o))
            self.assertEqual(p2[pole],ref.klucz);self.assertEqual(w,w2)

    def test_helisa(self):
        h=literatura.porownanie_helisy(5800,18,11.8,8,1,1,1)
        self.assertIn("Mictronics",h);self.assertIn("Hecker",h)
        self.assertIn("18.50",h)
        self.assertNotIn("Mictronics",literatura.porownanie_helisy(5800,18,11.8,8,1,2,1))

    def test_lpda_najkrotszy(self):
        r,p=self.p("lpda",600,dol=400,gora=800,drut=5,tau=.826,sigma=.15)
        w=r.start(p)
        self.assertEqual(w["N"],8)
        ln=w["L1"]*.826**7
        zcn=120*(math.log(ln/5)-2.25)
        u=50*math.sqrt(.826)/(8*.15*zcn)
        self.assertAlmostEqual(w["Z0"],50*(u+math.sqrt(1+u*u)))
        self.assertAlmostEqual(r.dipole(p,w)[0][1],98,delta=1)
        self.assertIn("JEEMECS",teoria.strona(r,p))
        self.assertIn("2,87",teoria.strona(r,p))
        zle={**p,"drut":25}
        with self.assertRaises(ValueError): r.start(zle)
        self.assertIn("zbyt gruby",teoria.strona(r,zle))

    def test_ostrzezenia_w_wykazie(self):
        r,p=self.p("moxon",867,drut=3,dobierz=False,wzorzec_moxon="s59ekl_433")
        u=wzorce.uwagi_projektu("moxon",p)
        self.assertIn("S59EKL",u[0])
        self.assertTrue(any("ponad 5%" in x for x in u))
        self.assertTrue(any("poza okolicą pasma" in x for x in u))
        self.assertTrue(any("wyłączono" in x for x in u))
        self.assertEqual(wzorce.uwagi_projektu("moxon",{**p,"wzorzec_moxon":"wzory"}),[])
        for typ,pole,ref in (("yagi","wzorzec_yagi","dk7zb_4"),("biquad","wzorzec_biquad","marty_2400")):
            r,p=self.p(typ,870,ile=5,**{pole:ref})
            self.assertTrue(wzorce.uwagi_projektu(typ,p))
