"""Części pomocnicze bez obliczeń radiowych: obejma, krzyżak na rozpórki i izolator. Oś X biegnie wzdłuż nośnika."""
from qfh_studio.jezyk import T

from math import cos, hypot, pi, sin, sqrt

import FreeCAD as App
import Part

from .konstrukcje.krawedzie import zlagodz

V = App.Vector
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)


def blok(srodek, dlugosc, szerokosc, wysokosc):
    if min(dlugosc, szerokosc, wysokosc) <= 0:
        raise ValueError(T("Za mało miejsca na ścianki. Zmniejsz przekroje."))
    return Part.makeBox(dlugosc, szerokosc, wysokosc, srodek - V(dlugosc, szerokosc, wysokosc) * 0.5)


def walec(srodek, os, promien, dlugosc):
    if min(promien, dlugosc) <= 0:
        raise ValueError(T("Za krótki odcinek lub niepoprawna średnica."))
    return Part.makeCylinder(promien, dlugosc, srodek - os * (dlugosc / 2), os)


# --- Obejma --------------------------------------------------------------

def obejma(p):
    """Dwie połówki z żebrami, które trzymają rurę wąskimi pierścieniami zamiast całą powierzchnią."""
    promien, sruba = (p["fi"] + p["luz"]) / 2, p["sruba"]
    dlugosc = (2 * int(p["zebra"]) - 1) * p["grub"]
    if dlugosc < 2 * sruba:
        raise ValueError(T("Zwiększ liczbę lub grubość żeber, by zostawić materiał przy śrubach."))
    rozstaw, pol = promien + p["gleb"] + 1.6 * sruba, promien + p["gleb"] + 4
    korpus = blok(V(), dlugosc, 2 * rozstaw + 2.6 * sruba, 2 * pol)
    otwory = [walec(V(), X, promien, dlugosc + 2), *_podtoczenia(p, promien, dlugosc)]
    for znak in (-1, 1):
        otwory.append(walec(Y * (znak * rozstaw), Z, sruba / 2 + 0.25, 2 * pol + 2))
        if p["nakretki"]:
            otwory.append(_gniazdo_nakretki(p, dlugosc, znak * rozstaw, pol))
    korpus = zlagodz(korpus, Z).cut(otwory)
    polowki = [(T("Połówka {0}").format(i), korpus.common(blok(Z * (strona * (pol / 2 + 0.15)), dlugosc + 2, 2 * rozstaw + 3 * sruba, pol - 0.3)), True)
               for i, strona in ((1, -1), (2, 1))]
    return polowki, [T("2 śruby M{0:g} z nakrętkami i podkładkami stalowymi (osprzęt poliamidowy tylko po ocenie nośności i pasowania), rozstaw {1:.2f} mm, grubość kompletu {2:.2f} mm. Użyj podkładek.").format(sruba, 2 * rozstaw, 2 * pol)]


def _podtoczenia(p, promien, dlugosc):
    return [walec(X * ((2 * i + 1.5) * p["grub"] - dlugosc / 2), X, promien + p["gleb"], p["grub"]) for i in range(int(p["zebra"]) - 1)]


def _gniazdo_nakretki(p, dlugosc, y, pol):
    klucz, sruba = p["klucz"] + p["luz"], p["sruba"]
    if klucz > min((dlugosc - 2) * 0.866, 1.732 * (1.3 * sruba - 0.8)) or klucz < sruba + 1:
        raise ValueError(T("Niedopasowany wymiar nakrętki do śruby lub szerokości obejmy."))
    r = klucz / sqrt(3)
    rogi = [V(cos(i * pi / 3) * r, y + sin(i * pi / 3) * r, -pol - 1) for i in range(6)]
    return Part.Face(Part.makePolygon(rogi + rogi[:1])).extrude(Z * (0.8 * sruba + 1))


# --- Krzyżak i izolator --------------------------------------------------

def krzyzak(p):
    """Piasta na nośnik z czterema gniazdami na rozpórki pod kątem 45°."""
    r = (p["rurka"] + p["luz"]) / 2
    scianka, poczatek, gleboko = r + 2.5, hypot(p["boom"], p["wys"]) / 2 + 4, max(12, 4 * r)
    ramiona, otwory = [], [_profil(p, 2 * scianka + 10)]
    for u in (-1, 1):
        for v in (-1, 1):
            kierunek = V(0, u, v) / sqrt(2)
            ramiona.append(zlagodz(walec(kierunek * (poczatek + gleboko / 2 - 2), kierunek, scianka, gleboko + 4), kierunek, faza=0.9))
            otwory.append(walec(kierunek * (poczatek + (gleboko + 1) / 2), kierunek, r, gleboko + 1))
    bryla = zlagodz(walec(V(), X, poczatek, 2 * scianka + 3), X).fuse(ramiona).cut(otwory)
    return [(T("Krzyżak"), bryla, True)], [T("Początek gniazda R={0:.2f}, wsunięcie {1:.2f} mm").format(poczatek, gleboko)]


def _profil(p, dlugosc):
    """Otwór na nośnik; wysokość zero oznacza rurę okrągłą."""
    if not p["wys"]:
        return walec(V(), X, (p["boom"] + p["luz"]) / 2, dlugosc)
    return blok(V(), dlugosc, p["boom"] + p["luz"], p["wys"] + p["luz"])


def izolator(p):
    r = (p["drut"] + p["luz"]) / 2
    pol = max(10, 3 * r + 3)
    otwory = [walec(X * (znak * pol / 2), Z, r, 7) for znak in (-1, 1)]
    # Rozwarte wyloty: ostra krawędź otworu przecina drut i linkę.
    otwory += [Part.makeCone(r, r + 1.6, 1.6, V(znak * pol / 2, 0, strona * 1.0), Z * strona) for znak in (-1, 1) for strona in (-1, 1)]
    bryla = zlagodz(blok(V(), 2 * pol, pol + 4, 5), Z, 6.0).cut(otwory)
    return [(T("Izolator"), bryla, True)], [T("Przełóż przewód przez pierwszy otwór, a linkę przez drugi.")]


BUDOWA = {"obejma": obejma, "krzyzak": krzyzak, "izolator": izolator}


def buduj(rodzaj, p):
    return BUDOWA[rodzaj](p)
