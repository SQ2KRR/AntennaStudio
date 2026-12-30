"""Panel łączenia anteny z obudową: gniazdo w ścianie, złożenie i sprawdzenie, adapter między dwoma złączami."""
from qfh_studio.jezyk import T

import os
from dataclasses import replace

import FreeCADGui as Gui

from . import gniazdo, obiekty
from .montaz import definicja
from .panel_bazowy import PanelBazowy, pokaz_panel
from .panel_mechaniki import ZLACZA
from .widzety import Lista, QtWidgets, Sekcja, Suwak, etykieta, guzik


class PanelStacji(PanelBazowy):
    NAZWA, TYTUL = "QFHStudioStacja", T("Obudowa")
    WSTEP = T("1. Zaznacz projekt anteny. 2. Zaznacz ścianę obudowy. 3. Wykonaj gniazdo.")

    def __init__(self, okno):
        super().__init__(okno)
        self.antena, self.sciana, self.gniazdo = None, None, None
        self.zlacze = None
        self.ustawienia = QtWidgets.QWidget()
        uklad = QtWidgets.QVBoxLayout(self.ustawienia)
        uklad.setSpacing(6)
        zlacze, miejsce, calosc_stacji = Sekcja(T("Złącze"), True), Sekcja(T("Miejsce w obudowie"), True), Sekcja(T("Złożenie"), True)
        self.opis_zlacza, self.opis_sciany = etykieta(T("Nie wybrano złącza."), "opis"), etykieta(T("Nie wybrano ściany."), "opis")
        zlacze.dodaj(guzik(T("Weź złącze z zaznaczonej anteny"), self.wez_z_anteny), guzik(T("Wczytaj definicję JSON…"), self._wczytaj), self.opis_zlacza,
                     guzik(T("Zapisz definicję JSON i STEP…"), self._zapisz))
        self.dx, self.dy = Suwak(T("Przesunięcie w bok od środka ściany"), -200, 200, "mm", 1), Suwak(T("Przesunięcie w górę ściany"), -200, 200, "mm", 1)
        self.obrot = Suwak(T("Obrót znacznika kąta"), -180, 180, "°", 0)
        for pole in (self.dx, self.dy, self.obrot):
            pole.ustaw(0)
        miejsce.dodaj(guzik(T("Weź zaznaczoną ścianę obudowy"), self.wez_sciane), self.opis_sciany, self.dx, self.dy, self.obrot)
        calosc_stacji.dodaj(etykieta(T("Kopie części anteny stają na gnieździe, a program szuka kolizji. Wybierz dowolną antenę z tym samym złączem."), "opis"),
                            guzik(T("Złóż stację z zaznaczoną anteną"), self.zloz))
        calosc_stacji.dodaj(guzik(T("Zapisz obudowę z gniazdem (STEP i STL)…"), self._zapisz_obudowe))
        adapter = Sekcja(T("Przejściówka do innego złącza"))
        self.docelowe = Lista(ZLACZA[:-1])
        self.docelowy_gwint = Lista([(n, n) for n in definicja.ROZMIARY])
        self.docelowe.activated.connect(lambda _: self.docelowy_gwint.setVisible(self.docelowe.wartosc() == definicja.GWINT))
        adapter.dodaj(etykieta(T("Gdy obudowa ma już inne gniazdo niż antena. Wybierz złącze obudowy, a złącze anteny weź wyżej."), "opis"),
                      self.docelowe, self.docelowy_gwint, guzik(T("Utwórz i zapisz przejściówkę…"), self._przejsciowka))
        for k in (zlacze, miejsce, calosc_stacji, adapter):
            uklad.addWidget(k)
        uklad.addStretch(1)
        calosc = QtWidgets.QWidget()
        pion = QtWidgets.QVBoxLayout(calosc)
        pion.setContentsMargins(6, 6, 0, 0)
        pion.addWidget(self.przewijana(self.ustawienia), 1)
        pion.addWidget(self.stopka(T("Wykonaj gniazdo")))
        for k in (self.eksport, self.eksport_3mf, self.pokaz_druty, self.nowy):
            k.hide()
        self.setWidget(calosc)
        self.setMinimumWidth(430)

    def pokaz_zalezne(self):
        pass

    @staticmethod
    def _zaznaczona_antena():
        for s in Gui.Selection.getSelectionEx("", 0):
            projekt = getattr(s.Object, "Projekt", None) or s.Object
            if "MMocowanie" in projekt.PropertiesList:
                return projekt
        raise ValueError(T("Zaznacz antenę w drzewie albo w widoku."))

    def _blad(self, blad):
        self._komunikat(f"▲ {blad}", "uwaga")

    def ustaw_zlacze(self, z):
        self.zlacze = z
        self.opis_zlacza.setText(gniazdo.opis(z))

    def wez_z_anteny(self):
        try:
            self.antena = self._zaznaczona_antena()
            self.ustaw_zlacze(gniazdo.definicja_anteny(self.antena))
        except ValueError as blad:
            self._blad(blad)

    def _wczytaj(self):
        plik, _ = QtWidgets.QFileDialog.getOpenFileName(self, T("Definicja złącza"), os.path.expanduser("~"), T("Definicja złącza (*.json)"))
        if plik:
            try:
                self.ustaw_zlacze(gniazdo.wczytaj_interfejs(plik))
            except (ValueError, OSError) as blad:
                self._blad(blad)

    def _zapisz(self):
        if not self.zlacze:
            self._blad(T("Najpierw weź złącze z anteny."))
            return
        katalog = QtWidgets.QFileDialog.getExistingDirectory(self, T("Gdzie zapisać definicję?"), os.path.expanduser("~"))
        if katalog:
            self._zapisz_pliki(lambda: gniazdo.zapisz_interfejs(self.zlacze, katalog))

    def wez_sciane(self):
        for s in Gui.Selection.getSelectionEx("", 0):
            for nazwa, f in zip(s.SubElementNames, s.SubObjects):
                if f.ShapeType == "Face":
                    self.sciana = s.Object, f
                    self.opis_sciany.setText(f"{s.Object.Label}, {nazwa.split('.')[-1]}")
                    return
        self._blad(T("Zaznacz płaską ścianę obudowy."))

    def rozpocznij(self):
        try:
            if not self.zlacze or not self.sciana:
                raise ValueError(T("Wybierz złącze i ścianę obudowy."))
            obudowa, sciana = self.sciana
            if not obudowa.Document:
                raise ValueError(T("Obudowa została usunięta. Wybierz ścianę jeszcze raz."))
            styk = gniazdo.styk_na_scianie(sciana, self.dx.wartosc(), self.dy.wartosc(), self.obrot.wartosc())
            z = gniazdo.dopasuj_scianke(obudowa, styk, self.zlacze)
            self.gniazdo = gniazdo.wykonaj(obudowa, styk, z)
        except (ValueError, RuntimeError, ReferenceError) as blad:
            self._blad(blad)
            return
        zmiana = "" if z.scianka == self.zlacze.scianka or z.rodzaj not in (definicja.GWINT, definicja.BAGNET) else (
            T("<br>▲ Ścianka ma tu {0:g} mm, a antena jest na {1:g} mm. Zmień ją w złączu anteny i zbuduj antenę ponownie, zanim wydrukujesz.").format(z.scianka, self.zlacze.scianka))
        self._komunikat(T("● Powstało gniazdo: {0}. Oryginalna obudowa zostaje bez zmian, tylko ukryta.{1}").format(gniazdo.opis(z), zmiana), "uwaga" if zmiana else "ok")

    def _zapisz_obudowe(self):
        if self.gniazdo is None or not self.gniazdo.Document:
            self._blad(T("Najpierw wykonaj gniazdo."))
            return
        katalog = QtWidgets.QFileDialog.getExistingDirectory(self, T("Gdzie zapisać obudowę?"), os.path.expanduser("~"))
        if katalog:
            self._zapisz_pliki(lambda: gniazdo.zapisz_bryly(self.gniazdo.Shape, katalog, "obudowa_z_gniazdem"))

    def _przejsciowka(self):
        if not self.zlacze:
            self._blad(T("Najpierw weź złącze z anteny."))
            return
        katalog = QtWidgets.QFileDialog.getExistingDirectory(self, T("Gdzie zapisać przejściówkę?"), os.path.expanduser("~"))
        if katalog:
            self.przejsciowka_do(katalog)

    def przejsciowka_do(self, katalog):
        obudowa = replace(self.zlacze, rodzaj=self.docelowe.wartosc(), rozmiar=self.docelowy_gwint.wartosc(), kolnierz=0.0)
        self._zapisz_pliki(lambda: gniazdo.zapisz_bryly(gniazdo.wykonaj_przejsciowke(self.zlacze, obudowa).Shape, katalog, "przejsciowka"))

    def zloz(self):
        try:
            if self.gniazdo is None or not self.gniazdo.Document:
                raise ValueError(T("Najpierw wykonaj gniazdo."))
            antena = self._zaznaczona_antena() if Gui.Selection.getSelectionEx("", 0) else self.antena
            if antena is None:
                raise ValueError(T("Zaznacz antenę."))
            _, uwagi = gniazdo.zloz(self.gniazdo, antena)
        except (ValueError, ReferenceError) as blad:
            self._blad(blad)
            return
        antena.Visibility = False
        for czesc in obiekty.czesci(antena):
            czesc.Visibility = False
        self._komunikat("<br>".join(f"▲ {u}" for u in uwagi) or T("● Stacja złożona: strony pasują i nic na siebie nie wchodzi. "
                        "Luz potwierdź wydrukowaną próbką."), "uwaga" if uwagi else "ok")
        self.pokaz_calosc(True)


def pokaz(projekt=None):
    return pokaz_panel(PanelStacji, None, "Stacja")
