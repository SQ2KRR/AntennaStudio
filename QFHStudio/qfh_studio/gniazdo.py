"""Łączenie anteny z obudową: gniazdo w zaznaczonej ściance i złożenie stacji.

Działa na dowolnej bryle w dokumencie, także na wyniku Enclosure Studio. Oryginał zostaje nietknięty:
powstaje zależny od niego obiekt, który przelicza się po zmianie obudowy.
"""
from qfh_studio.jezyk import T, znak

import os
from dataclasses import replace
from math import ceil

import FreeCAD as App
import Part

from . import obiekty
from .montaz import bryly, definicja

NAJGRUBSZA_SCIANKA = 12.0


class Gniazdo:
    def __init__(self, obiekt):
        for typ, nazwa, opis in (("App::PropertyLink", "Obudowa", "Bryła, w której powstaje gniazdo"),
                                 ("App::PropertyPlacement", "Styk", "z = 0 na ściance, +z na zewnątrz"),
                                 ("App::PropertyString", "Zlacze", "Definicja JSON wspólna z anteną")):
            obiekt.addProperty(typ, nazwa, T("Gniazdo anteny"), opis)
        obiekt.Proxy = self

    def execute(self, obiekt):
        calosc = Part.getShape(obiekt.Obudowa)
        trafiona, reszta = _wybierz_bryle(calosc, obiekt.Styk)
        gotowa = bryly.osadz(trafiona, obiekt.Styk, definicja.z_json(obiekt.Zlacze))
        obiekt.Shape = Part.makeCompound([gotowa] + reszta)

    def dumps(self):
        return None

    def loads(self, stan):
        return None


def _wybierz_bryle(ksztalt, styk):
    """(bryła pod punktem styku, pozostałe). Obudowa bywa zestawem korpusu, pokrywy i uszczelki."""
    for glebokosc in (0.3, 0.8, 1.5):
        punkt = styk.multVec(App.Vector(0, 0, -glebokosc))
        for n, bryla in enumerate(ksztalt.Solids):
            if bryla.isInside(punkt, 1e-3, False):
                return bryla, [b for i, b in enumerate(ksztalt.Solids) if i != n]
    raise ValueError(T("Pod wybranym punktem nie ma plastiku. Wybierz pełne miejsce na zewnętrznej ściance."))


def styk_na_scianie(sciana, dx=0.0, dy=0.0, obrot=0.0):
    """Położenie złącza na płaskiej ścianie, z przesunięciem od jej środka [mm] i obrotem [stopnie]."""
    if sciana.ShapeType != "Face" or not isinstance(sciana.Surface, Part.Plane):
        raise ValueError(T("Zaznacz jedną płaską ścianę obudowy."))
    normalna = sciana.normalAt(*sciana.Surface.parameter(sciana.CenterOfMass))
    na_scianie = App.Rotation(App.Vector(0, 0, 1), normalna).multiply(App.Rotation(App.Vector(0, 0, 1), obrot))
    ramka = sciana.BoundBox.Center
    # Środek ramki, zrzutowany na ścianę: w odróżnieniu od środka ciężkości nie przesuwają go inne otwory.
    srodek = ramka - normalna * normalna.dot(ramka - sciana.CenterOfMass)
    return App.Placement(srodek + na_scianie.multVec(App.Vector(dx, dy, 0)), na_scianie)


def dopasuj_scianke(obudowa, styk, z):
    """Definicja ze zmierzoną grubością ścianki. Rzuca błąd, gdy kołnierz nie leży cały na plastiku."""
    bryla, _ = _wybierz_bryle(Part.getShape(obudowa), styk)
    najmniej, najwiecej = bryly.zmierz_scianke(bryla, styk, z)
    if najmniej == 0:
        raise ValueError(T("Kołnierz Ø {0:.0f} mm nie mieści się na tej ścianie. Przesuń złącze albo wybierz mniejsze.").format(2 * z.promien_kolnierza))
    if z.rodzaj == definicja.GWINT and z.montaz == definicja.NAKRETKA and najwiecej > NAJGRUBSZA_SCIANKA:
        raise ValueError(T("Ścianka ma w tym miejscu {0:.0f} mm, więc nakrętka nie sięgnie. Wybierz gwint w ściance.").format(najwiecej))
    if z.rodzaj in (definicja.GWINT, definicja.BAGNET) and najwiecej <= NAJGRUBSZA_SCIANKA:
        z = replace(z, scianka=round(najwiecej, 2))
    return definicja.sprawdzone(z)


def wykonaj(obudowa, styk, z):
    dokument = obudowa.Document
    dokument.openTransaction(T("Gniazdo anteny"))
    obiekt = dokument.addObject("Part::FeaturePython", "GniazdoAnteny")
    obiekt.Label = T("{0} z gniazdem anteny").format(obudowa.Label)
    Gniazdo(obiekt)
    obiekt.Obudowa, obiekt.Styk, obiekt.Zlacze = obudowa, styk, definicja.do_json(z)
    if App.GuiUp:
        obiekt.ViewObject.Proxy = 0
        obudowa.ViewObject.Visibility = False
    dokument.recompute()
    if "Invalid" in obiekt.State or obiekt.Shape.isNull():
        dokument.abortTransaction()
        raise RuntimeError(T("Gniazdo nie powstało. Szczegóły są w Widoku raportu."))
    dokument.commitTransaction()
    return obiekt


# --- Złożenie ------------------------------------------------------------

def zloz(gniazdo, projekt):
    """Ustawia kopie części anteny na gnieździe. Zwraca (grupa, [uwagi]); pusta lista = nic nie koliduje."""
    antena = definicja_anteny(projekt)
    obudowa = definicja.z_json(gniazdo.Zlacze)
    uwagi = definicja.niezgodnosci(antena, obudowa)
    polozenie = gniazdo.Styk.multiply(App.Placement(App.Vector(0, 0, -obiekty.polozenie_styku(projekt)), App.Rotation()))
    dokument = gniazdo.Document
    dokument.openTransaction(T("Złożenie stacji"))
    grupa = dokument.addObject("App::DocumentObjectGroup", "Stacja")
    grupa.Label = T("Stacja: {0}").format(projekt.Label)
    for czesc in obiekty.czesci(projekt):
        if czesc.Rodzaj in ("para_antena", "para_obudowa", "probka", "zacisk", "slupek") or czesc.Rodzaj.startswith("szablon"):
            continue
        kopia = dokument.addObject("App::Link", "Stacja_" + czesc.Rodzaj)
        kopia.LinkedObject, kopia.Placement, kopia.Label = czesc, polozenie, T("{0} (stacja)").format(czesc.Label)
        grupa.addObject(kopia)
        ksztalt = obiekty.ksztalt_czesci(czesc).copy()
        # Uszczelka z założenia wchodzi w ściankę o tyle, o ile się ugnie.
        if czesc.Rodzaj in ("uszczelka", "oring"):
            continue
        ksztalt.Placement = polozenie.multiply(ksztalt.Placement)
        wspolne = ksztalt.common(gniazdo.Shape).Volume
        if wspolne > 1.0:
            uwagi.append(T("{0} wchodzi w obudowę ({1:.0f} mm³). Zmień miejsce złącza.").format(czesc.Label, wspolne))
    dokument.recompute()
    dokument.commitTransaction()
    return grupa, uwagi


def definicja_anteny(projekt):
    if projekt.MMocowanie != "zlacze":
        raise ValueError(T("Ta antena nie ma wspólnego złącza. W sekcji Mocowanie wybierz „Złącze Studio” i zbuduj ją ponownie."))
    if obiekty.jest_wifi(projekt):
        from . import obiekty_wifi as modul
        m = modul.przygotuj(modul.odczytaj(projekt), obiekty.odczytaj_mechanike(projekt))[1]
    else:
        m = obiekty.przygotuj(obiekty.odczytaj(projekt), obiekty.odczytaj_mechanike(projekt))[1]
    return definicja.z_json(m.zlacze)


# --- Pliki ---------------------------------------------------------------

def zapisz_interfejs(z, katalog):
    """JSON dla drugiego dodatku oraz STEP: obie strony i narzędzie do wycięcia w dowolnej obudowie."""
    podstawa = os.path.join(katalog, f"zlacze_{z.rodzaj}_{z.rozmiar.replace(' ', '').replace('/', '-').replace(',', '.')}"
                            if z.rodzaj == definicja.GWINT else f"zlacze_{z.rodzaj}")
    pliki = [podstawa + ".json"]
    with open(pliki[0], "w", encoding="utf-8") as f:
        f.write(definicja.do_json(z))
    ksztalty = {}
    if z.rodzaj != definicja.OBEJMA:
        ksztalty["antena"], ksztalty["obudowa"] = bryly.probka_pary(z)
    dodaj, odejmij = bryly.strona_obudowy(z)
    ksztalty["narzedzie_wyciecia"] = Part.makeCompound(odejmij)
    if dodaj:
        ksztalty["wzmocnienie_obudowy"] = Part.makeCompound(dodaj)
    for nazwa, ksztalt in ksztalty.items():
        pliki.append(f"{podstawa}_{nazwa}.step")
        ksztalt.exportStep(pliki[-1])
    return pliki


def zapisz_bryly(ksztalt, katalog, nazwa):
    """STEP całości i szczelny STL każdej bryły. Zwykły eksport siatki bywa dziurawy na dnie gwintu."""
    import MeshPart
    pliki = [os.path.join(katalog, f"{nazwa}.step")]
    ksztalt.exportStep(pliki[0])
    for n, bryla in enumerate(ksztalt.Solids, 1):
        pliki.append(os.path.join(katalog, f"{nazwa}{f'_{n}' if len(ksztalt.Solids) > 1 else ''}.stl"))
        obiekty._szczelna_siatka(MeshPart, bryla).write(pliki[-1])
    return pliki


def wykonaj_przejsciowke(z_anteny, z_obudowy):
    """Część pośrednia: od dołu wchodzi w gniazdo obudowy, od góry przyjmuje antenę z innym złączem."""
    if z_anteny.rodzaj == definicja.GWINT and z_anteny.montaz == definicja.NAKRETKA:
        # Ten sam gwint wkręca się też w otwór; musi być tylko tak głęboki, jak długi jest trzpień anteny.
        z_anteny = replace(z_anteny, montaz=definicja.WKRECANY, zazebienie=z_anteny.dlugosc_trzpienia)
    if z_obudowy.katy_wkretow:
        z_obudowy = replace(z_obudowy, rozstaw=max(z_obudowy.rozstaw, ceil(definicja.najmniejszy_rozstaw(z_obudowy, z_anteny.promien_kolnierza))))
    bryla = bryly.przejsciowka(z_anteny, definicja.sprawdzone(z_obudowy))
    dokument = App.ActiveDocument or App.newDocument("Przejsciowka")
    dokument.openTransaction(T("Przejściówka"))
    obiekt = dokument.addObject("Part::Feature", "Przejsciowka")
    obiekt.Label = T("Przejściówka: {0} / {1}").format(opis(z_obudowy), opis(z_anteny))
    for nazwa, z in (("ZlaczeObudowy", z_obudowy), ("ZlaczeAnteny", z_anteny)):
        obiekt.addProperty("App::PropertyString", nazwa, T("Przejściówka"), T("Definicja JSON tej strony"))
        setattr(obiekt, nazwa, definicja.do_json(z))
    obiekt.Shape = bryla
    dokument.recompute()
    dokument.commitTransaction()
    return obiekt


def wczytaj_interfejs(plik):
    with open(plik, encoding="utf-8") as f:
        return definicja.z_json(f.read())


def opis(z):
    """Jedno zdanie do panelu."""
    nazwa = {definicja.GWINT: T("gwint {0}, {1}").format(z.rozmiar, T('na nakrętkę') if z.montaz == definicja.NAKRETKA else T('wkręcany w ściankę')),
             definicja.KOLNIERZ_2: T("kołnierz na 2 wkręty"), definicja.KOLNIERZ_4: T("kołnierz na 4 wkręty"),
             definicja.BAGNET: T("bagnet"), definicja.OBEJMA: T("obejma na rurę {0:g} mm").format(z.srednica_rury)}[z.rodzaj]
    return T("{0}, kanał {1:g} mm, ścianka {2:g} mm").format(nazwa, z.kanal, z.scianka).replace(".", znak())

