"""Wykaz drutów do wykonania: odcinki, gięcia, długości, końce i punkty połączeń. Bez zależności od FreeCAD-a.

Długości liczone są po osi drutu. Oznaczenia są te same w wykazie, na rysunkach i w schemacie połączeń.
"""

from dataclasses import dataclass
from math import atan, atan2, degrees, hypot, pi

import numpy as np

from . import krzywe, obliczenia as obl, symulacja, wifi
from .konstrukcje.zlacza import LINIE_75, domyslna_linia
from .symulacja import zagniezdzone

ZAPAS = 5.0             # mm na każdy koniec do lutowania
TOLERANCJA = 0.003      # część długości; tyle przesuwa rezonans o 0,3%
PROSTY, LUK, HELISA, SPIRALA = "prosty", "łuk", "helisa", "spirala"


@dataclass(frozen=True)
class Odcinek:
    rodzaj: str
    dlugosc: float
    opis: str = ""


@dataclass(frozen=True)
class Drut:
    znak: str               # np. A1; ten sam na rysunkach
    nazwa: str
    pasmo: str
    odcinki: tuple
    poczatek: str           # dokąd idzie górny albo wewnętrzny koniec
    koniec: str
    zapasy: tuple = (ZAPAS, ZAPAS)      # koniec otwarty nie dostaje zapasu
    srednica: float = 1.784

    @property
    def dlugosc(self):
        """Geometryczna, po osi."""
        return sum(o.dlugosc for o in self.odcinki)

    @property
    def ciecie(self):
        return self.dlugosc + sum(self.zapasy)

    @property
    def giecia(self):
        """[(położenie od początku cięcia, kąt, promień)] środków łuków; tu zaznacz drut przed gięciem."""
        polozenie, lista = self.zapasy[0], []
        for o in self.odcinki:
            if o.rodzaj == LUK:
                lista.append((polozenie + o.dlugosc / 2, o.opis))
            polozenie += o.dlugosc
        return lista


def _opis_pasma(b):
    return " i ".join(f"{od:.0f}-{do:.0f}" for od, do in b.okna) + " MHz"


def wykaz(p, zapas=ZAPAS):
    """Wszystkie druty anteny GNSS w skali wykonania."""
    lista = []
    for i, b in enumerate(p.pasma):
        koncowka = "" if len(p.pasma) == 1 else "ab"[i]
        if p.topologia == obl.KLASYCZNA:
            lista += _klasyczna(p, b, koncowka, zapas)
        elif p.keen:
            lista += _keena(p, b, zapas)
        else:
            lista += _krzywej(p, b, zapas)
    return lista


def _klasyczna(p, b, koncowka, zapas):
    """Cztery połówki pętli. A to duża pętla, B mała; 1 idzie do żyły, 2 do ekranu."""
    petle, g = obl.petle_w_powietrzu(p, b).razy(b.skala), p.promien_giecia
    prosto = petle.promien - g
    luk = Odcinek(LUK, pi / 2 * g, f"90°, promień {g:g} mm")
    druty = []
    for litera, nazwa, h in (("A", "duża pętla", petle.duza), ("B", "mała pętla", petle.mala)):
        spirala = hypot(h, petle.droga_w_poziomie) - 2 * g
        pochylenie = degrees(atan(h / petle.droga_w_poziomie))
        helisa = Odcinek(HELISA, spirala, f"Ø {2 * petle.promien:.1f} mm w osi, obrót {360 * p.skret:.0f}°, pochylenie {pochylenie:.0f}°")
        odcinki = (Odcinek(PROSTY, prosto, "górne ramię, do osi"), luk, helisa, luk, Odcinek(PROSTY, prosto, "dolne ramię, do osi"))
        for n, wezel in ((1, "P1, żyła"), (2, "P2, ekran")):
            druty.append(Drut(f"{litera}{n}{koncowka}", nazwa, _opis_pasma(b), odcinki, wezel,
                              f"na dole w osi z {litera}{3 - n}{koncowka}", (zapas, zapas), p.drut))
    return druty


def _keena(p, b, zapas):
    petle, g = obl.petle_w_powietrzu(p, b).razy(b.skala), p.promien_giecia
    odcinki = (Odcinek(PROSTY, petle.promien - g, "górne ramię, do osi"), Odcinek(LUK, pi / 2 * g, f"90°, promień {g:g} mm"),
               Odcinek(HELISA, hypot(petle.duza, petle.droga_w_poziomie) - g, f"Ø {2 * petle.promien:.1f} mm w osi, obrót {360 * p.skret:.0f}°"))
    return [Drut(f"R{n + 1}", "ramię", _opis_pasma(b), odcinki, f"wejście {90 * n}°", "otwarty, odizolowany", (zapas, 0.0), p.drut)
            for n in range(4)]


def _krzywej(p, b, zapas):
    if p.topologia == obl.HELISA:
        h = krzywe.helisa(p).razy(b.skala)
        odcinki = (Odcinek(PROSTY, h.trzpien, "od reflektora do pierwszego zwoju"),
                   Odcinek(HELISA, h.dlugosc - h.trzpien, f"Ø {2 * h.r_dol:.1f} mm w osi, skok {h.skok:.1f} mm, zwojów {h.zwoje:g}"
                           + (f", góra Ø {2 * h.r_gora:.1f} mm" if h.r_gora != h.r_dol else "")))
        krok = 360 // h.ramiona
        return [Drut(f"R{n + 1}", "ramię helisy", _opis_pasma(b), odcinki, f"wejście {krok * n}°" if h.ramiona > 1 else "P1, żyła",
                     "otwarty", (zapas, 0.0), p.drut) for n in range(h.ramiona)]
    s = krzywe.spirala(p).razy(b.skala)
    odcinki = (Odcinek(SPIRALA, s.dlugosc, f"od Ø {2 * s.r_wewn:.1f} do Ø {2 * s.r_zewn:.1f} mm, zwojów {s.zwoje:g}"),)
    return [Drut(f"R{n + 1}", "ramię spirali", _opis_pasma(b), odcinki, f"wejście {360 // s.ramiona * n}°", "otwarty", (zapas, 0.0), p.drut)
            for n in range(s.ramiona)]


def wykaz_wifi(a, zapas=ZAPAS):
    pasmo = f"{a.dol:.0f}-{a.gora:.0f} MHz"
    if a.topologia == wifi.BIQUAD:
        bok = a.mm(a.bok)
        # Osiem boków z jednego drutu: siedem zagięć, a oba końce spotykają się przy osi.
        odcinki, giecie = [], Odcinek(LUK, 0.0, "90°, ostro")
        for n in range(8):
            odcinki += [Odcinek(PROSTY, bok, f"bok {n + 1}")] + ([giecie] if n < 7 else [])
        return [Drut("A", "pętla biquadu", pasmo, tuple(odcinki), "P1 lub P2 przy osi", "P1 lub P2 przy osi", (zapas, zapas), a.drut)]
    punkty = [np.array(q) * a.skala for q in wifi.os_promiennika(a)]
    odcinki = []
    for n, (q, r) in enumerate(zip(punkty, punkty[1:])):
        odcinki += ([Odcinek(LUK, 0.0, "90°, ostro")] if n else []) + [Odcinek(PROSTY, float(np.linalg.norm(r - q)))]
    lista = [Drut("A", "promiennik", pasmo, tuple(odcinki), "P1, żyła", "otwarty", (zapas, 0.0), a.drut)]
    for znak, nazwa, sztuk, dlugosc in wifi.druty(a)[1:]:
        if znak == "T":
            lista.append(Drut("T", nazwa, pasmo, (Odcinek(PROSTY, dlugosc, "rurka"),), "P2, ekran, na całym obwodzie", "otwarty",
                              (0.0, 0.0), a.tuleja))
            continue
        lista += [Drut(f"C{n + 1}", nazwa, pasmo, (Odcinek(PROSTY, dlugosc, f"{a.kat_przeciwwag:g}° w dół"),), "P2, otwór kołnierza",
                       "otwarty", (zapas, 0.0), a.drut) for n in range(sztuk)]
    return lista


# --- Krzywe do rysunków i kontroli ---------------------------------------

def krzywe_osi(p, i, gestosc=4):
    """[(znak, punkty Nx3)] osi drutów anteny `i` w skali wykonania, z prawdziwą skrętnością."""
    b, koncowka = p.pasma[i], "" if len(p.pasma) == 1 else "ab"[i]
    if p.qfh:
        petle, g = obl.petle_w_powietrzu(p, b).razy(b.skala), p.promien_giecia
        os = np.array([0, 0, petle.duza])
        if p.keen:
            pary = [(f"R{n + 1}", petle.duza, n * pi / 2) for n in range(4)]
        else:
            pary = [("A1" + koncowka, petle.duza, 0), ("A2" + koncowka, petle.duza, pi),
                    ("B1" + koncowka, petle.mala, -pi / 2), ("B2" + koncowka, petle.mala, pi / 2)]
        lista = [(znak, symulacja._polowa_petli(petle, h, petle.duza, kat, os, g, gestosc, p.keen)) for znak, h, kat in pary]
    elif p.topologia == obl.HELISA:
        h = krzywe.helisa(p).razy(b.skala)
        zwoje = [h.punkty(kat, 48 * max(1, round(h.zwoje))) for kat in h.katy]
        # Pierwszy odcinek idzie pionowo od reflektora do początku zwoju.
        lista = [(f"R{n + 1}", np.vstack([q[0] * [1, 1, 0], q])) for n, q in enumerate(zwoje)]
    else:
        s = krzywe.spirala(p).razy(b.skala)
        lista = [(f"R{n + 1}", s.punkty(kat, 3) + [0, 0, s.odstep]) for n, kat in enumerate(s.katy)]
    znak_x = 1 if p.prawoskretna else -1
    return [(znak, np.array(q, float) * [znak_x, 1, 1]) for znak, q in lista]


def krzywe_osi_wifi(a):
    if a.topologia == wifi.BIQUAD:
        return [("A", np.array(petla) * a.skala) for petla in wifi.os_biquadu(a)]
    lista = [("A", np.array(wifi.os_promiennika(a), float) * a.skala)]
    if a.topologia == wifi.DIPOL:
        return lista + [("T", np.array([[0, 0, 0], [0, 0, -a.mm(a.przeciwwaga)]], float))]
    dlugosc, kat = a.mm(a.przeciwwaga) - wifi.KOLNIERZ_SMA, np.radians(a.kat_przeciwwag)
    for n in range(a.przeciwwagi):
        az = 2 * pi * n / a.przeciwwagi + pi / 4
        w = np.array([np.cos(az), np.sin(az), 0])
        start = w * wifi.KOLNIERZ_SMA
        lista.append((f"C{n + 1}", np.array([start, start + dlugosc * (np.cos(kat) * w - np.sin(kat) * np.array([0, 0, 1]))])))
    return lista


def dlugosc_z_krzywej(p, i, znak, ile=4000):
    """Kontrola wzoru: długość gęsto spróbkowanej osi z prawdziwymi łukami. Klasyczna QFH i antena Keena."""
    b, g = p.pasma[i], p.promien_giecia
    petle = obl.petle_w_powietrzu(p, b).razy(b.skala)
    h = petle.mala if znak.startswith("B") else petle.duza
    spirala = hypot(h, petle.droga_w_poziomie)
    kat = atan2(h, petle.droga_w_poziomie)
    u = np.linspace(g / spirala, 1 - (0 if p.keen else g / spirala), ile)
    fi = 2 * pi * petle.skret * u
    helisa = np.c_[petle.promien * np.cos(fi), petle.promien * np.sin(fi), -h * u]
    # Łuk leży w płaszczyźnie ramienia i stycznej do helisy; są prostopadłe, więc zagięcie ma dokładnie 90°.
    t = np.linspace(0, pi / 2, ile)
    styczna = np.array([0, np.cos(kat), -np.sin(kat)])
    luk = np.outer(petle.promien - g + g * np.sin(t), [1, 0, 0]) + np.outer(g * (1 - np.cos(t)), styczna)
    def dlugosc(q):
        return float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum())
    ile_lukow = 1 if p.keen else 2
    return ile_lukow * (petle.promien - g + dlugosc(luk)) + dlugosc(helisa)


# Antena o tym oporze widziana przez ćwierć fali kabla 75 Ω wygląda jak 50 Ω: R = 75² / 50.
OPOR_ZA_LINIA_75 = 112.5


def dlugosc_linii_75(p):
    """Długość ekranu ćwierćfalowego odcinka kabla 75 Ω na środek pasma."""
    kabel = LINIE_75[domyslna_linia(p.pasma[0].f)]
    return kabel.vf * obl.dlugosc_fali(p.pasma[0].f) / 4


def polozenie_wejsc(p):
    """Czy schemat połączeń jest kompletny? Zwraca (gotowy, czego brakuje)."""
    if p.topologia == obl.KLASYCZNA:
        if zagniezdzone(p):
            return True, "Każda antena ma własny kabel. Dwa wyjścia łączy dopiero diplekser L1/L5, którego dodatek nie projektuje."
        return True, ""
    if p.keen:
        return False, "Potrzebne są dwa symetryzatory i sprzęgacz 90°. Dodatek ich nie projektuje, więc układ zasilania trzeba dobrać osobno."
    if p.topologia == obl.HELISA and p.krzywa.ramiona == 1:
        if abs(p.opor - OPOR_ZA_LINIA_75) < 1:
            return True, f"Dopasowanie: linia λ/4 z kabla 75 Ω, {dlugosc_linii_75(p):.1f} mm ekranu, zwinięta w puszce pod reflektorem."
        return False, f"Potrzebny jest transformator z {p.opor:.0f} na 50 Ω. Ustaw impedancję odniesienia {OPOR_ZA_LINIA_75:g} Ω, a wystarczy odcinek kabla 75 Ω."
    return False, "Potrzebny jest układ fazujący i symetryzator szerokopasmowy. Dodatek ich nie projektuje."


def masa_miedzi(lista):
    """Suma: (długość cięcia w m, masa w g) drutów miedzianych."""
    metry = sum(d.ciecie for d in lista if d.znak != "T") / 1000
    gramy = sum(d.ciecie * pi * d.srednica ** 2 / 4 for d in lista if d.znak != "T") * 8.96e-3
    return metry, gramy
