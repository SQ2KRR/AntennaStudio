"""Anteny z prostych prętów i drutów: dipol, ground plane, Yagi, Yagi krzyżowa, Moxon i LPDA."""
from qfh_studio.jezyk import T, znak

from dataclasses import replace
from functools import lru_cache
from math import cos, cosh, inf, log, log10, nan, pi, radians, sin, sqrt, tan

import numpy as np

from . import nosnik, rf, wzorce
from .podstawy import STOPA, WISZACE, Pole, Przewod, Wzor, fala
from .rodzina import Rodzina

SZCZELINA = Pole("szcz", T("Szczelina zasilania"), 5.0, T("Odstęp między końcami P1 i P2 w osi przewodu. Tu lutujesz kabel."), "mm", 1.0, 40.0,
                 zaawansowane=True)


def ramiona(znak, nazwa, x, dlugosc, szcz, d, opadanie=0.0):
    """Dipol wzdłuż Y z przerwą w środku. P1 leży po stronie +Y. `opadanie`: kąt ramion pod poziomem."""
    s, reszta = szcz / 2, dlugosc / 2 - szcz / 2
    kier = cos(opadanie), -sin(opadanie)
    osie = tuple(((x, zn * s, 0.0), (x, zn * (s + reszta * kier[0]), reszta * kier[1])) for zn in (1, -1))
    return Przewod(znak, nazwa, osie, d, ((x, -s, 0.0), (x, s, 0.0)))


def pret(znak, nazwa, x, dlugosc, d):
    # Środek pręta jest węzłem siatki, więc symetria względem osi zostaje zachowana.
    return Przewod(znak, nazwa, (((x, -dlugosc / 2, 0.0), (x, 0.0, 0.0), (x, dlugosc / 2, 0.0)),), d)


class Dipol(Rodzina):
    KLUCZ, NAZWA = "dipol", T("Dipol półfalowy")
    MIEJSCA, SREDNICA = ("wibrator", "koniec"), 0.006
    OPIS = T("Dwa ramiona, zasilanie w środku. Odniesienie dla wszystkich pozostałych anten.")
    ZAKRES, PASMO = (1.8, 3000.0), 0.08
    DOPASOWANIA, TOROIDY = ("wprost",), ("tor1",)
    STROJONE = {"l_W": (0.02, 0.85, 1.1)}
    ZALOZENIA = T("Drut w wolnej przestrzeni. Bliskość ziemi poniżej λ/2 zmienia rezystancję, a kabel bez dławika staje się trzecim ramieniem.")

    def pola(self):
        return (Pole("kat", T("Kąt między ramionami"), 180.0, T("180° to prosty dipol, ok. 73 Ω. Około 120° (odwrócone V) daje bliżej 50 Ω."),
                     "°", 90.0, 180.0), SZCZELINA, wzorce.pole_geometrii("dipol", gdy=("kat",(180.0,))))

    def wzory(self, p):
        if ref := wzorce.wzory_geometrii(self.KLUCZ,p):
            return ref
        f, d = p["f"], fala(p["f"])
        return [Wzor("λ", T("długość fali"), "λ = 299792,458 / f", f"299792,458 / {f:g}", d, "mm", "fala"),
                Wzor("L", T("dipol od końca do końca"), "L = 468 · 304,8 / f", f"468 · 304,8 / {f:g}", 468 * STOPA / f, "mm", "arrl_dipol", "l_W"),
                Wzor("R", T("rezystancja prostego dipola w rezonansie"), "R ≈ 73", T("wartość teoretyczna cienkiego drutu"), 73.0, "Ω", "monopol")]

    def wisi(self, p, w):
        return w["l_W"] / 2 > WISZACE

    def przewody(self, p, w):
        return [ramiona("W", "dipol", 0.0, w["l_W"], p["szcz"], p["drut"], radians((180 - p["kat"]) / 2))]



class GroundPlane(Rodzina):
    KLUCZ, NAZWA = "gp", "Ground Plane λ/4"
    MIEJSCA, SREDNICA, NOSNIK = ("podstawa",), 0.006, ""
    OPIS = T("Dookólna. Promiennik stoi na gnieździe, a cztery przeciwwagi wychodzą z jego kołnierza.")
    ZAKRES, PASMO = (45.0, 3000.0), 0.08
    STROJONE = {"l_W": (0.02, 0.8, 1.15), "l_P": (0.03, 0.8, 1.4)}
    ZALOZENIA = T("Bez masztu i kabla. Prąd na ekranie kabla ogranicz koralikami ferrytowymi tuż pod gniazdem.")

    def pola(self):
        return (Pole("kat_P", T("Pochylenie przeciwwag w dół"), 45.0, T("Poziome dają ok. 25-35 Ω, pochylone o 45° ok. 50 Ω."), "°", 0.0, 60.0), wzorce.pole_geometrii("gp"))

    def wzory(self, p):
        if ref := wzorce.wzory_geometrii(self.KLUCZ,p):
            return ref
        d = fala(p["f"])
        return [Wzor("λ", T("długość fali"), "λ = 299792,458 / f", f"299792,458 / {p['f']:g}", d, "mm", "fala"),
                Wzor("h", T("promiennik od płaszczyzny kołnierza"), "h = 0,95 · λ / 4", f"0,95 · {d:.1f} / 4", 0.95 * d / 4, "mm", "monopol", "l_W"),
                Wzor("lp", T("przeciwwaga od osi do końca"), "lp = λ / 4", f"{d:.1f} / 4", d / 4, "mm", "monopol", "l_P"),
                Wzor("Rm", T("monopol nad idealną masą"), "Rm = 73 / 2", "73 / 2", 36.5, "Ω", "monopol")]

    def przewody(self, p, w):
        s, r = min(p["szcz_gp"], w["l_W"] / 8), p["r_kolnierza"]
        kat, osie = radians(p["kat_P"]), [((0.0, 0.0, s), (0.0, 0.0, w["l_W"]))]
        for n in range(4):      # tyle otworów ma kołnierz gniazda
            az = pi / 4 + pi / 2 * n
            c, y = cos(az), sin(az)
            # Do otworu prąd płynie po kołnierzu gniazda, dopiero dalej jest drut odgięty w dół.
            koniec = r + (w["l_P"] - r) * cos(kat)
            osie.append(((0.0, 0.0, 0.0), (r * c, r * y, 0.0), (koniec * c, koniec * y, -(w["l_P"] - r) * sin(kat))))
        return [Przewod("W", "promiennik i przeciwwagi", tuple(osie), p["drut"], ((0.0, 0.0, 0.0), (0.0, 0.0, s)))]


# --- Yagi ----------------------------------------------------------------

# NBS TN 688, tabela 1 (d/λ = 0,0085, reflektor 0,2 λ za wibratorem): liczba elementów → (R, direktory, odstęp, dBd z pomiaru).
NBS = {3: (0.482, (0.442,), 0.20, 7.1), 5: (0.482, (0.428, 0.424, 0.428), 0.20, 9.2),
       6: (0.482, (0.428, 0.420, 0.420, 0.428), 0.25, 10.2),
       12: (0.482, (0.432, 0.415, 0.407, 0.398, 0.390, 0.390, 0.390, 0.390, 0.398, 0.407), 0.20, 12.25),
       15: (0.475, (0.424, 0.424, 0.420, 0.407, 0.403, 0.398, 0.394) + (0.390,) * 6, 0.308, 14.2),
       17: (0.482, (0.428, 0.420, 0.407, 0.398, 0.394, 0.390) + (0.386,) * 9, 0.20, 13.4)}
D_NBS = 0.0085


@lru_cache(maxsize=512)
def reaktancja(l, d):
    """Reaktancja własna prostego pręta o długości i średnicy w falach."""
    y = np.linspace(-l / 2, l / 2, 22)
    osie = Przewod("W", "", (tuple((0.0, a, 0.0) for a in y[11:]), tuple((0.0, a, 0.0) for a in y[10::-1])), d, ((0.0, y[10], 0.0), (0.0, y[11], 0.0)))
    return complex(1 / rf.Uklad([osie], rf.C, gestosc=1).prady(rf.C)[0]).imag


def dlugosc_dla_srednicy(l, d):
    """Pręt o innej średnicy, ale tej samej reaktancji własnej, więc z tą samą fazą prądu.

    To odpowiednik krzywych z rys. 9 noty NBS: tam poprawkę mierzono, tu liczy ją ten sam model co resztę anteny.
    """
    cel = reaktancja(l, D_NBS)
    x0, x1 = l, l * 1.01
    y0, y1 = reaktancja(x0, d) - cel, reaktancja(x1, d) - cel
    for _ in range(8):
        if abs(y1) < 0.01 or y1 == y0:
            break
        x0, x1, y0 = x1, x1 - y1 * (x1 - x0) / (y1 - y0), y1
        y1 = reaktancja(x1, d) - cel
    return x1


class Yagi(Rodzina):
    KLUCZ, NAZWA = "yagi", "Yagi-Uda"
    MIEJSCA, SREDNICA = ("wibrator", "koniec"), 0.006
    OPIS = T("Kierunkowa, pręty na wspólnym nośniku. Punkt startowy NBS lub wybrane wymiary z konstrukcji amatorskich.")
    ZAKRES, PASMO = (50.0, 2600.0), 0.05
    DOPASOWANIA = ("l2x75", "wprost")
    STROJONE = {"l_W": (0.02, 0.85, 1.12), "a_R": (0.08, 0.7, 1.5), "a_D": (0.08, 0.5, 1.4), "l_D1": (0.01, 0.94, 1.02)}
    WAGA_ZYSKU, WAGA_TYLU = 0.25, 0.015
    ZALOZENIA = (T("Pręty leżą na izolatorach ponad nośnikiem i nie dotykają go. Poprawki NBS dla elementów przechodzących przez nośnik tu nie dotyczą, "
                 "bo wpływ metalu pod prętami jest policzony razem z anteną."))

    def pola(self):
        ile = Pole("ile", T("Liczba elementów"), 3, T("Układy NBS TN 688; dla pięciu elementów dodatkowe wzorce. Więcej elementów to zwykle dłuższy nośnik i węższe pasmo."),
                   opcje=tuple((n, T("5 elementów — wybór wzorca poniżej") if n==5 and self.KLUCZ=="yagi" else
                                   T("{0} elementów • {1:.1f} λ • {2:g} dBd (NBS)").format(n, 0.2 + s * len(dyr), g).replace(".", znak()))
                               for n, (_, dyr, s, g) in NBS.items()))
        if self.KLUCZ != "yagi":
            return ile, SZCZELINA
        opcje = (("nbs", T("NBS TN688 (dotychczasowy)")), *((k, v.nazwa) for k,v in wzorce.YAGI.items()))
        return ile, SZCZELINA, Pole("wzorzec_yagi", T("Punkt wyjścia Yagi (5 elementów)"), "nbs",
            T("NBS: pierwotna geometria. Wzorce amatorskie zachowują nierówne rozstawy. Ustaw zgodną średnicę i sprawdź symulację."),
            opcje=opcje, gdy=("ile", (5,)))

    def _wzorzec(self, p):
        return wzorce.dla_yagi(p) if self.KLUCZ == "yagi" else None

    def _dopasowania(self, p):
        if self._wzorzec(p) and p.get("dopasowanie", "auto") == "auto":
            return [rf.DOPASOWANIA["wprost"]]
        return super()._dopasowania(p)

    def wzory_zrodlowe(self, p, ref):
        f = p["f"]
        w = ref.wymiary(f)
        opisy = {"l_R":T("Reflektor"), "l_W":T("Wibrator od końca do końca"),
                 "l_D1":T("Direktor 1"), "l_D2":T("Direktor 2"), "l_D3":T("Direktor 3"),
                 "a_R":"R–W", "a_D":"W–D1", "a_2":"D1–D2", "a_3":"D2–D3"}
        return [Wzor("λ", T("długość fali"), "λ = 299792,458 / f", f"299792,458 / {f:g}", fala(f), "mm", "fala")] + [
            Wzor(k, opisy[k], "w = w_ref · f_ref / f", f"{v*f/ref.f:g} · {ref.f:g} / {f:g}", v, "mm", ref.klucz, k)
            for k,v in w.items()]

    def _uklad_nbs(self, p):
        r, dyr, odstep, _ = NBS[int(p["ile"])]
        d = p["drut"] / fala(p["f"])
        return dlugosc_dla_srednicy(r, d), [dlugosc_dla_srednicy(x, d) for x in dyr], odstep

    def wzory(self, p):
        f, lam = p["f"], fala(p["f"])
        ref = self._wzorzec(p)
        if ref:
            return self.wzory_zrodlowe(p, ref)
        r, dyr, odstep = self._uklad_nbs(p)
        zrodlowy_r, zrodlowe_d, _, zysk = NBS[int(p["ile"])]
        lista = [Wzor("λ", T("długość fali"), "λ = 299792,458 / f", f"299792,458 / {f:g}", lam, "mm", "fala"),
                 Wzor("R", T("reflektor"), "R = kR · λ, X(R, d) = X(R NBS)", T("NBS {0:g} λ → {1:.4f} λ dla d = {2:.4f} λ").format(zrodlowy_r, r, p['drut'] / lam),
                      r * lam, "mm", "nbs688", "l_R"),
                 Wzor("W", T("wibrator przed strojeniem"), "W = 0,46 · λ", f"0,46 · {lam:.1f}", 0.46 * lam, "mm", "nbs688", "l_W")]
        for n, (z, x) in enumerate(zip(zrodlowe_d, dyr), 1):
            lista.append(Wzor(f"D{n}", T("direktor {0}").format(n), f"D{n} = kD · λ", f"NBS {z:g} λ → {x:.4f} λ", x * lam, "mm", "nbs688", f"l_D{n}"))
        return lista + [
            Wzor("aR", T("odstęp reflektor-wibrator"), "aR = 0,2 · λ", f"0,2 · {lam:.1f}", 0.2 * lam, "mm", "nbs688", "a_R"),
            Wzor("aD", T("odstęp wibrator-direktor 1"), f"aD = {odstep:g} · λ", f"{odstep:g} · {lam:.1f}", odstep * lam, "mm", "nbs688", "a_D"),
            Wzor("a", T("odstęp między direktorami"), f"a = {odstep:g} · λ", f"{odstep:g} · {lam:.1f}", odstep * lam, "mm", "nbs688", "a"),
            Wzor("G", T("zysk zmierzony przez NBS"), "G [dBi] = G [dBd] + 2,15", f"{zysk:g} + 2,15", zysk + 2.15, "dBi", "nbs688")]

    def polozenia(self, p, w):
        """[(znak, x, długość)] od reflektora."""
        lista = [("R", 0.0, w["l_R"]), ("W", w["a_R"], w["l_W"])]
        x = w["a_R"] + w["a_D"]
        for n in range(1, int(p["ile"]) - 1):
            if "a_2" not in w:
                x = w["a_R"] + w["a_D"] + (n - 1) * w["a"]
            elif n > 1:
                x += w[f"a_{n}"]
            lista.append((f"D{n}", x, w[f"l_D{n}"]))
        return lista

    def przewody(self, p, w):
        nazwy = {"R": "reflektor", "W": "wibrator"}
        return [ramiona(z, nazwy[z], x, l, p["szcz"], p["drut"]) if z == "W" else pret(z, nazwy.get(z, "direktor " + z[1:]), x, l, p["drut"])
                for z, x, l in self.polozenia(p, w)]


class YagiKrzyzowa(Yagi):
    """Dwie jednakowe Yagi pod kątem prostym. Pionowa stoi o λ/4 bliżej przodu, więc równe kable dają polaryzację kołową."""
    KLUCZ, NAZWA = "krzyzowa", T("Yagi krzyżowa (polaryzacja kołowa)")
    OPIS = T("Dwie Yagi na jednym nośniku, przesunięte o λ/4 i zasilane w fazie. Do satelitów.")
    ZAKRES, PASMO = (100.0, 600.0), 0.04
    # Każda Yagi ma własne wejście; dwie linie 75 Ω łączą je przez trójnik z kablem 50 Ω.
    DOPASOWANIA, MIEJSCA = ("wprost",), ("wibrator",)
    # Odstępy kończą się na 0,21 λ, bo o 0,25 λ dalej stoi element drugiej Yagi i uchwyty by się zderzyły.
    STROJONE = {**Yagi.STROJONE, "a_R": (0.08, 0.7, 1.05), "a_D": (0.08, 0.6, 1.05)}
    ZALOZENIA = Yagi.ZALOZENIA + T(" Obie linie od trójnika do anten muszą być równe co do milimetra: 1% λ to 3,6° błędu fazy.")

    def pola(self):
        ile, szcz = super().pola()
        # Układ 6-elementowy ma odstęp 0,25 λ, czyli dokładnie tyle, ile przesunięcie obu Yagi.
        krotkie = tuple(o for o in ile.opcje if o[0] in (3, 5, 12))
        return (Pole("ile", T("Elementów w każdej Yagi"), 3, ile.podpowiedz, opcje=krotkie),
                Pole("skretnosc", T("Polaryzacja"), "RHCP", T("Zmienia tylko to, która połówka pionowego wibratora dostaje żyłę kabla."),
                     opcje=(("RHCP", T("Prawoskrętna, RHCP")), ("LHCP", T("Lewoskrętna, LHCP")))), szcz)

    def wzory(self, p):
        lam = fala(p["f"])
        return super().wzory(p) + [
            Wzor("Δx", T("przesunięcie Yagi pionowej do przodu"), "Δx = λ / 4", f"{lam:.1f} / 4", lam / 4, "mm", "cross", "dx"),
            Wzor("φ", T("opóźnienie fali na tym odcinku"), "φ = 360° · Δx / λ", "360 · 0,25", 90.0, "°", "cross"),
            Wzor("lh", T("każda z dwóch linii 75 Ω do trójnika"), "lh = VF · λ / 4", f"{p['vf']:g} · {lam:.1f} / 4", p["vf"] * lam / 4, "mm", "cross"),
            Wzor("Za", T("docelowy opór jednej gałęzi przy pomijalnym sprzężeniu"), "Za = 75² / (2 · 50)", "112,5 / 2", 56.25, "Ω", "cross")]

    def przewody(self, p, w):
        poziome = super().przewody(p, w)
        pionowe = [_pionowo(x.przesun(w["dx"])) for x in poziome]
        wibratory = [x for x in poziome + pionowe if x.port]
        return wibratory + [x for x in poziome + pionowe if not x.port]

    def przewody_przy_nosniku(self, p, w, walce):
        """Pionowe elementy stoją z boku nośnika, tak samo daleko od jego osi jak poziome nad nim."""
        przewody = self.przewody(p, w)
        # Izolator również ma oś geometryczną; brak walców nie oznacza z=0.
        plan = nosnik.Plan(self, p, w, rf.DOPASOWANIA["wprost"])
        z = nosnik.nosnik(plan).z
        return [_obok(x, z) if x.znak.endswith("v") else x for x in przewody]

    def napiecia(self, p):
        # Znak odpowiada odwróceniu żyły i ekranu na drugim porcie.
        return (1.0, -1.0 if p["skretnosc"] == "RHCP" else 1.0)

    def zasilanie(self, uklad, f, p):
        return rf.trojnik_cwiercfalowy(uklad.admitancja(f), f, p["f"], self.napiecia(p))

    def pobudzenie(self, uklad, f, p):
        return self.zasilanie(uklad, f, p)[0]

    def punkt(self, uklad, f, p, d):
        napiecia, z_we = self.zasilanie(uklad, f, p)
        prady = uklad.prady(f, napiecia)
        wejscia = prady[uklad.model.wejscia]
        z = complex(napiecia[0] / wejscia[0]) if abs(wejscia[0]) > 1e-15 else complex(inf)
        moc = float(np.vdot(napiecia, wejscia).real / 2)
        if moc <= 0 or z_we.real <= 0:
            return rf.Punkt(f, z, z_we, nan, nan)
        przod, tyl = uklad.zysk(f, prady, moc, (1, 0, 0)), uklad.zysk(f, prady, moc, (-1, 0, 0))
        return rf.Punkt(f, z, z_we, przod, tyl, self.osiowosc(uklad, f, prady)[0])

    @staticmethod
    def osiowosc(uklad, f, prady):
        """(AR w dB, czy prawoskrętna) w kierunku +X. Czas exp(+jωt), skrętność według IEEE."""
        _, y, z = uklad.pole(f, prady, (1, 0, 0))
        prawa, lewa = abs(y + 1j * z), abs(y - 1j * z)
        if prawa == lewa:
            return inf, True
        return 20 * log10((prawa + lewa) / abs(prawa - lewa)), prawa > lewa


def _pionowo(x):
    """Obrót o 90° wokół nośnika: +Y przechodzi w +Z."""
    def w(q):
        return q[0], -q[2], q[1]
    return Przewod(x.znak + "v", x.nazwa + " (pion)", tuple(tuple(w(q) for q in os) for os in x.osie), x.srednica, tuple(w(q) for q in x.port))


def _obok(x, z):
    def w(q):
        return q[0], q[1] + z, q[2] + z
    return replace(x, osie=tuple(tuple(w(q) for q in os) for os in x.osie), port=tuple(w(q) for q in x.port))


# --- Moxon ---------------------------------------------------------------

# W4RNL: współczynniki kwadratu, pierwszej potęgi i stała dla x = log10(d/λ).
MOXON = {"A": (-0.0008571428571, -0.009571428571, 0.3398571429), "B": (-0.002142857143, -0.02035714286, 0.008285714286),
         "C": (0.001809523381, 0.01780952381, 0.05164285714), "D": (0.0, 0.001, 0.07178571429)}


class Moxon(Rodzina):
    KLUCZ, NAZWA = "moxon", T("Moxon (prostokąt)")
    MIEJSCA, SREDNICA = ("wibrator", "koniec"), 0.005
    OPIS = T("Dwa elementy z zagiętymi końcami. Mały; prawidłowo dobrany może mieć dobre tłumienie tyłu i wejście bliskie 50 Ω.")
    ZAKRES, PASMO = (45.0, 1500.0), 0.04
    STROJONE = {"A": (0.01, 0.9, 1.1), "C": (0.05, 0.6, 1.5)}
    WAGA_ZYSKU, WAGA_TYLU = 0.1, 0.02
    ZALOZENIA = T("Wzory dotyczą jednej średnicy drutu od 1e-5 do 1e-2 λ i ostrych zagięć. Wymiary mierz między osiami drutu.")

    def pola(self):
        return (SZCZELINA, wzorce.pole_geometrii("moxon"))

    def wzory(self, p):
        if ref := wzorce.wzory_geometrii(self.KLUCZ,p):
            return ref
        lam = fala(p["f"])
        x = log10(p["drut"] / lam)
        opisy = {"A": T("szerokość"), "B": T("końcówki wibratora"), "C": T("przerwa między końcówkami"), "D": T("końcówki reflektora")}
        lista = [Wzor("λ", T("długość fali"), "λ = 299792,458 / f", f"299792,458 / {p['f']:g}", lam, "mm", "fala"),
                 Wzor("x", T("logarytm średnicy w falach"), "x = log10(d / λ)", f"log10({p['drut']:g} / {lam:.1f})", x, "", "moxgen")]
        for n, (a, b, c) in MOXON.items():
            u = a * x * x + b * x + c
            lista.append(Wzor(n, opisy[n], f"{n} = ({a:.5g}·x² {b:+.5g}·x {c:+.5g}) · λ", f"{u:.4f} · {lam:.1f}", u * lam, "mm", "moxgen", n))
        return lista

    def przewody(self, p, w):
        a, xw, s = w["A"] / 2, w["B"] + w["C"] + w["D"], p["szcz"] / 2
        wibrator = tuple(((xw, zn * s, 0.0), (xw, zn * a, 0.0), (xw - w["B"], zn * a, 0.0)) for zn in (1, -1))
        reflektor = (((w["D"], -a, 0.0), (0.0, -a, 0.0), (0.0, 0.0, 0.0), (0.0, a, 0.0), (w["D"], a, 0.0)),)
        return [Przewod("W", "wibrator", wibrator, p["drut"], ((xw, -s, 0.0), (xw, s, 0.0))), Przewod("R", "reflektor", reflektor, p["drut"])]


# --- LPDA ----------------------------------------------------------------

class Lpda(Rodzina):
    """Dipole policzone metodą momentów, a linia między nimi jako obwód. Tak samo robił to Carrel."""
    KLUCZ, NAZWA = "lpda", T("LPDA (logarytmiczna)")
    MIEJSCA, SREDNICA, NOSNIK = ("tyl_linii",), 0.005, ""
    NIESKALOWANE = ("N", "Z0")
    OPIS = T("Jedna antena na całe szerokie pasmo. Dwie metalowe rurki są zarazem nośnikiem i linią zasilającą.")
    ZAKRES, PASMO = (80.0, 3000.0), 1.6
    STROJONE = {"Z0": (0.1, 0.8, 1.8), "stub": (0.1, 0.03, 2.0)}
    WAGA_ZYSKU, WAGA_TEORII = 0.1, 0.0
    SIATKI = (24, 24)
    KROK_PROBEK = 0.008         # rezonanse między strefą czynną a zwarciem mają szerokość ok. 1%
    ZWARCIA, LINIE = (0.04, 0.16, 0.32, 0.48, 0.64, 0.8, 1.0, 1.2, 1.44, 1.76), (0.9, 1.05, 1.2, 1.4)
    ZALOZENIA = T("Linia z rurek okrągłych bez strat; ich odstęp musi być równy na całej długości. Element wchodzi raz w górną, raz w dolną rurkę.")

    def pola(self):
        return (Pole("tau", T("Skala τ"), 0.9, T("Stosunek długości sąsiednich dipoli. Więcej: więcej elementów i zysku."), "", 0.8, 0.96),
                Pole("sigma", T("Odstęp względny σ"), 0.12, T("Odstęp dzielony przez podwójną długość dłuższego dipola. Mniej: krótsza antena, mniejszy zysk."),
                     "", 0.04, 0.18),
                Pole("fi_linii", T("Średnica rurek nośnika"), 10.0, T("Dwie jednakowe rurki aluminiowe albo mosiężne. Razem tworzą linię zasilającą."),
                     "mm", 3.0, 40.0))

    def wzory(self, p):
        t, s, dol, gora = p["tau"], p["sigma"], p["dol"], p["gora"]
        kot = 4 * s / (1 - t)
        bar = 1.1 + 7.7 * (1 - t) ** 2 * kot
        bs = gora / dol * bar
        ile = 1 + log(bs) / log(1 / t)
        l1 = fala(dol) / 2
        n = int(np.ceil(ile - 1e-12))
        ln = l1 * t ** (n - 1)
        # Hamwaves, równanie (12): stosunek długości i średnicy NAJKRÓTSZEGO dipola.
        # Przy stałej średnicy wszystkich prętów nie jest równy stosunkowi najdłuższego.
        zcn = 120 * (log(ln / p["drut"]) - 2.25)
        if zcn <= 0:
            raise ValueError(T("LPDA: najkrótszy dipol jest zbyt gruby dla wzoru na impedancję. Zmniejsz średnicę pręta lub zakres częstotliwości."))
        u = rf.KABEL * sqrt(t) / (8 * s * zcn)
        z0 = rf.KABEL * (u + sqrt(u * u + 1))
        return [Wzor("σopt", T("odstęp największego zysku"), "σopt = 0,243 · τ - 0,051", f"0,243 · {t:g} - 0,051", 0.243 * t - 0.051, "", "hamwaves"),
                Wzor("ctg α", T("kąt rozwarcia"), "ctg α = 4σ / (1 - τ)", f"4 · {s:g} / (1 - {t:g})", kot, "", "hamwaves"),
                Wzor("Bar", T("szerokość obszaru czynnego"), T("Bar = 1,1 + 7,7 (1 - τ)² ctg α"), f"1,1 + 7,7 · {(1 - t) ** 2:.4f} · {kot:.2f}", bar, "", "carrel"),
                Wzor("Bs", T("pasmo struktury"), "Bs = (fmax / fmin) · Bar", f"{gora / dol:.3f} · {bar:.3f}", bs, "", "carrel"),
                Wzor("N", T("liczba dipoli, w górę"), "N = 1 + ln Bs / ln(1/τ)", f"1 + {log(bs):.3f} / {log(1 / t):.3f}", float(n), "szt.", "carrel", "N"),
                Wzor("L1", T("najdłuższy dipol"), "L1 = λmax / 2", f"{fala(dol):.1f} / 2", l1, "mm", "carrel", "L1"),
                Wzor("LN", T("najkrótszy dipol"), "LN = L1 · τ^(N−1)", f"{l1:.1f} · {t:g}^({n}−1)", ln, "mm", "hamwaves"),
                Wzor("ZN", T("impedancja charakterystyczna najkrótszego dipola"), "ZN = 120 [ln(LN / d) - 2,25]", f"120 [ln({ln:.1f} / {p['drut']:g}) - 2,25]", zcn, "Ω", "hamwaves"),
                Wzor("Z0", T("impedancja linii z rurek"), "Z0 = R0 [u + √(u² + 1)], u = R0 √τ / (8 σ ZN)", f"u = {u:.4f}", z0, "Ω", "hamwaves", "Z0"),
                Wzor("S", T("odstęp osi rurek"), "S = D · cosh(Z0 / 120)", f"{p['fi_linii']:g} · cosh({z0:.1f} / 120)", p["fi_linii"] * cosh(z0 / 120), "mm", "hamwaves"),
                Wzor("stub", T("zwarcie linii za najdłuższym dipolem"), "stub = λmax / 8", f"{fala(dol):.1f} / 8", fala(dol) / 8, "mm", "hamwaves", "stub")]

    def dipole(self, p, w):
        """[(x, długość)] od najkrótszego, zasilanego z przodu. x rośnie w stronę promieniowania."""
        dlugosci = [w["L1"] * p["tau"] ** n for n in range(int(w["N"]))]
        x, lista = 0.0, []
        for l in dlugosci:
            lista.append((x, l))
            x += 2 * p["sigma"] * l
        return lista[::-1]

    def poczatek(self, p, nazwy):
        """Koszt ma wiele dołków, bo zwarcie przesuwa wąskie rezonanse po paśmie. Najlepszy znajduje przegląd siatki."""
        teoria, d = self.start(p), rf.DOPASOWANIA["wprost"]

        def koszt(krotnosci):
            return self._ocena(p, {**teoria, **{n: teoria[n] * k for n, k in zip(nazwy, krotnosci)}}, d, self.SIATKI[0])
        return min(([z0, st] for st in self.ZWARCIA for z0 in self.LINIE), key=koszt)

    def ile_probek(self, p):
        return max(9, 1 + 2 * round((p["gora"] - p["dol"]) / p["f"] / self.KROK_PROBEK / 2))

    def _ocena(self, p, w, d, gestosc=rf.GESTOSC):
        uklad = self.uklad(p, w, None, gestosc)
        punkty = [self.punkt(uklad, f, p, d) for f in rf.czestotliwosci(p["dol"], p["gora"], self.ile_probek(p))]
        if any(x.z.real <= 0 for x in punkty):
            return rf.ODRZUCONE
        # W szerokim paśmie liczy się najsłabsze miejsce, nie środek.
        return max(1.2, max(x.swr for x in punkty)) - self.WAGA_ZYSKU * min(x.zysk for x in punkty)

    def odstep_rurek(self, p, w):
        return p["fi_linii"] * cosh(w["Z0"] / 120)

    def przewody(self, p, w):
        ile = int(w["N"])
        # Wejście każdego dipola ma stałą, małą szczelinę: rzeczywisty odstęp rurek należy do linii, nie do dipola.
        return [ramiona(f"E{ile - n}", f"dipol {ile - n}", x, l, min(3.0, l / 15), p["drut"]) for n, (x, l) in enumerate(self.dipole(p, w))]

    def _napiecia_dipoli(self, uklad, f, p, w):
        """Napięcia na dipolach przy 1 A w pierwszym wejściu. Kolejne dipole są podłączone na krzyż."""
        x = [q for q, _ in self.dipole(p, w)]
        k, y0 = 2 * pi * f / rf.C, 1 / w["Z0"]
        y = uklad.admitancja(f) * np.outer([(-1) ** n for n in range(len(x))], [(-1) ** n for n in range(len(x))])
        for n, (a, b) in enumerate(zip(x, x[1:])):
            kl = k * (a - b)
            y[n, n] += -1j * y0 / tan(kl)
            y[n + 1, n + 1] += -1j * y0 / tan(kl)
            y[n, n + 1] += 1j * y0 / sin(kl)
            y[n + 1, n] += 1j * y0 / sin(kl)
        y[-1, -1] += -1j * y0 / tan(k * w["stub"])
        prad = np.zeros(len(x), complex)
        prad[0] = 1
        u = np.linalg.solve(y, prad)
        return complex(u[0]), u * [(-1) ** n for n in range(len(x))]

    def uklad(self, p, w, reflektor=None, gestosc=rf.GESTOSC, walce=()):
        # Strojenie zmienia tylko linię, a dipole zostają te same, więc ich macierze można zachować.
        klucz = tuple(p[k] for k in ("f", "tau", "sigma", "drut")) + (w["L1"], w["N"], gestosc)
        if getattr(self, "_klucz", None) != klucz:
            self._klucz, self._gotowy = klucz, super().uklad(p, w, reflektor, gestosc)
        self._gotowy.opis_linii = p, w
        return self._gotowy

    def punkt(self, uklad, f, p, d):
        z, napiecia = self._napiecia_dipoli(uklad, f, *uklad.opis_linii)
        if z.real <= 0:
            return rf.Punkt(f, z, z, nan, nan)
        prady = uklad.prady(f, napiecia)
        przod, tyl = (uklad.zysk(f, prady, z.real / 2, (zn, 0, 0)) for zn in (1, -1))
        return rf.Punkt(f, z, z, przod, tyl)

    def _charakterystyka(self, uklad, p):
        f = p["f"]
        z, napiecia = self._napiecia_dipoli(uklad, f, *uklad.opis_linii)
        prady = uklad.prady(f, napiecia)
        katy = tuple(range(0, 361, 5))
        return katy, tuple(uklad.zysk(f, prady, z.real / 2, self.kierunek(k)) for k in katy)
