"""Pełny projekt anteny jako JSON i wymiary QFH zdjęte suwmiarką.

Format `GeneratorAnten-QFH-2`. Pliki `GeneratorAnten-QFH-1` z wersji 10 i 11 otwierają się: pola dodane później dostają wartości domyślne.
Plik opisuje ustawienia projektu, a nie bryły: po wczytaniu program buduje model od nowa.
To inny format niż definicja złącza `studio.zlacze-montazowe`, którą wymienia się z generatorem obudów.
"""
import json
import os
import tempfile
from dataclasses import asdict, fields, replace
from math import hypot, isfinite, pi, sqrt
from pathlib import Path

from qfh_studio.jezyk import T

from . import krzywe, mechanika as mech, obliczenia as o, strojenie
from .konstrukcje.zlacza import GNIAZDA
from .montaz import definicja, gwinty

FORMAT, WERSJA = "GeneratorAnten-QFH", 2
NAJWIEKSZY_PLIK = 500_000       # znaków; projekt ma kilka tysięcy
NAJWIEKSZA_LICZBA = 1e6         # żaden wymiar ani częstotliwość nie jest większa
WYMIARY = ("srednica_zewnetrzna", "duza", "mala")
# Pola, które ma każdy plik od podanej wersji formatu. W starszym pliku ich brak oznacza wartość domyślną.
# Wersja 1 to pliki z 10.0 i 11.0; sześć pól mechaniki doszło w 11.0, a pozostałe w 12.0.
DODANE = {2: {"antena": ("rura_scianka",),
              "mechanika": ("obrotowa", "romby_klosza", "romby_bazy", "podzialka", "wypuklosc", "uszczelniona_komora", "jednoczesciowa")}}

# Krotka (od, do) to zakres liczby, lista to dozwolone wartości. Pola bez wpisu muszą tylko mieć właściwy typ i rozsądną wielkość.
ZAKRESY = {
    "antena": dict(
        drut=(0.3, 30.0), scianka=(o.SCIANKA_MIN, o.SCIANKA_MAX), luz_drutu=(0.0, 2.0), luz_pasowania=(0.0, 2.0), promien_giecia=(0.15, 60.0),
        smuklosc=(o.SMUKLOSC_MIN, o.SMUKLOSC_MAX), skret=(o.SKRET_MIN, o.SKRET_MAX), topologia=list(o.TOPOLOGIE),
        szkielet=[o.WALEC, o.AZUROWY, o.SKRZYDLA, o.WSPORNIKI], rura=(0.3, 0.7), wsporniki=(1, 12), segmenty=(1, 8), stopka=(0.0, 400.0),
        kabel=(0.5, 20.0), obnizenie=(0.0, 1.0), obrot=(0.0, 360.0), opor=(10.0, 1000.0), swr_cel=(1.05, 20.0), osiowosc_cel=(0.1, 40.0),
        zysk_cel=(-30.0, 30.0), elewacja_cel=(0.0, 90.0), rura_scianka=(0.0, o.RURA_SCIANKA_MAX)),
    "pasmo": dict(f=(o.F_MIN, o.F_MAX), szerokosc=(0.0, o.SZEROKOSC_MAX * o.F_MAX), skala=(0.6, 1.3), dlugosc=(0.0, 5.0),
                  rozstrojenie=(-0.5, 0.5), przerwa_od=(0.0, o.F_MAX), przerwa_do=(0.0, o.F_MAX)),
    "krzywa": dict(ramiona=(1, 8), rodzaj=[krzywe.ARCHIMEDES, krzywe.LOGARYTMICZNA]),
    "mechanika": dict(
        mocowanie=list(mech.MOCOWANIA), gwint=[*gwinty.GWINTY, "wlasny"], gwint_srednica=(6.0, 120.0), gwint_skok=(0.5, 6.0), luz_gwintu=(0.0, 2.0),
        dlugosc=(6.0, 120.0), srednica_rury=(8.0, 120.0), sruba=list(mech.SRUBY), rozstaw=(5.0, 500.0), grubosc=(3.0, 20.0),
        oslona_scianka=(0.8, 5.0), oslona_luz=(0.0, 50.0), plytka_dlugosc=(5.0, 200.0), plytka_szerokosc=(5.0, 200.0),
        komora_wysokosc=(5.0, 200.0), oslona_ksztalt=[mech.OSLONA_WALEC, mech.OSLONA_OSTROLUK, mech.OSLONA_KOPULA, mech.OSLONA_STOZEK],
        oslona_mocowanie=[mech.NA_WKRETY, mech.NA_GWINT, mech.NA_BAGNET, mech.NA_ZATRZASK], oslona_zapas=(0.0, 200.0), gniazdo_typ=list(GNIAZDA),
        stopka_m=[0, *mech.detale.ROZMIARY], luz_stopki=(mech.detale.LUZ_MIN, mech.detale.LUZ_MAX), teren=[0, 1, 2], podzialka=(3.0, 12.0),
        wypuklosc=(0.3, 1.2)),
    "strojenie": dict(srednica_max=(0.0, 3000.0), wysokosc_max=(0.0, 5000.0)),
    "wymiary_mm": dict(srednica_zewnetrzna=(0.1, 3000.0), duza=(0.1, 5000.0), mala=(0.1, 5000.0)),
}
JEDNOSTKI = {"antena": dict(drut="mm", scianka="mm", promien_giecia="mm", kabel="mm", stopka="mm", opor="Ω", obrot="°", elewacja_cel="°", rura_scianka="mm"),
             "pasmo": dict(f="MHz", szerokosc="MHz", przerwa_od="MHz", przerwa_do="MHz"), "wymiary_mm": dict.fromkeys(WYMIARY, "mm"),
             "strojenie": dict(srednica_max="mm", wysokosc_max="mm")}


class BladProjektu(ValueError):
    """Pliku nie da się wczytać. Treść mówi, które pole poprawić."""


# --- Wymiary z suwmiarki --------------------------------------------------

def pomiar(p, zewn=False):
    """[średnica po zewnętrznej stronie drutu, wysokość dużej ramki, wysokość małej] gotowej anteny.

    Wysokości są w osi drutu; z `zewn` po jego zewnętrznej stronie, czyli większe o jedną średnicę drutu.
    """
    a = o.uloz(p).petle[0]
    dodatek = p.drut if zewn else 0
    return [round(x, 6) for x in (2 * a.promien + p.drut, a.duza + dodatek, a.mala + dodatek)]


def odwroc(p, wymiary, zewn=False):
    """Parametry anteny, która ma dokładnie podane wymiary. Odwrotność `obliczenia.petle_z_wspolczynnikow`."""
    if p.topologia != o.KLASYCZNA or len(p.pasma) != 1:
        raise ValueError(T("Wymiary z suwmiarki działają dla jednej klasycznej QFH. Wyłącz drugą antenę albo wybierz QFH klasyczną."))
    d, h, l = wymiary
    b = p.pasma[0]
    d -= p.drut
    if zewn:
        h -= p.drut
        l -= p.drut
    if d <= 0:
        raise ValueError(T("Średnica z drutem {0:g} mm jest mniejsza niż sam drut {1:g} mm.").format(wymiary[0], p.drut))
    if not 0 < l < h:
        raise ValueError(T("Mała ramka ({0:g} mm) musi być niższa od dużej ({1:g} mm).").format(wymiary[2], wymiary[1]))
    if d > 3000 or h > 5000:
        raise ValueError(T("Wymiary anteny są większe niż 3 × 5 m."))
    # Skala (kalibracja) mnoży wymiary przy budowie, więc tutaj je przez nią dzielimy. Inaczej zadziałałaby dwa razy.
    a, c = [2 * (d + hypot(z, pi * d * p.skret)) for z in (h, l)]
    pod_pierwiastkiem = ((a + c) / (4 * d) - 1) ** 2 - (pi * p.skret) ** 2
    if pod_pierwiastkiem <= 0:
        raise ValueError(T("Z tych wymiarów nie wynika żaden kształt pętli. Sprawdź średnicę, wysokości i skręt."))
    b = replace(b, dlugosc=(a + c) / (2 * o.dlugosc_fali(b.f) * b.skala), rozstrojenie=(a - c) / (a + c))
    wynik = replace(p, pasma=(b,), smuklosc=1 / sqrt(pod_pierwiastkiem))
    gotowy = o.normalizuj(wynik)[0]
    if any(abs(x - y) > 0.00001 for x, y in zip(pomiar(gotowy, zewn), wymiary)):
        raise ValueError(_powod_zakresu(wynik, gotowy))
    return wynik


def _powod_zakresu(chciane, gotowe):
    """Który z limitów generatora nie pozwolił zbudować anteny o wpisanych wymiarach."""
    if abs(chciane.smuklosc - gotowe.smuklosc) > 1e-9:
        return T("Stosunek średnicy do wysokości wychodzi {0:.3f}, a generator buduje {1:g}-{2:g}. Popraw średnicę albo wysokości ramek.").format(chciane.smuklosc, o.SMUKLOSC_MIN, o.SMUKLOSC_MAX)
    if abs(chciane.drut - gotowe.drut) > 1e-9:
        return T("Drut {0:g} mm jest za gruby dla tej częstotliwości: generator dopuszcza do {1:.2f} mm.").format(chciane.drut, gotowe.drut)
    if abs(chciane.skret - gotowe.skret) > 1e-9:
        return T("Skręt {0:g} obrotu jest poza zakresem {1:g}-{2:g}.").format(chciane.skret, o.SKRET_MIN, o.SKRET_MAX)
    return T("Tych wymiarów generator nie odtworzy dokładnie. Sprawdź częstotliwość, kalibrację i średnicę drutu.")


def skalowane(p, procent):
    """Ta sama antena z osiami drutu pomnożonymi przez `procent` / 100. Drut zostaje, więc średnica gotowa to d + (D - d) · k."""
    d, h, l = pomiar(p)
    bez_kalibracji = replace(p, pasma=(replace(p.pasma[0], skala=1.0),))
    k = procent / 100
    return odwroc(bez_kalibracji, [p.drut + (d - p.drut) * k, h * k, l * k])


NAJDLUZSZA_SERIA = 21


def procenty_serii(od, do, krok):
    """Skale serii w procentach, od najmniejszej. Zawsze z obiema granicami, nawet gdy krok ich nie trafia."""
    if not 50 <= od <= do <= 150:
        raise ValueError(T("Seria ma zakres od {0:g} do {1:g}%, a dozwolone jest 50-150% i „od” nie większe niż „do”.").format(od, do))
    if krok < 0.5:
        raise ValueError(T("Krok serii {0:g}% jest za mały. Najmniejszy to 0,5%.").format(krok))
    ile = int((do - od) / krok + 1e-9) + 1
    skale = [round(od + i * krok, 3) for i in range(ile)]
    if do - skale[-1] > 1e-6:
        skale.append(round(do, 3))
    if len(skale) > NAJDLUZSZA_SERIA:
        raise ValueError(T("Seria miałaby {0} anten, a najwyżej może mieć {1}. Zwiększ krok albo zawęź zakres.").format(len(skale), NAJDLUZSZA_SERIA))
    return skale


def wolny_katalog(folder, nazwa):
    """Pierwsza nieużywana nazwa: `nazwa`, `nazwa_2`, `nazwa_3`… Seria nigdy nie nadpisuje poprzedniej."""
    kandydat, numer = Path(folder) / nazwa, 1
    while kandydat.exists():
        numer += 1
        kandydat = Path(folder) / f"{nazwa}_{numer}"
    return kandydat


# --- Zapis ----------------------------------------------------------------

def zapisz(p, m, s):
    """Tekst JSON z pełnymi ustawieniami projektu."""
    dane = dict(format=f"{FORMAT}-{WERSJA}", antena=asdict(p), mechanika=asdict(m), strojenie=asdict(s))
    if m.suwmiarka:
        dane["wymiary_mm"] = dict(zip(WYMIARY, pomiar(p, m.po_zewnatrz)))
    return json.dumps(dane, ensure_ascii=False, indent=2, allow_nan=False)


def zapisz_plik(sciezka, tekst):
    """Najpierw cały plik obok, potem podmiana. Przerwany zapis nie zostawia uciętego projektu w miejscu dobrego."""
    sciezka = Path(sciezka)
    uchwyt, tymczasowy = tempfile.mkstemp(dir=sciezka.parent, prefix=sciezka.name + ".", suffix=".tmp")
    try:
        with os.fdopen(uchwyt, "w", encoding="utf-8") as plik:
            plik.write(tekst)
        os.replace(tymczasowy, sciezka)
    except BaseException:
        if os.path.exists(tymczasowy):
            os.unlink(tymczasowy)
        raise


# --- Odczyt ---------------------------------------------------------------

def wczytaj(tekst):
    """(parametry, mechanika, swoboda) z tekstu JSON. Błąd mówi, które pole poprawić i w jakim zakresie."""
    if len(tekst) > NAJWIEKSZY_PLIK:
        raise BladProjektu(T("Plik ma {0} znaków, a projekt anteny najwyżej {1}. To nie jest projekt Generatora Anten.").format(len(tekst), NAJWIEKSZY_PLIK))
    dane = _odczytaj_json(tekst)
    wersja = _wersja(dane)
    oczekiwane = {"format", "antena", "mechanika", "strojenie"}
    _te_same_pola(dane, oczekiwane | ({"wymiary_mm"} & set(dane)), "", ())
    wzory = {"antena": asdict(o.Parametry((o.Pasmo(1500.0),))), "mechanika": asdict(mech.Mechanika()), "strojenie": asdict(strojenie.Swoboda())}
    for nazwa, wzor in wzory.items():
        dane[nazwa] = _uzupelniony(dane[nazwa], wzor, nazwa, wersja)
    a = dane["antena"]
    _sprawdz_slownik(a, wzory["antena"], "antena", "antena", zlozone=("pasma", "krzywa"))
    _sprawdz_slownik(a["krzywa"], wzory["antena"]["krzywa"], "antena.krzywa", "krzywa")
    _sprawdz_pasma(a["pasma"], wzory["antena"]["pasma"][0])
    _sprawdz_slownik(dane["mechanika"], wzory["mechanika"], "mechanika", "mechanika")
    _sprawdz_slownik(dane["strojenie"], wzory["strojenie"], "strojenie", "strojenie")
    a["pasma"] = tuple(o.Pasmo(**b) for b in a["pasma"])
    a["krzywa"] = krzywe.Krzywa(**a["krzywa"])
    p, m, s = o.Parametry(**a), mech.Mechanika(**dane["mechanika"]), strojenie.Swoboda(**dane["strojenie"])
    _sprawdz_zlacze(m)
    if m.suwmiarka:
        p = _z_wymiarow(p, m, dane)
    elif "wymiary_mm" in dane:
        raise BladProjektu(T("Pole „wymiary_mm” ma sens tylko z „mechanika.suwmiarka”: true. Usuń je albo włącz wymiary z suwmiarki."))
    return p, m, s


def _odczytaj_json(tekst):
    def stala(nazwa):
        raise BladProjektu(T("W pliku jest „{0}”. Projekt przyjmuje tylko zwykłe, skończone liczby.").format(nazwa))
    try:
        dane = json.loads(tekst, parse_constant=stala)
    except json.JSONDecodeError as blad:
        raise BladProjektu(T("To nie jest poprawny JSON: wiersz {0}, kolumna {1}. {2}").format(blad.lineno, blad.colno, blad.msg)) from None
    except RecursionError:
        raise BladProjektu(T("Plik jest zagnieżdżony zbyt głęboko. To nie jest projekt Generatora Anten.")) from None
    if not isinstance(dane, dict):
        raise BladProjektu(T("Projekt anteny to obiekt JSON w nawiasach klamrowych, a w pliku jest co innego."))
    return dane


def _wersja(dane):
    znacznik = dane.get("format")
    if znacznik == definicja.FORMAT:
        raise BladProjektu(T("To definicja złącza montażowego, a nie projekt anteny. Wczytaj ją przyciskiem JSON w sekcji „Mocowanie”."))
    if not isinstance(znacznik, str) or not znacznik.startswith(FORMAT + "-"):
        raise BladProjektu(T("To nie jest projekt Generatora Anten: brakuje pola „format” o wartości „{0}-{1}”.").format(FORMAT, WERSJA))
    numer = znacznik[len(FORMAT) + 1:]
    if not numer.isdigit() or int(numer) < 1:
        raise BladProjektu(T("Nieznana wersja formatu „{0}”. Ten program czyta wersje od 1 do {1}.").format(znacznik, WERSJA))
    if int(numer) > WERSJA:
        raise BladProjektu(T("Plik zapisał nowszy program (format {0}), a ten czyta wersje od 1 do {1}. Zaktualizuj Generator Anten.").format(numer, WERSJA))
    return int(numer)


def _uzupelniony(dane, wzor, sekcja, wersja):
    """Dopisuje domyślne wartości pól, których w tej wersji formatu jeszcze nie było."""
    if not isinstance(dane, dict):
        raise BladProjektu(T("Pole „{0}” ma być obiektem z ustawieniami, a nie pojedynczą wartością.").format(sekcja))
    nowe = dict(dane)
    for od_wersji, sekcje in DODANE.items():
        if wersja < od_wersji:
            for pole in sekcje.get(sekcja, ()):
                nowe.setdefault(pole, wzor[pole])
    return nowe


def _te_same_pola(dane, oczekiwane, sciezka, zbedne_dozwolone):
    przedrostek = sciezka + "." if sciezka else ""
    brak = sorted(set(oczekiwane) - set(dane))
    nadmiar = sorted(set(dane) - set(oczekiwane) - set(zbedne_dozwolone))
    if brak:
        raise BladProjektu(T("Brakuje pól: {0}.").format(", ".join(przedrostek + x for x in brak)))
    if nadmiar:
        raise BladProjektu(T("Nieznane pola: {0}. Usuń je albo popraw literówkę w nazwie.").format(", ".join(przedrostek + x for x in nadmiar)))


def _sprawdz_slownik(dane, wzor, sciezka, tabela, zlozone=()):
    """`zlozone` to pola, które same są obiektami albo listami i mają własne sprawdzenie."""
    if not isinstance(dane, dict):
        raise BladProjektu(T("Pole „{0}” ma być obiektem z ustawieniami, a nie pojedynczą wartością.").format(sciezka))
    _te_same_pola(dane, wzor, sciezka, ())
    for pole, wzorzec in wzor.items():
        if pole not in zlozone:
            _sprawdz_pole(dane[pole], wzorzec, f"{sciezka}.{pole}", ZAKRESY.get(tabela, {}).get(pole), JEDNOSTKI.get(tabela, {}).get(pole, ""))


def _sprawdz_pasma(pasma, wzor):
    if not isinstance(pasma, list) or len(pasma) not in (1, 2):
        raise BladProjektu(T("Pole „antena.pasma” ma być listą jednego albo dwóch pasm."))
    for i, pasmo in enumerate(pasma):
        _sprawdz_slownik(pasmo, wzor, f"antena.pasma[{i}]", "pasmo")
        if pasmo["szerokosc"] > o.SZEROKOSC_MAX * pasmo["f"]:
            raise BladProjektu(T("Pole „antena.pasma[{0}].szerokosc” ma wartość {1:g} MHz, a najwyżej może mieć {2:g} MHz ({3:.0f}% częstotliwości).").format(i, pasmo["szerokosc"], o.SZEROKOSC_MAX * pasmo["f"], 100 * o.SZEROKOSC_MAX))


def _sprawdz_pole(wartosc, wzor, sciezka, zakres, jednostka):
    pokaz = json.dumps(wartosc, ensure_ascii=False)[:40]
    if isinstance(wzor, bool):
        if not isinstance(wartosc, bool):
            raise BladProjektu(T("Pole „{0}” przyjmuje true albo false, a ma wartość {1}.").format(sciezka, pokaz))
        return
    if isinstance(wzor, str):
        if not isinstance(wartosc, str):
            raise BladProjektu(T("Pole „{0}” ma być tekstem w cudzysłowie, a ma wartość {1}.").format(sciezka, pokaz))
    elif isinstance(wartosc, bool) or not isinstance(wartosc, int if isinstance(wzor, int) else (int, float)):
        rodzaj = T("liczbą całkowitą") if isinstance(wzor, int) else T("liczbą")
        raise BladProjektu(T("Pole „{0}” ma być {1}, a ma wartość {2}.").format(sciezka, rodzaj, pokaz))
    elif not isfinite(wartosc) or abs(wartosc) > NAJWIEKSZA_LICZBA:
        raise BladProjektu(T("Pole „{0}” ma wartość {1:g}, a żadna liczba w projekcie nie przekracza {2:g}.").format(sciezka, wartosc, NAJWIEKSZA_LICZBA))
    if isinstance(zakres, list):
        if wartosc not in zakres:
            raise BladProjektu(T("Pole „{0}” ma wartość {1}. Dozwolone: {2}.").format(sciezka, pokaz, ", ".join(map(str, zakres))))
    elif zakres:
        _sprawdz_zakres(wartosc, sciezka, zakres, f" {jednostka}" if jednostka else "")


def _sprawdz_zakres(wartosc, sciezka, zakres, jednostka):
    od, do = zakres
    if sciezka.endswith("rura_scianka"):
        # Zero znaczy „dobierz jak dotąd”, więc jest poprawne, choć leży poza zakresem wymiaru.
        if wartosc and not o.SCIANKA_MIN <= wartosc <= do:
            raise BladProjektu(T("Pole „{0}” ma wartość {1:g} mm. Dozwolone jest 0 (dobór automatyczny) albo {2:g}-{3:g} mm.").format(sciezka, wartosc, o.SCIANKA_MIN, do))
        return
    if not od <= wartosc <= do:
        raise BladProjektu(T("Pole „{0}” ma wartość {1:g}{2}, a dozwolony zakres to {3:g}-{4:g}{2}.").format(sciezka, wartosc, jednostka, od, do))


def _sprawdz_zlacze(m):
    """Definicje złącza i końca rury są osobnymi dokumentami JSON zapisanymi jako tekst. Sprawdza je ich własny moduł."""
    for pole in ("zlacze", "rura"):
        tekst = getattr(m, pole)
        if len(tekst) > NAJWIEKSZY_PLIK // 5:
            raise BladProjektu(T("Pole „mechanika.{0}” jest zbyt długie na definicję złącza.").format(pole))
    if m.zlacze:
        try:
            definicja.z_json(m.zlacze)
        except definicja.BladDefinicji as blad:
            raise BladProjektu(T("Pole „mechanika.zlacze” zawiera błędną definicję złącza: {0}").format(blad)) from None


def _z_wymiarow(p, m, dane):
    if "wymiary_mm" not in dane:
        raise BladProjektu(T("Projekt ma „mechanika.suwmiarka”: true, ale brakuje pola „wymiary_mm” z trzema wymiarami."))
    w = dane["wymiary_mm"]
    _sprawdz_slownik(w, dict.fromkeys(WYMIARY, 0.0), "wymiary_mm", "wymiary_mm")
    try:
        return odwroc(p, [w[k] for k in WYMIARY], m.po_zewnatrz)
    except ValueError as blad:
        raise BladProjektu(T("Pole „wymiary_mm”: {0}").format(blad)) from None


def pola_mechaniki():
    """Nazwy pól mechaniki w kolejności zapisu; z nich powstaje opis formatu."""
    return [f.name for f in fields(mech.Mechanika)]
