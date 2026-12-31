"""Projekt anteny w JSON: zgodność ze starszymi plikami, komunikaty o błędach, serie i bezpieczny zapis.

Moduł korzysta z definicji mechaniki, a ta z FreeCAD-a. Bez FreeCAD-a na ścieżce testy są pomijane.
"""
import json
import os
import sys
import tempfile
import unittest
from dataclasses import asdict, replace
from pathlib import Path

DODATEK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(DODATEK))
os.environ.setdefault("SQ2KRR_JEZYK", "pl")

try:
    from qfh_studio import obliczenia as obl, projekt_json as pj
    from qfh_studio.montaz import definicja
    BRAK_FREECAD = False
except ImportError:
    BRAK_FREECAD = True

WZORCE = DODATEK / "qfh_studio" / "wzorce"
STARE = Path(__file__).resolve().parent / "dane" / "json_1"       # pliki zapisane przez wydanie 11.0
# Wymiary czarnej anteny i jej serii: średnica po zewnętrznej stronie drutu, ramki w osi drutu.
SERIA = {95: (47.5892, 68.4, 49.4), 100: (50.0, 72.0, 52.0), 105: (52.4108, 75.6, 54.6)}
# Tych pól wydanie 10.0 jeszcze nie zapisywało.
DODANE_W_11 = ("obrotowa", "romby_klosza", "romby_bazy", "podzialka", "wypuklosc", "uszczelniona_komora")


def tekst(nazwa, folder=WZORCE):
    return (Path(folder) / f"{nazwa}.json").read_text(encoding="utf-8")


def zmieniony(nazwa="RTK_100", **zmiany):
    """Wzorzec z podmienionymi polami. Klucz „sekcja__pole” wskazuje pole w sekcji, a wartość USUN je kasuje."""
    dane = json.loads(tekst(nazwa))
    for klucz, wartosc in zmiany.items():
        *sciezka, pole = klucz.split("__")
        miejsce = dane
        for krok in sciezka:
            miejsce = miejsce[int(krok)] if krok.isdigit() else miejsce[krok]
        if wartosc is USUN:
            del miejsce[pole]
        else:
            miejsce[pole] = wartosc
    return json.dumps(dane)


USUN = object()


@unittest.skipIf(BRAK_FREECAD, "brak FreeCAD-a na ścieżce Pythona")
class Wzorce(unittest.TestCase):
    def test_kazdy_wzorzec_wczytuje_sie_i_zapisuje_bez_zmian(self):
        for plik in sorted(WZORCE.glob("*.json")):
            with self.subTest(plik=plik.name):
                oryginal = plik.read_text(encoding="utf-8")
                self.assertEqual(pj.zapisz(*pj.wczytaj(oryginal)) + "\n", oryginal)
                self.assertEqual(json.loads(oryginal)["format"], f"{pj.FORMAT}-{pj.WERSJA}")

    def test_wymiary_serii_rtk(self):
        for rodzaj in ("RTK", "Teren"):
            for procent, wymiary in SERIA.items():
                with self.subTest(wzorzec=f"{rodzaj}_{procent}"):
                    p, m, _ = pj.wczytaj(tekst(f"{rodzaj}_{procent}"))
                    self.assertEqual(tuple(pj.pomiar(p)), wymiary)
                    self.assertEqual(p.drut, 1.784)
                    self.assertAlmostEqual(p.skret, 0.5)
                    self.assertTrue(p.prawoskretna)
                    self.assertEqual(m.stopka_m, 20)

    def test_srednica_w_osi_drutu(self):
        p, _, _ = pj.wczytaj(tekst("RTK_100"))
        self.assertAlmostEqual(2 * obl.uloz(p).petle[0].promien, 48.216, places=6)

    def test_skalowanie_osi_drutu_bez_skalowania_drutu(self):
        p, _, _ = pj.wczytaj(tekst("RTK_100"))
        for procent, wymiary in SERIA.items():
            q = pj.skalowane(p, procent)
            for policzone, wzor in zip(pj.pomiar(q), wymiary):
                self.assertAlmostEqual(policzone, wzor, places=4)
            self.assertEqual(q.drut, p.drut)

    def test_wysokosci_po_zewnetrznej_stronie_sa_wieksze_o_drut(self):
        p, _, _ = pj.wczytaj(tekst("RTK_100"))
        w_osi, zewn = pj.pomiar(p), pj.pomiar(p, True)
        self.assertEqual(w_osi[0], zewn[0])
        for a, b in zip(w_osi[1:], zewn[1:]):
            self.assertAlmostEqual(b - a, p.drut, places=6)
        self.assertEqual(pj.pomiar(pj.odwroc(p, zewn, True)), w_osi)

    def test_kalibracja_nie_dziala_dwa_razy(self):
        p, _, _ = pj.wczytaj(tekst("RTK_100"))
        skalowany = replace(p, pasma=(replace(p.pasma[0], skala=0.93),))
        self.assertEqual(pj.pomiar(pj.odwroc(skalowany, [50.0, 72.0, 52.0])), [50.0, 72.0, 52.0])


@unittest.skipIf(BRAK_FREECAD, "brak FreeCAD-a na ścieżce Pythona")
class StarszePliki(unittest.TestCase):
    def test_plik_z_11_0_daje_te_same_wymiary_i_stare_zachowanie(self):
        for nazwa in ("RTK_100", "Teren_100", "L1"):
            with self.subTest(plik=nazwa):
                stary = json.loads(tekst(nazwa, STARE))
                self.assertEqual(stary["format"], "GeneratorAnten-QFH-1")
                p, m, s = pj.wczytaj(json.dumps(stary))
                # Pola dodane w 12.0 dostają wartości, przy których model wygląda jak w 11.0.
                self.assertEqual((p.rura_scianka, m.jednoczesciowa), (0.0, False))
                for sekcja, obiekt in (("antena", p), ("mechanika", m), ("strojenie", s)):
                    for pole, wartosc in stary[sekcja].items():
                        if pole not in ("pasma", "krzywa"):
                            self.assertEqual(asdict(obiekt)[pole], wartosc, f"{sekcja}.{pole}")
                if m.suwmiarka:
                    self.assertEqual(pj.pomiar(p, m.po_zewnatrz), [stary["wymiary_mm"][k] for k in pj.WYMIARY])

    def test_plik_z_10_0_bez_pol_dodanych_w_11(self):
        stary = json.loads(tekst("RTK_100", STARE))
        for pole in DODANE_W_11:
            del stary["mechanika"][pole]
        p, m, _ = pj.wczytaj(json.dumps(stary))
        self.assertEqual((m.obrotowa, m.uszczelniona_komora, m.podzialka, m.wypuklosc), (False, False, 6.0, 0.65))
        self.assertEqual(pj.pomiar(p), [50.0, 72.0, 52.0])

    def test_w_biezacej_wersji_brak_pola_jest_bledem(self):
        with self.assertRaisesRegex(pj.BladProjektu, "mechanika.jednoczesciowa"):
            pj.wczytaj(zmieniony(mechanika__jednoczesciowa=USUN))
        with self.assertRaisesRegex(pj.BladProjektu, "antena.rura_scianka"):
            pj.wczytaj(zmieniony(antena__rura_scianka=USUN))

    def test_nowszy_format_prosi_o_aktualizacje(self):
        with self.assertRaisesRegex(pj.BladProjektu, "nowszy program"):
            pj.wczytaj(zmieniony(format=f"{pj.FORMAT}-{pj.WERSJA + 1}"))

    def test_nieznane_wersje(self):
        for znacznik in (f"{pj.FORMAT}-0", f"{pj.FORMAT}-x", f"{pj.FORMAT}-", "Inny-1", 7, None):
            with self.subTest(format=znacznik), self.assertRaises(pj.BladProjektu):
                pj.wczytaj(zmieniony(format=znacznik))


@unittest.skipIf(BRAK_FREECAD, "brak FreeCAD-a na ścieżce Pythona")
class Bledy(unittest.TestCase):
    """Każdy komunikat ma nazwać pole i powiedzieć, jak je poprawić."""

    def blad(self, tresc):
        with self.assertRaises(pj.BladProjektu) as zlapany:
            pj.wczytaj(tresc)
        return str(zlapany.exception)

    def test_zakres_z_nazwa_pola_wartoscia_i_jednostka(self):
        komunikat = self.blad(zmieniony(antena__scianka=99))
        for fragment in ("antena.scianka", "99 mm", "1-3 mm"):
            self.assertIn(fragment, komunikat)
        self.assertIn("antena.pasma[0].f", self.blad(zmieniony(antena__pasma__0__f=5)))
        self.assertIn("mechanika.luz_stopki", self.blad(zmieniony(mechanika__luz_stopki=2.0)))

    def test_typy(self):
        self.assertIn("ma być liczbą", self.blad(zmieniony(antena__drut="1.784")))
        self.assertIn("ma być liczbą", self.blad(zmieniony(antena__drut=True)))
        self.assertIn("liczbą całkowitą", self.blad(zmieniony(antena__segmenty=1.5)))
        self.assertIn("true albo false", self.blad(zmieniony(mechanika__oslona=1)))
        self.assertIn("tekstem", self.blad(zmieniony(mechanika__gwint=12)))
        self.assertIn("obiektem", self.blad(zmieniony(antena=[1, 2])))
        self.assertIn("obiektem", self.blad(zmieniony(antena__krzywa=3)))
        self.assertIn("listą", self.blad(zmieniony(antena__pasma={})))
        self.assertIn("listą", self.blad(zmieniony(antena__pasma=[])))

    def test_dozwolone_wartosci(self):
        komunikat = self.blad(zmieniony(mechanika__stopka_m=22))
        self.assertIn("mechanika.stopka_m", komunikat)
        self.assertIn("20", komunikat)
        self.assertIn("antena.szkielet", self.blad(zmieniony(antena__szkielet="stalowy")))

    def test_liczby_nieskonczone_i_za_duze(self):
        surowy = tekst("RTK_100")
        for zla in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(liczba=zla):
                self.assertIn(zla.lstrip("-"), self.blad(surowy.replace('"scianka": 3.0', f'"scianka": {zla}')))
        self.assertIn("antena.swr_cel", self.blad(zmieniony(antena__swr_cel=1e300)))

    def test_brak_i_nadmiar_pol(self):
        self.assertIn("antena.drut", self.blad(zmieniony(antena__drut=USUN)))
        self.assertIn("mechanika.oslona_scianka", self.blad(zmieniony(mechanika__oslona_scianka=USUN)))
        komunikat = self.blad(zmieniony(mechanika__oslona_sciana=2.0))
        self.assertIn("mechanika.oslona_sciana", komunikat)
        self.assertIn("literówkę", komunikat)
        self.assertIn("dodatek", self.blad(zmieniony(dodatek={})))
        self.assertIn("strojenie", self.blad(zmieniony(strojenie=USUN)))

    def test_obcy_plik(self):
        self.assertIn("definicja złącza", self.blad(json.dumps({"format": definicja.FORMAT, "wersja": 1})))
        self.assertIn("nie jest poprawny JSON", self.blad("{to nie json"))
        self.assertIn("wiersz 1", self.blad("{to nie json"))
        self.assertIn("nawiasach klamrowych", self.blad("[1, 2, 3]"))
        self.assertIn("format", self.blad("{}"))
        self.assertIn("znaków", self.blad(" " * (pj.NAJWIEKSZY_PLIK + 1)))
        self.assertIn("zagnieżdżony", self.blad("[" * 100000))

    def test_wymiary_z_suwmiarki(self):
        self.assertIn("wymiary_mm", self.blad(zmieniony(wymiary_mm=USUN)))
        self.assertIn("wymiary_mm", self.blad(zmieniony("L1", wymiary_mm={"srednica_zewnetrzna": 50.0, "duza": 72.0, "mala": 52.0})))
        self.assertIn("Mała ramka", self.blad(zmieniony(wymiary_mm__mala=80.0)))
        self.assertIn("wymiary_mm.duza", self.blad(zmieniony(wymiary_mm__duza="72")))
        self.assertIn("mniejsza niż sam drut", self.blad(zmieniony(wymiary_mm__srednica_zewnetrzna=1.0)))
        self.assertIn("generator buduje", self.blad(zmieniony(wymiary_mm__srednica_zewnetrzna=500.0)))

    def test_szerokosc_pasma_wzgledem_czestotliwosci(self):
        self.assertIn("antena.pasma[0].szerokosc", self.blad(zmieniony(antena__pasma__0__szerokosc=1380.0)))

    def test_definicja_zlacza_w_projekcie(self):
        self.assertIn("mechanika.zlacze", self.blad(zmieniony(mechanika__zlacze="{zepsute")))
        self.assertIn("zbyt długie", self.blad(zmieniony(mechanika__rura="x" * (pj.NAJWIEKSZY_PLIK // 5 + 1))))

    def test_tekst_z_pliku_nie_jest_wykonywany(self):
        """Wartości są tylko porównywane z listą dozwolonych. Polecenie wpisane w pole zostaje odrzuconym tekstem."""
        znacznik = Path(tempfile.gettempdir()) / "generator_anten_proba_wykonania"
        znacznik.unlink(missing_ok=True)
        polecenie = f"__import__('pathlib').Path({str(znacznik)!r}).touch()"
        for pole in ("mechanika__gwint", "mechanika__mocowanie", "antena__topologia", "format"):
            with self.subTest(pole=pole), self.assertRaises(pj.BladProjektu):
                pj.wczytaj(zmieniony(**{pole: polecenie}))
        self.assertFalse(znacznik.exists())
        zrodlo = (DODATEK / "qfh_studio" / "projekt_json.py").read_text(encoding="utf-8")
        for zakazane in ("eval(", "exec(", "pickle", "__import__", "compile("):
            self.assertNotIn(zakazane, zrodlo)


@unittest.skipIf(BRAK_FREECAD, "brak FreeCAD-a na ścieżce Pythona")
class Serie(unittest.TestCase):
    def test_procenty(self):
        self.assertEqual(pj.procenty_serii(95, 105, 5), [95, 100, 105])
        self.assertEqual(pj.procenty_serii(100, 100, 5), [100])
        self.assertEqual(pj.procenty_serii(95, 104, 5), [95, 100, 104])      # górna granica zawsze trafia do serii
        self.assertEqual(len(pj.procenty_serii(90, 110, 1)), 21)

    def test_odmowy(self):
        for od, do, krok, fragment in ((105, 95, 5, "nie większe"), (40, 100, 5, "50-150"), (95, 105, 0.1, "za mały"), (50, 150, 1, "najwyżej")):
            with self.subTest(od=od, do=do, krok=krok), self.assertRaisesRegex(ValueError, fragment):
                pj.procenty_serii(od, do, krok)

    def test_katalog_serii_nie_nadpisuje_poprzedniego(self):
        with tempfile.TemporaryDirectory() as folder:
            pierwszy = pj.wolny_katalog(folder, "Seria_QFH")
            pierwszy.mkdir()
            drugi = pj.wolny_katalog(folder, "Seria_QFH")
            drugi.mkdir()
            self.assertEqual((pierwszy.name, drugi.name, pj.wolny_katalog(folder, "Seria_QFH").name), ("Seria_QFH", "Seria_QFH_2", "Seria_QFH_3"))


@unittest.skipIf(BRAK_FREECAD, "brak FreeCAD-a na ścieżce Pythona")
class Zapis(unittest.TestCase):
    def test_przerwany_zapis_zostawia_poprzedni_plik(self):
        with tempfile.TemporaryDirectory() as folder:
            plik = Path(folder) / "Antena.json"
            pj.zapisz_plik(plik, "dobry projekt")
            prawdziwa = os.replace

            def zepsuta(*_):
                raise OSError("dysk pełny")
            os.replace = zepsuta
            try:
                with self.assertRaises(OSError):
                    pj.zapisz_plik(plik, "ucięty")
            finally:
                os.replace = prawdziwa
            self.assertEqual(plik.read_text(encoding="utf-8"), "dobry projekt")
            self.assertEqual([x.name for x in Path(folder).iterdir()], ["Antena.json"])

    def test_plik_nie_zawiera_bryl_ani_wynikow(self):
        dane = json.loads(pj.zapisz(*pj.wczytaj(tekst("Teren_100"))))
        self.assertEqual(set(dane), {"format", "antena", "mechanika", "strojenie", "wymiary_mm"})

    def test_bez_suwmiarki_nie_ma_wymiarow(self):
        self.assertNotIn("wymiary_mm", json.loads(pj.zapisz(*pj.wczytaj(tekst("L1")))))


@unittest.skipIf(BRAK_FREECAD, "brak FreeCAD-a na ścieżce Pythona")
class OpisFormatu(unittest.TestCase):
    """Opis formatu powstaje z kodu, więc nowe pole bez opisu albo nieodświeżony plik to błąd testu, a nie niespodzianka u użytkownika."""

    @classmethod
    def setUpClass(cls):
        import importlib.util
        wzor = importlib.util.spec_from_file_location("zbuduj_format_json", DODATEK / "docs" / "zbuduj_format_json.py")
        cls.skrypt = importlib.util.module_from_spec(wzor)
        wzor.loader.exec_module(cls.skrypt)

    def test_kazde_pole_ma_opis(self):
        from dataclasses import fields
        for tabela, _, klasa in self.skrypt.SEKCJE:
            self.assertEqual(sorted(self.skrypt.OPISY[tabela]), sorted(f.name for f in fields(klasa)), tabela)
        self.assertEqual(sorted(self.skrypt.OPISY["wymiary_mm"]), sorted(pj.WYMIARY))

    def test_plik_odpowiada_kodowi(self):
        self.assertEqual((DODATEK / "docs" / "FORMAT_JSON.md").read_text(encoding="utf-8"), self.skrypt.tresc(),
                         "Uruchom docs/zbuduj_format_json.py: opis formatu jest starszy niż kod.")


if __name__ == "__main__":
    unittest.main()
