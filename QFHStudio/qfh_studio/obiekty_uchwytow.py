"""Uchwyty SMA i kanały na przewód jako obiekty parametryczne: można je zmienić po utworzeniu i zapisać w FCStd."""
from qfh_studio.jezyk import T

from dataclasses import replace

import FreeCAD as App
import Part

from . import geometria_uchwytow as geo, obiekty, uchwyty as uch

UCHWYT = obiekty._tabela(uch.Uchwyt, "U", T("Uchwyt SMA"))
KANAL = obiekty._tabela(uch.Kanal, "T", T("Kanał na przewód"))
NAZWY = {"uchwyt": T("Korpus uchwytu"), "pokrywa": T("Pokrywa uchwytu"), "zawleczka": T("Zawleczka"), "proba": T("Próbka pasowania SMA"),
         "zlacze": T("Złącze (podgląd)"), "kanal": T("Korpus kanału"), "pokrywa_kanalu": T("Pokrywa kanału"), "przewod": T("Przewód (podgląd)")}
X = App.Vector(1, 0, 0)


class ProjektUchwytu:
    def __init__(self, obiekt, kanal):
        obiekt.addProperty("App::PropertyPlacement", "Polozenie", "Położenie", T("z = 0 to spód podstawy"))
        obiekt.addProperty("App::PropertyLinkList", "Przeszkody", "Położenie", T("Bryły omijane przez automatyczną trasę"))
        for nazwa, (pole, typ, grupa, opis) in (KANAL if kanal else UCHWYT).items():
            obiekty._dodaj(obiekt, typ, nazwa, grupa, opis, getattr(uch.Kanal() if kanal else uch.Uchwyt(), pole))
        obiekt.Proxy = self

    def execute(self, obiekt):
        pass

    def dumps(self):
        return None

    def loads(self, stan):
        return None


class WidokUchwytu(obiekty.WidokProjektu):
    def doubleClicked(self, widok):
        from . import panel_uchwytow
        panel_uchwytow.pokaz(widok.Object)
        return True


def jest_kanalem(projekt):
    return "TPunkty" in projekt.PropertiesList


def odczytaj(projekt):
    if jest_kanalem(projekt):
        return uch.Kanal(**obiekty._pola(projekt, KANAL))
    return uch.Uchwyt(**obiekty._pola(projekt, UCHWYT))


def ksztalt(projekt, rodzaj, *_):
    dane = odczytaj(projekt)
    if isinstance(dane, uch.Kanal):
        punkty, _ = uch.sprawdz_kanal(dane)
        return {"kanal": geo.kanal, "pokrywa_kanalu": geo.pokrywa_kanalu, "przewod": geo.przewod}[rodzaj](dane, punkty)
    u, _ = uch.sprawdz(dane)
    bryla = {"uchwyt": geo.uchwyt, "pokrywa": geo.pokrywa, "zawleczka": geo.zawleczka, "proba": geo.proba, "zlacze": geo.zlacze}[rodzaj](u)
    if rodzaj == "proba":
        bryla.translate(App.Vector(0, -2 * uch.ODCIAZENIE - u.kolnierz_z - 25, 0))
    return bryla


def etykieta(projekt, rodzaj, numer, segment):
    if rodzaj == "zlacze" and projekt.URpSma:
        return T("Złącze RP-SMA (podgląd)")
    return NAZWY[rodzaj]


def przedrostek(projekt):
    # Nazwa obiektu rozróżnia kilka uchwytów w jednym dokumencie.
    return projekt.Name


def nazwa_pliku(projekt, czesc):
    return f"{czesc.Rodzaj}_{projekt.Name}"


def do_druku(projekt, rodzaj, bryla):
    """Kładzie na stole części, które w złożeniu stoją albo są pochylone."""
    if rodzaj in ("pokrywa", "zawleczka"):
        u, _ = uch.sprawdz(odczytaj(projekt))
        bryla.rotate(App.Vector(0, 0, u.podstawa), X, -u.kat)
        if rodzaj == "pokrywa":
            bryla.rotate(App.Vector(), X, 180)
        elif u.konstrukcja == uch.Z_BOKU:
            bryla.rotate(App.Vector(), App.Vector(0, 1, 0), 90)
        else:
            bryla.rotate(App.Vector(), X, 180)
    elif rodzaj == "pokrywa_kanalu":
        bryla.rotate(App.Vector(), X, 180)


def czesci_kanalu(k):
    return ["kanal"] + ["pokrywa_kanalu"] * (k.przekroj == uch.ZAKRYTY) + ["przewod"]


def buduj(dane, polozenie=None, projekt=None, przeszkody=()):
    """Zwraca (projekt, uwagi). Złe wymiary zgłasza, zanim cokolwiek zmieni w dokumencie."""
    kanal = isinstance(dane, uch.Kanal)
    polozenie = polozenie or (projekt.Polozenie if projekt else App.Placement())
    if kanal:
        punkty, uwagi = uch.sprawdz_kanal(dane)
        if dane.automat:
            dane = _z_automatyczna_trasa(dane, punkty, polozenie, przeszkody or (projekt.Przeszkody if projekt else ()))
    else:
        dane, uwagi = uch.sprawdz(dane)
    dokument = projekt.Document if projekt else (App.ActiveDocument or App.newDocument("Uchwyty"))
    dokument.openTransaction(T("Kanał na przewód") if kanal else T("Uchwyt SMA"))
    if projekt is None:
        projekt = dokument.addObject("App::FeaturePython", "KanalPrzewodu" if kanal else "UchwytSMA")
        projekt.Label = T("Kanał na przewód") if kanal else T("Uchwyt SMA")
        ProjektUchwytu(projekt, kanal)
        if App.GuiUp:
            WidokUchwytu(projekt.ViewObject)
    for nazwa, (pole, *_) in (KANAL if kanal else UCHWYT).items():
        setattr(projekt, nazwa, getattr(dane, pole))
    projekt.Polozenie = polozenie
    if przeszkody:
        projekt.Przeszkody = list(przeszkody)
    lista = czesci_kanalu(dane) if kanal else uch.czesci_uchwytu(dane)
    obiekty.zakoncz_budowe(projekt, [(rodzaj, 0, 0) for rodzaj in lista])
    return projekt, uwagi


def _z_automatyczna_trasa(k, punkty, polozenie, przeszkody):
    if k.przekroj != uch.RURKA and not przeszkody:
        raise ValueError(T("Zaznacz bryły, które trasa ma ominąć."))
    ksztalty = []
    for obiekt in przeszkody:
        ksztalt_obiektu = Part.getShape(obiekt)
        ksztalt_obiektu.Placement = polozenie.inverse().multiply(ksztalt_obiektu.Placement)
        ksztalty.append(ksztalt_obiektu)
    return replace(k, punkty=uch.zapisz_punkty(geo.omin(k, punkty, ksztalty)))


def kolizje(projekt, inne):
    """[„część wchodzi w obiekt (mm³)”] dla wszystkich części razem z podglądem złącza i przewodu."""
    uwagi = []
    for obiekt in inne:
        przeszkoda = Part.getShape(obiekt)
        for czesc in obiekty.czesci(projekt):
            if czesc.Rodzaj == "proba" or przeszkoda.isNull():
                continue
            wspolne = obiekty.ksztalt_czesci(czesc).common(przeszkoda).Volume
            if wspolne > 0.5:
                uwagi.append(T("{0} wchodzi w {1} ({2:.0f} mm³).").format(czesc.Label, obiekt.Label, wspolne))
    return uwagi


def polacz(projekt, obiekt):
    """Uchwyt jako część wskazanej bryły: zależny obiekt Part::Fuse, więc zmiana uchwytu dalej działa."""
    glowna = next(c for c in obiekty.czesci(projekt) if c.Rodzaj in ("uchwyt", "kanal"))
    dokument = projekt.Document
    dokument.openTransaction(T("Połączenie uchwytu"))
    suma = dokument.addObject("Part::Fuse", "BrylaZUchwytem")
    suma.Label = T("{0} z uchwytem").format(obiekt.Label)
    suma.Base, suma.Tool, suma.Refine = obiekt, glowna, True
    dokument.recompute()
    if "Invalid" in suma.State or len(suma.Shape.Solids) != len(Part.getShape(obiekt).Solids):
        dokument.abortTransaction()
        raise ValueError(T("Uchwyt nie dotyka tej bryły. Ustaw go na jej ścianie."))
    dokument.commitTransaction()
    return suma
