"""Anteny z pętli jednej fali: Cubical Quad, Delta Loop i rodzina biquadów."""
from qfh_studio.jezyk import T, znak

from math import hypot, sqrt

from . import wzorce
from .podstawy import STOPA, WISZACE, Pole, Przewod, Wzor, fala
from .pretowe import SZCZELINA
from .rodzina import Rodzina

SKRZYZOWANIE = 2.0      # mm wolnego miejsca między krzyżującymi się drutami


def _petla(znak, nazwa, naroza, d, szcz=0.0, x=0.0):
    """Wielokąt w płaszczyźnie YZ. Zasilany zaczyna się w środku pierwszego boku, czyli dolnego."""
    (y1, z1), (y2, _) = naroza[-1], naroza[0]
    if not szcz:
        punkty = [*naroza, naroza[0]]
        return Przewod(znak, nazwa, (tuple((x, y, z) for y, z in punkty),), d, zamkniety=True)
    srodek = (y1 + y2) / 2
    p1, p2 = (x, srodek + szcz / 2, z1), (x, srodek - szcz / 2, z1)
    return Przewod(znak, nazwa, ((p1, *((x, y, z) for y, z in naroza), p2),), d, (p2, p1))


def kwadrat(bok):
    h = bok / 2
    return [(h, -h), (h, h), (-h, h), (-h, -h)]


class Quad(Rodzina):
    KLUCZ, NAZWA = "qq", "QQ (Cubical Quad)"
    MIEJSCA, SREDNICA, ROZPORKI, UKLAD_NOSNIKA = ("wibrator", "koniec"), 0.004, True, "os"
    NIESKALOWANE = ("k_R", "k_D", "k_a")
    OPIS = T("Kwadratowe pętle o obwodzie około jednej fali. Zysk i dopasowanie zależą od rozstawów, średnic i liczby pętli.")
    ZAKRES, PASMO = (28.0, 2600.0), 0.05
    DOPASOWANIA = ("l75", "wprost")
    STROJONE = {"o_W": (0.015, 0.95, 1.15), "k_R": (0.02, 0.97, 1.12), "a": (0.1, 0.5, 1.6)}
    WAGA_ZYSKU, WAGA_TYLU = 0.2, 0.02
    ZALOZENIA = (T("Wzory 1005/1030/975 pochodzą z cienkich drutów na falach krótkich. Grubszy drut na UHF wydłuża pętlę rezonansową, "
                 "dlatego obwody poprawia symulacja."))

    def pola(self):
        return (Pole("ile", T("Liczba pętli"), 2, T("1: sama pętla zasilana. 2: z reflektorem. Dalsze to direktory z przodu."),
                     opcje=((1, T("1 pętla, bez reflektora")), (2, T("2 pętle: R + W")), (3, T("3 pętle: R + W + D")), (4, T("4 pętle: R + W + 2D")))),
                Pole("odstep", T("Odstęp pętli"), 0.15, T("Punkt startowy w długościach fali. Symulacja poprawia go razem z obwodami."), "λ", 0.1, 0.3, zaawansowane=True),
                SZCZELINA)

    def wzory(self, p):
        f, lam, ile = p["f"], fala(p["f"]), int(p["ile"])
        lista = [Wzor("λ", T("długość fali"), "λ = 299792,458 / f", f"299792,458 / {f:g}", lam, "mm", "fala"),
                 Wzor("W", T("obwód pętli zasilanej"), "W = 1005 · 304,8 / f", f"1005 · 304,8 / {f:g}", 1005 * STOPA / f, "mm", "arrl_quad", "o_W")]
        if ile > 1:
            lista += [Wzor("R/W", T("reflektor większy od pętli zasilanej"), "R / W = 1030 / 1005", "1030 / 1005", 1030 / 1005, "", "arrl_quad", "k_R"),
                      Wzor("a", T("odstęp pętli"), f"a = {p['odstep']:g} · λ", f"{p['odstep']:g} · {lam:.1f}", p["odstep"] * lam, "mm", "arrl_quad", "a")]
        if ile > 2:
            lista.append(Wzor("D/W", T("direktor mniejszy od pętli zasilanej"), "D / W = 975 / 1005", "975 / 1005", 975 / 1005, "", "arrl_quad", "k_D"))
        return lista

    def strojone(self, p):
        # Pojedyncza pętla nie ma reflektora ani odstępu, więc stroi się sam obwód.
        return super().strojone(p) if int(p["ile"]) > 1 else {"o_W": self.STROJONE["o_W"]}

    def petle(self, p, w):
        """[(znak, x, bok)] od reflektora."""
        ile, bok = int(p["ile"]), w["o_W"] / 4
        if ile == 1:
            return [("W", 0.0, bok)]
        lista = [("R", 0.0, bok * w["k_R"]), ("W", w["a"], bok)]
        return lista + [(f"D{n}", (n + 1) * w["a"], bok * w["k_D"]) for n in range(1, ile - 1)]

    def przewody(self, p, w):
        nazwy = {"R": "pętla reflektora", "W": "pętla zasilana"}
        return [_petla(z, nazwy.get(z, "pętla direktora " + z[1:]), kwadrat(b), p["drut"], p["szcz"] * (z == "W"), x) for z, x, b in self.petle(p, w)]


class Petla(Quad):
    """Jedna pętla z Quada jako osobna pozycja: kto szuka „pętli”, nie zgadnie, że to QQ z jednym elementem."""
    KLUCZ, NAZWA = "petla", T("Pętla pełnofalowa")
    OPIS = T("Kwadrat o obwodzie jednej fali, bez reflektora. Odbiera z przodu i z tyłu, ok. 1 dB lepsza od dipola.")
    PASMO = 0.08
    WAGA_TYLU = 0.0

    def pola(self):
        return (SZCZELINA,)

    def wzory(self, p):
        lista = super().wzory({**p, "ile": 1})
        obwod = lista[-1].wartosc
        return [*lista, Wzor("b", T("bok kwadratu, W / 4"), "b = W / 4", f"{obwod:.1f} / 4", obwod / 4, "mm", "arrl_quad")]

    def strojone(self, p):
        return {"o_W": self.STROJONE["o_W"]}

    def petle(self, p, w):
        return super().petle({**p, "ile": 1}, w)


class DipolPetlowy(Rodzina):
    KLUCZ, NAZWA = "petlowy", T("Dipol pętlowy")
    MIEJSCA, SREDNICA = ("wibrator", "koniec"), 0.004
    OPIS = T("Dipol zawinięty w wąską pętlę. Ma szersze pasmo od zwykłego i ok. 280 Ω, dlatego pracuje z symetryzatorem 4:1 z kabla.")
    ZAKRES, PASMO = (45.0, 1000.0), 0.12
    DOPASOWANIA = ("petla4",)
    STROJONE = {"l_W": (0.02, 0.85, 1.1)}
    ZALOZENIA = T("Pręt i oba zagięcia mają tę samą średnicę. Końce są w modelu prostokątne; po zgięciu w łuk zachowaj długość całej pętli.")

    def pola(self):
        return (Pole("wys_petli", T("Odstęp osi obu ramion"), 0.0, T("0 dobiera odstęp do długości fali i średnicy pręta."), "mm", 0.0, 150.0, zaawansowane=True), SZCZELINA)

    @staticmethod
    def odstep(p):
        return p["wys_petli"] or round(max(3 * p["drut"] + 24, fala(p["f"]) / 50, 30.0), 1)

    def wzory(self, p):
        f, d = p["f"], fala(p["f"])
        return [Wzor("λ", T("długość fali"), "λ = 299792,458 / f", f"299792,458 / {f:g}", d, "mm", "fala"),
                Wzor("L", T("pętla od końca do końca"), "L = 468 · 304,8 / f", f"468 · 304,8 / {f:g}", 468 * STOPA / f, "mm", "arrl_dipol", "l_W"),
                Wzor("R", T("opór pętli z dwóch jednakowych prętów"), "R = 4 · 73", "4 · 73", 292.0, "Ω", "petlowy"),
                Wzor("Rg", T("na gnieździe, za symetryzatorem 4:1"), "Rg = R / 4", "292 / 4", 73.0, "Ω", "petlowy")]

    def przewody(self, p, w):
        a, s, h = w["l_W"] / 2, p["szcz"] / 2, self.odstep(p)
        os = ((0.0, s, 0.0), (0.0, a, 0.0), (0.0, a, h), (0.0, 0.0, h), (0.0, -a, h), (0.0, -a, 0.0), (0.0, -s, 0.0))
        return [Przewod("W", "dipol pętlowy", (os,), p["drut"], ((0.0, -s, 0.0), (0.0, s, 0.0)))]


class Delta(Rodzina):
    KLUCZ, NAZWA = "delta", "Delta Loop"
    MIEJSCA, SREDNICA, ROZPORKI, UKLAD_NOSNIKA = ("wibrator", "koniec"), 0.004, True, "os"
    NIESKALOWANE = ("k_R", "k_D", "k_a")
    OPIS = T("Trójkątna pętla jednej fali, zasilana w środku podstawy. Dwukierunkowa, ok. 1 dB lepsza od dipola.")
    ZAKRES, PASMO = (3.5, 1500.0), 0.06
    DOPASOWANIA, TOROIDY = ("l75",), ("tor2",)
    STROJONE = {"obwod": (0.015, 0.95, 1.15), "k_a": (0.05, 0.7, 1.35)}
    ZALOZENIA = T("Pętla w wolnej przestrzeni. Kształt trójkąta zmienia rezystancję: szersza podstawa daje mniejszą.")

    def pola(self):
        return (SZCZELINA, wzorce.pole_geometrii("delta"))

    def wzory(self, p):
        if ref := wzorce.wzory_geometrii(self.KLUCZ,p):
            return ref
        f, lam = p["f"], fala(p["f"])
        o = 1005 * STOPA / f
        return [Wzor("λ", T("długość fali"), "λ = 299792,458 / f", f"299792,458 / {f:g}", lam, "mm", "fala"),
                Wzor("O", T("obwód pętli"), "O = 1005 · 304,8 / f", f"1005 · 304,8 / {f:g}", o, "mm", "nvarc_delta", "obwod"),
                Wzor("a/O", T("podstawa trójkąta równobocznego"), "a / O = 1 / 3", "1 / 3", 1 / 3, "", "nvarc_delta", "k_a"),
                Wzor("a", T("bok na starcie"), "a = O / 3", f"{o:.1f} / 3", o / 3, "mm", "nvarc_delta")]

    @staticmethod
    def naroza(w):
        """Podstawa na dole; z = 0 leży w środku ciężkości trójkąta, czyli w piaście uchwytu."""
        a = w["obwod"] * w["k_a"]
        ramie = (w["obwod"] - a) / 2
        h = sqrt(ramie ** 2 - a ** 2 / 4)
        return [(a / 2, -h / 3), (0.0, 2 * h / 3), (-a / 2, -h / 3)]

    def wisi(self, p, w):
        return max(hypot(*x) for x in self.naroza(w)) > WISZACE

    def przewody(self, p, w):
        return [_petla("W", "pętla trójkątna", self.naroza(w), p["drut"], p["szcz"])]


# --- Biquady -------------------------------------------------------------

def romby(znak, nazwa, x, bok, d, szcz=0.0):
    """Ósemka wzdłuż osi Y. Zasilana ma przerwę w środku, bierna jest tam złączona.

    Zwarcie biernej w środku niczego nie zmienia: z symetrii obu pętli jest tam zero napięcia.
    """
    q, s = bok / sqrt(2), szcz / 2
    osie = tuple(((x, 0.0, s), (x, e * q, q), (x, 2 * e * q, 0.0), (x, e * q, -q), (x, 0.0, -s)) for e in (1, -1))
    port = ((x, 0.0, -s), (x, 0.0, s)) if szcz else ()
    return Przewod(znak, nazwa, osie, d, port, zamkniety=not szcz)


class Biquad(Rodzina):
    KLUCZ, NAZWA = "biquad", T("Biquad z reflektorem")
    MIEJSCA, SREDNICA = ("blacha",), 0.014
    NOSNIK, ROZPORKI = "", True
    OPIS = T("Dwie kwadratowe pętle nad blachą, 10-11 dBi. Gniazdo w środku blachy, 50 Ω bez dopasowania.")
    ZAKRES, PASMO = (400.0, 6000.0), 0.12
    STROJONE = {"bok": (0.02, 0.85, 1.15), "h": (0.08, 0.6, 1.5)}
    ZALOZENIA = T("Reflektor płaski, bez zagiętych brzegów. Zagięcia po 30 mm zmniejszają listki boczne, ale nie są tu policzone.")
    BLACHA = (1.0, 1.0)
    SIATKI = (22, 32)

    def pola(self):
        wybor = (Pole("wzorzec_biquad", T("Punkt wyjścia Biquada"), "ansof",
                      T("Wybierz wymiary startowe boku i wysokości; reflektor źródłowy można wyłączyć. Średnicę ustaw osobno."),
                      opcje=(("ansof", T("AN-SOF (dotychczasowy)")), *((k,v.nazwa) for k,v in wzorce.BIQUAD.items()))),
                 Pole("blacha_wzorcowa", T("Wymiary reflektora ze źródła"), True,
                      T("Przy wybranym wzorcu ustaw rozmiar blachy z publikacji, przeskalowany geometrycznie. Wyłącz, aby podać własny rozmiar."),
                      "tak", gdy=("wzorzec_biquad", tuple(wzorce.BIQUAD)))) if self.KLUCZ == "biquad" else ()
        return (*wybor, Pole("szcz", T("Szczelina zasilania"), 2.0, T("Odstęp punktów P1 i P2 w środku ósemki. Tu dochodzi kabel."), "mm", 1.0, 15.0, zaawansowane=True),
                Pole("blacha", T("Reflektor, krotność λ"), 1.0, T("1,0 to blacha o boku jednej fali. Przy włączonym reflektorze źródłowym ta wartość jest pomijana."), "λ", 0.8, 2.0, zaawansowane=True),
                Pole("dokladny_reflektor", T("Dostrój z rzeczywistą blachą"), False, T("Dodatkowy lokalny krok po strojeniu na nieskończonej płaszczyźnie. Zajmuje więcej czasu."), "tak", zaawansowane=True))

    def wzory(self, p):
        lam = fala(p["f"])
        ref = wzorce.dla_biquada(p) if self.KLUCZ == "biquad" else None
        if ref:
            return [Wzor("λ", T("długość fali"), "λ = 299792,458 / f", f"299792,458 / {p['f']:g}", lam, "mm", "fala")] + [
                Wzor(k, T("Bok kwadratu") if k=="bok" else T("Odstęp osi od reflektora"),
                     "w = w_ref · f_ref / f", f"{v*p['f']/ref.f:g} · {ref.f:g} / {p['f']:g}", v, "mm", ref.klucz, k)
                for k,v in ref.wymiary(p["f"]).items()]
        return [Wzor("λ", T("długość fali"), "λ = 299792,458 / f", f"299792,458 / {p['f']:g}", lam, "mm", "fala"),
                Wzor("b", T("bok kwadratu, obwód pętli ok. 1 λ"), "b = 0,258 · λ", f"0,258 · {lam:.1f}", 0.258 * lam, "mm", "ansof_biquad", "bok"),
                Wzor("h", T("oś drutu nad blachą"), "h = 0,12 · λ", f"0,12 · {lam:.1f}", 0.12 * lam, "mm", "ansof_biquad", "h"),
                Wzor("G", T("zysk podany w źródle"), T("z symulacji autora"), "10,5", 10.5, "dBi", "ansof_biquad")]

    def reflektor(self, p, w):
        lam = fala(p["f"]) * p["blacha"]
        by,bz = self.BLACHA[0] * lam, self.BLACHA[1] * lam
        ref = wzorce.dla_biquada(p) if self.KLUCZ=="biquad" else None
        if ref and p.get("blacha_wzorcowa",True):
            by,bz = (v*ref.f/p["f"] for v in ref.reflektor)
        # Blacha musi wystawać poza ósemkę, bo inaczej przestaje działać jak lustro.
        return max(by, self.szerokosc(w) + 6), max(bz, 2 * w["bok"] / sqrt(2) + 6)

    @staticmethod
    def szerokosc(w):
        return 4 * w["bok"] / sqrt(2)

    def przewody(self, p, w):
        return [romby("W", "ósemka zasilana", w["h"], w["bok"], p["drut"], p["szcz"])]


class PodwojnyBiquad(Biquad):
    KLUCZ, NAZWA = "double", T("Podwójny biquad")
    OPIS = T("Cztery pętle w rzędzie z jednego drutu, ok. 12,5 dBi. Przy przejściu między pętlami druty krzyżują się bez styku.")
    PASMO = 0.08
    DOPASOWANIA = ("l75", "wprost")
    BLACHA = (1.8, 0.9)
    ZALOZENIA = Biquad.ZALOZENIA + T(" Skrzyżowania rozsuń o 2 mm; zetknięcie drutów odwraca fazę pętli zewnętrznych i gasi wiązkę.")

    def wzory(self, p):
        lam, k = fala(p["f"]), 2400 / p["f"]
        return [Wzor("λ", T("długość fali"), "λ = 299792,458 / f", f"299792,458 / {p['f']:g}", lam, "mm", "fala"),
                Wzor("k", T("skala względem projektu 2,4 GHz"), "k = 2400 / f", f"2400 / {p['f']:g}", k, "", "martybugs"),
                Wzor("b", T("bok kwadratu"), "b = 0,258 · λ", f"0,258 · {lam:.1f}", 0.258 * lam, "mm", "ansof_biquad", "bok"),
                Wzor("h", T("oś drutu nad blachą"), "h = 15 mm · k", f"15 · {k:.4f}", 15 * k, "mm", "martybugs", "h"),
                Wzor("blacha", T("dłuższy bok reflektora w źródle"), "220 mm · k", f"220 · {k:.4f}", 220 * k, "mm", "martybugs")]

    @staticmethod
    def szerokosc(w):
        return 8 * w["bok"] / sqrt(2)

    def przewody(self, p, w):
        q, s, x, o = w["bok"] / sqrt(2), p["szcz"] / 2, w["h"], (SKRZYZOWANIE + p["drut"]) / 2
        osie = tuple(((x, 0.0, s), (x, e * q, q), (x + o, 2 * e * q, 0.0), (x, 3 * e * q, -q), (x, 4 * e * q, 0.0), (x, 3 * e * q, q),
                      (x - o, 2 * e * q, 0.0), (x, e * q, -q), (x, 0.0, -s)) for e in (1, -1))
        return [Przewod("W", "podwójna ósemka zasilana", osie, p["drut"], ((x, 0.0, -s), (x, 0.0, s)))]


# Szablon McNeila przy 2400 MHz, mm: bok ósemki zasilanej, potem kolejnych direktorów.
MCNEIL = (31.5, 30.5, 30.0, 29.5, 29.0, 28.5, 28.0, 27.5, 27.0)


class BiquadYagi(Biquad):
    KLUCZ, NAZWA = "biquad_yagi", "Biquad Yagi"
    OPIS = T("Biquad z reflektorem i ósemkami-direktorami przed nim, 12-13 dBi. Wymiary z szablonu McNeila, zasilanie dostrojone.")
    ZAKRES, PASMO = (1000.0, 6000.0), 0.05
    NOSNIK, UKLAD_NOSNIKA, ROZPORKI, SREDNICA = "szpilka", "osemki", False, 0.012
    DOPASOWANIA = ("wprost",)
    STROJONE = {"b_1": (0.02, 0.9, 1.12), "h": (0.1, 0.5, 1.9), "a_1": (0.1, 0.6, 1.8)}
    WAGA_ZYSKU, WAGA_TEORII = 0.12, 0.2
    SIATKI = (14, 24)
    ZALOZENIA = Biquad.ZALOZENIA + (T(" Szablon McNeila podaje boki i odstępy, ale nie miejsce zasilania. W symulacji jego wymiary dają ok. 22 Ω, "
                                    "więc poprawiane są bok i odstęp ósemki zasilanej oraz pierwszy odstęp direktora."))

    def pola(self):
        return (Pole("ile", T("Liczba ósemek"), 5, T("Pierwsza jest zasilana, następne to direktory. Przyrost zysku zależy od strojenia i geometrii."),
                     opcje=tuple((n, T("{0} ósemek: 1 zasilana + {1} direktorów").format(n, n - 1) if n > 4 else T("{0} ósemki: 1 zasilana + {1} direktory").format(n, n - 1))
                                 for n in range(3, 10))), *super().pola())

    def wzory(self, p):
        k, lam = 2400 / p["f"], fala(p["f"])
        lista = [Wzor("λ", T("długość fali"), "λ = 299792,458 / f", f"299792,458 / {p['f']:g}", lam, "mm", "fala"),
                 Wzor("k", T("skala szablonu"), "k = 2400 / f", f"2400 / {p['f']:g}", k, "", "mcneil"),
                 Wzor("h", T("ósemka zasilana nad blachą"), "h = 19 mm · k", f"19 · {k:.4f}", 19 * k, "mm", "mcneil", "h"),
                 Wzor("a1", T("odstęp do pierwszego direktora"), "a1 = 17 mm · k", f"17 · {k:.4f}", 17 * k, "mm", "mcneil", "a_1"),
                 Wzor("a", T("odstęp między direktorami"), "a = 17 mm · k", f"17 · {k:.4f}", 17 * k, "mm", "mcneil", "a")]
        for n, b in enumerate(MCNEIL[:int(p["ile"])], 1):
            lista.append(Wzor(f"b{n}", T("bok ósemki zasilanej") if n == 1 else T("bok direktora {0}").format(n - 1), f"b{n} = {b:g} mm · k".replace(".", znak()),
                              f"{b:g} · {k:.4f}", b * k, "mm", "mcneil", f"b_{n}"))
        return lista

    @staticmethod
    def szerokosc(w):
        return 4 * w["b_1"] / sqrt(2)

    def reflektor(self, p, w):
        return super().reflektor(p, {**w, "bok": w["b_1"]})

    def osemki(self, p, w):
        """[(znak, x, bok)] od reflektora."""
        x, lista = w["h"], []
        for n in range(1, int(p["ile"]) + 1):
            lista.append(("W" if n == 1 else f"D{n - 1}", x, w[f"b_{n}"]))
            x += w["a_1"] if n == 1 else w["a"]
        return lista

    def przewody(self, p, w):
        return [romby(z, "ósemka zasilana" if z == "W" else "direktor " + z[1:], x, b, p["drut"], p["szcz"] * (z == "W")) for z, x, b in self.osemki(p, w)]
