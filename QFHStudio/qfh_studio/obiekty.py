"""Obiekty w dokumencie: projekt z parametrami oraz zależne od niego części."""
from qfh_studio.jezyk import T, znak

import os

from dataclasses import fields, replace

import FreeCAD as App
import Part

from . import geometria, geometria_krzywych, krzywe, mechanika as mech, obliczenia as obl
from .konstrukcje import widok as widok_bryl
from .konstrukcje.zlacza import GNIAZDA
from .montaz import bryly as polaczenia, definicja
from .siatka import szczelna
from .strojenie import Swoboda

IKONA = os.path.join(os.path.dirname(os.path.dirname(__file__)), "ikony", "qfh.svg")
MIEDZ = (0.80, 0.42, 0.20)
KOLORY = ((0.70, 0.60, 0.96), (0.55, 0.62, 0.70))
KOLOR_MECHANIKI = (0.62, 0.66, 0.72)
KOLOR_PLYTEK = (0.16, 0.45, 0.33)
# Części kupne i metal w podglądzie. Złącze ma być widoczne od razu, dlatego jest złote.
KOLORY_PODGLADU = {"reflektor": KOLOR_MECHANIKI, "elektronika": KOLOR_PLYTEK, "zlacze": (0.95, 0.72, 0.15), "kabel": (0.13, 0.15, 0.18),
                   "przewod": (0.13, 0.15, 0.18), "nosnik": (0.74, 0.77, 0.80), "blacha": KOLOR_MECHANIKI, "sruba": (0.48, 0.51, 0.55), "symetryzator": (0.33, 0.35, 0.40)}
SCHEMAT = 4     # wersja zapisu w FCStd; 1 to QFH Studio 0.1, 2 to 0.2
SLUPKOW = 4      # tyle uszu ma tarcza spirali
METALOWE = ("druty", "reflektor", "oring", "oring_stopki", "oring_gniazda", "zlacze", "przewod", "elektronika")     # podgląd części kupnych i drutu, nie do druku
MIEKKIE = ("uszczelka_komory", "uszczelka", "uszczelka_oslony", "uszczelka_rury")      # drukowane z TPU, w osobnym pliku

# właściwość dokumentu: (pole w Parametry, typ, grupa, opis)
WSPOLNE = {
    "SrednicaDrutu": ("drut", "App::PropertyFloat", "Drut", "mm"),
    "PromienGiecia": ("promien_giecia", "App::PropertyFloat", "Drut", "mm"),
    "Scianka": ("scianka", "App::PropertyFloat", "Walec", "mm, 1-3"),
    "RowekWciety": ("rowek_wciety", "App::PropertyBool", "Walec", T("Rowek w ściance zamiast między żebrami")),
    "LuzDrutu": ("luz_drutu", "App::PropertyFloat", "Walec", T("mm na średnicy")),
    "LuzPasowania": ("luz_pasowania", "App::PropertyFloat", "Walec", T("mm na promieniu, między walcami")),
    "SrednicaKabla": ("kabel", "App::PropertyFloat", "Walec", "mm"),
    "KanalKabla": ("kanal", "App::PropertyBool", "Walec", T("Rurka na kabel w osi")),
    "Smuklosc": ("smuklosc", "App::PropertyFloat", T("Antena"), T("Średnica / wysokość")),
    "Skret": ("skret", "App::PropertyFloat", T("Antena"), T("Obrót spirali od dołu do góry, 0.25-0.75")),
    "Topologia": ("topologia", "App::PropertyString", T("Antena"), T("klasyczna albo keen")),
    "Szkielet": ("szkielet", "App::PropertyString", "Walec", T("walec, azurowy, skrzydla albo wsporniki")),
    "Rura": ("rura", "App::PropertyFloat", "Walec", T("Promień rury / promień anteny, dla skrzydeł i wsporników")),
    "Wsporniki": ("wsporniki", "App::PropertyInteger", "Walec", T("Liczba pięter podpór")),
    "Segmenty": ("segmenty", "App::PropertyInteger", "Walec", T("Na ile części pociąć formę")),
    "Stopka": ("stopka", "App::PropertyFloat", "Walec", T("mm, przedłużenie w dół dla podstawy")),
    "OporLinii": ("opor", "App::PropertyFloat", "Cele", T("omy, odniesienie dla SWR")),
    "CelSWR": ("swr_cel", "App::PropertyFloat", "Cele", T("Największy dopuszczalny SWR")),
    "CelOsiowosci": ("osiowosc_cel", "App::PropertyFloat", "Cele", T("dB, największy współczynnik osiowy")),
    "CelZysku": ("zysk_cel", "App::PropertyFloat", "Cele", T("dBic, najmniejszy zysk realizowany")),
    "CelElewacja": ("elewacja_cel", "App::PropertyFloat", "Cele", T("stopnie; 90 = zysk tylko w zenicie")),
    "Prawoskretna": ("prawoskretna", "App::PropertyBool", T("Antena"), T("RHCP dla GNSS i satelitów pogodowych")),
    "Znaki": ("znaki", "App::PropertyBool", "Walec", T("Nacięcia przy ramionach: 1 = A1, 2 = B1, 3 = A2, 4 = B2")),
    "Obnizenie": ("obnizenie", "App::PropertyFloat", T("Antena"), T("Opuszczenie wewnętrznej, w długościach fali")),
    "Obrot": ("obrot", "App::PropertyFloat", T("Antena"), T("Kąt między antenami, stopnie")),
    "SciankaRury": ("rura_scianka", "App::PropertyFloat", "Walec", T("mm, ścianka rury w osi; 0 = najwyżej 2 mm")),
}
DLA_PASMA = {
    "Czestotliwosc": ("f", "MHz"),
    "Pasmo": ("szerokosc", "MHz"),
    "Skala": ("skala", T("Poprawka na plastik i pomiar")),
    "Dlugosc": ("dlugosc", T("Obwód pętli / długość fali; 0 = kalkulator")),
    "Rozstrojenie": ("rozstrojenie", T("Różnica pętli; 0 = kalkulator")),
    "PrzerwaOd": ("przerwa_od", T("MHz, początek przerwy bez wymagań; 0 = brak")),
    "PrzerwaDo": ("przerwa_do", T("MHz, koniec przerwy")),
}
TYPY = {bool: "App::PropertyBool", int: "App::PropertyInteger", float: "App::PropertyFloat", str: "App::PropertyString"}


def _nazwa(pole):
    return "".join(czlon.capitalize() for czlon in pole.split("_"))


def _tabela(klasa, przedrostek, grupa):
    """Właściwości wprost z pól klasy: nazwy pól są opisowe, więc druga lista byłaby powtórzeniem."""
    return {przedrostek + _nazwa(f.name): (f.name, TYPY[type(f.default)], grupa, f.name.replace("_", " "))
            for f in fields(klasa)}


MECHANIKA = _tabela(mech.Mechanika, "M", T("Mocowanie i wyposażenie"))
SWOBODA = _tabela(Swoboda, "Szukaj", "Szukanie")
KRZYWA = _tabela(krzywe.Krzywa, "K", T("Helisa i spirala"))


class Projekt:
    def __init__(self, obiekt):
        _uzupelnij_wlasciwosci(obiekt)
        obiekt.Proxy = self

    def onDocumentRestored(self, obiekt):
        _migruj(obiekt)

    def execute(self, obiekt):
        pass

    def dumps(self):
        return None

    def loads(self, stan):
        return None


def _uzupelnij_wlasciwosci(obiekt):
    """Dodaje brakujące właściwości z wartościami domyślnymi. Istniejących nie rusza."""
    wzor = {**{n: getattr(obl.Parametry(()), w[0]) for n, w in WSPOLNE.items()},
            **{n: getattr(mech.Mechanika(), w[0]) for n, w in MECHANIKA.items()},
            **{n: getattr(Swoboda(), w[0]) for n, w in SWOBODA.items()},
            **{n: getattr(krzywe.Krzywa(), w[0]) for n, w in KRZYWA.items()}}
    for nazwa, (_, typ, grupa, opis) in {**WSPOLNE, **MECHANIKA, **SWOBODA, **KRZYWA}.items():
        _dodaj(obiekt, typ, nazwa, grupa, opis, wzor[nazwa])
    for i in (1, 2):
        for nazwa, (pole, opis) in DLA_PASMA.items():
            _dodaj(obiekt, "App::PropertyFloat", f"{nazwa}{i}", T("Pasmo {0}").format(i), opis, getattr(obl.Pasmo(1000.0), pole))
    _dodaj(obiekt, "App::PropertyBool", "Podwojna", T("Antena"), T("Dwie anteny jedna w drugiej"), False)
    _dodaj(obiekt, "App::PropertyInteger", "Schemat", "Zapis", T("Wersja zapisu"), SCHEMAT)


def _dodaj(obiekt, typ, nazwa, grupa, opis, wartosc):
    if nazwa not in obiekt.PropertiesList:
        obiekt.addProperty(typ, nazwa, grupa, opis)
        setattr(obiekt, nazwa, wartosc)


def _migruj(obiekt):
    """Projekt z 0.1 znał tylko walec i skrzydła, zapisane jako prawda/fałsz."""
    stary = "Szkielet" not in obiekt.PropertiesList
    _uzupelnij_wlasciwosci(obiekt)
    obiekt.Schemat = SCHEMAT
    if not stary:
        return
    if getattr(obiekt, "Skrzydla", False):
        obiekt.Szkielet = obl.SKRZYDLA
    if "Skrzydla" in obiekt.PropertiesList:
        obiekt.removeProperty("Skrzydla")
    # Wymiary starego projektu mają zostać takie, jakie były, także przy ponownym strojeniu.
    obiekt.SzukajSmuklosc = obiekt.SzukajSkret = False


class Czesc:
    def __init__(self, obiekt, projekt, rodzaj, numer, segment):
        obiekt.addProperty("App::PropertyLink", "Projekt", "QFH", T("Źródło wymiarów"))
        obiekt.addProperty("App::PropertyString", "Rodzaj", "QFH", T("Rodzaj części"))
        obiekt.addProperty("App::PropertyInteger", "Numer", "QFH", T("0 - wewnętrzna, 1 - zewnętrzna"))
        obiekt.Projekt, obiekt.Rodzaj, obiekt.Numer = projekt, rodzaj, numer
        _dodaj(obiekt, "App::PropertyInteger", "Segment", "QFH", T("Kolejna część formy od dołu"), segment)
        for nazwa in ("Projekt", "Rodzaj", "Numer", "Segment"):
            obiekt.setEditorMode(nazwa, 1)
        obiekt.Proxy = self

    def onDocumentRestored(self, obiekt):
        _dodaj(obiekt, "App::PropertyInteger", "Segment", "QFH", T("Kolejna część formy od dołu"), 0)

    def execute(self, obiekt):
        klucz = obiekt.Rodzaj, obiekt.Numer, obiekt.Segment
        modul = _modul(obiekt.Projekt)
        if modul:
            ksztalt = modul.ksztalt(obiekt.Projekt, *klucz)
        else:
            p, m, _ = przygotuj(odczytaj(obiekt.Projekt), odczytaj_mechanike(obiekt.Projekt))
            ksztalt = _ksztalt(p, m, *klucz)
        polozenie = getattr(obiekt.Projekt, "Polozenie", None) or getattr(obiekt.Projekt, "Miejsce", None)
        if polozenie and "Placement" in obiekt.PropertiesList:
            obiekt.Placement = polozenie
        elif polozenie:
            # Podgląd metalu nie ma własnego położenia, więc wpisujemy je w kształt.
            ksztalt.Placement = polozenie.multiply(ksztalt.Placement)
        # Obiekt narzuca kształtowi własne położenie i gubi obrót lub przesunięcie nadane
        # przy budowie. Zapakowany w zestaw kształt je zachowuje.
        ksztalt = ksztalt if ksztalt.isNull() or ksztalt.Placement.isIdentity() else Part.Compound([ksztalt])
        setattr(obiekt, _pole_ksztaltu(obiekt), ksztalt)

    def dumps(self):
        return None

    def loads(self, stan):
        return None


def jest_wifi(projekt):
    return "WTopologia" in projekt.PropertiesList


def _modul(projekt):
    """Rodziny inne niż QFH, helisa i spirala mają własny moduł z tymi samymi nazwami funkcji."""
    # Tamte moduły korzystają z tego, więc import nie może stać na górze.
    if jest_wifi(projekt):
        from . import obiekty_wifi
        return obiekty_wifi
    if "RDlugosc" in projekt.PropertiesList:
        from . import obiekty_rury
        return obiekty_rury
    if "Polozenie" in projekt.PropertiesList:
        from . import obiekty_uchwytow
        return obiekty_uchwytow
    return None


def _pole_ksztaltu(czesc):
    return "Shape" if "Shape" in czesc.PropertiesList else "Podglad"


def ksztalt_czesci(czesc):
    return getattr(czesc, _pole_ksztaltu(czesc))


KOMORA_TERENOWA = 36.0      # mm; tyle potrzeba na gniazdo SMA, łuk kabla i nakrętkę trzpienia
OSLONA_TERENOWA = 28.0      # najmniejszy promień wewnętrzny osłony, pod którą mieści się kołnierz komory z uszczelką


def przygotuj(p, m):
    """Ostateczne parametry obu światów, radiowego i mechanicznego. Zwraca (p, m, uwagi).

    Każda zmiana wpisanej wartości trafia do uwag razem z powodem. Zestawu, którego nie da się zbudować, nie poprawiamy po cichu, tylko odrzucamy.
    """
    p, uwagi = obl.normalizuj(p)
    p, m, uwagi_polaczenia = _polaczenie_szkieletu(p, m)
    uwagi += uwagi_polaczenia
    if not p.qfh:
        m, uwagi_mechaniki = mech.normalizuj(m, mech.obrys_anteny(p))
        if mech.potrzebna_podstawa(m) and not geometria_krzywych.ma_reflektor(p):
            m = _bez_podstawy(m)
            uwagi_mechaniki += (T("Podstawa łączy się przez reflektor, a ta spirala go nie ma. Podstawę pominięto."),)
        return p, m, uwagi + uwagi_mechaniki
    if mech.potrzebna_podstawa(m) and (m.stopka or p.na_rurze):
        p = obl.ze_stopka(p)
    m, uwagi_mechaniki = mech.normalizuj(m, mech.obrys_anteny(p))
    if mech.potrzebna_podstawa(m) and not obl.uloz(p).miesci_sie:
        uwagi_mechaniki += (T("Podstawa i osłona pasują do anteny o wyższej częstotliwości. "
                            "Dla drugiej zrób osobny projekt."),)
    return p, m, uwagi + uwagi_mechaniki


# Pola, w których zero znaczy „dobierz”: wartość w modelu jest wtedy doborem, a nie poprawką.
DOBIERANE = ("antena.stopka", "antena.rura_scianka")


def zmiany(p, m, gotowe_p, gotowe_m):
    """(dobrane, uwagi): wartości, które program dobrał w miejsce zera, i te, które model ma inne, niż wpisano.

    Nazwy pól są takie jak w projekcie JSON, więc łatwo je tam znaleźć i poprawić.
    """
    pary = [(f"antena.{n}", a, b) for n, a, b in _rozne(p, gotowe_p)]
    pary += [(f"antena.pasma[{i}].{n}", a, b) for i, (x, y) in enumerate(zip(p.pasma, gotowe_p.pasma)) for n, a, b in _rozne(x, y)]
    pary += [(f"antena.krzywa.{n}", a, b) for n, a, b in _rozne(p.krzywa, gotowe_p.krzywa)]
    pary += [(f"mechanika.{n}", a, b) for n, a, b in _rozne(m, gotowe_m)]
    dobrane = [f"{nazwa} = {_wartosc(b)}" for nazwa, a, b in pary if nazwa in DOBIERANE and not a]
    inne = [f"{nazwa}: {_wartosc(a)} → {_wartosc(b)}" for nazwa, a, b in pary if not (nazwa in DOBIERANE and not a)]
    return dobrane, ((T("Wpisane → wykonane w modelu: {0}.").format("; ".join(inne)),) if inne else ())


def _rozne(wpisane, wykonane):
    for pole in fields(wpisane):
        a, b = getattr(wpisane, pole.name), getattr(wykonane, pole.name)
        if isinstance(a, float) and isinstance(b, (int, float)):
            if abs(a - b) > 1e-6:
                yield pole.name, a, b
        elif isinstance(a, (bool, int, str)) and a != b:
            yield pole.name, a, b


def _wartosc(x):
    if isinstance(x, bool):
        return T("tak") if x else T("nie")
    if isinstance(x, str):
        return x if len(x) <= 24 else T("(definicja)")
    return f"{x:.6g}".replace(".", znak())


def _polaczenie_szkieletu(p, m):
    """Sprawdza połączenie szkieletu z talerzem, komorę terenową i faktury. Zwraca (p, m, uwagi)."""
    uwagi = []
    for nazwa, wartosc, od, do in ((T("Profil konstrukcji"), m.teren, 0, 2), (T("Podziałka moletu"), m.podzialka, 3, 12),
                                   (T("Wypukłość moletu"), m.wypuklosc, 0.3, 1.2)):
        if not od <= wartosc <= do:
            raise ValueError(T("{0}: {1:g} jest poza zakresem {2:g}-{3:g}.").format(nazwa, wartosc, od, do))
    if m.jednoczesciowa and (m.stopka_m or m.obrotowa):
        raise ValueError(T("Szkielet w jednej bryle z talerzem nie ma gwintu ani nakrętki. Wyłącz je albo wybierz inną konstrukcję."))
    if m.obrotowa and not m.stopka_m:
        raise ValueError(T("Nakrętka od spodu wymaga gwintu trzpienia. Wybierz M16, M20 albo M24."))
    if m.stopka_m and m.stopka_m not in mech.detale.ROZMIARY:
        raise ValueError(T("Gwint trzpienia M{0} nie jest w tabeli. Dostępne: {1}.").format(m.stopka_m, ", ".join(f"M{d}" for d in mech.detale.ROZMIARY)))
    if m.obrotowa and not m.uszczelniona_komora:
        raise ValueError(T("Nakrętka od spodu chowa się w komorze terenowej. Włącz komorę SMA z uszczelką."))
    if m.uszczelniona_komora:
        m = _komora_terenowa(p, m, uwagi)
    if m.stopka_m or m.jednoczesciowa:
        p = _trzpien_szkieletu(p, m, uwagi)
    return p, m, tuple(uwagi)


def _komora_terenowa(p, m, uwagi):
    braki = [opis for dobrze, opis in (
        (p.qfh, T("antena QFH")), (m.komora, T("włączona komora")), (m.gniazdo_sma and m.gniazdo_typ == "sma_n", T("gniazdo SMA na nakrętkę")),
        (not m.slupki, T("komora bez słupków pod płytkę LNA")), (m.mocowanie == mech.GWINT_WEWNETRZNY, T("dolne mocowanie z gwintem wewnętrznym")),
        (m.oslona and m.oslona_mocowanie == mech.NA_WKRETY, T("osłona na wkręty"))) if not dobrze]
    if not braki and mech._promien_oslony(m, mech.obrys_anteny(p)) < OSLONA_TERENOWA:
        braki.append(T("osłona o średnicy wewnętrznej co najmniej {0:g} mm (zwiększ odstęp osłony od drutu)").format(2 * OSLONA_TERENOWA))
    if braki:
        raise ValueError(T("Komora terenowa z uszczelką wymaga: {0}.").format("; ".join(braki)))
    if m.komora_wysokosc < KOMORA_TERENOWA:
        uwagi.append(T("Komora ma {0:g} mm wysokości zamiast wpisanych {1:g} mm: tyle potrzeba na gniazdo SMA, łuk kabla i nakrętkę.").format(KOMORA_TERENOWA, m.komora_wysokosc))
        m = replace(m, komora_wysokosc=KOMORA_TERENOWA)
    return m


def _trzpien_szkieletu(p, m, uwagi):
    co = T("Szkielet w jednej bryle z talerzem") if m.jednoczesciowa else T("Gwint trzpienia")
    braki = [opis for dobrze, opis in (
        (p.qfh and len(p.pasma) == 1, T("jedna antena QFH")), (p.segmenty == 1, T("forma bez podziału na części")),
        (m.mocowanie != mech.RURA, T("mocowanie inne niż głowica rury")),
        (m.jednoczesciowa or p.na_rurze, T("szkielet ze skrzydłami albo wspornikami")), (m.jednoczesciowa or m.oslona, T("osłona"))) if not dobrze]
    if braki:
        raise ValueError(T("{0} wymaga: {1}.").format(co, "; ".join(braki)))
    if m.jednoczesciowa:
        if not mech.potrzebna_podstawa(m):
            raise ValueError(T("Szkielet w jednej bryle potrzebuje talerza. Włącz osłonę, komorę albo mocowanie."))
        return p
    g, h, r, k = mech.detale.wymiary(m)
    stopka = h + 6 + max(obl.uloz(p).promien_zewnetrzny)
    if p.stopka < stopka:
        p = replace(p, stopka=stopka)
    o = mech.obrys_anteny(p)
    powody = mech.detale.zastrzezenia(m, o, mech._promien_komory(m, o) if m.komora else 1e9, mech._grubosc_talerza(m, o))
    if powody:
        raise ValueError(" ".join(powody))
    uwagi += mech.detale.uwagi(m, o)
    return p


def _bez_podstawy(m):
    return replace(m, mocowanie=mech.BRAK, komora=False, oslona=False)


KSZTALTY_KRZYWYCH = {
    "walec": lambda p, segment: (geometria_krzywych.plyta_krzyzaka(p, segment) if p.topologia == obl.HELISA
                                 else geometria_krzywych.tarcza(p)),
    "druty": lambda p, _: geometria_krzywych.druty(p), "stopa": lambda p, _: geometria_krzywych.stopa(p),
    "slupek": lambda p, _: geometria_krzywych.slupek(p), "reflektor": lambda p, _: geometria_krzywych.reflektor(p)}


def _ksztalt(p, m, rodzaj, numer, segment):
    if not p.qfh and rodzaj in KSZTALTY_KRZYWYCH:
        ksztalt = KSZTALTY_KRZYWYCH[rodzaj](p, segment)
        return ksztalt if rodzaj != "slupek" else _obok(ksztalt, mech.obrys_anteny(p), rodzaj, 0)
    if rodzaj in ("walec", "druty", "szablon_duza", "szablon_mala") and numer >= len(p.pasma):
        return Part.Shape()
    if rodzaj == "walec":
        return _szkielet(p, m, geometria.segment(p, numer, segment))
    if rodzaj == "druty":
        return geometria.druty(p, obl.uloz(p), numer)
    o = mech.obrys_anteny(p)
    if rodzaj in CZESCI_MECHANIKI:
        bryla = czesc_mechaniki(m, o, rodzaj)
        if not p.qfh and rodzaj != "oslona":
            bryla.translate(App.Vector(0, 0, -geometria_krzywych.BLACHA))
        return bryla
    return _obok(_drobna_czesc(p, m, rodzaj, numer), o, rodzaj, numer)


def _szkielet(p, m, forma):
    """Forma z takim dołem, jakiego wymaga wybrane połączenie z talerzem."""
    if forma.isNull() or not (m.stopka_m or m.jednoczesciowa):
        return forma
    o = mech.obrys_anteny(p)
    if m.jednoczesciowa:
        return mech.detale.jednolita(forma, mech.podstawa(m, o))
    return mech.detale.trzpien(forma, m, mech._grubosc_talerza(m, o))


WPROST_Z_MECHANIKI = {"docisk": lambda m, o: mech.detale.nakretka(m, mech._grubosc_talerza(m, o)), "uszczelka_komory": mech.uszczelka_komory,
                      "uszczelka_oslony": mech.uszczelka_oslony, "podstawa": mech.podstawa, "komora": mech.komora, "oslona": mech.oslona,
                      "zlacze": mech.gniazda, "przewod": mech.przewody,
                      "oring_stopki": lambda m, o: mech.detale.bryla_oringu(m, mech._grubosc_talerza(m, o)), "oring_gniazda": mech.oringi_gniazd}
CZESCI_MECHANIKI = (*WPROST_Z_MECHANIKI, "adapter", "uszczelka", "oring", "nakretka")


def czesc_mechaniki(m, o, rodzaj):
    """Część wspólna dla wszystkich rodzin anten, w położeniu złożenia."""
    if rodzaj in WPROST_Z_MECHANIKI:
        return WPROST_Z_MECHANIKI[rodzaj](m, o)
    z, styk = mech.definicja_zlacza(m), mech.spod_mocowania(m, o)
    if rodzaj == "adapter":
        bryla = mech.adapter(m)
    elif rodzaj == "nakretka":
        bryla = polaczenia.nakretka(z)
        bryla.rotate(App.Vector(), App.Vector(1, 0, 0), 180)
        styk -= z.scianka
    else:
        bryla = polaczenia.uszczelka(z)
        styk += z.rowek[2] - z.przekroj     # wystaje z rowka o tyle, ile się ugnie
    bryla.translate(App.Vector(0, 0, styk))
    return bryla


def _drobna_czesc(p, m, rodzaj, numer):
    if rodzaj == "zacisk":
        return mech.zacisk_kabla(m, p.kabel)
    if rodzaj == "probka":
        return mech.probka_gwintu(m)
    if rodzaj in ("probka_trzpienia", "probka_pierscienia"):
        return mech.detale.probki(m)[rodzaj == "probka_pierscienia"]
    if rodzaj in ("para_antena", "para_obudowa"):
        return polaczenia.probka_pary(mech.definicja_zlacza(m))[rodzaj == "para_obudowa"]
    return geometria.szablon(p, numer, rodzaj == "szablon_duza")


def _obok(bryla, o, rodzaj, numer):
    """Części, które nie należą do złożenia, stoją w rzędzie za anteną."""
    kolejnosc = {"zacisk": 0, "probka": 1, "slupek": 2, "szablon_duza": 2 + 2 * numer, "szablon_mala": 3 + 2 * numer,
                 "para_antena": 1, "para_obudowa": 2, "probka_trzpienia": -1, "probka_pierscienia": -2}[rodzaj]
    odstep = 2 * o.drut + 25
    bryla.translate(App.Vector((kolejnosc - 1) * odstep, 2 * odstep, 0))
    return bryla


class WidokProjektu:
    def __init__(self, widok):
        widok.Proxy = self

    def attach(self, widok):
        self.obiekt = widok.Object

    def getIcon(self):
        return IKONA

    def claimChildren(self):
        return czesci(self.obiekt)

    def doubleClicked(self, widok):
        from . import panel
        panel.pokaz(widok.Object)
        return True

    def dumps(self):
        return None

    def loads(self, stan):
        return None


class WidokMetalu:
    """Rysuje druty i reflektor bez kształtu `Shape`.

    FreeCAD eksportuje do 3MF i STL każdy zaznaczony obiekt z kształtem, nawet ukryty.
    Metal nie jest do druku, więc jego kształt trzymamy poza zasięgiem eksportu.
    """

    def __init__(self, widok):
        widok.Proxy = self

    def attach(self, widok):
        from pivy import coin
        self.punkty, self.sciany = coin.SoCoordinate3(), coin.SoIndexedFaceSet()
        material, wskazowki, korzen = coin.SoMaterial(), coin.SoShapeHints(), coin.SoSeparator()
        reflektor = widok.Object.Rodzaj == "reflektor"
        material.diffuseColor = KOLORY_PODGLADU.get(widok.Object.Rodzaj, MIEDZ)
        material.transparency = 0.75 if reflektor else 0.45 if widok.Object.Rodzaj == "blacha" else 0.0
        wskazowki.vertexOrdering = coin.SoShapeHints.COUNTERCLOCKWISE
        wskazowki.creaseAngle = 0.6
        for wezel in (material, wskazowki, self.punkty, self.sciany):
            korzen.addChild(wezel)
        self._dodaj_linie(korzen, getattr(widok.Object, "OsDrutu", ()), material.diffuseColor[0])
        widok.addDisplayMode(korzen, "Shaded")
        self._rysuj(widok.Object)

    @staticmethod
    def _dodaj_linie(korzen, odcinki, kolor):
        """Drut 2 mm w antenie na 18 m jest cieńszy od piksela, więc prowadzi go linia o stałej grubości na ekranie."""
        if not odcinki:
            return
        from pivy import coin
        styl, barwa, punkty, linie = coin.SoDrawStyle(), coin.SoBaseColor(), coin.SoCoordinate3(), coin.SoLineSet()
        styl.lineWidth, barwa.rgb = 3, kolor
        punkty.point.setValues(0, len(odcinki), [tuple(q) for q in odcinki])
        linie.numVertices.setValues(0, len(odcinki) // 2, [2] * (len(odcinki) // 2))
        osobno = coin.SoSeparator()
        for wezel in (styl, barwa, punkty, linie):
            osobno.addChild(wezel)
        korzen.addChild(osobno)

    def updateData(self, obiekt, nazwa):
        if nazwa == "Podglad":
            self._rysuj(obiekt)

    def _rysuj(self, obiekt):
        punkty, trojkaty = ([], []) if obiekt.Podglad.isNull() else widok_bryl.trojkaty(obiekt.Podglad, 0.1, 0.35)
        self.punkty.point.setNum(0)
        self.sciany.coordIndex.setNum(0)
        self.punkty.point.setValues(0, len(punkty), [tuple(q) for q in punkty])
        indeksy = [i for trojkat in trojkaty for i in (*trojkat, -1)]
        self.sciany.coordIndex.setValues(0, len(indeksy), indeksy)

    def getDisplayModes(self, _):
        return ["Shaded"]

    def getDefaultDisplayMode(self):
        return "Shaded"

    def setDisplayMode(self, tryb):
        return tryb

    def dumps(self):
        return None

    def loads(self, stan):
        return None


# --- Zapis i odczyt ------------------------------------------------------

def odczytaj(projekt):
    pasma = tuple(
        obl.Pasmo(**{pole: getattr(projekt, f"{nazwa}{i}") for nazwa, (pole, _) in DLA_PASMA.items()})
        for i in ((1, 2) if projekt.Podwojna else (1,)))
    return obl.Parametry(pasma, krzywa=krzywe.Krzywa(**_pola(projekt, KRZYWA)), **_pola(projekt, WSPOLNE))


def odczytaj_mechanike(projekt):
    return mech.Mechanika(**_pola(projekt, MECHANIKA))


def odczytaj_swobode(projekt):
    return Swoboda(**_pola(projekt, SWOBODA))


def _pola(projekt, tabela):
    return {pole: getattr(projekt, nazwa) for nazwa, (pole, *_) in tabela.items()}


def zapisz(projekt, p, m, swoboda):
    for tabela, zrodlo in ((WSPOLNE, p), (MECHANIKA, m), (SWOBODA, swoboda), (KRZYWA, p.krzywa)):
        for nazwa, (pole, *_) in tabela.items():
            setattr(projekt, nazwa, getattr(zrodlo, pole))
    for i, pasmo in enumerate(p.pasma, 1):
        for nazwa, (pole, _) in DLA_PASMA.items():
            setattr(projekt, f"{nazwa}{i}", getattr(pasmo, pole))
    projekt.Podwojna = len(p.pasma) == 2


def czesci(projekt):
    return [o for o in projekt.InList if getattr(o, "Projekt", None) == projekt]


# --- Budowa --------------------------------------------------------------

def nowy_projekt(dokument):
    projekt = dokument.addObject("App::FeaturePython", "AntenaQFH")
    projekt.Label = obl.NAZWY_ANTEN[obl.KLASYCZNA]
    Projekt(projekt)
    if App.GuiUp:
        WidokProjektu(projekt.ViewObject)
        projekt.ViewObject.Visibility = True
    return projekt


def buduj(p, m=mech.Mechanika(), swoboda=Swoboda(), projekt=None):
    """Tworzy albo odświeża antenę w jednym kroku cofania. Gdy budowa się nie uda, dokument wraca do stanu sprzed niej."""
    przygotuj(p, m)     # złe dane odrzucamy, zanim cokolwiek zmieni się w dokumencie
    dokument = projekt.Document if projekt else (App.ActiveDocument or App.newDocument("Antena_QFH"))
    dokument.openTransaction(T("Antena QFH"))
    try:
        projekt = projekt or nowy_projekt(dokument)
        zapisz(projekt, p, m, swoboda)
        if "Miejsce" in projekt.PropertiesList:
            from . import obiekty_rury
            obiekty_rury.odswiez_po_antenie(projekt)
        if projekt.Label.rstrip("0123456789") in obl.NAZWY_ANTEN.values():
            # Własnej nazwy użytkownika nie ruszamy.
            projekt.Label = obl.NAZWY_ANTEN[p.topologia]
        return zakoncz_budowe(projekt, potrzebne_czesci(p, m))
    except Exception:
        wycofaj(dokument)
        raise


def wycofaj(dokument):
    """Cofa otwartą transakcję i przelicza dokument, żeby kształty wróciły do zapisanych parametrów."""
    if not getattr(dokument, "HasPendingTransaction", True):
        return
    dokument.abortTransaction()
    dokument.recompute()


def zakoncz_budowe(projekt, potrzebne):
    """Zamyka krok cofania rozpoczęty przez edytor. Po błędzie dokument wraca do stanu sprzed budowy."""
    dokument = projekt.Document
    try:
        _uzgodnij_czesci(projekt, potrzebne)
        dokument.recompute()
        bledy = [c.Label for c in czesci(projekt) if "Invalid" in c.State]
        if bledy:
            raise RuntimeError(T("Nie powstały: ") + ", ".join(bledy) + T(". Szczegóły są w Widoku raportu. Poprzedni model został przywrócony."))
    except Exception:
        wycofaj(dokument)
        raise
    dokument.commitTransaction()
    return projekt


def polozenie_styku(projekt):
    """Wysokość płaszczyzny z = 0 definicji złącza w układzie anteny."""
    if jest_wifi(projekt):
        return _modul(projekt).polozenie_styku(projekt)
    p, m, _ = przygotuj(odczytaj(projekt), odczytaj_mechanike(projekt))
    return mech.spod_mocowania(m, mech.obrys_anteny(p)) - (0 if p.qfh else geometria_krzywych.BLACHA)


def potrzebne_czesci(p, m):
    """[(rodzaj, numer, segment)] w kolejności montażu."""
    p, m, _ = przygotuj(p, m)
    if not p.qfh:
        return _czesci_krzywej(p, m) + _czesci_wyposazenia(m)
    numery = range(len(p.pasma))
    # Obie anteny na jednej rurze to jedna forma, więc drugiej nie ma.
    formy = (0,) if wspolna_forma(p) else numery
    segmenty = range(p.segmenty if geometria.mozna_dzielic(p, obl.uloz(p)) else 1)
    lista = [("walec", n, s) for n in formy for s in segmenty] + [("druty", n, 0) for n in numery]
    lista += _czesci_wyposazenia(m)
    if m.szablony:
        lista += [(f"szablon_{ktora}", n, 0) for n in numery for ktora in (("duza",) if p.keen else ("duza", "mala"))]
    return lista


def _czesci_krzywej(p, m):
    if p.topologia == obl.HELISA:
        nazwy = [("walec", 0), ("walec", 1), ("stopa", 0)]
    else:
        nazwy = [("walec", 0)] + [("slupek", 0)] * p.krzywa.reflektor
    nazwy += [("druty", 0)] + [("reflektor", 0)] * geometria_krzywych.ma_reflektor(p)
    return [(rodzaj, 0, segment) for rodzaj, segment in nazwy]


def _czesci_wyposazenia(m):
    # W konstrukcji jednoczęściowej talerz jest częścią szkieletu.
    lista = [("podstawa", 0, 0)] * (mech.potrzebna_podstawa(m) and not m.jednoczesciowa)
    lista += [(nazwa, 0, 0) for nazwa in ("komora", "oslona", "zacisk") if getattr(m, nazwa)]
    if m.obrotowa:
        lista.append(("docisk", 0, 0))
    if m.stopka_m:
        lista.append(("oring_stopki", 0, 0))
        if m.probka:
            lista += [("probka_trzpienia", 0, 0), ("probka_pierscienia", 0, 0)]
    if m.uszczelniona_komora:
        lista.append(("uszczelka_komory", 0, 0))
        if m.gniazdo_sma and mech._oring_gniazda(m):
            lista.append(("oring_gniazda", 0, 0))
    if m.komora and m.gniazdo_sma:
        lista += [("zlacze", 0, 0), ("przewod", 0, 0)]
    if m.probka and m.mocowanie in (mech.GWINT_ZEWNETRZNY, mech.GWINT_WEWNETRZNY):
        lista.append(("probka", 0, 0))
    if (m.mocowanie == mech.RURA or m.teren or m.stopka_m) and m.oslona and m.uszczelka and m.oslona_mocowanie == mech.NA_WKRETY:
        lista.append(("uszczelka_oslony", 0, 0))
    if m.mocowanie == mech.ZLACZE:
        lista += _czesci_zlacza(m, mech.definicja_zlacza(m))
    return lista


def _czesci_zlacza(m, z):
    if z.rodzaj == definicja.OBEJMA:
        return []
    lista = [("adapter", 0, 0)]
    if z.uszczelka != definicja.BEZ_USZCZELKI:
        lista.append(("uszczelka" if z.uszczelka == definicja.TPU else "oring", 0, 0))
    if z.rodzaj == definicja.GWINT and z.montaz == definicja.NAKRETKA:
        lista.append(("nakretka", 0, 0))
    return lista + [("para_antena", 0, 0), ("para_obudowa", 0, 0)] * m.probka


def wspolna_forma(p):
    return p.qfh and p.na_rurze and len(p.pasma) == 2 and obl.uloz(p).miesci_sie


def _usun_stary_metal(projekt):
    """Do wersji 0.2 druty miały kształt, więc trafiały do plików 3MF. Zwraca, czy coś usunięto."""
    stare = [c for c in czesci(projekt) if c.Rodzaj in METALOWE and "Shape" in c.PropertiesList]
    for czesc in stare:
        projekt.Document.removeObject(czesc.Name)
    return bool(stare)


def odswiez_metal(projekt):
    """Zamienia druty ze starego projektu na sam podgląd. Wymiarów ani brył do druku nie rusza."""
    widoczne = metal_widoczny(projekt)
    if not _usun_stary_metal(projekt):
        return
    potrzebne = potrzebne_czesci(odczytaj(projekt), odczytaj_mechanike(projekt))
    for klucz in potrzebne:
        if klucz[0] in METALOWE:
            czesc = _nowa_czesc(projekt, *klucz)
            czesc.Label = _etykieta(projekt, *klucz)
            czesc.recompute()
    pokaz_metal(projekt, widoczne)


def pokaz_metal(projekt, widoczny, bez=()):
    for czesc in czesci(projekt):
        if czesc.Rodzaj in METALOWE:
            czesc.Visibility = widoczny and czesc.Rodzaj not in bez


def zlacza(projekt):
    return [c for c in czesci(projekt) if c.Rodzaj == "zlacze"]


PRZESWIETLONE = 78      # %, żeby przez drukowane części było widać złącze


def przeswietl(projekt, tak):
    for czesc in drukowane(projekt):
        czesc.ViewObject.Transparency = PRZESWIETLONE if tak else _przezroczystosc(czesc.Rodzaj, czesc.Numer)


def _przezroczystosc(rodzaj, numer):
    """Przez zewnętrzny walec i osłonę zawsze musi być widać wnętrze."""
    if rodzaj in ("oslona", "rura"):
        return 75
    return 65 if rodzaj == "walec" and numer == 1 else 0


def _bez_przechylu(kierunek):
    """Obrót kamery patrzącej w zadanym kierunku, z osią Z anteny pionowo na ekranie."""
    tyl = App.Vector(*kierunek).normalize() * -1
    prawo = App.Vector(0, 0, 1).cross(tyl).normalize()
    return App.Rotation(prawo, tyl.cross(prawo), tyl, "ZXY")


def przybliz(czesc, kierunek):
    """Kamera na jedną część, z otoczeniem, po którym widać, gdzie ona siedzi."""
    import FreeCADGui as Gui
    from pivy import coin
    ramka = ksztalt_czesci(czesc).BoundBox
    ramka.enlarge(0.6 * ramka.DiagonalLength)
    widok = Gui.activeDocument().activeView()
    kamera = widok.getCameraNode()
    # Wprost na kamerze: `setCameraOrientation` obraca widok animacją, która potem zepsułaby ustawiony kadr.
    kamera.orientation.setValue(coin.SbRotation(*_bez_przechylu(kierunek).Q))
    pudlo = coin.SbBox3f(ramka.XMin, ramka.YMin, ramka.ZMin, ramka.XMax, ramka.YMax, ramka.ZMax)
    kamera.viewBoundingBox(pudlo, widok.getSize()[0] / widok.getSize()[1], 1.0)


def metal_widoczny(projekt):
    return any(c.Visibility for c in czesci(projekt) if c.Rodzaj in METALOWE)


def _uzgodnij_czesci(projekt, potrzebne):
    _usun_stary_metal(projekt)
    istniejace = {(o.Rodzaj, o.Numer, o.Segment): o for o in czesci(projekt)}
    for klucz, obiekt in istniejace.items():
        if klucz not in potrzebne:
            projekt.Document.removeObject(obiekt.Name)
    for klucz in potrzebne:
        czesc = istniejace.get(klucz) or _nowa_czesc(projekt, *klucz)
        czesc.Label = _etykieta(projekt, *klucz)


def _nowa_czesc(projekt, rodzaj, numer, segment):
    metal = rodzaj in METALOWE
    czesc = projekt.Document.addObject("App::FeaturePython" if metal else "Part::FeaturePython", f"QFH_{rodzaj}_{numer + 1}")
    if metal:
        czesc.addProperty("Part::PropertyPartShape", "Podglad", "QFH", T("Kształt metalu, tylko do podglądu"))
    Czesc(czesc, projekt, rodzaj, numer, segment)
    if App.GuiUp and metal:
        WidokMetalu(czesc.ViewObject)
    elif App.GuiUp:
        widok = czesc.ViewObject
        widok.Proxy = 0
        widok.ShapeColor = {"walec": KOLORY[numer], "stopa": KOLORY[1], "slupek": KOLORY[1]}.get(rodzaj, KOLOR_MECHANIKI)
        widok.DisplayMode = "Shaded"
        widok.Transparency = _przezroczystosc(rodzaj, numer)
    return czesc


NAZWY = {"docisk": T("Nakrętka trzpienia szkieletu"), "uszczelka_komory": T("Uszczelka komory TPU"), "oring_stopki": T("O-ring pod kołnierz szkieletu (kup 1)"),
         "oring_gniazda": T("O-ring 6 × 1 pod gniazdo SMA (kup)"), "probka_trzpienia": T("Próbka trzpienia"), "probka_pierscienia": T("Próbka nakrętki"), "stopa": T("Stopa krzyżaka"), "slupek": T("Słupek dystansowy (wydrukuj {0})").format(SLUPKOW), "reflektor": T("Reflektor z blachy"),
         "podstawa": T("Podstawa"), "komora": T("Komora LNA"), "przewod": T("Kabel w puszce"), "oslona": T("Osłona"), "zacisk": T("Zacisk kabla"),
         "probka": T("Próbka gwintu"), "szablon_duza": T("Szablon do gięcia, duża pętla"),
         "szablon_mala": T("Szablon do gięcia, mała pętla"), "adapter": T("Adapter złącza"),
         "uszczelka": T("Uszczelka TPU (wydrukuj 2)"), "uszczelka_oslony": T("Uszczelka osłony TPU"), "oring": T("O-ring (kup 2)"), "nakretka": T("Nakrętka od środka obudowy"),
         "para_antena": T("Próbka złącza, strona anteny"), "para_obudowa": T("Próbka złącza, strona obudowy")}
NAZWY_SZKIELETOW = {obl.WALEC: "Walec", obl.AZUROWY: T("Walec ażurowy"), obl.SKRZYDLA: T("Skrzydła"),
                    obl.WSPORNIKI: T("Wsporniki")}


def _etykieta(projekt, rodzaj, numer, segment):
    if _modul(projekt):
        return _modul(projekt).etykieta(projekt, rodzaj, numer, segment)
    if rodzaj in ("zlacze", "komora"):
        return _etykieta_puszki(projekt, rodzaj)
    if rodzaj == "oring_stopki":
        return T("O-ring {0:g} × {1:g} pod kołnierz szkieletu (kup 1)").format(*mech.detale.oring(projekt.MStopkaM))
    if rodzaj == "walec" and projekt.Topologia == obl.HELISA:
        return T("Płyta krzyżaka {0} {1} MHz").format('AB'[segment], _pasma_czesci(projekt, 0))
    if rodzaj == "walec" and projekt.Topologia == obl.SPIRALA:
        return T("Tarcza spirali {0} MHz").format(_pasma_czesci(projekt, 0))
    if rodzaj == "walec":
        koniec = T(", część {0}").format(segment + 1) if projekt.Segmenty > 1 else ""
        return f"{NAZWY_SZKIELETOW[projekt.Szkielet]} {_pasma_formy(projekt, numer)} MHz{koniec}"
    if rodzaj == "druty" or rodzaj.startswith("szablon"):
        return f"{NAZWY.get(rodzaj, T('Druty'))} {_pasma_czesci(projekt, numer)} MHz"
    if "Miejsce" in projekt.PropertiesList:
        nazwa = T("Głowica rury") if rodzaj == "podstawa" else NAZWY[rodzaj]
        return f"{nazwa} {_pasma_czesci(projekt, 0)} MHz"
    return NAZWY[rodzaj]


def _etykieta_puszki(projekt, rodzaj):
    if rodzaj == "zlacze":
        return T("Złącze {0}").format(T(GNIAZDA[projekt.MGniazdoTyp].nazwa))
    return NAZWY["komora"] if projekt.MSlupki else T("Puszka ze złączem")


def _pasma_czesci(projekt, numer):
    f, szerokosc = (getattr(projekt, f"{nazwa}{numer + 1}") for nazwa in ("Czestotliwosc", "Pasmo"))
    # Środek szerokiego pasma nic nie mówi, a przy dwóch oknach wypada w przerwie.
    return f"{f - szerokosc / 2:.0f}-{f + szerokosc / 2:.0f}" if szerokosc > 0.1 * f else f"{f:.0f}"


def _pasma_formy(projekt, numer):
    if wspolna_forma(obl.normalizuj(odczytaj(projekt))[0]):
        return "+".join(_pasma_czesci(projekt, n) for n in (0, 1))
    return _pasma_czesci(projekt, numer)


# --- Eksport -------------------------------------------------------------

def drukowane(projekt):
    """Części z plastiku; drutów i blachy nikt nie wydrukuje."""
    return [c for c in czesci(projekt) if c.Rodzaj not in METALOWE and not c.Shape.isNull()]


def ile_sztuk(czesc):
    # Dwie uszczelki: między anteną a adapterem i między adapterem a obudową.
    return {"slupek": SLUPKOW, "uszczelka": 2}.get(czesc.Rodzaj, 1)


def _nazwa_pliku(projekt, czesc):
    if _modul(projekt):
        return _modul(projekt).nazwa_pliku(projekt, czesc)
    if czesc.Rodzaj == "walec" and projekt.Topologia in (obl.HELISA, obl.SPIRALA):
        nazwa = "krzyzak_" + "AB"[czesc.Segment] if projekt.Topologia == obl.HELISA else "tarcza"
        return f"{projekt.Topologia}_{_pasma_czesci(projekt, 0)}MHz_{nazwa}"
    if czesc.Rodzaj == "walec":
        pasma = _pasma_formy(projekt, czesc.Numer).replace("+", "_")
        koniec = f"_cz{czesc.Segment + 1}" if projekt.Segmenty > 1 else ""
        return f"QFH_{pasma}MHz_{projekt.Szkielet}{koniec}"
    if czesc.Rodzaj.startswith("szablon"):
        return f"QFH_{_pasma_czesci(projekt, czesc.Numer)}MHz_{czesc.Rodzaj}"
    return f"{_przedrostek(projekt)}_{czesc.Rodzaj}"


def _oslona_z_kopula(czesc):
    """Kopuły i ostrołuku nie da się postawić na czubku, więc drukuje się je krawędzią na stole."""
    return czesc.Rodzaj == "oslona" and czesc.Projekt.MOslonaKsztalt in (mech.OSLONA_KOPULA, mech.OSLONA_OSTROLUK)


def bryla_do_druku(czesc):
    """Wspólne ułożenie dla kontroli wymiarów i eksportu."""
    bryla = czesc.Shape.copy()
    # Część obrócona w dokumencie ma się drukować tak samo jak nieobrócona.
    bryla.Placement = App.Placement()
    if czesc.Rodzaj in ("oslona", "adapter", "para_antena") and not _oslona_z_kopula(czesc):
        # Zamkniętym końcem na stole: osłona dnem, adapter kołnierzem, gwintem do góry.
        bryla.rotate(App.Vector(), App.Vector(1, 0, 0), 180)
    if czesc.Rodzaj == "listwa":
        bryla.rotate(App.Vector(), App.Vector(1, 0, 0), 90)
    if hasattr(_modul(czesc.Projekt), "do_druku"):
        _modul(czesc.Projekt).do_druku(czesc.Projekt, czesc.Rodzaj, bryla)
    if czesc.Rodzaj == "walec" and czesc.Projekt.Topologia == obl.HELISA:
        # Płyty krzyżaka drukuje się na płasko.
        kat = geometria_krzywych.KATY_PLYT[czesc.Segment] * (1 if czesc.Projekt.Prawoskretna else -1)
        bryla.rotate(App.Vector(), App.Vector(0, 0, 1), -kat)
        bryla.rotate(App.Vector(), App.Vector(1, 0, 0), 90)
    return bryla


def siatka_do_druku(czesc):
    """Siatka w położeniu drukowania: na środku stołu, osłona do góry dnem."""
    bryla = bryla_do_druku(czesc)
    siatka = szczelna(bryla)
    # Ramka siatki jest dokładna; ramka bryły ze spiralą bywa za duża i część wisiałaby nad stołem.
    ramka = siatka.BoundBox
    siatka.translate(-ramka.Center.x, -ramka.Center.y, -ramka.ZMin)
    return siatka


def eksportuj_stl(projekt, katalog):
    pliki = []
    for czesc in drukowane(projekt):
        plik = os.path.join(katalog, _nazwa_pliku(projekt, czesc) + ".stl")
        siatka_do_druku(czesc).write(plik)
        pliki.append(plik)
    return pliki


def eksportuj_3mf(projekt, katalog):
    """Drukowane części w jednym pliku, każda jako osobny obiekt; uszczelki TPU w drugim, bo to inny materiał."""
    twarde = [c for c in drukowane(projekt) if c.Rodzaj not in MIEKKIE]
    miekkie = [c for c in drukowane(projekt) if c.Rodzaj in MIEKKIE]
    pliki = [_zapisz_3mf(projekt, twarde, os.path.join(katalog, f"{_przedrostek(projekt)}_do_druku.3mf"))]
    if miekkie:
        pliki.append(_zapisz_3mf(projekt, miekkie, os.path.join(katalog, f"{_przedrostek(projekt)}_uszczelki_TPU.3mf")))
    return pliki


def _przedrostek(projekt):
    if _modul(projekt):
        return _modul(projekt).przedrostek(projekt)
    # Dwie anteny jednej stacji trafiają do jednego katalogu, więc ich pliki muszą się różnić nazwą.
    return f"QFH_{_pasma_czesci(projekt, 0)}MHz" if "Miejsce" in projekt.PropertiesList else "QFH"


def _zapisz_3mf(projekt, lista, plik):
    return zapisz_uklad_3mf([(_nazwa_pliku(projekt, c), c.Label, siatka_do_druku(c), ile_sztuk(c)) for c in lista], plik)


def zapisz_uklad_3mf(pozycje, plik):
    """`pozycje`: [(nazwa, etykieta, siatka, sztuk)]. Części stoją obok siebie, każda jako osobny obiekt."""
    import Mesh
    aktywny = App.ActiveDocument
    # FreeCAD zapisuje 3MF tylko z obiektów dokumentu, więc układamy je w ukrytym, roboczym.
    roboczy = App.newDocument("Druk_3MF", hidden=True, temp=True)
    try:
        x = 0.0
        for nazwa, etykieta, siatka, sztuk in pozycje:
            szerokosc = siatka.BoundBox.XLength
            for _ in range(sztuk):
                kopia = siatka.copy()
                kopia.translate(x + szerokosc / 2, 0, 0)
                x += szerokosc + 10
                obiekt = roboczy.addObject("Mesh::Feature", nazwa)
                obiekt.Label, obiekt.Mesh = etykieta, kopia
        Mesh.export(roboczy.Objects, plik)
    finally:
        App.closeDocument(roboczy.Name)
        if aktywny:
            App.setActiveDocument(aktywny.Name)
    return plik


def eksportuj_step(projekt, katalog):
    """Całe złożenie z drutami w jednym pliku, do dalszego projektowania."""
    plik = os.path.join(katalog, f"{_przedrostek(projekt)}_zlozenie.step")
    Part.Compound([ksztalt_czesci(c) for c in czesci(projekt) if not ksztalt_czesci(c).isNull()]).exportStep(plik)
    return [plik]
