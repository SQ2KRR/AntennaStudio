"""Anteny stojące na maszcie: 5/8 fali z cewką, J-pole i duża QFH z drutu na ramionach."""
from qfh_studio.jezyk import T

from dataclasses import replace
from math import cos, inf, log10, pi, radians, sin

from .. import obliczenia as obl
from . import rf
from .podstawy import Pole, Przewod, Wzor, fala
from .pretowe import GroundPlane, SZCZELINA
from .rodzina import Rodzina


# --- 5/8 fali ------------------------------------------------------------

def zwoje_cewki(indukcyjnosc, srednica, skok):
    """Liczba zwojów cewki jednowarstwowej ze wzoru Wheelera; µH i mm.

    L = D²·N² / (18D + 40·N·skok) w calach to równanie kwadratowe na N.
    """
    d, s = srednica / 25.4, skok / 25.4
    a, b, c = d * d, -40 * indukcyjnosc * s, -18 * indukcyjnosc * d
    return (-b + (b * b - 4 * a * c) ** 0.5) / (2 * a)


class PiecOsmych(GroundPlane):
    KLUCZ, NAZWA = "piec_osmych", T("Pionowa 5/8 λ z cewką")
    OPIS = T("Dookólna. Zysk nad ćwiartką daje dopiero na dużej metalowej płaszczyźnie; z czterema przeciwwagami symulacja go nie potwierdza. Cewkę nawijasz na wydrukowanym karkasie.")
    ZAKRES, PASMO, SREDNICA = (45.0, 500.0), 0.06, 0.002
    NIESKALOWANE = ("X_L",)
    STROJONE = {"l_W": (0.02, 0.88, 1.08), "l_P": (0.04, 0.8, 1.2), "X_L": (0.08, 0.3, 2.5)}
    ZALOZENIA = T("Cewka jest w modelu skupiona i bezstratna. Jej indukcyjność poprawia się ściskaniem albo rozciąganiem zwojów przy pomiarze. "
                  "Bez masztu i kabla; prąd na ekranie kabla ogranicz koralikami ferrytowymi.")

    def pola(self):
        return (Pole("fi_promiennika", T("Średnica promiennika"), 10.0, T("Pręt albo rurka. Musi stać sama, więc na niższych pasmach wybierz grubszą."), "mm", 2.0, 16.0),
                Pole("kat_P", T("Pochylenie przeciwwag w dół"), 20.0, T("Lekkie pochylenie zbliża opór anteny do 50 Ω."), "°", 0.0, 45.0),
                Pole("fi_cewki", T("Średnica karkasu cewki"), 20.0, T("Średnica wydrukowanego rdzenia, na którym leży drut cewki."), "mm", 12.0, 40.0),
                Pole("drut_cewki", T("Średnica drutu cewki"), 1.5, T("Drut miedziany emaliowany albo srebrzony. Od niego zależy skok zwojów."), "mm", 0.8, 2.5))

    def wzory(self, p):
        d = fala(p["f"])
        return [Wzor("λ", T("długość fali"), "λ = 299792,458 / f", f"299792,458 / {p['f']:g}", d, "mm", "fala"),
                Wzor("h", T("promiennik razem z cewką"), "h = 0,95 · 5λ / 8", f"0,95 · 5 · {d:.1f} / 8", 0.95 * 0.625 * d, "mm", "piec_osmych", "l_W"),
                Wzor("lp", T("przeciwwaga od osi do końca"), "lp = λ / 4", f"{d:.1f} / 4", d / 4, "mm", "monopol", "l_P"),
                Wzor("XL", T("reaktancja cewki przy częstotliwości środkowej"), "XL ≈ -X(h)", T("wartość startowa, właściwą dobiera symulacja"), 200.0, "Ω", "piec_osmych", "X_L")]

    def przewody(self, p, w):
        """Promiennik jest grubszy od przeciwwag, więc to osobny przewód; łączą się w punkcie zasilania."""
        calosc = super().przewody(p, w)[0]
        promiennik, *przeciwwagi = calosc.osie
        return [replace(calosc, nazwa="promiennik", osie=(promiennik,), srednica=p["fi_promiennika"]), Przewod("P", "przeciwwagi", tuple(przeciwwagi), p["drut"])]

    def punkt(self, uklad, f, p, d):
        z, prady = self._z_cewka(uklad, f, p)
        if z.real <= 0:
            return rf.Punkt(f, z, z, float("nan"), float("nan"))
        przod, tyl = (uklad.zysk(f, prady, prady[uklad.model.wejscia[0]].real / 2, (zn, 0, 0)) for zn in (1, -1))
        return rf.Punkt(f, z, z, przod, tyl)

    @staticmethod
    def _z_cewka(uklad, f, p):
        prady = uklad.prady(f)
        z = complex(1 / prady[uklad.model.wejscia[0]])
        return z + 1j * uklad.cewka * f / p["f"], prady

    def uklad(self, p, w, reflektor=None, gestosc=rf.GESTOSC, walce=(), gestosc_kraty=10):
        gotowy = super().uklad(p, w, reflektor, gestosc, walce, gestosc_kraty)
        gotowy.cewka = w["X_L"]
        return gotowy

    @staticmethod
    def cewka(p, w):
        """(indukcyjność µH, zwoje, skok mm). Skok to dwie średnice drutu: zwoje się nie stykają i można je ścisnąć."""
        indukcyjnosc, skok = w["X_L"] / (2 * pi * p["f"]), 2 * p["drut_cewki"]
        return indukcyjnosc, zwoje_cewki(indukcyjnosc, p["fi_cewki"] + p["drut_cewki"], skok), skok


# --- J-pole --------------------------------------------------------------

class JPole(Rodzina):
    KLUCZ, NAZWA = "jpole", "J-pole"
    MIEJSCA, SREDNICA, NOSNIK = ("odczep",), 0.004, ""
    OPIS = T("Pionowa, dookólna i bez przeciwwag. Dół ma jak litera J: krótka rurka obok długiej dopasowuje antenę do kabla.")
    ZAKRES, PASMO = (45.0, 230.0), 0.04
    STROJONE = {"l_W": (0.01, 0.92, 1.08), "l_S": (0.02, 0.85, 1.15), "h_Z": (0.1, 0.4, 2.5)}
    ZALOZENIA = T("Metalowy maszt pod anteną i ekran kabla są poza modelem. Dławik na kablu tuż pod skrzynką jest tu konieczny.")

    def pola(self):
        return (Pole("odstep_J", T("Odstęp osi obu rurek"), 0.0, T("0 dobiera odstęp do długości fali i średnicy rurki."), "mm", 0.0, 150.0, zaawansowane=True),)

    @staticmethod
    def odstep(p):
        # Mniej niż dwie średnice utrudnia skrzynkę zasilania, a dużo ponad λ/50 zaczyna promieniować dół anteny.
        return p["odstep_J"] or round(max(2.4 * p["drut"] + 8, fala(p["f"]) / 60, 22.0), 1)

    def wzory(self, p):
        d = fala(p["f"])
        return [Wzor("λ", T("długość fali"), "λ = 299792,458 / f", f"299792,458 / {p['f']:g}", d, "mm", "fala"),
                Wzor("A", T("długa rurka od mostka do końca"), "A = 0,95 · 3λ / 4", f"0,95 · 3 · {d:.1f} / 4", 0.95 * 0.75 * d, "mm", "jpole", "l_W"),
                Wzor("B", T("krótka rurka od mostka do końca"), "B = 0,95 · λ / 4", f"0,95 · {d:.1f} / 4", 0.95 * d / 4, "mm", "jpole", "l_S"),
                Wzor("C", T("punkt zasilania nad mostkiem"), "C = 0,95 · λ / 40", f"0,95 · {d:.1f} / 40", 0.95 * d / 40, "mm", "jpole", "h_Z")]

    def przewody(self, p, w):
        s, h = self.odstep(p), w["h_Z"]
        p1, p2 = (0.0, 0.0, h), (0.0, -s, h)
        osie = ((p1, (0.0, 0.0, w["l_W"])), (p1, (0.0, 0.0, 0.0), (0.0, -s, 0.0), p2), (p2, (0.0, -s, w["l_S"])))
        return [Przewod("J", "rurki J", osie, p["drut"], (p2, p1))]


# --- Duża QFH ------------------------------------------------------------

class QfhNaRamionach(Rodzina):
    """Ta sama klasyczna QFH co w osobnym edytorze, ale drut trzymają ramiona z rurek zamiast drukowanego walca."""
    KLUCZ, NAZWA = "qfh_ramiona", T("QFH na ramionach (duża)")
    MIEJSCA, SREDNICA, NOSNIK = ("dol_rury",), 0.0012, ""
    OPIS = T("Polaryzacja kołowa, dwie skręcone pętle z drutu na rurze PVC. Dla pasm, w których walec nie zmieści się na drukarce: drukujesz piasty i końcówki ramion.")
    ZAKRES, PASMO = (85.0, 240.0), 0.03
    NIESKALOWANE = ("roz",)
    STROJONE = {"obw": (0.01, 0.92, 1.1), "roz": (0.15, 0.4, 2.5)}
    KIERUNEK = (0.0, 0.0, 1.0)
    SIATKI = (22, 36)
    ZWOJ = 12       # odcinków łamanej na jedno ramię helisy
    ZALOZENIA = T("Rura i ramiona to dielektryki poza modelem. Kabel w rurze i dławik na szczycie też nie są policzone.")

    def pola(self):
        return (Pole("smuklosc", T("Średnica do wysokości"), 0.44, T("Mniejsza wartość daje wyższą i węższą antenę."), "", 0.3, 0.7),
                Pole("skretnosc", T("Polaryzacja"), "RHCP", T("Satelity pogodowe i GNSS nadają prawoskrętnie. Dla radia FM kierunek skrętu nie ma znaczenia."),
                     opcje=(("RHCP", T("Prawoskrętna, RHCP")), ("LHCP", T("Lewoskrętna, LHCP")))),
                Pole("fi_ramienia", T("Średnica ramion"), 10.0, T("Pręty lub rurki z laminatu szklanego albo kołki drewniane."), "mm", 6.0, 16.0),
                replace(SZCZELINA, domyslna=10.0))

    def wzory(self, p):
        d = fala(p["f"])
        dlugosc, roz = obl.wspolczynniki_kalkulatora(p["f"], p["drut"], 0.0)
        obwod = dlugosc * d
        petle = self._petle(p, {"obw": obwod, "roz": roz})
        return [Wzor("λ", T("długość fali"), "λ = 299792,458 / f", f"299792,458 / {p['f']:g}", d, "mm", "fala"),
                Wzor("O", T("średni obwód obu pętli"), "O = k · λ", f"{dlugosc:.4f} · {d:.1f}", obwod, "mm", "coppens", "obw"),
                Wzor("δ", T("o tyle duża pętla jest większa, a mała mniejsza"), "δ = (1,026 - 0,975) / 2,001", f"{roz:.4f}", roz, "", "coppens", "roz"),
                Wzor("D", T("średnica w osi drutu"), "O = 2√(H² + (πD/2)²) + 2D", T("z obwodu i zadanej smukłości"), 2 * petle.promien, "mm", "kilgus")]

    @staticmethod
    def _petle(p, w):
        return obl.petle_z_wspolczynnikow(p["f"], w["obw"] / fala(p["f"]), w["roz"], p["smuklosc"])

    def wymiary(self, p, w):
        """(promień, [(znak, kąt u góry, wysokość)]); z = 0 leży na wysokości zasilania."""
        x = self._petle(p, w)
        return x.promien, [("A", 0.0, x.duza), ("B", -pi / 2, x.mala)]

    def przewody(self, p, w):
        r, petle = self.wymiary(p, w)
        zn = 1 if p["skretnosc"] == "RHCP" else -1
        s = p["szcz"] / 2 / 2 ** 0.5
        p1, p2 = (s, -s * zn, 0.0), (-s, s * zn, 0.0)
        osie = []
        for _, kat, h in petle:
            tam = self._polowa(r, kat, h, zn)
            powrot = self._polowa(r, kat + pi, h, zn)
            osie.append((p1, *tam, (0.0, 0.0, -h), *reversed(powrot), p2))
        return [Przewod("Q", "pętle QFH", tuple(osie), p["drut"], (p2, p1))]

    def _polowa(self, r, kat, h, zn):
        katy = [(kat + pi * n / self.ZWOJ, -h * n / self.ZWOJ) for n in range(self.ZWOJ + 1)]
        return [(r * cos(a), zn * r * sin(a), z) for a, z in katy]

    def punkt(self, uklad, f, p, d):
        zwykly = super().punkt(uklad, f, p, d)
        prady = uklad.prady(f)
        x, y, _ = uklad.pole(f, prady, self.KIERUNEK)
        a, b = abs(x + 1j * y), abs(x - 1j * y)
        return replace(zwykly, ar=20 * log10((a + b) / abs(a - b)) if a != b else inf, tyl=float("nan"))

    def _ocena(self, p, w, d, gestosc=rf.GESTOSC, skonczony=False):
        uklad = self.uklad(p, w, None, gestosc)
        punkty = [self.punkt(uklad, f, p, d) for f in self.czestotliwosci_strojenia(p)]
        if any(x.z.real <= 0 for x in punkty):
            return rf.ODRZUCONE
        # Sam SWR nie wystarczy: dwie pętle w fazie też bywają dopasowane, a polaryzacja kołowa wtedy znika.
        return max(1.1, max(x.swr for x in punkty)) + 0.15 * min(punkty[len(punkty) // 2].ar, 20.0)

    @staticmethod
    def kierunek(stopnie):
        """Charakterystyka w pionie: 0° to zenit."""
        kat = radians(stopnie)
        return sin(kat), 0.0, cos(kat)
