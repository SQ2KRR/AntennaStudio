"""Jak mocne mają być drukowane części i jakie siły na nie działają. Same liczby, bez FreeCAD-a.

Stopień mówi, ile dodać plastiku, a styl, gdzie go dodać. Dzięki temu każda część korzysta z tych samych reguł.
"""
from qfh_studio.jezyk import T

from dataclasses import dataclass
from math import hypot, pi

from .podstawy import Pole

GRUPA = T("Wytrzymałość")
STOPNIE = (("zwykla", T("Zwykła")), ("mocna", T("Wzmocniona")), ("pancerna", T("Pancerna, najgrubsza")))
STYLE = (("pelny", T("Masywny: grube, pełne ściany")), ("zebra", T("Żebrowany: żebra i zastrzały")), ("sruby", T("Skręcany na wylot: śruby ściskają warstwy")))
JAJKO, ZEBROWANY, PLYTKA = "jajko", "zebrowany", "plytka"
IZOLATORY = ((JAJKO, T("Jajko: drut i linka przeplecione, plastik ściskany")), (ZEBROWANY, T("Żebrowany: długi, na deszcz i większą moc")), (PLYTKA, T("Płytka z dwoma otworami, najprostsza")))
WZMOCNIONE = ("mocna", "pancerna")
LINKI = (4.0, 5.0, 6.0)         # mm, linka odciągowa dla kolejnych stopni

# Wydruk z PETG albo ASA pęka przy ok. 40 MPa, ale pod stałym obciążeniem pełznie dużo wcześniej.
DOPUSZCZALNE = 10.0             # MPa przy obciążeniu stałym
WIATR, ZWIS = 30.0, 0.03        # m/s i strzałka zwisu jako część rozpiętości
GESTOSC_MIEDZI, CIEZAR_PUSZKI = 8.96e-6, 25.0   # kg/mm³ i N: puszka z 10 m kabla


@dataclass(frozen=True)
class Moc:
    stopien: int = 0
    styl: str = "pelny"

    @property
    def masywny(self):
        return self.styl == "pelny"

    @property
    def zebra(self):
        return self.stopien > 0 and self.styl == "zebra"

    @property
    def sruby(self):
        return self.stopien > 0 and self.styl == "sruby"

    def scianka(self, x):
        """Żebra i śruby same usztywniają część, więc ściana rośnie wtedy mniej."""
        return x + ((0.0, 1.5, 3.0) if self.masywny else (0.0, 0.8, 1.5))[self.stopien]

    def grubosc(self, x):
        return x * ((1.0, 1.35, 1.7) if self.masywny else (1.0, 1.15, 1.35))[self.stopien]

    def dlugosc(self, x):
        """Tuleje i podpory: dłuższe zmniejszają siłę od przechylania w każdym stylu tak samo."""
        return x * (1.0, 1.3, 1.6)[self.stopien]

    @property
    def zebro(self):
        """(wysokość, grubość) żebra w mm."""
        return ((0.0, 0.0), (4.0, 3.0), (7.0, 4.0))[self.stopien] if self.zebra else (0.0, 0.0)

    def sruba(self, m):
        """Następny rozmiar w szeregu; pancerna o dwa, ale nie więcej niż M8."""
        szereg = (3, 4, 5, 6, 8)
        return szereg[min(szereg.index(m) + self.stopien, len(szereg) - 1)]


def moc(p):
    return Moc([k for k, _ in STOPNIE].index(p.get("moc", "zwykla")), p.get("styl", "pelny"))


def pola(na_linkach):
    lista = [Pole("moc", T("Wytrzymałość drukowanych części"), "zwykla", T("O ile grubsze mają być uchwyty, puszki, obejmy i izolatory. Nie zmienia długości anteny, ale przy UHF więcej plastiku obniża rezonans."),
                  grupa=GRUPA, opcje=STOPNIE),
             Pole("styl", T("Sposób wzmocnienia"), "pelny", T("Masywny jest najprostszy w druku. Żebra dają sztywność przy mniejszej ilości plastiku. Śruby na wylot nie pozwalają warstwom się rozejść."),
                  grupa=GRUPA, opcje=STYLE, gdy=("moc", WZMOCNIONE))]
    if na_linkach:
        lista.append(Pole("izolator", T("Kształt izolatorów"), JAJKO, T("W jajku drut i linka przechodzą przez siebie. Nawet gdy plastik pęknie, antena zostaje na linkach."), grupa=GRUPA, opcje=IZOLATORY))
    return tuple(lista)


# --- Siły ----------------------------------------------------------------

def obciazenie_drutu(srednica):
    """N na metr: ciężar miedzi i napór wiatru z boku, złożone pod kątem prostym."""
    ciezar = pi / 4 * srednica ** 2 * 1000 * GESTOSC_MIEDZI * 9.81
    napor = 0.5 * 1.25 * WIATR ** 2 * 1.1 * srednica / 1000
    return hypot(ciezar, napor)


def naciag(rozpietosc, srednica, w_srodku=0.0):
    """Siła w drucie (N) rozpiętym na `rozpietosc` mm. `w_srodku` to ciężar wiszący pośrodku."""
    metry, strzalka = rozpietosc / 1000, ZWIS * rozpietosc / 1000
    return obciazenie_drutu(srednica) * metry ** 2 / (8 * strzalka) + w_srodku * metry / (4 * strzalka)


def nosnosc(promien, srednica, ramion=1):
    """N, przy których drut na łuku naciska na plastik z dopuszczalną siłą. `ramion` = 2, gdy siłę dzielą oba końce pętli."""
    return DOPUSZCZALNE * promien * srednica * ramion
