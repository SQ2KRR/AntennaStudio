"""Opis złącza antena-obudowa: wymiary, tolerancje, zapis JSON i sprawdzanie zgodności. Wszystko w mm.

Układ współrzędnych, wspólny dla obu stron:
  z = 0   zewnętrzna powierzchnia ścianki obudowy, czyli płaszczyzna styku,
  +z      od obudowy do anteny; oś z jest osią złącza i kanału kabla,
  +x      znacznik kąta: pierwszy wkręt albo występ bagnetu; szczyt zwoju gwintu przecina tu z = 0.
"""
from qfh_studio.jezyk import T

import json
from dataclasses import asdict, dataclass, fields, replace
from math import cos, isfinite, pi

FORMAT, WERSJA = "studio.zlacze-montazowe", "1.0"
GWINT, KOLNIERZ_2, KOLNIERZ_4, BAGNET, OBEJMA = "gwint", "kolnierz_2", "kolnierz_4", "bagnet", "obejma"
RODZAJE = (GWINT, KOLNIERZ_2, KOLNIERZ_4, BAGNET, OBEJMA)
NAKRETKA, WKRECANY = "nakretka", "wkrecany"
TPU, ORING, BEZ_USZCZELKI = "tpu", "oring", "brak"

# Gwint: (średnica zewnętrzna, skok, głębokość zarysu gwintu zewnętrznego)
ROZMIARY = {"G 1/2": (20.955, 25.4 / 14, 0.640327 * 25.4 / 14), "G 3/4": (26.441, 25.4 / 14, 0.640327 * 25.4 / 14),
            "G 1": (33.249, 25.4 / 11, 0.640327 * 25.4 / 11), "M20x1,5": (20.0, 1.5, 0.61343 * 1.5),
            "M25x1,5": (25.0, 1.5, 0.61343 * 1.5)}
# Wkręt do plastiku: (otwór pilotujący, przelot, średnica łba). 1,8 mm sprawdzone w praktyce, reszta do próby.
WKRETY = {2.0: (1.8, 2.3, 4.2), 2.7: (2.4, 3.0, 5.4), 3.0: (2.7, 3.3, 5.8)}
DLUGOSC_WKRETA = 10.0
WYSTEPY = 3             # bagnet
KAT_WYSTEPU, KAT_OBROTU = 32.0, 50.0
SCIANKA_MIN = 1.5       # plastik między gwintem a kanałem


class BladDefinicji(ValueError):
    """Pliku nie wolno użyć: zły format, wersja, jednostki albo wymiary."""


@dataclass(frozen=True)
class Zlacze:
    rodzaj: str = GWINT
    rozmiar: str = "G 1/2"
    montaz: str = NAKRETKA          # gwint: nakrętka od środka (antena się nie obraca) albo wkręcany w ściankę
    zazebienie: float = 12.0        # długość czynnego gwintu przy wkręcaniu; dla obejmy długość rury
    luz_promieniowy: float = 0.3    # między stronami; każda oddaje połowę
    luz_osiowy: float = 0.5
    scianka: float = 3.0            # grubość ścianki obudowy w miejscu złącza
    kolnierz: float = 0.0           # średnica kołnierza anteny; 0 = najmniejsza, która mieści uszczelkę
    grubosc_kolnierza: float = 5.0
    uszczelka: str = TPU
    przekroj: float = 2.0           # grubość uszczelki TPU albo sznura O-ringu
    sciskanie: float = 0.25         # część grubości, o którą uszczelka się ugina
    kanal: float = 11.0             # średnica przelotu
    kabel: float = 2.5
    wtyczka: float = 10.5           # obwiednia gotowej wtyczki; wtyk SMA z nakrętką 8 mm ma ok. 9,2 mm po narożach
    promien_giecia: float = 12.0
    wkret: float = 3.0
    rozstaw: float = 40.0           # kołnierze: rozstaw wkrętów (bok kwadratu albo odległość dwóch)
    srednica_rury: float = 21.3     # obejma: rura wystająca z obudowy
    srednica_czopa: float = 24.0    # bagnet

    # --- Wymiary pochodne ---

    @property
    def gwint(self):
        return ROZMIARY[self.rozmiar]

    @property
    def nakretka_wysokosc(self):
        return 5 * self.gwint[1]

    @property
    def promien_trzpienia(self):
        """Największy promień tego, co wchodzi w obudowę."""
        return {GWINT: self.gwint[0] / 2, BAGNET: self.srednica_czopa / 2 + self.wystep,
                OBEJMA: self.srednica_rury / 2}.get(self.rodzaj, self.kanal / 2)

    @property
    def wystep(self):
        return 2.4

    @property
    def polka(self):
        """Bagnet: grubość ścianki, pod którą wchodzą występy."""
        return max(self.scianka, 3.0)

    @property
    def dlugosc_trzpienia(self):
        """Ile strona anteny wystaje poniżej z = 0."""
        if self.rodzaj == GWINT:
            return self.scianka + self.nakretka_wysokosc + 1.5 * self.gwint[1] if self.montaz == NAKRETKA else self.zazebienie
        if self.rodzaj == BAGNET:
            return self.polka + self.luz_osiowy + 3.0
        return 0.0

    @property
    def promien_otworu(self):
        return self.promien_trzpienia + (self.luz_promieniowy if self.rodzaj in (GWINT, BAGNET) else 0.0)

    @property
    def uszczelka_wewn(self):
        return self.promien_otworu + (2.0 if self.rodzaj in (KOLNIERZ_2, KOLNIERZ_4) else 1.2)

    @property
    def uszczelka_zewn(self):
        return self.uszczelka_wewn + (1.6 if self.uszczelka == TPU else 1.0) * self.przekroj

    @property
    def rowek(self):
        """(promień od, promień do, głębokość) w kołnierzu anteny."""
        # Guma i TPU nie zmieniają objętości, więc ściskana uszczelka potrzebuje miejsca na boki.
        zapas = 0.3 * self.przekroj / 2
        glebokosc = self.przekroj * (1 - self.sciskanie)
        if self.rodzaj == BAGNET:
            # Uszczelka unosi kołnierz, aż występy oprą się o półkę, więc luz osiowy odejmujemy od rowka.
            glebokosc -= self.luz_osiowy
        return self.uszczelka_wewn - zapas, self.uszczelka_zewn + zapas, glebokosc

    @property
    def promien_wkretow(self):
        return self.rozstaw / 2 * (1 if self.rodzaj == KOLNIERZ_2 else 2 ** 0.5)

    @property
    def katy_wkretow(self):
        return {KOLNIERZ_2: (0, 180), KOLNIERZ_4: (45, 135, 225, 315)}.get(self.rodzaj, ())

    @property
    def promien_blokady(self):
        """Bagnet: promień wkręta, który nie pozwala antenie obrócić się z powrotem."""
        return self.promien_kolnierza - WKRETY[self.wkret][2] / 2 - 1

    @property
    def promien_kolnierza(self):
        najmniejszy = (self.uszczelka_zewn if self.uszczelka != BEZ_USZCZELKI else self.promien_otworu + 2) + 2.0
        if self.rodzaj in (KOLNIERZ_2, KOLNIERZ_4):
            najmniejszy = max(najmniejszy, self.promien_wkretow + WKRETY[self.wkret][2] / 2 + 1.5)
        if self.rodzaj == BAGNET:
            najmniejszy += WKRETY[self.wkret][2] + 1    # wkręt blokujący obrót
        return max(self.kolnierz / 2, najmniejszy)

    @property
    def scianka_przy_kanale(self):
        """Najcieńszy plastik wokół kanału kabla."""
        if self.rodzaj == GWINT:
            srednica, _, glebokosc = self.gwint
            return srednica / 2 - glebokosc - self.luz_promieniowy / 2 - self.kanal / 2
        if self.rodzaj == BAGNET:
            return (self.srednica_czopa - self.kanal) / 2
        if self.rodzaj == OBEJMA:
            return (self.srednica_rury - self.kanal) / 2
        return self.uszczelka_wewn - self.kanal / 2

    @property
    def glebokosc_pilota(self):
        """Od z = 0 w głąb obudowy, z 1 mm zapasu na końcówkę wkręta."""
        return DLUGOSC_WKRETA - self.grubosc_kolnierza + ZAGLEBIENIE_LBA + 1.0

    @property
    def glebokosc_obudowy(self):
        """Ile miejsca złącze zajmuje w środku obudowy, licząc od z = 0."""
        if self.rodzaj == GWINT:
            return self.dlugosc_trzpienia + 2.0
        if self.rodzaj == BAGNET:
            return self.dlugosc_trzpienia + 1.0
        if self.rodzaj == OBEJMA:
            return self.scianka
        return self.glebokosc_pilota + 1.5


ZAGLEBIENIE_LBA = 0.8       # płytkie gniazdo pod łeb wkręta


def wtyczka_przejdzie(z):
    return z.wtyczka <= z.kanal


def uwagi(z):
    """([błędy], [ostrzeżenia]) po polsku. Z błędami złącza nie wolno budować."""
    bledy, ostrzezenia = [], []
    if z.rodzaj not in RODZAJE:
        return [T("Nieznany rodzaj złącza: {0}.").format(z.rodzaj)], []
    if z.rozmiar not in ROZMIARY:
        return [T("Nieznany gwint: {0}. Dostępne: {1}. NPT i R/BSPT nie są obsługiwane.").format(z.rozmiar, ', '.join(ROZMIARY))], []
    if z.wkret not in WKRETY:
        return [T("Nieznany wkręt: {0:g} mm.").format(z.wkret)], []
    if z.montaz not in (NAKRETKA, WKRECANY) or z.uszczelka not in (TPU, ORING, BEZ_USZCZELKI):
        return [T("Nieznany sposób montażu albo rodzaj uszczelki.")], []
    for pole in fields(z):
        wartosc = getattr(z, pole.name)
        if isinstance(wartosc, (int, float)) and not (isfinite(wartosc) and 0 <= wartosc <= 300):
            bledy.append(T("Wymiar „{0}” musi mieścić się w 0-300 mm.").format(pole.name))
    if bledy:
        return bledy, []
    if z.scianka < 1.2 or z.grubosc_kolnierza < 3:
        bledy.append(T("Ścianka obudowy musi mieć co najmniej 1,2 mm, a kołnierz 3 mm."))
    if z.scianka_przy_kanale < SCIANKA_MIN:
        bledy.append(T("Przy kanale {0:g} mm zostaje {1:.1f} mm plastiku, a potrzeba {2:g}. Zmniejsz kanał albo wybierz większe złącze.").format(z.kanal, max(z.scianka_przy_kanale, 0), SCIANKA_MIN))
    if not 0.05 <= z.sciskanie <= 0.45 and z.uszczelka != BEZ_USZCZELKI:
        bledy.append(T("Ściśnięcie uszczelki musi wynosić 5-45%."))
    if z.uszczelka != BEZ_USZCZELKI and z.rowek[2] > z.grubosc_kolnierza - 1.5:
        bledy.append(T("Rowek uszczelki przebija kołnierz. Pogrub kołnierz albo weź cieńszą uszczelkę."))
    if z.rodzaj == GWINT and z.montaz == WKRECANY and z.zazebienie < 4 * z.gwint[1]:
        bledy.append(T("Gwint {0} potrzebuje co najmniej {1:.1f} mm zazębienia.").format(z.rozmiar, 4 * z.gwint[1]))
    if z.rodzaj in (KOLNIERZ_2, KOLNIERZ_4):
        najmniej = z.uszczelka_zewn + 1.5 + WKRETY[z.wkret][1] / 2
        if z.promien_wkretow < najmniej:
            bledy.append(T("Wkręty wchodzą w uszczelkę. Rozstaw musi wynosić co najmniej {0:.0f} mm.").format(2 * najmniej / (1 if z.rodzaj == KOLNIERZ_2 else 2 ** 0.5)))
        if z.glebokosc_pilota < 4:
            bledy.append(T("Kołnierz jest za gruby na wkręt 10 mm: zostaje mniej niż 4 mm w plastiku."))
    if z.kabel > z.kanal:
        bledy.append(T("Przewód jest grubszy od kanału."))
    if not wtyczka_przejdzie(z):
        ostrzezenia.append(T("Gotowa wtyczka ({0:g} mm) nie przejdzie przez kanał {1:g} mm. Wtyczkę trzeba założyć po przełożeniu przewodu.").format(z.wtyczka, z.kanal))
    if z.promien_giecia < 4 * z.kabel:
        ostrzezenia.append(T("Promień gięcia {0:g} mm jest mniejszy od 4 średnic przewodu. Sprawdź kartę katalogową.").format(z.promien_giecia))
    if z.rodzaj == GWINT and z.montaz == WKRECANY:
        ostrzezenia.append(T("Przy wkręcaniu antena obraca się razem z przewodem: podłącz go dopiero po dokręceniu "
                           "albo wybierz montaż na nakrętkę."))
    if z.uszczelka == BEZ_USZCZELKI:
        ostrzezenia.append(T("Bez uszczelki woda wejdzie do obudowy."))
    return bledy, ostrzezenia


def sprawdzone(z):
    bledy, _ = uwagi(z)
    if bledy:
        raise BladDefinicji(" ".join(bledy))
    return z


def niezgodnosci(antena, obudowa):
    """Dlaczego te dwie strony nie zejdą się bez dopasowywania. Pusta lista = pasują."""
    powody = []
    if antena.rodzaj != obudowa.rodzaj:
        return [T("Inny rodzaj złącza: antena {0}, obudowa {1}.").format(antena.rodzaj, obudowa.rodzaj)]
    if antena.rodzaj == GWINT and antena.rozmiar != obudowa.rozmiar:
        powody.append(T("Inny gwint: antena {0}, obudowa {1}.").format(antena.rozmiar, obudowa.rozmiar))
    if antena.rodzaj == GWINT and antena.montaz != obudowa.montaz:
        powody.append(T("Jedna strona jest na nakrętkę, a druga na gwint w ściance."))
    if antena.rodzaj in (KOLNIERZ_2, KOLNIERZ_4) and (antena.rozstaw, antena.wkret) != (obudowa.rozstaw, obudowa.wkret):
        powody.append(T("Inny rozstaw albo średnica wkrętów."))
    if antena.rodzaj == BAGNET and antena.srednica_czopa != obudowa.srednica_czopa:
        powody.append(T("Inna średnica bagnetu."))
    if antena.rodzaj == OBEJMA and antena.srednica_rury != obudowa.srednica_rury:
        powody.append(T("Inna średnica rury."))
    if antena.scianka < obudowa.scianka - 1e-6 and antena.rodzaj in (GWINT, BAGNET):
        powody.append(T("Antena jest przygotowana na ściankę {0:g} mm, a obudowa ma {1:g} mm.").format(antena.scianka, obudowa.scianka))
    if antena.rodzaj == BAGNET and antena.polka != obudowa.polka:
        powody.append(T("Występy bagnetu trafią na inną głębokość."))
    for nazwa, pole in ((T("luz promieniowy"), "luz_promieniowy"), (T("luz osiowy"), "luz_osiowy")):
        if abs(getattr(antena, pole) - getattr(obudowa, pole)) > 1e-6:
            powody.append(T("Inny {0} po obu stronach.").format(nazwa))
    if min(antena.kanal, obudowa.kanal) < max(antena.kabel, obudowa.kabel):
        powody.append(T("Przewód nie przejdzie przez kanał jednej ze stron."))
    return powody


# --- Zapis ---------------------------------------------------------------

def do_slownika(z):
    sprawdzone(z)
    pochodne = {"promien_otworu": z.promien_otworu, "promien_kolnierza": z.promien_kolnierza,
                "dlugosc_trzpienia": z.dlugosc_trzpienia, "glebokosc_obudowy": z.glebokosc_obudowy,
                "scianka_przy_kanale": z.scianka_przy_kanale}
    return {"format": FORMAT, "wersja": WERSJA, "jednostki": "mm",
            "uklad": {"plaszczyzna_styku": "z = 0, zewnętrzna powierzchnia ścianki obudowy",
                      "kierunek": "+z od obudowy do anteny", "kat_zero": "+x: pierwszy wkręt lub występ, szczyt zwoju gwintu w z = 0"},
            "zlacze": asdict(z), "pochodne": {k: round(v, 4) for k, v in pochodne.items()}}


def do_json(z):
    return json.dumps(do_slownika(z), ensure_ascii=False, indent=2)


def z_json(tekst):
    """Odrzuca obcy format, nowszą wersję główną, inne jednostki i wymiary, które nie zgadzają się ze sobą."""
    try:
        dane = json.loads(tekst)
    except ValueError as blad:
        raise BladDefinicji(T("To nie jest poprawny plik JSON: {0}.").format(blad)) from None
    if not isinstance(dane, dict) or dane.get("format") != FORMAT:
        raise BladDefinicji(T("To nie jest definicja złącza Studio."))
    glowna = str(dane.get("wersja", "")).split(".")[0]
    if glowna != WERSJA.split(".")[0]:
        raise BladDefinicji(T("Wersja {0} definicji nie jest obsługiwana; ten program zna {1}.").format(dane.get('wersja'), WERSJA))
    if dane.get("jednostki") != "mm":
        raise BladDefinicji(T("Jednostki „{0}” nie są obsługiwane; potrzebne są milimetry.").format(dane.get('jednostki')))
    znane = {f.name: type(f.default) for f in fields(Zlacze)}
    zapisane = dane.get("zlacze")
    if not isinstance(zapisane, dict):
        raise BladDefinicji(T("W pliku brakuje wymiarów złącza."))
    nieznane = sorted(set(zapisane) - set(znane))
    if nieznane:
        raise BladDefinicji(T("Nieznane pola: {0}.").format(', '.join(nieznane)))
    try:
        z = replace(Zlacze(), **{k: znane[k](v) for k, v in zapisane.items()})
    except (TypeError, ValueError):
        raise BladDefinicji(T("Wymiar złącza ma zły typ.")) from None
    sprawdzone(z)
    for nazwa, wartosc in dane.get("pochodne", {}).items():
        if nazwa in znane or not hasattr(z, nazwa):
            continue
        if abs(getattr(z, nazwa) - float(wartosc)) > 0.01:
            # Druga strona liczy ten sam wymiar inaczej, więc wydrukowane części mogłyby do siebie nie pasować.
            raise BladDefinicji(T("Wymiar „{0}” wynosi {1}, a z definicji wychodzi {2:.3f} mm.").format(nazwa, wartosc, getattr(z, nazwa)))
    return z


def najmniejszy_rozstaw(z, promien_podstawy):
    """Rozstaw, przy którym łby wkrętów i śrubokręt mijają podstawę anteny."""
    leb = WKRETY[z.wkret][2]
    promien = max(promien_podstawy + leb / 2 + 1.0, z.uszczelka_zewn + 1.5 + WKRETY[z.wkret][1] / 2)
    return 2 * promien / (1 if z.rodzaj == KOLNIERZ_2 else 2 ** 0.5)


def promien_szesciokata(na_plasko):
    return na_plasko / 2 / cos(pi / 6)


