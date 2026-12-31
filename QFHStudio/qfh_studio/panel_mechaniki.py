"""Mocowanie, wspólne złącze z obudową i wyposażenie. Te same kontrolki dla anten GNSS i Wi-Fi."""
from qfh_studio.jezyk import T, znak

import os
from dataclasses import replace

from . import mechanika as mech
from .karty_projektu import PodgladZlacza
from .konstrukcje.zlacza import GNIAZDA
from .montaz import definicja, gwinty
from .raport import po_polsku
from .widzety import Lista, QtCore, QtWidgets, Sekcja, Suwak, Wzmocnienie, etykieta, guzik

MOCOWANIA = ((mech.BRAK, T("Bez podstawy")), (mech.ZLACZE, T("Złącze Studio: gwint, kołnierz, bagnet")),
             (mech.RURA, T("Głowica obudowy rurowej")),
             (mech.GWINT_ZEWNETRZNY, T("Prosty gwint zewnętrzny")), (mech.GWINT_WEWNETRZNY, T("Prosty gwint wewnętrzny")),
             (mech.OBEJMA, T("Obejma na maszt")), (mech.DWIE_SRUBY, T("Płyta na dwie śruby")),
             (mech.CZTERY_SRUBY, T("Płyta na cztery śruby")), (mech.KROCIEC, T("Gładki króciec")))
ZLACZA = ((definicja.GWINT, T("Gwint z kanałem w osi")), (definicja.KOLNIERZ_2, T("Kołnierz na 2 wkręty")),
          (definicja.KOLNIERZ_4, T("Kołnierz na 4 wkręty")), (definicja.BAGNET, T("Bagnet")), (definicja.OBEJMA, T("Obejma na rurę")))
WKRETY = [(w, T("Wkręt {0:g} × 10 mm, pilot {1:g} mm").format(w, p).replace(".", znak())) for w, (p, *_) in definicja.WKRETY.items()]


class PolaZlacza(QtWidgets.QWidget):
    """Edytor wspólnej definicji złącza. Pokazuje od razu, czy dwie strony dadzą się wykonać."""
    zmieniono = QtCore.Signal()

    def __init__(self):
        super().__init__()
        self.rodzaj = Lista(ZLACZA)
        self.rozmiar = Lista([(n, n) for n in definicja.ROZMIARY])
        self.rozmiar.setToolTip(T("G to gwint rurowy walcowy BSPP. Nie pasuje do stożkowego R/BSPT ani do NPT."))
        self.montaz = Lista(((definicja.NAKRETKA, T("Nakrętka od środka, antena się nie obraca")),
                             (definicja.WKRECANY, T("Wkręcany w ściankę obudowy"))))
        self.uszczelka = Lista(((definicja.TPU, T("Uszczelka z TPU")), (definicja.ORING, "O-ring"), (definicja.BEZ_USZCZELKI, T("Bez uszczelki"))))
        self.wkret = Lista(WKRETY)
        self.listy = {n: getattr(self, n) for n in ("rodzaj", "rozmiar", "montaz", "uszczelka", "wkret")}
        self.pola = {
            "kanal": Suwak(T("Kanał na przewód"), 3, 40, "mm", 1), "kabel": Suwak(T("Średnica przewodu"), 0.8, 11, "mm", 2),
            "scianka": Suwak(T("Ścianka obudowy w miejscu złącza"), 1.2, 12, "mm", 1),
            "zazebienie": Suwak(T("Długość gwintu w ściance"), 6, 40, "mm", 1), "rozstaw": Suwak(T("Rozstaw wkrętów"), 20, 150, "mm", 1),
            "srednica_czopa": Suwak(T("Średnica bagnetu"), 16, 60, "mm", 1), "srednica_rury": Suwak(T("Średnica rury"), 12, 60, "mm", 1),
            "luz_promieniowy": Suwak(T("Luz promieniowy między stronami"), 0.05, 0.8, "mm", 2),
            "luz_osiowy": Suwak(T("Luz osiowy"), 0, 1.5, "mm", 2), "kolnierz": Suwak(T("Średnica kołnierza (0 = dobierz)"), 0, 150, "mm", 1),
            "grubosc_kolnierza": Suwak(T("Grubość kołnierza"), 3, 9, "mm", 1), "przekroj": Suwak(T("Grubość uszczelki"), 1, 4, "mm", 2),
            "sciskanie": Suwak(T("Ściśnięcie uszczelki (0,25 = 25%)"), 0.05, 0.45, "", 2),
            "wtyczka": Suwak(T("Obwiednia wtyczki na przewodzie"), 2, 25, "mm", 1), "promien_giecia": Suwak(T("Promień gięcia przewodu"), 3, 60, "mm", 0)}
        self.dodatkowe = [self.pola[n] for n in ("luz_promieniowy", "luz_osiowy", "kolnierz", "grubosc_kolnierza", "przekroj", "sciskanie",
                                                 "wtyczka", "promien_giecia")]
        self.stan = etykieta("", "stan")
        self.wczytaj = guzik(T("Wczytaj definicję JSON…"), self._wczytaj)
        self.zapisz = guzik(T("Zapisz definicję JSON i STEP…"), self._zapisz)
        pion = QtWidgets.QVBoxLayout(self)
        pion.setContentsMargins(0, 0, 0, 0)
        for k in (self.rodzaj, self.rozmiar, self.montaz, self.uszczelka, self.wkret, *self.pola.values(), self.stan, self.wczytaj, self.zapisz):
            pion.addWidget(k)
        for lista in self.listy.values():
            lista.activated.connect(lambda _: self._po_zmianie())
        for pole in self.pola.values():
            pole.zmieniono.connect(lambda _: self._po_zmianie())
        self.ustaw(definicja.Zlacze())

    def odczytaj(self):
        return definicja.Zlacze(**{n: k.wartosc() for n, k in {**self.listy, **self.pola}.items()})

    def ustaw(self, z):
        for nazwa, kontrolka in {**self.listy, **self.pola}.items():
            kontrolka.ustaw(getattr(z, nazwa))
        self._sprawdz()

    def _po_zmianie(self):
        self._sprawdz()
        self.zmieniono.emit()

    def widoczne(self):
        """Kontrolki, które coś zmieniają przy wybranym rodzaju złącza."""
        z = self.odczytaj()
        gwint, wkrety = z.rodzaj == definicja.GWINT, z.rodzaj in (definicja.KOLNIERZ_2, definicja.KOLNIERZ_4)
        obejma, bez = z.rodzaj == definicja.OBEJMA, z.uszczelka == definicja.BEZ_USZCZELKI
        ukryte = {self.rozmiar: not gwint, self.montaz: not gwint, self.uszczelka: obejma, self.wkret: obejma,
                  self.pola["zazebienie"]: not (gwint and z.montaz == definicja.WKRECANY or obejma), self.pola["rozstaw"]: not wkrety,
                  self.pola["srednica_czopa"]: z.rodzaj != definicja.BAGNET, self.pola["srednica_rury"]: not obejma,
                  self.pola["kolnierz"]: obejma, self.pola["grubosc_kolnierza"]: obejma, self.pola["luz_osiowy"]: z.rodzaj != definicja.BAGNET,
                  self.pola["przekroj"]: bez or obejma, self.pola["sciskanie"]: bez or obejma}
        return {k: not ukryte.get(k, False) for k in (*self.listy.values(), *self.pola.values())}

    def _sprawdz(self):
        bledy, ostrzezenia = definicja.uwagi(self.odczytaj())
        wiersze = [f"■ {b}" for b in bledy] + [f"▲ {o}" for o in ostrzezenia]
        self.stan.setText(po_polsku("<br>".join(wiersze)) or T("● Złącze da się wykonać. Luz potwierdź próbką obu stron."))
        self.stan.setProperty("poziom", "blad" if bledy else "uwaga" if ostrzezenia else "ok")
        self.stan.style().unpolish(self.stan)
        self.stan.style().polish(self.stan)

    def _wczytaj(self):
        plik, _ = QtWidgets.QFileDialog.getOpenFileName(self, T("Definicja złącza"), os.path.expanduser("~"), T("Definicja złącza (*.json)"))
        if plik:
            self.wczytaj_plik(plik)

    def wczytaj_plik(self, plik):
        from . import gniazdo
        try:
            z = gniazdo.wczytaj_interfejs(plik)
        except (definicja.BladDefinicji, OSError) as blad:
            self.stan.setText(T("■ Nie wczytano pliku. {0}").format(blad))
            return
        self.ustaw(z)
        self.zmieniono.emit()

    def _zapisz(self):
        katalog = QtWidgets.QFileDialog.getExistingDirectory(self, T("Gdzie zapisać definicję?"), os.path.expanduser("~"))
        if katalog:
            self.zapisz_do(katalog)

    def zapisz_do(self, katalog):
        from . import gniazdo
        try:
            pliki = gniazdo.zapisz_interfejs(self.odczytaj(), katalog)
        except (definicja.BladDefinicji, OSError) as blad:
            self.stan.setText(T("■ Nie zapisano. {0}").format(blad))
            return []
        self.stan.setText(T("● Zapisano: ") + ", ".join(os.path.basename(x) for x in pliki))
        return pliki


W_MOCOWANIU, W_PUSZCE = "mocowanie", "puszka"
MIEJSCA_GNIAZDA = ((W_PUSZCE, T("Z boku, w puszce pod anteną")), (W_MOCOWANIU, T("Bez gniazda, kabel wychodzi przez mocowanie")))


class SekcjaZlacza(Sekcja):
    """Rodzaj gniazda, jego miejsce i podgląd. Gniazdo w głowicy (anteny Wi-Fi) ma stałe miejsce."""
    zmieniono = QtCore.Signal()

    def __init__(self):
        super().__init__(T("Złącze i zasilanie"), True)
        self.miejsce = Lista(MIEJSCA_GNIAZDA)
        self.miejsce.setToolTip(T("Puszka z gniazdem powstaje pod anteną i łączy się z wybranym mocowaniem. Bez gniazda kabel idzie dalej, np. do wnętrza obudowy."))
        self.typ = Lista([(k, T(g.nazwa)) for k, g in GNIAZDA.items()])
        self.typ.setToolTip(T("Wybrane gniazdo pojawi się w modelu, na rysunkach i w otworach."))
        self.opis_miejsca, self.opis_typu = etykieta(T("Miejsce złącza"), "opis"), etykieta(T("Rodzaj złącza"), "opis")
        self.podglad = PodgladZlacza()
        self.w_glowicy = ""
        self.dodaj(self.opis_miejsca, self.miejsce, self.opis_typu, self.typ, self.podglad)
        for lista in (self.miejsce, self.typ):
            lista.currentIndexChanged.connect(lambda _: self.zmieniono.emit())

    @property
    def w_puszce(self):
        return not self.w_glowicy and self.miejsce.wartosc() == W_PUSZCE

    def pokaz_zalezne(self):
        for kontrolka in (self.opis_miejsca, self.miejsce):
            kontrolka.setVisible(not self.w_glowicy)
        for kontrolka in (self.opis_typu, self.typ):
            kontrolka.setVisible(self.w_puszce)
        self.podglad.pokaz(GNIAZDA.get(self.w_glowicy or (self.typ.wartosc() if self.w_puszce else "")))


class PolaMechaniki(QtWidgets.QWidget):
    """`wifi` ukrywa to, czego anteny Wi-Fi nie mają: stopkę walca i komorę LNA."""
    zmieniono = QtCore.Signal()
    wzmocniono = QtCore.Signal(int)     # stopień; panel anteny pogrubia wtedy także jej szkielet

    def __init__(self, wifi=False):
        super().__init__()
        self.wifi = wifi
        self.z_rury = {"rura": "", "odwrocona": False}     # ustala obudowa rurowa, tu tylko przechodzą dalej
        pion = QtWidgets.QVBoxLayout(self)
        pion.setContentsMargins(0, 0, 0, 0)
        pion.setSpacing(6)
        self.zlacze_anteny = SekcjaZlacza()
        self.zlacze_anteny.zmieniono.connect(self.zmieniono)
        self.sekcje = self.zlacze_anteny, self._sekcja_mocowania(), self._sekcja_wyposazenia()
        for sekcja in self.sekcje:
            pion.addWidget(sekcja)
        self.dodatkowe = [*self.zlacze.dodatkowe, self.pola_mocowania["luz_gwintu"], self.pola_wyposazenia["oslona_zapas"], self.probka]

    def _sekcja_mocowania(self):
        sekcja = Sekcja(T("Mocowanie"))
        self.mocowanie = Lista(MOCOWANIA)
        self.gwint = Lista([(n, T("{0}  (Ø {1:g}, skok {2:.3f} mm)").format(n, g.srednica, g.skok).replace(".", znak()))
                            for n, g in gwinty.GWINTY.items()] + [("wlasny", T("Własny metryczny"))])
        self.gwint.setToolTip(T("G to gwint rurowy walcowy BSPP. Nie pasuje do stożkowego R/BSPT ani do NPT."))
        for lista in (self.mocowanie, self.gwint):
            lista.currentIndexChanged.connect(lambda _: self.zmieniono.emit())
        self.rura_masztu = Lista([(d, f"{T(n)}  (Ø {d:g} mm)".replace(".", znak())) for n, d in mech.RURY.items()]
                                 + [(None, T("Własna średnica"))])
        self.rura_masztu.activated.connect(self._wybierz_rure)
        self.sruba = Lista([(s, T("Śruba M{0}").format(s)) for s in mech.SRUBY])
        self.stopka = QtWidgets.QCheckBox(T("Przedłużona stopka anteny"))
        self.stopka.setToolTip(T("Odznacz, żeby zrobić podstawę do pełnego walca, który już wydrukowałeś bez stopki."))
        self.wylot_boczny = QtWidgets.QCheckBox(T("Boczny wylot kabla"))
        self.probka = QtWidgets.QCheckBox(T("Próbka do sprawdzenia pasowania"))
        self.probka.setToolTip(T("Dla złącza Studio drukuje obie strony, dla prostego gwintu krótki odcinek."))
        self.pola_mocowania = {
            "gwint_srednica": Suwak(T("Średnica gwintu"), 6, 120, "mm", 2), "gwint_skok": Suwak(T("Skok gwintu"), 0.5, 6, "mm", 2),
            "luz_gwintu": Suwak(T("Luz gwintu (na średnicy)"), 0, 1, "mm", 2),
            "srednica_rury": Suwak(T("Średnica rury albo króćca"), 8, 120, "mm", 1),
            "dlugosc": Suwak(T("Długość mocowania"), 6, 120, "mm", 0), "rozstaw": Suwak(T("Rozstaw śrub"), 20, 300, "mm", 0),
            "grubosc": Suwak(T("Grubość płyty albo obejmy"), 3, 20, "mm", 1)}
        self.zlacze = PolaZlacza()
        self.zlacze.zmieniono.connect(self.zmieniono)
        sekcja.dodaj(Wzmocnienie(self.wzmocnij), self.mocowanie, self.stopka, self.gwint, self.rura_masztu, self.sruba, *self.pola_mocowania.values(),
                     self.wylot_boczny, self.zlacze, self.probka)
        return sekcja

    def wzmocnij(self, stopien):
        self.pola_mocowania["grubosc"].ustaw((5.0, 7.0, 10.0)[stopien])
        self.pola_wyposazenia["oslona_scianka"].ustaw((1.6, 2.4, 3.2)[stopien])
        self.sruba.ustaw((5, 6, 6)[stopien])
        if self.mocowanie.wartosc() in (mech.OBEJMA, mech.KROCIEC):
            # Długość gwintu zostaje, bo musi pasować do obudowy.
            self.pola_mocowania["dlugosc"].ustaw((16, 26, 36)[stopien])
        self.wzmocniono.emit(stopien)
        self.zmieniono.emit()

    def _sekcja_wyposazenia(self):
        sekcja = Sekcja(T("Osłona i wyposażenie"))
        self.wyposazenie = {nazwa: QtWidgets.QCheckBox(opis) for nazwa, opis in (
            ("oslona", T("Osłona pogodowa")), ("uszczelka", T("Rowek uszczelniający (profil zależy od wzmocnienia)")),
            ("odplyw", T("Otwory odpływowe")), ("wentylacja", T("Otwory wentylacyjne u dołu osłony")), ("komora", T("Komora na wzmacniacz LNA")),
            ("zacisk", T("Zacisk odciążający kabel")))}
        self.oslona_ksztalt = Lista(((mech.OSLONA_WALEC, "Walec"), (mech.OSLONA_OSTROLUK, T("Ostrołuk")), (mech.OSLONA_KOPULA, T("Kopuła")), (mech.OSLONA_STOZEK, T("Stożek"))))
        self.oslona_mocowanie = Lista(((mech.NA_WKRETY, T("Wkręty (zalecane)")), (mech.NA_GWINT, T("Gwint")), (mech.NA_BAGNET, T("Bagnet")),
                                       (mech.NA_ZATRZASK, T("Zatrzaski"))))
        self.pola_wyposazenia = {
            "oslona_scianka": Suwak(T("Ścianka osłony"), 0.8, 5, "mm", 1), "oslona_luz": Suwak(T("Odstęp osłony od drutu"), 0.5, 20, "mm", 1),
            "oslona_zapas": Suwak(T("Dodatkowa wysokość osłony"), 0, 60, "mm", 0),
            "plytka_dlugosc": Suwak(T("Długość płytki"), 10, 120, "mm", 1), "plytka_szerokosc": Suwak(T("Szerokość płytki"), 10, 120, "mm", 1),
            "komora_wysokosc": Suwak(T("Wysokość komory"), 8, 80, "mm", 0)}
        self.wplyw_oslony = etykieta(T("Plastik osłony przesuwa rezonans w dół. Tego wpływu program nie liczy: zmierz SWR z osłoną i bez."), "opis")
        w, q = self.wyposazenie, self.pola_wyposazenia
        sekcja.dodaj(w["oslona"], self.oslona_ksztalt, self.oslona_mocowanie, q["oslona_scianka"], q["oslona_luz"], q["oslona_zapas"],
                     w["uszczelka"], w["odplyw"], w["wentylacja"], self.wplyw_oslony, w["komora"], q["plytka_dlugosc"], q["plytka_szerokosc"],
                     q["komora_wysokosc"], w["zacisk"])
        for pole in w.values():
            pole.toggled.connect(lambda _: self.zmieniono.emit())
        w["oslona"].toggled.connect(self._pierwszy_odstep)
        return sekcja

    def _pierwszy_odstep(self, tak):
        # 2 mm to stara wartość domyślna; drut tuż przy plastiku rozstraja antenę bardziej niż to konieczne.
        if tak and self.pola_wyposazenia["oslona_luz"].wartosc() == mech.Mechanika().oslona_luz:
            self.pola_wyposazenia["oslona_luz"].ustaw(8.0)

    def _wybierz_rure(self, _):
        if self.rura_masztu.wartosc():
            self.pola_mocowania["srednica_rury"].ustaw(self.rura_masztu.wartosc())

    def pokaz_zalezne(self):
        rodzaj, pola = self.mocowanie.wartosc(), self.pola_mocowania
        gwintowane = rodzaj in (mech.GWINT_ZEWNETRZNY, mech.GWINT_WEWNETRZNY)
        na_sruby = rodzaj in (mech.DWIE_SRUBY, mech.CZTERY_SRUBY)
        na_rurze = rodzaj in (mech.OBEJMA, mech.KROCIEC)
        wlasny = gwintowane and self.gwint.wartosc() == "wlasny"
        oslona, komora = (self.wyposazenie[n].isChecked() for n in ("oslona", "komora"))
        w, q = self.wyposazenie, self.pola_wyposazenia
        for kontrolka, widoczna in (
                (self.stopka, rodzaj != mech.BRAK and not self.wifi), (self.gwint, gwintowane),
                (self.probka, gwintowane or rodzaj == mech.ZLACZE), (self.zlacze, rodzaj == mech.ZLACZE), (self.rura_masztu, na_rurze),
                (self.sruba, na_sruby or rodzaj == mech.OBEJMA), (self.wylot_boczny, na_sruby),
                (pola["gwint_srednica"], wlasny), (pola["gwint_skok"], wlasny), (pola["luz_gwintu"], gwintowane),
                (pola["srednica_rury"], na_rurze), (pola["dlugosc"], gwintowane or na_rurze), (pola["rozstaw"], na_sruby),
                (pola["grubosc"], na_sruby or rodzaj == mech.OBEJMA), *self.zlacze.widoczne().items(),
                *((k, oslona) for k in (self.oslona_ksztalt, self.oslona_mocowanie, q["oslona_scianka"], q["oslona_luz"],
                                        q["oslona_zapas"], w["uszczelka"], w["wentylacja"], self.wplyw_oslony)),
                (w["komora"], not self.wifi), *((k, komora) for k in (q["plytka_dlugosc"], q["plytka_szerokosc"], q["komora_wysokosc"]))):
            kontrolka.setVisible(widoczna)
        self.zlacze_anteny.pokaz_zalezne()

    def ustaw(self, m):
        self.z_rury = {nazwa: getattr(m, nazwa) for nazwa in self.z_rury}
        for nazwa, pole in {**self.pola_mocowania, **self.pola_wyposazenia}.items():
            pole.ustaw(getattr(m, nazwa))
        for nazwa in ("mocowanie", "gwint", "sruba", "oslona_ksztalt", "oslona_mocowanie"):
            getattr(self, nazwa).ustaw(getattr(m, nazwa))
        for nazwa in ("stopka", "wylot_boczny", "probka"):
            getattr(self, nazwa).setChecked(getattr(m, nazwa))
        for nazwa, pole in self.wyposazenie.items():
            pole.blockSignals(True)     # wczytany odstęp osłony ma zostać taki, jaki był w projekcie
            # Komora bez słupków to sama puszka na gniazdo, a tę wybiera się w sekcji ze złączem.
            pole.setChecked(m.komora and m.slupki if nazwa == "komora" else getattr(m, nazwa))
            pole.blockSignals(False)
        self.zlacze_anteny.miejsce.ustaw(W_PUSZCE if m.komora and m.gniazdo_sma else W_MOCOWANIU)
        self.zlacze_anteny.typ.ustaw(m.gniazdo_typ)
        self.rura_masztu.ustaw(m.srednica_rury if m.srednica_rury in mech.RURY.values() else None)
        self.zlacze.ustaw(mech.definicja_zlacza(m))

    def _puszka(self):
        """Komora LNA i puszka na gniazdo to ta sama część: raz ze słupkami pod płytkę, raz bez nich."""
        lna, puszka = self.wyposazenie["komora"].isChecked(), self.zlacze_anteny.w_puszce
        return {"komora": lna or puszka, "gniazdo_sma": puszka, "slupki": lna or not puszka, "gniazdo_typ": self.zlacze_anteny.typ.wartosc()}

    def odczytaj(self, kabel):
        """`kabel`: średnica przewodu anteny; złącze musi go przepuścić."""
        z = self.zlacze.odczytaj()
        z = replace(z, kabel=max(z.kabel, kabel))
        zlacze = definicja.do_json(z) if self.mocowanie.wartosc() == mech.ZLACZE else ""
        return mech.Mechanika(
            zlacze=zlacze, **self.z_rury, **{n: getattr(self, n).wartosc() for n in ("mocowanie", "gwint", "sruba", "oslona_ksztalt", "oslona_mocowanie")},
            **{n: getattr(self, n).isChecked() for n in ("stopka", "wylot_boczny", "probka")},
            **{**{n: pole.isChecked() for n, pole in self.wyposazenie.items()}, **self._puszka()},
            **{n: pole.wartosc() for n, pole in {**self.pola_mocowania, **self.pola_wyposazenia}.items()})
