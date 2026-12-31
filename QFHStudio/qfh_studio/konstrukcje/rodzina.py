"""Wspólna droga każdej konstrukcji: teoria → wymiary → symulacja → strojenie → wynik."""
from qfh_studio.jezyk import T

from dataclasses import replace
from math import cos, nan, pi, sin

from . import nosnik, rf
from .podstawy import Wzor, fala

ZAPAS_SKANU = 0.05      # tyle pasma pokazujemy na wykresie z każdej strony
KROK_SKANU = 0.01       # względny krok częstotliwości; gęstszy nic nie dodaje, rzadszy przeskakuje wąskie rezonanse LPDA


class Rodzina:
    """Klasa bazowa. Konstrukcja podaje wzory i przewody, a reszta jest dla wszystkich ta sama."""
    KLUCZ = NAZWA = OPIS = ""
    ZAKRES = (30.0, 3000.0)     # MHz, w którym model i mechanika mają sens
    PASMO = 0.05                # największa rozsądna szerokość względna
    DOPASOWANIA = ("wprost",)
    TOROIDY = ()                # symetryzatory na rdzeniu dla wersji z drutu na linkach
    STROJONE = {}               # wymiar: (krok, najmniejsza, największa krotność wartości z teorii)
    WAGA_ZYSKU, WAGA_TYLU = 0.12, 0.0
    WAGA_TEORII = 1.0           # kara za kwadrat odejścia od wymiarów z literatury
    SIATKI = (22, 44)           # odcinków na falę: szukanie zgrubne i poprawka na gęstszej siatce
    ZALOZENIA = ""              # czego teoria i model nie obejmują
    MIEJSCA = ("wibrator", "koniec")    # gdzie można zamontować gniazdo; pierwsze jest domyślne
    SREDNICA = 0.006            # zalecana średnica przewodnika w długościach fali
    NOSNIK = "profil"           # domyślny nośnik albo "", gdy konstrukcja go nie ma
    UKLAD_NOSNIKA = "pod"       # klucz z `nosnik.UKLADY`: pod elementami, w osi pętli albo przy ósemkach
    ROZPORKI = False
    NIESKALOWANE = ()           # wymiary, które są stosunkami, a nie długościami

    # --- To opisuje konkretna konstrukcja ---

    def pola(self):
        return ()

    def wzory(self, p):
        """Wymiary z literatury: [Wzor]; te z polem `wymiar` stają się punktem startowym strojenia."""
        raise NotImplementedError

    def przewody(self, p, w):
        raise NotImplementedError

    def reflektor(self, p, w):
        """Boki blachy (y, z) w mm albo None."""
        return None

    def wisi(self, p, w):
        """Czy antena wisi na linkach, czyli nie ma nośnika."""
        return False

    def wykonanie(self, p, w):
        """Wymiary do warsztatu, po poprawce z pomiaru."""
        return {k: x if k in self.NIESKALOWANE else x * p.get("skala", 1.0) for k, x in w.items()}

    # --- To jest wspólne ---

    def start(self, p):
        return {x.wymiar: x.wartosc for x in self.wzory(p) if x.wymiar}

    def dostroj(self, p, postep=lambda u: None):
        """(wymiary, dopasowanie). Bez zgody na dobór zostają wymiary z teorii."""
        w = self.start(p)
        kandydaci = self._dopasowania(p)
        if not p.get("dobierz", True):
            return w, min(kandydaci, key=lambda d: self._ocena(p, w, d))
        proby = [self._dostroj_do(p, w, d, lambda u, n=n: postep((n + u) / len(kandydaci))) for n, d in enumerate(kandydaci)]
        najlepsza = min(proby, key=lambda x: x[2])
        return najlepsza[:2]

    def _dopasowania(self, p):
        wybor = p.get("dopasowanie", "auto")
        dostepne = self.dostepne_dopasowania(p)
        klucze = dostepne if wybor not in self.DOPASOWANIA + self.TOROIDY else (wybor,)
        return [rf.DOPASOWANIA[k] for k in klucze]

    def dostepne_dopasowania(self, p):
        """Antena z drutu na linkach ma puszkę z rdzeniem, a mniejsza kabel dopasowujący."""
        return self.TOROIDY if self.TOROIDY and self.wisi(p, self.start(p)) else self.DOPASOWANIA

    def strojone(self, p):
        return self.STROJONE

    def _dostroj_do(self, p, teoria, d, postep):
        zakresy = self.strojone(p)
        nazwy, policzone = tuple(zakresy), 0

        def koszt(krotnosci, gestosc, skonczony=False):
            nonlocal policzone
            policzone += 1
            postep(1 - 0.985 ** policzone)
            if any(not zakresy[n][1] <= k <= zakresy[n][2] for n, k in zip(nazwy, krotnosci)):
                return rf.ODRZUCONE
            kara = self.WAGA_TEORII * sum((k - 1) ** 2 for k in krotnosci)
            w = _pomnoz(teoria, nazwy, krotnosci)
            return kara + (self._ocena(p, w, d, gestosc, True) if skonczony else self._ocena(p, w, d, gestosc))

        zgrubna, gesta = self.SIATKI
        kroki = [zakresy[n][0] for n in nazwy]
        krotnosci, _ = rf.szukaj(lambda k: koszt(k, zgrubna), self.poczatek(p, nazwy), kroki)
        # Rzadka siatka przesuwa rezonans grubych prętów o kilka omów, więc ostatni krok robi gęsta.
        krotnosci, wartosc = rf.szukaj(lambda k: koszt(k, gesta), krotnosci, [k / 8 for k in kroki], 1)
        if p.get("dokladny_reflektor") and self.reflektor(p, teoria):
            krotnosci, wartosc = rf.szukaj(lambda k: koszt(k, gesta, True), krotnosci, [k / 8 for k in kroki], 1)
        return _pomnoz(teoria, nazwy, krotnosci), d, wartosc

    def poczatek(self, p, nazwy):
        return [1.0] * len(nazwy)

    def _ocena(self, p, w, d, gestosc=rf.GESTOSC, skonczony=False):
        """Mniej znaczy lepiej: najgorszy SWR pasma minus premia za zysk i tłumienie tyłu."""
        blacha = self.reflektor(p, w)
        uklad = self.uklad(p, w, blacha if skonczony else rf.NIESKONCZONY if blacha else None, gestosc, self.walce(p, w, d))
        punkty = [self.punkt(uklad, f, p, d) for f in self.czestotliwosci_strojenia(p)]
        if any(x.z.real <= 0 for x in punkty):
            return rf.ODRZUCONE
        srodek = punkty[len(punkty) // 2]
        tyl = min(srodek.przod_tyl, 20.0) if srodek.tyl == srodek.tyl else 0.0
        # Poniżej 1,1 dalsze poprawianie SWR nic nie daje, a kosztuje zysk.
        return max(1.1, max(x.swr for x in punkty)) - self.WAGA_ZYSKU * srodek.zysk - self.WAGA_TYLU * tyl

    def czestotliwosci_strojenia(self, p):
        """Zwykle całe pasmo. Gdy odbiornik ma słuchać szerzej, niż antena umie, stroimy ją dobrze pośrodku zamiast źle wszędzie."""
        pol = min((p["gora"] - p["dol"]) / 2, self.PASMO * p["f"])
        waskie = {**p, "dol": p["f"] - pol, "gora": p["f"] + pol}
        return rf.czestotliwosci(waskie["dol"], waskie["gora"], self.ile_probek(waskie))

    def ile_probek(self, p):
        """Nieparzysta liczba częstotliwości strojenia, żeby środek pasma zawsze był wśród nich."""
        return 3 + 2 * round((p["gora"] - p["dol"]) / p["f"] / 0.12)

    def walce(self, p, w, d):
        """Metalowy nośnik w położeniu, w którym potem stanie w modelu."""
        return nosnik.walce(nosnik.Plan(self, p, w, d))

    def uklad(self, p, w, reflektor=None, gestosc=rf.GESTOSC, walce=(), gestosc_kraty=10):
        return rf.Uklad(self.przewody_przy_nosniku(p, w, walce), p["f"], reflektor, gestosc, walce, gestosc_kraty)

    def przewody_przy_nosniku(self, p, w, walce):
        return self.przewody(p, w)

    KIERUNEK = (1.0, 0.0, 0.0)

    def punkt(self, uklad, f, p, d):
        prady = uklad.prady(f)
        z = complex(1 / prady[uklad.model.wejscia[0]])
        if z.real <= 0:
            return rf.Punkt(f, z, z, nan, nan)
        moc = prady[uklad.model.wejscia[0]].real / 2
        przod = uklad.zysk(f, prady, moc, self.KIERUNEK)
        tyl = nan if uklad.model.masa else uklad.zysk(f, prady, moc, tuple(-x for x in self.KIERUNEK))
        return rf.Punkt(f, z, rf.za_linia(z, d, f, p["f"]), przod, tyl)

    def oblicz(self, p, w, d, postep=lambda u: None):
        """Pełny wynik: szerszy skan, charakterystyka i kontrola gęstszą siatką, z prawdziwym rozmiarem reflektora."""
        blacha, walce = self.reflektor(p, w), self.walce(p, w, d)
        gestosc = self.SIATKI[1]
        uklad = self.uklad(p, w, blacha, gestosc, walce)
        zapas = ZAPAS_SKANU * p["f"]
        ile = max(13, round((p["gora"] - p["dol"] + 2 * zapas) / p["f"] / KROK_SKANU))
        siatka = sorted({*rf.czestotliwosci(p["dol"] - zapas, p["gora"] + zapas, ile), *rf.czestotliwosci(p["dol"], p["gora"], 5)})
        skan = []
        for n, f in enumerate(siatka):
            postep(n / len(siatka))
            skan.append(self.punkt(uklad, f, p, d))
        # Sprawdzenie tej samej geometrii: dla blachy również gęstsza krata
        # (14 zamiast 10 oczek na λ), a nie zastępcza płaszczyzna nieskończona.
        if blacha:
            gesty = self.uklad(p, w, blacha, 2 * gestosc, walce, gestosc_kraty=14)
        else:
            gesty = self.uklad(p, w, None, 2 * gestosc, walce)
        zmiana = abs(_odbicie(self.punkt(gesty, p["f"], p, d)) - _odbicie(self.punkt(uklad, p["f"], p, d)))
        pasmo = tuple(x for x in skan if p["dol"] - 1e-6 <= x.f <= p["gora"] + 1e-6)
        bez = self.punkt(self.uklad(p, w, blacha, gestosc), p["f"], p, d) if walce else None
        return rf.Wynik(tuple(skan), pasmo, d, p["f"], self._charakterystyka(uklad, p), float(zmiana), bez)

    def _charakterystyka(self, uklad, p):
        f = p["f"]
        napiecia = self.pobudzenie(uklad, f, p)
        prady = uklad.prady(f, napiecia)
        moc = sum((prady[i] * complex(u).conjugate()).real / 2 for i, u in zip(uklad.model.wejscia, napiecia))
        katy = tuple(range(0, 361, 5))
        return katy, tuple(uklad.zysk(f, prady, moc, self.kierunek(k)) for k in katy)

    def pobudzenie(self, uklad, f, p):
        return self.napiecia(p)

    def napiecia(self, p):
        return (1.0,)

    @staticmethod
    def kierunek(stopnie):
        """Kierunek w płaszczyźnie poziomej; 0° to przód anteny."""
        kat = stopnie * pi / 180
        return cos(kat), sin(kat), 0.0


def _pomnoz(w, nazwy, krotnosci):
    return {**w, **{n: w[n] * k for n, k in zip(nazwy, krotnosci)}}


def _odbicie(x):
    return (x.z_gniazda - rf.KABEL) / (x.z_gniazda + rf.KABEL)


def linia_cwiercfalowa(p, d, r):
    """Wzory transformatora ćwierćfalowego dla policzonej rezystancji."""
    if not d.zt:
        return []
    zrodlo = "dk7zb" if d.kable == 2 else "linia"
    return [Wzor("Zt", T("potrzebna impedancja linii λ/4"), "Zt = √(Z0 · R)", f"√(50 · {r:.1f})", (rf.KABEL * r) ** 0.5, "Ω", zrodlo),
            Wzor("lt", T("długość ekranowanej części linii"), "lt = VF · λ / 4", f"{p['vf']:g} · {fala(p['f']):.1f} / 4",
                 p["vf"] * fala(p["f"]) / 4, "mm", "linia")]


def z_wymiarami(p, dol, gora):
    """Parametry z częstotliwością środkową zgodną z pasmem."""
    return {**p, "dol": dol, "gora": gora, "f": (dol + gora) / 2}


__all__ = ["Rodzina", "linia_cwiercfalowa", "z_wymiarami", "replace"]
