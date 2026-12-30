"""Wymiary uchwytów złączy SMA i kanałów na przewód: dane, sprawdzanie i trasa. Bez FreeCAD-a, wszystko w mm.

Układ uchwytu: z = 0 to spód podstawy, oś złącza biegnie w +y, przewód albo płytka wychodzi w -y.
"""
from qfh_studio.jezyk import T

from dataclasses import dataclass, fields, replace
from math import acos, atan, hypot, isfinite, pi, tan

from .montaz.definicja import WKRETY

OD_GORY, Z_BOKU, DZIELONY, NAKRETKA, KOLNIERZ = "od_gory", "z_boku", "dzielony", "nakretka", "kolnierz"
KONSTRUKCJE = {OD_GORY: T("Wsuwany od góry"), Z_BOKU: T("Wsuwany z boku"), DZIELONY: T("Dzielony z pokrywą"),
               NAKRETKA: T("Wspornik, złącze na nakrętkę"), KOLNIERZ: T("Wspornik, złącze przykręcane")}
KIESZENIOWE = (OD_GORY, Z_BOKU, DZIELONY)
PRZEWOD, PLYTKA, PLYTKA_PIONOWA = "przewod", "plytka", "plytka_pionowa"
TYLY = {PRZEWOD: T("Przewód"), PLYTKA: T("Płytka pozioma"), PLYTKA_PIONOWA: T("Płytka pionowa")}
ZAWLECZKA = 3.0         # średnica kołka blokującego wsuwane złącze
LUZ_ZAWLECZKI = 0.2
WARGA = 1.0             # tyle ścianka zachodzi na kołnierz z każdej strony
ODCIAZENIE = 11.0       # długość siodełka na opaskę zaciskową


@dataclass(frozen=True)
class Zlacze:
    """Zdjęcie nie jest rysunkiem wymiarowym, dlatego `zrodlo` mówi, skąd są liczby, a czego trzeba dopilnować."""
    nazwa: str
    kolnierz_x: float
    kolnierz_z: float
    grubosc: float
    gwint: float
    rozstaw_x: float
    rozstaw_z: float
    otwor: float
    konstrukcja: str
    zrodlo: str


ZLACZA = {
    "krotkie": Zlacze(T("Krawędziowe krótkie, kołnierz 9,5 mm"), 9.53, 9.53, 2.0, 6.35, 0, 0, 0, OD_GORY,
                      T("Szerokość z karty Cinch 142-0701-801. Grubość i wysokość kołnierza zmierz.")),
    "krotkie_waskie": Zlacze(T("Krawędziowe krótkie, kołnierz 6,35 mm"), 6.35, 6.35, 2.0, 6.35, 0, 0, 0, DZIELONY,
                             T("Szerokość z karty Cinch 142-0711-821. Grubość i wysokość kołnierza zmierz.")),
    "dlugie": Zlacze(T("Krawędziowe długie z nakrętką, kołnierz 9,5 mm"), 9.5, 9.5, 2.0, 6.35, 0, 0, 0, OD_GORY,
                     T("Kołnierz z karty Fairview FMCN44264. Grubość kołnierza zmierz.")),
    "panelowe": Zlacze(T("Panelowe z nakrętką"), 8.0, 8.0, 2.0, 6.35, 0, 0, 0, NAKRETKA,
                       T("Gwint 1/4-36 UNS; otwór D według kart Pasternack ma 5,97 mm na płasko. Podkładkę zmierz.")),
    "kolnierz_2": Zlacze(T("Kołnierz na 2 otwory"), 15.88, 5.64, 1.65, 6.35, 12.22, 0, 2.6, KOLNIERZ, T("Rysunki Amphenol RF.")),
    "kolnierz_4": Zlacze(T("Kołnierz na 4 otwory"), 12.7, 12.7, 1.65, 6.35, 8.64, 8.64, 2.6, KOLNIERZ, T("Rysunki Amphenol RF i Samtec.")),
}
WLASNE = "wlasne"


@dataclass(frozen=True)
class Uchwyt:
    zlacze: str = "krotkie"
    rp_sma: bool = False            # ten sam kołnierz i gwint, odwrócony styk; zmienia tylko opis
    konstrukcja: str = OD_GORY
    kolnierz_x: float = 9.53
    kolnierz_z: float = 9.53
    grubosc: float = 2.0            # kołnierza
    gwint: float = 6.35             # średnica tego, co wystaje do przodu
    na_plasko: float = 0.0          # otwór D blokujący obrót; 0 = okrągły
    rozstaw_x: float = 0.0
    rozstaw_z: float = 0.0
    otwor: float = 2.6              # w kołnierzu
    luz: float = 0.25               # na stronę
    scianka: float = 3.0
    tyl: str = PRZEWOD
    kabel: float = 2.5
    plytka_szerokosc: float = 20.0
    plytka_dlugosc: float = 25.0
    plytka_grubosc: float = 1.6
    os_nad_plytka: float = 0.6      # oś złącza nad górną stroną płytki
    kat: float = 0.0                # pochylenie osi złącza w górę
    podwyzszenie: float = 3.0       # plastik pod kołnierzem, ponad podstawą
    podstawa: float = 3.0           # grubość
    uszy: bool = True               # otwory na wkręty; bez nich uchwyt łączy się z inną bryłą
    zebra: bool = True
    odciazenie: bool = True         # siodełko na opaskę zaciskową za złączem
    zawleczka: bool = True          # blokada złącza wsuwanego
    wkret: float = 2.0
    dlugosc_wkreta: float = 10.0
    pilot: float = 1.8
    przelot: float = 2.3
    leb: float = 4.2
    wokol_pilota: float = 1.6       # ścianka słupka
    zapas_czubka: float = 1.0
    margines_dna: float = 1.5
    pokrywa: float = 3.0
    probka: bool = True

    # Wymiary pochodne
    @property
    def w(self):
        return self.kolnierz_x + 2 * self.luz

    @property
    def h(self):
        return self.kolnierz_z + 2 * self.luz

    @property
    def g(self):
        return self.grubosc + 2 * self.luz

    @property
    def z_osi(self):
        """Wysokość osi złącza nad podstawą, przed pochyleniem. W kieszeni kołnierz leży na dnie, więc luz jest tylko u góry."""
        return self.podwyzszenie + (self.kolnierz_z / 2 if self.konstrukcja in KIESZENIOWE else self.h / 2)

    @property
    def glebokosc_pilota(self):
        return self.dlugosc_wkreta - self.pokrywa + self.zapas_czubka

    @property
    def promien_przodu(self):
        return self.gwint / 2 + self.luz

    @property
    def na_plytce(self):
        return self.tyl != PRZEWOD


def dla_zlacza(u, nazwa):
    """Wymiary wybranego złącza; pozostałe ustawienia zostają."""
    if nazwa not in ZLACZA:
        return replace(u, zlacze=WLASNE)
    x = ZLACZA[nazwa]
    return replace(u, zlacze=nazwa, konstrukcja=x.konstrukcja, kolnierz_x=x.kolnierz_x, kolnierz_z=x.kolnierz_z, grubosc=x.grubosc,
                   gwint=x.gwint, rozstaw_x=x.rozstaw_x, rozstaw_z=x.rozstaw_z, otwor=x.otwor or u.otwor,
                   na_plasko=5.97 if nazwa == "panelowe" else 0.0)


def dla_wkreta(u, srednica):
    """Pilot 1,8 mm sprawdził się w praktyce, pozostałe to punkt startowy próby. Łeb i otwory można potem zmienić."""
    pilot, przelot, leb = WKRETY[srednica]
    return replace(u, wkret=srednica, pilot=pilot, przelot=przelot, leb=leb)


def _liczby(dane, najwieksza):
    for pole in fields(dane):
        x = getattr(dane, pole.name)
        if isinstance(x, (int, float)) and not (isfinite(x) and 0 <= x <= najwieksza):
            raise ValueError(T("Wymiar „{0}” musi mieścić się w 0-{1} mm.").format(pole.name.replace('_', ' '), najwieksza))


def sprawdz(u):
    """Rzuca ValueError ze zdaniem dla użytkownika albo zwraca (uchwyt gotowy do budowy, uwagi)."""
    if u.konstrukcja not in KONSTRUKCJE or u.tyl not in TYLY or u.wkret not in WKRETY:
        raise ValueError(T("Nieznana konstrukcja, wkręt albo sposób podłączenia."))
    _liczby(u, 300)
    if min(u.kolnierz_x, u.kolnierz_z, u.grubosc, u.gwint, u.kabel, u.plytka_szerokosc, u.plytka_dlugosc, u.plytka_grubosc) <= 0:
        raise ValueError(T("Wymiary złącza, przewodu i płytki muszą być większe od zera."))
    if u.scianka < 1.6 or u.podstawa < 2:
        raise ValueError(T("Ścianka musi mieć co najmniej 1,6 mm, a podstawa 2 mm."))
    if not 0 < u.pilot < u.wkret < u.przelot < u.leb:
        raise ValueError(T("Kolejność średnic: pilot, wkręt, otwór przelotowy, łeb."))
    if u.kat > 60:
        raise ValueError(T("Pochylenie może wynosić do 60 stopni."))
    if u.na_plasko and not u.gwint * 0.6 < u.na_plasko < u.gwint:
        raise ValueError(T("Wymiar otworu D na płasko musi być trochę mniejszy od gwintu."))
    if u.konstrukcja == KOLNIERZ:
        _sprawdz_otwory(u)
    uwagi = []
    if u.konstrukcja in KIESZENIOWE:
        u = _sprawdz_kieszen(u, uwagi)
    if u.na_plytce and u.konstrukcja not in KIESZENIOWE:
        uwagi.append(T("Wspornik trzyma samo złącze; płytki nie podpiera."))
        u = replace(u, tyl=PRZEWOD, odciazenie=False)
    return replace(u, odciazenie=u.odciazenie and u.tyl == PRZEWOD), tuple(uwagi)


def _sprawdz_otwory(u):
    if not u.rozstaw_x:
        raise ValueError(T("Podaj rozstaw otworów kołnierza."))
    if hypot(u.rozstaw_x, u.rozstaw_z) / 2 < u.promien_przodu + u.otwor / 2 + 0.8:
        raise ValueError(T("Otwory kołnierza są za blisko gwintu."))


def _sprawdz_kieszen(u, uwagi):
    if u.konstrukcja != DZIELONY and u.promien_przodu > u.w / 2 - 0.6:
        raise ValueError(T("Kołnierz jest prawie tak wąski jak gwint, więc ścianka by go nie zatrzymała. Wybierz uchwyt dzielony "
                         "albo złącze z szerszym kołnierzem."))
    if u.konstrukcja == DZIELONY and u.kolnierz_x <= u.gwint and u.tyl == PRZEWOD:
        uwagi.append(T("Kołnierz nie jest szerszy od gwintu: do przodu trzyma go tylko ścisk pokrywy. Podeprzyj płytkę albo weź szerszy kołnierz."))
    if u.konstrukcja == Z_BOKU and u.na_plytce:
        raise ValueError(T("Płytkę wkłada się od góry. Wybierz uchwyt wsuwany od góry albo dzielony."))
    if u.tyl == PLYTKA_PIONOWA and u.z_osi < u.plytka_szerokosc / 2 + 1:
        u = replace(u, podwyzszenie=round(u.plytka_szerokosc / 2 + 1 - u.kolnierz_z / 2, 2))
        uwagi.append(T("Podwyższenie ustawione na {0:.1f} mm, żeby zmieściła się pionowa płytka.").format(u.podwyzszenie))
    spod_plytki = u.z_osi - u.os_nad_plytka - u.plytka_grubosc
    if u.tyl == PLYTKA and spod_plytki < 1:
        raise ValueError(T("Płytka wchodzi w podstawę. Zwiększ podwyższenie."))
    if u.konstrukcja == DZIELONY:
        if u.glebokosc_pilota < 4:
            raise ValueError(T("Pokrywa jest za gruba na ten wkręt: zostaje mniej niż 4 mm w plastiku."))
        potrzebna = u.glebokosc_pilota + u.margines_dna - u.podstawa
        if u.podwyzszenie + u.h < potrzebna:
            u = replace(u, podwyzszenie=round(potrzebna - u.h, 2))
            uwagi.append(T("Podwyższenie ustawione na {0:.1f} mm, żeby wkręt nie przebił podstawy.").format(u.podwyzszenie))
    return u


def czesci_uchwytu(u):
    return (["uchwyt"] + ["pokrywa"] * (u.konstrukcja == DZIELONY)
            + ["zawleczka"] * (u.zawleczka and u.konstrukcja in (OD_GORY, Z_BOKU)) + ["proba"] * u.probka + ["zlacze"])


# --- Kanał na przewód ----------------------------------------------------

OTWARTY, ZAKRYTY, RURKA = "otwarty", "zakryty", "rurka"
PRZEKROJE = {OTWARTY: T("Otwarty od góry"), ZAKRYTY: T("Z wciskaną pokrywą"), RURKA: T("Rurka")}
OPASKA = (3.2, 1.7)     # otwór na opaskę 2,5 mm: szerokość, wysokość


@dataclass(frozen=True)
class Kanal:
    punkty: str = "0 0; 40 0; 40 30"    # „x y” albo „x y z”, oddzielone średnikami
    kabel: float = 2.5
    luz: float = 0.3
    scianka: float = 1.6
    promien: float = 12.0           # najmniejszy promień gięcia przewodu
    przekroj: str = OTWARTY
    odciazenie: bool = True
    uszy: bool = True
    automat: bool = False           # trasa od pierwszego do ostatniego punktu z omijaniem brył
    odstep: float = 1.0             # od omijanych brył
    wkret: float = 2.0
    przelot: float = 2.3
    leb: float = 4.2

    @property
    def wnetrze(self):
        return self.kabel + 2 * self.luz

    @property
    def dno(self):
        return max(self.scianka, OPASKA[1] + 1.6) if self.odciazenie and self.przekroj != RURKA else self.scianka

    @property
    def wysokosc(self):
        return self.dno + self.wnetrze + (1.5 if self.przekroj == ZAKRYTY else 0)

    @property
    def szerokosc(self):
        return self.wnetrze + 2 * self.scianka


def czytaj_punkty(tekst):
    """[(x, y, z)] z tekstu; przecinek dziesiętny też działa."""
    punkty = []
    for n, wiersz in enumerate((x for x in tekst.replace("\n", ";").split(";") if x.strip()), 1):
        try:
            q = tuple(float(x.replace(",", ".")) for x in wiersz.split())
        except ValueError:
            raise ValueError(T("Punkt {0} trasy nie jest liczbą: „{1}”. Pisz „x y; x y”.").format(n, wiersz.strip())) from None
        if len(q) not in (2, 3) or not all(isfinite(x) and abs(x) <= 2000 for x in q):
            raise ValueError(T("Punkt {0} trasy musi mieć dwie albo trzy współrzędne do 2000 mm.").format(n))
        punkty.append(q if len(q) == 3 else (*q, 0.0))
    if len(punkty) < 2:
        raise ValueError(T("Trasa potrzebuje co najmniej dwóch punktów."))
    return punkty


def zapisz_punkty(punkty):
    plaska = all(abs(q[2]) < 1e-9 for q in punkty)
    return "; ".join(" ".join(f"{x:.2f}".rstrip("0").rstrip(".") for x in (q[:2] if plaska else q)) for q in punkty)


def sprawdz_trase(punkty, promien):
    """Czy między załamaniami mieszczą się łuki o promieniu gięcia przewodu. Rzuca ValueError z numerem odcinka."""
    odcinki = [tuple(b - a for a, b in zip(p, q)) for p, q in zip(punkty, punkty[1:])]
    dlugosci = [hypot(*o) for o in odcinki]
    if min(dlugosci) < 1e-3:
        raise ValueError(T("Dwa kolejne punkty trasy leżą w tym samym miejscu."))
    styczne = [0.0]
    for a, b, da, db in zip(odcinki, odcinki[1:], dlugosci, dlugosci[1:]):
        skret = acos(max(-1.0, min(1.0, sum(x * y for x, y in zip(a, b)) / da / db)))
        if skret > 0.95 * pi:
            raise ValueError(T("Trasa zawraca w miejscu. Dodaj punkt pośredni."))
        styczne.append(promien * tan(skret / 2))
    styczne.append(0.0)
    for n, (dlugosc, s, t) in enumerate(zip(dlugosci, styczne, styczne[1:]), 1):
        if s + t > dlugosc + 1e-6:
            raise ValueError(T("Odcinek {0} ma {1:.0f} mm, a łuki o promieniu {2:g} mm potrzebują {3:.0f} mm. Odsuń punkty albo weź przewód o mniejszym promieniu gięcia.").format(n, dlugosc, promien, s + t))
    return styczne[1:-1]


def dlugosc_trasy(punkty, promien):
    styczne = sprawdz_trase(punkty, promien)
    dlugosc = sum(hypot(*(b - a for a, b in zip(p, q))) for p, q in zip(punkty, punkty[1:]))
    return dlugosc + sum(2 * atan(s / promien) * promien - 2 * s for s in styczne) if promien else dlugosc


def sprawdz_kanal(k):
    if k.przekroj not in PRZEKROJE:
        raise ValueError(T("Nieznany przekrój kanału."))
    _liczby(replace(k, punkty=""), 300)
    if k.kabel < 0.8 or k.scianka < 0.8:
        raise ValueError(T("Przewód i ścianka muszą mieć co najmniej 0,8 mm."))
    if k.promien < k.szerokosc / 2 + 0.2:
        raise ValueError(T("Promień gięcia musi być większy od połowy szerokości kanału ({0:.1f} mm).").format(k.szerokosc / 2))
    punkty = czytaj_punkty(k.punkty)
    if k.przekroj != RURKA and max(q[2] for q in punkty) - min(q[2] for q in punkty) > 1e-6:
        raise ValueError(T("Kanał otwarty i z pokrywą musi leżeć w jednej płaszczyźnie. Dla trasy przestrzennej wybierz rurkę."))
    if not k.automat:
        sprawdz_trase(punkty, k.promien)
    uwagi = ()
    if k.promien < 4 * k.kabel:
        uwagi = (T("Promień {0:g} mm jest mniejszy od 4 średnic przewodu. Sprawdź kartę katalogową.").format(k.promien),)
    return punkty, uwagi


def kandydaci(start, koniec, promien, krok=5.0, zasieg=60.0):
    """Trasy z najwyżej dwoma załamaniami pod kątem prostym, od najkrótszej."""
    (x1, y1, z), (x2, y2, _) = start, koniec
    ile = int(zasieg / krok)
    w_osi = [n * krok for n in range(-ile, ile + 1)]
    trasy = [[start, koniec], [start, (x2, y1, z), koniec], [start, (x1, y2, z), koniec]]
    for srodek, budowa in (((x1 + x2) / 2, lambda s: [start, (s, y1, z), (s, y2, z), koniec]),
                           ((y1 + y2) / 2, lambda s: [start, (x1, s, z), (x2, s, z), koniec])):
        trasy += [budowa(srodek + o) for o in w_osi]
    dobre = []
    for trasa in trasy:
        trasa = [q for n, q in enumerate(trasa) if n == 0 or hypot(q[0] - trasa[n - 1][0], q[1] - trasa[n - 1][1]) > 1e-6]
        try:
            dobre.append((dlugosc_trasy(trasa, promien), trasa))
        except ValueError:
            continue
    return [t for _, t in sorted(dobre, key=lambda x: x[0])]
