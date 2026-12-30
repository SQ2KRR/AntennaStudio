"""Stacja w obudowie rurowej: rura z sankami i siodłem oraz dwie anteny QFH ustawione na jej końcach."""
from qfh_studio.jezyk import T

import os
from dataclasses import replace

import FreeCAD as App
import Part

from . import geometria_rury as geo, mechanika as mech, obiekty, obliczenia as obl, rura as rr

X = App.Vector(1, 0, 0)
WLASCIWOSCI = obiekty._tabela(rr.Rura, "R", T("Obudowa rurowa"))
GORA, DOL = "AntenaGorna", "AntenaDolna"
NAZWY = {"rura": T("Rura"), "sanki_esp": T("Sanki pod NodeMCU"), "sanki_gnss": T("Sanki pod odbiornik GNSS"), "siodlo": T("Siodło na maszt"),
         "probka_rury": T("Próbka gwintu dławika i wkręta"), "elektronika": T("Płytki (podgląd)")}


# --- Gotowe anteny -------------------------------------------------------
# Wymiary wyszły ze strojenia w tym programie dla gołego drutu 1,784 mm. Nie są wynikiem pomiaru.
# Szkielet to wsporniki na rurce: drut dotyka plastiku tylko w kilku miejscach, więc rozstraja się mniej niż na walcu.

def antena_gnss():
    """Jedna QFH na L5 i L1: 1164-1610 MHz z przerwą, w której niczego nie wymagamy."""
    pasmo = obl.Pasmo(f=1387.0, szerokosc=446.0, dlugosc=1.1428459486461515, rozstrojenie=0.124, przerwa_od=1189.0, przerwa_do=1559.0)
    return obl.Parametry((pasmo,), szkielet=obl.WSPORNIKI, drut=1.784, smuklosc=0.675, skret=0.35)


def antena_wifi():
    """Taka sama QFH na całe pasmo 2400-2483,5 MHz."""
    pasmo = obl.Pasmo(f=2441.75, szerokosc=83.5, dlugosc=1.1609665875975057, rozstrojenie=0.04361974785591923)
    return obl.Parametry((pasmo,), szkielet=obl.WSPORNIKI, drut=1.784, smuklosc=0.725, skret=0.3)


def mechanika_glowicy(m, koniec, odwrocona):
    """Wyposażenie anteny na końcu rury. Osłona musi zostać, bo antena stoi na deszczu."""
    return replace(m, mocowanie=mech.RURA, rura=rr.koniec_do_json(koniec), odwrocona=odwrocona, oslona=True, odplyw=odwrocona,
                   uszczelka=True, komora=False)


def _nowa_mechanika():
    # 8 mm od plastiku: mniejszy odstęp mocniej rozstraja drut.
    return mech.Mechanika(oslona_ksztalt=mech.OSLONA_OSTROLUK, oslona_luz=8.0)


# --- Obiekty -------------------------------------------------------------

class ProjektRury:
    def __init__(self, obiekt):
        for nazwa, (pole, typ, grupa, opis) in WLASCIWOSCI.items():
            obiekty._dodaj(obiekt, typ, nazwa, grupa, opis, getattr(rr.Rura(), pole))
        obiekt.addProperty("App::PropertyLink", GORA, T("Anteny"), T("Brak = głowica z gniazdem G 1/2"))
        obiekt.addProperty("App::PropertyLink", DOL, T("Anteny"), T("Brak = głowica z gniazdem G 1/2"))
        obiekt.Proxy = self

    def execute(self, obiekt):
        pass

    def dumps(self):
        return None

    def loads(self, stan):
        return None


class WidokRury(obiekty.WidokProjektu):
    def getIcon(self):
        return obiekty.IKONA.replace("qfh.svg", "rura.svg")

    def claimChildren(self):
        return obiekty.czesci(self.obiekt) + anteny(self.obiekt)

    def doubleClicked(self, widok):
        from . import panel_rury
        panel_rury.pokaz(widok.Object)
        return True


def odczytaj(projekt):
    return rr.Rura(**obiekty._pola(projekt, WLASCIWOSCI))


def anteny(projekt):
    return [a for a in (projekt.AntenaGorna, projekt.AntenaDolna) if a]


def ksztalt(projekt, rodzaj, numer, _):
    r, _ = rr.sprawdz(odczytaj(projekt))
    if rodzaj == "uszczelka_rury":
        # Wystaje z rowka o tyle, ile się ugnie.
        nad = r.koniec.uszczelka[2] - r.koniec.rowek[2]
        return geo.uszczelka(r.koniec, r.dlugosc - r.koniec.rowek[2] if numer == 0 else -nad)
    if rodzaj == "glowica_zlacza":
        bryla = geo.glowica_uniwersalna(r.koniec)
        bryla.Placement = _miejsce(r, 0.0, numer == 1)
        return bryla
    bryla = {"rura": geo.rura, "sanki_esp": geo.sanki_esp, "sanki_gnss": geo.sanki_gnss, "siodlo": geo.siodlo,
             "probka_rury": geo.probka, "elektronika": geo.elektronika}[rodzaj](r)
    if rodzaj == "probka_rury":
        bryla.translate(App.Vector(40, 90, 0))
    return bryla


def _miejsce(r, styk, dolna):
    """Położenie części, której płaszczyzna styku z rurą leży u niej na wysokości `styk`."""
    if dolna:
        return App.Placement(App.Vector(0, 0, styk), App.Rotation(X, 180))
    return App.Placement(App.Vector(0, 0, r.dlugosc - styk), App.Rotation())


def etykieta(projekt, rodzaj, numer, segment):
    if rodzaj == "uszczelka_rury":
        return T("Uszczelka TPU rury, ") + (T("dolna") if numer else T("górna"))
    if rodzaj == "glowica_zlacza":
        return T("Głowica z gniazdem G 1/2, ") + (T("dolna") if numer else T("górna"))
    return NAZWY[rodzaj]


def przedrostek(projekt):
    return projekt.Name


def nazwa_pliku(projekt, czesc):
    koniec = "_" + ("dolna" if czesc.Numer else "gorna") if czesc.Rodzaj in ("uszczelka_rury", "glowica_zlacza") else ""
    return f"{projekt.Name}_{czesc.Rodzaj}{koniec}"


def do_druku(projekt, rodzaj, bryla):
    """Sanki leżą płytą na stole, siodło podstawą, głowica dnem."""
    if rodzaj in ("sanki_esp", "sanki_gnss", "siodlo"):
        bryla.rotate(App.Vector(), X, 90 if rodzaj == "sanki_esp" else -90)


def _czesci(r, projekt):
    lista = ["rura", "sanki_esp", "sanki_gnss"] + ["siodlo"] * r.siodlo + ["elektronika"] + ["probka_rury"] * r.probka
    wynik = [(rodzaj, 0, 0) for rodzaj in lista] + [("uszczelka_rury", n, 0) for n in (0, 1)]
    return wynik + [("glowica_zlacza", n, 0) for n, a in enumerate((projekt.AntenaGorna, projekt.AntenaDolna)) if a is None]


# --- Budowa --------------------------------------------------------------

def buduj(r, gorna=None, dolna=None, projekt=None):
    """`gorna`, `dolna`: projekty anten albo None, czyli głowica z gniazdem Złącza Studio. Zwraca (projekt, uwagi)."""
    r, uwagi = rr.sprawdz(r)
    if gorna is not None and gorna == dolna:
        raise ValueError(T("Na oba końce rury potrzebne są dwa osobne projekty anten."))
    for antena, odwrocona in ((gorna, False), (dolna, True)):
        if antena:
            uwagi += _sprawdz_antene(antena, r, odwrocona)
    dokument = projekt.Document if projekt else (App.ActiveDocument or App.newDocument("Stacja_BS"))
    dokument.openTransaction(T("Obudowa rurowa"))
    if projekt is None:
        projekt = dokument.addObject("App::FeaturePython", "ObudowaRurowa")
        projekt.Label = T("Stacja BS w rurze")
        ProjektRury(projekt)
        if App.GuiUp:
            WidokRury(projekt.ViewObject)
            projekt.ViewObject.Visibility = True
    for nazwa, (pole, *_) in WLASCIWOSCI.items():
        setattr(projekt, nazwa, getattr(r, pole))
    _zwolnij(projekt, (gorna, dolna))
    projekt.AntenaGorna, projekt.AntenaDolna = gorna, dolna
    for antena, odwrocona in ((gorna, False), (dolna, True)):
        if antena:
            _zaloz_glowice(antena, r, odwrocona)
    ustaw_anteny(projekt)
    obiekty.zakoncz_budowe(projekt, _czesci(r, projekt))
    return projekt, uwagi


def _sprawdz_antene(antena, r, odwrocona):
    """Błąd ma wyjść, zanim cokolwiek zmienimy w dokumencie."""
    if not nadaje_sie(antena):
        raise ValueError(T("{0}: na końcu rury staje antena QFH. Inne przykręć do głowicy z gniazdem G 1/2.").format(antena.Label))
    m = mechanika_glowicy(obiekty.odczytaj_mechanike(antena), r.koniec, odwrocona)
    return obiekty.przygotuj(obiekty.odczytaj(antena), m)[2]


def nadaje_sie(obiekt):
    return "MMocowanie" in obiekt.PropertiesList and obiekty._modul(obiekt) is None and obiekt.Topologia in (obl.KLASYCZNA, obl.KEEN)


def _zwolnij(projekt, zostaja):
    """Antena zdjęta z rury wraca do swojego początku układu i nie zależy już od rury."""
    for antena in anteny(projekt):
        if antena not in zostaja and "Miejsce" in antena.PropertiesList:
            antena.removeProperty("Miejsce")


def _zaloz_glowice(antena, r, odwrocona):
    if "Miejsce" not in antena.PropertiesList:
        antena.addProperty("App::PropertyPlacement", "Miejsce", "Położenie", T("Ustawia obudowa rurowa"))
    m = mechanika_glowicy(obiekty.odczytaj_mechanike(antena), r.koniec, odwrocona)
    p = obiekty.odczytaj(antena)
    obiekty.zapisz(antena, p, m, obiekty.odczytaj_swobode(antena))
    obiekty._uzgodnij_czesci(antena, obiekty.potrzebne_czesci(p, m))


def ustaw_anteny(projekt):
    r, _ = rr.sprawdz(odczytaj(projekt))
    for antena, dolna in ((projekt.AntenaGorna, False), (projekt.AntenaDolna, True)):
        if antena:
            antena.Miejsce = _miejsce(r, obiekty.polozenie_styku(antena), dolna)


def odswiez_po_antenie(antena):
    """Zmiana anteny w jej panelu mogła zmienić grubość głowicy."""
    for projekt in antena.InList:
        if GORA in projekt.PropertiesList:
            ustaw_anteny(projekt)


def buduj_stacje(r=rr.Rura(), projekt=None):
    """Cała stacja od zera: rura z elektroniką, QFH L1 + L5 na górze i QFH Wi-Fi pod spodem."""
    rr.sprawdz(r)
    return buduj(r, nowa_gnss(r), nowa_wifi(r), projekt)


def nowa_gnss(r):
    gorna = obiekty.buduj(antena_gnss(), mechanika_glowicy(_nowa_mechanika(), r.koniec, False))
    gorna.Label = "QFH GNSS L1 + L5"
    return gorna


def nowa_wifi(r):
    dolna = obiekty.buduj(antena_wifi(), mechanika_glowicy(_nowa_mechanika(), r.koniec, True))
    dolna.Label = "QFH Wi-Fi 2,4 GHz"
    return dolna


# --- Eksport całej stacji ------------------------------------------------

def eksportuj_stl(projekt, katalog):
    return [plik for x in [projekt] + anteny(projekt) for plik in obiekty.eksportuj_stl(x, katalog)]


def eksportuj_3mf(projekt, katalog):
    """Trzy pliki z twardym plastikiem (rura i dwie anteny) oraz osobne z uszczelkami TPU."""
    return [plik for x in [projekt] + anteny(projekt) for plik in obiekty.eksportuj_3mf(x, katalog)]


def eksportuj_step(projekt, katalog):
    """Złożenie bez próbki, z płytkami i drutami, do dalszego projektowania."""
    ksztalty = [obiekty.ksztalt_czesci(c) for x in [projekt] + anteny(projekt) for c in obiekty.czesci(x) if c.Rodzaj != "probka_rury"]
    plik = os.path.join(katalog, f"{projekt.Name}_zlozenie.step")
    Part.makeCompound([k for k in ksztalty if not k.isNull()]).exportStep(plik)
    return [plik]
