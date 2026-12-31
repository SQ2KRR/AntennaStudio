"""Wygląd STUDIO „Kaliber" i kontrolki panelu."""
from qfh_studio.jezyk import T, jezyk

from math import log

try:
    from PySide import QtCore, QtGui, QtWidgets
except ImportError:  # poza FreeCADem (testy, składanie PDF)
    from PySide6 import QtCore, QtGui, QtWidgets

from . import profile, wyglad  # noqa: E402  dopiero po wyborze PySide powyżej

# Nazwy barw używane na wykresach i noniuszu → nazwy ze wspólnego wyglądu dodatków.
NAZWY_BARW = {"base": "powierzchnia", "line": "linia", "field": "linia_pola", "ink": "tekst", "muted": "tekst_drugi",
              "faint": "tekst_trzeci", "scale": "skala", "accent": "akcent"}


def barwa(nazwa):
    return QtGui.QColor(wyglad.barwy()[NAZWY_BARW[nazwa]])


def role(k):
    """Elementy paneli, których nie opisuje wspólny wygląd (wyglad.py)."""
    return f"""
QLabel[rola="tytul"] {{ font-weight: 600; }}
QLabel[rola="sekcja"] {{ color: {k['akcent']}; font-weight: 600; border-top: 1px solid {k['linia']}; padding-top: 10px; margin-top: 4px; }}
QLabel[rola="opis"] {{ color: {k['tekst_drugi']}; }}
QLabel[rola="stan"] {{ background: {k['podniesienie']}; border: 1px solid {k['linia']}; border-radius: 4px; padding: 8px; }}
QLabel[poziom="ok"] {{ border-color: {k['ok']}; }}
QLabel[poziom="uwaga"] {{ border-color: {k['uwaga']}; }}
QLabel[poziom="blad"] {{ border-color: {k['blad']}; }}
QPushButton[rola="sekcja"] {{ background: {k['podniesienie']}; border: none; border-left: 3px solid {k['akcent']}; border-radius: 0;
  text-align: left; font-weight: 600; padding-left: 10px; }}
QPushButton[rola="sekcja"]:hover {{ background: {k['odcien']}; }}
"""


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
            r.setPen(barwa("field" if i % 10 == 0 else "scale"))
            r.drawLine(QtCore.QPointF(x, dol), QtCore.QPointF(x, dol - (9 if i % 10 == 0 else 5)))
        x = 6 + szer * self.value() / 1000
        r.setRenderHint(QtGui.QPainter.Antialiasing)
        r.setPen(QtCore.Qt.NoPen)
        r.setBrush(barwa("accent"))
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


class Wzmocnienie(QtWidgets.QWidget):
    """Trzy przyciski, które ustawiają naraz grubości części. Każdy suwak można potem poprawić osobno."""

    def __init__(self, akcja):
        super().__init__()
        uklad = QtWidgets.QGridLayout(self)
        uklad.setContentsMargins(0, 2, 0, 2)
        uklad.setSpacing(4)
        uklad.addWidget(etykieta(T("Ustaw wytrzymałość części"), "opis"), 0, 0, 1, 3)
        for stopien, opis in enumerate(profile.NAZWY):
            g = guzik(opis, lambda s=stopien: akcja(s))
            g.setToolTip(T("Ustawia grubości ścianek, płyt i śrub w tym edytorze. Potem możesz poprawić każdy suwak osobno."))
            uklad.addWidget(g, 1, stopien)


def dostepna(kontrolka, tak, powod=""):
    """Włącza albo wyłącza kontrolkę. Wyłączona mówi w podpowiedzi, dlaczego, i co ją odblokuje.

    Zwykłą podpowiedź odkładamy dopiero w chwili wyłączenia, bo panel nadaje podpowiedzi także po zbudowaniu kontrolek.
    """
    odlozona = kontrolka.property("podpowiedz")
    if tak and odlozona is not None:
        kontrolka.setToolTip(odlozona)
        kontrolka.setProperty("podpowiedz", None)
    elif not tak and powod:
        if odlozona is None:
            kontrolka.setProperty("podpowiedz", kontrolka.toolTip())
        kontrolka.setToolTip(powod)
    kontrolka.setEnabled(tak)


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
