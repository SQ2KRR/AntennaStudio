"""Obudowa rurowa stacji bazowej: wymiary, płytki i sprawdzanie. Bez FreeCAD-a, wszystko w mm.

Rura stoi na z = 0, oś z biegnie w górę. Oba końce są jednakowe, więc głowice z antenami można zamieniać.
Moduł ESP siedzi po stronie +y, odbiornik GNSS po stronie -y; po tej samej stronie co odbiornik są dławik i siodło masztu.
"""
from qfh_studio.jezyk import T

import json
from dataclasses import asdict, dataclass, fields, replace
from math import hypot, isfinite, sqrt

# --- Koniec rury: wspólny wymiar rury i głowic --------------------------

FORMAT, WERSJA = "studio.koniec-rury", "1.0"


@dataclass(frozen=True)
class Koniec:
    promien_wewn: float = 29.5
    scianka: float = 3.2
    pilot: float = 2.7          # pod wkręt M3 x 10; sprawdź próbką
    przelot: float = 3.4
    leb: float = 6.4
    plyta: float = 5.0          # głowicy
    pod_lbem: float = 2.6

    @property
    def promien_zewn(self):
        return self.promien_wewn + self.scianka

    @property
    def rowek(self):
        """(promień od, promień do, głębokość) rowka na czole rury."""
        return self.promien_wewn + 1.2, self.promien_wewn + 4.4, 1.5

    @property
    def uszczelka(self):
        """(promień od, promień do, wysokość): 25% ścisku, przekrój wypełnia 92% rowka, bo TPU nie zmienia objętości."""
        od, do, glebokosc = self.rowek
        srodek = (od + do) / 2
        return srodek - 1.1, srodek + 1.1, glebokosc / 0.75

    @property
    def promien_srub(self):
        return self.rowek[1] + 2.15 + self.pilot / 2

    @property
    def promien_obreczy(self):
        return self.rowek[1] + 2.0

    @property
    def promien_ucha(self):
        return self.pilot / 2 + 2.85

    @property
    def glebokosc_pilota(self):
        return 10.0 - self.pod_lbem + 1.0

    @property
    def najszerszy(self):
        return self.promien_srub + self.promien_ucha


KATY_SRUB = (45, 135, 225, 315)


def koniec_do_json(k):
    return json.dumps({"format": FORMAT, "wersja": WERSJA, "jednostki": "mm", "koniec": asdict(k)}, ensure_ascii=False)


def koniec_z_json(tekst):
    if not tekst:
        return Koniec()
    try:
        dane = json.loads(tekst)
        if dane["format"] != FORMAT or dane["wersja"].split(".")[0] != WERSJA.split(".")[0] or dane["jednostki"] != "mm":
            raise ValueError(T("inny format, wersja albo jednostki"))
        k = Koniec(**{nazwa: float(x) for nazwa, x in dane["koniec"].items()})
    except (ValueError, KeyError, TypeError, AttributeError) as blad:
        raise ValueError(T("Definicja końca rury jest uszkodzona: {0}").format(blad)) from None
    return sprawdz_koniec(k)


def sprawdz_koniec(k):
    if not all(isfinite(x) and x > 0 for x in asdict(k).values()):
        raise ValueError(T("Wymiary końca rury muszą być dodatnie."))
    if not 20 <= k.promien_wewn <= 80 or not 2 <= k.scianka <= 8:
        raise ValueError(T("Promień wnętrza rury: 20-80 mm, ścianka: 2-8 mm."))
    if not k.pilot < 3.0 < k.przelot < k.leb or k.plyta < k.pod_lbem + 2:
        raise ValueError(T("Pilot musi być mniejszy od 3 mm, przelot większy, a płyta grubsza o 2 mm od plastiku pod łbem."))
    return k


# --- Płytki --------------------------------------------------------------
# (źródło: pomiary i zdjęcia Stefana z bazy płytek Enclosure Studio)

@dataclass(frozen=True)
class PlytkaEsp:
    """NodeMCU-32 z ESP32-WROOM-32UE. Pod płytką są goldpiny z przylutowanymi przewodami.

    Wymiary laminatu zmierzone suwmiarką na płytce ze stacji, a nie z opisu sprzedawcy.
    """
    dlugosc: float = 48.3
    szerokosc: float = 25.6
    laminat: float = 1.6
    nad_laminatem: float = 3.4
    pod_plytka: float = 15.5
    wtyk_ipex: float = 2.0
    os_ipex: float = 6.9
    usb: float = 1.1
    luz_zatrzasku: float = 0.2      # na stronę, w obu kierunkach


@dataclass(frozen=True)
class PlytkaGnss:
    """Quectel LC29H-BS z SMA na krawędzi; przewody stoją pionowo nad płytką."""
    dlugosc: float = 30.5
    szerokosc: float = 20.5
    laminat: float = 1.6
    pod_plytka: float = 7.5
    wysokosc_przewodow: float = 17.0
    otwor_od_krawedzi: float = 2.5
    rozstaw: float = 16.0
    os_sma: float = 15.8
    os_sma_nad_spodem: float = 1.8
    nakretka_od: float = 4.3
    wtyk: float = 39.0          # wtyk SMA razem z zagiętym przewodem


ESP, GNSS = PlytkaEsp(), PlytkaGnss()

# Dławik PG według DIN 40430: (średnica, skok, szerokość klucza)
DLAWIKI = {"PG7": (12.5, 1.27, 15.0), "PG9": (15.2, 1.41, 18.0), "PG11": (18.6, 1.41, 22.0), "PG13,5": (20.4, 1.41, 24.0)}
WZOR_SIODLA = 18.0      # wkręty siodła w kwadracie, więc siodło można obrócić o 90°


@dataclass(frozen=True)
class Rura:
    dlugosc: float = 122.0
    promien_wewn: float = 29.5
    scianka: float = 3.2
    pilot: float = 2.7              # M3 x 10
    dol_plytek: float = 36.0        # miejsce na zapas przewodów i dławik
    plyta_sanek: float = 2.0
    luz_sanek: float = 0.2
    dlawik: str = "PG7"
    wysokosc_dlawika: float = 24.0
    luz_gwintu: float = 0.4         # dławika, na średnicy
    zebra: int = 12
    siodlo: bool = True
    wysokosc_siodla: float = 77.0
    otwor_wkreta: float = 1.8       # pod wkręt 2 x 10 w odbiorniku
    probka: bool = True

    @property
    def koniec(self):
        return Koniec(self.promien_wewn, self.scianka, self.pilot)

    @property
    def polowa_sanek(self):
        """Pół szerokości płyty, której dwa egzemplarze stoją plecami do siebie w jednym rowku."""
        return sqrt(self.promien_wewn ** 2 - (self.plyta_sanek + self.luz_sanek) ** 2) - 0.4

    @property
    def lico(self):
        """Odległość płaszczyzny dławika i siodła od osi."""
        return self.promien_wewn + self.scianka + 6.0

    @property
    def wysokosc_konca(self):
        """Obręcz ze słupkami, od której ścianka zwęża się pod kątem 45°, więc drukuje się bez podpór."""
        return self.koniec.glebokosc_pilota + 1.2

    @property
    def koniec_uszu(self):
        return self.wysokosc_konca + self.koniec.najszerszy - self.koniec.promien_zewn


def potrzebna_dlugosc(r):
    """Najdłuższy łańcuch: odbiornik, wtyk SMA i łuk jego przewodu."""
    return r.dol_plytek + max(GNSS.dlugosc + GNSS.nakretka_od + GNSS.wtyk, ESP.dlugosc + ESP.wtyk_ipex + ESP.usb) + 4.0


def najdalej_od_osi(r):
    """Największa odległość elektroniki od osi rury, z przewodami."""
    esp = [(ESP.szerokosc / 2 + 2.5, ESP.pod_plytka + ESP.laminat + 1.4), (9.0, ESP.pod_plytka + ESP.laminat + ESP.nad_laminatem)]
    gnss = [(6.65, GNSS.pod_plytka + GNSS.wysokosc_przewodow), (GNSS.szerokosc / 2, GNSS.pod_plytka + GNSS.laminat + 2.4)]
    return max(hypot(x, r.plyta_sanek + h) for x, h in esp + gnss)


def sprawdz(r):
    """Rzuca ValueError ze zdaniem dla użytkownika albo zwraca (rura, uwagi)."""
    for pole in fields(r):
        x = getattr(r, pole.name)
        if isinstance(x, (int, float)) and not (isfinite(x) and 0 <= x <= 500):
            raise ValueError(T("Wymiar „{0}” musi mieścić się w 0-500 mm.").format(pole.name.replace('_', ' ')))
    if r.dlawik not in DLAWIKI:
        raise ValueError(T("Nieznany dławik. Do wyboru: {0}.").format(', '.join(DLAWIKI)))
    sprawdz_koniec(r.koniec)
    uwagi = []
    zapas = r.promien_wewn - najdalej_od_osi(r)
    if zapas < 0.5:
        raise ValueError(T("Płytki z przewodami nie mieszczą się w rurze. Promień wnętrza musi mieć co najmniej {0:.1f} mm.").format(najdalej_od_osi(r) + 0.5))
    if r.dlugosc < potrzebna_dlugosc(r):
        r = replace(r, dlugosc=round(potrzebna_dlugosc(r) + 0.5))
        uwagi.append(T("Rura wydłużona do {0:.0f} mm, żeby zmieścił się wtyk SMA z łukiem przewodu.").format(r.dlugosc))
    promien_gniazda = DLAWIKI[r.dlawik][0] / 2 + 4.0
    if r.wysokosc_dlawika < promien_gniazda or r.wysokosc_dlawika > r.dol_plytek - 6:
        raise ValueError(T("Dławik musi być na wysokości od {0:.0f} do {1:.0f} mm, pod płytkami.").format(promien_gniazda, r.dol_plytek - 6))
    if r.siodlo:
        dol, gora = r.wysokosc_dlawika + promien_gniazda + 32, r.dlugosc - r.wysokosc_konca - 24
        if gora < dol:
            raise ValueError(T("Między dławikiem a górnym końcem brakuje miejsca na siodło. Wydłuż rurę."))
        if not dol <= r.wysokosc_siodla <= gora:
            r = replace(r, wysokosc_siodla=round(min(max(r.wysokosc_siodla, dol), gora), 1))
            uwagi.append(T("Siodło przesunięte na wysokość {0:.0f} mm.").format(r.wysokosc_siodla))
    return r, tuple(uwagi)
