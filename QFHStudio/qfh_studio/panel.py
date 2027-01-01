"""Panel dokowany po prawej: ustawienia, liczenie w tle, budowa, wyniki i eksport."""
from qfh_studio.jezyk import T, znak

import os
from dataclasses import replace
from math import ceil

from . import krzywe, mechanika as mech, obiekty, obliczenia as obl, pliki, profile, raport, rejestr, rysunki_edytorow, strojenie, teoria_edytorow
from . import miniatury
from .panel_bazowy import PanelBazowy, pokaz_panel, przywroc_podpowiedzi, wlacz_podpowiedzi
from .panel_wspolny import dodaj_rysunki
from .druty import OPOR_ZA_LINIA_75
from .karty_projektu import KartaRysunkow
from .panel_mechaniki import PolaMechaniki
from .symulacja import zagniezdzone
from . import informacje
from .widzety import Lista, QtCore, QtWidgets, Sekcja, Suwak, Wybor, dostepna, etykieta, guzik
from .wykresy import Wykres

# Zakresy projektowe w MHz. Dwa okna: (dół, góra, początek przerwy, koniec przerwy).
PASMA = {
    "L1 / E1 / G1": (1559, 1610), "L5 / E5a": (1164, 1189), "L5 / E5 / B2": (1164, 1215), "L2 / G2": (1215, 1255),
    "Dolne GNSS (L5, L2, E6)": (1164, 1300), "GPS L1-L2 bez przerwy": (1215, 1590),
    "Całe GNSS bez przerwy": (1164, 1610), "L5 oraz L1 (dwa okna)": (1164, 1610, 1189, 1559),
    "Pogodowe 137 MHz": (136.5, 138.5)}
ANTENY = ((obl.KLASYCZNA, T("QFH klasyczna, jeden kabel")), (obl.HELISA, T("Helisa osiowa nad reflektorem")))
# Bez sprzęgacza 90° albo szerokopasmowego symetryzatora te anteny nie działają, a dodatek ich nie projektuje.
# Nie proponujemy ich w nowych projektach, ale zapisane nadal się otwierają.
DAWNE_ANTENY = {obl.KEEN: T("QFH Keena, fazowana (z wersji 1.x)"), obl.SPIRALA: T("Spirala płaska (z wersji 1.x)")}
# MHz. Niżej formy nie da się wydrukować na stole 220 mm: QFH ma ponad 200 mm średnicy, a płyty helisy ponad 220 mm.
ZAKRESY = {obl.KLASYCZNA: (300.0, 6000.0), obl.HELISA: (1150.0, 6000.0)}
STOL = 220.0
INNY_MODEL = object()       # stan, któremu nie odpowiada żadne ustawienie panelu
# Impedancja, względem której liczymy SWR. Helisa ma ok. 140 Ω i pracuje przez linię λ/4 z kabla 75 Ω.
OPORY = {obl.KLASYCZNA: 50.0, obl.KEEN: 50.0, obl.HELISA: OPOR_ZA_LINIA_75, obl.SPIRALA: 200.0}
ZESTAWY = (
    (T("L1 + L5, jedna QFH"), obl.KLASYCZNA, ("L5 oraz L1 (dwa okna)",)),
    (T("L1 + L5, podwójna QFH"), obl.KLASYCZNA, ("L1 / E1 / G1", "L5 / E5 / B2")),
    (T("L1 + L2, podwójna QFH"), obl.KLASYCZNA, ("L1 / E1 / G1", "L2 / G2")),
    ("GNSS L1, QFH", obl.KLASYCZNA, ("L1 / E1 / G1",)),
    (T("L1, helisa kierunkowa"), obl.HELISA, ("L1 / E1 / G1",)),
    (T("Dolne GNSS, QFH"), obl.KLASYCZNA, ("Dolne GNSS (L5, L2, E6)",)))
KALIBRACJE = ((1.0, T("Bez kalibracji: drut w powietrzu")), (0.93, T("Pełny walec QFH z PETG, 0,93 (jeden pomiar)")),
              (None, T("Własna, z pomiaru")))
DRUTY = ((1.382, "1,5 mm²"), (1.784, "2,5 mm²"), (2.257, "4 mm²"), (2.764, "6 mm²"))
SZKIELETY = ((obl.WALEC, T("Pełny walec")), (obl.AZUROWY, T("Walec ażurowy")), (obl.SKRZYDLA, T("Rura ze skrzydłami")),
             (obl.WSPORNIKI, T("Rura ze wspornikami (drut głównie w powietrzu)")))

class PanelPasma(QtWidgets.QWidget):
    """Zakres i korekta jednej anteny. Oba sposoby wpisania opisują tę samą parę liczb."""
    prosba_o_pomiar = QtCore.Signal()

    def __init__(self):
        super().__init__()
        self.tytul = etykieta("", "sekcja")
        self.lista = Lista([(None, "Własny zakres")] + [(n, n) for n in PASMA])
        self.sposob = Wybor((T("Dolna i górna"), T("Środek i szerokość")))
        self.sposob.ustaw(0)
        zakres = (obl.F_MIN, obl.F_MAX, "MHz", 2, True)
        self.dol, self.gora = Suwak(T("Dolna częstotliwość"), *zakres), Suwak(T("Górna częstotliwość"), *zakres)
        self.srodek = Suwak(T("Częstotliwość środkowa"), *zakres)
        self.szerokosc = Suwak(T("Szerokość pasma"), 0, 100, "MHz", 1)
        self.wzgledna = etykieta("", "opis")
        self.przerwa = QtWidgets.QCheckBox(T("Przerwa w środku, bez wymagań"))
        self.przerwa_od, self.przerwa_do = Suwak(T("Początek przerwy"), *zakres), Suwak(T("Koniec przerwy"), *zakres)
        self.kalibracja = Lista(KALIBRACJE)
        self.kalibracja.activated.connect(self._wybierz_kalibracje)
        self.skala = Suwak(T("Skala wydruku względem symulacji"), 0.6, 1.3, "", 4,
                           podpowiedz=T("1 = wymiary z symulacji. Skala zależy od szkieletu, materiału i pasma."))
        self.skala.zmieniono.connect(self._pokaz_kalibracje)
        self.skala.ustaw(obl.Pasmo(1.0).skala)
        self.zmierzona = Suwak(T("Rezonans z pomiaru VNA (projektowany: środek)"), *zakres)
        self.popraw = guzik(T("Popraw skalę według rezonansu"), self._popraw)
        uklad = QtWidgets.QVBoxLayout(self)
        uklad.setContentsMargins(0, 0, 0, 0)
        for k in (self.tytul, self.lista, self.sposob, self.dol, self.gora, self.srodek, self.szerokosc, self.wzgledna,
                  self.przerwa, self.przerwa_od, self.przerwa_do, etykieta(T("Kalibracja"), "opis"), self.kalibracja,
                  self.skala, self.zmierzona,
                  self.popraw,
                  guzik(T("Popraw skalę z pliku S1P (NanoVNA)…"), self.prosba_o_pomiar.emit)):
            uklad.addWidget(k)
        self.lista.activated.connect(self._z_listy)
        self.sposob.zmieniono.connect(lambda _: self._pokaz())
        for suwak in (self.dol, self.gora):
            suwak.zmieniono.connect(lambda _: self._z_granic())
        for suwak in (self.srodek, self.szerokosc):
            suwak.zmieniono.connect(lambda _: self._ze_srodka())
        self.przerwa.toggled.connect(self._wlacz_przerwe)
        self.dodatkowe = [self.sposob, self.wzgledna, self.przerwa, self.skala, self.zmierzona, self.popraw]
        self._pokaz()

    def pokaz(self):
        """Odsłania wszystko, co należy do wybranego sposobu; tryb prosty chowa potem resztę."""
        for kontrolka in self.dodatkowe:
            kontrolka.show()
        self._pokaz()

    def schowaj_gotowy_zakres(self):
        """Liczby gotowego pasma widać w nazwie, więc w trybie prostym zostają tylko dla własnego zakresu."""
        if self.lista.wartosc():
            for kontrolka in (self.dol, self.gora, self.srodek, self.szerokosc, self.przerwa_od, self.przerwa_do):
                kontrolka.hide()

    def _pokaz(self):
        granice = self.sposob.wartosc() == 0
        for k, widoczna in ((self.dol, granice), (self.gora, granice), (self.srodek, not granice),
                            (self.szerokosc, not granice), (self.przerwa_od, self.przerwa.isChecked()),
                            (self.przerwa_do, self.przerwa.isChecked())):
            k.setVisible(widoczna)

    def _z_listy(self, _):
        if self.lista.wartosc():
            self.wybierz(self.lista.wartosc())

    def wybierz(self, nazwa):
        dol, gora, *przerwa = PASMA[nazwa]
        self._ustaw_zakres(dol, gora, *przerwa)
        self.lista.ustaw(nazwa)

    def _z_granic(self):
        # Górna granica podąża za dolną, zamiast zgłaszać błąd kolejności.
        dol, gora = self.dol.wartosc(), max(self.gora.wartosc(), self.dol.wartosc())
        self._po_zmianie(dol, gora)

    def _ze_srodka(self):
        polowa = min(self.szerokosc.wartosc(), obl.SZEROKOSC_MAX * self.srodek.wartosc()) / 2
        self._po_zmianie(self.srodek.wartosc() - polowa, self.srodek.wartosc() + polowa)

    def _po_zmianie(self, dol, gora):
        self.lista.ustaw(None)
        self._ustaw_liczby(dol, gora)

    def _ustaw_liczby(self, dol, gora):
        """Suwak.ustaw() nie wysyła sygnału, więc cztery pola nie nakręcają się nawzajem."""
        srodek = (dol + gora) / 2
        self.dol.ustaw(dol)
        self.gora.ustaw(gora)
        self.srodek.ustaw(srodek)
        self.szerokosc.ustaw_maksimum(obl.SZEROKOSC_MAX * srodek)
        self.szerokosc.ustaw(gora - dol)
        self.zmierzona.ustaw(srodek)
        self.wzgledna.setText(T("Środek {0:.2f} MHz, szerokość {1:.1f} MHz ({2:.2f}%)").format(srodek, gora - dol, 200 * (gora - dol) / (gora + dol)).replace(".", znak()))

    def _ustaw_zakres(self, dol, gora, przerwa_od=0.0, przerwa_do=0.0):
        self._ustaw_liczby(dol, gora)
        blokada = QtCore.QSignalBlocker(self.przerwa)
        self.przerwa.setChecked(przerwa_do > przerwa_od > 0)
        del blokada
        if przerwa_od:
            self.przerwa_od.ustaw(przerwa_od)
            self.przerwa_do.ustaw(przerwa_do)
        self._pokaz()

    def _wlacz_przerwe(self, tak):
        dol, gora = self.dol.wartosc(), self.gora.wartosc()
        if tak and not dol < self.przerwa_od.wartosc() < self.przerwa_do.wartosc() < gora:
            self.przerwa_od.ustaw(dol + (gora - dol) / 3)
            self.przerwa_do.ustaw(gora - (gora - dol) / 3)
        self.lista.ustaw(None)
        self._pokaz()

    def _wybierz_kalibracje(self, _):
        if self.kalibracja.wartosc():
            self.skala.ustaw(self.kalibracja.wartosc())

    def _pokaz_kalibracje(self, skala):
        znane = [k for k, _ in KALIBRACJE if k and abs(k - skala) < 5e-5]
        self.kalibracja.ustaw(znane[0] if znane else None)

    def ustaw_skale(self, skala):
        self.skala.ustaw(skala)
        self._pokaz_kalibracje(self.skala.wartosc())

    def _popraw(self):
        self.ustaw_skale(self.skala.wartosc() * self.zmierzona.wartosc() / self.srodek.wartosc())
        # Pomiar został zużyty; drugie kliknięcie nie może poprawić skali jeszcze raz.
        self.zmierzona.ustaw(self.srodek.wartosc())

    def ustaw(self, b):
        nazwa = self.lista.wartosc()
        self._ustaw_zakres(b.dol, b.gora, b.przerwa_od, b.przerwa_do)
        zakres = PASMA.get(nazwa)
        if not zakres or abs(zakres[0] - b.dol) + abs(zakres[1] - b.gora) > 0.01:
            self.lista.ustaw(None)
        self.ustaw_skale(b.skala)

    def odczytaj(self):
        przerwa = (self.przerwa_od.wartosc(), self.przerwa_do.wartosc()) if self.przerwa.isChecked() else (0.0, 0.0)
        return obl.pasmo_z_granic(self.dol.wartosc(), self.gora.wartosc(), skala=self.skala.wartosc(),
                                  przerwa_od=przerwa[0], przerwa_do=przerwa[1])


class StronaWynikow(QtWidgets.QWidget):
    """Wykresy i pliki. Pokazuje wyłącznie to, co naprawdę policzono."""

    def __init__(self, zapisz_serie):
        super().__init__()
        self.wyniki = []
        self.antena = Wybor((T("Wewnętrzna"), T("Zewnętrzna")))
        self.antena.ustaw(0)
        self.antena.zmieniono.connect(lambda _: self._rysuj())
        self.swr = Wykres("SWR", "MHz")
        self.impedancja = Wykres(T("Impedancja [Ω]"), "MHz")
        self.zysk = Wykres(T("Zysk realizowany w zenicie [dBic]"), "MHz")
        self.osiowosc = Wykres(T("Współczynnik osiowy AR [dB]"), "MHz")
        self.elewacja = Wykres(T("Zysk a elewacja [dBic]"), "°")
        self.faza = etykieta("", "opis")
        uklad = QtWidgets.QVBoxLayout(self)
        for k in (self.antena, self.swr, self.impedancja, self.zysk, self.osiowosc, self.elewacja, self.faza,
                  guzik(T("Zapisz serię długości -10…+10%…"), zapisz_serie)):
            uklad.addWidget(k)
        uklad.addStretch(1)
        self.antena.hide()

    def pokaz(self, p, wyniki):
        self.p, self.wyniki = p, wyniki
        self.antena.setVisible(len(wyniki) == 2)
        if self.antena.wartosc() >= len(wyniki):
            self.antena.ustaw(0)
        self._rysuj()

    def _rysuj(self):
        if not self.wyniki:
            return
        i = self.antena.wartosc()
        p, wynik, okna = self.p, self.wyniki[i], self.p.pasma[i].okna
        xs, punkty = [f for f, _ in wynik.skan], [w for _, w in wynik.skan]
        zgodna, przeciwna = ("RHCP", "LHCP") if p.prawoskretna else ("LHCP", "RHCP")
        self.swr.ustaw([("SWR", xs, [w.swr for w in punkty])], (1, 6), okna, p.swr_cel)
        self.impedancja.ustaw([("R", xs, [w.impedancja.real for w in punkty]),
                               ("X", xs, [w.impedancja.imag for w in punkty])], None, okna, 0)
        f, zgodne, przeciwne = wynik.charakterystyki[-1]
        szczyt = max([8.0] + [z + 1 for z in (*(w.zysk_zgodny for w in punkty), *zgodne) if z == z])
        self.zysk.ustaw([(zgodna, xs, [w.zysk_realizowany for w in punkty]),
                         (przeciwna, xs, [w.zysk_przeciwny + w.niedopasowanie for w in punkty])], (-25, szczyt), okna, p.zysk_cel)
        self.osiowosc.ustaw([("AR", xs, [w.osiowosc for w in punkty])], (0, 10), okna, p.osiowosc_cel)
        self.elewacja.tytul = T("Zysk bez niedopasowania a elewacja, {0:.0f} MHz [dBic]").format(f)
        self.elewacja.ustaw([(zgodna, list(raport.ELEWACJE), list(zgodne)),
                             (przeciwna, list(raport.ELEWACJE), list(przeciwne))], (-25, szczyt))
        fazy = [w.faza for w in wynik.w_oknach]
        opis = T("drugiej pary ramion względem pierwszej") if p.keen else T("prądu dużej pętli względem małej")
        tekst = T("Faza {0}: od {1:.0f}° do {2:.0f}° w wymaganym paśmie.<br>").format(opis, min(fazy), max(fazy)) if p.qfh else ""
        modele = "<br>".join(T("• {0}: {1}, {2}. Zakres: {3}.").format(m.nazwa, m.zrodlo, m.miejsce, m.zakres) for m in rejestr.uzyte(p))
        self.faza.setText(T("{0}Pas w tle to wymagane pasmo, linia przerywana to cel. Skan: {1:.0f}-{2:.0f} MHz, {3} próbek.<br><br>Modele użyte w projekcie:<br>{4}").format(tekst, xs[0], xs[-1], len(xs), modele))


class Panel(PanelBazowy):
    NAZWA, TYTUL = "QFHStudio", T("QFH i helisa")

    def __init__(self, okno):
        super().__init__(okno)
        self.wyniki = []
        self.dostrojone, self.klucz = None, None
        self.zbudowane = None           # stan panelu, z którego powstał model; inny stan znaczy, że model jest nieaktualny
        self.rodzaj_kalibracji = obl.KLASYCZNA
        self._uloz_kontrolki()
        self.ustaw(obl.Parametry((obl.Pasmo(1584.5, 51.0),)), mech.Mechanika(), strojenie.Swoboda())
        informacje.podlacz(self)
        self._wybierz_zestaw(*ZESTAWY[0][1:])
        # Kontrolek jest ponad sto i każda ma własny sygnał, więc zamiast je wszystkie podłączać, porównujemy stan co chwilę.
        self.straznik = QtCore.QTimer(self)
        self.straznik.timeout.connect(self.sprawdz_aktualnosc)
        self.straznik.start(700)

    # --- Kontrolki ---

    def _uloz_kontrolki(self):
        self.ustawienia = QtWidgets.QWidget()
        self.uklad = QtWidgets.QVBoxLayout(self.ustawienia)
        self.uklad.setSpacing(6)
        self.uklad.addWidget(self.przelacznik_trybu())
        self.uklad.addWidget(self.rzad_pomocy())
        self.mechanika = PolaMechaniki()
        self.mechanika.wzmocniono.connect(lambda stopien: profile.ustaw({"scianka": self.scianka, "rura_scianka": self.rura_scianka}, profile.QFH, stopien))
        self.mechanika.zmieniono.connect(self.pokaz_zalezne)
        for sekcja in (self._sekcja_pasma(), self._sekcja_radiowa(), self._sekcja_szkieletu(), self.mechanika, self._sekcja_narzedzi()):
            self.uklad.addWidget(sekcja)
        from .panel_teren import Wymiary
        self.teren = Wymiary(self)
        self.uklad.insertWidget(2, self.teren)
        self.uklad.addStretch(1)
        self.dodatkowe = [
            self.auto_smuklosc, self.auto_skret, self.smuklosc, self.skret, self.giecie, self.kalkulator, self.srednica_max, self.wysokosc_max,
            *self.cele.values(), *self.pola_krzywej.values(), self.rodzaj_spirali, self.rura, self.rura_scianka, self.wsporniki, self.segmenty, self.luz_drutu,
            self.luz_pasowania, self.stol, self.rowek, self.szablony, *(k for b in self.pasma for k in b.dodatkowe), *self.mechanika.dodatkowe]
        self.strona_wynikow, self.rysunki = StronaWynikow(self.zapisz_serie), KartaRysunkow()
        self.rysunki.zapis.connect(self.zapisz_raport)
        self.rysunki.zapis_step.connect(lambda: self._eksport(obiekty.eksportuj_step))
        self.strony = QtWidgets.QStackedWidget()
        for strona in (self.ustawienia, self.strona_wynikow, self.rysunki):
            self.strony.addWidget(self.przewijana(strona))
        self.zakladki = Wybor((T("Projekt"), T("Wyniki"), T("Rysunki")))
        self.zakladki.ustaw(0)
        self.zakladki.zmieniono.connect(self.strony.setCurrentIndex)
        calosc = QtWidgets.QWidget()
        pion = QtWidgets.QVBoxLayout(calosc)
        pion.setContentsMargins(6, 6, 0, 0)
        pion.addWidget(self.zakladki)
        pion.addWidget(self.strony, 1)
        self.nieaktualne = etykieta(T("▲ Ustawienia zmieniły się po budowie. Model, wyniki i pliki eksportu pokazują poprzedni stan: kliknij „Zbuduj antenę”."), "stan")
        self.nieaktualne.setProperty("poziom", "uwaga")
        self.nieaktualne.setToolTip(T("Eksport STL, 3MF i STEP zapisuje bryły z dokumentu, czyli antenę sprzed zmiany ustawień."))
        self.nieaktualne.hide()
        pion.addWidget(self.nieaktualne)
        pion.addWidget(self.stopka())
        self.karta_wymiarow = informacje.Karta(self)
        pion.insertWidget(pion.count()-1, self.karta_wymiarow)
        self.setWidget(calosc)
        self.setMinimumWidth(430)

    def _sekcja_pasma(self):
        sekcja = self.sekcja_pasma = Sekcja(T("Pasmo"), True)
        self.opis_czestotliwosci = etykieta("", "opis")
        sekcja.dodaj(self.opis_czestotliwosci)
        self.tryb = Wybor((T("Jedna antena"), T("Dwie, jedna w drugiej")))
        self.tryb.zmieniono.connect(lambda _: self.pokaz_zalezne())
        siatka = QtWidgets.QGridLayout()
        siatka.setSpacing(4)
        for i, (nazwa, topologia, pasma) in enumerate(ZESTAWY):
            siatka.addWidget(guzik(nazwa, lambda t=topologia, pasma=pasma: self._wybierz_zestaw(t, pasma)), i // 2, i % 2)
        self.zestawy_gnss = QtWidgets.QWidget()
        self.zestawy_gnss.setLayout(siatka)
        sekcja.uklad.addWidget(self.zestawy_gnss)
        self.topologia = dodaj_rysunki(Lista(ANTENY), miniatury.anten("q:"), (60, 40))
        self.topologia.activated.connect(lambda _: self._zmien_rodzaj())
        sekcja.dodaj(self.topologia)
        self.pasma = (PanelPasma(), PanelPasma())
        for i, pasmo in enumerate(self.pasma):
            pasmo.prosba_o_pomiar.connect(lambda i=i: self._wczytaj_pomiar(i))
            pasmo.lista.activated.connect(lambda _: self.pokaz_zalezne())
        sekcja.dodaj(self.tryb, *self.pasma)
        return sekcja

    def _sekcja_radiowa(self):
        sekcja = Sekcja(T("Konstrukcja radiowa"))
        self.auto_smuklosc = QtWidgets.QCheckBox(T("Dobierz D/H do pasma"))
        self.auto_skret = QtWidgets.QCheckBox(T("Dobierz skręt do pasma"))
        self.kalkulator = QtWidgets.QCheckBox(T("Wymiary z kalkulatora, bez strojenia symulacją"))
        for pole in (self.auto_smuklosc, self.auto_skret, self.kalkulator):
            pole.toggled.connect(lambda _: self.pokaz_zalezne())
        self.smuklosc = Suwak(T("Średnica / wysokość (D/H)"), obl.SMUKLOSC_MIN, obl.SMUKLOSC_MAX, "", 3)
        self.skret = Suwak(T("Skręt spirali"), obl.SKRET_MIN, obl.SKRET_MAX, T("obr."), 3)
        self.gotowe_druty = Wybor([nazwa for _, nazwa in DRUTY])
        self.gotowe_druty.grupa.setExclusive(False)
        self.gotowe_druty.zmieniono.connect(self._wybierz_drut)
        self.gotowe_druty.setToolTip(T("Typowe przewody instalacyjne. Podana średnica dotyczy gołej żyły, bez izolacji. Inną średnicę wpisz niżej."))
        self.drut = Suwak(T("Średnica gołego drutu"), 0.3, 30, "mm", 3, True)
        self.drut.zmieniono.connect(lambda _: self._zaznacz_drut())
        self.giecie = Suwak(T("Promień gięcia drutu"), 0.5, 60, "mm", 1, True)
        self.polaryzacja = Wybor(("RHCP", "LHCP"))
        self.srednica_max = Suwak(T("Największa średnica (0 = bez ograniczeń)"), 0, 600, "mm", 0)
        self.wysokosc_max = Suwak(T("Największa wysokość (0 = bez ograniczeń)"), 0, 1200, "mm", 0)
        self.cele = {"swr_cel": Suwak(T("Cel: SWR najwyżej"), 1.2, 5, "", 2),
                     "osiowosc_cel": Suwak(T("Cel: AR najwyżej"), 1, 10, "dB", 1),
                     "zysk_cel": Suwak(T("Cel: zysk realizowany co najmniej"), -10, 15, "dBic", 1),
                     "elewacja_cel": Suwak(T("Zysk sprawdzaj od elewacji (90° = tylko zenit)"), 0, 90, "°", 0),
                     "opor": Suwak(T("Impedancja odniesienia dla SWR"), 25, 400, "Ω", 0)}
        self._kontrolki_krzywych()
        sekcja.dodaj(self.auto_smuklosc, self.ramiona, self.rodzaj_spirali, self.reflektor,
                     *self.pola_krzywej.values(), self.smuklosc, self.auto_skret, self.skret, self.gotowe_druty,
                     self.drut, self.giecie, self.polaryzacja, *self.cele.values(), self.srednica_max,
                     self.wysokosc_max, self.kalkulator)
        return sekcja

    def _kontrolki_krzywych(self):
        self.ramiona = Lista(((1, T("Jedno ramię")), (2, T("Dwa ramiona (układ fazujący we własnym zakresie)")), (4, T("Cztery ramiona (układ fazujący we własnym zakresie)"))))
        self.rodzaj_spirali = Lista(((krzywe.ARCHIMEDES, T("Archimedesa, stały odstęp")),
                                     (krzywe.LOGARYTMICZNA, T("Logarytmiczna, stały kąt"))))
        self.reflektor = QtWidgets.QCheckBox(T("Reflektor pod spiralą"))
        self.reflektor.toggled.connect(lambda _: self.pokaz_zalezne())
        self.pola_krzywej = {
            "zwoje": Suwak(T("Liczba zwojów"), 0.5, 20, "", 2), "obwod": Suwak(T("Obwód zwoju"), 0.4, 2, "λ", 3),
            "kat": Suwak(T("Pochylenie zwoju"), 4, 40, "°", 1), "stozek": Suwak(T("Stożek: średnica góra / dół"), 0.4, 1.8, "", 2),
            "obwod_zewn": Suwak(T("Obwód zewnętrzny / najdłuższa fala"), 0.8, 4, "λ", 3),
            "srednica_wewn": Suwak(T("Odstęp zasilania / najkrótsza fala"), 0.02, 0.25, "λ", 3),
            "odstep": Suwak(T("Wysokość nad reflektorem"), 0.05, 0.5, "λ", 3)}

    def _sekcja_szkieletu(self):
        sekcja = Sekcja(T("Szkielet"))
        self.szkielet = Lista(SZKIELETY)
        self.szkielet.currentIndexChanged.connect(lambda _: self.pokaz_zalezne())
        self.rowek = Wybor((T("Rowek między żebrami"), T("Rowek wcięty w ściankę")))
        self.scianka = Suwak(T("Grubość ścianki"), obl.SCIANKA_MIN, obl.SCIANKA_MAX, "mm", 1)
        self.rura = Suwak(T("Rura w osi / średnica anteny"), 0.3, 0.7, "", 2)
        self.rura_scianka = Suwak(T("Ścianka rury w osi (0 = dobiera program)"), 0, obl.RURA_SCIANKA_MAX, "mm", 1, False,
                                  T("Grubość ścianki rury, na której stoją skrzydła. Zero zostawia dobór programowi: tyle co ścianka szkieletu, najwyżej 2 mm. "
                                    "Profil wzmocniony ustawia 2,5 mm, a pancerny 3 mm. W rurze zawsze zostaje miejsce na kabel."))
        self.wsporniki = Suwak(T("Piętra wsporników"), 1, 12, "", 0)
        self.segmenty = Suwak(T("Podział na segmenty"), 1, 8, "", 0)
        self.luz_drutu = Suwak(T("Luz drutu w rowku i otworach"), 0, 1, "mm", 2)
        self.luz_pasowania = Suwak(T("Luz między częściami (na promieniu)"), 0.05, 0.6, "mm", 2)
        self.kabel = Suwak(T("Średnica kabla"), 0.8, 11, "mm", 2, True)
        self.kanal = QtWidgets.QCheckBox(T("Rurka na kabel w osi"))
        self.szablony = QtWidgets.QCheckBox(T("Szablony do gięcia drutu"))
        self.znaki = QtWidgets.QCheckBox(T("Znaki ramion na brzegu walca"))
        self.znaki.setToolTip(T("Nacięcia obok ramion: jedno A1, dwa B1, trzy A2, cztery B2. Oznaczenia są te same co na schemacie."))
        self.stol = etykieta(T("Po zbudowaniu modelu kliknij „Wymiary…” i ustaw pole drukarki X, Y, Z."), "opis")
        sekcja.dodaj(self.szkielet, self.rowek, self.scianka, self.rura, self.rura_scianka, self.wsporniki, self.segmenty, self.luz_drutu,
                     self.luz_pasowania, self.kabel, self.kanal, self.szablony, self.znaki, self.stol)
        return sekcja

    # --- Zależności między kontrolkami ---

    def pokaz_zalezne(self):
        rodzaj = self.topologia.wartosc()
        klasyczna, qfh = rodzaj == obl.KLASYCZNA, rodzaj in (obl.KLASYCZNA, obl.KEEN)
        podwojna = self.tryb.wartosc() == 1 and klasyczna
        self.tryb.setVisible(klasyczna)
        self.pasma[1].setVisible(podwojna)
        self.pasma[0].tytul.setText(T("Antena wewnętrzna (wyższa częstotliwość)") if podwojna else T("Zakres częstotliwości"))
        self.pasma[1].tytul.setText(T("Antena zewnętrzna (niższa częstotliwość)"))
        kalkulator = self.kalkulator.isChecked() and klasyczna
        recznie = hasattr(self, "teren") and self.teren.recznie.isChecked() and klasyczna
        z_suwmiarki = T("Kształt anteny wynika z wymiarów z suwmiarki. Wyłącz „Buduj według wymiarów z suwmiarki”, żeby to pole znowu działało.")
        z_kalkulatora = T("Wymiary liczy kalkulator, więc program niczego nie dobiera. Wyłącz „Wymiary z kalkulatora”, żeby włączyć dobór.")
        dobiera_program = T("Tę wartość dobiera program. Wyłącz dobór nad tym polem, żeby wpisać ją ręcznie.")
        self.kalkulator.setVisible(klasyczna)
        dostepna(self.kalkulator, not recznie, T("Wymiary z suwmiarki nie przechodzą ani przez kalkulator, ani przez strojenie."))
        self.auto_smuklosc.setText(T("Dobierz D/H do pasma") if qfh else T("Dobierz wymiary do pasma"))
        self.auto_skret.setVisible(klasyczna)
        for pole in (self.auto_smuklosc, self.auto_skret):
            dostepna(pole, not kalkulator and not recznie, z_suwmiarki if recznie else z_kalkulatora)
        self.smuklosc.setVisible(qfh)
        dostepna(self.smuklosc, not recznie and (not self.auto_smuklosc.isChecked() or kalkulator), z_suwmiarki if recznie else dobiera_program)
        self.giecie.setVisible(qfh)
        self._pokaz_krzywa(rodzaj)
        self.skret.setVisible(klasyczna)
        dostepna(self.skret, not self.auto_skret.isChecked() or kalkulator or recznie, dobiera_program)
        szkielet = self.szkielet.wartosc()
        na_rurze = szkielet in (obl.SKRZYDLA, obl.WSPORNIKI)
        for kontrolka in (self.rura, self.rura_scianka):
            kontrolka.setVisible(qfh and na_rurze)
        self.wsporniki.setVisible(qfh and szkielet == obl.WSPORNIKI)
        for kontrolka in (self.rowek, self.kanal):
            kontrolka.setVisible(qfh and not na_rurze)
        self.znaki.setVisible(klasyczna and not na_rurze)
        for kontrolka in (self.szkielet, self.segmenty, self.luz_pasowania, self.szablony):
            kontrolka.setVisible(qfh)
        self.mechanika.pokaz_zalezne()
        for pasmo in self.pasma:
            pasmo.pokaz()
        if hasattr(self, "teren"):
            self.teren.pokaz_zalezne()
        self.ukryj_dodatkowe()
        if not self.zaawansowane.isChecked():
            for pasmo in self.pasma:
                pasmo.schowaj_gotowy_zakres()

    def _sekcja_narzedzi(self):
        sekcja = Sekcja(T("Uchwyty, obudowa i pomoc"))
        podpowiedzi = QtWidgets.QCheckBox(T("Pokazuj podpowiedzi"))
        podpowiedzi.setChecked(True)
        podpowiedzi.toggled.connect(wlacz_podpowiedzi)
        sekcja.dodaj(guzik(T("Anteny Wi-Fi 2,4 GHz…"), _otworz_wifi), guzik(T("Uchwyty SMA i kanały na przewód…"), _otworz_uchwyty),
                     guzik(T("Połącz antenę z obudową…"), _otworz_stacje), podpowiedzi,
                     guzik(T("Przywróć ukryte podpowiedzi"), lambda: (podpowiedzi.setChecked(True), przywroc_podpowiedzi())))
        return sekcja

    def _pokaz_krzywa(self, rodzaj):
        helisa, spirala = rodzaj == obl.HELISA, rodzaj == obl.SPIRALA
        # Kilka ramion wymaga układu fazującego, którego dodatek nie projektuje. Zostaje dla zapisanych projektów.
        self.ramiona.setVisible(spirala or (helisa and self.ramiona.wartosc() != 1))
        self.rodzaj_spirali.setVisible(spirala)
        self.reflektor.setVisible(spirala)
        z_reflektorem = self.reflektor.isChecked()
        widoczne = {"zwoje": helisa or spirala, "obwod": helisa, "kat": helisa, "stozek": helisa, "obwod_zewn": spirala,
                    "srednica_wewn": spirala, "odstep": spirala and z_reflektorem}
        # Program dobiera obwód oraz odstęp od reflektora, a bez reflektora średnicę środka.
        dobierane = ("obwod", "kat", "obwod_zewn", "odstep" if z_reflektorem else "srednica_wewn")
        for nazwa, pole in self.pola_krzywej.items():
            pole.setVisible(widoczne[nazwa])
            dostepna(pole, not (self.auto_smuklosc.isChecked() and nazwa in dobierane),
                     T("Tę wartość dobiera program. Wyłącz „Dobierz wymiary do pasma”, żeby wpisać ją ręcznie."))

    def _zmien_rodzaj(self):
        """Nowy rodzaj anteny ma inną typową impedancję, liczbę ramion i zwojów."""
        rodzaj = self.topologia.wartosc()
        if rodzaj != self.rodzaj_kalibracji:
            # Skala zmierzona dla jednej anteny nic nie mówi o innej.
            self.rodzaj_kalibracji = rodzaj
            for pasmo in self.pasma:
                pasmo.ustaw_skale(1.0)
        self.cele["opor"].ustaw(OPORY[rodzaj])
        self.ramiona.ustaw(4 if rodzaj == obl.SPIRALA else 1)
        self.pola_krzywej["zwoje"].ustaw(1.0 if rodzaj == obl.SPIRALA else 6.0)
        self.pokaz_zalezne()

    def zakres_katalogu(self, topologia, dol, gora, gnss, rtk):
        self.ustaw(obl.Parametry((obl.pasmo_z_granic(dol, gora),)), mech.kompletna((dol + gora) / 2), strojenie.Swoboda())
        self.zestawy_gnss.setVisible(gnss)
        if rtk and topologia == obl.KLASYCZNA:
            self._wybierz_zestaw(*ZESTAWY[1][1:])
            return
        self.topologia.ustaw(topologia)
        self._zmien_rodzaj()
        self.tryb.ustaw(0)
        # Oba pola dostają aktualny zakres, również po późniejszym włączeniu drugiej pętli.
        for pasmo in self.pasma:
            pasmo.lista.ustaw(None)
            pasmo._ustaw_zakres(dol, gora)
            pasmo.ustaw_skale(1.0)
        self.auto_smuklosc.setChecked(True)
        self.auto_skret.setChecked(True)
        self.kalkulator.setChecked(False)
        self._dopasuj_do_stolu(topologia, obl.dlugosc_fali((dol + gora) / 2))
        self.pokaz_zalezne()

    def _dopasuj_do_stolu(self, topologia, fala):
        """Wartości startowe zależne od długości fali: im większa antena, tym grubszy drut i więcej części formy."""
        drut = 4.0 if fala > 500 else 2.764 if fala > 300 else 1.784
        self.drut.ustaw(drut)
        self.giecie.ustaw(max(3.0, 1.5 * drut))
        # Klasyczna QFH ma wysokość ok. 0,3 fali, a zwój helisy ok. 0,24.
        self.segmenty.ustaw(ceil((0.3 * fala + 15) / (STOL - 5)))
        if topologia == obl.HELISA:
            self.pola_krzywej["zwoje"].ustaw(min(6.0, max(3.5, int(2 * (STOL - 25) / (0.24 * fala)) / 2)))

    def _wybierz_zestaw(self, topologia, nazwy):
        self.teren.zeruj()
        self.topologia.ustaw(topologia)
        self._zmien_rodzaj()
        self.tryb.ustaw(len(nazwy) - 1)
        for kontrolka, nazwa in zip(self.pasma, nazwy):
            kontrolka.wybierz(nazwa)
        informacje.powiaz(self, "Satelity meteorologiczne" if nazwy[0].startswith("Pogodowe") else "GNSS", " / ".join(nazwy))
        # Zestaw zaczyna nowy projekt, więc kształt znów dobiera program.
        self.auto_smuklosc.setChecked(True)
        self.auto_skret.setChecked(True)
        self.kalkulator.setChecked(False)
        self.pokaz_zalezne()

    def _wybierz_drut(self, i):
        self.drut.ustaw(DRUTY[i][0])
        self._zaznacz_drut()

    def _zaznacz_drut(self):
        """Zaznaczony jest ten przycisk, którego średnicę ma suwak. Własna średnica nie zaznacza żadnego."""
        for (srednica, _), przycisk in zip(DRUTY, self.gotowe_druty.grupa.buttons()):
            przycisk.setChecked(abs(self.drut.wartosc() - srednica) < 0.0005)

    # --- Ustawienia <-> parametry ---

    def ustaw(self, p, m=None, swoboda=None):
        self.tryb.ustaw(len(p.pasma) - 1)
        for kontrolka, pasmo in zip(self.pasma, p.pasma):
            kontrolka.ustaw(pasmo)
        for nazwa in ("smuklosc", "skret", "drut", "scianka", "rura", "rura_scianka", "wsporniki", "segmenty", "luz_drutu",
                      "luz_pasowania", "kabel"):
            getattr(self, nazwa).ustaw(getattr(p, nazwa))
        self._zaznacz_drut()
        for nazwa, pole in self.cele.items():
            pole.ustaw(getattr(p, nazwa))
        self.giecie.ustaw(p.promien_giecia)
        self.rowek.ustaw(int(p.rowek_wciety))
        self.szkielet.ustaw(p.szkielet)
        self._dopuszczaj_dawna(p.topologia)
        self.topologia.ustaw(p.topologia)
        self.rodzaj_kalibracji = p.topologia
        for nazwa, pole in self.pola_krzywej.items():
            pole.ustaw(getattr(p.krzywa, nazwa))
        self.ramiona.ustaw(p.krzywa.ramiona)
        self.rodzaj_spirali.ustaw(p.krzywa.rodzaj)
        self.reflektor.setChecked(p.krzywa.reflektor)
        self.kanal.setChecked(p.kanal)
        self.znaki.setChecked(p.znaki)
        self.polaryzacja.ustaw(0 if p.prawoskretna else 1)
        if m:
            self.mechanika.ustaw(m)
            self.teren.ustaw(p, m)
            self.szablony.setChecked(m.szablony)
        if swoboda:
            self.auto_smuklosc.setChecked(swoboda.smuklosc)
            self.auto_skret.setChecked(swoboda.skret)
            self.srednica_max.ustaw(swoboda.srednica_max)
            self.wysokosc_max.ustaw(swoboda.wysokosc_max)
        self.pokaz_zalezne()

    def _dopuszczaj_dawna(self, topologia):
        if topologia in DAWNE_ANTENY and self.topologia.findData(topologia) < 0:
            self.topologia.addItem(DAWNE_ANTENY[topologia], topologia)

    def odczytaj(self):
        return self.teren.odczytaj(self.odczytaj_bez_suwmiarki())

    def odczytaj_bez_suwmiarki(self):
        """Parametry z suwaków. Wymiary z suwmiarki dokłada dopiero `odczytaj()`."""
        ile = 2 if self.tryb.wartosc() == 1 and self.topologia.wartosc() == obl.KLASYCZNA else 1
        krzywa = krzywe.Krzywa(ramiona=self.ramiona.wartosc(), rodzaj=self.rodzaj_spirali.wartosc(),
                               reflektor=self.reflektor.isChecked(),
                               **{n: pole.wartosc() for n, pole in self.pola_krzywej.items()})
        return obl.Parametry(
            tuple(k.odczytaj() for k in self.pasma[:ile]),
            topologia=self.topologia.wartosc(), szkielet=self.szkielet.wartosc(), krzywa=krzywa,
            rowek_wciety=self.rowek.wartosc() == 1, kanal=self.kanal.isChecked(), znaki=self.znaki.isChecked(),
            prawoskretna=self.polaryzacja.wartosc() == 0, promien_giecia=self.giecie.wartosc(),
            wsporniki=int(self.wsporniki.wartosc()), segmenty=int(self.segmenty.wartosc()),
            **{n: getattr(self, n).wartosc() for n in ("smuklosc", "skret", "drut", "scianka", "rura", "rura_scianka", "luz_drutu",
                                                       "luz_pasowania", "kabel")},
            **{n: pole.wartosc() for n, pole in self.cele.items()})

    def parametry_do_zapisu(self, bez_suwmiarki=False):
        """Antena z panelu razem z wymiarami ze strojenia, jeśli nadal do niej pasują. To ona trafia do pliku JSON."""
        if self.teren.recznie.isChecked() and not bez_suwmiarki:
            return self.odczytaj()
        p = self.odczytaj_bez_suwmiarki()
        d = self.dostrojone
        if d is None or self.klucz != self._klucz_strojenia(obl.normalizuj(p)[0]):
            return p
        if not p.qfh:
            return replace(p, krzywa=d.krzywa)
        pasma = tuple(replace(b, dlugosc=s.dlugosc, rozstrojenie=s.rozstrojenie) for b, s in zip(p.pasma, d.pasma))
        return replace(p, pasma=pasma, smuklosc=d.smuklosc, skret=d.skret, obnizenie=d.obnizenie, obrot=d.obrot)

    def przyjmij_wymiary(self, p):
        """Projekt z pliku ma już wymiary po strojeniu: zapamiętujemy je, żeby budowa nie szukała ich od nowa."""
        policzone = p.qfh and bool(p.pasma[0].dlugosc) and not self.teren.recznie.isChecked()
        self.dostrojone = p if policzone else None
        self.klucz = self._klucz_strojenia(obl.normalizuj(self.odczytaj_bez_suwmiarki())[0]) if policzone else None
        # Jeśli w dokumencie stoi poprzednia antena, panel i model od tej chwili się różnią.
        self.zbudowane = INNY_MODEL if self._projekt_istnieje() else None

    def odczytaj_mechanike(self):
        return self.teren.mechanika(replace(self.mechanika.odczytaj(self.kabel.wartosc()), szablony=self.szablony.isChecked()))

    def odczytaj_swobode(self):
        return strojenie.Swoboda(self.auto_smuklosc.isChecked(), self.auto_skret.isChecked(),
                                 self.srednica_max.wartosc(), self.wysokosc_max.wartosc())

    # --- Liczenie i budowa ---

    def rozpocznij(self):
        try:
            obiekty.przygotuj(self.odczytaj(), self.odczytaj_mechanike())
        except ValueError as blad:      # zła definicja złącza: lepiej powiedzieć teraz niż po minucie liczenia
            self._komunikat(T("■ Sprawdź projekt. {0}").format(blad), "blad")
            return
        p, _ = obl.normalizuj(self.odczytaj())
        self.klucz_w_toku = self._klucz_strojenia(p)
        gotowe = p if self.teren.recznie.isChecked() else self._z_poprzedniego_strojenia(p)
        bez_strojenia = gotowe is not None or (self.kalkulator.isChecked() and p.topologia == obl.KLASYCZNA)
        swoboda = self.odczytaj_swobode()

        def licz(postep):
            wynik = (gotowe or p) if bez_strojenia else strojenie.dostroj(p, swoboda, postep)
            return wynik, raport.oblicz(wynik, postep)
        self.uruchom(licz, T("Sprawdzam wymiary…") if bez_strojenia else T("Szukam wymiarów i sprawdzam je w symulacji…"), self._po_obliczeniach)

    def _klucz_strojenia(self, p):
        """To, od czego zależą wymiary drutu. Zmiana ścianki czy podstawy nie wymaga liczenia od nowa."""
        s = self.odczytaj_swobode()
        return (tuple((round(b.f, 3), round(b.szerokosc, 3), b.przerwa_od, b.przerwa_do) for b in p.pasma),
                p.drut, p.promien_giecia, p.topologia, p.opor, p.swr_cel, p.osiowosc_cel, p.zysk_cel, s,
                None if s.smuklosc else p.smuklosc, None if s.skret else p.skret,
                len(p.pasma) == 2 and p.na_rurze, self.kalkulator.isChecked(), None if p.qfh else self._krzywa_bez_strojonych(p, s),
                # Wymiary z suwmiarki nie są wynikiem strojenia i po wyłączeniu tego trybu nie mogą za taki uchodzić.
                self.teren.recznie.isChecked())

    @staticmethod
    def _krzywa_bez_strojonych(p, swoboda):
        if not swoboda.smuklosc:
            return p.krzywa
        return replace(p.krzywa, **dict.fromkeys(krzywe.STROJONE[p.topologia], 0.0))

    def _z_poprzedniego_strojenia(self, p):
        d = self.dostrojone
        if d is None or self.klucz != self.klucz_w_toku:
            return None
        if not p.qfh:
            return replace(p, krzywa=d.krzywa)
        pasma = tuple(replace(b, dlugosc=s.dlugosc, rozstrojenie=s.rozstrojenie) for b, s in zip(p.pasma, d.pasma))
        p = replace(p, pasma=pasma, smuklosc=d.smuklosc, skret=d.skret, obnizenie=d.obnizenie, obrot=d.obrot)
        # Grubsza ścianka albo inna skala mogą sprawić, że walce przestaną się w siebie mieścić.
        return p if zagniezdzone(p) == zagniezdzone(d) else None

    def _po_obliczeniach(self, wynik):
        p, wyniki = wynik
        policzone = p.pasma[0].dlugosc or not p.qfh
        self.dostrojone, self.klucz = (p, self.klucz_w_toku) if policzone else (None, None)
        self._zbuduj(p, wyniki)

    def _zbuduj(self, p, wyniki):
        self._komunikat(T("Buduję bryły…"), "")
        QtWidgets.QApplication.processEvents()
        m, swoboda = self.odczytaj_mechanike(), self.odczytaj_swobode()
        # D/H i skręt mógł dobrać program, więc uwagi o starych wartościach suwaków byłyby mylące.
        _, uwagi = obl.normalizuj(replace(self.odczytaj(), smuklosc=p.smuklosc, skret=p.skret))
        nowy = not self._projekt_istnieje()
        self.projekt = obiekty.buduj(p, m, swoboda, None if nowy else self.projekt)
        self._przelacz_druty(self.pokaz_druty.isChecked())
        gotowe_p, gotowe_m, uwagi_budowy = obiekty.przygotuj(p, m)
        self.wyniki = wyniki
        self.zakladki.grupa.button(1).setEnabled(True)
        self.strona_wynikow.pokaz(p, wyniki)
        self.rysunki.ustaw(rysunki_edytorow.dla_qfh(self.projekt))
        # Pokazujemy to, co powstało: po przycięciu do zakresu i ułożeniu pasm.
        self.ustaw(p, replace(gotowe_m, stopka=m.stopka), swoboda)
        dobrane, zmienione = obiekty.zmiany(p, m, gotowe_p, gotowe_m)
        tekst, poziom = raport.zloz(gotowe_p, wyniki, uwagi + uwagi_budowy + zmienione, None)
        if dobrane:
            tekst += "<br>" + T("● Dobrane przez program: {0}.").format(", ".join(dobrane))
        self._komunikat(tekst, poziom)
        self.zbudowane = self._stan()
        self.nieaktualne.hide()
        informacje.zapisz(self)
        self.pokaz_calosc(nowy)
        self.karta_wymiarow.zmierz()

    # --- Pliki ---

    def tresc_teorii(self):
        if self.wyniki and self._projekt_istnieje():
            p, _, _ = obiekty.przygotuj(obiekty.odczytaj(self.projekt), obiekty.odczytaj_mechanike(self.projekt))
            return teoria_edytorow.strona_qfh(p, self.wyniki)
        return teoria_edytorow.strona_qfh(obl.normalizuj(self.odczytaj())[0])

    def zapisz_raport(self):
        if self._projekt_istnieje() and not self.wyniki:
            self._komunikat(T("▲ Najpierw kliknij „Zbuduj antenę”, żeby policzyć wyniki."), "uwaga")
            return
        katalog = self._katalog(T("Gdzie zapisać raport?"))
        if katalog:
            self._zapisz_pliki(lambda: self._raport(katalog))

    def _raport(self, katalog):
        return pliki.raport_gnss(self.projekt, self.wyniki, katalog)

    def skladanie(self):
        p, m, _ = obiekty.przygotuj(obiekty.odczytaj(self.projekt), obiekty.odczytaj_mechanike(self.projekt))
        return raport.kolejnosc_skladania(p, m), raport.zasilanie(p)

    def zapisz_serie(self):
        katalog = self._katalog(T("Gdzie zapisać serię długości?"))
        if not katalog:
            return
        p, _, _ = obiekty.przygotuj(obiekty.odczytaj(self.projekt), obiekty.odczytaj_mechanike(self.projekt))
        self.uruchom(lambda postep: pliki.seria(p, katalog, postep), T("Liczę antenę dla długości od -10 do +10%…"),
                     lambda nazwy: self._komunikat(T("● Zapisano: ") + ", ".join(os.path.basename(x) for x in nazwy)
                                                   + T(". To symulacja pomagająca zaplanować próbę, a nie jej wynik."), "ok"))

    def _wczytaj_pomiar(self, i):
        if i >= len(self.wyniki):
            self._komunikat(T("▲ Najpierw kliknij „Zbuduj antenę”: pomiar porównuję z policzoną krzywą SWR."), "uwaga")
            return
        plik, _ = QtWidgets.QFileDialog.getOpenFileName(self, T("Pomiar S11"), os.path.expanduser("~"), "Touchstone (*.s1p *.S1P)")
        if plik:
            self.popraw_z_pomiaru(i, plik)

    def popraw_z_pomiaru(self, i, plik):
        try:
            k = raport.przesuniecie(raport.wczytaj_s1p(plik), self.wyniki[i].skan, self.pasma[i].odczytaj())
        except (ValueError, OSError) as wyjatek:
            self._komunikat(T("▲ Nie skorzystałem z pomiaru: {0}").format(wyjatek), "uwaga")
            return
        skala = self.pasma[i].skala
        stara = skala.wartosc()
        self.pasma[i].ustaw_skale(stara * k)
        self._komunikat(raport.po_polsku(T("● Pomiar leży {0:.1f}% {1} modelu. Skala zmieniona z {2:.4f} na {3:.4f}. Kliknij „Zbuduj antenę”.<br>Pomiar SWR nie potwierdza polaryzacji RHCP.").format(abs(k - 1) * 100, T('powyżej') if k > 1 else T('poniżej'), stara, skala.wartosc())), "ok")

    def _stan(self):
        try:
            return self.odczytaj(), self.odczytaj_mechanike(), self.odczytaj_swobode()
        except ValueError:      # wymiary z suwmiarki, z których nie wynika żadna antena: to też inny stan niż zbudowany
            return None

    def sprawdz_aktualnosc(self):
        """Model w dokumencie odpowiada panelowi tylko do pierwszej zmiany ustawień. Potem mówimy o tym wprost."""
        nieaktualny = self.zbudowane is not None and self._projekt_istnieje() and not self.obliczenia_trwaja and self._stan() != self.zbudowane
        if nieaktualny != self.nieaktualne.isVisibleTo(self):
            self.nieaktualne.setVisible(nieaktualny)
        self.teren.opisz_profil()       # suwaki ustawiane z programu nie zgłaszają zmian, więc opis odświeżamy razem ze znacznikiem
        return nieaktualny

    def otworz(self, projekt):
        """Wczytuje projekt z dokumentu razem z jego wymiarami, żeby dodanie podstawy ich nie zmieniło."""
        self._nowy()
        self.zestawy_gnss.show()
        self.projekt, self.wyniki = projekt, []
        obiekty.odswiez_metal(projekt)
        self.pokaz_druty.setChecked(obiekty.metal_widoczny(projekt))
        p = obiekty.odczytaj(projekt)
        self.ustaw(p, obiekty.odczytaj_mechanike(projekt), obiekty.odczytaj_swobode(projekt))
        informacje.przywroc(self)
        self.rysunki.ustaw(rysunki_edytorow.dla_qfh(projekt))
        policzone = p.pasma[0].dlugosc or not p.qfh
        recznie = self.teren.recznie.isChecked()
        self.kalkulator.setChecked(not policzone and not recznie)
        self.dostrojone = p if policzone else None
        self.klucz = self._klucz_strojenia(obl.normalizuj(self.odczytaj())[0])
        # Dokument zawiera model zbudowany z tych ustawień, więc panel i model są zgodne.
        self.zbudowane = self._stan()


def _otworz_wifi():
    from . import panel_wifi
    panel_wifi.pokaz()


def _otworz_uchwyty():
    from . import panel_uchwytow
    panel_uchwytow.pokaz()


def _otworz_stacje():
    from . import panel_stacji
    panel_stacji.pokaz()


def pokaz(projekt=None):
    return pokaz_panel(Panel, projekt, "Start")
