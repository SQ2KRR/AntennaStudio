"""Zaokrąglone naroża i sfazowane obrysy drukowanych części.

Nie używamy zaokrąglania brył z OpenCASCADE: przy dwóch łukach zachodzących na siebie potrafi zamknąć cały FreeCAD, a tego
nie da się złapać w Pythonie. Zamiast tego bryła jest cięta na warstwy o stałym zarysie, zarys zaokrągla zwykła geometria
na płaszczyźnie, a z gładkiego zarysu powstaje nowa bryła. W najgorszym razie krawędź zostaje ostra.

Krawędzie obrabia się, zanim w bryle powstaną otwory i rowki, więc pasowania zostają co do setnej.
"""
from cmath import exp, phase
from dataclasses import dataclass, replace
from math import pi, sin, sqrt, tan

import FreeCAD as App
import Part

PROMIEN, FAZA = 2.5, 1.2                # mm; mniejsze części dostają proporcjonalnie mniej
NAJMNIEJ = 0.3                          # mm; mniejszego promienia i tak nie widać w wydruku
STYK = 0.1                              # mm; węższy pasek między fazami i tak nie powstanie w druku
GLADKO = 0.12                           # rad; mniejszy załam zostaje, bo to przybliżenie łuku albo styczna
BLAD_JADRA = (Part.OCCError, RuntimeError, ValueError, ZeroDivisionError)
ILE_PAMIETAC = 300                      # antena ma zwykle kilka par takich samych części, a zmiana jednego pola rusza tylko niektóre
_GOTOWE = {}


class _Ostra(Exception):
    """Tego zarysu nie da się odsunąć bez przecięcia; zostaje bez fazy."""


def zlagodz(bryla, os=App.Vector(1, 0, 0), promien=PROMIEN, faza=FAZA, luk=0.0, ostroznie=False):
    """`os` to kierunek, w którym rosną warstwy: naroża wzdłuż niej są zaokrąglone, a obrysy spodu i wierzchu sfazowane.

    Zaokrąglony spód wisiałby w druku nad stołem, a faza 45° nie potrzebuje podpór. `luk` to promień, który dostaje sam wierzch zamiast fazy.
    `ostroznie` pomija krawędzie przy stopniach między warstwami: tam łuki i fazy kończą się ostrymi klinami, które psują siatkę.
    """
    bryla = bryla.Solids[0]             # sklejanie oddaje czasem jedną bryłę zapakowaną w zbiór
    klucz, srodek = (tuple(os), promien, faza, luk, ostroznie, _odcisk(bryla)), bryla.CenterOfMass
    if klucz not in _GOTOWE:
        if len(_GOTOWE) >= ILE_PAMIETAC:
            _GOTOWE.clear()
        _GOTOWE[klucz] = _obrobiona(bryla, App.Vector(os), promien, faza, luk, ostroznie), srodek
    wzor, srodek_wzoru = _GOTOWE[klucz]
    kopia = wzor.copy()
    kopia.translate(srodek - srodek_wzoru)
    return kopia


def warstwowa(bryla, os):
    """Czy bryła ma wzdłuż osi stałe zarysy z odcinków i łuków. Tylko taką umiemy obrobić."""
    return all(isinstance(s.Surface, Part.Plane) and (abs(s.normalAt(0, 0).dot(os)) > 0.99999 or abs(s.normalAt(0, 0).dot(os)) < 1e-5)
               or isinstance(s.Surface, Part.Cylinder) and abs(s.Surface.Axis.dot(os)) > 0.99999 for s in bryla.Faces)


def _odcisk(bryla):
    """Położenia i długości krawędzi względem środka bryły; takie same mają tylko bryły różniące się przesunięciem."""
    srodek = bryla.CenterOfMass
    return tuple(sorted((*(round(x, 3) for x in k.CenterOfMass - srodek), round(k.Length, 3)) for k in bryla.Edges))


def _obrobiona(bryla, os, promien, faza, luk, ostroznie):
    if not warstwowa(bryla, os):
        return bryla
    wymiary = (bryla.BoundBox.XLength, bryla.BoundBox.YLength, bryla.BoundBox.ZLength)
    w_poprzek = min(w for w, skladowa in zip(wymiary, os) if abs(skladowa) < 0.5)
    try:
        wynik = _z_warstw(bryla, _Uklad(os), min(promien, 0.3 * w_poprzek), min(faza, 0.2 * min(wymiary)), luk, ostroznie)
    except BLAD_JADRA:
        return bryla
    dobra = len(wynik.Solids) == 1 and wynik.isValid() and 0.6 < wynik.Volume / bryla.Volume < 1.2
    return wynik.Solids[0] if dobra else bryla


# --- Zarys na płaszczyźnie -----------------------------------------------

@dataclass(frozen=True)
class Odcinek:
    """Kawałek zarysu, prosty albo łuk. Punkty to liczby zespolone, a materiał leży zawsze po lewej stronie."""
    a: complex
    c: complex
    srodek: complex = None
    znak: int = 1                       # 1: łuk przeciw wskazówkom zegara, czyli wypukły

    @property
    def promien(self):
        return abs(self.a - self.srodek)

    @property
    def kat(self):
        k = self.znak * phase((self.c - self.srodek) / (self.a - self.srodek))
        return k if k > 1e-9 else k + 2 * pi

    @property
    def dlugosc(self):
        return abs(self.c - self.a) if self.srodek is None else self.promien * self.kat

    @property
    def polowa(self):
        return (self.a + self.c) / 2 if self.srodek is None else self.srodek + (self.a - self.srodek) * exp(1j * self.znak * self.kat / 2)

    def kierunek(self, punkt):
        w = self.c - self.a if self.srodek is None else self.znak * 1j * (punkt - self.srodek)
        return w / abs(w)

    def odsuniety(self, d):
        """O `d` mm w głąb materiału."""
        if self.srodek is None:
            w_bok = 1j * self.kierunek(self.a) * d
            return Odcinek(self.a + w_bok, self.c + w_bok)
        r = self.promien
        if r - self.znak * d < 0.05:
            raise _Ostra
        skala = (r - self.znak * d) / r
        return replace(self, a=self.srodek + (self.a - self.srodek) * skala, c=self.srodek + (self.c - self.srodek) * skala)

    def styk(self, srodek):
        """Punkt, w którym dotyka go okrąg o podanym środku."""
        if self.srodek is None:
            t = self.kierunek(self.a)
            return self.a + t * ((srodek - self.a) * t.conjugate()).real
        return self.srodek + (srodek - self.srodek) / abs(srodek - self.srodek) * self.promien

    def droga(self, punkt, od_konca):
        """Ile mm zarysu dzieli punkt od końca (albo początku) odcinka; ujemna, gdy punkt leży poza nim."""
        if self.srodek is None:
            t = self.kierunek(self.a)
            return ((self.c - punkt if od_konca else punkt - self.a) * t.conjugate()).real
        para = (self.c, punkt) if od_konca else (punkt, self.a)
        return self.znak * phase((para[0] - self.srodek) / (para[1] - self.srodek)) * self.promien


    def odleglosc(self, punkt):
        blisko = self.styk(punkt) if self.srodek is None or abs(punkt - self.srodek) > 1e-9 else self.a
        # Kąt liczony tak samo jak długość łuku, bo `droga` widzi tylko pół obrotu w każdą stronę.
        na_odcinku = 0 <= self.droga(blisko, False) <= self.dlugosc if self.srodek is None else replace(self, c=blisko).kat <= self.kat + 1e-9
        return abs(punkt - blisko) if na_odcinku else min(abs(punkt - self.a), abs(punkt - self.c))

    def w_czesci(self, t):
        return self.a + (self.c - self.a) * t if self.srodek is None else self.srodek + (self.a - self.srodek) * exp(1j * self.znak * self.kat * t)


def _przeciecie(p, q, blisko):
    """Przecięcie prostych albo okręgów, na których leżą odcinki, najbliższe punktu; None, gdy go nie ma."""
    if p.srodek is None and q.srodek is None:
        t, u = p.kierunek(p.a), q.kierunek(q.a)
        iloczyn = (t.conjugate() * u).imag
        return None if abs(iloczyn) < 1e-6 else p.a + t * (((q.a - p.a).conjugate() * u).imag / iloczyn)
    if p.srodek is None:
        p, q = q, p
    r = p.promien
    if q.srodek is None:
        t = q.kierunek(q.a)
        rzut = q.a + t * ((p.srodek - q.a) * t.conjugate()).real
        reszta = r * r - abs(p.srodek - rzut) ** 2
        w_bok = t
    else:
        d = q.srodek - p.srodek
        if abs(d) < 1e-9:
            return None
        x = (abs(d) ** 2 + r * r - q.promien ** 2) / (2 * abs(d))
        rzut, reszta, w_bok = p.srodek + d / abs(d) * x, r * r - x * x, 1j * d / abs(d)
    if reszta < 0:
        return None
    return min((rzut + w_bok * sqrt(reszta), rzut - w_bok * sqrt(reszta)), key=lambda z: abs(z - blisko))


def _skret(p, q):
    return phase(q.kierunek(q.a) / p.kierunek(p.c))


def _luk_naroza(p, q, promien):
    """Łuk styczny do obu odcinków. Może zająć najwyżej połowę każdego z nich, bo drugą połowę bierze sąsiednie naroże."""
    skret = _skret(p, q)
    if abs(skret) < GLADKO or abs(skret) > 3.0:
        return None
    znak = 1 if skret > 0 else -1
    while promien >= NAJMNIEJ:
        try:
            srodek = _przeciecie(p.odsuniety(znak * promien), q.odsuniety(znak * promien), p.c)
        except _Ostra:
            srodek = None
        if srodek is not None:
            od, do = p.styk(srodek), q.styk(srodek)
            if -1e-9 < p.droga(od, True) < 0.49 * p.dlugosc and -1e-9 < q.droga(do, False) < 0.49 * q.dlugosc:
                return Odcinek(od, do, srodek, znak)
        promien *= 0.7
    return None


def _zaokraglony(zarys, promien, inne=()):
    """`inne` to zarysy pozostałych warstw. Naroże, które w którejś z nich leży na gładkim brzegu, zostaje ostre."""
    luki = [_luk_naroza(zarys[i - 1], x, promien) if all(_zgodne(x.a, z, promien) for z in inne) else None for i, x in enumerate(zarys)]
    wynik = []
    for i, x in enumerate(zarys):
        nastepny = luki[(i + 1) % len(zarys)]
        wynik += [luki[i]] if luki[i] else []
        wynik.append(replace(x, a=luki[i].c if luki[i] else x.a, c=nastepny.a if nastepny else x.c))
    return wynik


def _zgodne(naroze, zarys, promien):
    return any(abs(o.a - naroze) < 1e-3 for o in zarys) or all(o.odleglosc(naroze) > promien + 0.5 for o in zarys)


def _odsuniety(zarys, d):
    """Zarys mniejszy o `d` z każdej strony. Odcinki odpowiadają sobie parami."""
    if not d:
        return zarys
    nowe = [x.odsuniety(d) for x in zarys]
    for i, x in enumerate(nowe):
        poprzedni = nowe[i - 1]
        if abs(poprzedni.c - x.a) < 1e-6:
            continue
        rog = _przeciecie(poprzedni, x, x.a)
        if rog is None or x.srodek is not None or poprzedni.srodek is not None:
            raise _Ostra
        nowe[i - 1], nowe[i] = replace(poprzedni, c=rog), replace(x, a=rog)
    if any(n.srodek is None and (n.kierunek(n.a) / x.kierunek(x.a)).real < 0.99 for n, x in zip(nowe, zarys)):
        raise _Ostra
    return nowe


def _sprawdz_szerokosc(zarysy, odsuniete, d):
    """W wąskiej szyjce odsunięte brzegi mijają się albo stykają i bryła przecina sama siebie."""
    brzeg, nowy = ([o for z in lista for o in z] for lista in (zarysy, odsuniete))
    for i, o in enumerate(nowy):
        for t in (0.0, 0.25, 0.5, 0.75):
            punkt = o.w_czesci(t)
            if any(b.odleglosc(punkt) < d - 1e-3 for b in brzeg):
                raise _Ostra
            # Sąsiedni odcinek styka się z tym z natury rzeczy.
            if t and any(1 < abs(i - j) < len(nowy) - 1 and b.odleglosc(punkt) < STYK for j, b in enumerate(nowy)):
                raise _Ostra


# --- Z bryły na płaszczyznę i z powrotem ---------------------------------

class _Uklad:
    """Oś warstw i dwa kierunki na płaszczyźnie zarysu."""

    def __init__(self, os):
        pomocniczy = App.Vector(0, 1, 0) if abs(os.y) < 0.9 else App.Vector(0, 0, 1)
        self.os = os
        self.u = (pomocniczy - os * pomocniczy.dot(os)).normalize()
        self.v = os.cross(self.u)

    def na_plaszczyznie(self, p):
        return complex(p.dot(self.u), p.dot(self.v))

    def w_bryle(self, z, x):
        return self.u * z.real + self.v * z.imag + self.os * x

    def krawedz(self, o, x):
        a, c = self.w_bryle(o.a, x), self.w_bryle(o.c, x)
        return Part.makeLine(a, c) if o.srodek is None else Part.Arc(a, self.w_bryle(o.polowa, x), c).toShape()

    def lico(self, zarysy, x):
        druty = [Part.Wire([self.krawedz(o, x) for o in z]) for z in zarysy]
        lico = Part.makeFace(druty, "Part::FaceMakerBullseye")
        if not lico.isValid():
            raise _Ostra
        return lico

    def przekroj(self, bryla, x):
        """Zarysy przekroju: zewnętrzny przeciw wskazówkom zegara, otwory zgodnie z nimi."""
        lico = Part.makeFace(bryla.slice(self.os, x), "Part::FaceMakerBullseye")
        return [[self._zorientowany(drut, drut.isSame(kawalek.OuterWire)) for drut in kawalek.Wires] for kawalek in lico.Faces]

    def _zorientowany(self, drut, zewnetrzny):
        lancuch = _sklejony(self._lancuch(drut))
        # Podwójne pole wieloboku, w którym łuk zastępuje jego środkowy punkt; do ustalenia kierunku wystarczy.
        punkty = [z for o in lancuch for z in (o.a, o.polowa)]
        pole = sum((p.conjugate() * q).imag for p, q in zip(punkty, punkty[1:] + punkty[:1]))
        if (pole > 0) == zewnetrzny:
            return lancuch
        return [Odcinek(o.c, o.a, o.srodek, -o.znak) for o in lancuch[::-1]]

    def _lancuch(self, drut):
        krawedzie = Part.__sortEdges__(drut.Edges)
        punkty = [[self.na_plaszczyznie(k.valueAt(t)) for t in (k.FirstParameter, (k.FirstParameter + k.LastParameter) / 2, k.LastParameter)] for k in krawedzie]
        lista = []
        for i, (k, p) in enumerate(zip(krawedzie, punkty)):
            # Kierunek krawędzi w drucie bywa dowolny, więc liczy się to, z czym się styka.
            if _na_odwrot(p, lista[-1].c if lista else None, punkty[1 % len(punkty)]):
                p = p[::-1]
            if isinstance(k.Curve, Part.Line):
                lista.append(Odcinek(p[0], p[2]))
                continue
            srodek = self.na_plaszczyznie(k.Curve.Center)
            znak = 1 if phase((p[1] - srodek) / (p[0] - srodek)) > 0 else -1
            # Pełny okrąg dzielimy na pół, żeby każdy odcinek miał dwa różne końce.
            lista += [Odcinek(p[0], p[1], srodek, znak), Odcinek(p[1], p[2], srodek, znak)]
        return lista


def _na_odwrot(p, poprzedni_koniec, nastepny):
    if poprzedni_koniec is not None:
        return abs(p[2] - poprzedni_koniec) < abs(p[0] - poprzedni_koniec)
    return min(abs(p[0] - nastepny[0]), abs(p[0] - nastepny[2])) < min(abs(p[2] - nastepny[0]), abs(p[2] - nastepny[2]))


def _sklejony(lancuch):
    """Łączy sąsiednie kawałki tej samej prostej; inaczej każdy z nich pozwalałby tylko na mały promień."""
    wynik = []
    for o in lancuch:
        if wynik and _ta_sama_prosta(wynik[-1], o):
            wynik[-1] = Odcinek(wynik[-1].a, o.c)
        else:
            wynik.append(o)
    if len(wynik) > 2 and _ta_sama_prosta(wynik[-1], wynik[0]):
        wynik[0] = Odcinek(wynik.pop().a, wynik[0].c)
    return wynik


def _ta_sama_prosta(p, q):
    return p.srodek is None and q.srodek is None and abs(p.c - q.a) < 1e-6 and abs(_skret(p, q)) < 1e-6


# --- Budowa --------------------------------------------------------------

def _z_warstw(bryla, uklad, promien, faza, luk, ostroznie):
    # Zaokrąglenie tylko grupuje ściany. W bryle zostaje dokładna wartość: przesunięta o milionową część milimetra zostawia strzępy na styku z sąsiadem.
    czola = [s.CenterOfMass.dot(uklad.os) for s in bryla.Faces if isinstance(s.Surface, Part.Plane) and abs(s.normalAt(0, 0).dot(uklad.os)) > 0.9]
    poziomy = sorted({round(x, 4): x for x in czola}.values())
    surowe = [(x1, x2, uklad.przekroj(bryla, (x1 + x2) / 2)) for x1, x2 in zip(poziomy, poziomy[1:])]
    warstwy = []
    for n, (x1, x2, kawalki) in enumerate(surowe):
        inne = [z for m, (_, _, k) in enumerate(surowe) if m != n for zarysy in k for z in zarysy] if ostroznie else ()
        warstwy.append((x1, x2, [[_zaokraglony(z, promien, inne) for z in zarysy] for zarysy in kawalki]))
    if len(warstwy) == 1 and len(warstwy[0][2]) == 1:
        x1, x2, (zarysy,) = warstwy[0]
        return _slup(uklad, zarysy, x1, x2, faza, luk or faza, bool(luk))
    return _sklejone(uklad, warstwy, faza, ostroznie)


def _sklejone(uklad, warstwy, faza, ostroznie):
    """Każda warstwa dostaje fazy z obu stron, a tam, gdzie stoi na niej następna, wspólna część przekroju je zasypuje."""
    fazy = [min(faza, 0.4 * (x2 - x1)) for x1, x2, _ in warstwy]
    skrajne = [(f if not ostroznie or n == 0 else 0.0, f if not ostroznie or n == len(warstwy) - 1 else 0.0) for n, f in enumerate(fazy)]
    czesci = [_slup(uklad, zarysy, x1, x2, *f) for f, (x1, x2, kawalki) in zip(skrajne, warstwy) for zarysy in kawalki]
    for (f1, (_, x, dol)), (f2, (_, _, gora)) in zip(zip(fazy, warstwy), zip(fazy[1:], warstwy[1:])) if not ostroznie else ():
        wspolne = Part.makeCompound([uklad.lico(z, x) for z in dol]).common(Part.makeCompound([uklad.lico(z, x) for z in gora]))
        for lico in wspolne.Faces:
            rdzen = lico.extrude(uklad.os * (f1 + f2))
            rdzen.translate(uklad.os * -f1)
            czesci.append(rdzen)
    calosc = czesci[0].fuse(czesci[1:])
    prostsza = calosc.copy().removeSplitter()
    return prostsza if prostsza.isValid() else calosc


def _slup(uklad, zarysy, x1, x2, dol, gora, lukiem=False):
    """Zarysy wyciągnięte od x1 do x2 z fazą u dołu i fazą albo łukiem u góry. Gdy pełna faza się nie mieści, bierze mniejszą."""
    for czesc in (1.0, 0.5, 0.25, 0.0):
        try:
            return _bryla_z_fazami(uklad, zarysy, x1, x2, czesc * dol, czesc * gora, lukiem and czesc > 0)
        except _Ostra:
            continue
    raise ValueError("zarys przecina sam siebie")


def _bryla_z_fazami(uklad, zarysy, x1, x2, dol, gora, lukiem):
    spod, wierzch = [[_odsuniety(z, d) for z in zarysy] for d in (dol, gora)]
    for odsuniete, d in ((spod, dol), (wierzch, gora)):
        if d:
            _sprawdz_szerokosc(zarysy, odsuniete, d)
    sciany = [uklad.lico(spod, x1), uklad.lico(wierzch, x2)]
    for z, z_dol, z_gora in zip(zarysy, spod, wierzch):
        for o, o_dol, o_gora in zip(z, z_dol, z_gora):
            sciany += [_sciana(uklad, o_dol, x1, o, x1 + dol)] if dol else []
            sciany.append(_sciana(uklad, o, x1 + dol, o, x2 - gora))
            sciany += [_sciana(uklad, o, x2 - gora, o_gora, x2, lukiem)] if gora else []
    powloka = Part.makeCompound(sciany)
    powloka.sewShape()
    bryla = Part.Solid(powloka.Shells[0])
    return bryla if bryla.Volume > 0 else Part.Solid(powloka.Shells[0].reversed())


def _sciana(uklad, o1, x1, o2, x2, lukiem=False):
    """Pas między odcinkiem na poziomie x1 a odpowiadającym mu na x2: płaszczyzna, walec, stożek albo kawałek torusa."""
    a1, a2 = uklad.w_bryle(o1.a, x1), uklad.w_bryle(o2.a, x2)
    if lukiem:
        srodek = uklad.w_bryle(o2.a, x1)
        tworzaca = Part.Arc(a1, srodek + ((a1 - srodek) + (a2 - srodek)).normalize() * (x2 - x1), a2).toShape()
    else:
        tworzaca = Part.makeLine(a1, a2)
    if o1.srodek is not None:
        return tworzaca.revolve(uklad.w_bryle(o1.srodek, 0), uklad.os * o1.znak, o1.kat * 180 / pi)
    if lukiem:
        return tworzaca.extrude(uklad.w_bryle(o1.c, x1) - a1)
    rogi = [a1, uklad.w_bryle(o1.c, x1), uklad.w_bryle(o2.c, x2), a2]
    return Part.Face(Part.makePolygon(rogi + rogi[:1]))


# --- Profil do obrotu ----------------------------------------------------

def profil(punkty):
    """Drut z łamanej (a, b, promień) z zaokrąglonymi rogami; współrzędne to para (y, x), bo profil obraca się wokół osi Y."""
    n, konce, luki = len(punkty), [], []
    for i, (a, c, r) in enumerate(punkty):
        rog = App.Vector(c, a, 0)
        u, w = [(App.Vector(q[1], q[0], 0) - rog).normalize() for q in (punkty[i - 1], punkty[(i + 1) % n])]
        if not r:
            konce.append((rog, rog))
            continue
        polkat = u.getAngle(w) / 2
        cofniecie, srodek = r / tan(polkat), rog + (u + w).normalize() * (r / sin(polkat))
        t1, t2 = rog + u * cofniecie, rog + w * cofniecie
        konce.append((t1, t2))
        luki.append(Part.Arc(t1, srodek + (rog - srodek).normalize() * r, t2).toShape())
    proste = [Part.makeLine(konce[i][1], konce[(i + 1) % n][0]) for i in range(n) if (konce[i][1] - konce[(i + 1) % n][0]).Length > 1e-6]
    return Part.Wire(Part.__sortEdges__(proste + luki))
