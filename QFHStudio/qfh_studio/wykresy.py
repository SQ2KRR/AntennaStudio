"""Wykresy liniowe rysowane w Qt, bez matplotlib, którego FreeCAD nie gwarantuje."""
from qfh_studio.jezyk import T

from bisect import bisect_left

from .widzety import BARWY, QtCore, QtGui, QtWidgets

# Para sprawdzona pod kątem rozróżnialności przy zaburzeniach widzenia barw na ciemnym tle.
SERIE = ("#9478ea", "#c2702a")
LEWY, PRAWY, GORNY, DOLNY = 40, 12, 40, 22


class Wykres(QtWidgets.QWidget):
    """Tytuł, legenda, pas wymaganego pasma, linia celu i odczyt pod kursorem."""

    def __init__(self, tytul, jednostka_x, jednostka_y=""):
        super().__init__()
        self.tytul, self.jednostka_x, self.jednostka_y = tytul, jednostka_x, jednostka_y
        self.serie, self.okna, self.cel, self.zakres_y, self.kursor = [], (), None, (0, 1), None
        self.setMinimumHeight(170)
        self.setMouseTracking(True)

    def ustaw(self, serie, zakres_y=None, okna=(), cel=None):
        """`serie`: [(nazwa, xs, ys)], najwyżej dwie. `zakres_y` przycina nieciekawe wartości."""
        self.serie, self.okna, self.cel = serie, okna, cel
        wartosci = [y for _, _, ys in serie for y in ys]
        self.zakres_y = zakres_y or _z_zapasem(min(wartosci), max(wartosci))
        self.update()

    def sizeHint(self):
        return QtCore.QSize(380, 180)

    # --- Skale ---

    def _pole(self):
        return QtCore.QRectF(LEWY, GORNY, self.width() - LEWY - PRAWY, self.height() - GORNY - DOLNY)

    def _x(self, x):
        xs, pole = self.serie[0][1], self._pole()
        return pole.left() + (x - xs[0]) / (xs[-1] - xs[0]) * pole.width()

    def _y(self, y):
        (od, do), pole = self.zakres_y, self._pole()
        return pole.bottom() - (min(max(y, od), do) - od) / (do - od) * pole.height()

    # --- Rysowanie ---

    def paintEvent(self, zdarzenie):
        r = QtGui.QPainter(self)
        r.setRenderHint(QtGui.QPainter.Antialiasing)
        r.fillRect(self.rect(), QtGui.QColor("#16191e"))
        czcionka = r.font()
        czcionka.setPixelSize(12)
        r.setFont(czcionka)
        self._tekst(r, 8, 16, self.tytul, "ink")
        if not self.serie:
            self._tekst(r, 8, 60, T("Jeszcze nie obliczono."), "faint")
            return
        self._tlo(r)
        for (_, xs, ys), barwa in zip(self.serie, SERIE):
            r.setPen(QtGui.QPen(QtGui.QColor(barwa), 2))
            # Nieliczba (y != y) to brak wyniku, więc nie rysujemy jej wcale.
            r.drawPolyline(QtGui.QPolygonF([QtCore.QPointF(self._x(x), self._y(y)) for x, y in zip(xs, ys) if y == y]))
        self._legenda(r)
        self._odczyt(r)

    def _tekst(self, r, x, y, tekst, barwa):
        r.setPen(QtGui.QColor(BARWY[barwa]))
        r.drawText(QtCore.QPointF(x, y), tekst)

    def _tlo(self, r):
        pole = self._pole()
        for od, do in self.okna:
            lewy, prawy = (min(max(self._x(f), pole.left()), pole.right()) for f in (od, do))
            r.fillRect(QtCore.QRectF(lewy, pole.top(), max(prawy - lewy, 2), pole.height()), QtGui.QColor(148, 120, 234, 38))
        for y in _podzialka(*self.zakres_y):
            r.setPen(QtGui.QPen(QtGui.QColor(BARWY["line"]), 1))
            r.drawLine(QtCore.QPointF(pole.left(), self._y(y)), QtCore.QPointF(pole.right(), self._y(y)))
            self._tekst(r, 6, self._y(y) + 4, f"{y:g}", "faint")
        xs = self.serie[0][1]
        for x in _podzialka(xs[0], xs[-1]):
            self._tekst(r, self._x(x) - 12, self.height() - 6, f"{x:g}", "faint")
        if self.cel is not None:
            r.setPen(QtGui.QPen(QtGui.QColor(BARWY["muted"]), 1, QtCore.Qt.DashLine))
            r.drawLine(QtCore.QPointF(pole.left(), self._y(self.cel)), QtCore.QPointF(pole.right(), self._y(self.cel)))

    def _legenda(self, r):
        if len(self.serie) < 2:
            return
        x = 8
        for (nazwa, *_), barwa in zip(self.serie, SERIE):
            r.fillRect(QtCore.QRectF(x, 27, 12, 3), QtGui.QColor(barwa))
            self._tekst(r, x + 17, 33, nazwa, "muted")
            x += 30 + r.fontMetrics().horizontalAdvance(nazwa)

    def _odczyt(self, r):
        if self.kursor is None:
            return
        xs = self.serie[0][1]
        i = min(bisect_left(xs, self.kursor), len(xs) - 1)
        r.setPen(QtGui.QPen(QtGui.QColor(BARWY["faint"]), 1))
        r.drawLine(QtCore.QPointF(self._x(xs[i]), GORNY), QtCore.QPointF(self._x(xs[i]), self.height() - DOLNY))
        wartosci = " / ".join(f"{ys[i]:.2f}" for _, _, ys in self.serie)
        tekst = f"{xs[i]:.0f} {self.jednostka_x}: {wartosci} {self.jednostka_y}".strip()
        self._tekst(r, self.width() - PRAWY - r.fontMetrics().horizontalAdvance(tekst), 16, tekst, "ink")

    def mouseMoveEvent(self, zdarzenie):
        if not self.serie:
            return
        xs, pole = self.serie[0][1], self._pole()
        x = zdarzenie.position().x() if hasattr(zdarzenie, "position") else zdarzenie.x()
        self.kursor = xs[0] + (x - pole.left()) / pole.width() * (xs[-1] - xs[0])
        self.update()

    def leaveEvent(self, zdarzenie):
        self.kursor = None
        self.update()


def _z_zapasem(od, do):
    zapas = max((do - od) * 0.08, 0.5)
    return od - zapas, do + zapas


def _podzialka(od, do):
    """3-6 okrągłych wartości."""
    surowy = (do - od) / 4
    rzad = 10 ** len(str(int(surowy))) / 10 if surowy >= 1 else 0.1
    krok = next((k * rzad for k in (1, 2, 5, 10) if k * rzad >= surowy), surowy)
    pierwsza = -(-od // krok) * krok
    return [round(pierwsza + n * krok, 6) for n in range(12) if pierwsza + n * krok <= do]
