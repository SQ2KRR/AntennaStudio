"""Wspólna część paneli: praca w tle, komunikat, postęp, eksport, tryb prosty i podpowiedzi."""

import os
import traceback

import FreeCAD as App
import FreeCADGui as Gui

from . import obiekty, strojenie
from .raport import po_polsku
from .widzety import STYL, QtCore, QtWidgets, etykieta, guzik

STREFA = QtCore.Qt.RightDockWidgetArea
PREFERENCJE = "User parameter:BaseApp/Preferences/Mod/QFHStudio"
PODPOWIEDZI = {
    "Start": "Wybierz gotowy zestaw i kliknij „Zbuduj antenę”. Reszta ustawień może zostać taka, jaka jest.",
    "WiFi": "Najpierw rodzaj anteny, potem „Zbuduj antenę”. Wymiary drutów dobiera symulacja, a nie wzór dla QFH.",
    "Uchwyty": "Zmierz kołnierz i gwint suwmiarką, a potem wydrukuj próbkę pasowania. Uchwyt jest osobną częścią i nie zmienia anteny.",
    "Rura": "Jedno kliknięcie tworzy całą stację BS. Każdą antenę można potem otworzyć dwuklikiem i zmienić.",
    "Stacja": "Zaznacz antenę i płaską ścianę obudowy. Gniazdo powstaje jako nowy obiekt, oryginalna obudowa zostaje."}


class Zadanie(QtCore.QThread):
    """Kilkadziesiąt sekund liczenia poza wątkiem okna, żeby FreeCAD nie zamarł."""
    postep = QtCore.Signal(int)
    gotowe = QtCore.Signal(object, str)     # wynik albo None po przerwaniu; opis błędu

    def __init__(self, funkcja, rodzic):
        super().__init__(rodzic)
        self.funkcja, self.przerwij = funkcja, False

    def run(self):
        try:
            self.gotowe.emit(self.funkcja(self._krok), "")
        except strojenie.Przerwano:
            self.gotowe.emit(None, "")
        except Exception:   # wyjątek w wątku zniknąłby bez śladu, a panel czekałby w nieskończoność
            self.gotowe.emit(None, traceback.format_exc())

    def _krok(self, ulamek):
        if self.przerwij:
            raise strojenie.Przerwano
        self.postep.emit(round(100 * ulamek))


# --- Podpowiedzi i ustawienia użytkownika --------------------------------

_pokazane = set()


def preferencje():
    return App.ParamGet(PREFERENCJE)


def podpowiedz(rodzic, klucz):
    """Raz na uruchomienie, dopóki użytkownik jej nie wyłączy."""
    pref = preferencje()
    if klucz in _pokazane or not pref.GetBool("Podpowiedzi", True) or not pref.GetBool(klucz, True):
        return
    _pokazane.add(klucz)
    okno = QtWidgets.QMessageBox(rodzic)
    okno.setObjectName("QFHPodpowiedz")
    okno.setWindowTitle("Antenna Studio: podpowiedź")
    okno.setText(PODPOWIEDZI[klucz])
    pole = QtWidgets.QCheckBox("Nie pokazuj ponownie")
    okno.setCheckBox(pole)
    pole.toggled.connect(lambda tak: pref.SetBool(klucz, not tak))
    # Okno nie blokuje programu: podpowiedź można zostawić obok i pracować.
    okno.setModal(False)
    okno.setAttribute(QtCore.Qt.WA_DeleteOnClose)
    okno.show()


def wlacz_podpowiedzi(tak):
    preferencje().SetBool("Podpowiedzi", tak)


def przywroc_podpowiedzi():
    wlacz_podpowiedzi(True)
    for klucz in PODPOWIEDZI:
        preferencje().SetBool(klucz, True)
    _pokazane.clear()


# --- Panel ---------------------------------------------------------------

class PanelBazowy(QtWidgets.QDockWidget):
    NAZWA, TYTUL = "", ""
    ZRODLO_EKSPORTU = obiekty       # moduł z funkcjami eksportuj_stl i eksportuj_3mf
    WSTEP = "Ustaw pasmo i kliknij „Zbuduj antenę”."

    def __init__(self, okno):
        super().__init__(self.TYTUL, okno)
        self.setObjectName(self.NAZWA)
        self.setStyleSheet(STYL.replace("#QFHStudio", "#" + self.NAZWA))
        self.projekt, self.watek = None, None
        self.dodatkowe = []     # kontrolki widoczne tylko w trybie zaawansowanym

    # --- Budowa okna ---

    @staticmethod
    def przewijana(strona):
        przewijanie = QtWidgets.QScrollArea()
        przewijanie.setWidget(strona)
        przewijanie.setWidgetResizable(True)
        przewijanie.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        return przewijanie

    def przelacznik_trybu(self):
        self.zaawansowane = QtWidgets.QCheckBox("Opcje zaawansowane")
        self.zaawansowane.setToolTip("Ukryte ustawienia zachowują swoje wartości.")
        self.zaawansowane.setChecked(preferencje().GetBool("Zaawansowane", False))
        self.zaawansowane.toggled.connect(self._zmien_tryb)
        return self.zaawansowane

    def _zmien_tryb(self, tak):
        preferencje().SetBool("Zaawansowane", tak)
        self.pokaz_zalezne()

    def ukryj_dodatkowe(self):
        """Wołane na końcu pokaz_zalezne(): tryb prosty może tylko ukrywać, nigdy odsłaniać."""
        if not self.zaawansowane.isChecked():
            for kontrolka in self.dodatkowe:
                kontrolka.hide()

    def pokaz_zalezne(self):
        raise NotImplementedError

    def stopka(self, akcja="Zbuduj antenę"):
        stopka = QtWidgets.QWidget()
        pion = QtWidgets.QVBoxLayout(stopka)
        self.stan = etykieta(self.WSTEP, "stan")
        self.stan.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)
        self.pasek = QtWidgets.QProgressBar()
        self.pasek.setTextVisible(False)
        self.pasek.hide()
        self.zbuduj = guzik(akcja, self.rozpocznij, "glowny")
        self.przerwij = guzik("Przerwij", self._przerwij)
        self.przerwij.hide()
        self.eksport = guzik("STL", lambda: self._eksport(self.ZRODLO_EKSPORTU.eksportuj_stl))
        self.eksport.setToolTip("Każda drukowana część w osobnym pliku. Bez drutów i innego metalu.")
        self.eksport_3mf = guzik("3MF", lambda: self._eksport(self.ZRODLO_EKSPORTU.eksportuj_3mf))
        self.eksport_3mf.setToolTip("Wszystkie drukowane części w jednym pliku, uszczelki TPU w drugim. Bez drutów i innego metalu.")
        self.pokaz_druty = QtWidgets.QCheckBox("Pokaż druty w podglądzie")
        self.pokaz_druty.setToolTip("Dotyczy też blachy, złączy i przewodów. Eksport do druku nigdy ich nie zawiera.")
        self.pokaz_druty.setChecked(True)
        self.pokaz_druty.toggled.connect(self._przelacz_druty)
        self.nowy = guzik("Zacznij nowy projekt", self._nowy)
        self.nowy.setToolTip("Następna budowa utworzy osobny projekt. Obecny zostanie w dokumencie.")
        gora = QtWidgets.QHBoxLayout()
        gora.addWidget(self.pokaz_druty, 1)
        gora.addWidget(self.nowy)
        pion.addLayout(gora)
        poziom = QtWidgets.QHBoxLayout()
        for k, miejsce in ((self.zbuduj, 2), (self.przerwij, 1), (self.eksport, 1), (self.eksport_3mf, 1)):
            poziom.addWidget(k, miejsce)
        # Długi komunikat przewija się u siebie i nie wypycha przycisków z ekranu.
        ramka = QtWidgets.QScrollArea()
        ramka.setWidget(self.stan)
        ramka.setWidgetResizable(True)
        ramka.setMinimumHeight(150)
        ramka.setMaximumHeight(210)
        pion.addWidget(ramka)
        pion.addWidget(self.pasek)
        pion.addLayout(poziom)
        return stopka

    def _nowy(self):
        self._przerwij()
        self.projekt = None
        self._komunikat(self.WSTEP, "")

    # --- Praca w tle ---

    def rozpocznij(self):
        raise NotImplementedError

    def uruchom(self, funkcja, komunikat, po_obliczeniach):
        self._zajety(True)
        self._komunikat(komunikat, "")
        self.watek = Zadanie(funkcja, self)
        self.watek.postep.connect(self.pasek.setValue)
        self.watek.gotowe.connect(lambda wynik, blad: self._po_zadaniu(wynik, blad, po_obliczeniach))
        self.watek.start()

    def _po_zadaniu(self, wynik, blad, po_obliczeniach):
        try:
            if blad:
                raise RuntimeError(blad)
            if wynik is None:
                self._komunikat("○ Przerwano. Projekt pozostał bez zmian.", "")
                return
            po_obliczeniach(wynik)
        except Exception as wyjatek:
            self.zglos("Nie udało się zbudować anteny", wyjatek)
        finally:
            self._zajety(False)

    def zglos(self, co, wyjatek):
        App.Console.PrintError(f"Antenna Studio: {traceback.format_exc()}\n")
        ostatnia = str(wyjatek).strip().splitlines()[-1:] or ["nieznany błąd"]
        self._komunikat(f"■ {co}: {ostatnia[0]}", "blad")

    def _przerwij(self):
        if self.watek:
            self.watek.przerwij = True

    def _zajety(self, tak):
        # Zablokowane ustawienia gwarantują, że wynik zawsze odpowiada temu, co widać w panelu.
        self.ustawienia.setEnabled(not tak)
        for k in (self.zbuduj, self.eksport, self.eksport_3mf, self.nowy):
            k.setEnabled(not tak)
        self.przerwij.setVisible(tak)
        self.pasek.setVisible(tak)
        self.pasek.setValue(0)

    def _komunikat(self, tekst, poziom):
        self.stan.setText(po_polsku(tekst))
        self.stan.setProperty("poziom", poziom)
        self.stan.style().unpolish(self.stan)
        self.stan.style().polish(self.stan)

    # --- Projekt i pliki ---

    def _projekt_istnieje(self):
        try:
            return self.projekt is not None and self.projekt.Document.getObject(self.projekt.Name) is not None
        except (ReferenceError, RuntimeError):   # dokument zamknięto albo obiekt skasowano
            return False

    def _przelacz_druty(self, widoczne):
        if self._projekt_istnieje():
            obiekty.pokaz_metal(self.projekt, widoczne)

    def pokaz_calosc(self, nowy):
        if nowy:
            Gui.activeDocument().activeView().viewIsometric()
        Gui.SendMsgToActiveView("ViewFit")

    def _katalog(self, pytanie):
        if not self._projekt_istnieje():
            self._komunikat(f"▲ Najpierw kliknij „{self.zbuduj.text()}”.", "uwaga")
            return ""
        start = os.path.dirname(self.projekt.Document.FileName) or os.path.expanduser("~")
        return QtWidgets.QFileDialog.getExistingDirectory(self, pytanie, start)

    def _eksport(self, funkcja):
        katalog = self._katalog("Gdzie zapisać pliki?")
        if katalog:
            self._zapisz_pliki(lambda: funkcja(self.projekt, katalog))

    def _zapisz_pliki(self, zapis):
        try:
            pliki = zapis()
        except Exception as wyjatek:
            self.zglos("Nie udało się zapisać plików", wyjatek)
            return
        self._komunikat("● Zapisano: " + ", ".join(os.path.basename(x) for x in pliki), "ok")


_panele = {}


def pokaz_panel(klasa, projekt=None, klucz=None):
    """Jeden panel danego rodzaju; następne otwierają się jako karty w tym samym miejscu."""
    okno = Gui.getMainWindow()
    if klasa not in _panele:
        nowy = _panele[klasa] = klasa(okno)
        okno.addDockWidget(STREFA, nowy)
        for inny in _panele.values():
            if inny is not nowy and inny.isVisible():
                okno.tabifyDockWidget(inny, nowy)
                break
    panel = _panele[klasa]
    if projekt is not None:
        panel.otworz(projekt)
    panel.show()
    panel.raise_()
    if klucz:
        podpowiedz(panel, klucz)
    return panel
