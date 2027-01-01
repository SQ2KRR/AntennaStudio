"""Panel w standardzie dodatków SQ2KRR i dokumentacja zbudowanego projektu. Wymaga FreeCAD z oknem; bez niego testy są pomijane."""
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

os.environ.setdefault("SQ2KRR_JEZYK", "pl")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

try:
    import FreeCAD as App
    OKNO = bool(App.GuiUp)
except ImportError:
    OKNO = False

if OKNO:
    import FreeCADGui as Gui
    from PySide import QtWidgets
    from qfh_studio import dokumentacja_modelu, dokumentacja_wspolna, konstrukcje, miniatury, obliczenia, panel_wifi, projekt_modulu, studio, wifi
    from qfh_studio.konstrukcje import opisy
    from qfh_studio.panel_wspolny import PrzelacznikTrybu, bez_podpowiedzi


def czekaj(sekundy, warunek=lambda: False):
    koniec = time.time() + sekundy
    while time.time() < koniec and not warunek():
        QtWidgets.QApplication.processEvents()
        time.sleep(0.02)


@unittest.skipUnless(OKNO, "Wymaga FreeCAD z oknem")
class StandardPanelu(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        Gui.activateWorkbench("SrodowiskoQFH")
        cls.panel = next(p for p in Gui.getMainWindow().findChildren(studio.Studio))
        cls.panel.kategoria.ustaw("Krótkofalarstwo")
        cls.panel.zmien_kategorie()
        cls.panel.typ.ustaw("k:yagi")
        cls.panel.zmien_antene()
        cls.panel.rozpocznij()
        czekaj(240, lambda: not cls.panel.obliczenia_trwaja and cls.panel.projekt is not None)
        czekaj(1)

    def test_tryb_jest_wspolnym_przelacznikiem_i_numeruje_kroki(self):
        p = self.panel
        self.assertIsInstance(p.zaawansowane, PrzelacznikTrybu)
        p.zaawansowane.setChecked(False)
        self.assertEqual([k._krok[1] for k in p.kroki], [1, 2, 3])
        p.zaawansowane.setChecked(True)
        self.assertEqual([k._krok[1] for k in p.kroki], [0, 0, 0])
        self.assertEqual(bez_podpowiedzi(p), [])
        p.zaawansowane.setChecked(False)
        self.assertEqual(bez_podpowiedzi(p), [])

    def test_kazda_antena_ma_rysunek(self):
        znaki = miniatury.anten()
        for klucz in (*("k:" + k for k in konstrukcje.RODZINY), *("q:" + k for k in obliczenia.NAZWY_ANTEN), *("w:" + k for k in wifi.NAZWY)):
            self.assertIn(klucz, znaki)
        lista = self.panel.typ
        self.assertTrue(all(not lista.itemIcon(i).isNull() for i in range(lista.count())))

    def test_glowny_przycisk_stoi_nad_spokojnymi(self):
        p = self.panel
        uklad = p.zbuduj.parentWidget().layout()
        rzad = uklad.itemAt(uklad.indexOf(p.zbuduj) + 1).layout()
        self.assertEqual([rzad.itemAt(i).widget() for i in range(rzad.count())], [p.przerwij, p.eksport, p.eksport_3mf, p.dokumentacja])

    def test_dokumentacja_ma_druk_i_metal_z_projektu(self):
        grupa = self.panel.projekt
        dane = dokumentacja_modelu.dokument(grupa)
        drukowane = [c for c in dane.czesci if c.pochodzenie == "druk"]
        self.assertEqual(sum(c.ilosc for c in drukowane), len(projekt_modulu.drukowane(grupa)))
        self.assertTrue([c for c in dane.czesci if c.pochodzenie == "zakup" and c.ilosc > 1], "jednakowe śruby są jedną pozycją")
        self.assertEqual(sum(c.ilosc for c in dane.czesci), len([o for o in grupa.Wytworzone if "Shape" in o.PropertiesList or not o.Podglad.isNull()]))
        (_, _, wiersze), = dane.tabele
        self.assertEqual(len(wiersze), len([w for w in grupa.Wykaz if w.strip()]))
        widoki = dokumentacja_wspolna.obrazy(dane)
        with tempfile.TemporaryDirectory() as katalog:
            plik = os.path.join(katalog, "antena.pdf")
            dokumentacja_wspolna.zapisz_pdf(dane, plik, widoki)
            self.assertGreater(os.path.getsize(plik), 20000)


    def test_dokumentacja_z_panelu_ma_kolejnosc_skladania_i_zasilanie(self):
        kroki, zasilanie = self.panel.skladanie()
        zlozenie = self.panel._podaj_zlozenie()
        self.assertEqual((list(kroki), list(zasilanie)), (opisy.montaz(zlozenie), opisy.zasilanie(zlozenie)))
        dane = dokumentacja_modelu.dokument(self.panel.projekt, kroki, zasilanie)
        self.assertEqual(len(dane.kroki), len(kroki))
        self.assertGreater(len(dane.kroki), 2)
        tytuly = [tytul for tytul, _, _ in dane.tabele]
        self.assertEqual(len(tytuly), 2, "zasilanie i wykaz materiałów to osobne tabele")
        strona = dokumentacja_wspolna.tresc_html(dane, dokumentacja_wspolna.obrazy(dane))
        self.assertIn(dane.kroki[0][:40].split("<")[0].split("&")[0].split("„")[0], strona)


@unittest.skipUnless(OKNO, "Wymaga FreeCAD z oknem")
class DokumentacjaAntenyWifi(unittest.TestCase):
    """Anteny z osobnym edytorem trzymają części przy projekcie inaczej niż biblioteka konstrukcji, więc mają własną próbę."""

    @classmethod
    def setUpClass(cls):
        cls.panel = panel_wifi.pokaz()
        czekaj(1)
        cls.panel.rozpocznij()
        czekaj(240, lambda: not cls.panel.obliczenia_trwaja and cls.panel._projekt_istnieje())
        czekaj(1)

    def test_dokument_ma_czesci_kroki_i_zasilanie(self):
        kroki, zasilanie = self.panel.skladanie()
        dane = dokumentacja_modelu.dokument(self.panel.projekt, kroki, zasilanie)
        self.assertTrue(all(not c.bryla.isNull() for c in dane.czesci))
        self.assertTrue([c for c in dane.czesci if c.pochodzenie == "druk"])
        self.assertTrue([c for c in dane.czesci if c.pochodzenie == "zakup"], "druty i złącze mają kształt poglądowy, więc też są na rysunku")
        self.assertEqual(len(dane.kroki), len(kroki))
        self.assertGreater(len(dane.kroki), 1)
        self.assertEqual(len(dane.tabele[0][2]), len(zasilanie))
        self.assertEqual(bez_podpowiedzi(self.panel), [])


if __name__ == "__main__":
    unittest.main()
