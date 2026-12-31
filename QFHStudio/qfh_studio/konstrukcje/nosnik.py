"""Nośnik i skrzynka zasilania jako same liczby, bez FreeCAD-a.

Z tych samych wymiarów korzystają symulacja i bryły, więc obie widzą metal w tym samym miejscu.
"""
from qfh_studio.jezyk import T

from dataclasses import dataclass, replace
from math import sqrt

from .podstawy import fala
from .walce import NAJGRUBSZY, Walec
from .wytrzymalosc import Moc, moc
from .zlacza import GNIAZDA, KABLE, LINIE_75

SCIANKA = 3.0
TYL_SKRZYNKI = 6.0      # w nią wchodzą wkręty kołnierza gniazda
NAKRETKI = {3: (5.5, 2.4), 4: (7.0, 3.2), 5: (8.0, 4.7), 6: (10.0, 5.2), 8: (13.0, 6.8)}    # na płasko, wysokość
PODKLADKA = 0.62        # promień podkładki w częściach rozmiaru nakrętki na płasko
METAL, IZOLATOR = "metal", "izolator"
OKRAGLE_IZOLACYJNE = ("pret_izol", "rurka_izol")
TWORZYWA = {"gfrp": T("laminat szklany GFRP"), "pvc": "PVC", "pa": T("poliamid"), "pom": "POM", "inne": T("inne nieprzewodzące tworzywo")}
# Kwadrat o boku a zaburza pole tak jak walec o promieniu ok. 0,58 a (średnia z dipola elektrycznego i magnetycznego).
WALEC_ZA_KWADRAT = 0.58
WYSTAJE = 20.0          # mm nośnika przed ostatnim elementem; dalej pole nośnika już nie dotyczy


def material(rodzina, p):
    """METAL albo IZOLATOR. Pod środkiem ósemek pole wzdłuż nośnika jest silne, więc metal zepsułby tam antenę."""
    if p.get("nosnik") in ("druk", *OKRAGLE_IZOLACYJNE) or rodzina.UKLAD_NOSNIKA == "osemki" and p.get("nosnik") != "szpilka":
        return IZOLATOR
    return p.get("material_n", METAL)


# --- Przekrój i położenie ------------------------------------------------

class Nosnik:
    """Rurka, profil albo szpilki. (y, z) to położenie osi względem środka elementów."""

    def __init__(self, p, z=0.0, rozstaw_szpilek=None):
        self.rodzaj, self.luz, self.z = p["nosnik"], p["luz"], z
        self.szpilka = self.rodzaj == "szpilka"
        self.sruba = int(p["szpilka_m"])
        self.metalowy = p.get("material_n", METAL) == METAL
        self.moc = moc(p)
        self.scianka_uchwytu = self.moc.scianka(SCIANKA)
        if self.szpilka:
            self._rozstaw_szpilki(p, rozstaw_szpilek)
        else:
            self.szer, self.osie = p["boom"], ((0.0, z),)
            self.wys = p["boom"] if self.rodzaj in ("rurka", *OKRAGLE_IZOLACYJNE) else p["wys"]
        self.scianka = p["scianka_n"] if self.rodzaj == "druk" else p.get("scianka_rurki", 1.0) if self.rodzaj == "rurka_izol" else 0.0
        self.tworzywo = TWORZYWA.get(p.get("tworzywo_n"), TWORZYWA["gfrp"])
        if self.rodzaj == "rurka_izol" and not 0 < 2 * self.scianka < self.szer:
            raise ValueError(T("Ścianka rurki musi być cieńsza niż połowa średnicy."))

    def _rozstaw_szpilki(self, p, rozstaw):
        self.szer = self.wys = float(self.sruba)
        self.osie = ((0.0, self.z),)
        if rozstaw:
            self.osie = ((rozstaw / 2, self.z), (-rozstaw / 2, self.z))
        elif int(p["ile_szpilek"]) == 2:
            # Jeden pręt nad drugim, w pionowej płaszczyźnie symetrii. Wzajemne sprzężenie prętów wymaga weryfikacji RF.
            pol = max(self.sruba + 7.0, 2 * self.promien_podkladki + 0.6) / 2
            self.osie, self.wys = ((0.0, self.z + pol), (0.0, self.z - pol)), self.szer + 2 * pol

    @property
    def promien_podkladki(self):
        return PODKLADKA * NAKRETKI[self.sruba][0]

    @property
    def promien_tulejki(self):
        """Dystans na pręcie. Dwie tulejki jedna nad drugą nie mogą się zetknąć."""
        r = self.szer / 2 + self.moc.scianka(2.5)
        return min(r, (self.wys - self.szer) / 2 - 0.25) if self.w_pionie else r

    @property
    def w_pionie(self):
        """Dwie szpilki tak blisko siebie, że obejmuje je jeden klocek."""
        return self.szpilka and self.wys > self.szer

    @property
    def okragly(self):
        return self.rodzaj in ("rurka", "szpilka", *OKRAGLE_IZOLACYJNE)

    @property
    def polowa(self):
        """Pół szerokości razem ze ścianką uchwytu."""
        return max(abs(y) for y, _ in self.osie) + self.szer / 2 + self.scianka_uchwytu

    @property
    def gora(self):
        return self.z + self.wys / 2

    @property
    def dol(self):
        return self.z - self.wys / 2

    @property
    def promien_zastepczy(self):
        return self.szer / 2 if self.okragly else WALEC_ZA_KWADRAT * sqrt(self.szer * self.wys)


@dataclass(frozen=True)
class Skrzynka:
    """Puszka przy przerwie P1-P2 w poziomym odcinku drutu. Przód ma w płaszczyźnie `przod`."""
    x: float                # oś drutu
    z: float
    d: float
    r: float                # promień rowka
    szcz: float
    chwyt: float
    gniazdo: object         # Gniazdo albo None
    kabel: float            # średnica przewodu, gdy gniazdo jest gdzie indziej
    pokrycie: str = "wkrety"  # stare projekty zachowują dawną pokrywę
    moc: Moc = Moc()

    @property
    def przod(self):
        return self.x + self.d / 2

    @property
    def tyl(self):
        return self.przod - max(self.d / 2 + self.r + 7, 10.0) - TYL_SKRZYNKI

    @property
    def pol_nakretki(self):
        """Tyle wolnego miejsca od osi potrzebuje nakrętka gniazda, żeby dało się ją obrócić."""
        return self.gniazdo.klucz_nakretki / sqrt(3) + 0.6 if self.gniazdo and self.gniazdo.na_nakretke else 0.0

    @property
    def pogrubienie(self):
        return self.moc.scianka(0.0)

    @property
    def pol_z(self):
        nakretka = self.pol_nakretki + 6.4 if self.pol_nakretki else 0.0
        return self.pogrubienie + max((self.gniazdo.obrys if self.gniazdo else self.kabel + 6) / 2 + 1.5, self.r + 7.0, nakretka)


# --- Decyzje przed budową ------------------------------------------------

class Plan:
    """Wszystko, czego mechanika i symulacja potrzebują przed pierwszą bryłą: wymiary, złącze i jego miejsce."""
    SKRZYNKA = Skrzynka

    def __init__(self, rodzina, p, w, dopasowanie):
        self.rodzina, self.w, self.dopasowanie = rodzina, w, dopasowanie
        self.p = {**p, "material_n": material(rodzina, p)}
        self.przewody = rodzina.przewody(p, w)
        self.d = p["drut"]
        self.r = (p["drut"] + p["luz"]) / 2
        self.gniazdo = _dla_miejsca(GNIAZDA.get(p["gniazdo"]), rodzina)
        self.kabel = KABLE[p["kabel"]]
        self.linia = LINIE_75[p["linia"]] if dopasowanie.zt else None
        self.miejsce = p.get("miejsce", rodzina.MIEJSCA[0])
        self.moc = moc(p)
        self.uwagi = []
        if self.linia and self.miejsce == "wibrator":
            self.miejsce = "koniec"
            if self.gniazdo:
                self.uwagi.append(T("Między anteną a gniazdem jest linia λ/4, więc gniazdo przeniesiono na koniec nośnika."))

    @property
    def zasilany(self):
        return next(x for x in self.przewody if x.port)

    @property
    def przewod_w_skrzynce(self):
        """Średnica tego, co wchodzi do skrzynki: jeden kabel albo wiązka linii ćwierćfalowej."""
        if not self.linia:
            return self.kabel.srednica
        return self.linia.srednica * self.dopasowanie.kable

    @property
    def gniazdo_w_skrzynce(self):
        return self.gniazdo if self.miejsce == "wibrator" else None

    def skrzynka(self, x, z=0.0):
        ramie = max((abs(q[1]) for os in self.zasilany.osie for q in os), default=20.0)
        chwyt = min(max(3 * self.d, 7.0), 14.0, max(0.3 * ramie, 5.0))
        return self.SKRZYNKA(x, z, self.d, self.r, self.p["szcz"], chwyt, self.gniazdo_w_skrzynce, self.przewod_w_skrzynce, self.p.get("pokrycie_w", "wkrety"), self.moc)

    def miejsce_na_wtyk(self, wolne):
        """Gdy za skrzynką nie ma miejsca na wtyk, gniazdo idzie na koniec nośnika."""
        if not self.gniazdo_w_skrzynce or wolne >= self.gniazdo.wtyk[1] + 8:
            return
        self.miejsce = "koniec"
        self.uwagi.append(T("Za skrzynką zostaje {0:.0f} mm, a wtyk potrzebuje {1:.0f} mm. Gniazdo przeniesiono na koniec nośnika.").format(max(wolne, 0), self.gniazdo.wtyk[1] + 8))

    @property
    def zakres_x(self):
        x = [q[0] for e in self.przewody for os in e.osie for q in os]
        return min(x), max(x)


def _dla_miejsca(gniazdo, rodzina):
    """W blasze gniazdo na dwa wkręty stoi pionowo: w poziomie jego śruby trafiałyby w nogi dystansu ósemki."""
    if not gniazdo or rodzina.MIEJSCA != ("blacha",) or gniazdo.rozstaw[1] or not gniazdo.rozstaw[0]:
        return gniazdo
    return replace(gniazdo, kolnierz=gniazdo.kolnierz[::-1], rozstaw=gniazdo.rozstaw[::-1])


# --- Gdzie leży nośnik ---------------------------------------------------
# `klasa` to Nosnik z tego pliku albo jego wersja z bryłami.

def pod_elementami(q, klasa=Nosnik):
    """Oś nośnika leży tak nisko, żeby zmieściła się skrzynka, a kabel przeszedł obok elementów."""
    n = klasa(q.p)
    # Tulejki i nakrętki na prętach są od nich grubsze i nie mogą trafić w pokrywę skrzynki.
    zapas = max(3.0, max(n.promien_podkladki, n.promien_tulejki) - n.szer / 2 + 0.5) if n.szpilka else 0.0
    skrzynka = q.skrzynka(q.zasilany.port[0][0])
    odstep = max(skrzynka.pol_z, q.d / 2 + n.scianka_uchwytu + 1) + zapas
    return klasa(q.p, z=-(odstep + n.wys / 2))


def w_osi_petli(q, klasa=Nosnik):
    """Zwykle w samym środku. W małej pętli para szpilek idzie wyżej, żeby dolna nakrętka ominęła skrzynkę."""
    n = klasa(q.p)
    if not n.w_pionie:
        return n
    skrzynka = q.skrzynka(q.zasilany.port[0][0], min(p[2] for os in q.zasilany.osie for p in os))
    w_gore = skrzynka.z + skrzynka.pol_z + 0.5 + max(n.promien_podkladki, n.promien_tulejki) - n.osie[-1][1]
    return klasa(q.p, z=w_gore) if w_gore > 0 else n


def przy_osemkach(q, klasa=Nosnik):
    """Szpilki idą przez środki rombów, a każdy inny nośnik biegnie pod środkiem ósemek, we wcięciu między rombami.

    Symetria idealnego modelu może ograniczać sprzężenie; nie gwarantuje tego dla rzeczywistej konstrukcji.
    """
    if q.p["nosnik"] == "szpilka":
        boki = [bok / sqrt(2) for _, _, bok in q.rodzina.osemki(q.p, q.w)]
        return klasa(q.p, rozstaw_szpilek=min(boki) + max(boki))
    n = klasa(q.p)
    return klasa(q.p, z=-(n.polowa + n.wys / 2 + n.scianka_uchwytu + 1.5 * q.d + 2.0))


UKLADY = {"pod": pod_elementami, "os": w_osi_petli, "osemki": przy_osemkach}


def nosnik(q, klasa=Nosnik):
    """Nośnik tej anteny albo None, gdy go nie ma lub antena wisi na linkach."""
    r = q.rodzina
    return UKLADY[r.UKLAD_NOSNIKA](q, klasa) if r.NOSNIK and not r.wisi(q.p, q.w) else None


def ustal_zlacze(q):
    """Za skrzynką Yagi, Moxona i QQ stoi reflektor, więc wtyk może się tam nie zmieścić."""
    x = q.zasilany.port[0][0]
    zapas = {"pod": 6, "os": 2}.get(q.rodzina.UKLAD_NOSNIKA)
    if q.rodzina.NOSNIK and zapas and x > 0 and q.rodzina.KLUCZ != "krzyzowa":
        q.miejsce_na_wtyk(q.skrzynka(x).tyl - q.d / 2 - zapas)


def walce(q):
    """[Walec] metalowego nośnika dla symulacji."""
    ustal_zlacze(q)
    n = nosnik(q)
    if not n or not n.metalowy:
        return ()
    od, do = q.zakres_x
    # Za ostatnim elementem pole szybko gaśnie, a przed blachą nośnik zaczyna się od niej.
    tyl = 0.0 if q.rodzina.reflektor(q.p, q.w) else od - max(60.0, 0.1 * fala(q.p["f"]))
    # W ósemkach nakrętka kończy rzeczywisty pręt tuż za ostatnim uchwytem.
    przod = do + WYSTAJE
    if q.rodzina.UKLAD_NOSNIKA == "osemki" and n.szpilka:
        przod = do + q.d / 2 + NAKRETKI[n.sruba][1] + 3
    return tuple(Walec(y, z, tyl, przod, n.promien_zastepczy) for y, z in n.osie)


def za_gruby(n, f):
    return n.metalowy and max(n.szer, n.wys if not n.w_pionie else 0.0) > NAJGRUBSZY * fala(f)


__all__ = ["IZOLATOR", "METAL", "NAKRETKI", "Nosnik", "Plan", "SCIANKA", "Skrzynka", "TYL_SKRZYNKI", "material", "nosnik", "ustal_zlacze", "walce", "za_gruby"]
