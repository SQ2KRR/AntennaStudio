"""Wspólny słownik konstrukcji: pola formularza, przewody, wzory ze źródłami. Bez FreeCAD-a.

Układ każdej anteny jest ten sam: X wzdłuż nośnika (kierunek promieniowania), Y w poziomie, Z do góry.
Długości w milimetrach, częstotliwości w megahercach.
"""
from qfh_studio.jezyk import T

from dataclasses import dataclass
from math import hypot

C = 299792.458          # km/s, czyli zarazem MHz·mm
STOPA = 304.8
WISZACE = 1200.0        # mm; dłuższe ramię z drutu wiesza się na linkach, zamiast stawiać na uchwytach


def fala(f):
    return C / f


@dataclass(frozen=True)
class Pole:
    """Jedno ustawienie formularza. `opcje` zamienia pole liczbowe w listę, a jednostka „tak” w pole wyboru."""
    klucz: str
    etykieta: str
    domyslna: object
    podpowiedz: str
    jednostka: str = "mm"
    od: float = 0.0
    do: float = 1.0
    grupa: str = T("Antena")
    zaawansowane: bool = False
    opcje: tuple = ()
    gdy: tuple = ()         # (klucz innego pola, dopuszczalne wartości); poza nimi ustawienie jest ukryte

    @property
    def calkowite(self):
        return self.jednostka in ("szt.", "nr")

    @property
    def przelacznik(self):
        return self.jednostka == "tak"


@dataclass(frozen=True)
class Przewod:
    """Jeden element z metalu. `osie` to łamane; w elemencie zasilanym zaczynają się przy P1 albo P2."""
    znak: str
    nazwa: str
    osie: tuple
    srednica: float
    port: tuple = ()        # (P2, P1), gdy element jest zasilany
    zamkniety: bool = False

    @property
    def dlugosc(self):
        return sum(hypot(*(b - a for a, b in zip(p, q))) for os in self.osie for p, q in zip(os, os[1:]))

    def przesun(self, x):
        def w(q):
            return (q[0] + x, q[1], q[2])
        return Przewod(self.znak, self.nazwa, tuple(tuple(w(q) for q in os) for os in self.osie), self.srednica,
                       tuple(w(q) for q in self.port), self.zamkniety)


@dataclass(frozen=True)
class Zrodlo:
    tytul: str
    miejsce: str
    adres: str = ""


@dataclass(frozen=True)
class Wzor:
    """Wzór z podstawionymi liczbami. `wymiar` wskazuje klucz wymiaru, który potem poprawia symulacja."""
    symbol: str
    opis: str
    rownanie: str
    podstawienie: str
    wartosc: float
    jednostka: str
    zrodlo: str
    wymiar: str = ""


ZRODLA = {
    "marty_2400": Zrodlo("Martybugs, Biquad Antenna Construction", T("bok i przybliżony odstęp przy 2,4 GHz"), "https://martybugs.net/wireless/biquad/"),
    "dg5ygi_2442": Zrodlo("DG5YGI, Doppelquad", T("wymiary dla 2442 MHz"), "https://subd.de/13cm_dquad.html"),
    "kraus_5750": Zrodlo("G. Kraus (DG8GB), UKW-Berichte 4/2020", T("s. 203–204, kalkulator przed dostrojeniem"), "https://www.gunthard-kraus.de/CD_Kraus-Publications/Alle_Publikationen/2020-4_Entwurf%20einer%20Biquad-Antenne%20f%C3%BCr%205%2C8%20GHz/04_UKW_S203_210.pdf"),

    "dk7zb_4": Zrodlo(T("DK7ZB, 5-elementowa Yagi 50 Ω"), T("tabela 430–440 MHz, kolumna 4 mm"), "https://dk7zb.darc.de/70cm/5.htm"),
    "dk7zb_6": Zrodlo(T("DK7ZB, 5-elementowa Yagi 50 Ω"), T("tabela 430–440 MHz, kolumna 6 mm"), "https://dk7zb.darc.de/70cm/5.htm"),
    "dg7ybn_6": Zrodlo("DG7YBN, YBN 70-5m", T("Geometria, kolumna Plastic Boom & Insulators, 6 mm"), "https://www.dg7ybn.de/432MHz/70_5.htm"),

    "arrl_dipol": Zrodlo("ARRL, Single Band Dipoles", "L [ft] = 468 / f [MHz]", "https://www.arrl.org/single-band-dipoles"),
    "petlowy": Zrodlo(T("Dipol pętlowy: prąd dzieli się na dwa jednakowe pręty"), T("R = 4 · 73 Ω; symetryzator 4:1 z odcinka kabla λ/2")),
    "piec_osmych": Zrodlo("ON6MU, VHF 5/8 wave vertical", T("5/8 λ, trzy przeciwwagi i cewka u podstawy; indukcyjność dobiera nasza symulacja"),
                          "https://www.qsl.net/on6mu/schemas/on6muvhf58verticalantenna.htm"),
    "jpole": Zrodlo(T("Wymiary J-pole według M0UKD"), T("3λ/4, λ/4 i odczep λ/40, każdy ze współczynnikiem skrócenia"), "https://deepbluembedded.com/j-pole-antenna-calculator/"),
    "nbs688": Zrodlo("P. P. Viezbicke, Yagi Antenna Design, NBS Technical Note 688 (1976)", T("tabela 1 i rozdz. 3.3-3.4"),
                     "https://www.nist.gov/publications/yagi-antenna-design"),
    "dk7zb": Zrodlo("M. Steyer (DK7ZB), Theory of the DK7ZB-Match", T("tabela transformacji ćwierćfalowych"),
                    "https://www.qsl.net/d/dk7zb/dk7zb-match.htm"),
    "moxgen": Zrodlo("L. B. Cebik (W4RNL), Designing Moxon Rectangles by Equation and by Model", T("równania regresji A-D"),
                     "https://antenna2.github.io/cebik/content/moxon/moxgen.html"),
    "arrl_quad": Zrodlo(T("The ARRL Antenna Book, rozdz. 12, Quad Arrays"), "W = 1005/f, R = 1030/f, D = 975/f [ft]",
                        "https://www.qrz.ru/schemes/contribute/arrl/chap12.pdf"),
    "nvarc_delta": Zrodlo(T("NVARC Signal, marzec 2026"), T("s. 16, obwód 1005/f [ft]"),
                          "https://n1nc.org/wp-content/uploads/2026/03/2026-03.pdf#page=16"),
    "ansof_biquad": Zrodlo("AN-SOF, High-Gain Biquad Antenna with Planar Reflector", T("bok 0,258 λ, odstęp 0,12 λ, 10,5 dBi"),
                           "https://antennasimulator.com/index.php/knowledge-base/"
                           "high-gain-biquad-antenna-with-planar-reflector-analysis-and-applications-for-the-866-5-mhz-ism-band/"),
    "martybugs": Zrodlo("Martybugs, Double Biquad", T("reflektor 110 × 220 mm, odstęp 15 mm przy 2,4 GHz"),
                        "https://martybugs.net/wireless/biquad/double.cgi"),
    "mcneil": Zrodlo("Andrew McNeil, Long Biquad Yagi Template", T("s. 4; odstępy 19 i 17 mm przy 2400 MHz (szablon od użytkownika)"),
                     "https://www.stlfinder.com/model/biquad-yagi-antenna-2-4-ghz-3iMPDKjb/1598428"),
    "carrel": Zrodlo("R. L. Carrel, Analysis and Design of the Log-Periodic Dipole Antenna (1961), AD0264558", T("rozdz. 3 i 4"),
                     "https://apps.dtic.mil/sti/tr/pdf/AD0264558.pdf"),
    "hamwaves": Zrodlo("S. Stroobandt (ON4AA), Log-Periodic Dipole Array Calculator", T("wzory na Bar, Bs, Zc,N i linię"),
                       "https://hamwaves.com/lpda/en/"),
    "cross": Zrodlo(T("ARRL, Satellite project (krzyżowa Yagi)"), T("druga Yagi przesunięta o λ/4, linie 75 Ω"),
                    "https://www.arrl.org/shop/files/pdfs/Satellite%20project.pdf"),
    "walec": Zrodlo(T("Walec przewodzący w polu quasi-statycznym"), T("P = 2π·ε0·r²·E⊥, M∥ = -π·r²·H∥, M⊥ = -2π·r²·H⊥; sprawdzone pełną siatką powierzchni i NEC2")),
    "vk2ku": Zrodlo("G. Fletcher (VK2KU), Effects of Boom and Element Diameters on Yagi Element Lengths (2000)",
                    T("metalowy nośnik zmniejsza indukcyjność elementu, czyli dodaje ujemną reaktancję"), "https://qsl.net/py4zbz/antenas/EffectsBoomVK2KU.pdf"),
    "plaszczyzna_h": Zrodlo("US 6333717, Diagonal supporting conductors for loop antennas", T("przewodnik w głównej płaszczyźnie H pętli nie zmienia jej pracy"),
                            "https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6333717"),
    "fala": Zrodlo(T("Definicja długości fali"), T("λ = c / f, a c = 299 792 458 m/s z definicji metra"), "https://www.bipm.org/en/si-base-units/metre"),
    "linia": Zrodlo(T("Równanie linii bezstratnej"), T("transformator ćwierćfalowy: Zt = √(Z0 · R)")),
    "monopol": Zrodlo(T("Teoria obrazu: monopol λ/4 nad masą to połowa dipola"), T("Rm = 73 / 2 Ω; opuszczenie przeciwwag podnosi R")),
    "coppens": Zrodlo(T("J. Coppens (ON6JC), kalkulator QFH"), T("mnożniki 1,026 i 0,975, tabela skrócenia według średnicy drutu"), "https://jcoppens.com/ant/qfh/calc.en.php"),
    "kilgus": Zrodlo("C. C. Kilgus, Resonant quadrifilar helix design (1970)", T("geometria pętli skręconej na walcu")),
    "keen_roboczy": Zrodlo("K. Keen, Electronics Letters 46(8), 550–552 (2010)", T("wariant roboczy: pełnego tekstu i wzorów nie zweryfikowano; poniżej podano geometrię implementacji"),
                         "https://www.researchgate.net/publication/224132403_Bandwidth_dependence_of_resonant_quadrifilar_helix_antenna"),
    "spirala_geo": Zrodlo(T("Geometria spirali Archimedesa i logarytmicznej"), T("równania parametryczne krzywej; długość jest całką z ds, bez obietnicy parametrów RF")),
    "kraus": Zrodlo(T("J. D. Kraus, helisa osiowa; Circularly Polarized Antenna Technology, rozdz. 5"), T("równania 5.9-5.12")),
    "andrews": Zrodlo("H. W. Andrews, The Collinear Antenna Array, Cruft Laboratory TR 178 (1953), DTIC AD0027101",
                      T("odcinki półfalowe łączy odcinek odwracający fazę")),
    "petla": Zrodlo(T("C. Moore (W9LZX) / ARRL Antenna Book, rozdz. 12"), T("pętla o obwodzie jednej fali"),
                    "https://www.qrz.ru/schemes/contribute/arrl/chap12.pdf"),
}

# Rejestr źródeł dodatkowych wzorców, wspólny dla tabeli i bibliografii.
from .wzorce import GEOMETRIE
ZRODLA.update({k: Zrodlo(r.nazwa, r.uwaga, r.url) for k,r in GEOMETRIE.items()})
