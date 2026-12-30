"""Karty „Wyniki” i „Rysunki” panelu: czytają gotowy projekt i niczego w nim nie zmieniają."""
from qfh_studio.jezyk import T

from . import dokument
from .konstrukcje import rysunki, teoria
from .widzety import Lista, QtCore, QtGui, QtWidgets, etykieta, guzik
from .wykresy import Wykres

SWR_NA_WYKRESIE = 5.0


class KartaWynikow(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.opis = etykieta(T("Kliknij „Zbuduj antenę”, a pojawią się wyniki symulacji."), "opis")
        self.opis.setTextFormat(QtCore.Qt.RichText)
        self.opis.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)
        self.swr = Wykres(T("SWR względem 50 Ω, na gnieździe"), "MHz")
        self.swr.setToolTip(T("Zaznaczony pas to Twoje pasmo, a linia przerywana to cel SWR. Najedź kursorem, żeby odczytać wartość."))
        self.impedancja = Wykres(T("Impedancja anteny [Ω]"), "MHz")
        self.impedancja.setToolTip(T("Opór R i reaktancja X w punktach P1-P2, jeszcze przed linią dopasowującą."))
        self.zysk = Wykres(T("Zysk w płaszczyźnie poziomej [dBi]"), "°")
        self.zysk.setToolTip(T("0° to przód anteny, 180° to tył."))
        uklad = QtWidgets.QVBoxLayout(self)
        for k in (self.opis, self.swr, self.impedancja, self.zysk):
            uklad.addWidget(k)
        uklad.addStretch()

    def pokaz(self, p, o, cel):
        fs, okno = [x.f for x in o.skan], ((p["dol"], p["gora"]),)
        self.opis.setText(_podsumowanie(o))
        self.swr.ustaw([("SWR", fs, [min(x.swr, 99.0) for x in o.skan])], (1.0, SWR_NA_WYKRESIE), okno, cel)
        self.impedancja.ustaw([("R", fs, [x.z.real for x in o.skan]), ("X", fs, [x.z.imag for x in o.skan])], None, okno)
        katy, zysk = o.charakterystyka
        szczyt = max(zysk)
        self.zysk.ustaw([(T("Zysk"), katy, zysk)], (max(min(zysk), szczyt - 35) - 1, szczyt + 1))


def _podsumowanie(o):
    s = o.srodek
    wiersze = [T("<b>SWR w paśmie do {0:.2f}</b>, w środku {1:.2f}").format(min(o.swr, 99), s.swr), T("Zysk {0:.1f} dBi, czyli {1:.1f} dBd").format(s.zysk, s.zysk - 2.15),
               T("Antena ma {0:.0f} {1} j{2:.0f} Ω. Dopasowanie: {3}").format(s.z.real, '+' if s.z.imag >= 0 else '-', abs(s.z.imag), o.dopasowanie.nazwa)]
    if s.tyl == s.tyl and s.przod_tyl > 0.5:
        wiersze.insert(2, T("Przód do tyłu {0:.0f} dB").format(s.przod_tyl))
    if s.ar == s.ar:
        wiersze.insert(2, T("Współczynnik osiowy {0:.1f} dB").format(s.ar))
    wiersze.append(T("To symulacja samego metalu w powietrzu, nie pomiar."))
    return teoria.przecinki_w_tekscie("<br>".join(wiersze))


class KartaRysunkow(QtWidgets.QWidget):
    """Rysunki powstają dopiero po otwarciu karty, bo każdy to ok. sekunda liczenia zasłoniętych krawędzi."""
    zapis = QtCore.Signal()
    zapis_step = QtCore.Signal()
    PUSTO = T("Kliknij „Zbuduj antenę”, a pojawią się rysunki.")

    def __init__(self):
        super().__init__()
        self.funkcje, self.gotowe = {}, {}
        self.lista = Lista([])
        self.lista.setToolTip(T("Złożenie z wykazem części, zasilanie wibratora, elementy do ucięcia i miejsce złącza."))
        self.obraz = QtWidgets.QLabel(self.PUSTO)
        self.obraz.setAlignment(QtCore.Qt.AlignCenter)
        self.powieksz = guzik(T("Powiększ…"), self._powieksz)
        self.powieksz.setToolTip(T("Rysunek w osobnym oknie, w pełnym rozmiarze."))
        zapis = guzik(T("Zapisz dokumentację…"), self.zapis.emit)
        zapis.setToolTip(T("Rysunki w PDF i SVG, teoria ze źródłami, instrukcja, wykaz części, szablony i dane projektu."))
        step = guzik(T("STEP całego złożenia…"), self.zapis_step.emit)
        step.setToolTip(T("Złożenie z metalem i złączem, do dalszej pracy w CAD."))
        uklad = QtWidgets.QVBoxLayout(self)
        for k in (self.lista, self.obraz, self.powieksz, zapis, step):
            uklad.addWidget(k)
        uklad.addStretch()
        self.lista.activated.connect(lambda *_: self.odswiez())

    def ustaw(self, pozycje):
        """`pozycje`: [(klucz, nazwa, funkcja bez argumentów oddająca SVG)]."""
        wybrany = self.lista.wartosc()
        self.funkcje, self.gotowe = {klucz: funkcja for klucz, _, funkcja in pozycje}, {}
        self.lista.clear()
        for klucz, nazwa, _ in pozycje:
            self.lista.addItem(nazwa, klucz)
        self.lista.ustaw(wybrany)
        if self.isVisible():
            self.odswiez()

    def svg(self, klucz):
        if klucz not in self.gotowe:
            self.gotowe[klucz] = self.funkcje[klucz]()
        return self.gotowe[klucz]

    def odswiez(self):
        klucz = self.lista.wartosc()
        self.powieksz.setEnabled(klucz is not None)
        # Etykieta z zawijaniem tekstu liczy wysokość z liter i ucięłaby rysunek do jednego wiersza.
        self.obraz.setWordWrap(klucz is None)
        if klucz is None:
            self.obraz.setText(self.PUSTO)
            return
        QtWidgets.QApplication.setOverrideCursor(QtCore.Qt.WaitCursor)
        try:
            self.obraz.setPixmap(_mapa(self.svg(klucz), max(self.width() - 24, 320), self.devicePixelRatioF()))
        finally:
            QtWidgets.QApplication.restoreOverrideCursor()

    def showEvent(self, zdarzenie):
        super().showEvent(zdarzenie)
        self.odswiez()

    def _powieksz(self):
        okno = QtWidgets.QDialog(self)
        okno.setWindowTitle(self.lista.currentText())
        okno.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        okno.resize(1240, 860)
        obraz = QtWidgets.QLabel()
        obraz.setPixmap(QtGui.QPixmap.fromImage(dokument.obraz(self.svg(self.lista.wartosc()), 1.0)))
        przewijanie = QtWidgets.QScrollArea()
        przewijanie.setWidget(obraz)
        QtWidgets.QVBoxLayout(okno).addWidget(przewijanie)
        okno.show()


def _mapa(svg, szerokosc, gestosc=1.0):
    mapa = QtGui.QPixmap.fromImage(dokument.obraz(svg, 1.0)).scaledToWidth(round(szerokosc * gestosc), QtCore.Qt.SmoothTransformation)
    mapa.setDevicePixelRatio(gestosc)
    return mapa


class PodgladZlacza(QtWidgets.QLabel):
    """Wybrane gniazdo z obu stron i jego otwory, zanim cokolwiek zostanie zbudowane."""

    def __init__(self):
        super().__init__()
        self.setAlignment(QtCore.Qt.AlignCenter)
        self.setToolTip(T("Tak wygląda wybrane złącze i takie otwory dostanie uchwyt."))
        self.znane = {}

    def pokaz(self, gniazdo):
        self.setVisible(gniazdo is not None)
        if gniazdo is None:
            return
        if gniazdo.klucz not in self.znane:
            self.znane[gniazdo.klucz] = _mapa(rysunki.karta_gniazda(gniazdo), 340, self.devicePixelRatioF())
        self.setPixmap(self.znane[gniazdo.klucz])
