"""Obliczenia i symulacja, bez FreeCAD-a: python -m unittest discover -s testy"""

import os
import sys
import tempfile
import unittest
from dataclasses import replace
from math import inf, pi
from unittest import mock

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from qfh_studio import krzywe, obliczenia as obl, raport, strojenie, symulacja

CALE_GNSS = obl.pasmo_z_granic(1164, 1610)


def antena(*pasma, **reszta):
    return obl.normalizuj(obl.Parametry(tuple(b if isinstance(b, obl.Pasmo) else obl.Pasmo(*b) for b in pasma), **reszta))[0]


def najgorszy_swr(p, i=0):
    a = symulacja.Antena(p, i)
    return max(a.policz(f).swr for f in strojenie.czestotliwosci(p.pasma[i]))


class Pasma(unittest.TestCase):
    def test_granice_i_srodek_to_to_samo(self):
        b = obl.pasmo_z_granic(1164, 1610)
        self.assertEqual((b.f, b.szerokosc, b.dol, b.gora), (1387, 446, 1164, 1610))
        self.assertAlmostEqual(b.wzgledna, 200 * (1610 - 1164) / (1610 + 1164))

    def test_dwa_okna_pomijaja_przerwe(self):
        b = obl.pasmo_z_granic(1164, 1610, przerwa_od=1189, przerwa_do=1559)
        self.assertEqual(b.okna, ((1164, 1189), (1559, 1610)))
        self.assertFalse([f for f in strojenie.czestotliwosci(b) if 1189 < f < 1559])

    def test_bledna_przerwa_nie_psuje_pasma(self):
        self.assertEqual(obl.pasmo_z_granic(1164, 1610, przerwa_od=1559, przerwa_do=1189).okna, ((1164, 1610),))


class Kalkulator(unittest.TestCase):
    def test_przyklad_ze_strony_rf_wireless_world(self):
        """137,5 MHz, drut 7 mm, gięcie 15 mm: obwody 2423,2 i 2304 mm."""
        srednia, rozstrojenie = obl.wspolczynniki_kalkulatora(137.5, 7, 15)
        obwody = [obl.dlugosc_fali(137.5) * srednia * (1 + z * rozstrojenie) for z in (1, -1)]
        # Strona przyjmuje c = 300 000 km/s, stąd tolerancja.
        self.assertAlmostEqual(obwody[0], 2423.2, delta=2.5)
        self.assertAlmostEqual(obwody[1], 2304.0, delta=2.5)

    def test_wspolny_walec_nie_zmienia_obwodu(self):
        for skret in (0.3, 0.5, 0.7):
            petle = obl.petle_z_wspolczynnikow(1575.42, 1.1, 0.03, 0.44, skret)
            for wysokosc, znak in ((petle.duza, 1), (petle.mala, -1)):
                obwod = 2 * obl.dlugosc_drutu(petle, wysokosc, 0)
                self.assertAlmostEqual(obwod, obl.dlugosc_fali(1575.42) * 1.1 * (1 + znak * 0.03), places=6)


class Keen(unittest.TestCase):
    TABELA = ((0.25, 0.33, 24.9), (0.30, 0.32, 20.5), (0.35, 0.31, 17.1), (0.40, 0.29, 14.1),
              (0.45, 0.27, 11.6), (0.50, 0.24, 8.8), (0.55, 0.21, 6.7))

    def test_srednice_z_tabeli_1(self):
        for h, d, _ in self.TABELA:
            # Szukamy D/H, które daje wysokość z tabeli, i sprawdzamy średnicę.
            smuklosci = np.linspace(0.3, 1.5, 2401)
            petle = [obl.petle_keena(1600, 1.0, s) for s in smuklosci]
            najblizsza = min(petle, key=lambda a: abs(a.duza - h * obl.dlugosc_fali(1600)))
            self.assertAlmostEqual(2 * najblizsza.promien / obl.dlugosc_fali(1600), d, delta=0.006)

    def test_ramie_ma_trzy_czwarte_fali(self):
        p = antena((1600,), topologia=obl.KEEN)
        (_, sztuk, dlugosc), = obl.dlugosci_drutow(p, obl.petle_keena(1600, 1.0, 0.6))
        self.assertEqual(sztuk, 4)
        luk = p.promien_giecia * (2 - np.pi / 2)
        self.assertAlmostEqual(dlugosc + luk, 0.75 * obl.dlugosc_fali(1600), places=6)

    def test_wzor_pasma_wobec_tabeli(self):
        for h, d, pasmo in self.TABELA:
            self.assertAlmostEqual(obl.pasmo_keena(d / h), pasmo, delta=0.6)

    def test_symulacja_odtwarza_pasmo_z_publikacji(self):
        """Pasmo dla SWR 1,5 z niezależnego modelu wobec wzoru B = 19 D/H."""
        for szerokosc in (10, 15, 20):
            p = antena((1600, 16.0 * szerokosc), topologia=obl.KEEN, drut=3.7, promien_giecia=2.0, swr_cel=1.5,
                       smuklosc=szerokosc / obl.pasmo_keena(1.0))
            p = strojenie.dostroj(p)
            zakresy = strojenie.przedzialy(strojenie.skanuj(p, 0), lambda w: w.swr <= 1.5)
            od, do = max(zakresy, key=lambda z: z[1] - z[0])
            self.assertAlmostEqual(200 * (do - od) / (do + od), szerokosc, delta=0.12 * szerokosc)

    def test_waskie_pasmo_nie_zabiera_zysku(self):
        """Sam wzór na pasmo wybrałby smukłą antenę, która w zenicie prawie nie promieniuje."""
        p = strojenie.dostroj(antena((1584.5, 51), topologia=obl.KEEN), strojenie.Swoboda())
        self.assertTrue(all(strojenie.spelnia(p, w) for w in strojenie.w_oknach(p.pasma[0], strojenie.skanuj(p, 0))))

    def test_poza_zakresem_badan_nie_ekstrapoluje(self):
        p, uwagi = obl.normalizuj(obl.Parametry((obl.Pasmo(1600),), topologia=obl.KEEN, smuklosc=0.25))
        self.assertEqual(p.smuklosc, obl.SMUKLOSC_KEENA[0])
        self.assertTrue(any("Keena" in u for u in uwagi))


class Normalizacja(unittest.TestCase):
    def test_wyzsza_czestotliwosc_trafia_do_srodka(self):
        self.assertEqual([b.f for b in antena((1176.45,), (1575.42,)).pasma], [1575.42, 1176.45])

    def test_przycina_i_mowi_o_tym(self):
        p, uwagi = obl.normalizuj(obl.Parametry((obl.Pasmo(10, 100),), drut=500.0, scianka=9.0))
        self.assertEqual(p.pasma[0].f, obl.F_MIN)
        self.assertEqual(p.scianka, obl.SCIANKA_MAX)
        self.assertLess(p.drut, 0.021 * obl.dlugosc_fali(obl.F_MIN))
        self.assertGreaterEqual(len(uwagi), 3)

    def test_stopka_daje_podstawie_miejsce(self):
        for szkielet in (obl.WALEC, obl.SKRZYDLA, obl.WSPORNIKI):
            p = obl.ze_stopka(antena((1575.42,), szkielet=szkielet))
            self.assertGreater(obl.wolna_wysokosc(p, obl.uloz(p)), obl.GNIAZDO - 0.1)


class Symulacja(unittest.TestCase):
    def test_zgodnosc_z_nec2(self):
        """Wartości z nec2c 1.3.1 dla tej samej siatki: jedna antena na L5 i L1 oraz zwykła na L1."""
        waska = antena((1575.42,))
        szeroka = antena(obl.Pasmo(1387, 446, dlugosc=1.14284594, rozstrojenie=0.138), smuklosc=0.525, skret=0.3)
        for p, f, swr, zysk in ((waska, 1575.42, 1.85, 4.48), (szeroka, 1176.45, 1.22, 0.9),
                                (szeroka, 1575.42, 1.19, 1.9), (szeroka, 1400, 5.42, 1.0)):
            w = symulacja.Antena(p, 0).policz(f)
            self.assertAlmostEqual(w.swr, swr, delta=0.12 * swr)
            self.assertAlmostEqual(w.zysk_zgodny, zysk, delta=0.3)

    def test_zageszczenie_siatki_nie_zmienia_wyniku(self):
        p = antena(obl.Pasmo(1387, 446, dlugosc=1.14284594, rozstrojenie=0.138), smuklosc=0.525, skret=0.3)
        zwykla = [symulacja.Antena(p, 0).policz(f).swr for f in (1176, 1575)]
        stare = symulacja.ODCINKI_SPIRALI, symulacja.ODCINKI_RAMIENIA
        try:
            symulacja.ODCINKI_SPIRALI, symulacja.ODCINKI_RAMIENIA = 20, 6
            gesta = [symulacja.Antena(p, 0).policz(f).swr for f in (1176, 1575)]
        finally:
            symulacja.ODCINKI_SPIRALI, symulacja.ODCINKI_RAMIENIA = stare
        for a, b in zip(zwykla, gesta):
            self.assertAlmostEqual(a, b, delta=0.12)

    def test_bilans_mocy(self):
        """Model jest bezstratny, więc moc wypromieniowana w całą sferę równa się dostarczonej."""
        for p in (antena((1575.42,)), antena((1575.42,), topologia=obl.KEEN)):
            elewacje, wagi = np.polynomial.legendre.leggauss(24)
            zgodne, przeciwne = symulacja.Antena(p, 0).charakterystyka(1575.42, np.degrees(np.arcsin(elewacje)))
            moc = ((10 ** (zgodne / 10) + 10 ** (przeciwne / 10)) * wagi).sum() / 2
            self.assertAlmostEqual(moc, 1.0, delta=0.05)

    def test_bilans_mocy_nad_masa(self):
        """Nad idealną masą cała moc idzie w górną półkulę."""
        for topologia, k in ((obl.HELISA, krzywe.Krzywa(zwoje=4.0)), (obl.SPIRALA, krzywe.Krzywa(ramiona=4, zwoje=1.0))):
            elewacje, wagi = np.polynomial.legendre.leggauss(24)
            katy = np.degrees(np.arcsin((elewacje + 1) / 2))
            zgodne, przeciwne = symulacja.Antena(antena((1575.42,), topologia=topologia, krzywa=k), 0).charakterystyka(1575.42, katy)
            moc = ((10 ** (zgodne / 10) + 10 ** (przeciwne / 10)) * wagi / 2).sum() / 2
            self.assertAlmostEqual(moc, 1.0, delta=0.03)

    def test_monopol_nad_masa(self):
        """Cienki monopol 0,24 λ: opór bliski 36 Ω, polaryzacja liniowa, więc AR jest nieskończone."""
        self.assertEqual(symulacja.osiowosc(1.0, 1.0), inf)
        wysokosc = 0.24 * obl.dlugosc_fali(300)
        z_osi = np.linspace(0, wysokosc, 25)
        drut = [(np.array([0, 0, a]), np.array([0, 0, b])) for a, b in zip(z_osi, z_osi[1:])]
        model = symulacja.Model([drut], 0.5, masa=True)
        impedancja = 1 / model.prady(300, (1.0,))[model.wejscia[0]]
        self.assertAlmostEqual(impedancja.real, 34, delta=4)

    def test_zly_wynik_nie_udaje_dobrego(self):
        w = symulacja.Wynik(complex(-5, 10), 4, -10, 0)
        self.assertEqual(w.status, "niepasywny")
        self.assertEqual(w.swr, inf)
        self.assertFalse(strojenie.spelnia(antena((1575.42,)), w))

    def test_zysk_realizowany_zawiera_niedopasowanie(self):
        self.assertAlmostEqual(symulacja.Wynik(50 * 1.925 + 0j, 4, -10, 0).s11_db, -10, delta=0.01)
        w = symulacja.Antena(antena((1575.42,)), 0).policz(1650)
        self.assertAlmostEqual(w.zysk_zgodny - w.zysk_realizowany, -10 * np.log10(1 - 10 ** (w.s11_db / 10)), places=6)

    def test_osiowosc_nie_zalezy_od_kierunku(self):
        a, b = symulacja.Wynik(50, 4, -10, 0), symulacja.Wynik(50, -10, 4, 0)
        self.assertAlmostEqual(a.osiowosc, b.osiowosc)
        self.assertTrue(a.dobra_skretnosc and not b.dobra_skretnosc)


class Helisa(unittest.TestCase):
    def test_przyklad_5_1_z_ksiazki(self):
        s = krzywe.szacunek_krausa(1.0, 14.04, 10)
        self.assertAlmostEqual(s.zera, 72.73, delta=0.1)
        self.assertAlmostEqual(s.wiazka, 32.9, delta=0.1)
        self.assertAlmostEqual(10 ** (s.kierunkowosc / 10), 37.5, delta=0.1)
        self.assertFalse(s.poza_zakresem)

    def test_szacunek_zna_swoje_granice(self):
        self.assertEqual(len(krzywe.szacunek_krausa(1.5, 20, 2, ramiona=4).poza_zakresem), 4)

    def test_dlugosc_drutu(self):
        for stozek in (0.7, 1.0, 1.3):
            h = krzywe.helisa(antena((1575.42,), topologia=obl.HELISA, krzywa=krzywe.Krzywa(stozek=stozek)))
            t = np.linspace(0, h.zwoje, 20001)
            r = h.r_dol + (h.r_gora - h.r_dol) * t / h.zwoje
            punkty = np.stack([r * np.cos(2 * pi * t), r * np.sin(2 * pi * t), h.skok * t], 1)
            calka = np.linalg.norm(np.diff(punkty, axis=0), axis=1).sum()
            self.assertAlmostEqual(h.dlugosc - h.trzpien, calka, delta=1e-3)

    def test_zgodnosc_z_nec2(self):
        """nec2c 1.3.1, ta sama siatka, idealna masa: (krzywa, f, Z, zysk zgodny, zysk przeciwny)."""
        for k, f, z, zgodny, przeciwny in (
                (krzywe.Krzywa(zwoje=6.0), 1559, 153 - 59j, 9.9, -12.0), (krzywe.Krzywa(zwoje=6.0), 1610, 142 - 60j, 10.2, -13.4),
                (krzywe.Krzywa(ramiona=4, zwoje=1.0, kat=18.0), 1584.5, 119 - 94j, 8.0, None),
                (krzywe.Krzywa(zwoje=4.0, stozek=0.7), 1584.5, 148 - 54j, 8.4, -18.0)):
            w = symulacja.Antena(antena((1584.5, 51), topologia=obl.HELISA, drut=1.5, krzywa=k), 0).policz(f)
            self.assertLess(abs(w.impedancja - z), 0.05 * abs(z))
            self.assertAlmostEqual(w.zysk_zgodny, zgodny, delta=0.3)
            if przeciwny is not None:
                self.assertAlmostEqual(w.zysk_przeciwny, przeciwny, delta=0.5)

    def test_strojenie_spelnia_cele(self):
        p = strojenie.dostroj(antena((1584.5, 51), topologia=obl.HELISA, opor=140.0, zysk_cel=8.0), strojenie.Swoboda())
        self.assertTrue(all(strojenie.spelnia(p, w) for w in strojenie.w_oknach(p.pasma[0], strojenie.skanuj(p, 0))))
        self.assertTrue(strojenie.zbieznosc(p, 0).dobra)


class Spirala(unittest.TestCase):
    def test_dlugosci_ze_wzoru_i_z_calkowania(self):
        for rodzaj in (krzywe.ARCHIMEDES, krzywe.LOGARYTMICZNA):
            s = krzywe.Spirala(3.0, 60.0, 2.0, 2, rodzaj, 0.0, 1.0)
            katy = np.linspace(0, 4 * pi, 40001)
            r = np.array([s.promien(k) for k in katy])
            punkty = np.stack([r * np.cos(katy), r * np.sin(katy)], 1)
            self.assertAlmostEqual(s.dlugosc, np.linalg.norm(np.diff(punkty, axis=0), axis=1).sum(), delta=1e-3)
            self.assertAlmostEqual(s.promien(4 * pi), 60.0)

    def test_promien_aktywny(self):
        self.assertAlmostEqual(2 * pi * krzywe.promien_aktywny(1575.42), obl.dlugosc_fali(1575.42))

    def test_ciasne_ramiona_sa_rozsuwane(self):
        p, uwagi = obl.normalizuj(obl.Parametry((CALE_GNSS,), topologia=obl.SPIRALA, drut=3.0,
                                                krzywa=krzywe.Krzywa(ramiona=4, zwoje=8.0)))
        self.assertGreaterEqual(krzywe.spirala(p).najmniejszy_odstep, 2.5 * p.drut - 1e-9)
        self.assertTrue(any("zwojów" in u for u in uwagi))

    def test_zgodnosc_z_nec2(self):
        """nec2c 1.3.1, drut 0,5 mm. Przy grubszym drucie bilans mocy samego NEC2 się nie zgadza."""
        for k, f, z, zgodny, przeciwny in (
                (krzywe.Krzywa(ramiona=2, zwoje=2.0, reflektor=False), 1176, 498 + 88j, 3.1, -4.4),
                (krzywe.Krzywa(ramiona=2, zwoje=2.0, reflektor=False), 1575, 415 - 13j, 4.2, -14.6),
                (krzywe.Krzywa(ramiona=4, zwoje=1.0), 1176, 265 + 165j, 8.8, -29.7),
                (krzywe.Krzywa(ramiona=4, zwoje=1.0), 1575, 460 - 82j, 8.0, -29.3)):
            w = symulacja.Antena(antena(CALE_GNSS, topologia=obl.SPIRALA, drut=0.5, krzywa=k), 0).policz(f)
            self.assertLess(abs(w.impedancja - z), 0.07 * abs(z))
            self.assertAlmostEqual(w.zysk_zgodny, zgodny, delta=0.3)
            self.assertAlmostEqual(w.zysk_przeciwny, przeciwny, delta=0.6)

    def test_cztery_ramiona_na_cale_gnss(self):
        p = strojenie.dostroj(antena(CALE_GNSS, topologia=obl.SPIRALA, opor=200.0,
                                     krzywa=krzywe.Krzywa(ramiona=4, zwoje=1.0)), strojenie.Swoboda())
        self.assertTrue(all(strojenie.spelnia(p, w) for w in strojenie.w_oknach(p.pasma[0], strojenie.skanuj(p, 0))))
        self.assertTrue(strojenie.zbieznosc(p, 0).dobra)


class Gwinty(unittest.TestCase):
    def test_wymiary_z_norm(self):
        """ISO 228-1: G 1/2 ma rdzeń 18,631 mm. ISO 724: M20x1,5 ma d2 = 19,026 i D1 = 18,376 mm."""
        with mock.patch.dict(sys.modules, FreeCAD=mock.Mock(), Part=mock.Mock()):
            from qfh_studio.montaz import gwinty
        cal, metr = gwinty.GWINTY["G 1/2"], gwinty.GWINTY["M20x1,5"]
        self.assertAlmostEqual(cal.srednica_rdzenia, 18.631, delta=0.002)
        self.assertAlmostEqual(cal.skok, 1.814, delta=0.001)
        self.assertAlmostEqual(metr.srednica_podzialowa, 19.026, delta=0.001)
        self.assertAlmostEqual(metr.srednica_otworu, 18.376, delta=0.001)


class Kalibracja(unittest.TestCase):
    def test_domyslnie_brak_kalibracji(self):
        self.assertEqual(obl.Pasmo(1575.42).skala, 1.0)
        ostrzezenie, = raport._ostrzezenia_kalibracji(antena((1575.42,)))
        self.assertIn("Bez kalibracji", ostrzezenie)

    def test_skala_petg_poza_swoim_zakresem_to_domysl(self):
        dobra = antena(obl.Pasmo(1575.42, skala=0.93), szkielet=obl.WALEC)
        self.assertFalse(raport._ostrzezenia_kalibracji(dobra))
        for obca in (replace(dobra, szkielet=obl.WSPORNIKI), replace(dobra, topologia=obl.HELISA)):
            self.assertIn("domysł", raport._ostrzezenia_kalibracji(obca)[0])


class Raport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = strojenie.dostroj(antena((1584.5, 51)), strojenie.Swoboda(False, False))
        cls.wyniki = raport.oblicz(cls.p, lambda _: None)

    def test_kryteria_sa_niezalezne(self):
        """Zepsuty jeden cel nie może zmienić oceny pozostałych."""
        ostrzejsza = replace(self.p, zysk_cel=9.0)
        bazowe, ostre = ({k.nazwa: k.status for k in raport.oblicz(p, lambda _: None)[0].kryteria} for p in (self.p, ostrzejsza))
        rozne = [nazwa for nazwa in bazowe if bazowe[nazwa] != ostre[nazwa]]
        self.assertEqual(rozne, ["Zysk realizowany w zenicie"])

    def test_brak_obliczen_nie_udaje_wyniku(self):
        statusy = {k.nazwa: k.status for k in self.wyniki[0].kryteria}
        self.assertEqual(statusy["Środek fazowy"], raport.NIE_OBLICZONO)
        self.assertEqual(statusy["Wpływ plastiku, kabla i osłony"], raport.NIE_OBLICZONO)

    def test_ucieta_krawedz_skanu(self):
        w = self.wyniki[0]
        caly = replace(w, przedzialy=[(w.skan[0][0], w.skan[-1][0])])
        self.assertTrue(raport.opis_przedzialow(caly).startswith("co najmniej"))

    def test_touchstone_wraca_bez_zmian(self):
        with tempfile.TemporaryDirectory() as katalog:
            plik = raport.zapisz_touchstone(os.path.join(katalog, "model"), self.wyniki[0])
            self.assertTrue(plik.endswith(".s1p"))
            for (_, swr), (_, w) in zip(raport.wczytaj_s1p(plik), self.wyniki[0].skan):
                self.assertAlmostEqual(swr, w.swr, delta=1e-3 * w.swr)


class Strojenie(unittest.TestCase):
    def test_poprawia_cale_pasmo(self):
        for b, drut in (((88, 1), 10.0), ((1575.42, 60), 1.784), ((6000, 100), 0.5)):
            p = antena(b, drut=drut)
            po = najgorszy_swr(strojenie.dostroj(p))
            self.assertLess(po, najgorszy_swr(p))
            self.assertLess(po, 1.5)

    def test_dobor_ksztaltu_poszerza_pasmo(self):
        p = antena((1232, 136))
        stary, nowy = strojenie.dostroj(p), strojenie.dostroj(p, strojenie.Swoboda())
        self.assertLess(najgorszy_swr(nowy), najgorszy_swr(stary) + 1e-6)
        self.assertLess(najgorszy_swr(nowy), 1.6)

    def test_jedna_antena_na_l5_i_l1(self):
        b = obl.pasmo_z_granic(1164, 1610, przerwa_od=1189, przerwa_do=1559)
        p = strojenie.dostroj(antena(b), strojenie.Swoboda())
        skan = strojenie.skanuj(p, 0)
        wyniki = strojenie.w_oknach(p.pasma[0], skan)
        self.assertLess(max(w.swr for w in wyniki), 2)
        self.assertLess(max(w.osiowosc for w in wyniki), 3.1)
        self.assertTrue(all(w.dobra_skretnosc for w in wyniki))
        self.assertGreaterEqual(len(strojenie.przedzialy(skan, lambda w: w.swr <= 2)), 2)

    def test_blokada_i_limity(self):
        p = antena((1584.5, 51), smuklosc=0.5, skret=0.45)
        wynik = strojenie.dostroj(p, strojenie.Swoboda(smuklosc=False, skret=True))
        self.assertEqual(wynik.smuklosc, 0.5)
        waska = strojenie.dostroj(p, strojenie.Swoboda(srednica_max=28.0))
        self.assertLess(2 * obl.uloz(waska).petle[0].promien + p.drut, 28.0)

    def test_powtarzalnosc(self):
        p = antena((1584.5, 51))
        self.assertEqual(strojenie.dostroj(p), strojenie.dostroj(p))

    def test_przerwanie(self):
        def przerwij(_):
            raise strojenie.Przerwano
        with self.assertRaises(strojenie.Przerwano):
            strojenie.dostroj(antena((1584.5, 51)), strojenie.Swoboda(), przerwij)

    def test_podwojna_pozostaje_zagniezdzona(self):
        for pasma in (((1575.42, 20), (1176.45, 20)), ((1602, 16), (1246, 14))):
            p = strojenie.dostroj(antena(*pasma))
            self.assertTrue(symulacja.zagniezdzone(p))
            for i in (0, 1):
                self.assertLess(symulacja.Antena(p, i).policz(p.pasma[i].f).sprzezenie, 0.15)

    def test_skrzydla_mieszcza_druty_na_wspolnej_rurze(self):
        p = strojenie.dostroj(antena((1575.42, 20), (1176.45, 20), szkielet=obl.SKRZYDLA))
        uklad = obl.uloz(p)
        self.assertTrue(uklad.miesci_sie)
        self.assertGreater(obl.odstep_od_skrzydel(p, uklad.petle, uklad.z_gory),
                           p.scianka / 2 + p.drut / 2 + obl.SCIANKA_TUNELU)

    def test_zbyt_bliskie_pasma_staja_obok(self):
        uklad = obl.uloz(antena((1602,), (1575,)))
        self.assertFalse(uklad.miesci_sie)
        self.assertTrue(uklad.uwagi)

    def test_przedzialy_sa_rozlaczne(self):
        dobre = symulacja.Wynik(50, 4, -10, 0)
        zle = replace(dobre, impedancja=500)
        skan = list(enumerate((dobre, dobre, zle, dobre, zle, dobre)))
        self.assertEqual(strojenie.przedzialy(skan, lambda w: w.swr < 2), [(0, 1), (3, 3), (5, 5)])


class Pomiar(unittest.TestCase):
    def test_s1p_i_przesuniecie(self):
        p = strojenie.dostroj(antena((1584.5, 51)))
        skan = strojenie.skanuj(p, 0)
        with tempfile.TemporaryDirectory() as katalog:
            plik = os.path.join(katalog, "pomiar.s1p")
            with open(plik, "w", encoding="utf-8") as f:
                f.write("! NanoVNA\n# HZ S RI R 50\n")
                for fr, w in skan:
                    f.write(f"{fr * 0.97e6:.0f} {w.odbicie:.6f} 0.0\n")
            self.assertAlmostEqual(raport.przesuniecie(raport.wczytaj_s1p(plik), skan, p.pasma[0]), 0.97, delta=0.004)

    def test_niefizyczny_pomiar_jest_odrzucony(self):
        with tempfile.TemporaryDirectory() as katalog:
            plik = os.path.join(katalog, "zly.s1p")
            with open(plik, "w", encoding="utf-8") as f:
                f.write("# MHZ S RI R 50\n1500 1.02 0.0\n1510 0.5 0.0\n1520 0.5 0.0\n")
            with self.assertRaises(ValueError):
                raport.wczytaj_s1p(plik)


if __name__ == "__main__":
    unittest.main()
