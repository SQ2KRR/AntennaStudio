"""Start środowiska tak, jak robi to FreeCAD: exec z osobnymi nazwami globalnymi i lokalnymi."""

from pathlib import Path
import sys
import types
import unittest
from unittest import mock

from qfh_studio.program import NAZWA

DOM = Path(__file__).resolve().parents[1]


class Start(unittest.TestCase):
    def setUp(self):
        self.polecenia, self.srodowiska = {}, []
        gui = types.SimpleNamespace(Workbench=object, addCommand=self.polecenia.__setitem__, addWorkbench=self.srodowiska.append)
        obiekty = types.SimpleNamespace(IKONA="ikony/qfh.svg")
        # Zwykły import nie wykryłby nazwy niewidocznej w klasie, a wtedy dodatek znika z listy środowisk.
        podmiany = mock.patch.dict(sys.modules, {"FreeCADGui": gui, "qfh_studio.obiekty": obiekty})
        podmiany.start()
        self.addCleanup(podmiany.stop)
        pakiet = mock.patch("qfh_studio.obiekty", obiekty, create=True)
        pakiet.start()
        self.addCleanup(pakiet.stop)
        exec(compile((DOM / "InitGui.py").read_text(encoding="utf-8"), "InitGui.py", "exec"), {}, {})

    def test_srodowisko_ma_nazwe_z_opisu_dodatku(self):
        self.assertEqual([s.MenuText for s in self.srodowiska], [NAZWA])

    def test_menu_uzywa_tylko_istniejacych_polecen(self):
        dodane = []
        srodowisko = self.srodowiska[0]
        srodowisko.appendToolbar = srodowisko.appendMenu = lambda nazwa, lista: dodane.append((nazwa, lista))
        srodowisko.Initialize()
        self.assertTrue(all(p in self.polecenia for _, lista in dodane for p in lista))
        self.assertIn(NAZWA, [nazwa for nazwa, _ in dodane])

    def test_kazde_polecenie_ma_nazwe_ikone_i_podpowiedz(self):
        for nazwa, polecenie in self.polecenia.items():
            opis = polecenie.GetResources()
            self.assertTrue(opis["MenuText"] and len(opis["ToolTip"]) > 15, nazwa)
            self.assertTrue((DOM / opis["Pixmap"]).is_file(), nazwa)


if __name__ == "__main__":
    unittest.main()
