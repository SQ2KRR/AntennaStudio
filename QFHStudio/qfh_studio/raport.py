"""Wyniki w liczbach i słowach: podsumowanie, instrukcja montażu, CSV i JSON."""
from qfh_studio.jezyk import T, znak

import csv
import json
import re
from dataclasses import asdict, dataclass, replace
from math import hypot, isfinite

import numpy as np

from . import druty, krzywe, obliczenia as obl, rejestr, strojenie
from .program import NAZWA, PODPIS
from .symulacja import Antena, zagniezdzone

SPRZEZENIE_DUZE = 0.15
ELEWACJE = tuple(range(0, 91, 5))


SPELNIONO, NIE_SPELNIONO = T("spełniono"), T("nie spełniono")
NIE_OBLICZONO, POZA_ZAKRESEM = T("nie obliczono"), T("poza zakresem modelu")
ZNAKI = {SPELNIONO: "●", NIE_SPELNIONO: "▲", NIE_OBLICZONO: "○", POZA_ZAKRESEM: "■"}


@dataclass(frozen=True)
class Kryterium:
    """Jedno wymaganie ocenione niezależnie od pozostałych."""
    nazwa: str
    wymaganie: str
    wynik: str
    status: str


@dataclass(frozen=True)
class WynikPasma:
    """Wszystko, co obliczono dla jednego wyjścia anteny."""
    skan: list              # [(f, Wynik)]
    w_oknach: list          # tylko próbki objęte wymaganiami
    przedzialy: list        # [(od, do)], gdzie naraz spełniono SWR, AR, skrętność i zysk w zenicie
    charakterystyki: list   # [(f, zyski zgodne, zyski przeciwne)] dla ELEWACJE, średnie po azymucie
    rozproszenie: list      # [(f, macierz S)] wszystkich wejść
    zbieznosc: strojenie.Zbieznosc
    kryteria: list

    @property
    def spelnione(self):
        return all(k.status == SPELNIONO for k in self.kryteria if k.wymaganie)


def oblicz(p, postep):
    """Końcowe sprawdzenie gotowych wymiarów."""
    return [_wynik_pasma(p, i, postep) for i in range(len(p.pasma))]


# Środki sygnałów z dokumentów ICD: IS-GPS-200 (L1, L2), IS-GPS-705 (L5), Galileo OS SIS ICD (E1, E5a, E5b, E6), GLONASS ICD.
SYGNALY = (("L5 / E5a", 1176.45), ("E5b", 1207.14), ("L2", 1227.60), ("E6", 1278.75), ("L1 / E1", 1575.42), ("GLONASS G1", 1602.0))
ELEWACJE_GNSS = (90.0, 30.0, 10.0)


def tabela_gnss(p, i):
    """[(sygnał, f, SWR, {elewacja: zysk realizowany}, AR)]: jak ta sama antena odbiera każde pasmo."""
    antena, wiersze = Antena(p, i), []
    for nazwa, f in SYGNALY:
        w = antena.policz(f)
        if w.status != "ok":
            wiersze.append((nazwa, f, None, {}, None))
            continue
        zyski = antena.charakterystyka(f, ELEWACJE_GNSS)[0] + w.niedopasowanie
        wiersze.append((nazwa, f, w.swr, dict(zip(ELEWACJE_GNSS, (float(z) for z in zyski))), w.osiowosc))
    return wiersze


def jest_gnss(p):
    return any(1100 <= b.gora and b.dol <= 1650 for b in p.pasma)


ZMIANY_SERII = (-10, -5, 0, 5, 10)


def seria(p, i, postep=lambda _: None):
    """Eksperyment: co się dzieje w wymaganym paśmie po zmianie długości pętli o -10 do +10%.

    [(co zmieniono, zmiana w %, długości cięcia, największe SWR, największe AR, najmniejszy zysk realizowany)]
    """
    ktore = (T("obie pętle"), T("tylko duża"), T("tylko mała")) if p.topologia == obl.KLASYCZNA else (T("cała antena"),)
    wiersze = []
    for co in ktore:
        for zmiana in ZMIANY_SERII:
            postep(len(wiersze) / (len(ktore) * len(ZMIANY_SERII)))
            q = _zmieniona(p, i, co, 1 + zmiana / 100)
            antena = Antena(q, i)
            wyniki = [antena.policz(f) for f in strojenie.czestotliwosci(p.pasma[i])]
            ciecia = sorted({round(d.ciecie, 1) for d in druty.wykaz(q) if len(p.pasma) == 1 or d.znak.endswith("ab"[i])}, reverse=True)
            dobre = all(w.status == "ok" for w in wyniki)
            wiersze.append((co, zmiana, ciecia, *((max(w.swr for w in wyniki), max(w.osiowosc for w in wyniki),
                                                    min(w.zysk_realizowany for w in wyniki)) if dobre else (None,) * 3)))
    return wiersze


def _zmieniona(p, i, co, k):
    b = p.pasma[i]
    if p.topologia == obl.KLASYCZNA:
        srednia, r = b.dlugosc, b.rozstrojenie
        if not srednia:
            srednia, r = obl.wspolczynniki_kalkulatora(b.f, p.drut, p.promien_giecia)
        duza, mala = srednia * (1 + r) * (k if co != "tylko mała" else 1), srednia * (1 - r) * (k if co != "tylko duża" else 1)
        nowe = replace(b, dlugosc=(duza + mala) / 2, rozstrojenie=(duza - mala) / (duza + mala))
    elif p.keen:
        nowe = replace(b, dlugosc=(b.dlugosc or 1.0) * k)
    else:
        # Antena z krzywej skaluje się razem z falą, więc dłuższa antena to projekt na niższą częstotliwość.
        nowe = replace(b, f=b.f / k)
    return replace(p, pasma=tuple(nowe if n == i else x for n, x in enumerate(p.pasma)))


def zapisz_serie(plik, wiersze):
    with open(plik, "w", newline="", encoding="utf-8-sig") as f:
        arkusz = csv.writer(f, delimiter=";")
        arkusz.writerow(["zmieniono", "zmiana_%", "ciecie_mm", "najwieksze_SWR", "najwieksze_AR_dB", "najmniejszy_zysk_realizowany_dBic"])
        for co, zmiana, ciecia, *liczby in wiersze:
            arkusz.writerow([co, zmiana, " / ".join(_z_przecinkiem(c)[:-3] for c in ciecia)]
                            + [T("poza modelem") if x is None else _z_przecinkiem(x) for x in liczby])


def zapisz_wykaz(plik, lista):
    """Wykaz materiałów: każdy drut osobno, z miejscami gięć liczonymi od końca przycinanego drutu."""
    with open(plik, "w", newline="", encoding="utf-8-sig") as f:
        arkusz = csv.writer(f, delimiter=";")
        arkusz.writerow(["znak", "element", "pasmo", "srednica_mm", "dlugosc_w_osi_mm", "zapas_poczatek_mm", "zapas_koniec_mm",
                         "dlugosc_ciecia_mm", "giecia_mm", "poczatek", "koniec"])
        for d in lista:
            arkusz.writerow([d.znak, d.nazwa, d.pasmo] + [_z_przecinkiem(x) for x in (d.srednica, d.dlugosc, *d.zapasy, d.ciecie)]
                            + [" / ".join(_z_przecinkiem(x)[:-3] for x, _ in d.giecia), d.poczatek, d.koniec])


def _wynik_pasma(p, i, postep):
    b, antena = p.pasma[i], Antena(p, i)
    skan = strojenie.skanuj(p, i, postep)
    w_oknach = strojenie.w_oknach(b, skan)
    zbieznosc = strojenie.zbieznosc(p, i)
    srodki = [(od + do) / 2 for od, do in b.okna]
    return WynikPasma(
        skan, w_oknach, strojenie.przedzialy(skan, lambda w: strojenie.spelnia(p, w)),
        [(f, *antena.charakterystyka(f, ELEWACJE)) for f in srodki],
        [(f, antena.rozproszenie(f)) for f, _ in skan], zbieznosc, _kryteria(p, i, antena, w_oknach, zbieznosc))


# --- Kryteria ------------------------------------------------------------

def _kryteria(p, i, antena, punkty, zbieznosc):
    pewne = all(w.status == "ok" for w in punkty) and zbieznosc.dobra

    def ocena(nazwa, wymaganie, wartosc, dobra, zapis):
        status = POZA_ZAKRESEM if not pewne else SPELNIONO if dobra else NIE_SPELNIONO
        return Kryterium(nazwa, wymaganie, zapis if isfinite(wartosc) else "∞", status)
    skretnosc, przeciwna = ("RHCP", "LHCP") if p.prawoskretna else ("LHCP", "RHCP")
    swr, ar = max(w.swr for w in punkty), max(w.osiowosc for w in punkty)
    zysk = min(w.zysk_realizowany for w in punkty)
    dobra_skretnosc = all(w.dobra_skretnosc for w in punkty)
    lista = [
        ocena("SWR", T("do {0:g} przy {1:.0f} Ω").format(p.swr_cel, punkty[0].opor), swr, swr <= p.swr_cel, T("do {0:.2f}").format(swr)),
        ocena(T("AR w zenicie"), T("do {0:g} dB").format(p.osiowosc_cel), ar, ar <= p.osiowosc_cel, T("do {0:.1f} dB").format(ar)),
        ocena(T("Skrętność w zenicie"), skretnosc, 0, dobra_skretnosc, skretnosc if dobra_skretnosc else T("miejscami {0}").format(przeciwna)),
        ocena(T("Zysk realizowany w zenicie"), T("od {0:g} dBic").format(p.zysk_cel), zysk, zysk >= p.zysk_cel, T("od {0:.1f} dBic").format(zysk))]
    if p.elewacja_cel < 90:
        lista.append(_kryterium_sektora(p, i, antena, pewne))
    if punkty[0].sprzezenie:
        sprzezenie = max(w.sprzezenie for w in punkty)
        lista.append(Kryterium(T("Moc tracona w drugiej antenie"), "", T("do {0:.0f}% przy 50 Ω na jej wyjściu").format(100 * sprzezenie), ""))
    lista.append(Kryterium(T("Zbieżność siatki"), "", T("zmiana odbicia do {0:.3f}, AR do {1:.1f} dB").format(zbieznosc.odbicie, zbieznosc.osiowosc),
                           SPELNIONO if zbieznosc.dobra else POZA_ZAKRESEM))
    lista.append(Kryterium(T("Wpływ plastiku, kabla i osłony"), "", T("wymaga pomiaru"), NIE_OBLICZONO))
    lista.append(Kryterium(T("Środek fazowy"), "", "", NIE_OBLICZONO))
    return lista


def _kryterium_sektora(p, i, antena, pewne):
    """Najgorszy zysk realizowany po wszystkich azymutach, od żądanej elewacji do zenitu."""
    elewacje = np.linspace(p.elewacja_cel, 90, 7)
    najgorszy = min(antena.charakterystyka(f, elewacje, True)[0].min() + antena.policz(f).niedopasowanie
                    for f in strojenie.czestotliwosci(p.pasma[i]))
    status = POZA_ZAKRESEM if not pewne else SPELNIONO if najgorszy >= p.zysk_cel else NIE_SPELNIONO
    return Kryterium(T("Zysk realizowany od {0:.0f}° elewacji").format(p.elewacja_cel), T("od {0:g} dBic").format(p.zysk_cel),
                     T("od {0:.1f} dBic").format(najgorszy), status)


# --- Podsumowanie w panelu -----------------------------------------------

def zloz(p, wyniki, uwagi, stol):
    """Zwraca (HTML, poziom)."""
    ostrzezenia = list(uwagi) + _ostrzezenia(p, wyniki, stol)
    wiersze = [_antena(p, i, wynik) for i, wynik in enumerate(wyniki)]
    wiersze += [f"▲ {o}" for o in dict.fromkeys(ostrzezenia)]
    wiersze.append(T("To symulacja samego drutu w powietrzu, a nie pomiar. Rozstrzyga pomiar gotowej anteny."))
    dobre = all(w.spelnione for w in wyniki)
    return po_polsku("<br>".join(wiersze)), "ok" if dobre and not ostrzezenia else "uwaga"


def po_polsku(tekst):
    """Przecinek dziesiętny; daty i numery wersji tu nie występują."""
    return re.sub(r"(?<=\d)\.(?=\d)", znak(), tekst)


def opis_okien(b):
    return T(" i ").join(f"{od:.0f}-{do:.0f}" for od, do in b.okna) + " MHz"


def _antena(p, i, wynik):
    b = p.pasma[i]
    kryteria = [T("{0} {1}: {2} (cel {3}) – {4}").format(ZNAKI[k.status], k.nazwa, k.wynik, k.wymaganie, k.status)
                for k in wynik.kryteria if k.wymaganie]
    return "<br>".join([f"<b>{opis_okien(b)}</b> ({b.wzgledna:.1f}%)"] + kryteria
                       + [T("Wszystkie cele naraz: {0}").format(opis_przedzialow(wynik)), _wymiary(p, i)])


def opis_przedzialow(wynik):
    """Zakres urwany na skraju skanu nie ma znanego końca, więc mówimy „co najmniej"."""
    if not wynik.przedzialy:
        return T("w żadnym miejscu skanu")
    poczatek, koniec = wynik.skan[0][0], wynik.skan[-1][0]
    opisy = []
    for od, do in wynik.przedzialy:
        urwany = T("co najmniej ") if od <= poczatek or do >= koniec else ""
        opisy.append(f"{urwany}{od:.0f}-{do:.0f}")
    return ", ".join(opisy) + " MHz"


def dlugosci_drutow(p, i, skala):
    """[(nazwa, sztuk, mm)] dla wymiarów pomnożonych przez skalę."""
    if p.qfh:
        return obl.dlugosci_drutow(p, obl.petle_w_powietrzu(p, p.pasma[i]).razy(skala))
    krzywa = krzywe.helisa(p) if p.topologia == obl.HELISA else krzywe.spirala(p)
    return [(T("ramię"), krzywa.ramiona, krzywa.dlugosc * skala)]


def _gabaryty(p, i):
    if not p.qfh:
        return krzywe.gabaryty(p)
    petle = obl.petle_w_powietrzu(p, p.pasma[i])
    return 2 * petle.promien, petle.duza


def _wymiary(p, i):
    skala, (srednica, wysokosc) = p.pasma[i].skala, _gabaryty(p, i)
    druty = "; ".join(f"{nazwa} {sztuk} × {mm:.0f} mm" for nazwa, sztuk, mm in dlugosci_drutow(p, i, skala))
    opis = T("Do wykonania: Ø {0:.1f} × {1:.1f} mm w osi drutu; {2} + zapas").format(srednica * skala, wysokosc * skala, druty)
    if skala != 1:
        opis += T("<br>W symulacji: Ø {0:.1f} × {1:.1f} mm; wydruk ma skalę {2:.4g}").format(srednica, wysokosc, skala)
    return opis


def _ostrzezenia(p, wyniki, stol):
    lista = []
    if any(not w.zbieznosc.dobra for w in wyniki):
        lista.append(T("Wynik zmienia się po zagęszczeniu siatki, więc nie wolno na nim polegać. Pomaga cieńszy drut."))
    for i, wynik in enumerate(wyniki):
        powody = {w.status for w in wynik.w_oknach} - {"ok"}
        if powody:
            lista.append(T("{0}: model dał wynik {1}. Tych liczb nie wolno używać.").format(opis_okien(p.pasma[i]), ', '.join(powody)))
        if max(w.sprzezenie for w in wynik.w_oknach) > SPRZEZENIE_DUZE:
            lista.append(T("{0}: dużo mocy ucieka do drugiej anteny.").format(opis_okien(p.pasma[i])))
    if len(p.pasma) == 2 and not zagniezdzone(p):
        lista.append(T("Anteny stoją osobno i każdą policzono samą. Ustawione blisko siebie dadzą inny wynik."))
    lista += _ostrzezenia_topologii(p, wyniki) + _ostrzezenia_kalibracji(p)
    if stol is None:  # Panel porównuje gotowe bryły z trzema wymiarami drukarki.
        return lista
    return lista + (_ostrzezenia_druku(p, stol) if p.qfh else _ostrzezenia_druku_krzywej(p, stol))


def _ostrzezenia_topologii(p, wyniki):
    opor = f"{wyniki[0].skan[0][1].opor:.0f} Ω"
    if p.keen:
        lista = [T("Antena Keena wymaga dwóch symetryzatorów i przesuwnika 90°. SWR liczony względem {0}, czyli jej oporu w rezonansie.").format(opor)]
        grubosc = p.drut / obl.dlugosc_fali(p.pasma[0].f)
        if abs(grubosc - 0.0213) > 0.004:
            lista.append(T("Wzór na pasmo Keena sprawdzono dla drutu 0,0213 λ, a tu jest {0:.4f} λ. Liczy się wynik symulacji, nie wzór.").format(grubosc))
        return lista
    if p.topologia == obl.HELISA:
        zasilanie = "" if p.krzywa.ramiona == 1 else T(" {0} ramiona mają idealne fazy co {1}°.").format(p.krzywa.ramiona, 360 // p.krzywa.ramiona)
        return [T("SWR liczony względem {0}; do kabla 50 Ω potrzebny jest transformator.{1} Reflektor w modelu jest nieskończony, więc promieniowania do tyłu nie obliczono.").format(opor, zasilanie)]
    if p.topologia == obl.SPIRALA:
        reflektor = T(" Reflektor w modelu jest nieskończony.") if p.krzywa.reflektor else \
            T(" Bez reflektora antena promieniuje w obie strony, do tyłu z odwrotną skrętnością.")
        return [T("SWR liczony różnicowo względem {0}; potrzebny jest szerokopasmowy symetryzator.{1}").format(opor, reflektor)]
    return []


def _ostrzezenia_kalibracji(p):
    if all(b.skala == 1 for b in p.pasma):
        return [T("Bez kalibracji: wymiary dotyczą drutu w powietrzu. Drut oparty na plastiku rezonuje niżej; "
                "dla pełnego walca z PETG zmierzono ok. 7%.")]
    if any(b.skala == 0.93 for b in p.pasma) and not (p.topologia == obl.KLASYCZNA and p.szkielet == obl.WALEC
                                                      and all(1000 <= b.f <= 2000 for b in p.pasma)):
        return [T("Skala 0,93 pochodzi z jednego pomiaru pełnego walca QFH z PETG przy 1,2-1,6 GHz. "
                "Tutaj to tylko domysł; popraw ją własnym pomiarem.")]
    return []


def _ostrzezenia_druku_krzywej(p, stol):
    srednica, wysokosc = (x * p.pasma[0].skala for x in krzywe.gabaryty(p))
    if p.topologia == obl.HELISA and hypot(wysokosc, srednica) > 1.35 * stol:
        return [T("Płyty krzyżaka mają {0:.0f} mm i nie zmieszczą się nawet po przekątnej stołu {1:.0f} mm.").format(wysokosc, stol)]
    if p.topologia == obl.SPIRALA and srednica + 24 > stol:
        return [T("Tarcza ma ok. {0:.0f} mm średnicy i nie zmieści się na stole {1:.0f} mm.").format(srednica + 24, stol)]
    return []


def _ostrzezenia_druku(p, stol):
    uklad, lista = obl.uloz(p), []
    for promien, z_gory in zip(uklad.promien_zewnetrzny, uklad.z_gory):
        srednica, wysokosc = 2 * promien + 4, z_gory + 4
        if srednica > stol:
            lista.append(T("Forma Ø {0:.0f} mm nie zmieści się na stole {1:.0f} mm.").format(srednica, stol))
        elif wysokosc / p.segmenty > stol:
            lista.append(T("Forma ma {0:.0f} mm wysokości. Podziel ją na {1} segmenty.").format(wysokosc, int(wysokosc / stol) + 1))
    return list(uklad.uwagi) + lista


# --- Pliki ---------------------------------------------------------------

def zapisz_csv(plik, wyniki):
    with open(plik, "w", newline="", encoding="utf-8-sig") as f:
        arkusz = csv.writer(f, delimiter=";")
        arkusz.writerow(["antena", "f_MHz", "status", "R_om", "X_om", "Z0_om", "S11_dB", "SWR", "zysk_zgodny_dBic",
                         "zysk_przeciwny_dBic", "zysk_realizowany_dBic", "AR_dB", "sprzezenie", "faza_st"])
        for i, wynik in enumerate(wyniki, 1):
            for fr, w in wynik.skan:
                liczby = (w.impedancja.real, w.impedancja.imag, w.opor, w.s11_db, w.swr, w.zysk_zgodny, w.zysk_przeciwny,
                          w.zysk_realizowany, w.osiowosc, w.sprzezenie, w.faza)
                # Przecinek i średnik, bo tak otwiera to polski arkusz.
                arkusz.writerow([i, _z_przecinkiem(fr), w.status] + [_z_przecinkiem(x) for x in liczby])


def _z_przecinkiem(x):
    return f"{x:.4f}".replace(".", znak())


def zapisz_json(plik, p, m, wyniki):
    dane = {"program": PODPIS, "zrodlo": T("symulacja drutu w powietrzu, nie pomiar"),
            "konwencja": T("czas exp(+jwt), polaryzacja IEEE, zysk względem mocy wejściowej"),
            "antena": asdict(p), "mechanika": asdict(m), "modele": [asdict(x) for x in rejestr.uzyte(p, m)],
            "wyniki": [_do_json(w) for w in wyniki]}
    with open(plik, "w", encoding="utf-8") as f:
        json.dump(dane, f, ensure_ascii=False, indent=2)


def _do_json(wynik):
    return {"spelnia_cele": wynik.spelnione, "kryteria": [asdict(k) for k in wynik.kryteria],
            "zbieznosc": asdict(wynik.zbieznosc), "przedzialy_MHz": wynik.przedzialy,
            "skan_MHz": [wynik.skan[0][0], wynik.skan[-1][0]], "liczba_probek": len(wynik.skan),
            "skan": [{"f_MHz": f, "status": w.status, "R": w.impedancja.real, "X": w.impedancja.imag, "Z0": w.opor,
                      **{nazwa: _liczba(x) for nazwa, x in (
                          ("SWR", w.swr), ("S11_dB", w.s11_db), ("AR_dB", w.osiowosc), ("zysk_zgodny_dBic", w.zysk_zgodny),
                          ("zysk_przeciwny_dBic", w.zysk_przeciwny), ("zysk_realizowany_dBic", w.zysk_realizowany))}}
                     for f, w in wynik.skan]}


def _liczba(x):
    """JSON nie zna nieskończoności; brak wartości jest uczciwszy niż wielka liczba."""
    return x if isfinite(x) else None


def zapisz_touchstone(podstawa, wynik):
    """Model w formacie VNA, do nałożenia na pomiar. Zwraca nazwę pliku .sNp."""
    ile = len(wynik.rozproszenie[0][1])
    plik = f"{podstawa}.s{ile}p"
    with open(plik, "w", encoding="ascii") as f:
        f.write(f"! {NAZWA}: simulation of bare wire in air, not a measurement\n")
        f.write(f"# MHZ S RI R {wynik.skan[0][1].opor:.4f}\n")
        for fr, s in wynik.rozproszenie:
            # Dwa wejścia zapisuje się kolumnami (S11 S21 S12 S22), większe macierze wierszami.
            wiersze = [s.T.ravel()] if ile <= 2 else list(s)
            tekst = "\n".join(" ".join(f"{z.real:.6f} {z.imag:.6f}" for z in wiersz) for wiersz in wiersze)
            f.write(f"{fr:.6f} {tekst}\n")
    return plik


def instrukcja(p, m, wyniki, czesci, rysunki=()):
    """Instrukcja montażu w Markdown. `czesci`: [(nazwa, objętość w cm³)], `rysunki`: nazwy plików SVG."""
    skretnosc = "RHCP" if p.prawoskretna else "LHCP"
    naglowek = [T("# {0}, instrukcja montażu ({1})").format(obl.NAZWY_ANTEN[p.topologia], skretnosc), "", T("{0}. Wyniki pochodzą z symulacji samego drutu w powietrzu, nie z pomiaru.").format(PODPIS), ""]
    wiersze = sekcja_zlozenia(rysunki) + sekcja_drutow(druty.wykaz(p), rysunki, p.znaki and p.topologia == obl.KLASYCZNA and not p.na_rurze) + ["", T("Wymiary walca w osi drutu:"), ""]
    for i, b in enumerate(p.pasma):
        srednica, wysokosc = (x * b.skala for x in _gabaryty(p, i))
        wiersze.append(T("- {0}: średnica {1:.1f} mm, wysokość {2:.1f} mm").format(opis_okien(b), srednica, wysokosc))
    wiersze += ["", T("## Części do wydrukowania"), "", T("| Część | Objętość |"), "|---|---|"]
    wiersze += [f"| {nazwa} | {cm3:.1f} cm³ |" for nazwa, cm3 in czesci]
    wiersze += [T("| **Razem** (pełne wypełnienie) | **{0:.0f} cm³** |").format(sum(c for _, c in czesci)), "", T("## Zasilanie"), ""]
    gotowy, brak = druty.polozenie_wejsc(p)
    if "schemat.svg" in rysunki:
        wiersze += [T("![Schemat połączeń](schemat.svg)"), ""]
    for zdanie in _zasilanie(p):
        wiersze += [zdanie, ""]
    wiersze += [T("**Gotowość elektryczna: {0}.** {1}").format(T('tak') if gotowy else T('nie'), brak).rstrip()] + ["", T("## Kolejność"), ""] + _kolejnosc(p, m)
    wiersze += ["", T("## Wyniki symulacji"), ""]
    for i, wynik in enumerate(wyniki):
        wiersze += [f"### {opis_okien(p.pasma[i])}", "", T("| Kryterium | Cel | Wynik | Ocena |"), "|---|---|---|---|"]
        wiersze += [f"| {k.nazwa} | {k.wymaganie or '-'} | {k.wynik or '-'} | {k.status or '-'} |" for k in wynik.kryteria]
        wiersze += ["", T("Wszystkie cele naraz: {0}. Skan od {1:.0f} do {2:.0f} MHz, {3} próbek.").format(opis_przedzialow(wynik), wynik.skan[0][0], wynik.skan[-1][0], len(wynik.skan)), ""]
    if jest_gnss(p):
        for i in range(len(p.pasma)):
            wiersze += _sekcja_gnss(p, i)
        wiersze += _sekcja_diagnostyki(p)
    # Tabela modeli zawiera numery równań i rozdziałów, a w nich kropka musi zostać.
    modele = [T("## Użyte modele"), "", T("| Model | Źródło | Zakres | Dowód |"), "|---|---|---|---|"]
    modele += [f"| {x.nazwa} | {x.zrodlo}, {x.miejsce} | {x.zakres} | {x.dowod} |" for x in rejestr.uzyte(p, m)]
    return "\n".join(naglowek + [po_polsku(w) for w in wiersze] + modele) + "\n"


def sekcja_zlozenia(rysunki):
    """Rysunek złożeniowy i miejsce gniazda na początku instrukcji."""
    opisy = {"zlozenie.svg": T("Rysunek złożeniowy"), "zlacze.svg": T("Miejsce złącza")}
    wiersze = [w for nazwa, opis in opisy.items() if nazwa in rysunki for w in (f"![{opis}]({nazwa})", "")]
    return [T("## Złożenie"), "", *wiersze] if wiersze else []


def sekcja_drutow(lista, rysunki=(), znaki=False):
    """Tabela do warsztatu: jednakowe druty w jednym wierszu."""
    grupy = {}
    for d in lista:
        grupy.setdefault((d.nazwa, d.pasmo, round(d.ciecie, 2)), []).append(d)
    wiersze = [T("## Druty"), "", T("| Znak | Element | Szt. | Drut Ø | W osi | Zapas | Uciąć | Gięcia |"), "|---|---|---|---|---|---|---|---|"]
    jedno_pasmo = len({d.pasmo for d in lista}) == 1
    for (nazwa, pasmo, ciecie), g in grupy.items():
        d = g[0]
        giecia = "; ".join(f"{x:.1f}" for x, _ in d.giecia) or "-"
        wiersze.append(f"| {', '.join(x.znak for x in g)} | {nazwa}{'' if jedno_pasmo else ', ' + pasmo} | {len(g)} | {d.srednica:.2f} mm | {d.dlugosc:.1f} mm "
                       f"| {d.zapasy[0]:g} + {d.zapasy[1]:g} mm | **{ciecie:.1f} mm** | {giecia} |")
    metry, gramy = druty.masa_miedzi(lista)
    wiersze += ["", T("Gięcia: odległość od początku uciętego drutu, w mm."), "", T("Razem {0:.2f} m drutu, ok. {1:.0f} g miedzi. Tolerancja długości: ±{2:.0f} promile, czyli ±{3:.1f} mm na najdłuższym drucie.").format(metry, gramy, 1000 * druty.TOLERANCJA, druty.TOLERANCJA * max(d.dlugosc for d in lista)),
                T("Długość w osi jest też długością elektryczną modelu: drut w powietrzu nie ma współczynnika skrócenia, a wpływ plastiku "
                "ujmuje dopiero skala z pomiaru. Zapas jest na lutowanie; po zlutowaniu nie może wydłużać anteny."), ""]
    if znaki:
        wiersze += [T("Nacięcia na górnym brzegu walca: jedno przy A1, dwa przy B1, trzy przy A2, cztery przy B2."), ""]
    wiersze += [T("| Znak | Odcinki od początku | Początek | Koniec |"), "|---|---|---|---|"]
    for g in grupy.values():
        for d in g:
            odcinki = "; ".join(f"{T(o.rodzaj)} {o.dlugosc:.1f}" + (f" ({o.opis})" if o.opis and len(d.odcinki) < 8 else "") for o in d.odcinki if o.dlugosc)
            wiersze.append(f"| {d.znak} | {odcinki if d is g[0] else T('jak ') + g[0].znak} | {d.poczatek} | {d.koniec} |")
    for nazwa in rysunki:
        if nazwa.startswith(("widoki", "rozwiniecie")):
            wiersze += ["", f"![{nazwa.split('.')[0]}]({nazwa})"]
    return wiersze


def _sekcja_gnss(p, i):
    b = p.pasma[i]
    wiersze = [T("### Wszystkie pasma GNSS na wyjściu {0}").format(opis_okien(b)), "",
               T("Zysk realizowany w dBic, drut w powietrzu, średnia po azymucie. Pasma spoza projektu pokazują, czego od tej anteny nie oczekiwać."), "",
               T("| Sygnał | MHz | SWR | Zenit | 30° | 10° | AR w zenicie |"), "|---|---|---|---|---|---|---|"]
    for nazwa, f, swr, zyski, ar in tabela_gnss(p, i):
        if swr is None:
            wiersze.append(T("| {0} | {1:.2f} | poza modelem | | | | |").format(nazwa, f))
            continue
        wiersze.append(f"| {nazwa} | {f:.2f} | {min(swr, 99):.1f} | " + " | ".join(f"{round(zyski[e], 1) + 0.0:.1f}" for e in ELEWACJE_GNSS)
                       + f" | {min(ar, 40):.1f} dB |")
    return wiersze + [""]


def _sekcja_diagnostyki(p):
    return [T("## Gdy jedno pasmo odbiera słabiej"), "",
            T("Najpierw porównaj tabelę wyżej: jeśli model daje w tym paśmie dużo mniejszy zysk, antena działa zgodnie z projektem i potrzebny "
            "jest inny projekt, a nie strojenie. Jeśli model daje w obu pasmach podobnie, sprawdzaj po kolei:"), "",
            T("1. Które druty połączono z żyłą i ekranem. Odwrócona jedna pętla kieruje wiązkę w dół."),
            T("2. Długości drutów po ugięciu i skalę wydruku; plastik obniża rezonans."),
            T("3. Tor za anteną: kabel, filtr, wzmacniacz i zasilanie anteny aktywnej mogą przenosić tylko jedno pasmo."),
            T("4. Odbiornik: czy L5 jest włączone i ile satelitów nad horyzontem w ogóle je nadaje."), "",
            T("Porównanie A/B dwóch anten: ten sam odbiornik, kabel, miejsce, wysokość i kierunek; zamieniaj anteny co 10 minut, co najmniej trzy razy. "
            "Zapisuj C/N0 osobno dla każdego satelity i pasma, elewację, stan FIX albo FLOAT i czas do FIX. Porównuj tylko te same satelity "
            "przy podobnej elewacji."), ""]


def _zasilanie(p):
    zgodnie, przeciwnie = T("zgodnie z zegarem"), T("przeciwnie do zegara")
    if not p.prawoskretna:
        zgodnie, przeciwnie = przeciwnie, zgodnie
    if p.topologia == obl.HELISA:
        fazy = "" if p.krzywa.ramiona == 1 else (
            T(" Ramiona zasil równą mocą, każde następne {0} (patrząc z góry) opóźnione o {1}°.").format(przeciwnie, 360 // p.krzywa.ramiona))
        return [T("Żyła kabla idzie do początku drutu przez otwór w reflektorze, ekran do reflektora.") + fazy,
                T("{0} Koniec drutu zostaje otwarty.").format(druty.polozenie_wejsc(p)[1])]
    if p.topologia == obl.SPIRALA:
        wejscia = T("Dwa ramiona zasil przeciwsobnie przez symetryzator w środku.") if p.krzywa.ramiona == 2 else (
            T("Przeciwległe ramiona to jedna para z własnym symetryzatorem. Parę przesuniętą o 90° {0} (patrząc z góry) opóźnij o 90°.").format(przeciwnie))
        return [wejscia, T("Impedancja różnicowa projektowa: {0:.0f} Ω. Końce zewnętrzne zostają otwarte.").format(p.opor)]
    if p.keen:
        return [T("Cztery górne ramiona zasil kolejno fazami 0°, 90°, 180° i 270° opóźnienia, idąc {0} (patrząc z góry). W praktyce: przeciwległe ramiona to jedna para z własnym symetryzatorem, a obie pary łączy przesuwnik (hybryda) 90°.").format(przeciwnie),
                T("Dolne końce drutów zostają otwarte i odizolowane. Nie łącz ich ze sobą.")]
    return [T("Każda antena ma jeden kabel, zasilanie u góry."),
            T("Żyła: ramię dużej pętli i ramię małej leżące 90° dalej {0} (patrząc z góry). Ekran: dwa pozostałe ramiona.").format(zgodnie),
            T("Na dole połącz w osi oba końce tej samej pętli. Duża pętla to ta z niższym dolnym otworem."),
            T("Odwrotne połączenie skieruje wiązkę w dół.")]


def zasilanie(p):
    """Zdania o podłączeniu kabla, te same co w instrukcji."""
    return _zasilanie(p)


def _kolejnosc(p, m):
    return [f"{n}. {krok}" for n, krok in enumerate(kolejnosc_skladania(p, m), 1)]


def kolejnosc_skladania(p, m):
    """Kroki bez numerów: numeruje je instrukcja w Markdown albo wspólna dokumentacja modelu."""
    kroki = _kroki_qfh(p) if p.qfh else _kroki_krzywej(p)
    kroki += _kroki_polaczenia(p, m)
    if m.komora and m.gniazdo_sma and m.uszczelniona_komora:
        kroki.append(T("Na gwint gniazda SMA załóż O-ring 6 × 1 mm i włóż gniazdo od zewnątrz: O-ring ma trafić w wybranie pod sześciokątem. "
                       "Nakrętkę dokręć od środka komory, a kabel przylutuj przed jej zamknięciem."))
    elif m.komora and m.gniazdo_sma:
        kroki.append(T("Przykręć gniazdo od zewnątrz do puszki i przylutuj do niego kabel anteny: żyłę do styku, ekran do kołnierza albo oczka pod nakrętką."))
    if m.komora:
        if m.slupki:
            kroki.append(T("Płytkę przykręć na słupkach w komorze."))
        if m.uszczelniona_komora:
            kroki.append(T("Uszczelkę TPU włóż w rowek komory. Wkręty M3 dokręcaj na krzyż w dwóch przejściach: najpierw lekko, potem do oporu, żeby uszczelka ścisnęła się równo."))
        kroki.append(T("Podstawę przykręć do puszki czterema wkrętami M3."))
    # Pomiar dopiero z gniazdem, a przed osłoną: inaczej nie ma do czego podłączyć analizatora ani z czym porównać.
    kroki.append(T("Zmierz SWR przed założeniem osłony i po nim; osłona, maszt i śruby też przesuwają rezonans."))
    if m.oslona and p.qfh:
        kroki.append(T("Osłonę nasuń na talerz i zabezpiecz trzema wkrętami M3. Szczelność sprawdź sam; "
                     "projekt nie gwarantuje klasy IP."))
    return kroki


def _kroki_polaczenia(p, m):
    """Połączenie szkieletu z talerzem. Szkielet w jednej bryle z talerzem nie ma tu żadnego kroku."""
    if not m.stopka_m:
        wsuwana = p.qfh and p.stopka > 5 and not m.jednoczesciowa and m.mocowanie != "rura"
        return [T("Stopkę szkieletu wsuń w gniazdo talerza i zabezpiecz dwoma wkrętami M3.")] if wsuwana else []
    from . import teren     # tabela wymiarów połączenia leży przy bryłach; raport bez gwintu trzpienia jej nie potrzebuje
    wewn, sznur = teren.oring(m.stopka_m)
    kroki = [T("Nakręć próbkę nakrętki na próbkę trzpienia. Ciasny gwint popraw luzem w panelu, a nie siłą na gotowej części."),
             T("W rowek pod kołnierzem szkieletu włóż O-ring {0:g} × {1:g} mm. Rowek ma być czysty, bez nitek z druku.").format(wewn, sznur)]
    if m.obrotowa:
        return kroki + [T("Przełóż kabel i trzpień szkieletu przez talerz. Trzymaj szkielet za kołnierz i dokręć nakrętkę od spodu ręką; szkielet i kabel się nie obracają.")]
    return kroki + [T("Przełóż wolny koniec kabla przez talerz i wkręć szkielet do oporu kołnierza. Kabel podłącz dopiero po dokręceniu, bo obraca się razem ze szkieletem.")]


def _kroki_qfh(p):
    kroki = [T("Wsuń prosty koniec drutu dolnym otworem do osi i zagnij ciasno na krawędzi otworu.") if not p.keen
             else T("Ułóż drut w rowku; dolny koniec kończy się na wysokości podanej w tabeli."),
             T("Ułóż drut w rowku, a górne ramię wciśnij w otwarte wycięcie.")]
    if p.segmenty > 1:
        kroki.insert(0, T("Sklej segmenty; klin w złączu ustala kąt."))
    if zagniezdzone(p):
        kroki.append(T("Najpierw druty anteny wewnętrznej, potem zewnętrznej.") if p.na_rurze else
                     T("Najpierw gotowa antena wewnętrzna z kablem, potem wsuń ją w zewnętrzny walec. "
                     "Dolne druty zewnętrznej przechodzą przez oba walce i ustalają ich położenie."))
    return kroki


def _kroki_krzywej(p):
    reflektor = 0.75 * obl.dlugosc_fali(p.pasma[0].dol)
    blacha = (T("Wytnij reflektor z blachy, średnica co najmniej {0:.0f} mm (ok. 0,75 najdłuższej fali). To zasada praktyczna: model liczy reflektor nieskończony.").format(reflektor))
    if p.topologia == obl.HELISA:
        return [blacha, T("Złóż dwie płyty na krzyż i wsuń je w stopę. Stopę przykręć przez reflektor do podstawy."),
                T("Nawiń drut na wałku o średnicy trochę mniejszej od podanej i wkręć go w wycięcia płyt od góry.")]
    kroki = [T("Wciśnij druty w rowki tarczy, zaczynając od środka, i przełóż początki przez otwory przy osi.")]
    return kroki + ([blacha, T("Tarczę przykręć na słupkach do reflektora.")] if p.krzywa.reflektor else [])


# --- Pomiar z analizatora ------------------------------------------------

def wczytaj_s1p(plik):
    """Touchstone S1P, np. z NanoVNA. Zwraca [(f w MHz, SWR)]."""
    mnoznik, uklad, punkty = 1e3, "MA", []
    with open(plik, encoding="utf-8", errors="replace") as f:
        for wiersz in f:
            wiersz = wiersz.split("!")[0].strip()
            if wiersz.startswith("#"):
                opcje = wiersz[1:].upper().split()
                mnoznik = next((m for n, m in (("GHZ", 1e3), ("MHZ", 1), ("KHZ", 1e-3), ("HZ", 1e-6)) if n in opcje), 1e3)
                uklad = next((u for u in ("RI", "DB", "MA") if u in opcje), "MA")
            elif wiersz:
                fr, a, b = (float(x) for x in wiersz.split()[:3])
                modul = {"RI": (a * a + b * b) ** 0.5, "DB": 10 ** (a / 20), "MA": a}[uklad]
                if modul >= 1:
                    raise ValueError(T("|S11| = {0:.3f} przy {1:.0f} MHz. Antena bierna tyle nie odbija: powtórz kalibrację w płaszczyźnie wejścia anteny.").format(modul, fr * mnoznik))
                punkty.append((fr * mnoznik, (1 + modul) / (1 - modul)))
    if len(punkty) < 3:
        raise ValueError(T("Plik nie zawiera pomiaru S11."))
    return punkty


def przesuniecie(pomiar, skan, pasmo):
    """O ile (mnożnik) pomiar leży wyżej od modelu, z dopasowania całych krzywych SWR.

    Szeroka antena ma dwa rezonanse, więc samo najniższe SWR wskazywałoby raz jeden, raz drugi.
    """
    f_p, s_p = (np.array(k) for k in zip(*sorted(pomiar)))
    f_m = np.array([f for f, _ in skan])
    s_m = np.array([min(w.swr, 1e6) for _, w in skan])
    # Trochę poza pasmem, bo w wąskim paśmie krzywa jest zbyt płaska, żeby pokazać przesunięcie.
    probki = np.linspace(pasmo.dol - 0.03 * pasmo.f, pasmo.gora + 0.03 * pasmo.f, 80)

    def niezgodnosc(k):
        if probki[0] * k < f_p[0] or probki[-1] * k > f_p[-1]:
            return 1e9
        # Odbicie zamiast SWR, bo wielkie SWR poza pasmem zagłuszyłoby kształt w paśmie.
        zmierzone, model = (np.interp(probki * a, f, (s - 1) / (s + 1)) for a, f, s in ((k, f_p, s_p), (1, f_m, s_m)))
        return float(((zmierzone - model) ** 2).mean())
    mnozniki = np.arange(0.8, 1.2, 0.002)
    bledy = [niezgodnosc(k) for k in mnozniki]
    if min(bledy) >= 1e9:
        raise ValueError(T("Pomiar obejmuje za wąski zakres. Zmierz całe pasmo z zapasem 15% z każdej strony."))
    return float(mnozniki[int(np.argmin(bledy))])
