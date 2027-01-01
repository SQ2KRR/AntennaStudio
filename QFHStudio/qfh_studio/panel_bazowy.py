"""Wspólna część paneli: praca w tle, komunikat, postęp, eksport, tryb prosty i podpowiedzi."""
from qfh_studio.jezyk import T

import os
import traceback

import FreeCAD as App
import FreeCADGui as Gui

from . import obiekty, strojenie
from .okno_teorii import OknoTeorii
from .panel_wspolny import OpisOpcji, PrzelacznikTrybu
from .program import NAZWA
from .raport import po_polsku
from .widzety import QtCore, QtWidgets, etykieta, guzik
from .wyglad import pokaz_dok

PREFERENCJE = "User parameter:BaseApp/Preferences/Mod/QFHStudio"
PODPOWIEDZI = {
    "Start": T("Wybierz gotowy zestaw i kliknij „Zbuduj antenę”. Reszta ustawień może zostać taka, jaka jest."),
    "WiFi": T("Najpierw rodzaj anteny, potem „Zbuduj antenę”. Wymiary drutów dobiera symulacja, a nie wzór dla QFH."),
    "Uchwyty": T("Zmierz kołnierz i gwint suwmiarką, a potem wydrukuj próbkę pasowania. Uchwyt jest osobną częścią i nie zmienia anteny."),
    "Rura": T("Jedno kliknięcie tworzy całą stację BS. Każdą antenę można potem otworzyć dwuklikiem i zmienić."),
    "Stacja": T("Zaznacz antenę i płaską ścianę obudowy. Gniazdo powstaje jako nowy obiekt, oryginalna obudowa zostaje.")}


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
    okno.setWindowTitle(T("{0}: podpowiedź").format(NAZWA))
    okno.setText(PODPOWIEDZI[klucz])
    pole = QtWidgets.QCheckBox(T("Nie pokazuj ponownie"))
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
    # Tytuł jest zarazem nazwą karty. Qt poszerza kolumnę do sumy nazw, więc długie zabierałyby miejsce modelowi.
    NAZWA, TYTUL = "", ""
    ZRODLO_EKSPORTU = obiekty       # moduł z funkcjami eksportuj_stl i eksportuj_3mf
    WSTEP = T("Ustaw pasmo i kliknij „Zbuduj antenę”.")

    def __init__(self, okno):
        super().__init__(self.TYTUL, okno)
        self.setObjectName(self.NAZWA)
        self.obliczenia_trwaja = False
        self.projekt, self.watek = None, None
        self.poprzedni_komunikat = "", ""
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
        """Prosty | Zaawansowany, wspólny dla dodatków SQ2KRR. Zachowuje się jak dawne pole „Opcje zaawansowane”."""
        self.zaawansowane = PrzelacznikTrybu(preferencje().GetBool("Zaawansowane", False),
                                             T("Tylko ustawienia potrzebne do zbudowania anteny. Ukryte ustawienia zachowują swoje wartości."),
                                             T("Wszystkie ustawienia anteny, mechaniki i druku."))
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

    def stopka(self, akcja=T("Zbuduj antenę")):
        stopka = QtWidgets.QWidget()
        pion = QtWidgets.QVBoxLayout(stopka)
        self.stan = etykieta(self.WSTEP, "stan")
        self.stan.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)
        self.pasek = QtWidgets.QProgressBar()
        self.pasek.setTextVisible(False)
        self.pasek.hide()
        self.zbuduj = guzik(akcja, self.rozpocznij, "glowny")
        self.przerwij = guzik(T("Przerwij"), self._przerwij)
        self.przerwij.hide()
        self.eksport = guzik("STL", lambda: self._eksport(self.ZRODLO_EKSPORTU.eksportuj_stl))
        self.eksport.setToolTip(T("Każda drukowana część w osobnym pliku. Bez drutów i innego metalu."))
        self.eksport_3mf = guzik("3MF", lambda: self._eksport(self.ZRODLO_EKSPORTU.eksportuj_3mf))
        self.eksport_3mf.setToolTip(T("Wszystkie drukowane części w jednym pliku, uszczelki TPU w drugim. Bez drutów i innego metalu."))
        self.pokaz_druty = QtWidgets.QCheckBox(T("Pokaż druty w podglądzie"))
        self.pokaz_druty.setToolTip(T("Dotyczy też blachy, złączy i przewodów. Eksport do druku nigdy ich nie zawiera."))
        self.pokaz_druty.setChecked(True)
        self.pokaz_druty.toggled.connect(self._przelacz_druty)
        self.nowy = guzik(T("Zacznij nowy projekt"), self._nowy)
        self.nowy.setToolTip(T("Następna budowa utworzy osobny projekt. Obecny zostanie w dokumencie."))
        self.dokumentacja = guzik(T("Dokumentacja…"), self.pokaz_dokumentacje)
        self.dokumentacja.setToolTip(T("Rysunek złożeniowy z numerami części, widok rozstrzelony, wnętrze w przekroju i wykaz części zbudowanego "
                                       "projektu w jednym dokumencie. Zapis do PDF albo HTML."))
        gora = QtWidgets.QHBoxLayout()
        gora.addWidget(self.pokaz_druty, 1)
        gora.addWidget(self.nowy)
        pion.addLayout(gora)
        # Jak w pozostałych dodatkach: opis opcji, stan, główny przycisk na całą szerokość, spokojne pod nim.
        poziom = QtWidgets.QHBoxLayout()
        for k in (self.przerwij, self.eksport, self.eksport_3mf, self.dokumentacja):
            poziom.addWidget(k, 1)
        # Długi komunikat przewija się u siebie i nie wypycha przycisków z ekranu.
        ramka = QtWidgets.QScrollArea()
        ramka.setWidget(self.stan)
        ramka.setWidgetResizable(True)
        ramka.setMinimumHeight(46)
        ramka.setMaximumHeight(128)
        pion.addWidget(OpisOpcji(self))
        pion.addWidget(ramka)
        pion.addWidget(self.pasek)
        pion.addWidget(self.zbuduj)
        pion.addLayout(poziom)
        return stopka

    def skladanie(self):
        """(kroki składania, zdania o zasilaniu) zbudowanego projektu. Panel anteny bierze je z własnej instrukcji."""
        return (), ()

    def pokaz_dokumentacje(self):
        """Dokument we wspólnym układzie dodatków z obiektów zbudowanego projektu; rysunki wykonawcze zostają w karcie Rysunki."""
        if not self._projekt_istnieje():
            self._komunikat(T("▲ Najpierw kliknij „{0}”.").format(self.zbuduj.text()), "uwaga")
            return
        from . import dokumentacja_modelu, dokumentacja_wspolna
        dokumentacja_wspolna.pokaz(dokumentacja_modelu.dokument(self.projekt, *self.skladanie()), self)

    # --- Teoria i złącze, te same w każdym panelu anteny ---

    def rzad_pomocy(self, *dodatkowe):
        rzad = QtWidgets.QWidget()
        uklad = QtWidgets.QHBoxLayout(rzad)
        uklad.setContentsMargins(0, 4, 0, 4)
        self.okno_teorii = OknoTeorii(self)
        self.teoria = guzik(T("Teoria i wzory…"), lambda: self.okno_teorii.pokaz(self.tresc_teorii()))
        self.teoria.setToolTip(T("Skąd są wymiary: wzory z podstawionymi liczbami, źródła i to, co zmieniła symulacja."))
        self.pokaz_zlacze = guzik(T("Pokaż złącze"), self._przeswietl)
        self.pokaz_zlacze.setCheckable(True)
        self.pokaz_zlacze.setToolTip(T("Prześwietla drukowane części i przybliża widok na złącze. Drugie kliknięcie wraca do zwykłego widoku."))
        for g in (self.teoria, self.pokaz_zlacze, *dodatkowe):
            uklad.addWidget(g, 1)
        return rzad

    def tresc_teorii(self):
        """HTML dla bieżących ustawień, a po zbudowaniu anteny także z wynikami."""
        raise NotImplementedError

    def kierunek_zlacza(self):
        """Skąd patrzeć na złącze: anteny stojące mają je pod sobą, z boku puszki."""
        return -1.0, -0.8, 0.25

    def _przeswietl(self):
        if not self._projekt_istnieje():
            self.pokaz_zlacze.setChecked(False)
            self._komunikat(T("▲ Najpierw kliknij „{0}”.").format(self.zbuduj.text()), "uwaga")
            return
        tak = self.pokaz_zlacze.isChecked()
        self.ZRODLO_EKSPORTU.przeswietl(self.projekt, tak)
        if tak:
            self.poprzedni_komunikat = self.stan.text(), self.stan.property("poziom") or ""
            self._przybliz_zlacze()
            return
        # Wynik symulacji wraca na swoje miejsce razem ze zwykłym widokiem.
        self._komunikat(*self.poprzedni_komunikat)
        self._przelacz_druty(self.pokaz_druty.isChecked())
        Gui.SendMsgToActiveView("ViewFit")

    def _przybliz_zlacze(self):
        zlacza = self.ZRODLO_EKSPORTU.zlacza(self.projekt)
        if not zlacza:
            self._komunikat(T("○ Ten projekt jest bez gniazda: kabel wychodzi prosto z anteny. Zmienisz to w sekcji „Złącze i zasilanie”."), "")
            return
        # Śruby i maszt zasłaniają złącze, a niczego o nim nie mówią.
        self.ZRODLO_EKSPORTU.pokaz_metal(self.projekt, True, bez=("sruba", "nosnik"))
        obiekty.przybliz(zlacza[0], self.kierunek_zlacza())
        self._komunikat(T("● {0}: złoty element na środku widoku. Śruby, nośnik i maszt są na chwilę ukryte.").format(zlacza[0].Label), "ok")

    def _nowy(self):
        self._przerwij()
        self.projekt = None
        self.zbudowane = None
        if hasattr(self, "pokaz_zlacze"):
            self.pokaz_zlacze.setChecked(False)
        if hasattr(self, "karta_wymiarow"):
            self.karta_wymiarow.wyczysc()
        if hasattr(self, "strona_wynikow"):
            self.wyniki, self.klucz, self.dostrojone = [], None, None
            self.zakladki.ustaw(0)
            self.zakladki.zmieniono.emit(0)
            self.zakladki.grupa.button(1).setEnabled(False)
            self.rysunki.ustaw(())
        self._komunikat(self.WSTEP, "")

    # --- Praca w tle ---

    def rozpocznij(self):
        raise NotImplementedError

    def uruchom(self, funkcja, komunikat, po_obliczeniach):
        self.obliczenia_trwaja = True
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
                self._komunikat(T("○ Przerwano. Projekt pozostał bez zmian."), "")
                return
            po_obliczeniach(wynik)
        except Exception as wyjatek:
            self.zglos(T("Nie udało się zbudować anteny"), wyjatek)
        finally:
            self.obliczenia_trwaja = False
            self._zajety(False)

    def zglos(self, co, wyjatek):
        App.Console.PrintError(f"{NAZWA}: {traceback.format_exc()}\n")
        ostatnia = str(wyjatek).strip().splitlines()[-1:] or [T("nieznany błąd")]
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
            self.ZRODLO_EKSPORTU.pokaz_metal(self.projekt, widoczne)

    def pokaz_calosc(self, nowy):
        if nowy:
            Gui.activeDocument().activeView().viewIsometric()
        Gui.SendMsgToActiveView("ViewFit")

    def _katalog(self, pytanie):
        if not self._projekt_istnieje():
            self._komunikat(T("▲ Najpierw kliknij „{0}”.").format(self.zbuduj.text()), "uwaga")
            return ""
        start = os.path.dirname(self.projekt.Document.FileName) or os.path.expanduser("~")
        return QtWidgets.QFileDialog.getExistingDirectory(self, pytanie, start)

    def _eksport(self, funkcja):
        katalog = self._katalog(T("Gdzie zapisać pliki?"))
        if katalog:
            self._zapisz_pliki(lambda: funkcja(self.projekt, katalog))

    def _zapisz_pliki(self, zapis):
        try:
            pliki = zapis()
        except Exception as wyjatek:
            self.zglos(T("Nie udało się zapisać plików"), wyjatek)
            return
        self._komunikat(T("● Zapisano: ") + ", ".join(os.path.basename(x) for x in pliki), "ok")


_panele = {}


def schowaj_panele():
    # Wyłączamy tylko własne karty. Nie przesuwamy Modelu ani Zadań.
    for panel in _panele.values():
        panel.hide()


def pokaz_panel(klasa, projekt=None, klucz=None):
    """Jeden panel danego rodzaju; następne otwierają się jako karty w tym samym miejscu."""
    okno = Gui.getMainWindow()
    if klasa not in _panele:
        nowy = _panele[klasa] = klasa(okno)
        # Nowe klucze omijają zapisaną w 1.0 pozycję pod drzewem Modelu.
        nowy.setObjectName("ASPanel_" + nowy.NAZWA)
        from .pomoc import dodaj_pomoc
        dodaj_pomoc(nowy)
    panel = _panele[klasa]
    if projekt is not None:
        panel.otworz(projekt)
    if klasa.NAZWA == "ASKatalog":
        for karta in okno.tabifiedDockWidgets(panel):
            if karta in _panele.values():
                karta.show()
    pokaz_dok(panel)
    if klucz:
        podpowiedz(panel, klucz)
    return panel
