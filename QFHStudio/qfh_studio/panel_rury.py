"""Panel stacji bazowej w rurze: wybór anten na oba końce i wymiary obudowy."""

from dataclasses import fields, replace

import FreeCAD as App

from . import obiekty, obiekty_rury, rura as rr
from .panel_bazowy import PanelBazowy, pokaz_panel
from .widzety import Lista, QtWidgets, Sekcja, Suwak, etykieta, guzik

NOWA, ZLACZE = "nowa", "zlacze"


class PanelRury(PanelBazowy):
    NAZWA, TYTUL = "QFHStudioRura", "Stacja BS w obudowie rurowej"
    WSTEP = "Kliknij „Zbuduj stację”. Powstanie rura z elektroniką, antena GNSS na górze i Wi-Fi pod spodem."
    ZRODLO_EKSPORTU = obiekty_rury

    def __init__(self, okno):
        super().__init__(okno)
        self.ustawienia = QtWidgets.QWidget()
        uklad = QtWidgets.QVBoxLayout(self.ustawienia)
        uklad.setSpacing(6)
        for k in (self.przelacznik_trybu(), self._sekcja_anten(), self._sekcja_rury(), self._sekcja_plikow()):
            uklad.addWidget(k)
        uklad.addStretch(1)
        calosc = QtWidgets.QWidget()
        pion = QtWidgets.QVBoxLayout(calosc)
        pion.setContentsMargins(6, 6, 0, 0)
        pion.addWidget(self.przewijana(self.ustawienia), 1)
        pion.addWidget(self.stopka("Zbuduj stację"))
        self.pokaz_druty.setText("Pokaż druty i płytki w podglądzie")
        self.setWidget(calosc)
        self.setMinimumWidth(430)
        self.dodatkowe = [self.pola[n] for n in ("promien_wewn", "scianka", "pilot", "dol_plytek", "plyta_sanek", "luz_sanek",
                                                 "luz_gwintu", "otwor_wkreta", "zebra", "wysokosc_dlawika")]
        self.ustaw(rr.Rura())
        self.pokaz_zalezne()

    # --- Budowa okna ---

    def _sekcja_anten(self):
        sekcja = Sekcja("Anteny", True)
        self.gorna, self.dolna = Lista(()), Lista(())
        self.odswiez = guzik("Odśwież listę anten z dokumentu", self._wypelnij_listy)
        sekcja.dodaj(etykieta("Na górze, do nieba", "opis"), self.gorna, etykieta("Pod spodem, do robota", "opis"), self.dolna, self.odswiez,
                     etykieta("Antena z dokumentu dostanie głowicę rury i osłonę zamiast swojego mocowania. Kształt drutów się nie zmieni.", "opis"))
        self._wypelnij_listy()
        return sekcja

    def _wypelnij_listy(self):
        dokument = App.ActiveDocument
        anteny = [(a.Name, a.Label) for a in (dokument.Objects if dokument else ()) if obiekty_rury.nadaje_sie(a)]
        for lista, nowa in ((self.gorna, "Nowa QFH GNSS L1 + L5"), (self.dolna, "Nowa QFH Wi-Fi 2,4 GHz")):
            wybrana = lista.currentData()
            lista.clear()
            for klucz, opis in [(NOWA, nowa), (ZLACZE, "Głowica z gniazdem G 1/2 (inna antena)")] + anteny:
                lista.addItem(opis, klucz)
            lista.setCurrentIndex(max(lista.findData(wybrana), 0))

    def _sekcja_rury(self):
        sekcja = Sekcja("Rura i mocowanie", True)
        self.dlawik = Lista([(n, f"Dławik {n}, gwint {s:g} mm".replace(".", ",")) for n, (s, *_) in rr.DLAWIKI.items()])
        self.siodlo = QtWidgets.QCheckBox("Siodło na maszt albo ramię, dwie opaski ślimakowe")
        self.siodlo.toggled.connect(lambda _: self.pokaz_zalezne())
        self.probka = QtWidgets.QCheckBox("Próbka gwintu dławika i wkręta M3")
        self.pola = {
            "dlugosc": Suwak("Długość rury", 100, 300, "mm", 0), "wysokosc_siodla": Suwak("Wysokość siodła", 40, 260, "mm", 0),
            "promien_wewn": Suwak("Promień wnętrza", 27, 60, "mm", 1), "scianka": Suwak("Grubość ścianki", 2.4, 6, "mm", 1),
            "dol_plytek": Suwak("Komora na przewody pod płytkami", 26, 80, "mm", 0), "wysokosc_dlawika": Suwak("Wysokość dławika", 10, 60, "mm", 0),
            "plyta_sanek": Suwak("Grubość sanek", 1.6, 3, "mm", 1), "luz_sanek": Suwak("Luz sanek w prowadnicy", 0.1, 0.6, "mm", 2),
            "pilot": Suwak("Otwór pod wkręt M3", 2.4, 2.9, "mm", 2), "otwor_wkreta": Suwak("Otwór pod wkręt 2 mm odbiornika", 1.5, 1.9, "mm", 2),
            "luz_gwintu": Suwak("Luz gwintu dławika (na średnicy)", 0.1, 0.8, "mm", 2), "zebra": Suwak("Liczba żeber (0 = gładka)", 0, 24, "", 0)}
        sekcja.dodaj(self.dlawik, self.siodlo, *self.pola.values(), self.probka)
        return sekcja

    def _sekcja_plikow(self):
        sekcja = Sekcja("Złożenie do dalszej pracy")
        self.step = guzik("STEP całej stacji…", lambda: self._eksport(obiekty_rury.eksportuj_step))
        sekcja.dodaj(self.step)
        return sekcja

    def pokaz_zalezne(self):
        for pole in self.pola.values():
            pole.setVisible(True)
        self.pola["wysokosc_siodla"].setVisible(self.siodlo.isChecked())
        self.ukryj_dodatkowe()

    # --- Wartości ---

    def odczytaj(self):
        dane = rr.Rura(dlawik=self.dlawik.wartosc(), siodlo=self.siodlo.isChecked(), probka=self.probka.isChecked(),
                       **{n: pole.wartosc() for n, pole in self.pola.items() if n != "zebra"})
        return replace(dane, zebra=round(self.pola["zebra"].wartosc()))

    def ustaw(self, r):
        for pole in fields(r):
            wartosc = getattr(r, pole.name)
            if pole.name in self.pola:
                self.pola[pole.name].ustaw(wartosc)
            elif pole.name == "dlawik":
                self.dlawik.ustaw(wartosc)
            else:
                getattr(self, pole.name).setChecked(wartosc)

    # --- Budowanie ---

    def rozpocznij(self):
        self._komunikat("Buduję stację…", "")
        self.stan.repaint()
        ten_sam = self._projekt_istnieje()
        try:
            uwagi = self._zbuduj(ten_sam)
        except (ValueError, RuntimeError) as blad:
            self.zglos("Nie zbudowano stacji", blad)
            return
        self.otworz(self.projekt)
        nazwy = ", ".join(a.Label for a in obiekty_rury.anteny(self.projekt)) or "dwie głowice z gniazdem G 1/2"
        wiersze = [f"● Rura {self.projekt.RDlugosc:.0f} mm, na końcach: {nazwy}.",
                   "▲ Wymiary anten pochodzą z symulacji gołego drutu. SWR zmierz w założonych osłonach."]
        self._komunikat("<br>".join(wiersze + [f"▲ {u}" for u in uwagi]), "uwaga")
        self._przelacz_druty(self.pokaz_druty.isChecked())
        self.pokaz_calosc(not ten_sam)

    def _zbuduj(self, ten_sam):
        r, uwagi = rr.sprawdz(self.odczytaj())
        dokument = self.projekt.Document if ten_sam else (App.ActiveDocument or App.newDocument("Stacja_BS"))
        App.setActiveDocument(dokument.Name)
        gorna, dolna = (self._antena(lista, dokument) for lista in (self.gorna, self.dolna))
        if gorna and gorna == dolna:
            raise ValueError("Na oba końce rury potrzebne są dwie osobne anteny.")
        # Nowe anteny powstają dopiero, gdy wiadomo, że rura da się wykonać.
        gorna = obiekty_rury.nowa_gnss(r) if self.gorna.currentData() == NOWA else gorna
        dolna = obiekty_rury.nowa_wifi(r) if self.dolna.currentData() == NOWA else dolna
        self.projekt, uwagi_budowy = obiekty_rury.buduj(r, gorna, dolna, self.projekt if ten_sam else None)
        return uwagi + uwagi_budowy

    @staticmethod
    def _antena(lista, dokument):
        """Projekt wybrany z dokumentu albo None dla pozycji „nowa” i „gniazdo”."""
        klucz = lista.currentData()
        if klucz in (NOWA, ZLACZE):
            return None
        antena = dokument.getObject(klucz)
        if antena is None:
            raise ValueError("Tej anteny nie ma już w dokumencie. Odśwież listę.")
        return antena

    def _przelacz_druty(self, widoczne):
        if self._projekt_istnieje():
            for projekt in [self.projekt] + obiekty_rury.anteny(self.projekt):
                obiekty.pokaz_metal(projekt, widoczne)

    def _nowy(self):
        super()._nowy()
        self.zbuduj.setText("Zbuduj stację")
        for lista in (self.gorna, self.dolna):
            lista.setCurrentIndex(0)

    def otworz(self, projekt):
        self.projekt = projekt
        App.setActiveDocument(projekt.Document.Name)
        self.ustaw(obiekty_rury.odczytaj(projekt))
        self._wypelnij_listy()
        for lista, antena in ((self.gorna, projekt.AntenaGorna), (self.dolna, projekt.AntenaDolna)):
            lista.setCurrentIndex(max(lista.findData(antena.Name if antena else ZLACZE), 0))
        self.zbuduj.setText("Zastosuj zmiany")
        self.pokaz_zalezne()


def pokaz(projekt=None):
    return pokaz_panel(PanelRury, projekt, "Rura")
