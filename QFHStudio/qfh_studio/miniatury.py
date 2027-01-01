"""Rysunki anten do list wyboru: proste znaki z drutu, w barwach bieżącego motywu.

Każdy znak to dane, a nie osobna funkcja: łamane („l”), elipsy („o”) i punkt zasilania („z”) w polu 60 × 40.
Znak pokazuje układ drutów, po którym antenę rozpoznaje się na pierwszy rzut oka; wymiary są w rysunkach projektu.
"""
import math

from . import wyglad
from .widzety import QtCore, QtGui

ROZMIAR = (60, 40)
GESTOSC = 2          # rysunek dwa razy gęstszy niż pole listy: ostry także na ekranach o dużej gęstości
_ROMB = lambda x, y, a: (x - a, y, x, y - a, x + a, y, x, y + a, x - a, y)
_SPIRALA = tuple(w for k in range(0, 41) for w in (30 + (2 + .4 * k) * math.cos(k * .45), 20 + (2 + .4 * k) * math.sin(k * .45) * .85))
_HELISA = tuple(w for k in range(0, 17) for w in (13 + 2.5 * k, 20 + (-11 if k % 2 else 11)))
_SKRET = (("l", (14, 8, 22, 16, 38, 24, 46, 32)), ("l", (46, 8, 38, 16, 22, 24, 14, 32)), ("o", (30, 8, 16, 3.5)), ("o", (30, 32, 16, 3.5)))
_BIQUAD = (("l", _ROMB(19, 20, 11)), ("l", _ROMB(41, 20, 11)), ("z", (30, 20)))
_GP = (("l", (30, 4, 30, 20)), ("l", (30, 20, 10, 34)), ("l", (30, 20, 50, 34)), ("l", (30, 20, 23, 37)), ("l", (30, 20, 37, 37)), ("z", (30, 20)))
ZNAKI = {
    "k:yagi": (("l", (6, 20, 54, 20)), ("l", (11, 6, 11, 34)), ("l", (22, 9, 22, 31)), ("l", (33, 11, 33, 29)), ("l", (43, 12, 43, 28)), ("l", (52, 13, 52, 27)), ("z", (22, 20))),
    "k:krzyzowa": (("l", (6, 20, 54, 20)), *(("l", (x - 5, 20 - d, x + 5, 20 + d)) for x, d in ((12, 13), (26, 11), (40, 10), (51, 9))),
                   *(("l", (x + 5, 20 - d, x - 5, 20 + d)) for x, d in ((12, 13), (26, 11), (40, 10), (51, 9))), ("z", (26, 20))),
    "k:lpda": (("l", (6, 20, 54, 20)), *(("l", (x, 20 - d, x, 20 + d)) for x, d in ((9, 15), (19, 12), (28, 9.5), (36, 7.5), (43, 6), (49, 4.5), (53, 3.5))), ("z", (53, 20))),
    "k:moxon": (("l", (24, 8, 10, 8, 10, 32, 24, 32)), ("l", (30, 8, 50, 8, 50, 32, 30, 32)), ("z", (10, 20))),
    "k:qq": (("l", (8, 12, 30, 12, 30, 34, 8, 34, 8, 12)), ("l", (28, 6, 50, 6, 50, 28, 28, 28, 28, 6)), ("l", (19, 23, 39, 17)), ("z", (19, 34))),
    "k:delta": (("l", (30, 5, 53, 34, 7, 34, 30, 5)), ("z", (30, 34))),
    "k:biquad": _BIQUAD,
    "k:double": (("l", _ROMB(10, 20, 6.5)), ("l", _ROMB(23, 20, 6.5)), ("l", _ROMB(37, 20, 6.5)), ("l", _ROMB(50, 20, 6.5)), ("z", (30, 20))),
    "k:biquad_yagi": (("l", _ROMB(12, 20, 7)), ("l", _ROMB(26, 20, 7)), ("l", (38, 10, 38, 30)), ("l", (46, 11, 46, 29)), ("l", (54, 12, 54, 28)), ("z", (19, 20))),
    "k:gp": _GP,
    "k:dipol": (("l", (5, 16, 27, 16)), ("l", (33, 16, 55, 16)), ("l", (30, 16, 30, 36)), ("z", (30, 16))),
    "k:petlowy": (("l", (27, 24, 9, 24, 6, 19, 9, 14, 51, 14, 54, 19, 51, 24, 33, 24)), ("l", (30, 24, 30, 36)), ("z", (30, 24))),
    "k:petla": (("o", (30, 19, 15, 15)), ("z", (30, 34))),
    "k:piec_osmych": (("l", (30, 3, 30, 20, 25, 22, 35, 24, 25, 26, 35, 28, 30, 30)), ("l", (30, 30, 12, 37)), ("l", (30, 30, 48, 37)), ("z", (30, 30))),
    "k:jpole": (("l", (25, 3, 25, 36, 35, 36, 35, 18)), ("l", (25, 30, 35, 30)), ("z", (30, 30))),
    "k:qfh_ramiona": (*_SKRET, ("l", (30, 4, 30, 38))),
    "q:klasyczna": _SKRET,
    "q:keen": (("l", (14, 8, 30, 14, 46, 20, 30, 26, 14, 32)), ("l", (46, 8, 30, 14, 14, 20, 30, 26, 46, 32)), ("o", (30, 8, 16, 3.5)), ("o", (30, 32, 16, 3.5))),
    "q:helisa": (("l", (9, 5, 9, 35)), ("l", _HELISA), ("z", (11, 20))),
    "q:spirala": (("l", _SPIRALA), ("z", (30, 20))),
    "w:monopol": _GP,
    "w:dipol": (("l", (30, 3, 30, 19)), ("l", (27, 19, 33, 19, 33, 36, 27, 36, 27, 19)), ("z", (30, 19))),
    "w:biquad": _BIQUAD,
    "w:kolinearna": (("l", (30, 3, 30, 14)), ("o", (30, 18, 4, 4)), ("l", (30, 22, 30, 37)), ("z", (30, 37))),
}


def _narysuj(znak, barwy):
    obraz = QtGui.QPixmap(ROZMIAR[0] * GESTOSC, ROZMIAR[1] * GESTOSC)
    obraz.setDevicePixelRatio(GESTOSC)
    obraz.fill(QtCore.Qt.transparent)
    malarz = QtGui.QPainter(obraz)
    malarz.setRenderHint(QtGui.QPainter.Antialiasing)
    for rodzaj, dane in znak:
        malarz.setPen(QtGui.QPen(QtGui.QColor(barwy["tekst"]), 1.6, QtCore.Qt.SolidLine, QtCore.Qt.RoundCap, QtCore.Qt.RoundJoin))
        malarz.setBrush(QtCore.Qt.NoBrush)
        if rodzaj == "l":
            malarz.drawPolyline(QtGui.QPolygonF([QtCore.QPointF(dane[i], dane[i + 1]) for i in range(0, len(dane), 2)]))
        elif rodzaj == "o":
            malarz.drawEllipse(QtCore.QPointF(dane[0], dane[1]), dane[2], dane[3])
        else:
            malarz.setPen(QtCore.Qt.NoPen)
            malarz.setBrush(QtGui.QColor(barwy["akcent"]))
            malarz.drawEllipse(QtCore.QPointF(*dane), 2.6, 2.6)
    malarz.end()
    return obraz


def anten(przedrostek=""):
    """{klucz pozycji listy: QPixmap}. Z przedrostkiem („q:”, „w:”) zwraca znaki jednej grupy pod kluczami bez niego."""
    barwy = wyglad.barwy()
    return {klucz[len(przedrostek):]: _narysuj(znak, barwy) for klucz, znak in ZNAKI.items() if klucz.startswith(przedrostek)}
