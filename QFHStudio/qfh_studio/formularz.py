"""Formularz budowany z opisu pól: ta sama lista zasila panel, wartości domyślne i podpowiedzi."""
from qfh_studio.jezyk import T

from .widzety import Lista, PoleLiczby, QtCore, QtWidgets, Sekcja, etykieta

# Kolejność na ekranie: najpierw to, co decyduje o antenie i złączu, na końcu dodatki. Pierwsze cztery są otwarte.
KOLEJNOSC = (T("Antena"), T("Wymiary"), T("Złącze i zasilanie"), T("Wytrzymałość"), T("Nośnik i uchwyty"), T("Maszt"), T("Drut i dopasowanie"))
OTWARTE = KOLEJNOSC[:4]


class Wiersz(QtWidgets.QWidget):
    """Jedno ustawienie: opis, kontrolka i podpowiedź na obu."""
    zmieniono = QtCore.Signal()

    def __init__(self, pole):
        super().__init__()
        self.pole = pole
        self.kontrolka = self._zbuduj()
        self.setToolTip(pole.podpowiedz)
        self.ustaw(pole.domyslna)

    def _zbuduj(self):
        if self.pole.przelacznik:
            return self._przelacznik()
        return self._lista() if self.pole.opcje else self._liczba()

    def _przelacznik(self):
        kontrolka = QtWidgets.QCheckBox(self.pole.etykieta)
        kontrolka.toggled.connect(lambda *_: self.zmieniono.emit())
        self._uloz(QtWidgets.QVBoxLayout(self), kontrolka)
        return kontrolka

    def _lista(self):
        kontrolka = Lista(self.pole.opcje)
        kontrolka.currentIndexChanged.connect(lambda *_: self.zmieniono.emit())
        self._uloz(QtWidgets.QVBoxLayout(self), etykieta(self.pole.etykieta, "opis"), kontrolka)
        return kontrolka

    def _liczba(self):
        kontrolka = PoleLiczby()
        zakres = self.pole.do - self.pole.od
        kontrolka.setDecimals(0 if self.pole.calkowite else 3 if zakres < 2 else 2)
        kontrolka.setRange(self.pole.od, self.pole.do)
        kontrolka.setSingleStep(1 if self.pole.calkowite else 0.01 if zakres < 2 else 0.5)
        kontrolka.setKeyboardTracking(False)
        kontrolka.setSuffix(f" {T(self.pole.jednostka)}" if self.pole.jednostka else "")
        kontrolka.setFixedWidth(124)
        kontrolka.valueChanged.connect(lambda *_: self.zmieniono.emit())
        self._uloz(QtWidgets.QHBoxLayout(self), etykieta(self.pole.etykieta, "opis"), kontrolka)
        return kontrolka

    @staticmethod
    def _uloz(uklad, *kontrolki):
        uklad.setContentsMargins(0, 2, 0, 2)
        uklad.setSpacing(3)
        for k in kontrolki:
            uklad.addWidget(k)

    def wartosc(self):
        if self.pole.przelacznik:
            return self.kontrolka.isChecked()
        if self.pole.opcje:
            return self.kontrolka.wartosc()
        return int(self.kontrolka.value()) if self.pole.calkowite else self.kontrolka.value()

    def ustaw(self, wartosc):
        if self.pole.przelacznik:
            self.kontrolka.setChecked(bool(wartosc))
        elif self.pole.opcje:
            self.kontrolka.ustaw(wartosc)
        else:
            self.kontrolka.setValue(wartosc)


class Formularz(QtWidgets.QWidget):
    zmieniono = QtCore.Signal()

    def __init__(self):
        super().__init__()
        self.filtr, self.wiersze, self.sekcje, self.zaawansowane = None, {}, {}, False
        self.uklad = QtWidgets.QVBoxLayout(self)
        self.uklad.setContentsMargins(0, 0, 0, 0)

    def ustaw_pola(self, pola):
        """Buduje formularz od nowa."""
        self.wiersze, self.sekcje = {}, {}
        while self.uklad.count():
            stary = self.uklad.takeAt(0).widget()
            stary.setParent(None)
            stary.deleteLater()
        for pole in sorted(pola, key=lambda x: KOLEJNOSC.index(x.grupa)):
            self._dodaj(pole)
        self.pokaz_zalezne()

    def _dodaj(self, pole):
        if pole.grupa not in self.sekcje:
            self.sekcje[pole.grupa] = Sekcja(pole.grupa, pole.grupa in OTWARTE)
            self.uklad.addWidget(self.sekcje[pole.grupa])
        wiersz = self.wiersze[pole.klucz] = Wiersz(pole)
        self.sekcje[pole.grupa].dodaj(wiersz)
        wiersz.zmieniono.connect(self._zmiana)
        if self.filtr:
            for widget in (wiersz, *wiersz.findChildren(QtWidgets.QWidget)):
                widget.installEventFilter(self.filtr)

    def _zmiana(self):
        self.pokaz_zalezne()
        self.zmieniono.emit()

    def ustaw_tryb(self, zaawansowane):
        self.zaawansowane = zaawansowane
        self.pokaz_zalezne()

    def pokaz_zalezne(self):
        """Ukryte ustawienia zachowują wartości i nadal trafiają do obliczeń."""
        for nazwa, sekcja in self.sekcje.items():
            widoczne = [self._widoczny(w) for w in self.wiersze.values() if w.pole.grupa == nazwa]
            sekcja.setVisible(any(widoczne))
        for wiersz in self.wiersze.values():
            wiersz.setVisible(self._widoczny(wiersz))

    def _widoczny(self, wiersz):
        if wiersz.pole.zaawansowane and not self.zaawansowane:
            return False
        if not wiersz.pole.gdy:
            return True
        klucz, dozwolone = wiersz.pole.gdy
        return klucz not in self.wiersze or self.wiersze[klucz].wartosc() in dozwolone

    def wartosci(self):
        return {k: w.wartosc() for k, w in self.wiersze.items()}

    def ustaw(self, wartosci):
        for klucz, wartosc in wartosci.items():
            if klucz in self.wiersze:
                self.wiersze[klucz].ustaw(wartosc)
