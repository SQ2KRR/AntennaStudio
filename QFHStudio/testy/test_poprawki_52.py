"""Regresje błędów z audytu 5.1; testy jednostkowe bez FreeCAD."""
import unittest
from types import SimpleNamespace
import numpy as np
from qfh_studio import konstrukcje as k
from qfh_studio.konstrukcje import literatura, nosnik, rf, teoria, wykaz

class Poprawki52(unittest.TestCase):
    def test_trojnik_dwie_niezalezne_galezie(self):
        z = 36.45 - 2.92j
        y = np.eye(2) / z
        for f in (430,435,440):
            v, we = rf.trojnik_cwiercfalowy(y,f,435,(1,-1))
            self.assertAlmostEqual(we, rf.za_linia(z,rf.DOPASOWANIA["l75"],f,435)/2)
            self.assertAlmostEqual(v[0], -v[1])
        self.assertAlmostEqual(rf.trojnik_cwiercfalowy(np.eye(2)/56.25,435,435)[1],50)
    def test_trojnik_z_wzajemnym_sprzezeniem(self):
        y = np.array([[.021+.002j,.001-.004j],[.001-.004j,.019+.003j]])
        v,z = rf.trojnik_cwiercfalowy(y,435,435,(1,-1))
        self.assertAlmostEqual(z, 75**2 / (np.array([1,-1]) @ np.linalg.inv(y) @ np.array([1,-1])))
        self.assertAlmostEqual(np.vdot(v,y@v).real, (1/z).real)
    def test_nosnik_izolacyjny_przesuwa_pion(self):
        r=k.RODZINY["krzyzowa"]
        p=k.uzupelnij(r,{x.klucz:x.domyslna for x in k.pola_nowego_projektu(r,435)}|dict(dol=430,gora=440))
        w=r.start(p); d=rf.DOPASOWANIA["wprost"]
        walce=r.walce(p,w,d)
        self.assertEqual(walce,())
        z=nosnik.nosnik(nosnik.Plan(r,p,w,d)).z
        poz=next(x for x in r.przewody_przy_nosniku(p,w,walce) if x.znak=="Rv")
        self.assertAlmostEqual(sum(q[1] for q in poz.osie[0])/len(poz.osie[0]),z)
        self.assertAlmostEqual(sum(q[2] for q in poz.osie[0])/len(poz.osie[0]),z)
    def test_ciecie_podwojnej_osemki(self):
        r=k.RODZINY["double"];p=k.uzupelnij(r,dict(dol=5760,gora=5762))
        w=r.start(p); przewody=r.przewody(p,w)
        q=SimpleNamespace(rodzina=r,przewody=przewody)
        e=wykaz.elementy(q)[0]
        self.assertAlmostEqual(e.dlugosc,sum(np.linalg.norm(np.subtract(b,a)) for os in przewody[0].osie for a,b in zip(os,os[1:])))
        self.assertGreater(e.dlugosc, sum(np.linalg.norm(np.subtract(b,a)) for a,b in zip(e.punkty,e.punkty[1:])))
    def test_literatura_wszystkie_rodziny(self):
        for klucz in [*k.RODZINY,"klasyczna","keen","qfh_podwojna","helisa","spirala","monopol_wifi","dipol_wifi","kolinearna"]:
            self.assertGreaterEqual(len(literatura.katalog()[klucz]),3)
            self.assertIn("https://",literatura.strona(klucz))
        r=k.RODZINY["biquad"];p=k.uzupelnij(r,dict(dol=2442,gora=2442))
        self.assertIn("DG5YGI",teoria.strona(r,p))
        self.assertEqual(literatura.porownanie_biquada(2442,{"bok":30.90,"h":16.38})[0][2],30.90)

    def test_teoria_osobnych_topologii(self):
        from dataclasses import replace
        from qfh_studio import teoria_edytorow as t, obliczenia as o
        p=o.Parametry((o.Pasmo(2442),))
        for klucz in o.TOPOLOGIE:
            q=o.normalizuj(replace(p,topologia=klucz))[0]
            html=t.strona_qfh(q)
            self.assertIn("Konstrukcje porównawcze",html)
            if klucz in (o.KEEN,o.SPIRALA):
                self.assertNotIn("obwód dużej pętli",html)
    def test_krata_reflektora_gestsza(self):
        a,_=rf._krata((122.4,122.4),122.4)
        b,_=rf._krata((122.4,122.4),122.4,14)
        self.assertGreater(len(b),len(a))
    def test_klucz_rf_przy_zmianie_izolatora_krzyzowej(self):
        r=k.RODZINY["krzyzowa"]
        p=k.uzupelnij(r,{x.klucz:x.domyslna for x in k.pola_nowego_projektu(r,435)}|dict(dol=430,gora=440))
        self.assertNotEqual(k.klucz_obliczen(r,p),k.klucz_obliczen(r,{**p,"boom":p["boom"]+2}))
        self.assertNotEqual(k.klucz_obliczen(r,p),k.klucz_obliczen(r,{**p,"luz":p["luz"]+.2}))
    def test_zapis_starego_wyniku(self):
        from qfh_studio.konstrukcje import zapis
        r=k.RODZINY["krzyzowa"]; p=k.uzupelnij(r,dict(dol=435,gora=435))
        d=rf.DOPASOWANIA["wprost"]; x=rf.Punkt(435,56.25+0j,50+0j,8,-4)
        o=rf.Wynik((x,),(x,),d,435,((),()),0)
        dane=zapis.do_slownika(r,p,r.start(p),d,o)
        self.assertTrue(zapis.ze_slownika(dane)[-1].zbiezny)
        del dane["wynik"]["rewizja_rf"]
        self.assertFalse(zapis.ze_slownika(dane)[-1].zbiezny)
