"""Grupa projektu w dokumencie: komplet brył i dane, z których powstały. Zapisany plik otworzy się też bez tego dodatku."""
from qfh_studio.jezyk import T

import json
import re
from collections import Counter
from pathlib import Path

import FreeCAD as App
import Part

from . import obiekty
from .konstrukcje.bryly import Czesc, poprawna
from .konstrukcje.wykaz import w_jezyku
from .program import NAZWA, WERSJA
from .siatka import szczelna

CIENKI_DRUT = 4.5       # mm; takie druty dostają w widoku 3D linię, która nie znika po oddaleniu
KOLOR_DRUKU = (0.44, 0.65, 0.83)


# --- Zapis ---------------------------------------------------------------

def zapisz(dane, tytul, czesci, wykaz, grupa=None):
    """Tworzy grupę albo wymienia zawartość istniejącej. Nieudana budowa zostawia dokument bez zmian."""
    _sprawdz_bryly(czesci)
    doc = App.ActiveDocument or App.newDocument("Antena")
    if grupa is not None and grupa.Document != doc:
        raise ValueError(T("Wróć do dokumentu edytowanego projektu."))
    doc.openTransaction(f"{NAZWA}: {tytul}")
    try:
        grupa = _wypelnij(doc, grupa or _nowa_grupa(doc), dane, tytul, czesci, wykaz)
        doc.commitTransaction()
        return grupa
    except Exception:
        doc.abortTransaction()
        raise


def _sprawdz_bryly(czesci):
    if not czesci:
        raise ValueError(T("Projekt nie ma żadnej części."))
    for c in czesci:
        if c.ksztalt.isNull() and c.rodzaj != "druk":
            continue        # sama pozycja wykazu, np. wkręt dociskowy
        if not poprawna(c.ksztalt) or (c.rodzaj == "druk" and len(c.ksztalt.Solids) != 1):
            raise ValueError(T("Niepoprawna bryła: {0}. Zmień lekko wymiary uchwytów.").format(w_jezyku(c.nazwa)))


def _nowa_grupa(doc):
    grupa = doc.addObject("App::DocumentObjectGroupPython", "ASProjekt")
    for typ, nazwa in (("String", "ProjektAnteny"), ("StringList", "Wykaz"), ("LinkList", "Wytworzone")):
        grupa.addProperty(f"App::Property{typ}", nazwa, T("Antena"))
    if App.GuiUp:
        WidokGrupy(grupa.ViewObject)
    return grupa


def _wypelnij(doc, grupa, dane, tytul, czesci, wykaz):
    stare = [o for o in grupa.Wytworzone if o in grupa.Group]
    grupa.Label = tytul
    grupa.ProjektAnteny = json.dumps({**dane, "program": WERSJA}, ensure_ascii=False)
    grupa.Wykaz = wykaz
    uzyte = Counter()
    nowe = [_dodaj_czesc(doc, c, uzyte) for c in czesci if not c.ksztalt.isNull()]
    for obiekt in nowe:
        grupa.addObject(obiekt)
    grupa.Wytworzone = nowe
    for obiekt in stare:
        doc.removeObject(obiekt.Name)
    doc.recompute()
    return grupa


def _dodaj_czesc(doc, c, uzyte):
    """Druk ma prawdziwy kształt. Metal i części kupne są samym podglądem, więc nie trafią przypadkiem do pliku STL."""
    druk = c.rodzaj == "druk"
    obiekt = doc.addObject("Part::Feature" if druk else "App::FeaturePython", "ASDruk" if druk else "ASPodglad")
    # Etykiety w drzewie muszą się różnić, więc nazwę wspólną dla jednakowych części trzymamy osobno.
    uzyte[c.nazwa] += 1
    obiekt.Label = w_jezyku(c.nazwa) if uzyte[c.nazwa] == 1 else f"{w_jezyku(c.nazwa)} ({uzyte[c.nazwa]})"
    for wlasciwosc, wartosc in (("Nazwa", c.nazwa), ("Rodzaj", c.rodzaj), ("Opis", c.opis)):
        obiekt.addProperty("App::PropertyString", wlasciwosc, T("Antena"))
        setattr(obiekt, wlasciwosc, wartosc)
    if druk:
        obiekt.Shape = c.ksztalt
        if App.GuiUp:
            obiekt.ViewObject.ShapeColor = KOLOR_DRUKU
        return obiekt
    obiekt.addProperty("Part::PropertyPartShape", "Podglad", T("Antena")).Podglad = c.ksztalt
    if c.os and c.os[1] < CIENKI_DRUT:
        odcinki = [App.Vector(*q) for os in c.os[0] for para in zip(os, os[1:]) for q in para]
        obiekt.addProperty("App::PropertyVectorList", "OsDrutu", T("Antena")).OsDrutu = odcinki
        obiekt.setEditorMode("OsDrutu", 2)
    if App.GuiUp:
        obiekty.WidokMetalu(obiekt.ViewObject)
    return obiekt


class WidokGrupy:
    """Dwuklik w drzewie otwiera projekt w panelu."""

    def __init__(self, widok):
        widok.Proxy = self

    def attach(self, widok):
        self.widok = widok

    def getIcon(self):
        return obiekty.IKONA

    def doubleClicked(self, widok):
        from . import studio
        studio.pokaz(widok.Object)
        return True

    def dumps(self):
        return None

    def loads(self, stan):
        return None


# --- Odczyt --------------------------------------------------------------

def odczytaj(grupa):
    if not hasattr(grupa, "ProjektAnteny"):
        raise ValueError(T("Zaznacz w drzewie grupę projektu anteny."))
    return json.loads(grupa.ProjektAnteny)


def drukowane(grupa):
    return [o for o in grupa.Wytworzone if "Shape" in o.PropertiesList]


def rodzaj(obiekt):
    """Grupy z wersji 1.x nie mają rodzaju przy częściach drukowanych."""
    return getattr(obiekt, "Rodzaj", "druk")


def pokaz_metal(grupa, widoczny, bez=()):
    for obiekt in grupa.Wytworzone:
        if rodzaj(obiekt) != "druk":
            obiekt.Visibility = widoczny and rodzaj(obiekt) not in bez


def zlacza(grupa):
    return [o for o in grupa.Wytworzone if rodzaj(o) == "zlacze"]


def rozne_drukowane(grupa):
    """[(etykieta, sztuk, obiekt)]: po jednym obiekcie z każdego rodzaju drukowanej części."""
    ile = Counter(getattr(o, "Nazwa", o.Label) for o in drukowane(grupa))
    pierwsze = {}
    for o in drukowane(grupa):
        pierwsze.setdefault(getattr(o, "Nazwa", o.Label), o)
    return [(w_jezyku(nazwa), ile[nazwa], o) for nazwa, o in pierwsze.items()]


def ukryj_inne(grupa):
    """Wszystkie anteny stoją w początku układu, więc nowa zniknęłaby w starej. Zwraca, ile projektów schowano."""
    inne = [o for o in grupa.Document.Objects if hasattr(o, "ProjektAnteny") and o != grupa and o.ViewObject.Visibility]
    for projekt in inne:
        projekt.ViewObject.Visibility = False
        for obiekt in projekt.Wytworzone:
            obiekt.Visibility = False
    return len(inne)


def przeswietl(grupa, tak):
    """Przezroczyste uchwyty odsłaniają złącze i miejsce lutowania."""
    for obiekt in drukowane(grupa):
        obiekt.ViewObject.Transparency = obiekty.PRZESWIETLONE if tak else 0


# --- Pliki ---------------------------------------------------------------

def do_druku(ksztalt):
    """Obraca część największą płaską ścianą do stołu: tak trzyma się najlepiej i zwykle nie potrzebuje podpór."""
    os, pole = max(((kierunek, _styk(ksztalt, kierunek)) for kierunek in _KIERUNKI), key=lambda x: round(x[1], 1))
    if pole < 1:
        os = _ukosna_podstawa(ksztalt) or os
    bryla = ksztalt.copy()
    obrot = App.Rotation(App.Vector(*os), App.Vector(0, 0, -1))
    bryla.Placement = App.Placement(App.Vector(), obrot).multiply(bryla.Placement)
    ramka = bryla.optimalBoundingBox(False, False)
    bryla.translate(App.Vector(-ramka.Center.x, -ramka.Center.y, -ramka.ZMin))
    return bryla


# Dół modelu jest pierwszy, więc przy równych ścianach część zostaje tak, jak stoi w antenie.
_KIERUNKI = ((0, 0, -1), (0, 0, 1), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))


def _ukosna_podstawa(ksztalt):
    """Izolator z naroża trójkąta stoi w antenie ukosem. Zwraca kierunek jego największej płaskiej ściany, za którą nic już nie wystaje."""
    punkty, _ = ksztalt.tessellate(0.2)
    podstawy = []
    for sciana in (s for s in ksztalt.Faces if isinstance(s.Surface, Part.Plane)):
        os = sciana.normalAt(0, 0)
        if max(p.dot(os) for p in punkty) - sciana.CenterOfMass.dot(os) < 0.05:
            podstawy.append((sciana.Area, tuple(os)))
    return max(podstawy)[1] if podstawy else None


def _styk(ksztalt, kierunek):
    """Pole ścian leżących na skrajnej płaszczyźnie w danym kierunku."""
    os = App.Vector(*kierunek)
    ramka = ksztalt.BoundBox
    skraj = max(ramka.getPoint(i).dot(os) for i in range(8))
    pole = 0.0
    for sciana in ksztalt.Faces:
        if isinstance(sciana.Surface, Part.Plane) and sciana.normalAt(0, 0).dot(os) > 0.999 and abs(sciana.CenterOfMass.dot(os) - skraj) < 0.02:
            pole += sciana.Area
    return pole


def _uklad_druku(grupa):
    """[(nazwa pliku, etykieta, siatka, sztuk)]; jednakowe części są jedną pozycją."""
    pozycje = {}
    for obiekt in drukowane(grupa):
        klucz = getattr(obiekt, "Nazwa", obiekt.Label), round(obiekt.Shape.Volume, 1)
        pozycje.setdefault(klucz, []).append(obiekt)
    wynik, uzyte = [], Counter()
    for (etykieta, _), lista in pozycje.items():
        nazwa = nazwa_pliku(w_jezyku(etykieta))
        uzyte[nazwa] += 1
        koniec = f"_{uzyte[nazwa]}" if uzyte[nazwa] > 1 else ""
        wynik.append((nazwa + koniec, etykieta, szczelna(do_druku(lista[0].Shape)), len(lista)))
    return wynik


def nazwa_pliku(tekst):
    bez_ogonkow = tekst.lower().translate(str.maketrans("ąćęłńóśźż", "acelnoszz"))
    return re.sub(r"[^a-z0-9.а-яё]+", "_", bez_ogonkow).strip("_")


def przedrostek(grupa):
    return f"{nazwa_pliku(grupa.Label)}_{WERSJA}"


def eksportuj_stl(grupa, katalog):
    pliki = []
    for nazwa, _, siatka, sztuk in _uklad_druku(grupa):
        plik = Path(katalog) / f"{przedrostek(grupa)}_{nazwa}{f'_x{sztuk}' if sztuk > 1 else ''}.stl"
        siatka.write(str(plik))
        pliki.append(str(plik))
    return pliki


def _z_tpu(nazwa):
    return nazwa.startswith("Uszczelka") and nazwa.endswith("TPU")


def eksportuj_3mf(grupa, katalog):
    pozycje = _uklad_druku(grupa)
    # Osobny plik dla miękkiego materiału: nie drukujemy TPU z nastawami PETG.
    tpu = [p for p in pozycje if _z_tpu(p[1])]
    sztywne = [p for p in pozycje if not _z_tpu(p[1])]
    pliki = []
    for lista, koniec in ((sztywne, "do_druku"), (tpu, "uszczelki_TPU")):
        if lista:
            plik = Path(katalog) / f"{przedrostek(grupa)}_{koniec}.3mf"
            pliki.append(obiekty.zapisz_uklad_3mf(lista,str(plik)))
    return pliki


def eksportuj_step(grupa, katalog):
    """Całe złożenie z metalem i złączem, do dalszego projektowania."""
    plik = Path(katalog) / f"{przedrostek(grupa)}_zlozenie.step"
    Part.makeCompound([obiekty.ksztalt_czesci(o) for o in grupa.Wytworzone]).exportStep(str(plik))
    return [str(plik)]


def z_krotek(czesci):
    """Moduły API 1 oddają (nazwa, bryła, czy do druku)."""
    return [Czesc(nazwa, ksztalt, "druk" if druk else "metal", "") for nazwa, ksztalt, druk in czesci]
