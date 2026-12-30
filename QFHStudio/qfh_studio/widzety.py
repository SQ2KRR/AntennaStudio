"""Wygląd STUDIO „Kaliber" i kontrolki panelu."""
from qfh_studio.jezyk import T, jezyk

from math import log

try:
    from PySide import QtCore, QtGui, QtWidgets
except ImportError:  # poza FreeCADem (testy, składanie PDF)
    from PySide6 import QtCore, QtGui, QtWidgets

BARWY = dict(base="#121418", panel="#1b1e23", raised="#23272d", sunken="#0d0f12", line="#30353d",
             field="#69727e", ink="#e9ecf0", muted="#b3bac4", faint="#959eaa", on="#0d0f12",
             scale="#5a626d", ok="#52c46e", warn="#f2b53c", error="#ff6b6b", accent="#b39af5", tint="#2d2940")

STYL = """
#QFHStudio {{ color: {ink}; background: {panel}; }}
#QFHStudio, #QFHStudio QWidget {{ background: {panel}; color: {ink}; font-family: 'IBM Plex Sans','Segoe UI','Noto Sans'; font-size: 13px; }}
#QFHStudio::title {{ background: {raised}; color: {ink}; padding: 5px; }}
#QFHStudio QLabel[rola="tytul"] {{ font-size: 18px; font-weight: 600; }}
#QFHStudio QLabel[rola="sekcja"] {{ color: {accent}; font-size: 12px; font-weight: 600; border-top: 1px solid {line}; padding-top: 10px; margin-top: 4px; }}
#QFHStudio QLabel[rola="opis"] {{ color: {muted}; }}
#QFHStudio QLabel[rola="stan"] {{ background: {raised}; border: 1px solid {line}; border-radius: 4px; padding: 8px; }}
#QFHStudio QLabel[poziom="ok"] {{ border-color: {ok}; }}
#QFHStudio QLabel[poziom="uwaga"] {{ border-color: {warn}; }}
#QFHStudio QLabel[poziom="blad"] {{ border-color: {error}; }}
#QFHStudio QPushButton {{ background: {base}; border: 1px solid {field}; border-radius: 4px; min-height: 26px; padding: 2px 8px; }}
#QFHStudio QPushButton:hover {{ background: {raised}; border-color: {accent}; }}
#QFHStudio QPushButton:checked {{ background: {tint}; border-color: {accent}; font-weight: 600; }}
#QFHStudio QPushButton[rola="glowny"] {{ background: {accent}; color: {on}; border-color: {accent}; font-weight: 600; min-height: 32px; }}
#QFHStudio QPushButton[rola="sekcja"] {{ background: {raised}; border: none; border-left: 3px solid {accent}; border-radius: 0; text-align: left; font-weight: 600; min-height: 30px; padding-left: 10px; }}
#QFHStudio QPushButton[rola="sekcja"]:hover {{ background: {tint}; }}
#QFHStudio QComboBox {{ background: {base}; border: 1px solid {field}; border-radius: 2px; min-height: 26px; padding: 0 6px; }}
#QFHStudio QComboBox QAbstractItemView {{ background: {base}; color: {ink}; selection-background-color: {tint}; }}
#QFHStudio QProgressBar {{ border: none; background: {sunken}; max-height: 4px; }}
#QFHStudio QProgressBar::chunk {{ background: {accent}; }}
#QFHStudio QPushButton:disabled {{ color: {faint}; background: {sunken}; border-color: {line}; }}
#QFHStudio QDoubleSpinBox {{ background: {base}; border: 1px solid {field}; border-radius: 2px; min-height: 26px; padding: 0 6px; font-family: 'IBM Plex Mono','Consolas','DejaVu Sans Mono'; }}
#QFHStudio QDoubleSpinBox:focus {{ border-color: {accent}; }}
#QFHStudio QCheckBox {{ spacing: 8px; min-height: 24px; }}
#QFHStudio QCheckBox::indicator {{ width: 14px; height: 14px; border: 1px solid {field}; border-radius: 2px; background: {base}; }}
#QFHStudio QCheckBox::indicator:checked {{ background: {accent}; border-color: {accent}; }}
#QFHStudio QScrollArea {{ border: none; }}
#QFHStudio QTabWidget::pane {{ border: none; border-top: 1px solid {line}; }}
#QFHStudio QTabBar {{ background: {panel}; }}
#QFHStudio QTabBar::tab {{ background: {panel}; color: {muted}; border: none; border-bottom: 3px solid transparent; padding: 7px 13px; }}
#QFHStudio QTabBar::tab:hover {{ color: {ink}; }}
#QFHStudio QTabBar::tab:selected {{ color: {ink}; border-bottom-color: {accent}; font-weight: 600; }}
#QFHStudio QScrollBar:vertical {{ background: transparent; width: 10px; }}
#QFHStudio QScrollBar::handle:vertical {{ background: {line}; border-radius: 4px; min-height: 32px; margin: 2px; }}
#QFHStudio QScrollBar::add-line:vertical, #QFHStudio QScrollBar::sub-line:vertical {{ height: 0; background: transparent; border: none; }}
#QFHStudio QScrollBar::add-page:vertical, #QFHStudio QScrollBar::sub-page:vertical {{ background: transparent; }}
""".format(**BARWY)


class Noniusz(QtWidgets.QSlider):
    """Wskaźnik nad podziałką. Rysowany ręcznie, bo QSS nie rysuje kresek."""

    def __init__(self):
        super().__init__(QtCore.Qt.Horizontal)
        self.setRange(0, 1000)
        self.setMinimumHeight(26)

    def paintEvent(self, zdarzenie):
        r = QtGui.QPainter(self)
        szer, dol = self.width() - 12, self.height() - 4
        for i in range(41):
            x = 6 + szer * i / 40
            r.setPen(QtGui.QColor(BARWY["field" if i % 10 == 0 else "scale"]))
            r.drawLine(QtCore.QPointF(x, dol), QtCore.QPointF(x, dol - (9 if i % 10 == 0 else 5)))
        x = 6 + szer * self.value() / 1000
        r.setRenderHint(QtGui.QPainter.Antialiasing)
        r.setPen(QtCore.Qt.NoPen)
        r.setBrush(QtGui.QColor(BARWY["accent"]))
        r.drawPolygon(QtGui.QPolygonF([QtCore.QPointF(*q) for q in
                                       ((x - 5, 2), (x + 5, 2), (x + 5, 9), (x, 15), (x - 5, 9))]))

    # Motywy FreeCAD-a mają reguły :hover, a te włączają w Qt śledzenie myszy. Wtedy ruch
    # przychodzi także bez wciśniętego przycisku i samo najechanie kursorem zmieniało wymiary.
    def mousePressEvent(self, zdarzenie):
        if zdarzenie.button() != QtCore.Qt.LeftButton:
            zdarzenie.ignore()
            return
        self._przesun(zdarzenie)
        zdarzenie.accept()

    def mouseMoveEvent(self, zdarzenie):
        if not zdarzenie.buttons() & QtCore.Qt.LeftButton:
            zdarzenie.ignore()
            return
        self._przesun(zdarzenie)
        zdarzenie.accept()

    def mouseReleaseEvent(self, zdarzenie):
        zdarzenie.accept()

    def wheelEvent(self, zdarzenie):
        # Kółko ma przewijać panel, a nie po cichu zmieniać wymiary.
        zdarzenie.ignore()

    def _przesun(self, zdarzenie):
        x = zdarzenie.position().x() if hasattr(zdarzenie, "position") else zdarzenie.x()
        self.setValue(round((x - 6) / max(1, self.width() - 12) * 1000))


def _z_przecinkiem(tekst):
    """Kropka i przecinek znaczą to samo, niezależnie od języka."""
    return tekst.replace(",", ".") if jezyk() == "en" else tekst.replace(".", ",")


class PoleLiczby(QtWidgets.QDoubleSpinBox):
    """Znak dziesiętny zależy od języka dodatku, a nie systemu. Drugi znak też jest przyjmowany."""

    def __init__(self):
        super().__init__()
        self.setLocale(QtCore.QLocale("en_GB" if jezyk() == "en" else "pl_PL"))

    def validate(self, tekst, polozenie):
        return super().validate(_z_przecinkiem(tekst), polozenie)

    def valueFromText(self, tekst):
        return super().valueFromText(_z_przecinkiem(tekst))

    def wheelEvent(self, zdarzenie):
        zdarzenie.ignore()


class Lista(QtWidgets.QComboBox):
    """Lista wartości (klucz, opis)."""

    def __init__(self, pozycje):
        super().__init__()
        for klucz, opis in pozycje:
            self.addItem(T(opis), klucz)
        self.setSizeAdjustPolicy(QtWidgets.QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.setMinimumContentsLength(12)

    def wheelEvent(self, zdarzenie):
        zdarzenie.ignore()

    def wartosc(self):
        return self.currentData()

    def ustaw(self, klucz):
        self.setCurrentIndex(max(0, self.findData(klucz)))


class Suwak(QtWidgets.QWidget):
    """Opis, noniusz i dokładne pole. Skala logarytmiczna dla szerokich zakresów."""
    zmieniono = QtCore.Signal(float)

    def __init__(self, opis, od, do, jednostka="mm", miejsca=2, logarytmiczny=False, podpowiedz=""):
        super().__init__()
        jednostka = T(jednostka)
        self.od, self.do, self.logarytmiczny = od, do, logarytmiczny
        self.noniusz, self.pole = Noniusz(), PoleLiczby()
        self.pole.setRange(od, do)
        self.pole.setDecimals(miejsca)
        self.pole.setSingleStep(10 ** -miejsca * (5 if miejsca else 1))
        self.pole.setSuffix(f" {jednostka}" if jednostka else "")
        self.pole.setKeyboardTracking(False)
        self.pole.setFixedWidth(124)
        siatka = QtWidgets.QGridLayout(self)
        siatka.setContentsMargins(0, 2, 0, 2)
        siatka.setVerticalSpacing(0)
        siatka.addWidget(etykieta(opis, "opis"), 0, 0, 1, 2)
        siatka.addWidget(self.noniusz, 1, 0)
        siatka.addWidget(self.pole, 1, 1)
        from .pomoc import OPISY
        self.setToolTip(podpowiedz or OPISY.get(opis, T("{0}. Zakres od {1:g} do {2:g} {3}. Wpisz dokładną wartość w polu liczbowym.").format(opis, od, do, jednostka)))
        self.noniusz.valueChanged.connect(self._z_noniusza)
        self.pole.valueChanged.connect(self._z_pola)

    def wartosc(self):
        return self.pole.value()

    def ustaw(self, wartosc):
        blokada = QtCore.QSignalBlocker(self.pole)
        self.pole.setValue(wartosc)
        del blokada
        self._ustaw_noniusz(self.pole.value())

    def ustaw_maksimum(self, do):
        self.do = do
        # Qt przycina wartość do nowego maksimum i zgłasza to jak zmianę użytkownika.
        blokada = QtCore.QSignalBlocker(self.pole)
        self.pole.setMaximum(do)
        del blokada
        self._ustaw_noniusz(self.pole.value())

    def _ustaw_noniusz(self, wartosc):
        blokada = QtCore.QSignalBlocker(self.noniusz)
        if self.logarytmiczny:
            ulamek = log(wartosc / self.od) / log(self.do / self.od)
        else:
            ulamek = (wartosc - self.od) / (self.do - self.od)
        self.noniusz.setValue(round(1000 * ulamek))
        del blokada
        self.noniusz.update()

    def _z_noniusza(self, polozenie):
        u = polozenie / 1000
        self.ustaw(self.od * (self.do / self.od) ** u if self.logarytmiczny
                   else self.od + (self.do - self.od) * u)
        self.zmieniono.emit(self.wartosc())

    def _z_pola(self, wartosc):
        self._ustaw_noniusz(wartosc)
        self.zmieniono.emit(wartosc)


class Sekcja(QtWidgets.QWidget):
    """Zwijana grupa ustawień z nagłówkiem do kliknięcia."""

    def __init__(self, tytul, otwarta=False):
        super().__init__()
        self.tytul = tytul
        self.naglowek = QtWidgets.QPushButton()
        self.naglowek.setProperty("rola", "sekcja")
        self.naglowek.setCheckable(True)
        self.naglowek.setToolTip(T("Rozwija albo zwija tę grupę ustawień. Zwinięte ustawienia nadal działają."))
        self.srodek = QtWidgets.QWidget()
        self.uklad = QtWidgets.QVBoxLayout(self.srodek)
        self.uklad.setContentsMargins(0, 2, 0, 8)
        calosc = QtWidgets.QVBoxLayout(self)
        calosc.setContentsMargins(0, 0, 0, 0)
        calosc.setSpacing(2)
        calosc.addWidget(self.naglowek)
        calosc.addWidget(self.srodek)
        self.naglowek.toggled.connect(self._pokaz)
        self.naglowek.setChecked(otwarta)
        self._pokaz(otwarta)

    def dodaj(self, *kontrolki):
        for k in kontrolki:
            self.uklad.addWidget(k)

    def _pokaz(self, otwarta):
        self.srodek.setVisible(otwarta)
        self.naglowek.setText(("▾  " if otwarta else "▸  ") + self.tytul)


class Wybor(QtWidgets.QWidget):
    """Przyciski, z których wciśnięty jest dokładnie jeden."""
    zmieniono = QtCore.Signal(int)

    def __init__(self, opisy):
        super().__init__()
        uklad = QtWidgets.QHBoxLayout(self)
        uklad.setContentsMargins(0, 2, 0, 2)
        uklad.setSpacing(4)
        self.grupa = QtWidgets.QButtonGroup(self)
        for i, opis in enumerate(opisy):
            guzik = QtWidgets.QPushButton(opis)
            guzik.setCheckable(True)
            self.grupa.addButton(guzik, i)
            uklad.addWidget(guzik, 1)
        self.grupa.idClicked.connect(self.zmieniono)

    def wartosc(self):
        return self.grupa.checkedId()

    def ustaw(self, i):
        self.grupa.button(i).setChecked(True)


def etykieta(tekst, rola):
    e = QtWidgets.QLabel(tekst)
    e.setProperty("rola", rola)
    e.setWordWrap(True)
    return e


def guzik(tekst, akcja, rola=""):
    g = QtWidgets.QPushButton(tekst)
    g.setProperty("rola", rola)
    g.clicked.connect(lambda *_: akcja())
    return g
