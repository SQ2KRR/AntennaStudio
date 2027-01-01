"""Główny panel: zastosowanie, pasmo, konstrukcja, a potem model, wyniki, rysunki i teoria w jednym miejscu."""
from qfh_studio.jezyk import T, znak

import json
from pathlib import Path

import FreeCAD as App
import FreeCADGui as Gui

from . import dokumentacja, informacje, katalog, konstrukcje, miniatury, obiekty, panel, panel_wifi, projekt_modulu, wifi
from .formularz import Formularz
from .karta_biblioteki import KartaBiblioteki
from .karty_projektu import KartaRysunkow, KartaWynikow, PodgladZlacza
from .konstrukcje import montaz, opisy, pola, teoria, zapis
from .konstrukcje.rysunki import RYSUNKI
from .konstrukcje.wzorce import UWAGI_RF
from .panel_bazowy import PanelBazowy, pokaz_panel, preferencje
from .panel_wspolny import dodaj_rysunki, naglowek_kroku, ponumeruj
from .program import PODPIS
from .widzety import Lista, PoleLiczby, QtCore, QtWidgets, etykieta, guzik

SWR_CEL = 2.0
# Kierunki patrzenia na złącze: zwykle siedzi za anteną, a w antenach pionowych w głowicy pod promiennikiem.
OD_TYLU, OD_GORY = (1.0, 0.7, -0.45), (-1.0, 0.7, -0.6)
WLASNY_ZAKRES = "Własny zakres"
# Dane, których oczekują moduły API 1, choć nowe konstrukcje liczą je same.
DANE_API_1 = {"vf": 0.66, "linia": 50.0, "opor": 50.0}


class Studio(PanelBazowy):
    NAZWA = "ASKatalog"
    TYTUL = PODPIS
    ZRODLO_EKSPORTU = projekt_modulu
    WSTEP = T("Wybierz zastosowanie, pasmo i antenę, a potem kliknij „Zbuduj antenę”.")

    def __init__(self, okno):
        super().__init__(okno)
        self.wynik, self.zlozenie, self.klucz_rf = None, None, None
        self._zbuduj_okno()
        self._polacz()
        self.zmien_kategorie()

    # --- Budowa okna ---

    def _zbuduj_okno(self):
        korzen = QtWidgets.QWidget()
        self.setWidget(korzen)
        self.karty = QtWidgets.QTabWidget()
        self.wyniki, self.rysunki = KartaWynikow(), KartaRysunkow()
        dom = Path(App.getUserAppDataDir()) / "AntennaStudio" / "moduly"
        dom.mkdir(parents=True, exist_ok=True)
        self.biblioteka = KartaBiblioteki(dom)
        self.ustawienia = self._karta_projektu()
        for strona, nazwa in ((self.ustawienia, T("Projekt")), (self.wyniki, T("Wyniki")), (self.rysunki, T("Rysunki")), (self.biblioteka, T("Biblioteka"))):
            self.karty.addTab(self.przewijana(strona), nazwa)
        self.karta_wymiarow = informacje.Karta(self)
        pion = QtWidgets.QVBoxLayout(korzen)
        for widget, rozciaganie in ((self.karty, 1), (self._wybor_czesci(), 0), (self.karta_wymiarow, 0), (self.stopka(), 0)):
            pion.addWidget(widget, rozciaganie)

    def _wybor_czesci(self):
        """Na antenie długiej na kilkanaście metrów drukowanej części nie da się znaleźć okiem."""
        self.czesc = Lista([])
        self.czesc.setToolTip(T("Przybliża widok 3D do wybranej drukowanej części. „Cała antena” wraca do widoku całości."))
        self.czesc.activated.connect(lambda *_: self.pokaz_czesc())
        self.czesc.hide()
        return self.czesc

    def _odswiez_czesci(self):
        self.czesc.clear()
        self.czesc.addItem(T("Widok: cała antena"), None)
        if self._projekt_istnieje():
            for nazwa, sztuk, obiekt in projekt_modulu.rozne_drukowane(self.projekt):
                self.czesc.addItem(T("Część do druku: {0} × {1}").format(sztuk, nazwa), obiekt.Name)
        self.czesc.setVisible(self.czesc.count() > 1)

    def pokaz_czesc(self):
        obiekt = self._projekt_istnieje() and self.czesc.wartosc() and self.projekt.Document.getObject(self.czesc.wartosc())
        if obiekt:
            obiekty.przybliz(obiekt, (-1.0, 0.9, -0.5))
        else:
            self.pokaz_calosc(True)

    def _karta_projektu(self):
        strona = QtWidgets.QWidget()
        pion = QtWidgets.QVBoxLayout(strona)
        self._listy_wyboru()
        self.formularz = Formularz()
        self.podglad_zlacza = PodgladZlacza()
        # Tryb na samej górze, jak w pozostałych dodatkach; wybory to ponumerowane kroki, a „Zakres pracy” należy do kroku „Pasmo”.
        pion.addWidget(self.przelacznik_trybu())
        self.kroki = []
        for nazwa, widget in ((T("Zastosowanie"), self.kategoria), (T("Pasmo"), self.pasmo), (T("Zakres pracy"), self._pola_zakresu()), (T("Antena"), self.typ)):
            if nazwa == T("Zakres pracy"):
                pion.addWidget(etykieta(nazwa, "opis"))
            else:
                self.kroki.append(naglowek_kroku(nazwa, widget.toolTip()))
                pion.addWidget(self.kroki[-1])
            pion.addWidget(widget)
        ponumeruj(self.kroki, not self.zaawansowane.isChecked())
        self.zaawansowane.toggled.connect(lambda zaawansowany: ponumeruj(self.kroki, not zaawansowany))
        for widget in (self.opis, self.poza_lista, self._przyciski_projektu(), self.formularz, self._zestawy(), self.wczytaj_grupe):
            pion.addWidget(widget)
        pion.addStretch()
        return strona

    def _listy_wyboru(self):
        self.kategoria = Lista([(n, n) for n in katalog.PASMA])
        self.kategoria.setToolTip(T("Do czego ma służyć antena. Od tego zależą proponowane pasma i konstrukcje."))
        self.pasmo = Lista([])
        self.pasmo.setToolTip(T("Gotowe zakresy. Zmiana częstotliwości poniżej przełącza na własny zakres."))
        self.typ = Lista([])
        self.typ.setToolTip(T("Na liście są tylko konstrukcje, które mają sens w tym paśmie i dają się kompletnie zaprojektować."))
        self.opis, self.poza_lista = etykieta("", "opis"), etykieta("", "opis")
        self.wczytaj_grupe = guzik(T("Otwórz zaznaczony projekt"), self.wczytaj_zaznaczony)
        self.wczytaj_grupe.setToolTip(T("Zaznacz grupę projektu w drzewie. To samo robi dwuklik na grupie."))

    def _pola_zakresu(self):
        """Dolna i górna częstotliwość obok siebie."""
        rzad = QtWidgets.QWidget()
        uklad = QtWidgets.QHBoxLayout(rzad)
        uklad.setContentsMargins(0, 0, 0, 0)
        self.dol, self.gora = PoleLiczby(), PoleLiczby()
        for pole, nazwa in ((self.dol, T("Od")), (self.gora, T("Do"))):
            pole.setDecimals(3)
            pole.setRange(1.0, 7000.0)
            pole.setKeyboardTracking(False)
            pole.setPrefix(f"{nazwa} ")
            pole.setSuffix(" " + T("MHz"))
            pole.setToolTip(T("W całym tym zakresie program pilnuje SWR. Węższy zakres daje lepsze dopasowanie i większy zysk."))
            uklad.addWidget(pole)
        return rzad

    def _przyciski_projektu(self):
        self.edytor_anteny = guzik(T("Ustawienia anteny…"), self.otworz_edytor)
        self.edytor_anteny.setToolTip(T("Ta antena ma osobny edytor: szkielet, drut, podstawa, osłona i złącze."))
        return self.rzad_pomocy(self.edytor_anteny)

    def _zestawy(self):
        """Zapamiętane materiały: drut, nośnik, złącze i maszt, które masz w warsztacie."""
        self.zestawy = QtWidgets.QWidget()
        uklad = QtWidgets.QVBoxLayout(self.zestawy)
        uklad.setContentsMargins(0, 4, 0, 4)
        self.zestaw = Lista([])
        self.zestaw.setToolTip(T("Wczytuje zapisane materiały do obecnego projektu."))
        zachowaj = guzik(T("Zachowaj moje materiały…"), self.dodaj_zestaw)
        zachowaj.setToolTip(T("Zapisuje średnicę drutu, luz, nośnik, złącze, kabel i maszt pod wybraną nazwą."))
        for widget in (self.zestaw, zachowaj):
            uklad.addWidget(widget)
        self.dodatkowe.append(self.zestawy)
        self._odczytaj_zestawy()
        return self.zestawy

    def _polacz(self):
        self.kategoria.activated.connect(lambda *_: self.zmien_kategorie())
        self.pasmo.activated.connect(lambda *_: self.zmien_pasmo())
        self.typ.activated.connect(lambda *_: self.zmien_antene())
        self.zestaw.activated.connect(lambda *_: self.wczytaj_zestaw())
        for pole in (self.dol, self.gora):
            pole.valueChanged.connect(lambda *_: self.zmien_zakres())
        self.formularz.zmieniono.connect(self._po_zmianie_ustawien)
        self.biblioteka.zmieniono.connect(self.odswiez_anteny)
        self.rysunki.zapis.connect(self.zapisz_dokumentacje)
        self.rysunki.zapis_step.connect(lambda: self._eksport(projekt_modulu.eksportuj_step))

    # --- Wybór anteny ---

    def zmien_kategorie(self):
        self.pasmo.clear()
        for nazwa in katalog.PASMA[self.kategoria.wartosc()]:
            self.pasmo.addItem(T(nazwa), nazwa)
        self.zmien_pasmo()

    def zmien_pasmo(self):
        self._ustaw_zakres(*katalog.PASMA[self.kategoria.wartosc()][self.pasmo.wartosc()])
        self.odswiez_anteny()

    def _ustaw_zakres(self, dol, gora):
        for pole, wartosc in ((self.dol, dol), (self.gora, gora)):
            blokada = QtCore.QSignalBlocker(pole)
            pole.setValue(wartosc)
            del blokada

    def zmien_zakres(self):
        if self.gora.value() < self.dol.value():
            self._ustaw_zakres(*sorted((self.dol.value(), self.gora.value())))
        self.pasmo.setCurrentIndex(-1)
        self.odswiez_anteny()

    @property
    def granice(self):
        return self.dol.value(), self.gora.value()

    def odswiez_anteny(self):
        poprzednia = self.typ.wartosc()
        dostepne, odrzucone = anteny(self.kategoria.wartosc(), *self.granice, self.biblioteka.aktywne())
        self.typ.clear()
        for klucz, nazwa in dostepne:
            self.typ.addItem(nazwa, klucz)
        dodaj_rysunki(self.typ, miniatury.anten(), (60, 40))
        self.poza_lista.setText(T("Poza listą: ") + "; ".join(f"{nazwa} ({powod})" for nazwa, powod in odrzucone) + "." if odrzucone else "")
        self.typ.ustaw(poprzednia)
        self.zmien_antene(zachowaj=poprzednia == self.typ.wartosc())

    def zmien_antene(self, zachowaj=False):
        """Nowe pole wyboru oznacza nowy formularz. `zachowaj` przenosi to, co użytkownik zmienił ręcznie."""
        wlasne = self._zmienione() if zachowaj else {}
        self.formularz.ustaw_pola(self._pola())
        self.formularz.ustaw(wlasne)
        self.opis.setText(self._opis_anteny())
        if not zachowaj:
            self._nowy()
        self.pokaz_zalezne()

    def _zmienione(self):
        return {k: x.wartosc() for k, x in self.formularz.wiersze.items() if x.wartosc() != x.pole.domyslna}

    @property
    def rodzina(self):
        """Konstrukcja z nowego silnika albo None, gdy wybrano osobny edytor lub moduł."""
        return konstrukcje.RODZINY.get((self.typ.wartosc() or "").removeprefix("k:"))

    @property
    def modul(self):
        return self.biblioteka.moduly.get(self.typ.wartosc())

    def _pola(self):
        if self.rodzina:
            return konstrukcje.pola_nowego_projektu(self.rodzina, sum(self.granice) / 2)
        return katalog.pola(self.modul) if self.modul else ()

    def _opis_anteny(self):
        if self.rodzina:
            return self.rodzina.OPIS
        if self.modul:
            return f"{self.modul['zrodlo']} {self.modul['zasilanie']}"
        return T("Ta antena ma osobny edytor z podstawą, osłoną i złączem. „Zbuduj antenę” użyje ustawień domyślnych.")

    # --- Co widać ---

    def pokaz_zalezne(self):
        self.formularz.ustaw_tryb(self.zaawansowane.isChecked())
        osobny = (self.typ.wartosc() or "").startswith(("q:", "w:"))
        self.edytor_anteny.setVisible(osobny)
        self.teoria.setVisible(self.rodzina is not None)
        self.pokaz_zlacze.setVisible(self.rodzina is not None)
        self.zestawy.setVisible(self.rodzina is not None)
        self.poza_lista.setVisible(self.zaawansowane.isChecked() and bool(self.poza_lista.text()))
        self.zbuduj.setText(T("Utwórz model") if self.modul else T("Zbuduj antenę"))
        self.zbuduj.setEnabled(bool(self.typ.wartosc()))
        self._pokaz_gniazdo()
        self.ukryj_dodatkowe()

    def _pokaz_gniazdo(self):
        """Podgląd stoi w sekcji ze złączem, tuż pod listą, z której się je wybiera."""
        wiersz = self.formularz.wiersze.get("gniazdo")
        gniazdo = konstrukcje.GNIAZDA.get(wiersz.wartosc()) if wiersz else None
        if wiersz:
            uklad = self.formularz.sekcje[pola.ZASILANIE].uklad
            uklad.insertWidget(uklad.indexOf(wiersz) + 1, self.podglad_zlacza)
        else:
            self.podglad_zlacza.setParent(None)
        self.podglad_zlacza.pokaz(gniazdo)

    def _po_zmianie_ustawien(self):
        self._pokaz_gniazdo()
        if self._projekt_istnieje():
            self._komunikat(T("○ Ustawienia zmienione. Kliknij „Zbuduj antenę”, żeby przebudować model."), "")

    def _zajety(self, tak):
        super()._zajety(tak)
        self.rysunki.setEnabled(not tak)

    def _nowy(self):
        super()._nowy()
        self.wynik = self.zlozenie = self.klucz_rf = None
        self.rysunki.ustaw(())
        self._odswiez_czesci()

    # --- Budowanie ---

    def ustawienia_anteny(self):
        """Wszystko, czego potrzebuje silnik: formularz, zakres i pole druku."""
        x, y, z = informacje.pole_druku()
        dol, gora = self.granice
        return konstrukcje.uzupelnij(self.rodzina, {**self.formularz.wartosci(), "dol": dol, "gora": gora, "x": float(x), "y": float(y), "z": float(z)})

    def rozpocznij(self):
        if self.rodzina:
            self._zbuduj_konstrukcje()
        elif self.modul:
            self._zbuduj_modul()
        elif self.typ.wartosc():
            self.otworz_edytor().rozpocznij()

    def _zbuduj_konstrukcje(self):
        rodzina, p = self.rodzina, self.ustawienia_anteny()
        klucz = konstrukcje.klucz_obliczen(rodzina, p)
        if klucz == self.klucz_rf and self.wynik:
            # Zmieniły się tylko części, które nie wpływają na prądy, więc nie ma czego liczyć od nowa.
            gotowe = self.wynik[2:]
            self.uruchom(lambda postep: gotowe, T("Składam model…"), lambda wynik: self._zapisz_konstrukcje(rodzina, p, wynik, klucz))
            return
        self.uruchom(lambda postep: konstrukcje.policz(rodzina, p, postep), T("Dobieram wymiary symulacją…"),
                     lambda wynik: self._zapisz_konstrukcje(rodzina, p, wynik, klucz))

    def _zapisz_konstrukcje(self, rodzina, p, wynik, klucz):
        w, d, o = wynik
        zlozenie = konstrukcje.zloz(rodzina, p, w, d)
        dane = {**zapis.do_slownika(rodzina, p, w, d, o), "zastosowanie": self.kategoria.wartosc(), "pasmo": self.pasmo.wartosc() or WLASNY_ZAKRES, "uwagi_montazu": zlozenie.uwagi}
        nowy = not self._projekt_istnieje()
        self.projekt = projekt_modulu.zapisz(dane, tytul(rodzina, p), zlozenie.czesci, dokumentacja.wykaz_w_wierszach(zlozenie), None if nowy else self.projekt)
        if nowy and projekt_modulu.ukryj_inne(self.projekt):
            zlozenie.uwagi.append(T("Poprzednie projekty są ukryte; włączysz je ikoną oka w drzewie."))
        self._przyjmij((rodzina, p, w, d, o), zlozenie, klucz)
        self.pokaz_calosc(nowy)

    def _przyjmij(self, wynik, zlozenie, klucz):
        """Wspólny koniec budowania i otwierania: karty, wymiary, komunikat i okno teorii mówią o tym samym."""
        self.wynik, self.zlozenie, self.klucz_rf = wynik, zlozenie, klucz
        rodzina, p, w, d, o = wynik
        self.wyniki.pokaz(p, o, SWR_CEL)
        self.rysunki.ustaw([(k, nazwa, lambda rysuj=rysuj: rysuj(self._podaj_zlozenie(), PODPIS)) for k, nazwa, rysuj in RYSUNKI])
        self.okno_teorii.odswiez(teoria.strona(rodzina, p, w, d, o))
        projekt_modulu.pokaz_metal(self.projekt, self.pokaz_druty.isChecked())
        projekt_modulu.przeswietl(self.projekt, self.pokaz_zlacze.isChecked())
        self.karta_wymiarow.zmierz()
        self._odswiez_czesci()
        self._komunikat(*_komunikat_wyniku(o, zlozenie, self.kategoria.wartosc() in katalog.ODBIORCZE))

    def _podaj_zlozenie(self):
        """Po otwarciu pliku bryły złożenia odtwarzamy dopiero wtedy, gdy ktoś chce zobaczyć rysunki."""
        if self.zlozenie is None and self.wynik:
            rodzina, p, w, d, _ = self.wynik
            self.zlozenie = konstrukcje.zloz(rodzina, p, w, d)
        return self.zlozenie

    def skladanie(self):
        zlozenie = None if self.modul else self._podaj_zlozenie()
        return (opisy.montaz(zlozenie), opisy.zasilanie(zlozenie)) if zlozenie else ((), ())

    def _zbuduj_modul(self):
        m = self.modul
        x, y, z = informacje.pole_druku()
        p = {**DANE_API_1, "x": x, "y": y, "z": z, **self.formularz.wartosci(), "f": sum(self.granice) / 2}
        try:
            czesci, wykaz = katalog.wykonaj(m, p)
            nowy = not self._projekt_istnieje()
            self.projekt = projekt_modulu.zapisz({"id": m["id"], "modul": m["wersja"], "p": p}, m["nazwa"], projekt_modulu.z_krotek(czesci), wykaz,
                                                 None if nowy else self.projekt)
        except Exception as wyjatek:
            self.zglos(T("Nie udało się zbudować modelu"), wyjatek)
            return
        self.karta_wymiarow.zmierz()
        self.pokaz_calosc(nowy)
        self._komunikat(T("● {0} części. ").format(len(czesci)) + " ".join(wykaz), "ok")

    # --- Osobne edytory ---

    def otworz_edytor(self):
        """QFH, helisa i anteny Wi-Fi mają własne panele; tu tylko przekazujemy im pasmo."""
        rodzaj, klucz = self.typ.wartosc().split(":")
        okno = panel.pokaz() if rodzaj == "q" else panel_wifi.pokaz()
        if okno.obliczenia_trwaja:
            okno._komunikat(T("Trwają obliczenia. Poczekaj albo kliknij „Przerwij”."), "uwaga")
            raise ValueError(T("Edytor jeszcze liczy poprzednią antenę."))
        okno._nowy()
        kategoria, pasmo = self.kategoria.wartosc(), self.pasmo.wartosc() or WLASNY_ZAKRES
        if rodzaj == "q":
            gnss = kategoria == katalog.GNSS
            okno.zakres_katalogu(klucz, *self.granice, gnss, gnss and pasmo.startswith("RTK"))
        else:
            okno.z_katalogu(klucz, *self.granice)
        informacje.powiaz(okno, kategoria, pasmo)
        okno.sekcja_pasma.naglowek.setChecked(True)
        return okno

    # --- Teoria i złącze ---

    def tresc_teorii(self):
        p = self.ustawienia_anteny()
        aktualny = self.wynik and self.wynik[0] is self.rodzina and self._projekt_istnieje() and p == self.wynik[1]
        return teoria.strona(*(self.wynik if aktualny else (self.rodzina, p)))

    def kierunek_zlacza(self):
        return OD_GORY if self.rodzina.KLUCZ in konstrukcje.NA_RURZE else OD_TYLU

    # --- Otwieranie i zapis ---

    def otworz(self, grupa):
        """Wołane przez dwuklik w drzewie."""
        try:
            self._wczytaj(grupa)
        except Exception as wyjatek:
            self.zglos(T("Nie udało się otworzyć projektu"), wyjatek)

    def wczytaj_zaznaczony(self):
        zaznaczone = Gui.Selection.getSelection()
        if not zaznaczone:
            self._komunikat(T("▲ Najpierw zaznacz grupę projektu w drzewie."), "uwaga")
            return
        self.otworz(zaznaczone[0])

    def _wczytaj(self, grupa):
        dane = projekt_modulu.odczytaj(grupa)
        if dane["id"] not in konstrukcje.RODZINY:
            self._wczytaj_modul(grupa, dane)
        elif dane.get("silnik") in (2, 3, zapis.SILNIK):
            self._wczytaj_konstrukcje(grupa, dane)
        elif dane.get("silnik", 1) == 1:
            self._wczytaj_dawny(grupa, dane)
        else:
            raise ValueError(T("Nieobsługiwana wersja formatu projektu: {0}").format(dane.get('silnik')))

    def _wczytaj_konstrukcje(self, grupa, dane):
        wynik = zapis.ze_slownika(dane)
        rodzina, p = wynik[:2]
        self._pokaz_projekt(dane["zastosowanie"], dane["pasmo"], (p["dol"], p["gora"]), "k:" + rodzina.KLUCZ, p)
        self.projekt = grupa
        podglad = _bez_bryl(rodzina, p, wynik)
        podglad.uwagi.extend(dane.get("uwagi_montazu", [T("UWAGA RF: zapis starszej wersji nie ma audytu osprzętu. Przebuduj złożenie przed wykonaniem anteny.")]))
        self._przyjmij(wynik, podglad, None)
        self.zlozenie = None

    def _wczytaj_dawny(self, grupa, dane):
        stare = dane["p"]
        kategoria, pasmo = stare.get("zastosowanie_as") or "Krótkofalarstwo", stare.get("pasmo_as")
        zakres = katalog.PASMA.get(kategoria, {}).get(pasmo, (stare["f"], stare["f"]))
        p = zapis.z_dawnego(dane, *zakres)
        self._pokaz_projekt(kategoria, pasmo, zakres, "k:" + dane["id"], p)
        self.projekt = grupa
        self._komunikat(T("▲ Projekt z wersji 1.x: nie miał zasilania ani symulacji. Kliknij „Zbuduj antenę”, żeby zastąpić go kompletnym. "
                        "Żeby stary zachować, najpierw zrób kopię pliku."), "uwaga")

    def _wczytaj_modul(self, grupa, dane):
        if dane["id"] not in self.biblioteka.aktywne():
            raise ValueError(T("brakuje modułu {0}. Zainstaluj go albo włącz w Bibliotece.").format(dane['id']))
        f = dane["p"].get("f", 435.0)
        self._pokaz_projekt(katalog.CZESCI, None, (f, f), dane["id"], dane["p"])
        self.projekt = grupa
        self.karta_wymiarow.zmierz()
        self._komunikat(T("○ Otwarto: {0}.").format(grupa.Label), "")

    def _pokaz_projekt(self, kategoria, pasmo, zakres, typ, ustawienia):
        self.kategoria.ustaw(kategoria)
        self.zmien_kategorie()
        self._ustaw_zakres(*zakres)
        self.pasmo.setCurrentIndex(self.pasmo.findData(pasmo))
        self.odswiez_anteny()
        if self.typ.findData(typ) < 0:
            # Zapisany projekt musi się dać otworzyć, nawet jeśli dziś nie proponujemy tej anteny w tym paśmie.
            self.typ.addItem(konstrukcje.RODZINY[typ.removeprefix("k:")].NAZWA, typ)
        self.typ.ustaw(typ)
        self.zmien_antene()
        self.formularz.ustaw(ustawienia)
        self.karty.setCurrentWidget(self.karty.widget(0))

    def zapisz_dokumentacje(self):
        katalog_docelowy = self._katalog(T("Gdzie zapisać dokumentację?"))
        if not katalog_docelowy:
            return
        if not self.wynik:
            self._komunikat(T("▲ Dokumentację mają anteny z tego panelu. Najpierw kliknij „Zbuduj antenę”."), "uwaga")
            return
        self._zapisz_pliki(lambda: dokumentacja.zapisz(self.projekt, self._podaj_zlozenie(), self.wynik, self.rysunki.svg, katalog_docelowy))

    # --- Zestawy materiałów ---

    @staticmethod
    def _zapisane_zestawy():
        return json.loads(preferencje().GetString("ProfileStudio", "{}") or "{}")

    def _odczytaj_zestawy(self, wybrany=None):
        self.zestaw.clear()
        self.zestaw.addItem(T("Moje materiały: wybierz zestaw"), None)
        for nazwa in self._zapisane_zestawy():
            self.zestaw.addItem(nazwa, nazwa)
        self.zestaw.ustaw(wybrany)

    def dodaj_zestaw(self):
        nazwa, zgoda = QtWidgets.QInputDialog.getText(self, T("Moje materiały"), T("Nazwa zestawu"))
        if not zgoda or not nazwa.strip():
            return
        wartosci = {k: v for k, v in self.formularz.wartosci().items() if k in pola.MATERIALY}
        preferencje().SetString("ProfileStudio", json.dumps({**self._zapisane_zestawy(), nazwa.strip(): wartosci}))
        self._odczytaj_zestawy(nazwa.strip())

    def wczytaj_zestaw(self):
        if self.zestaw.wartosc():
            self.formularz.ustaw(self._zapisane_zestawy()[self.zestaw.wartosc()])


# --- Funkcje bez okna ----------------------------------------------------

def anteny(kategoria, dol, gora, moduly):
    """([(klucz, nazwa)] do wyboru, [(nazwa, powód)] odrzuconych)."""
    if kategoria == katalog.CZESCI:
        return [(k, m["nazwa"]) for k, m in moduly.items()], []
    osobne = _osobne_edytory(dol, gora)
    if kategoria == katalog.GNSS:
        # Satelity nadają falę kołową z całego nieba: antena liniowa albo kierunkowa traci tu sygnał z definicji.
        return osobne, [(T("pozostałe"), T("są liniowe albo kierunkowe, a satelity nadają falą kołową z całego nieba"))]
    odbior = kategoria in katalog.ODBIORCZE
    powody = {k: konstrukcje.pasuje(r, dol, gora, odbior) for k, r in konstrukcje.RODZINY.items()}
    if odbior:
        # Do słuchania zwykle szuka się prostej anteny, więc takie są na początku listy.
        powody = {k: powody[k] for k in (*konstrukcje.PROSTE, *(k for k in powody if k not in konstrukcje.PROSTE))}
    dobre = [("k:" + k, konstrukcje.RODZINY[k].NAZWA) for k, powod in powody.items() if not powod]
    return dobre + osobne, [(konstrukcje.RODZINY[k].NAZWA, powod) for k, powod in powody.items() if powod]


def _osobne_edytory(dol, gora):
    lista = [("q:" + k, nazwa) for k, nazwa in panel.ANTENY if panel.ZAKRESY[k][0] <= dol <= gora <= panel.ZAKRESY[k][1]]
    if 2300 <= dol <= gora <= 2600:
        lista += [("w:" + k, nazwa) for k, nazwa in wifi.NAZWY.items() if k != wifi.BIQUAD]
    return lista


def tytul(rodzina, p):
    zakres = f"{p['dol']:g}-{p['gora']:g}" if p["gora"] > p["dol"] else f"{p['f']:g}"
    return f"{rodzina.NAZWA} {zakres} MHz".replace(".", znak())


def _bez_bryl(rodzina, p, wynik):
    """Do samego komunikatu po otwarciu pliku wystarczy pusta lista części, bez kosztu składania modelu."""
    return montaz.Projekt(rodzina, p, rodzina.wykonanie(p, wynik[2]), wynik[3])


def _komunikat_wyniku(o, zlozenie, odbior=False):
    znak, zdanie, poziom = teoria.ocena(o, SWR_CEL, odbior)
    drukowane = sum(c.rodzaj == "druk" for c in zlozenie.czesci)
    tresc = T("{0} {1}. Zysk {2:.1f} dBi.").format(znak, zdanie, o.srodek.zysk)
    if drukowane:
        tresc += T(" Do wydruku {0} części, zobacz Rysunki → Drukuj i kup.").format(drukowane)
    if any(u.startswith(UWAGI_RF) for u in zlozenie.uwagi) and poziom == "ok":
        poziom = "uwaga"
    return " ".join([tresc, *zlozenie.uwagi]), poziom


def pokaz(grupa=None):
    return pokaz_panel(Studio, grupa)
