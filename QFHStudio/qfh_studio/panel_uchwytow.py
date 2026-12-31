"""Panel uchwytów SMA i kanałów na przewód. Działa bez projektu anteny."""
from qfh_studio.jezyk import T, znak

from dataclasses import replace

import FreeCAD as App
import FreeCADGui as Gui

from . import gniazdo, obiekty, obiekty_uchwytow, uchwyty as uch
from .montaz.definicja import WKRETY
from .panel_bazowy import PanelBazowy, pokaz_panel
from .widzety import Lista, QtWidgets, Sekcja, Suwak, Wybor, Wzmocnienie, etykieta, guzik

UCHWYT, KANAL = 0, 1


class PanelUchwytow(PanelBazowy):
    NAZWA, TYTUL = "QFHStudioUchwyty", T("Uchwyty")
    WSTEP = T("Wybierz złącze, zmierz je i kliknij „Utwórz”.")

    def __init__(self, okno):
        super().__init__(okno)
        self.ustawienia = QtWidgets.QWidget()
        uklad = QtWidgets.QVBoxLayout(self.ustawienia)
        uklad.setSpacing(6)
        self.co = Wybor((T("Uchwyt SMA"), T("Kanał na przewód")))
        self.co.ustaw(UCHWYT)
        self.co.zmieniono.connect(lambda _: self.pokaz_zalezne())
        self.sekcje = {UCHWYT: self._sekcje_uchwytu(), KANAL: self._sekcje_kanalu()}
        for k in (self.przelacznik_trybu(), self.co, *self.sekcje[UCHWYT], *self.sekcje[KANAL], self._sekcja_polozenia()):
            uklad.addWidget(k)
        uklad.addStretch(1)
        calosc = QtWidgets.QWidget()
        pion = QtWidgets.QVBoxLayout(calosc)
        pion.setContentsMargins(6, 6, 0, 0)
        pion.addWidget(self.przewijana(self.ustawienia), 1)
        pion.addWidget(self.stopka(T("Utwórz")))
        self.pokaz_druty.setText(T("Pokaż złącze i przewód w podglądzie"))
        self.setWidget(calosc)
        self.setMinimumWidth(430)
        q, t = self.pola, self.pola_kanalu
        self.dodatkowe = [q[n] for n in ("luz", "na_plasko", "otwor", "wokol_pilota", "zapas_czubka", "margines_dna", "pilot", "przelot", "leb",
                                         "pokrywa", "dlugosc_wkreta", "podstawa", "os_nad_plytka")] + [t[n] for n in ("luz", "przelot", "leb", "odstep")]
        self.ustaw(uch.Uchwyt())
        self._ustaw_kanal(uch.Kanal())

    def _sekcje_uchwytu(self):
        glowna, wymiary, wkrety = Sekcja(T("Złącze i konstrukcja"), True), Sekcja(T("Wymiary")), Sekcja(T("Wkręty"))
        self.zlacze = Lista([(n, z.nazwa) for n, z in uch.ZLACZA.items()] + [(uch.WLASNE, T("Własne wymiary"))])
        self.zlacze.activated.connect(self._wybierz_zlacze)
        self.zrodlo = etykieta("", "opis")
        self.styk = Wybor(("SMA", "RP-SMA"))
        self.konstrukcja, self.tyl = Lista(tuple(uch.KONSTRUKCJE.items())), Lista(tuple(uch.TYLY.items()))
        for lista in (self.konstrukcja, self.tyl):
            lista.activated.connect(lambda _: self.pokaz_zalezne())
        self.wybory = {n: QtWidgets.QCheckBox(opis) for n, opis in (
            ("zawleczka", T("Zawleczka blokująca złącze")), ("zebra", T("Żebra wspornika")), ("odciazenie", T("Siodełko na opaskę zaciskową")),
            ("uszy", T("Uszy na wkręty do obudowy")), ("probka", T("Próbka pasowania")))}
        self.pola = {
            "kolnierz_x": Suwak(T("Szerokość kołnierza"), 3, 40, "mm", 2), "kolnierz_z": Suwak(T("Wysokość kołnierza"), 3, 40, "mm", 2),
            "grubosc": Suwak(T("Grubość kołnierza"), 0.5, 10, "mm", 2), "gwint": Suwak(T("Średnica gwintu albo korpusu z przodu"), 3, 20, "mm", 2),
            "na_plasko": Suwak(T("Otwór D: wymiar na płasko (0 = okrągły)"), 0, 20, "mm", 2),
            "rozstaw_x": Suwak(T("Rozstaw otworów w poziomie"), 0, 40, "mm", 2), "rozstaw_z": Suwak(T("Rozstaw otworów w pionie (0 = dwa)"), 0, 40, "mm", 2),
            "otwor": Suwak(T("Otwory w kołnierzu"), 1, 6, "mm", 2), "kabel": Suwak(T("Średnica przewodu"), 0.8, 11, "mm", 2),
            "plytka_szerokosc": Suwak(T("Szerokość płytki"), 8, 100, "mm", 1), "plytka_dlugosc": Suwak(T("Długość płytki"), 5, 150, "mm", 1),
            "plytka_grubosc": Suwak(T("Grubość płytki"), 0.6, 3.2, "mm", 2), "os_nad_plytka": Suwak(T("Oś złącza nad płytką"), 0, 3, "mm", 2),
            "kat": Suwak(T("Pochylenie złącza w górę"), 0, 60, "°", 0), "podwyzszenie": Suwak(T("Plastik pod złączem"), 0, 60, "mm", 1),
            "luz": Suwak(T("Luz na stronę"), 0.05, 1, "mm", 2), "scianka": Suwak(T("Ścianka"), 1.6, 8, "mm", 1), "podstawa": Suwak(T("Grubość podstawy"), 2, 10, "mm", 1),
            "dlugosc_wkreta": Suwak(T("Długość wkręta"), 6, 25, "mm", 0), "pilot": Suwak(T("Otwór pilotujący"), 1, 4, "mm", 2),
            "przelot": Suwak(T("Otwór przelotowy"), 1.5, 6, "mm", 2), "leb": Suwak(T("Średnica łba"), 2, 12, "mm", 1),
            "wokol_pilota": Suwak(T("Ścianka słupka wokół pilota"), 1, 5, "mm", 1), "pokrywa": Suwak(T("Grubość pokrywy"), 2, 6, "mm", 1),
            "zapas_czubka": Suwak(T("Zapas za końcem wkręta"), 0, 3, "mm", 1), "margines_dna": Suwak(T("Dno pod otworem"), 0.8, 5, "mm", 1)}
        w, q = self.wybory, self.pola
        glowna.dodaj(Wzmocnienie(self._wzmocnij), self.zlacze, self.zrodlo, self.styk, self.konstrukcja, etykieta(T("Za złączem"), "opis"), self.tyl, *w.values())
        kolnierz = ("kolnierz_x", "kolnierz_z", "grubosc", "gwint")
        self.wkret = Lista([(d, T("Wkręt {0:g} mm").format(d).replace(".", znak())) for d in WKRETY])
        self.wkret.activated.connect(lambda _: self._wybierz_wkret())
        w_srubach = ("dlugosc_wkreta", "pilot", "przelot", "leb", "wokol_pilota", "pokrywa", "zapas_czubka", "margines_dna")
        wymiary.dodaj(*(q[n] for n in q if n not in w_srubach))
        for nazwa in kolnierz:
            q[nazwa].zmieniono.connect(lambda _: self._wlasne_wymiary())
        wkrety.dodaj(self.wkret, etykieta(T("Pilot 1,8 mm pod wkręt 2 mm sprawdził się w praktyce. 2,4 i 2,7 mm to propozycje: "
                                          "sprawdź je najpierw próbką."), "opis"), *(q[n] for n in w_srubach))
        return glowna, wymiary, wkrety

    def _wzmocnij(self, stopien):
        for nazwa, grubosci in (("scianka", (3.0, 4.5, 6.0)), ("podstawa", (3.0, 4.5, 6.0)), ("pokrywa", (3.0, 4.0, 5.0)), ("wokol_pilota", (1.6, 2.4, 3.2))):
            self.pola[nazwa].ustaw(grubosci[stopien])

    def _wzmocnij_kanal(self, stopien):
        self.pola_kanalu["scianka"].ustaw((1.6, 2.4, 3.2)[stopien])

    def _sekcje_kanalu(self):
        sekcja = Sekcja(T("Trasa i przekrój"), True)
        self.punkty = QtWidgets.QPlainTextEdit()
        self.punkty.setMaximumHeight(80)
        self.punkty.setToolTip(T("Jeden punkt w wierszu: x y albo x y z, w milimetrach."))
        self.automat = QtWidgets.QCheckBox(T("Sam znajdź drogę między pierwszym a ostatnim punktem"))
        self.automat.setToolTip(T("Zaznacz w widoku bryły, które kanał ma ominąć. Szuka tras z najwyżej dwoma załamaniami."))
        self.przekroj = Lista(tuple(uch.PRZEKROJE.items()))
        self.przekroj.activated.connect(lambda _: self.pokaz_zalezne())
        self.wybory_kanalu = {"odciazenie": QtWidgets.QCheckBox(T("Miejsca na opaski przy końcach")), "uszy": QtWidgets.QCheckBox(T("Uszy na wkręty 2 mm"))}
        self.pola_kanalu = {
            "kabel": Suwak(T("Średnica przewodu"), 0.8, 11, "mm", 2), "promien": Suwak(T("Najmniejszy promień gięcia"), 3, 80, "mm", 1),
            "scianka": Suwak(T("Ścianka"), 0.8, 5, "mm", 1), "luz": Suwak(T("Luz na stronę"), 0, 1.5, "mm", 2),
            "przelot": Suwak(T("Otwór przelotowy"), 1.5, 6, "mm", 2), "leb": Suwak(T("Średnica łba"), 2, 12, "mm", 1),
            "odstep": Suwak(T("Odstęp od omijanych brył"), 0, 10, "mm", 1)}
        self.dlugosc = etykieta("", "opis")
        self.punkty.textChanged.connect(self._pokaz_dlugosc)
        self.pola_kanalu["promien"].zmieniono.connect(lambda _: self._pokaz_dlugosc())
        sekcja.dodaj(Wzmocnienie(self._wzmocnij_kanal), etykieta(T("Punkty trasy [mm], jeden w wierszu"), "opis"), self.punkty,
                     guzik(T("Dodaj zaznaczone punkty modelu"), self._dodaj_punkty), self.automat, self.dlugosc, self.przekroj,
                     *self.pola_kanalu.values(), *self.wybory_kanalu.values())
        return (sekcja,)

    def _sekcja_polozenia(self):
        sekcja = Sekcja(T("Położenie"))
        self.osie = {n: Suwak(f"{n}", -500, 500, "mm", 2) for n in "XYZ"}
        self.katy = {n: Suwak(T("Obrót wokół {0}").format(n), -180, 180, "°", 1) for n in "XYZ"}
        for pole in (*self.osie.values(), *self.katy.values()):
            pole.ustaw(0)
        sekcja.dodaj(guzik(T("Ustaw na zaznaczonej ścianie"), self._na_scianie), *self.osie.values(), *self.katy.values(),
                     guzik(T("Sprawdź kolizje z zaznaczonymi bryłami"), self._sprawdz_kolizje),
                     guzik(T("Połącz w jedną bryłę z zaznaczoną"), self._polacz))
        return sekcja

    # --- Zależności ---

    def pokaz_zalezne(self):
        ktore = self.co.wartosc()
        for klucz, sekcje in self.sekcje.items():
            for sekcja in sekcje:
                sekcja.setVisible(klucz == ktore)
        konstrukcja, tyl, q = self.konstrukcja.wartosc(), self.tyl.wartosc(), self.pola
        kieszen, dzielony, kolnierz = konstrukcja in uch.KIESZENIOWE, konstrukcja == uch.DZIELONY, konstrukcja == uch.KOLNIERZ
        plytka = kieszen and tyl != uch.PRZEWOD
        widoczne = {**dict.fromkeys(q, True), **dict.fromkeys(("plytka_szerokosc", "plytka_dlugosc", "plytka_grubosc", "os_nad_plytka"), plytka),
                    **dict.fromkeys(("rozstaw_x", "rozstaw_z", "otwor"), kolnierz), "kabel": not plytka, "na_plasko": not kieszen,
                    **dict.fromkeys(("pokrywa", "wokol_pilota", "zapas_czubka", "margines_dna", "dlugosc_wkreta", "pilot"), dzielony)}
        for nazwa, tak in widoczne.items():
            q[nazwa].setVisible(tak)
        self.tyl.setVisible(kieszen)
        w = self.wybory
        w["zawleczka"].setVisible(konstrukcja in (uch.OD_GORY, uch.Z_BOKU))
        w["zebra"].setVisible(not kieszen)
        w["odciazenie"].setVisible(not plytka)
        for nazwa in ("luz", "przelot", "leb", "odstep"):
            self.pola_kanalu[nazwa].show()
        z = uch.ZLACZA.get(self.zlacze.wartosc())
        self.zrodlo.setText(z.zrodlo if z else T("Wymiary z twojego pomiaru."))
        self.ukryj_dodatkowe()

    def _wybierz_zlacze(self, _):
        self.ustaw(uch.dla_zlacza(self.odczytaj(), self.zlacze.wartosc()))

    def _wlasne_wymiary(self):
        # Grubość zawsze trzeba zmierzyć, więc jej poprawka nie zmienia nazwy złącza.
        z = uch.ZLACZA.get(self.zlacze.wartosc())
        if z and any(abs(self.pola[n].wartosc() - getattr(z, n)) > 0.5 for n in ("kolnierz_x", "kolnierz_z", "gwint")):
            self.zlacze.ustaw(uch.WLASNE)
            self.pokaz_zalezne()

    def _wybierz_wkret(self):
        self.ustaw(uch.dla_wkreta(self.odczytaj(), self.wkret.wartosc()))

    # --- Ustawienia <-> parametry ---

    def odczytaj(self):
        return uch.Uchwyt(zlacze=self.zlacze.wartosc(), rp_sma=self.styk.wartosc() == 1, konstrukcja=self.konstrukcja.wartosc(), tyl=self.tyl.wartosc(),
                          wkret=self.wkret.wartosc(), **{n: k.wartosc() for n, k in self.pola.items()},
                          **{n: k.isChecked() for n, k in self.wybory.items()})

    def ustaw(self, u):
        for nazwa in ("zlacze", "konstrukcja", "tyl", "wkret"):
            getattr(self, nazwa).ustaw(getattr(u, nazwa))
        self.styk.ustaw(int(u.rp_sma))
        for nazwa, pole in self.pola.items():
            pole.ustaw(getattr(u, nazwa))
        for nazwa, pole in self.wybory.items():
            pole.setChecked(getattr(u, nazwa))
        self.pokaz_zalezne()

    def odczytaj_kanal(self):
        return uch.Kanal(punkty=self.punkty.toPlainText(), automat=self.automat.isChecked(), przekroj=self.przekroj.wartosc(),
                         **{n: k.wartosc() for n, k in self.pola_kanalu.items()}, **{n: k.isChecked() for n, k in self.wybory_kanalu.items()})

    def _ustaw_kanal(self, k):
        self.punkty.setPlainText(k.punkty.replace("; ", "\n"))
        self.automat.setChecked(k.automat)
        self.przekroj.ustaw(k.przekroj)
        for nazwa, pole in self.pola_kanalu.items():
            pole.ustaw(getattr(k, nazwa))
        for nazwa, pole in self.wybory_kanalu.items():
            pole.setChecked(getattr(k, nazwa))

    def _pokaz_dlugosc(self):
        try:
            punkty = uch.czytaj_punkty(self.punkty.toPlainText())
            self.dlugosc.setText(T("Przewód w kanale: {0:.1f} mm").format(uch.dlugosc_trasy(punkty, self.pola_kanalu['promien'].wartosc())).replace(".", znak()))
        except ValueError as blad:
            self.dlugosc.setText(f"▲ {blad}")

    def _dodaj_punkty(self):
        """Wierzchołki zaznaczone w modelu, przeliczone na układ kanału."""
        odwrotne = self.polozenie().inverse()
        nowe = [odwrotne.multVec(p.Point) for s in Gui.Selection.getSelectionEx("", 0) for p in s.SubObjects if p.ShapeType == "Vertex"]
        if not nowe:
            self._komunikat(T("▲ Zaznacz w widoku wierzchołki, przez które ma iść przewód."), "uwaga")
            return
        self.punkty.appendPlainText("\n".join(uch.zapisz_punkty([tuple(p)] * 2).split("; ")[0] for p in nowe))

    def polozenie(self):
        miejsce = App.Vector(*(self.osie[n].wartosc() for n in "XYZ"))
        return App.Placement(miejsce, App.Rotation(self.katy["Z"].wartosc(), self.katy["Y"].wartosc(), self.katy["X"].wartosc()))

    def ustaw_polozenie(self, p):
        for nazwa, x in zip("XYZ", p.Base):
            self.osie[nazwa].ustaw(x)
        for nazwa, x in zip("ZYX", p.Rotation.toEuler()):
            self.katy[nazwa].ustaw(x)

    # --- Akcje ---

    def rozpocznij(self):
        dane = self.odczytaj() if self.co.wartosc() == UCHWYT else self.odczytaj_kanal()
        przeszkody = [s.Object for s in Gui.Selection.getSelectionEx("", 0)] if isinstance(dane, uch.Kanal) and dane.automat else []
        # Dla uchwytu i kanału osobne projekty: zmiana rodzaju nie może przerobić gotowego obiektu.
        ten_sam = self._projekt_istnieje() and obiekty_uchwytow.jest_kanalem(self.projekt) == isinstance(dane, uch.Kanal)
        try:
            self.projekt, uwagi = obiekty_uchwytow.buduj(dane, self.polozenie(), self.projekt if ten_sam else None, przeszkody)
        except (ValueError, RuntimeError) as blad:
            self.zglos(T("Nie utworzono części"), blad)
            return
        self._przelacz_druty(self.pokaz_druty.isChecked())
        if isinstance(dane, uch.Kanal):
            self._ustaw_kanal(replace(obiekty_uchwytow.odczytaj(self.projekt), automat=dane.automat))
        else:
            self.ustaw(obiekty_uchwytow.odczytaj(self.projekt))
        self.zbuduj.setText(T("Zastosuj zmiany"))
        lista = ", ".join(c.Label for c in obiekty.drukowane(self.projekt))
        self._komunikat("<br>".join([T("● Gotowe do druku: {0}").format(lista)] + [f"▲ {u}" for u in uwagi]), "uwaga" if uwagi else "ok")
        self.pokaz_calosc(not ten_sam)

    def _nowy(self):
        super()._nowy()
        self.zbuduj.setText(T("Utwórz"))

    def _na_scianie(self):
        sciany = [f for s in Gui.Selection.getSelectionEx("", 0) for f in s.SubObjects if f.ShapeType == "Face"]
        try:
            if len(sciany) != 1:
                raise ValueError(T("Zaznacz jedną płaską ścianę."))
            self.ustaw_polozenie(gniazdo.styk_na_scianie(sciany[0]))
        except ValueError as blad:
            self._komunikat(f"▲ {blad}", "uwaga")
            return
        if self._projekt_istnieje():
            self.rozpocznij()

    def _inne_bryly(self):
        wlasne = set(obiekty.czesci(self.projekt)) if self._projekt_istnieje() else set()
        return [s.Object for s in Gui.Selection.getSelectionEx("", 0) if s.Object not in wlasne]

    def _sprawdz_kolizje(self):
        inne = self._inne_bryly()
        if not self._projekt_istnieje() or not inne:
            self._komunikat(T("▲ Utwórz uchwyt i zaznacz bryły, z którymi mam go porównać."), "uwaga")
            return
        uwagi = obiekty_uchwytow.kolizje(self.projekt, inne)
        self._komunikat("<br>".join(f"▲ {u}" for u in uwagi) or T("● Bez kolizji z zaznaczonymi bryłami."), "uwaga" if uwagi else "ok")

    def _polacz(self):
        inne = self._inne_bryly()
        if not self._projekt_istnieje() or len(inne) != 1:
            self._komunikat(T("▲ Utwórz uchwyt i zaznacz jedną bryłę, z którą ma się połączyć."), "uwaga")
            return
        try:
            suma = obiekty_uchwytow.polacz(self.projekt, inne[0])
        except ValueError as blad:
            self._komunikat(f"▲ {blad}", "uwaga")
            return
        self._komunikat(T("● Powstało: {0}. Późniejsza zmiana uchwytu przeliczy też tę bryłę.").format(suma.Label), "ok")

    def otworz(self, projekt):
        self.projekt = projekt
        kanal = obiekty_uchwytow.jest_kanalem(projekt)
        self.co.ustaw(KANAL if kanal else UCHWYT)
        (self._ustaw_kanal if kanal else self.ustaw)(obiekty_uchwytow.odczytaj(projekt))
        self.ustaw_polozenie(projekt.Polozenie)
        self.pokaz_druty.setChecked(obiekty.metal_widoczny(projekt))
        self.zbuduj.setText(T("Zastosuj zmiany"))
        self.pokaz_zalezne()


def pokaz(projekt=None):
    return pokaz_panel(PanelUchwytow, projekt, "Uchwyty")
