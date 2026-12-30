"""Anteny Wi-Fi jako obiekty dokumentu. Części, podgląd metalu i eksport są wspólne z `obiekty`."""
from qfh_studio.jezyk import T

from dataclasses import replace

import FreeCAD as App

from . import geometria_wifi as gw, mechanika as mech, obiekty, wifi
from .geometria_krzywych import BLACHA
from .konstrukcje.zlacza import GNIAZDA
from .montaz import definicja

ANTENA = obiekty._tabela(wifi.AntenaWifi, "W", T("Antena Wi-Fi"))
NAZWY = {"docisk": T("Docisk gniazda SMA"), "listwa": T("Listwa podtrzymująca drut"), "dystans": T("Dystans biquadu")}


class ProjektWifi:
    def __init__(self, obiekt):
        _uzupelnij(obiekt)
        obiekt.Proxy = self

    def onDocumentRestored(self, obiekt):
        _uzupelnij(obiekt)

    def execute(self, obiekt):
        pass

    def dumps(self):
        return None

    def loads(self, stan):
        return None


class WidokProjektuWifi(obiekty.WidokProjektu):
    def doubleClicked(self, widok):
        from . import panel_wifi
        panel_wifi.pokaz(widok.Object)
        return True


def _uzupelnij(obiekt):
    for tabela, wzor in ((ANTENA, wifi.AntenaWifi()), (obiekty.MECHANIKA, mech.Mechanika())):
        for nazwa, (pole, typ, grupa, opis) in tabela.items():
            obiekty._dodaj(obiekt, typ, nazwa, grupa, opis, getattr(wzor, pole))


def odczytaj(projekt):
    return wifi.AntenaWifi(**obiekty._pola(projekt, ANTENA))


def przygotuj(a, m):
    a, uwagi = wifi.normalizuj(a)
    if m.mocowanie == mech.ZLACZE and a.topologia == wifi.DIPOL and not m.zlacze:
        # Dipol prowadzi goły przewód, więc wtyczkę i tak zakłada się na końcu.
        m = replace(m, zlacze=definicja.do_json(definicja.Zlacze(kabel=a.kabel)))
    if gw.ma_gniazdo(a):
        # Gniazdo jest już w głowicy, więc drugie w puszce niczego by nie dało.
        m = replace(m, komora=False, gniazdo_sma=False)
    m, uwagi_mechaniki = mech.normalizuj(replace(m, stopka=False), gw.obrys(a))
    return a, m, uwagi + uwagi_mechaniki


def ksztalt(projekt, rodzaj, numer, segment):
    return _ksztalt(*przygotuj(odczytaj(projekt), obiekty.odczytaj_mechanike(projekt))[:2], rodzaj)


def _ksztalt(a, m, rodzaj):
    wlasne = {"docisk": gw.docisk, "listwa": gw.listwa, "dystans": gw.dystans, "druty": gw.druty}
    if rodzaj in wlasne:
        return wlasne[rodzaj](a)
    if rodzaj == "reflektor":
        return gw.reflektor(a, m)
    if rodzaj == "zlacze" and gw.ma_gniazdo(a):
        return gw.gniazdo(a)
    o = gw.obrys(a)
    if rodzaj in obiekty.CZESCI_MECHANIKI:
        bryla = obiekty.czesc_mechaniki(m, o, rodzaj)
        if a.topologia == wifi.BIQUAD and rodzaj != "oslona":
            bryla.translate(App.Vector(0, 0, -BLACHA))
        return bryla
    return obiekty._obok(obiekty._drobna_czesc(a, m, rodzaj, 0), o, rodzaj, 0)


def potrzebne_czesci(a, m):
    a, m, _ = przygotuj(a, m)
    lista = {wifi.BIQUAD: ["dystans", "druty", "reflektor", "zlacze"], wifi.DIPOL: ["druty"],
             wifi.MONOPOL: ["docisk", "druty", "zlacze"], wifi.KOLINEARNA: ["docisk", "listwa", "druty", "zlacze"]}[a.topologia]
    wyposazenie = obiekty._czesci_wyposazenia(m)
    if ("podstawa", 0, 0) not in wyposazenie:
        # Głowica jest częścią podstawy, więc podstawa powstaje także bez mocowania.
        wyposazenie.insert(0, ("podstawa", 0, 0))
    return [(rodzaj, 0, 0) for rodzaj in lista] + wyposazenie


def etykieta(projekt, rodzaj, numer, segment):
    a = odczytaj(projekt)
    if rodzaj == "zlacze" and gw.ma_gniazdo(a):
        return T("Złącze {0}").format(T(GNIAZDA[gw.klucz_gniazda(a)].nazwa))
    if rodzaj in ("zlacze", "komora"):
        return obiekty._etykieta_puszki(projekt, rodzaj)
    return T("Metal anteny Wi-Fi") if rodzaj == "druty" else NAZWY.get(rodzaj) or obiekty.NAZWY[rodzaj]


def przedrostek(_projekt):
    return "WiFi"


def nazwa_pliku(projekt, czesc):
    return f"WiFi_{projekt.WTopologia}_{czesc.Rodzaj}"


def polozenie_styku(projekt):
    a, m, _ = przygotuj(odczytaj(projekt), obiekty.odczytaj_mechanike(projekt))
    return mech.spod_mocowania(m, gw.obrys(a)) - (BLACHA if a.topologia == wifi.BIQUAD else 0)


def buduj(a, m=mech.Mechanika(), projekt=None):
    dokument = projekt.Document if projekt else (App.ActiveDocument or App.newDocument("Antena_WiFi"))
    dokument.openTransaction(T("Antena Wi-Fi"))
    if projekt is None:
        projekt = dokument.addObject("App::FeaturePython", "AntenaWiFi")
        projekt.Label = wifi.NAZWY[a.topologia]
        ProjektWifi(projekt)
        if App.GuiUp:
            WidokProjektuWifi(projekt.ViewObject)
    for tabela, zrodlo in ((ANTENA, a), (obiekty.MECHANIKA, m)):
        for nazwa, (pole, *_) in tabela.items():
            setattr(projekt, nazwa, getattr(zrodlo, pole))
    if projekt.Label.rstrip("0123456789") in wifi.NAZWY.values():
        projekt.Label = wifi.NAZWY[a.topologia]
    return obiekty.zakoncz_budowe(projekt, potrzebne_czesci(a, m))
