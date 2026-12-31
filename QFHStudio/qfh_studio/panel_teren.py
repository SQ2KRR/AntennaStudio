"""Wzorce, projekt JSON, wymiary z suwmiarki, połączenie szkieletu z talerzem i faktury w panelu QFH.

Zasada tej części panelu: geometrii drutu nic nie zmienia po cichu. Wymiary z suwmiarki nie przechodzą przez strojenie,
a przełączenie trybu przywraca ustawienia sprzed niego.
"""
from dataclasses import replace
from pathlib import Path

import FreeCAD as App

from qfh_studio.jezyk import T, jezyk

from . import mechanika as m, obiekty, obliczenia as obl, profile, projekt_json as plik, teren
from .raport import po_polsku
from .widzety import Lista, PoleLiczby, QtWidgets as Q, Sekcja, dostepna, etykieta, guzik

WZORCE = Path(__file__).parent / "wzorce"
# (plik, opis, stan). Stan mówi, ile wiadomo o wzorcu, żeby punkt startowy nie udawał gotowej anteny.
SPRAWDZONA, DO_STROJENIA = "sprawdzona", "do_strojenia"
LISTA_WZORCOW = (
    [(f"RTK_{k}", T("RTK {0}% · szkielet wkręcany M20").format(k), SPRAWDZONA) for k in (95, 100, 105)]
    + [(f"Teren_{k}", T("RTK {0}% · nakrętka od spodu, komora szczelna").format(k), SPRAWDZONA) for k in (95, 100, 105)]
    + [("L1", T("QFH L1 · punkt startowy do strojenia"), DO_STROJENIA), ("L5", T("QFH L5 · punkt startowy do strojenia"), DO_STROJENIA),
       ("Helisa", T("Helisa 2,4 GHz · punkt startowy do strojenia"), DO_STROJENIA),
       ("Pogodowa", T("QFH 137 MHz · punkt startowy do strojenia"), DO_STROJENIA)])
OPISY_STANU = {SPRAWDZONA: T("Geometria sprawdzona w CAD: wymiary, kolizje i siatki. Nie była mierzona na antenie."),
               DO_STROJENIA: T("Punkt startowy. Program dobierze wymiary w symulacji; to nie jest sprawdzona antena.")}
KONSTRUKCJE = ((teren.WSUWANA, T("Wsuwana, dwa wkręty z boku")), (teren.GWINT, T("Wkręcana w talerz")),
               (teren.NAKRETKA, T("Nakrętka od spodu, kabel się nie skręca")), (teren.JEDNA, T("Szkielet i talerz w jednej bryle")))
ZASTAP, NOWY_DOKUMENT = "zastap", "nowy"


class PoleWymiaru(PoleLiczby):
    """Pamięta sześć miejsc po przecinku, a pokazuje tyle, ile trzeba. Wymiar wczytany z pliku wraca z panelu bez zaokrąglenia."""

    def __init__(self, podpowiedz):
        super().__init__()
        self.setDecimals(6)
        self.setRange(0.1, 5000)
        self.setSuffix(" mm")
        self.setKeyboardTracking(False)
        self.setToolTip(podpowiedz)

    def textFromValue(self, wartosc):
        tekst = f"{wartosc:.6f}".rstrip("0")
        calosc, _, ulamek = tekst.partition(".")
        return calosc + ("." if jezyk() == "en" else ",") + ulamek.ljust(2, "0")


class Wymiary(Q.QWidget):
    """Sekcje dopisane do panelu QFH. Stan trzymają kontrolki, a `mechanika()` i `odczytaj()` składają z nich dane projektu."""

    def __init__(self, panel):
        super().__init__()
        self.panel = panel
        self.pytaj = True               # próby bez ekranu wyłączają pytania i podają decyzję w `decyzja`
        self.decyzja = NOWY_DOKUMENT
        self._ustawiam = False
        self._przed_wzorcem = None      # mechanika sprzed wczytania wzorca; wraca po wyborze gotowego zestawu
        self._wpisane = False           # pola wymiarów mają liczby użytkownika albo projektu i nie wolno ich zastąpić
        uklad = Q.QVBoxLayout(self)
        uklad.setContentsMargins(0, 0, 0, 0)
        uklad.setSpacing(6)
        for sekcja in (self._sekcja_projektu(), self._sekcja_suwmiarki(), self._sekcja_polaczenia(), self._sekcja_profilu()):
            uklad.addWidget(sekcja)
        self.dodatkowe = [self.luz, self.podzialka, self.wypuklosc, self.rodzaj_klosza, self.rodzaj_bazy]
        self.pokaz_zalezne()

    # --- Budowa kontrolek ---

    def _przycisk(self, nazwa, akcja, podpowiedz):
        przycisk = guzik(nazwa, lambda: self.proba(akcja))
        przycisk.setToolTip(podpowiedz)
        return przycisk

    @staticmethod
    def _rzad(*kontrolki):
        rzad = Q.QWidget()
        uklad = Q.QHBoxLayout(rzad)
        uklad.setContentsMargins(0, 0, 0, 0)
        uklad.setSpacing(4)
        for kontrolka in kontrolki:
            uklad.addWidget(kontrolka, 1)
        return rzad

    def _sekcja_projektu(self):
        sekcja = Sekcja(T("Wzorzec i projekt JSON"), True)
        self.wzor = Lista([(nazwa, opis) for nazwa, opis, _ in LISTA_WZORCOW])
        self.wzor.ustaw("RTK_100")
        self.wzor.setToolTip(T("Gotowe ustawienia całego projektu. Wzorce RTK mają wymiary czarnej anteny z pomiaru; pozostałe to punkty startowe."))
        self.stan_wzorca = etykieta("", "opis")
        self.wzor.currentIndexChanged.connect(lambda _: self._opisz_wzorzec())
        self._opisz_wzorzec()
        sekcja.dodaj(
            self.wzor, self.stan_wzorca,
            self._przycisk(T("Użyj wzorca"), self.wczytaj_wzor, T("Ustawia cały panel według wzorca. Model powstanie dopiero po kliknięciu „Zbuduj antenę”.")),
            self._rzad(self._przycisk(T("Wczytaj projekt JSON…"), self.otworz, T("Wczytuje pełny projekt anteny zapisany tym przyciskiem obok. To nie jest definicja złącza z sekcji Mocowanie.")),
                       self._przycisk(T("Zapisz projekt JSON…"), self.zapisz, T("Zapisuje wszystkie ustawienia panelu, razem z wymiarami po strojeniu. Bez brył i wyników symulacji."))),
            self._rzad(self._przycisk(T("Edytuj albo wklej JSON…"), self.edytuj, T("Pokazuje projekt jako tekst. Możesz go poprawić albo wkleić cudzy; po błędzie tekst zostaje do poprawy.")),
                       self._przycisk(T("Zapisz serię…"), self.seria, T("Kilka projektów różniących się skalą osi drutu, na przykład 95, 100 i 105%. Drut, gwinty i złącza zostają bez zmian."))))
        return sekcja

    def _sekcja_suwmiarki(self):
        sekcja = Sekcja(T("Wymiary z suwmiarki"), True)
        self.recznie = Q.QCheckBox(T("Buduj według wymiarów z suwmiarki, bez strojenia"))
        self.recznie.setToolTip(T("Antena dostaje dokładnie wpisane wymiary. Program ich nie stroi ani nie poprawia; symulacja tylko je ocenia."))
        self.zewn = Q.QCheckBox(T("Wysokości mierzone po zewnętrznej stronie drutu"))
        self.zewn.setToolTip(T("Zmienia tylko sposób pokazywania wysokości: po zewnętrznej stronie są większe o jedną średnicę drutu. Model zostaje ten sam."))
        opisy = ((T("Średnica po zewnętrznej stronie drutu"), 50.0, T("Mierzona suwmiarką w poprzek anteny, razem z drutem.")),
                 (T("Wysokość dużej ramki"), 72.0, T("Od dolnego do górnego poziomego ramienia wyższej pętli.")),
                 (T("Wysokość małej ramki"), 52.0, T("Od dolnego do górnego poziomego ramienia niższej pętli.")))
        self.pomiary = Q.QWidget()
        pola = Q.QFormLayout(self.pomiary)
        pola.setContentsMargins(0, 0, 0, 0)
        pola.addRow(self.zewn)
        self.liczby = []
        for nazwa, wartosc, podpowiedz in opisy:
            pole = PoleWymiaru(podpowiedz)
            pole.setValue(wartosc)
            pola.addRow(nazwa, pole)
            self.liczby.append(pole)
        self.w_osi = etykieta("", "opis")
        pola.addRow(self.w_osi)
        self.recznie.toggled.connect(self._przelacz_suwmiarke)
        self.zewn.toggled.connect(self._zmien_odniesienie)
        for pole in self.liczby:
            pole.valueChanged.connect(lambda _: self._po_wpisaniu())
        sekcja.dodaj(self.recznie, self.pomiary)
        return sekcja

    def _sekcja_polaczenia(self):
        sekcja = Sekcja(T("Połączenie szkieletu z talerzem"), True)
        self.konstrukcja = Lista(KONSTRUKCJE)
        self.konstrukcja.setToolTip(T("Wsuwana: stopka w gnieździe i dwa wkręty M3. Wkręcana: gwint w talerzu, kabel podłączasz po dokręceniu. "
                                      "Nakrętka: trzpień przechodzi przez talerz, szkielet i kabel stoją w miejscu. Jedna bryła: bez połączenia, osłona i komora nadal zdejmowane."))
        self.gwint = Lista([(d, po_polsku(f"M{d} × {s:g}")) for d, s in teren.ROZMIARY.items()])
        self.gwint.ustaw(20)
        self.dobor = self._przycisk(T("Dobierz gwint"), self.dobierz, T("Wybiera z tabeli gwint pasujący do rury szkieletu i kabla. Dla anten RTK pierwszy sprawdzany jest M20."))
        self.luz = PoleLiczby()
        self.luz.setRange(teren.LUZ_MIN, teren.LUZ_MAX)
        self.luz.setSingleStep(0.05)
        self.luz.setValue(0.15)
        self.luz.setSuffix(" mm")
        self.luz.setToolTip(T("Luz gwintu trzpienia na średnicy. Zacznij od 0,15 mm i sprawdź go na próbce; ciasny gwint zwiększ o 0,05 mm."))
        self.opis_luzu = etykieta(T("Luz gwintu trzpienia"), "opis")
        self.szczelna = Q.QCheckBox(T("Komora terenowa: SMA z boku, uszczelka TPU"))
        # To samo ustawienie co „Próbka do sprawdzenia pasowania” w sekcji Mocowanie; tutaj jest pod ręką przy wyborze gwintu.
        self.probki = Q.QCheckBox(T("Próbki pasowania do wydrukowania przed całością"))
        self.probki.setToolTip(T("Krótki trzpień i pierścień z tym samym gwintem i luzem co szkielet: kwadrans druku zamiast całej anteny. "
                                 "To samo pole co „Próbka do sprawdzenia pasowania” w sekcji Mocowanie."))
        wspolne = self.panel.mechanika.probka
        self.probki.toggled.connect(wspolne.setChecked)
        wspolne.toggled.connect(self.probki.setChecked)
        self.opis_polaczenia = etykieta("", "opis")
        self.konstrukcja.currentIndexChanged.connect(lambda _: self.pokaz_zalezne())
        self.gwint.currentIndexChanged.connect(lambda _: self.pokaz_zalezne())
        self.szczelna.toggled.connect(lambda _: self.pokaz_zalezne())
        sekcja.dodaj(self.konstrukcja, self._rzad(self.gwint, self.dobor), self.opis_luzu, self.luz, self.probki, self.szczelna, self.opis_polaczenia)
        return sekcja

    def _sekcja_profilu(self):
        sekcja = Sekcja(T("Profil konstrukcji i faktury"))
        self.profil = Lista(list(enumerate(profile.NAZWY)))
        self.profil.setToolTip(T("Ustawia naraz ścianki, podstawę, śruby i żebra osłony. To grubości części, a nie klasa wytrzymałości: nikt ich nie obciążał."))
        self.profil.activated.connect(lambda _: self.panel.mechanika.wzmocnij(self.profil.wartosc()))
        self.panel.mechanika.wzmocniono.connect(self.wzmocnij)
        self.opis_profilu = etykieta("", "opis")
        self.przywroc = self._przycisk(T("Przywróć wymiary profilu"), self.przywroc_profil, T("Cofa ręczne zmiany grubości i ustawia je znowu według wybranego profilu."))
        self.klosz = Q.QCheckBox(T("Faktura na osłonie"))
        self.baza = Q.QCheckBox(T("Faktura na podstawie albo komorze"))
        rodzaje = [(0, T("Molet prosty")), (1, T("Molet diamentowy"))]
        self.rodzaj_klosza, self.rodzaj_bazy = Lista(rodzaje), Lista(rodzaje)
        for pole, opis in ((self.klosz, T("Pas radełkowania u dołu osłony: pewniejszy chwyt przy zdejmowaniu. Gwinty, przylgnie i uszczelki zostają gładkie.")),
                           (self.baza, T("Pas radełkowania na komorze, a bez komory na brzegu talerza.")),
                           (self.rodzaj_klosza, T("Prosty to pionowe ząbki. Diamentowy to siatka ostrosłupów; drukuje się dłużej.")),
                           (self.rodzaj_bazy, T("Prosty to pionowe ząbki. Diamentowy to siatka ostrosłupów; drukuje się dłużej."))):
            pole.setToolTip(opis)
        self.podzialka, self.wypuklosc = PoleLiczby(), PoleLiczby()
        self.opis_podzialki, self.opis_wypuklosci = etykieta(T("Podziałka moletu diamentowego"), "opis"), etykieta(T("Wypukłość faktury"), "opis")
        for pole, od, do, wartosc, opis in ((self.podzialka, 3, 12, 6, T("Odstęp między ostrosłupami moletu diamentowego, 3-12 mm.")),
                                            (self.wypuklosc, 0.3, 1.2, 0.65, T("O tyle faktura wystaje ponad gładką ściankę, 0,3-1,2 mm. Ścianka pod nią zostaje pełna."))):
            pole.setRange(od, do)
            pole.setValue(wartosc)
            pole.setSingleStep(0.1)
            pole.setSuffix(" mm")
            pole.setToolTip(opis)
        for pole in (self.klosz, self.baza):
            pole.toggled.connect(lambda _: self.pokaz_zalezne())
        sekcja.dodaj(self.profil, self.opis_profilu, self.przywroc, self._rzad(self.klosz, self.rodzaj_klosza), self._rzad(self.baza, self.rodzaj_bazy),
                     self.opis_podzialki, self.podzialka, self.opis_wypuklosci, self.wypuklosc)
        return sekcja

    # --- Zależności ---

    def _opisz_wzorzec(self):
        stan = next(s for nazwa, _, s in LISTA_WZORCOW if nazwa == self.wzor.wartosc())
        self.stan_wzorca.setText(OPISY_STANU[stan])

    def pokaz_zalezne(self):
        """Wyszarzone pole mówi w podpowiedzi, dlaczego jest wyłączone i co je odblokuje."""
        self._tylko_dla_jednej_qfh()
        rodzaj = self.konstrukcja.wartosc()
        z_gwintem = rodzaj in (teren.GWINT, teren.NAKRETKA)
        for pole in (self.gwint, self.dobor, self.luz):
            pole.setEnabled(z_gwintem)
        bez_gwintu = T("Ta konstrukcja nie ma gwintu. Wybierz „Wkręcana w talerz” albo „Nakrętka od spodu”, żeby ustawić rozmiar.")
        dostepna(self.probki, z_gwintem, bez_gwintu)
        self.gwint.setToolTip(T("Gwint trzpienia szkieletu. Dolne przyłącze do masztu ustawiasz osobno, w sekcji Mocowanie.") if z_gwintem else bez_gwintu)
        if rodzaj == teren.NAKRETKA:
            self.szczelna.setChecked(True)
        self.szczelna.setEnabled(rodzaj != teren.NAKRETKA)
        self.szczelna.setToolTip(
            T("Nakrętka chowa się w komorze terenowej, więc komora jest włączona. Wybierz inną konstrukcję, żeby ją wyłączyć.") if rodzaj == teren.NAKRETKA
            else T("Komora pod talerzem z gniazdem SMA w bocznej ściance. Dno jest zamknięte, a styk z talerzem uszczelnia pierścień TPU."))
        self.opis_polaczenia.setText(self._opis_polaczenia(rodzaj))
        for pole, wlaczone in ((self.rodzaj_klosza, self.klosz.isChecked()), (self.rodzaj_bazy, self.baza.isChecked())):
            pole.setEnabled(wlaczone)
        diament = self.klosz.isChecked() and self.rodzaj_klosza.wartosc() or self.baza.isChecked() and self.rodzaj_bazy.wartosc()
        self.podzialka.setEnabled(bool(diament))
        self.podzialka.setToolTip(T("Odstęp między ostrosłupami moletu diamentowego, 3-12 mm.") if diament
                                  else T("Podziałka dotyczy moletu diamentowego. Włącz fakturę i wybierz „Molet diamentowy”."))
        self.wypuklosc.setEnabled(self.klosz.isChecked() or self.baza.isChecked() or self.profil.wartosc() > 0)
        self.opisz_profil()
        self._opisz_osie()
        zaawansowane = self.panel.zaawansowane.isChecked() if hasattr(self.panel, "zaawansowane") else True
        for pole in (*self.dodatkowe, self.opis_luzu, self.opis_podzialki, self.opis_wypuklosci):
            pole.setVisible(zaawansowane)

    def _tylko_dla_jednej_qfh(self):
        """Helisa, spirala i dwie anteny nie mają trzech wymiarów z suwmiarki. Tryb wyłącza się wtedy jawnie, z komunikatem."""
        panel = self.panel
        jedna_qfh = panel.topologia.wartosc() == obl.KLASYCZNA and panel.tryb.wartosc() == 0
        if not jedna_qfh and self.recznie.isChecked() and not self._ustawiam:
            self._ustawiam = True
            try:
                self.recznie.setChecked(False)
                self.pomiary.setVisible(False)
            finally:
                self._ustawiam = False
            panel._komunikat(T("▲ Wymiary z suwmiarki są wyłączone, bo działają tylko dla jednej klasycznej QFH. Tę antenę zaprojektuje program."), "uwaga")
        dostepna(self.recznie, jedna_qfh, T("Wymiary z suwmiarki działają dla jednej klasycznej QFH. Wybierz QFH klasyczną i jedną antenę, żeby je włączyć."))

    def _opis_polaczenia(self, rodzaj):
        d = self.gwint.wartosc()
        if rodzaj == teren.WSUWANA:
            return T("Stopka szkieletu wchodzi 8 mm w gniazdo talerza i trzymają ją dwa wkręty M3.")
        if rodzaj == teren.JEDNA:
            return T("Szkielet drukuje się razem z talerzem. Nie ma czego skręcać, ale po uszkodzeniu wymieniasz całość.")
        wewn, sznur = teren.oring(d)
        dlugosc = T("20 mm trzpienia, nakrętka 7,5 mm") if rodzaj == teren.NAKRETKA and d == 20 else T("{0:g} zwojów zazębienia").format(teren.ZWOJE_NAKRETKI if rodzaj == teren.NAKRETKA else teren.ZWOJE)
        return po_polsku(T("M{0} × {1:g}: kołnierz Ø {2:g} mm, kanał kabla Ø {3:g} mm, {4}. Pod kołnierz kup O-ring {5:g} × {6:g} mm.").format(
            d, teren.ROZMIARY[d], 2 * teren.promien_kolnierza(d), 2 * teren.kanal(d), dlugosc, wewn, sznur))

    def _pola_profilu(self):
        """(opis, kontrolka, nazwa w tabeli profili) tych wymiarów, które w bieżącej konfiguracji coś znaczą."""
        panel, mechanika = self.panel, self.panel.mechanika
        pola = [(T("ścianka szkieletu"), panel.scianka, "scianka")]
        if panel.szkielet.wartosc() in (obl.SKRZYDLA, obl.WSPORNIKI):
            pola.append((T("ścianka rury"), panel.rura_scianka, "rura_scianka"))
        if mechanika.wyposazenie["oslona"].isChecked():
            pola.append((T("ścianka osłony"), mechanika.pola_wyposazenia["oslona_scianka"], "oslona_scianka"))
        if mechanika.mocowanie.wartosc() in (m.DWIE_SRUBY, m.CZTERY_SRUBY, m.OBEJMA):
            pola += [(T("płyta podstawy"), mechanika.pola_mocowania["grubosc"], "grubosc"), (T("śruby"), mechanika.sruba, "sruba")]
        return pola

    @staticmethod
    def _wymiar(nazwa, wartosc):
        if nazwa == "sruba":
            return f"M{wartosc:g}"
        if nazwa == "rura_scianka" and not wartosc:
            return T("do 2 mm, dobiera program")
        return f"{wartosc:g} mm".replace(".", "." if jezyk() == "en" else ",")

    def przywroc_profil(self):
        """Ustawia według profilu tylko te wymiary, które opis wymienia jako zmienione. Reszty projektu nie dotyka."""
        stopien = self.profil.wartosc()
        for _, pole, nazwa in self._pola_profilu():
            pole.ustaw(profile.QFH[nazwa][stopien])
        self.opisz_profil()

    def opisz_profil(self):
        """Lista wymiarów, które ustawia profil, i tych, które użytkownik potem zmienił ręcznie."""
        stopien = self.profil.wartosc()
        ustawia, zmienione = [], []
        for opis, pole, nazwa in self._pola_profilu():
            wzor, jest = profile.QFH[nazwa][stopien], pole.wartosc()
            ustawia.append(f"{opis} {self._wymiar(nazwa, wzor)}")
            if abs(jest - wzor) > 1e-6:
                zmienione.append(f"{opis} {self._wymiar(nazwa, jest)}")
        tekst = T("Profil ustawia: {0}.").format(", ".join(ustawia))
        if stopien:
            tekst += " " + T("Włącza też faktury chwytu, {0} żeber na osłonie i rowek uszczelki osłony.").format((0, 4, 8)[stopien])
        if zmienione:
            tekst += " " + T("Zmienione ręcznie: {0}.").format(", ".join(zmienione))
        self.opis_profilu.setText(tekst)
        self.przywroc.setEnabled(bool(zmienione))
        self.przywroc.setToolTip(T("Cofa ręczne zmiany grubości i ustawia je znowu według wybranego profilu.") if zmienione
                                 else T("Wszystkie grubości są takie, jak ustawił profil. Przycisk włączy się, gdy zmienisz którąś ręcznie."))

    def _po_wpisaniu(self):
        if not self._ustawiam:
            self._wpisane = True
        self._opisz_osie()

    def _opisz_osie(self):
        """Te same wymiary w drugim odniesieniu, żeby było widać, co dokładnie trafi do modelu."""
        if not self.recznie.isChecked():
            self.w_osi.setText("")
            return
        drut = self.panel.drut.wartosc()
        d, h, l = (pole.value() for pole in self.liczby)
        if self.zewn.isChecked():
            h, l = h - drut, l - drut
        liczby = [f"{x:.3f}".replace(".", "." if jezyk() == "en" else ",") for x in (drut, d - drut, h, l, d, h + drut, l + drut)]
        self.w_osi.setText(T("W osi drutu Ø {0} mm: średnica {1}, ramki {2} i {3} mm. Po zewnętrznej stronie: {4}, {5} i {6} mm.").format(*liczby))

    def _przelacz_suwmiarke(self, tak):
        """Tryb niczego nie przestawia w pozostałych sekcjach: dobór i kalkulator są tylko wyszarzone, więc po wyłączeniu wracają same."""
        self.pomiary.setVisible(tak)
        if self._ustawiam:
            return
        if tak and self._wpisane:
            self.panel._komunikat(T("● Wróciły wymiary wpisane poprzednio. Model powstanie dokładnie z nich, bez strojenia."), "ok")
        elif tak:
            self._wymiary_biezacej_anteny()
            self.panel._komunikat(T("● Pola mają wymiary anteny z panelu. Od teraz model powstaje dokładnie z nich, bez strojenia."), "ok")
        else:
            self.panel._komunikat(T("▲ Wymiary z suwmiarki są wyłączone. Antenę znowu projektuje program, więc drut może mieć inne wymiary niż wpisane."), "uwaga")
        self.panel.pokaz_zalezne()

    def _wymiary_biezacej_anteny(self):
        """Tryb zaczyna od wymiarów anteny, którą widać w panelu, więc samo włączenie go niczego nie zmienia."""
        try:
            p = self.panel.parametry_do_zapisu(bez_suwmiarki=True)
            if p.topologia != obl.KLASYCZNA or len(p.pasma) != 1:
                return
            self._ustawiam = True
            for pole, wartosc in zip(self.liczby, plik.pomiar(obl.normalizuj(p)[0], self.zewn.isChecked())):
                pole.setValue(wartosc)
        except ValueError:
            pass    # zostają ostatnio wpisane liczby; błąd pokaże „Zbuduj antenę”
        finally:
            self._ustawiam = False

    def _zmien_odniesienie(self, zewn):
        if self._ustawiam or not self.recznie.isChecked():
            return
        for pole in self.liczby[1:]:
            pole.setValue(pole.value() + (1 if zewn else -1) * self.panel.drut.wartosc())
        self._opisz_osie()

    def wzmocnij(self, stopien):
        self.profil.ustaw(stopien)
        self.klosz.setChecked(stopien > 0)
        self.baza.setChecked(stopien > 0)
        if stopien:
            self.panel.mechanika.wyposazenie["uszczelka"].setChecked(True)
        self.pokaz_zalezne()

    # --- Dane ---

    def ustaw(self, p, a):
        self._ustawiam = True
        try:
            self.recznie.setChecked(a.suwmiarka)
            self.pomiary.setVisible(a.suwmiarka)
            self.zewn.setChecked(a.po_zewnatrz)
            self._wpisane = a.suwmiarka     # bez suwmiarki w polach zostały liczby poprzedniego projektu
            if a.suwmiarka:
                for pole, wartosc in zip(self.liczby, plik.pomiar(p, a.po_zewnatrz)):
                    pole.setValue(wartosc)
            self.konstrukcja.ustaw(teren.konstrukcja(a))
            if a.stopka_m:
                self.gwint.ustaw(a.stopka_m)
            self.szczelna.setChecked(a.uszczelniona_komora)
            self.rodzaj_klosza.ustaw(int(a.romby_klosza))
            self.rodzaj_bazy.ustaw(int(a.romby_bazy))
            self.podzialka.setValue(a.podzialka)
            self.wypuklosc.setValue(a.wypuklosc)
            self.luz.setValue(a.luz_stopki)
            self.profil.ustaw(a.teren)
            self.klosz.setChecked(a.molet_klosza)
            self.baza.setChecked(a.molet_podstawy)
        finally:
            self._ustawiam = False
        self.pokaz_zalezne()

    def mechanika(self, a):
        """Mechanika z pozostałych sekcji uzupełniona o pola tej części panelu."""
        return replace(a, luz_stopki=self.luz.value(), uszczelniona_komora=self.szczelna.isChecked(),
                       romby_klosza=bool(self.rodzaj_klosza.wartosc()), romby_bazy=bool(self.rodzaj_bazy.wartosc()),
                       podzialka=self.podzialka.value(), wypuklosc=self.wypuklosc.value(), teren=self.profil.wartosc(),
                       molet_klosza=self.klosz.isChecked(), molet_podstawy=self.baza.isChecked(), suwmiarka=self.recznie.isChecked(),
                       po_zewnatrz=self.zewn.isChecked(), **teren.pola_konstrukcji(self.konstrukcja.wartosc(), self.gwint.wartosc()))

    def odczytaj(self, p):
        if not self.recznie.isChecked():
            return p
        return plik.odwroc(p, [pole.value() for pole in self.liczby], self.zewn.isChecked())

    def zeruj(self):
        """Gotowy zestaw z listy zaczyna nowy projekt: bez wymiarów z suwmiarki i z mechaniką sprzed wzorca."""
        self._ustawiam = True
        try:
            self.recznie.setChecked(False)
            self.pomiary.setVisible(False)
        finally:
            self._ustawiam = False
        self._wpisane = False
        if self._przed_wzorcem is not None:
            wczesniejsza, self._przed_wzorcem = self._przed_wzorcem, None
            self.panel.mechanika.ustaw(wczesniejsza)
            self.ustaw(obl.Parametry((obl.Pasmo(1500.0),)), wczesniejsza)
        else:
            self.konstrukcja.ustaw(teren.WSUWANA)
            self.szczelna.setChecked(False)
        self.pokaz_zalezne()

    # --- Akcje ---

    def proba(self, akcja):
        try:
            akcja()
        except Exception as blad:
            self.panel._komunikat(T("■ {0}").format(blad), "blad")
            if self.pytaj:
                Q.QMessageBox.warning(self, T("Projekt anteny"), po_polsku(str(blad)))

    def dobierz(self):
        p, a = self.panel.odczytaj(), self.panel.odczytaj_mechanike()
        r = m.obrys_anteny(obl.normalizuj(p)[0]).przylacze
        powody = []
        # M20 to standard anten RTK, więc przy pasującej rurze sprawdzamy go pierwszy.
        for d in sorted(teren.ROZMIARY, key=lambda d: (0 if d == 20 and 9 <= r <= 12 else 1, abs(d - 2 * r))):
            try:
                obiekty.przygotuj(p, replace(a, stopka_m=d))
            except ValueError as blad:
                powody.append(f"M{d}: {blad}")
                continue
            stary = self.gwint.wartosc()
            self.gwint.ustaw(d)
            self.panel._komunikat(T("● Gwint trzpienia: M{0}.").format(d) if d == stary else T("● Gwint trzpienia zmieniony z M{0} na M{1}.").format(stary, d), "ok")
            return
        raise ValueError(T("Żaden gwint z tabeli nie pasuje. ") + " ".join(powody[:3]))

    def tekst(self):
        p, a = self.panel.parametry_do_zapisu(), self.panel.odczytaj_mechanike()
        obiekty.przygotuj(p, a)
        return plik.zapisz(p, a, self.panel.odczytaj_swobode())

    def edytuj(self):
        okno = Q.QDialog(self)
        okno.setWindowTitle(T("Projekt anteny jako JSON"))
        okno.resize(680, 640)
        uklad = Q.QVBoxLayout(okno)
        pole = Q.QPlainTextEdit(okno)
        pole.setToolTip(T("Pełny projekt anteny. Opis pól jest w pliku docs/FORMAT_JSON.md."))
        wynik = etykieta(T("Popraw tekst albo wklej inny projekt, a potem kliknij „Sprawdź”."), "opis")
        try:
            pole.setPlainText(self.tekst())
        except ValueError as blad:
            wynik.setText(T("Bieżących ustawień nie da się zapisać: {0}").format(blad))
        uklad.addWidget(pole)
        uklad.addWidget(wynik)

        def sprawdz():
            try:
                dane = plik.wczytaj(pole.toPlainText())
                obiekty.przygotuj(*dane[:2])
            except ValueError as blad:
                wynik.setText(po_polsku(T("■ {0}").format(blad)))
                return None
            wynik.setText(T("● Projekt jest poprawny."))
            return dane

        def przyjmij():
            dane = sprawdz()
            if dane and self.zastosuj(dane, "JSON"):
                okno.accept()
        sprawdzenie = guzik(T("Sprawdź"), sprawdz)
        sprawdzenie.setToolTip(T("Sprawdza tekst i mówi, które pole poprawić. Niczego nie zmienia w panelu."))
        przyjecie = guzik(T("Wczytaj do panelu"), lambda: self.proba(przyjmij))
        przyjecie.setToolTip(T("Sprawdza tekst i ustawia według niego cały panel. Model powstanie po kliknięciu „Zbuduj antenę”."))
        uklad.addWidget(self._rzad(sprawdzenie, przyjecie))
        okno.exec()

    def seria(self):
        p, a, s = plik.wczytaj(self.tekst())
        if not a.suwmiarka:
            raise ValueError(T("Seria skaluje wymiary z suwmiarki. Włącz „Buduj według wymiarów z suwmiarki”: pola wypełnią się wymiarami bieżącej anteny."))
        procenty = self._zakres_serii()
        if not procenty:
            return
        folder = Q.QFileDialog.getExistingDirectory(self, T("Katalog, w którym powstanie podkatalog serii"))
        if folder:
            self.zapisz_serie(p, a, s, procenty, folder)

    def _zakres_serii(self):
        """Pyta o zakres i krok. Zwraca listę procentów albo pustą po anulowaniu."""
        okno = Q.QDialog(self)
        okno.setWindowTitle(T("Seria anten"))
        uklad = Q.QFormLayout(okno)
        pola = []
        for nazwa, od, do, wartosc, opis in ((T("Od"), 50, 150, 95, T("Najmniejsza skala osi drutu w procentach.")),
                                             (T("Do"), 50, 150, 105, T("Największa skala osi drutu w procentach.")),
                                             (T("Krok"), 0.5, 25, 5, T("Odstęp między kolejnymi antenami serii. Seria ma najwyżej 21 anten."))):
            pole = PoleLiczby()
            pole.setRange(od, do)
            pole.setDecimals(1)
            pole.setValue(wartosc)
            pole.setSuffix(" %")
            pole.setToolTip(opis)
            uklad.addRow(nazwa, pole)
            pola.append(pole)
        uklad.addRow(etykieta(T("Skalowane są osie drutu. Drut, gwinty, gniazdo i mocowanie zostają takie same w każdej antenie."), "opis"))
        zgoda = guzik(T("Wybierz katalog…"), okno.accept)
        zgoda.setToolTip(T("Zapisuje projekty JSON do nowego podkatalogu. Istniejących plików nie nadpisuje."))
        uklad.addRow(zgoda)
        if not okno.exec():
            return []
        return plik.procenty_serii(*(pole.value() for pole in pola))

    def zapisz_serie(self, p, a, s, procenty, folder):
        """Każda seria trafia do własnego podkatalogu, więc poprzedniej nie nadpisze."""
        zestaw = {}
        for k in procenty:
            q = plik.skalowane(p, k)
            obiekty.przygotuj(q, a)
            zestaw[f"QFH_{k:g}.json"] = plik.zapisz(q, a, s)
        cel = plik.wolny_katalog(Path(folder), "Seria_QFH")
        cel.mkdir(parents=True)
        for nazwa, tekst in zestaw.items():
            plik.zapisz_plik(cel / nazwa, tekst)
        self.panel._komunikat(T("● Zapisano {0} projektów w {1}").format(len(zestaw), cel), "ok")
        return cel

    def wczytaj_wzor(self):
        self.wczytaj(WZORCE / f"{self.wzor.wartosc()}.json")

    def wczytaj(self, sciezka):
        dane = plik.wczytaj(Path(sciezka).read_text(encoding="utf-8-sig"))
        self.zastosuj(dane, Path(sciezka).name)

    def _dokad(self):
        """Panel pokazuje już zbudowaną antenę: użytkownik decyduje, czy ją zastąpić. Zwraca decyzję albo None."""
        if not self.panel._projekt_istnieje():
            return NOWY_DOKUMENT
        if not self.pytaj:
            return self.decyzja
        okno = Q.QMessageBox(self)
        okno.setWindowTitle(T("Projekt anteny"))
        okno.setText(T("W panelu jest już zbudowana antena. Co zrobić z nowymi ustawieniami?"))
        zastap = okno.addButton(T("Zastąp tę antenę"), Q.QMessageBox.DestructiveRole)
        nowy = okno.addButton(T("Nowy dokument"), Q.QMessageBox.AcceptRole)
        okno.addButton(T("Anuluj"), Q.QMessageBox.RejectRole)
        okno.exec()
        return ZASTAP if okno.clickedButton() is zastap else NOWY_DOKUMENT if okno.clickedButton() is nowy else None

    def zastosuj(self, dane, nazwa):
        """Ustawia panel według projektu. Zwraca fałsz, gdy użytkownik zrezygnował."""
        p, a, s = dane
        obiekty.przygotuj(p, a)
        decyzja = self._dokad()
        if decyzja is None:
            return False
        if self._przed_wzorcem is None:
            self._przed_wzorcem = self.panel.odczytaj_mechanike()
        projekt = self.panel.projekt if decyzja == ZASTAP else None
        if decyzja == NOWY_DOKUMENT and self.panel._projekt_istnieje():
            App.newDocument("Antena_QFH")
        self.panel._nowy()
        self.panel.projekt = projekt
        self.panel.ustaw(p, a, s)
        self.panel.przyjmij_wymiary(p)
        self.panel._komunikat(T("● Wczytano {0}. Kliknij „Zbuduj antenę”.").format(nazwa), "ok")
        return True

    def otworz(self):
        nazwa = Q.QFileDialog.getOpenFileName(self, T("Projekt anteny"), "", T("Projekt anteny JSON (*.json)"))[0]
        if nazwa:
            self.wczytaj(Path(nazwa))

    def zapisz(self):
        tekst = self.tekst()
        nazwa = Q.QFileDialog.getSaveFileName(self, T("Projekt anteny"), "Antena.json", T("Projekt anteny JSON (*.json)"))[0]
        if nazwa:
            plik.zapisz_plik(nazwa, tekst)
            self.panel._komunikat(T("● Zapisano projekt: {0}").format(Path(nazwa).name), "ok")
