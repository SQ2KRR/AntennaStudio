"""Obsługa myszy i pól liczbowych. Wymaga PySide6 albo PySide2; bez nich testy są pomijane."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    from qfh_studio.widzety import QtCore, QtWidgets, Suwak
    try:
        from PySide6.QtTest import QTest
    except ImportError:
        from PySide2.QtTest import QTest
    BRAK_QT = False
except ImportError:
    BRAK_QT = True

# Taka reguła jest w FreeCAD.qss i włącza śledzenie myszy, które w 0.1.0 zmieniało wartości.
MOTYW = "QSlider:hover { background: gray; } QSlider::handle:horizontal:hover { background: white; }"


@unittest.skipIf(BRAK_QT, "brak PySide")
class Mysz(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.aplikacja = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
        cls.aplikacja.setStyleSheet(MOTYW)

    def setUp(self):
        self.suwak = Suwak("Próba", 0, 100, "MHz", 2)
        self.suwak.resize(400, 60)
        self.suwak.show()
        self.suwak.ustaw(50)
        QTest.qWait(30)
        self.noniusz = self.suwak.noniusz

    def test_motyw_rzeczywiscie_wlacza_sledzenie(self):
        self.assertTrue(self.noniusz.hasMouseTracking())

    def test_najechanie_nie_zmienia_wartosci(self):
        for x in (10, 60, 200):
            QTest.mouseMove(self.noniusz, QtCore.QPoint(x, 10))
            QTest.qWait(20)
        self.assertEqual(self.suwak.wartosc(), 50)

    def test_prawy_przycisk_nie_zmienia_wartosci(self):
        QTest.mouseClick(self.noniusz, QtCore.Qt.RightButton, QtCore.Qt.NoModifier, QtCore.QPoint(20, 10))
        self.assertEqual(self.suwak.wartosc(), 50)

    def test_lewy_przycisk_ustawia(self):
        QTest.mouseClick(self.noniusz, QtCore.Qt.LeftButton, QtCore.Qt.NoModifier, QtCore.QPoint(20, 10))
        self.assertLess(self.suwak.wartosc(), 20)

    def test_klawiatura_przecinek_i_kropka(self):
        for wpis in ("12,5", "12.5"):
            self.suwak.ustaw(50)
            edytor = self.suwak.pole.lineEdit()
            edytor.selectAll()
            QTest.keyClicks(edytor, wpis)
            QTest.keyClick(edytor, QtCore.Qt.Key_Return)
            self.assertAlmostEqual(self.suwak.wartosc(), 12.5)

    def test_nowe_maksimum_nie_udaje_zmiany_uzytkownika(self):
        zgloszone = []
        self.suwak.zmieniono.connect(zgloszone.append)
        self.suwak.ustaw_maksimum(30)
        self.assertEqual((self.suwak.wartosc(), zgloszone), (30, []))


if __name__ == "__main__":
    unittest.main()
