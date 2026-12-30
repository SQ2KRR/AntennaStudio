"""Karta „Biblioteka”: moduły użytkownika i pozostałe narzędzia programu."""
from qfh_studio.jezyk import T

import shutil

import FreeCADGui as Gui

from . import katalog
from .panel_bazowy import preferencje
from .widzety import Lista, QtCore, QtWidgets, etykieta, guzik

NARZEDZIA = ((T("Edytor QFH i helis"), "QFH_Edytor", T("Anteny o polaryzacji kołowej: GNSS, satelity pogodowe, linki kierunkowe.")),
             (T("Anteny Wi-Fi 2,4 GHz"), "QFH_WiFi", T("Monopol, dipol tulejowy i antena kolinearna z podstawą i osłoną.")),
             (T("Uchwyty SMA i kanały na przewód"), "QFH_Uchwyty", T("Osobne mocowania złączy oraz prowadzenie kabla po ścianie.")),
             (T("Połącz antenę z obudową"), "QFH_Stacja", T("Wycina w ścianie obudowy gniazdo pasujące do anteny.")),
             (T("Stacja BS w rurze"), "QFH_Rura", T("Rura z odbiornikiem, anteną GNSS na górze i Wi-Fi pod spodem.")))


class KartaBiblioteki(QtWidgets.QWidget):
    zmieniono = QtCore.Signal()

    def __init__(self, dom):
        super().__init__()
        self.dom, self.moduly = dom, {}
        self.lista = Lista([])
        self.lista.setToolTip(T("Moduły włączone są oznaczone ptaszkiem i widać je w grupie „Części i moduły”."))
        self.bledy = etykieta("", "opis")
        self.bledy.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)
        uklad = QtWidgets.QVBoxLayout(self)
        uklad.addWidget(etykieta(T("Narzędzia"), "sekcja"))
        for nazwa, polecenie, opis in NARZEDZIA:
            uklad.addWidget(_przycisk(nazwa, lambda p=polecenie: Gui.runCommand(p), opis))
        uklad.addWidget(etykieta(T("Moduły wbudowane i własne"), "sekcja"))
        uklad.addWidget(self.lista)
        for nazwa, akcja, opis in ((T("Włącz albo wyłącz"), self.przelacz, T("Wyłączony moduł zostaje na dysku, ale nie ma go na liście.")),
                                   (T("Zainstaluj z ZIP…"), self.instaluj, T("Pakiet z manifest.json i opcjonalnym model.py. Opis formatu jest w folderze SDK.")),
                                   (T("Usuń moduł własny"), self.usun, T("Kasuje moduł z dysku. Wbudowanych nie da się usunąć."))):
            uklad.addWidget(_przycisk(nazwa, akcja, opis))
        uklad.addWidget(self.bledy)
        uklad.addStretch()
        self.odswiez()

    def aktywne(self):
        return {k: m for k, m in self.moduly.items() if self._aktywny(k)}

    @staticmethod
    def _aktywny(klucz):
        return preferencje().GetBool("Modul_" + klucz, True)

    def odswiez(self):
        self.moduly, bledy = katalog.katalog(self.dom)
        self.lista.clear()
        for klucz, m in self.moduly.items():
            pochodzenie = T("wbudowany") if m["folder"].is_relative_to(katalog.FABRYKA) else T("własny")
            self.lista.addItem(f"{'✓' if self._aktywny(klucz) else '○'} {m['nazwa']}, {m['wersja']} ({pochodzenie})", klucz)
        self.bledy.setText("\n".join([T("Folder modułów: {0}").format(self.dom), *bledy]))
        self.zmieniono.emit()

    def przelacz(self):
        klucz = self.lista.wartosc()
        if klucz:
            preferencje().SetBool("Modul_" + klucz, not self._aktywny(klucz))
            self.odswiez()
            self.lista.ustaw(klucz)

    def usun(self):
        m = self.moduly.get(self.lista.wartosc())
        if not m or m["folder"] != self.dom / "lokalne" / m["id"]:
            self.bledy.setText(T("To moduł wbudowany. Możesz go wyłączyć."))
            return
        if QtWidgets.QMessageBox.question(self, T("Biblioteka"), T("Usunąć moduł {0} z dysku?").format(m['nazwa'])) == QtWidgets.QMessageBox.Yes:
            shutil.rmtree(m["folder"])
            self.odswiez()

    def instaluj(self):
        plik = QtWidgets.QFileDialog.getOpenFileName(self, T("Pakiet modułu"), "", "ZIP (*.zip)")[0]
        if not plik:
            return
        try:
            self._instaluj_za_zgoda(plik)
            self.odswiez()
        except Exception as blad:
            self.bledy.setText(T("Nie zainstalowano: {0}").format(blad))

    def _instaluj_za_zgoda(self, plik):
        try:
            katalog.instaluj(plik, self.dom)
        except PermissionError as pytanie:
            if QtWidgets.QMessageBox.question(self, T("Kod zewnętrzny"), str(pytanie)) == QtWidgets.QMessageBox.Yes:
                katalog.instaluj(plik, self.dom, True)


def _przycisk(nazwa, akcja, opis):
    g = guzik(nazwa, akcja)
    g.setToolTip(opis)
    return g
