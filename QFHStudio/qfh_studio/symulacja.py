"""Metoda momentów dla cienkich drutów w powietrzu - tylko numpy.

Prąd opisują funkcje trójkątne, a jądro jest zredukowane, więc wynik jest wiarygodny
dla drutów cieńszych niż ok. 0,02 długości fali. Przewodniki są idealne. Masa, jeśli jest,
jest nieskończoną idealną płaszczyzną z = 0. Plastiku, kabli i symetryzatorów model nie widzi.

Konwencja: czas exp(+jωt), polaryzacja według IEEE, patrząc w kierunku propagacji. Siatka
zawsze opisuje wersję RHCP w kierunku +z; antena LHCP to jej lustrzane odbicie.
"""

from dataclasses import dataclass
from math import cos, inf, log10, nan, pi, radians, sin

import numpy as np

from . import krzywe, obliczenia as obl

IMPEDANCJA_PROZNI = 376.730
ODCINKI_SPIRALI = 10
ODCINKI_RAMIENIA = 3


@dataclass(frozen=True)
class Wynik:
    """Jedna częstotliwość. Niczego nie przycina: przypadki osobliwe mają `status`."""
    impedancja: complex
    zysk_zgodny: float      # dBic w zenicie, polaryzacja zgodna z projektem, względem mocy wejściowej
    zysk_przeciwny: float   # dBic w zenicie, polaryzacja przeciwna
    sprzezenie: float       # część mocy oddana drugiej antenie
    faza: float = 0.0       # stopnie: prąd dużej pętli względem małej albo między wejściami
    opor: float = 50.0      # impedancja odniesienia
    niedopasowanie: float = 0.0     # dB, moc przyjęta względem dostępnej z generatora

    @property
    def status(self):
        """„ok" albo powód, dla którego liczb nie wolno używać."""
        if not np.isfinite(self.impedancja):
            return "osobliwy"
        return "ok" if self.impedancja.real > 0 else "niepasywny"

    @property
    def odbicie(self):
        return abs((self.impedancja - self.opor) / (self.impedancja + self.opor))

    @property
    def s11_db(self):
        return 20 * log10(self.odbicie) if self.odbicie > 0 else -inf

    @property
    def swr(self):
        return (1 + self.odbicie) / (1 - self.odbicie) if self.odbicie < 1 else inf

    @property
    def zysk_realizowany(self):
        """dBic w zenicie z uwzględnieniem niedopasowania, ale bez strat materiału i kabla."""
        return self.zysk_zgodny + self.niedopasowanie

    @property
    def osiowosc(self):
        """Fizyczny współczynnik osiowy w dB, niezależny od skrętności. Polaryzacja liniowa to inf."""
        return osiowosc(self.zysk_zgodny, self.zysk_przeciwny)

    @property
    def dobra_skretnosc(self):
        return self.zysk_zgodny > self.zysk_przeciwny


def osiowosc(zgodny, przeciwny):
    """AR w dB z dwóch składowych kołowych podanych w dB."""
    q = 10 ** (-abs(zgodny - przeciwny) / 20)
    return 20 * log10((1 + q) / (1 - q)) if q < 1 else inf


# --- Siatka drutów -------------------------------------------------------

def _podziel(a, b, n):
    t = np.linspace(0, 1, n + 1)[:, None]
    return a + (b - a) * t


def _polowa_petli(petle, wysokosc, z_gory, kat, wezel, giecie, gestosc=1, otwarta=False):
    """Łamana od zasilania do osi na dole. Łuki gięcia są ścięte, jak w prawdziwym drucie."""
    r = petle.promien
    spirala = np.hypot(wysokosc, petle.droga_w_poziomie)
    koniec = 1 if otwarta else 1 - giecie / spirala
    u = np.linspace(giecie / spirala, koniec, gestosc * ODCINKI_SPIRALI + 1)
    skret = 2 * pi * petle.skret
    a = kat + skret * u
    srodek = np.c_[r * np.cos(a), r * np.sin(a), z_gory - wysokosc * u]
    def przy_gieciu(k, z):
        return np.array([(r - giecie) * cos(k), (r - giecie) * sin(k), z])
    gora = _podziel(wezel, przy_gieciu(kat, z_gory), gestosc * ODCINKI_RAMIENIA)
    if otwarta:
        return np.vstack([gora, srodek])
    dol = _podziel(przy_gieciu(kat + skret, z_gory - wysokosc),
                   np.array([0, 0, z_gory - wysokosc]), gestosc * ODCINKI_RAMIENIA)
    return np.vstack([gora, srodek, dol])


def siatka_anteny(petle, z_gory, obrot, giecie, gestosc=1):
    """Odcinki (początek, koniec); pierwszy to szczelina zasilania. Układ RHCP."""
    # Żyła łączy dużą pętlę z małą leżącą 90° dalej zgodnie z zegarem.
    kierunek = np.array([cos(obrot - pi / 4), sin(obrot - pi / 4), 0])
    przesuniecie = 0.012 * (petle.duza + petle.mala) * kierunek / 0.68
    os = np.array([0, 0, z_gory])
    zyla, ekran = os + przesuniecie, os - przesuniecie
    odcinki = [(zyla, ekran)]
    for wysokosc, kat in ((petle.duza, obrot), (petle.mala, obrot - pi / 2)):
        for obieg, wezel in ((0, zyla), (pi, ekran)):
            punkty = _polowa_petli(petle, wysokosc, z_gory, kat + obieg, wezel, giecie, gestosc)
            odcinki += list(zip(punkty[:-1], punkty[1:]))
    return odcinki


def siatka_keena(petle, giecie, gestosc=1):
    """Dwie pary przeciwległych ramion, każda z własną szczeliną. Dolne końce są otwarte."""
    anteny = []
    for para in (0, 1):
        # Pary krzyżują się w osi, więc w modelu dzieli je mały odstęp w pionie.
        z_gory = petle.duza * (1 - 0.02 * para)
        kat = para * pi / 2
        przesuniecie = 0.03 * petle.duza * np.array([cos(kat), sin(kat), 0])
        os = np.array([0, 0, z_gory])
        odcinki = [(os + przesuniecie, os - przesuniecie)]
        for obieg, wezel in ((0, os + przesuniecie), (pi, os - przesuniecie)):
            # Ramiona 0,75 λ są ostrzejszym rezonatorem niż pętle, więc wymagają gęstszej siatki.
            punkty = _polowa_petli(petle, petle.duza, z_gory, kat + obieg, wezel, giecie, 2 * gestosc, True)
            odcinki += list(zip(punkty[:-1], punkty[1:]))
        anteny.append(odcinki)
    return anteny


def _lamana(punkty):
    return list(zip(punkty[:-1], punkty[1:]))


def siatka_helisy(h, gestosc=1):
    """Każde ramię: pionowa szczelina od masy, krótki trzpień i zwoje. Koniec otwarty."""
    anteny = []
    for kat in h.katy:
        zwoje = h.punkty(kat, max(8, round(gestosc * krzywe.ODCINKI_NA_ZWOJ * h.zwoje)))
        stopa = np.array([zwoje[0][0], zwoje[0][1], 0.0])
        # Szczelina ma stałą długość; gdyby malała z siatką, impedancja nigdy by się nie ustaliła.
        szczelina = (stopa + zwoje[0]) / 2
        anteny.append(_lamana(np.vstack([[stopa], _podziel(szczelina, zwoje[0], gestosc), zwoje[1:]])))
    return anteny


def siatka_spirali(s, gestosc=1):
    """Pary przeciwległych ramion, każda para z jedną szczeliną w środku. Końce otwarte."""
    anteny = []
    for n in range(s.ramiona // 2):
        # Pary krzyżują się w środku, więc w modelu dzieli je mały odstęp w pionie.
        dol = np.array([0, 0, -n * max(3 * s.drut, 0.15 * s.r_wewn)])
        ramiona = [s.punkty(s.katy[n] + obieg, gestosc) + dol for obieg in (0, pi)]
        szczelina = 0.3 * ramiona[0][0] + 0.7 * dol, 0.3 * ramiona[1][0] + 0.7 * dol
        odcinki = [szczelina]
        for wezel, ramie in zip(szczelina, ramiona):
            odcinki += _lamana(np.vstack([_podziel(wezel, ramie[0], gestosc), ramie[1:]]))
        anteny.append(odcinki)
    return anteny


# --- Rozwiązanie ---------------------------------------------------------

LUSTRO = np.array([1.0, 1.0, -1.0])


class Model:
    """Macierze niezależne od częstotliwości. Pierwszy odcinek każdej anteny to szczelina wejścia."""

    def __init__(self, anteny, promien_drutu, masa=False):
        self.wejscia = np.cumsum([0] + [len(a) for a in anteny])[:-1]
        odcinki = np.array([o for a in anteny for o in a], float)
        # Jeden promień dla wszystkich drutów albo osobny dla każdego odcinka (np. drut i ekran kabla).
        self.masa, self.promien = masa, np.broadcast_to(np.asarray(promien_drutu, float), len(odcinki))
        self.a, self.b = odcinki[:, 0], odcinki[:, 1]
        self.wektor = self.b - self.a
        self.dl = np.linalg.norm(self.wektor, axis=1)
        self.t = self.wektor / self.dl[:, None]
        self._funkcje_bazowe()
        self._calki_odleglosci()

    def _funkcje_bazowe(self):
        wezly = {}
        for i in range(len(self.dl)):
            for punkt, koniec in ((self.a[i], False), (self.b[i], True)):
                wezly.setdefault(tuple(np.round(punkt, 5)), []).append((i, koniec))
        prad, ladunek = [], []
        for punkt, zbieg in wezly.items():
            uziemiony = self.masa and abs(punkt[2]) < 1e-5
            # Przy masie prąd odcinka wpływa w płaszczyznę, a ciąg dalszy zapewnia odbicie.
            pary = [((z, 1),) for z in zbieg] if uziemiony else [((zbieg[0], 1), (w, -1)) for w in zbieg[1:]]
            for para in pary:
                p, q = np.zeros(len(self.dl)), np.zeros(len(self.dl))
                for (i, koniec), znak in para:
                    p[i] = 0.5 * znak * (1 if koniec else -1)
                    q[i] = znak / self.dl[i]
                prad.append(p)
                ladunek.append(q)
        self.prad, self.ladunek = np.array(prad).T, np.array(ladunek).T

    def _calki_odleglosci(self):
        x, w = np.polynomial.legendre.leggauss(4)
        self.x, self.wagi = (x + 1) / 2, w / 2
        self.obserwacje = (self.a[:, None] + self.wektor[:, None] * self.x[None, :, None]).reshape(-1, 3)
        self.wprost = self._przygotuj(self.a, self.wektor)
        # Prąd odbicia: poziomy przeciwny, pionowy zgodny; ładunek przeciwny.
        self.odbicie = self._przygotuj(self.a * LUSTRO, self.wektor * LUSTRO) if self.masa else None

    def _przygotuj(self, a, wektor):
        """(odległości, dokładna całka z 1/R) od punktów obserwacji do podanych źródeł."""
        zrodla = a[:, None] + wektor[:, None] * self.x[None, :, None]
        # Średnia kwadratów obu promieni zachowuje symetrię macierzy.
        a2 = (np.repeat(self.promien, 4)[:, None] ** 2 + self.promien[None] ** 2) / 2
        r = np.sqrt(((self.obserwacje[:, None, None] - zrodla[None]) ** 2).sum(-1) + a2[:, :, None])
        od_poczatku = self.obserwacje[:, None] - a[None]
        s = (od_poczatku * (wektor / self.dl[:, None])[None]).sum(-1)
        rho = np.sqrt(np.maximum((od_poczatku ** 2).sum(-1) - s ** 2, 0) + a2)
        return r, self._usrednij(np.arcsinh(s / rho) - np.arcsinh((s - self.dl[None]) / rho))

    def _usrednij(self, m):
        n = len(self.dl)
        return np.einsum("ijk,j->ik", m.reshape(n, 4, n), self.wagi) * self.dl[:, None]

    def _green(self, k, czesc):
        r, statyczna = czesc
        # Osobliwość 1/R jest scałkowana dokładnie; kwadratura liczy tylko gładką resztę.
        reszta = (np.exp(-1j * k * r) - 1) / r
        return (self._usrednij((reszta * self.wagi).sum(-1) * self.dl[None]) + statyczna) / (4 * pi)

    def _macierz(self, k):
        potencjal = self._green(k, self.wprost)
        wektorowy = potencjal * (self.t @ self.t.T)
        if self.masa:
            odbity = self._green(k, self.odbicie)
            potencjal = potencjal - odbity
            wektorowy = wektorowy - odbity * (self.t @ (self.t * LUSTRO).T)
        return 1j * IMPEDANCJA_PROZNI * (k * self.prad.T @ wektorowy @ self.prad
                                         - self.ladunek.T @ potencjal @ self.ladunek / k)

    def prady(self, f, napiecia, opor=50.0):
        """Prądy w odcinkach. `napiecia`: wartość dla każdego wejścia, None = obciążone oporem."""
        z = self._macierz(2 * pi / obl.dlugosc_fali(f))
        pobudzenie = np.zeros(z.shape[0], complex)
        for odcinek, napiecie in zip(self.wejscia, napiecia):
            if napiecie is None:
                z += opor * np.outer(self.prad[odcinek], self.prad[odcinek])
            else:
                pobudzenie += napiecie * self.prad[odcinek]
        return self.prad @ np.linalg.solve(z, pobudzenie)

    def rozproszenie(self, f, opor=50.0):
        """Macierz S wszystkich wejść względem jednego oporu."""
        z = self._macierz(2 * pi / obl.dlugosc_fali(f))
        wejscia = self.prad[self.wejscia]
        y = opor * wejscia @ np.linalg.solve(z, wejscia.T)
        jeden = np.eye(len(y))
        return np.linalg.solve((jeden + y).T, (jeden - y).T).T

    def policz(self, f, napiecia, opor=50.0):
        prady = self.prady(f, napiecia, opor)
        zasilane = [i for i, u in enumerate(napiecia) if u is not None]
        u = np.array([napiecia[i] for i in zasilane], complex)
        wejsciowe = prady[self.wejscia[zasilane]]
        moc = (u * wejsciowe.conj()).real.sum() / 2
        dostepna = (abs(u + opor * wejsciowe) ** 2).sum() / (8 * opor)
        obca = sum(abs(prady[self.wejscia[i]]) ** 2 * opor / 2 for i, v in enumerate(napiecia) if v is None)
        impedancja = complex((u / wejsciowe).mean())
        if moc <= 0:
            return Wynik(impedancja, nan, nan, nan, 0.0, opor, nan)
        zgodny, przeciwny = self.zyski(f, prady, moc, (90.0,))[:, 0]
        faza = float(np.degrees(np.angle(wejsciowe[0] / wejsciowe[-1])))
        return Wynik(impedancja, zgodny, przeciwny, obca / moc, faza, opor, 10 * log10(moc / dostepna))

    def zyski(self, f, prady, moc, elewacje, najgorszy_azymut=False):
        """(zgodny, przeciwny) w dBic dla każdej elewacji: średnia albo najgorsza wartość po azymucie."""
        k = 2 * pi / obl.dlugosc_fali(f)
        srodki = (self.a + self.b) / 2
        stala = 4 * pi * IMPEDANCJA_PROZNI * k ** 2 / (32 * pi ** 2) / 2 / moc
        azymuty = np.radians(np.arange(0, 360, 45))
        gestosc = np.zeros((2, len(elewacje), len(azymuty)))
        for i, elewacja in enumerate(np.radians(elewacje)):
            for j, az in enumerate(azymuty):
                promien = np.array([cos(elewacja) * cos(az), cos(elewacja) * sin(az), sin(elewacja)])
                w_dol = np.array([sin(elewacja) * cos(az), sin(elewacja) * sin(az), -cos(elewacja)])
                w_bok = np.array([-sin(az), cos(az), 0])
                pole = (prady * np.exp(1j * k * (srodki @ promien))) @ self.wektor
                if self.masa:
                    pole = pole - (prady * np.exp(1j * k * ((srodki * LUSTRO) @ promien))) @ (self.wektor * LUSTRO)
                e_dol, e_bok = pole @ w_dol, pole @ w_bok
                gestosc[:, i, j] = abs(e_dol + 1j * e_bok) ** 2, abs(e_dol - 1j * e_bok) ** 2
        if najgorszy_azymut:
            wybrane = np.array([gestosc[0].min(-1), gestosc[1].max(-1)])
        else:
            wybrane = gestosc.mean(-1)
        return 10 * np.log10(np.maximum(stala * wybrane, 1e-9))


# --- Antena jako całość --------------------------------------------------

class Antena:
    """Model jednego pasma: sam wybiera siatkę i sposób zasilania."""

    def __init__(self, p, i, gestosc=1):
        self.p, self.opor = p, p.opor
        self.model, self.napiecia = _zbuduj_model(p, i, gestosc)
        self.klasyczna = p.topologia == obl.KLASYCZNA
        self.port = i if len(self.napiecia) == 2 and self.klasyczna else 0
        self.gestosc = gestosc
        if p.keen:
            # Publikacja zakłada transformator dopasowany do oporu w rezonansie.
            self.opor = max(self.model.policz(p.pasma[0].f, self.napiecia).impedancja.real, 1.0)

    def policz(self, f):
        w = self.model.policz(f, self.napiecia, self.opor)
        if not self.klasyczna:
            return w
        # Kolejność z siatka_anteny(): szczelina, dwie połówki dużej pętli, dwie połówki małej.
        prady = self.model.prady(f, self.napiecia, self.opor)
        poczatek = self.model.wejscia[self.port] + 1
        polowa = self.gestosc * (2 * ODCINKI_RAMIENIA + ODCINKI_SPIRALI)
        stosunek = prady[poczatek] / prady[poczatek + 2 * polowa]
        return Wynik(w.impedancja, w.zysk_zgodny, w.zysk_przeciwny, w.sprzezenie,
                     float(np.degrees(np.angle(stosunek))), w.opor, w.niedopasowanie)

    def charakterystyka(self, f, elewacje, najgorszy_azymut=False):
        prady = self.model.prady(f, self.napiecia, self.opor)
        moc = sum((u * prady[w].conjugate()).real / 2 for u, w in zip(self.napiecia, self.model.wejscia) if u is not None)
        return self.model.zyski(f, prady, moc, elewacje, najgorszy_azymut)

    def rozproszenie(self, f):
        return self.model.rozproszenie(f, self.opor)


def _zbuduj_model(p, i, gestosc):
    """(model, napięcia na wejściach). Fazowanie jest idealne: równe napięcia co 360°/n."""
    promien = p.drut / 2
    if p.topologia == obl.HELISA:
        h = krzywe.helisa(p)
        return Model(siatka_helisy(h, gestosc), promien, masa=True), _fazy(h.ramiona)
    if p.topologia == obl.SPIRALA:
        s = krzywe.spirala(p)
        anteny = siatka_spirali(s, gestosc)
        if s.odstep:
            gora = np.array([0, 0, s.odstep])
            anteny = [[(a + gora, b + gora) for a, b in antena] for antena in anteny]
        # Dwie pary czterech ramion dostają fazy 0° i 90°; symetryzator dodaje 180° w parze.
        return Model(anteny, promien, masa=bool(s.odstep)), _fazy(4)[:len(anteny)]
    if p.keen:
        petle = obl.petle_w_powietrzu(p, p.pasma[0])
        return Model(siatka_keena(petle, p.promien_giecia, gestosc), promien), _fazy(4)[:2]
    if zagniezdzone(p):
        return _model_podwojnej(p, gestosc), [1.0 if n == i else None for n in (0, 1)]
    petle = obl.petle_w_powietrzu(p, p.pasma[i])
    return Model([siatka_anteny(petle, petle.duza, 0.0, p.promien_giecia, gestosc)], promien), [1.0]


def _fazy(ile):
    """Kolejne wejścia przeciwnie do zegara, każde opóźnione względem poprzedniego."""
    return [complex(cos(2 * pi * n / ile), -sin(2 * pi * n / ile)) for n in range(ile)]


def _model_podwojnej(p, gestosc):
    wew, zew = (obl.petle_w_powietrzu(p, b) for b in p.pasma)
    od, do = obl.zakres_obnizenia(wew, zew, p.drut)
    obnizenie = obl.przytnij(p.obnizenie * obl.dlugosc_fali(p.pasma[0].f), od, max(od, do))
    return Model([siatka_anteny(wew, zew.duza - obnizenie, radians(p.obrot), p.promien_giecia, gestosc),
                  siatka_anteny(zew, zew.duza, 0.0, p.promien_giecia, gestosc)], p.drut / 2)


def zagniezdzone(p):
    return len(p.pasma) == 2 and obl.uloz(p).miesci_sie
