"""Panel anten Wi-Fi 2,4 GHz."""

from dataclasses import replace

from . import mechanika as mech, obiekty, obiekty_wifi, pliki, raport_wifi, rejestr, wifi
from .montaz import definicja
from .panel_bazowy import PanelBazowy, pokaz_panel
from .panel_mechaniki import PolaMechaniki
from .widzety import Lista, QtWidgets, Sekcja, Suwak, Wybor, etykieta, guzik
from .wykresy import Wykres

CALE_PASMO = "cale"
DRUTY = ((0.798, "0,5 mm²"), (1.128, "1 mm²"), (1.384, "1,5 mm²"), (1.784, "2,5 mm²"))
OPISY = {
    wifi.MONOPOL: "Dookólny, najprostszy. Promiennik i cztery przeciwwagi na gnieździe SMA.",
    wifi.DIPOL: "Dookólny, cienki. Promiennik z żyły kabla i mosiężna rurka zamiast dolnego ramienia.",
    wifi.BIQUAD: "Kierunkowy. Pętla z jednego drutu nad blachą; mocno skupia wiązkę.",
    wifi.KOLINEARNA: "Dookólna o większym zysku. Trudniejsza: pętla fazująca wymaga dokładności do pół milimetra."}


class StronaWynikow(QtWidgets.QWidget):
    def __init__(self, zapisz_raport, eksportuj_step):
        super().__init__()
        self.swr = Wykres("SWR", "MHz")
        self.impedancja = Wykres("Impedancja [Ω]", "MHz")
        self.zysk = Wykres("Zysk realizowany [dBi]", "MHz")
        self.elewacja = Wykres("Zysk a elewacja [dBi]", "°")
        self.opis = etykieta("Zbuduj antenę, żeby zobaczyć wyniki.", "opis")
        uklad = QtWidgets.QVBoxLayout(self)
        for k in (self.swr, self.impedancja, self.zysk, self.elewacja, self.opis,
                  guzik("Zapisz raport, rysunki i instrukcję PDF…", zapisz_raport), guzik("Eksport STEP…", eksportuj_step)):
            uklad.addWidget(k)
        uklad.addStretch(1)

    def pokaz(self, a, wyniki):
        xs, punkty, okna = [f for f, _ in wyniki.skan], [w for _, w in wyniki.skan], a.okna
        self.swr.ustaw([("SWR", xs, [w.swr for w in punkty])], (1, 6), okna, a.swr_cel)
        self.impedancja.ustaw([("R", xs, [w.impedancja.real for w in punkty]), ("X", xs, [w.impedancja.imag for w in punkty])], None, okna, 0)
        elewacje, zyski = wyniki.charakterystyka
        szczyt = max(4.0, max(zyski) + 1)
        self.zysk.ustaw([("zysk", xs, [w.zysk_realizowany for w in punkty])], (-10, szczyt), okna)
        self.elewacja.ustaw([("zysk", list(elewacje), list(zyski))], (-25, szczyt))
        self.opis.setText("Pas w tle to wymagane pasmo, linia przerywana to cel.<br><br>Modele:<br>"
                          + "<br>".join(f"• {m.nazwa}: {m.zrodlo}. Zakres: {m.zakres}." for m in rejestr.uzyte_wifi(a)))


class PanelWifi(PanelBazowy):
    NAZWA, TYTUL = "QFHStudioWiFi", "Anteny Wi-Fi 2,4 GHz"

    def __init__(self, okno):
        super().__init__(okno)
        self.wyniki, self.dostrojone, self.klucz = None, None, None
        self.ustawienia = QtWidgets.QWidget()
        uklad = QtWidgets.QVBoxLayout(self.ustawienia)
        uklad.setSpacing(6)
        self.mechanika = PolaMechaniki(wifi=True)
        self.mechanika.zmieniono.connect(self.pokaz_zalezne)
        for k in (self.przelacznik_trybu(), self._sekcja_anteny(), self._sekcja_wymiarow(), self.mechanika):
            uklad.addWidget(k)
        uklad.addStretch(1)
        self.strona_wynikow = StronaWynikow(self.zapisz_raport, lambda: self._eksport(obiekty.eksportuj_step))
        strony = QtWidgets.QStackedWidget()
        for strona in (self.ustawienia, self.strona_wynikow):
            strony.addWidget(self.przewijana(strona))
        self.zakladki = Wybor(("Projekt", "Wyniki"))
        self.zakladki.ustaw(0)
        self.zakladki.zmieniono.connect(strony.setCurrentIndex)
        calosc = QtWidgets.QWidget()
        pion = QtWidgets.QVBoxLayout(calosc)
        pion.setContentsMargins(6, 6, 0, 0)
        for k in (self.zakladki, strony, self.stopka()):
            pion.addWidget(k, 1 if k is strony else 0)
        self.setWidget(calosc)
        self.setMinimumWidth(430)
        self.dodatkowe = [self.dobierz, *self.pola.values(), self.opor, self.swr_cel, self.skala, *self.mechanika.dodatkowe]
        self.ustaw(wifi.domyslna(wifi.MONOPOL), mech.Mechanika(mocowanie=mech.ZLACZE, zlacze=definicja.do_json(definicja.Zlacze())))
        self.dobierz.setChecked(True)

    def _sekcja_anteny(self):
        sekcja = Sekcja("Antena", True)
        self.topologia = Lista(tuple(wifi.NAZWY.items()))
        self.topologia.activated.connect(lambda _: self._zmien_rodzaj())
        self.opis = etykieta("", "opis")
        self.pasmo = Lista([(CALE_PASMO, "Kanały 1-13, 2400-2483,5 MHz")] + [(n, f"Kanał {n}, {wifi.kanal(n)[0] + 10:.0f} MHz") for n in range(1, 15)]
                           + [(None, "Własny zakres")])
        self.pasmo.activated.connect(self._wybierz_pasmo)
        self.dol, self.gora = (Suwak(f"{ktora} częstotliwość", wifi.F_DOL, wifi.F_GORA, "MHz", 1) for ktora in ("Dolna", "Górna"))
        self.drut_listy = Lista([(d, f"Drut {n} (Ø {d:.2f} mm)".replace(".", ",")) for d, n in DRUTY] + [(None, "Własna średnica drutu")])
        self.drut_listy.activated.connect(lambda _: (self.drut_listy.wartosc() and self.drut.ustaw(self.drut_listy.wartosc()), self.pokaz_zalezne()))
        self.drut = Suwak("Średnica gołego drutu", 0.5, 2.4, "mm", 2)
        self.gniazdo = Wybor(("Gniazdo SMA", "Gniazdo RP-SMA"))
        sekcja.dodaj(self.topologia, self.opis, self.pasmo, self.dol, self.gora, self.drut_listy, self.drut, self.gniazdo,
                     etykieta("Routery i moduły Wi-Fi mają zwykle RP-SMA. Oba gniazda skręcą się ze sobą, ale nie połączą styku.", "opis"))
        return sekcja

    def _sekcja_wymiarow(self):
        sekcja = Sekcja("Wymiary")
        self.dobierz = QtWidgets.QCheckBox("Dobierz długości symulacją")
        self.dobierz.toggled.connect(lambda _: self.pokaz_zalezne())
        self.skala = Suwak("Skala wykonania względem symulacji", 0.7, 1.2, "", 4)
        self.pola = {
            "promiennik": Suwak("Promiennik (dolny odcinek)", 0.15, 0.6, "λ", 3), "przeciwwaga": Suwak("Przeciwwaga albo tuleja", 0.15, 0.34, "λ", 3),
            "gorny": Suwak("Górny odcinek", 0.35, 0.6, "λ", 3), "petla": Suwak("Pętla fazująca", 0.1, 0.3, "λ", 3),
            "bok": Suwak("Bok kwadratu", 0.2, 0.32, "λ", 3), "odstep": Suwak("Odstęp od reflektora", 0.07, 0.22, "λ", 3),
            "przeciwwagi": Suwak("Liczba przeciwwag", 3, 8, "", 0), "kat_przeciwwag": Suwak("Pochylenie przeciwwag w dół", 0, 60, "°", 0),
            "rozstaw": Suwak("Rozstaw przewodów pętli fazującej", 2, 12, "mm", 1), "reflektor": Suwak("Bok reflektora", 80, 300, "mm", 0)}
        self.tuleja = Suwak("Zewnętrzna średnica rurki", 4, 16, "mm", 1)
        self.kabel = Suwak("Średnica przewodu", 1, 6, "mm", 2)
        self.opor = Suwak("Impedancja odniesienia", 25, 100, "Ω", 0)
        self.swr_cel = Suwak("Cel: SWR najwyżej", 1.2, 4, "", 2)
        sekcja.dodaj(self.tuleja, self.kabel, self.dobierz, *self.pola.values(), self.skala, self.opor, self.swr_cel)
        return sekcja

    WYMIARY = {wifi.MONOPOL: ("promiennik", "przeciwwaga", "przeciwwagi", "kat_przeciwwag"), wifi.DIPOL: ("promiennik", "przeciwwaga"),
               wifi.BIQUAD: ("bok", "odstep", "reflektor"),
               wifi.KOLINEARNA: ("promiennik", "gorny", "petla", "przeciwwaga", "rozstaw", "przeciwwagi", "kat_przeciwwag")}

    def pokaz_zalezne(self):
        rodzaj = self.topologia.wartosc()
        self.opis.setText(OPISY[rodzaj])
        for nazwa, pole in self.pola.items():
            pole.setVisible(nazwa in self.WYMIARY[rodzaj])
            pole.setEnabled(not (self.dobierz.isChecked() and nazwa in self._strojone(rodzaj)))
        self.tuleja.setVisible(rodzaj == wifi.DIPOL)
        self.gniazdo.setVisible(rodzaj != wifi.DIPOL)
        self.drut.setVisible(self.drut_listy.wartosc() is None)
        for k in (self.dol, self.gora):
            k.setVisible(self.pasmo.wartosc() is None)
        for k in (self.dobierz, self.skala, self.opor, self.swr_cel):
            k.show()
        self.mechanika.pokaz_zalezne()
        self.ukryj_dodatkowe()

    @staticmethod
    def _strojone(rodzaj):
        return {*wifi.STROJONE[rodzaj], *(wifi.STROJONE_DODATKOWO if rodzaj == wifi.KOLINEARNA else ())}

    def _zmien_rodzaj(self):
        wzor = wifi.domyslna(self.topologia.wartosc())
        for nazwa, pole in self.pola.items():
            pole.ustaw(getattr(wzor, nazwa))
        self.skala.ustaw(1.0)       # kalibracja jednej anteny nic nie mówi o innej
        self.dobierz.setChecked(True)
        self.pokaz_zalezne()

    def _wybierz_pasmo(self, _):
        wybor = self.pasmo.wartosc()
        if wybor is not None:
            dol, gora = wifi.PASMO if wybor == CALE_PASMO else wifi.kanal(wybor)
            self.dol.ustaw(dol)
            self.gora.ustaw(gora)
        self.pokaz_zalezne()

    # --- Ustawienia <-> parametry ---

    def odczytaj(self):
        return wifi.AntenaWifi(self.topologia.wartosc(), self.dol.wartosc(), self.gora.wartosc(), self.drut.wartosc(), self.skala.wartosc(),
                               tuleja=self.tuleja.wartosc(), kabel=self.kabel.wartosc(), rp_sma=self.gniazdo.wartosc() == 1,
                               opor=self.opor.wartosc(), swr_cel=self.swr_cel.wartosc(),
                               **{n: int(k.wartosc()) if n == "przeciwwagi" else k.wartosc() for n, k in self.pola.items()})

    def ustaw(self, a, m):
        for nazwa, kontrolka in {**self.pola, **{n: getattr(self, n) for n in ("topologia", "dol", "gora", "drut", "skala", "tuleja", "kabel",
                                                                              "opor", "swr_cel")}}.items():
            kontrolka.ustaw(getattr(a, nazwa))
        self.gniazdo.ustaw(int(a.rp_sma))
        zakresy = {CALE_PASMO: wifi.PASMO, **{n: wifi.kanal(n) for n in range(1, 15)}}
        self.pasmo.ustaw(next((k for k, z in zakresy.items() if z == (a.dol, a.gora)), None))
        self.drut_listy.ustaw(next((d for d, _ in DRUTY if abs(d - a.drut) < 0.005), None))
        self.mechanika.ustaw(m)
        self.pokaz_zalezne()

    # --- Liczenie i budowa ---

    def rozpocznij(self):
        try:
            m = self.mechanika.odczytaj(self.kabel.wartosc())
        except ValueError as blad:
            self._komunikat(f"■ Popraw złącze w sekcji Mocowanie. {blad}", "blad")
            return
        a, uwagi = wifi.normalizuj(self.odczytaj())
        strojone = dict.fromkeys(self._strojone(a.topologia), 0.0)
        klucz = replace(a, skala=1.0, reflektor=0.0, rp_sma=False, **strojone)
        gotowe = self.dostrojone if klucz == self.klucz else None
        dobierz = self.dobierz.isChecked()

        def licz(postep):
            wynik = a
            if dobierz and gotowe:
                wynik = replace(a, **{pole: getattr(gotowe, pole) for pole in strojone})
            elif dobierz:
                wynik = wifi.dostroj(a, postep)
            return wynik, wifi.oblicz(wynik, postep)

        def po(wynik):
            if dobierz:
                self.dostrojone, self.klucz = wynik[0], klucz
            self._zbuduj(*wynik, m, uwagi)
        self.uruchom(licz, "Dobieram długości drutów w symulacji…" if dobierz and not gotowe else "Sprawdzam wymiary…", po)

    def _zbuduj(self, a, wyniki, m, uwagi):
        nowy = not self._projekt_istnieje()
        self.projekt = obiekty_wifi.buduj(a, m, None if nowy else self.projekt)
        self._przelacz_druty(self.pokaz_druty.isChecked())
        gotowa, gotowe_m, uwagi_budowy = obiekty_wifi.przygotuj(a, m)
        self.wyniki = wyniki
        self.strona_wynikow.pokaz(gotowa, wyniki)
        self.ustaw(a, gotowe_m)
        self._komunikat(*raport_wifi.zloz(gotowa, wyniki, uwagi + uwagi_budowy))
        self.pokaz_calosc(nowy)

    def zapisz_raport(self):
        if self._projekt_istnieje() and not self.wyniki:
            self._komunikat("▲ Najpierw kliknij „Zbuduj antenę”, żeby policzyć wyniki.", "uwaga")
            return
        katalog = self._katalog("Gdzie zapisać raport?")
        if katalog:
            self._zapisz_pliki(lambda: pliki.raport_anteny_wifi(self.projekt, self.wyniki, katalog))

    def otworz(self, projekt):
        self._przerwij()
        self.projekt, self.wyniki, self.dostrojone, self.klucz = projekt, None, None, None
        self.pokaz_druty.setChecked(obiekty.metal_widoczny(projekt))
        self.ustaw(obiekty_wifi.odczytaj(projekt), obiekty.odczytaj_mechanike(projekt))
        # Otwarcie projektu nie może zmienić jego wymiarów; strojenie trzeba włączyć świadomie.
        self.dobierz.setChecked(False)
        self._komunikat("Wczytano projekt z jego wymiarami. „Zbuduj antenę” policzy je bez ponownego strojenia.", "")


def pokaz(projekt=None):
    return pokaz_panel(PanelWifi, projekt, "WiFi")
