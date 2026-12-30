"""Wykaz części i lista cięcia. Bez FreeCAD-a: korzysta z gotowego złożenia."""

from qfh_studio.jezyk import Tn
from dataclasses import dataclass
from math import acos, degrees, hypot

JEDEN_DRUT = ("biquad", "double", "biquad_yagi")


@dataclass(frozen=True)
class Element:
    """Kawałek metalu do ucięcia. `punkty` to kształt po zgięciu, w płaszczyźnie elementu."""
    znak: str
    nazwa: str
    sztuk: int
    srednica: float
    punkty: tuple
    zamkniety: bool = False
    os_3d: tuple = ()

    @property
    def odcinki(self):
        return [hypot(*(b - a for a, b in zip(p, q))) for p, q in zip(self.os_3d or self.punkty, (self.os_3d or self.punkty)[1:])]

    @property
    def dlugosc(self):
        return sum(self.odcinki)

    @property
    def giecia(self):
        """[(położenie od początku, kąt odgięcia)]; proste przejścia przez środek pręta pomijamy."""
        lista, s = [], 0.0
        punkty = self.os_3d or self.punkty
        for a, b, c, dl in zip(punkty, punkty[1:], punkty[2:], self.odcinki):
            s += dl
            u, w = [y - x for x, y in zip(a, b)], [y - x for x, y in zip(b, c)]
            iloczyn = sum(x * y for x, y in zip(u, w)) / (hypot(*u) * hypot(*w))
            kat = degrees(acos(max(-1.0, min(1.0, iloczyn))))
            if kat > 1:
                lista.append((s, kat))
        return lista


def elementy(q):
    """Lista cięcia. Jednakowe kawałki są zliczone."""
    if q.rodzina.KLUCZ == "gp":
        w, p = q.w, q.p
        return [Element("W", "promiennik, od izolatora gniazda", 1, q.d, ((0.0, 0.0), (0.0, w["l_W"] - p["szcz_gp"]))),
                Element("P", "przeciwwaga, od otworu kołnierza", 4, q.d, ((0.0, 0.0), (0.0, w["l_P"] - p["r_kolnierza"])))]
    if q.rodzina.KLUCZ == "lpda":
        return _lpda(q)
    lista = []
    for x in q.przewody:
        lista += _z_przewodu(q, x)
    return _zlicz(lista)


def _z_przewodu(q, x):
    if q.rodzina.KLUCZ in JEDEN_DRUT:
        # Drut obiega jedną pętlę od P1 do P2 i wraca drugą, więc druga łamana idzie od końca.
        pierwsza, druga = x.osie
        punkty = [*pierwsza, *list(reversed(druga))[1:]]
        return [Element(x.znak, x.nazwa, 1, x.srednica, _plasko(punkty), True, tuple(punkty))]
    if x.zamkniety:
        return [Element(x.znak, x.nazwa, 1, x.srednica, _plasko(_od_srodka(x.osie[0])), True)]
    if len(x.osie) == 1:
        return [Element(x.znak, x.nazwa, 1, x.srednica, _plasko(x.osie[0]), bool(x.port))]
    return [Element(x.znak, f"{x.nazwa}, połówka", len(x.osie), x.srednica, _plasko(x.osie[0]))]


def _od_srodka(os):
    """Zamkniętą pętlę zaczynamy i kończymy w środku dolnego boku, z dala od naroży."""
    otwarta = list(os[:-1])
    srodek = tuple((a + b) / 2 for a, b in zip(otwarta[-1], otwarta[0]))
    return [srodek, *otwarta, srodek]


def _plasko(punkty):
    """Rzut na płaszczyznę elementu: X znika, chyba że element leży w poziomie (Moxon)."""
    czynne = [k for k in range(3) if max(q[k] for q in punkty) - min(q[k] for q in punkty) > 4.5]
    if len(czynne) == 1:
        k = czynne[0]
        kolejne = sorted(q[k] for q in punkty)
        return ((0.0, kolejne[0]), (0.0, kolejne[-1]))
    osie = (1, 2) if set(czynne) != {0, 1} else (1, 0)
    return tuple((q[osie[0]], q[osie[1]]) for q in punkty)


def _lpda(q):
    dipole = q.rodzina.dipole(q.p, q.w)
    wejscie = q.p["fi_linii"] / 2 - 1.5
    lista = []
    for i, (_, l) in enumerate(dipole):
        lista.append(Element(f"E{len(dipole) - i}", "połówka, razem z częścią w rurce", 2, q.d, ((0.0, 0.0), (0.0, l / 2 - wejscie))))
    return lista[::-1]


def _zlicz(lista):
    wynik = {}
    for e in lista:
        klucz = e.znak.rstrip("v"), round(e.dlugosc, 2)
        stary = wynik.get(klucz)
        wynik[klucz] = Element(e.znak.rstrip("v"), e.nazwa.replace(" (pion)", ""), e.sztuk + (stary.sztuk if stary else 0), e.srednica, e.punkty, e.zamkniety, e.os_3d)
    return list(wynik.values())


KOLEJNOSC = ("metal", "druk", "nosnik", "blacha", "zlacze", "kabel", "sruba")


def w_jezyku(nazwa):
    """Nazwy części są w danych po polsku, bo po nich szukamy brył; tłumaczymy je dopiero do pokazania."""
    return " • ".join(Tn(czlon) for czlon in nazwa.split(" • "))


def pozycje(q):
    """[(numer, nazwa, sztuk, opis, rodzaj, numery części)] do tabeli i dymków rysunku."""
    grupy = {}
    for i, c in enumerate(q.czesci):
        grupy.setdefault((KOLEJNOSC.index(c.rodzaj), c.nazwa, c.opis), []).append(i)
    # Kolejność pojawiania się w złożeniu jest kolejnością montażu, więc w obrębie rodzaju jej nie zmieniamy.
    uporzadkowane = sorted(grupy.items(), key=lambda x: (x[0][0], x[1][0]))
    return [(n, w_jezyku(nazwa), len(numery), opis, KOLEJNOSC[rodzaj], numery) for n, ((rodzaj, nazwa, opis), numery) in enumerate(uporzadkowane, 1)]
