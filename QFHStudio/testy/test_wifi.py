"""Anteny Wi-Fi i wykazy drutów: porównanie z NEC2, skalowanie i długości z niezależnego całkowania krzywej."""

import os
import re
import sys
import unittest
from dataclasses import replace

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from qfh_studio import druty, krzywe, obliczenia as obl, raport_wifi, rysunki, wifi

# nec2c, 2440 MHz, te same druty: impedancja i największy zysk uśredniony po azymucie.
NEC2 = {wifi.MONOPOL: (46.03 - 4.69j, 1.82), wifi.DIPOL: (94.28 - 11.80j, 2.90), wifi.BIQUAD: (43.56 - 9.55j, 10.76),
        wifi.KOLINEARNA: (235.7 - 49.24j, 4.14)}


class Wifi(unittest.TestCase):
    def test_zgodnosc_z_nec2(self):
        for topologia, (z, zysk) in NEC2.items():
            w = wifi.Uklad(wifi.normalizuj(wifi.domyslna(topologia))[0]).policz(2440.0)
            self.assertLess(abs(w.impedancja - z) / abs(z), 0.13, topologia)
            self.assertLess(abs(w.zysk - zysk), 0.6, topologia)

    def test_podobienstwo(self):
        """Wszystko 2% większe przy fali 2% dłuższej: ta sama impedancja. Kołnierz SMA się nie skaluje, więc bez monopolu."""
        a = wifi.normalizuj(wifi.domyslna(wifi.BIQUAD))[0]
        k = 1.02
        b = replace(a, dol=a.dol / k, gora=a.gora / k, drut=a.drut * k)
        z1, z2 = wifi.Uklad(a).policz(a.f).impedancja, wifi.Uklad(b).policz(b.f).impedancja
        self.assertLess(abs(z1 - z2) / abs(z1), 0.01)

    def test_kanaly(self):
        self.assertEqual(sum(wifi.kanal(1)) / 2, 2412)
        self.assertEqual(sum(wifi.kanal(13)) / 2, 2472)
        self.assertEqual(sum(wifi.kanal(14)) / 2, 2484)

    def test_strojenie_spelnia_cel(self):
        a = wifi.dostroj(wifi.normalizuj(wifi.domyslna(wifi.MONOPOL))[0])
        wyniki = wifi.oblicz(a)
        self.assertLess(wyniki.swr, 1.5)
        self.assertTrue(wyniki.zbiezny)
        self.assertEqual(raport_wifi.ocena(a, wyniki), "spełniono")

    def test_kolinearna_ma_prady_w_fazie(self):
        """Pętla fazująca ma sens tylko wtedy, gdy antena ma większy zysk poziomo niż sam dipol (2,15 dBi)."""
        a = wifi.normalizuj(replace(wifi.domyslna(wifi.KOLINEARNA), promiennik=0.43))[0]
        w = wifi.Uklad(a).policz(a.f)
        self.assertGreater(w.zysk, 3.0)
        self.assertLess(abs(w.elewacja), 15)

    def test_przeciwwagi_zaczynaja_sie_w_kolnierzu(self):
        self.assertAlmostEqual(wifi.KOLNIERZ_SMA, 6.11, places=2)
        a = wifi.normalizuj(wifi.domyslna(wifi.MONOPOL))[0]
        przeciwwaga = next(d for d in druty.wykaz_wifi(a) if d.znak == "C1")
        self.assertAlmostEqual(przeciwwaga.dlugosc, a.mm(a.przeciwwaga) - wifi.KOLNIERZ_SMA, places=3)

    def test_za_szeroki_zakres_zostaje_przyciety(self):
        a, uwagi = wifi.normalizuj(wifi.AntenaWifi(dol=900, gora=5800))
        self.assertTrue(uwagi)
        self.assertGreaterEqual(a.dol, wifi.F_DOL)

    def test_raport_nie_udaje_pomiaru(self):
        a = wifi.normalizuj(wifi.domyslna(wifi.BIQUAD))[0]
        tekst, _ = raport_wifi.zloz(a, wifi.oblicz(a), ())
        self.assertIn("a nie pomiar", tekst)
        self.assertIn("nieskończony", tekst)


def _qfh(**reszta):
    pasma = (obl.Pasmo(1584.5, 51, dlugosc=1.07, rozstrojenie=0.05),)
    return obl.normalizuj(obl.Parametry(pasma, **reszta))[0]


def _suma(q):
    return float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum())


class Druty(unittest.TestCase):
    ANTENY = (_qfh(), _qfh(prawoskretna=False), _qfh(topologia=obl.KEEN), _qfh(topologia=obl.HELISA),
              _qfh(topologia=obl.SPIRALA, krzywa=krzywe.Krzywa(ramiona=4, zwoje=1.0)))

    def test_dlugosc_ze_wzoru_i_z_krzywej(self):
        """Niezależne sumowanie odległości gęstych punktów na prawdziwej krzywej przestrzennej."""
        for p in self.ANTENY:
            krzywa = {znak: _suma(q) for znak, q in druty.krzywe_osi(p, 0)}
            wykaz = {d.znak: d.dlugosc for d in druty.wykaz(p)}
            self.assertEqual(set(krzywa), set(wykaz))
            for znak, dlugosc in wykaz.items():
                # Widoki ścinają łuki gięcia, więc pętle sprawdza gęstsza krzywa z dokładnymi łukami.
                wzorzec, blad = (druty.dlugosc_z_krzywej(p, 0, znak), 1e-3) if p.qfh else (krzywa[znak], 2e-3 * dlugosc)
                self.assertAlmostEqual(wzorzec, dlugosc, delta=blad, msg=f"{p.topologia} {znak}")

    def test_wifi_dlugosc_ze_wzoru_i_z_krzywej(self):
        for topologia in wifi.TOPOLOGIE:
            a = wifi.normalizuj(wifi.domyslna(topologia))[0]
            for d in druty.wykaz_wifi(a):
                suma = sum(_suma(q) for znak, q in druty.krzywe_osi_wifi(a) if znak == d.znak)
                # Oś biquadu ma przerwę na wejście, więc jest krótsza od drutu o szczelinę.
                self.assertAlmostEqual(suma, d.dlugosc, delta=2.5 * wifi.ZASILANIE if topologia == wifi.BIQUAD else 0.01, msg=f"{topologia} {d.znak}")

    def test_ciecie_to_dlugosc_i_dwa_zapasy(self):
        for d in druty.wykaz(self.ANTENY[0]):
            self.assertAlmostEqual(d.ciecie, d.dlugosc + sum(d.zapasy))
            self.assertAlmostEqual(d.dlugosc, sum(o.dlugosc for o in d.odcinki))
            self.assertEqual(sorted(x for x, _ in d.giecia), [x for x, _ in d.giecia])
            self.assertTrue(all(0 < x < d.ciecie for x, _ in d.giecia))

    def test_klasyczna_ma_cztery_druty_i_wlasciwe_wejscia(self):
        wykaz = {d.znak: d for d in druty.wykaz(self.ANTENY[0])}
        self.assertEqual(set(wykaz), {"A1", "A2", "B1", "B2"})
        for znak, d in wykaz.items():
            self.assertIn("P1" if znak.endswith("1") else "P2", d.poczatek)
        self.assertGreater(wykaz["A1"].dlugosc, wykaz["B1"].dlugosc)

    def test_skala_wydluza_druty(self):
        maly, duzy = (druty.wykaz(_qfh()), druty.wykaz(obl.normalizuj(replace(_qfh(), pasma=(replace(_qfh().pasma[0], skala=1.1),)))[0]))
        self.assertAlmostEqual(duzy[0].dlugosc / maly[0].dlugosc, 1.1, delta=0.01)

    def test_brak_ukladu_fazujacego_blokuje_gotowosc(self):
        self.assertTrue(druty.polozenie_wejsc(self.ANTENY[0])[0])
        gotowy, brak = druty.polozenie_wejsc(self.ANTENY[2])
        self.assertFalse(gotowy)
        self.assertTrue(brak)
        self.assertIn("Schemat niekompletny", dict(rysunki.dla_anteny(self.ANTENY[2]))["schemat"])
        self.assertNotIn("Schemat niekompletny", dict(rysunki.dla_anteny(self.ANTENY[0]))["schemat"])

    def test_rysunki_sa_poprawnym_xml_z_wymiarami(self):
        from xml.dom import minidom
        for lista in [rysunki.dla_anteny(p) for p in self.ANTENY] + [rysunki.dla_wifi(wifi.normalizuj(wifi.domyslna(t))[0]) for t in wifi.TOPOLOGIE]:
            for nazwa, svg in lista:
                minidom.parseString(svg)
                self.assertNotIn("nan", re.sub(r"<text.*?</text>", "", svg), nazwa)
        for d in druty.wykaz(self.ANTENY[0]):
            self.assertIn(f"{d.ciecie:.1f}".replace(".", ","), dict(rysunki.dla_anteny(self.ANTENY[0]))["rozwiniecie"])

    def test_schemat_lhcp_jest_odbiciem(self):
        prawy, lewy = (dict(rysunki.dla_anteny(p))["schemat"] for p in self.ANTENY[:2])
        self.assertIn("przeciwnie do zegara", prawy)
        self.assertIn("zgodnie z zegarem", lewy)


if __name__ == "__main__":
    unittest.main()
