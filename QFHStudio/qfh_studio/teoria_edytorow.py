"""Teoria i wzory anten z osobnych edytorów: QFH, helisy i Wi-Fi. Ten sam układ strony co w pozostałych. Bez FreeCAD-a."""

from math import hypot, pi, radians, tan

from . import druty, krzywe, obliczenia as obl, wifi
from .konstrukcje import teoria
from .konstrukcje.podstawy import Wzor
from .konstrukcje.zlacza import LINIE_75, domyslna_linia

KABEL, LINIA = 50.0, 75.0


# --- QFH i helisa --------------------------------------------------------

def strona_qfh(p, wyniki=()):
    """Przy dwóch antenach jedna w drugiej strony stoją pod sobą, bo każda ma własne wymiary."""
    strony = []
    for i, b in enumerate(p.pasma):
        warunki = f"Pasmo {b.dol:g}-{b.gora:g} MHz, środek {b.f:g} MHz, drut Ø {p.drut:g} mm."
        wynik = wyniki[i] if i < len(wyniki) else None
        budowa = _strona_helisy if p.topologia == obl.HELISA else _strona_petli
        strony.append(budowa(p, b, warunki, wynik))
    return "<hr>".join(strony)


def _strona_petli(p, b, warunki, wynik):
    opis = ("Dwie skręcone pętle, każda o obwodzie ok. jednej fali. Większa jest trochę za długa, mniejsza za krótka, więc ich prądy różnią się w fazie o ok. 90° "
            "i razem dają polaryzację kołową z całego nieba. Zasilanie jest u góry, a kabel biegnie osią w dół.")
    dopasowanie = ("Wprost, 50 Ω: przy przesunięciu faz ±45° reaktancje obu pętli znoszą się nawzajem. Kabel w osi leży w płaszczyźnie symetrii obu pętli.", [])
    return teoria.zloz(obl.NAZWY_ANTEN[p.topologia], opis, warunki, _wzory_petli(p, b), "Kalkulator jest wzorem empirycznym i służy tylko jako punkt startowy.",
                       _petle_po_strojeniu(p, b) if wynik else None, dopasowanie if wynik else None, _wyniki_kolowe(wynik, b))


def _wymiary_petli(petle):
    """Obwody, średnica i wysokości jednej pary pętli."""
    d = 2 * petle.promien
    obwody = [2 * (d + hypot(h, petle.droga_w_poziomie)) for h in (petle.duza, petle.mala)]
    return {"L1": obwody[0], "L2": obwody[1], "D": d, "H1": petle.duza, "H2": petle.mala}


def _wzory_petli(p, b):
    lam = obl.dlugosc_fali(b.f)
    srednia, roznica = obl.wspolczynniki_kalkulatora(b.f, p.drut, p.promien_giecia)
    m = _wymiary_petli(obl.petle_z_wspolczynnikow(b.f, srednia, roznica, p.smuklosc, p.skret))
    wzory = [_dlugosc_fali(b.f)]
    for znak, symbol, nazwa in ((1, "L1", "obwód dużej pętli"), (-1, "L2", "obwód małej pętli")):
        k = srednia * (1 + znak * roznica)
        wzory.append(Wzor(symbol, nazwa, f"{symbol} = k · λ", f"{k:.3f} · {lam:.1f}", m[symbol], "mm", "coppens", symbol))
    wzory.append(Wzor("D", "średnica walca w osi drutu", "D = (L1 + L2) / 4 / (1 + √(1/s² + (πN)²))", f"s = D/H = {p.smuklosc:.2f}, skręt N = {p.skret:.2f} obrotu",
                      m["D"], "mm", "kilgus", "D"))
    for symbol, obwod, nazwa in (("H1", "L1", "wysokość dużej pętli"), ("H2", "L2", "wysokość małej pętli")):
        wzory.append(Wzor(symbol, nazwa, f"{symbol} = √(({obwod}/2 - D)² - (πDN)²)", f"{obwod} = {m[obwod]:.1f}, D = {m['D']:.1f}", m[symbol], "mm", "kilgus", symbol))
    return wzory


def _petle_po_strojeniu(p, b):
    return _wymiary_petli(obl.petle_w_powietrzu(p, b))


def _strona_helisy(p, b, warunki, wynik):
    opis = ("Drut zwinięty w spiralę o obwodzie ok. jednej fali nad reflektorem. Fala biegnie wzdłuż zwojów i promieniuje do przodu, z polaryzacją kołową zgodną z kierunkiem nawinięcia.")
    zalozenia = "Wzory Krausa obowiązują dla pochylenia 12-15° i więcej niż 3 zwojów. Kierunkowość z nich bywa o 2-4 dB za duża."
    h = krzywe.helisa(p)
    w = {"C": 2 * pi * h.r_dol, "D": 2 * h.r_dol, "S": h.skok, "G": None} if wynik else None
    if w:
        w["G"] = _srodek(wynik, b).zysk_zgodny
    return teoria.zloz(obl.NAZWY_ANTEN[p.topologia], opis, warunki, _wzory_helisy(p, b), zalozenia, w,
                       _dopasowanie_helisy(p, b) if wynik else None, _wyniki_kolowe(wynik, b))


def _wzory_helisy(p, b):
    lam, k = obl.dlugosc_fali(b.f), p.krzywa
    start = krzywe.Krzywa()
    s = krzywe.szacunek_krausa(start.obwod, start.kat, k.zwoje)
    skok = start.obwod * tan(radians(start.kat))
    return [_dlugosc_fali(b.f),
            Wzor("C", "obwód zwoju", "C = c · λ", f"{start.obwod:g} · {lam:.1f}", start.obwod * lam, "mm", "kraus", "C"),
            Wzor("D", "średnica w osi drutu", "D = C / π", f"{start.obwod * lam:.1f} / π", start.obwod * lam / pi, "mm", "kraus", "D"),
            Wzor("S", "skok zwoju", "S = C · tan α", f"{start.obwod * lam:.1f} · tan {start.kat:g}°", skok * lam, "mm", "kraus", "S"),
            Wzor("R", "opór wejściowy", "R = 140 · C / λ", f"140 · {start.obwod:g}", s.opor, "Ω", "kraus"),
            Wzor("G", "kierunkowość, polaryzacja zgodna", "G = 10 log (15 · (C/λ)² · N · S/λ)", f"N = {k.zwoje:g}, S/λ = {skok:.3f}", s.kierunkowosc, "dBi", "kraus", "G"),
            Wzor("Θ", "szerokość wiązki połowy mocy", "Θ = 52 / (C/λ · √(N · S/λ))", f"C/λ = {start.obwod:g}", s.wiazka, "°", "kraus")]


def _dopasowanie_helisy(p, b):
    if p.krzywa.ramiona != 1 or abs(p.opor - druty.OPOR_ZA_LINIA_75) > 1:
        return druty.polozenie_wejsc(p)[1], []
    kabel = LINIE_75[domyslna_linia(b.f)]
    lam = obl.dlugosc_fali(b.f)
    wzory = [Wzor("R", "opór anteny, przy którym gniazdo widzi 50 Ω", "R = Zt² / Z0", "75² / 50", LINIA ** 2 / KABEL, "Ω", "linia"),
             Wzor("lt", "długość ekranowanej części linii", "lt = VF · λ / 4", f"{kabel.vf:g} · {lam:.1f} / 4", kabel.vf * lam / 4, "mm", "linia")]
    return f"Linia λ/4 z kabla {kabel.nazwa} (75 Ω) między gniazdem a początkiem drutu. SWR liczymy względem {p.opor:g} Ω, czyli tego, co ta linia zamienia na 50 Ω.", wzory


def _srodek(wynik, b):
    return min(wynik.w_oknach and wynik.skan, key=lambda x: abs(x[0] - b.f))[1]


def _wyniki_kolowe(wynik, b):
    if not wynik:
        return ()
    s, najgorszy = _srodek(wynik, b), max(w.swr for w in wynik.w_oknach)
    return [("SWR w wymaganym paśmie", f"do {min(najgorszy, 99):.2f}"), ("Impedancja w środku pasma", f"{teoria.zespolona(s.impedancja)} Ω"),
            ("Zysk w osi, polaryzacja zgodna", f"{s.zysk_zgodny:.1f} dBic"), ("Współczynnik osiowy AR", f"{s.osiowosc:.1f} dB"),
            ("Zmiana odbicia na gęstszej siatce", f"{wynik.zbieznosc.odbicie:.3f}, wynik {'zbieżny' if wynik.zbieznosc.dobra else 'niepewny'}")]


def _dlugosc_fali(f):
    return Wzor("λ", "długość fali", "λ = 299792,458 / f", f"299792,458 / {f:g}", obl.dlugosc_fali(f), "mm", "fala")


# --- Wi-Fi ---------------------------------------------------------------

OPISY_WIFI = {
    wifi.MONOPOL: "Pionowy drut ćwierćfalowy nad czterema przeciwwagami. Przeciwwagi zastępują drugą połowę dipola, a pochylone w dół podnoszą opór z ok. 25-35 do ok. 50 Ω.",
    wifi.DIPOL: "Pionowy dipol półfalowy, w którym dolnym ramieniem jest metalowa tuleja nasunięta na kabel. Tuleja otwarta u dołu zatrzymuje prąd płynący po ekranie.",
    wifi.BIQUAD: "Dwie pętle o obwodzie jednej fali przed blachą.",
    wifi.KOLINEARNA: "Dwa odcinki promieniujące jeden nad drugim. Zwarta pętla między nimi odwraca fazę, dzięki czemu oba prądy płyną w tę samą stronę i zysk w poziomie rośnie."}
ZALOZENIA_WIFI = "Każdy koniec drutu i gniazdo mają pojemność, której proste ułamki fali nie uwzględniają. SWR zależy też od długości kabla, bo część prądu płynie po jego ekranie."


def strona_wifi(a, wyniki=None):
    wzory = [_dlugosc_fali(a.f), *_wzory_wifi(a)]
    w = {x.wymiar: getattr(a, x.wymiar) * a.fala for x in wzory if x.wymiar} if wyniki else None
    warunki = f"Pasmo {a.dol:g}-{a.gora:g} MHz, środek {a.f:g} MHz, drut Ø {a.drut:g} mm."
    return teoria.zloz(wifi.NAZWY[a.topologia], OPISY_WIFI[a.topologia], warunki, wzory, ZALOZENIA_WIFI, w,
                       ("Wprost, 50 Ω. Dopasowanie daje sam dobór długości.", []) if wyniki else None, _wyniki_wifi(a, wyniki))


def _wzory_wifi(a):
    lam = a.fala

    def ulamek(symbol, nazwa, krotnosc, rownanie, zrodlo, wymiar):
        return Wzor(symbol, nazwa, rownanie, f"{krotnosc:g} · {lam:.1f}", krotnosc * lam, "mm", zrodlo, wymiar)

    cwierc = [ulamek("l", "promiennik", 0.25, "l = λ / 4", "monopol", "promiennik")]
    if a.topologia == wifi.MONOPOL:
        return cwierc + [ulamek("p", "przeciwwaga, od osi", 0.25, "p = λ / 4", "monopol", "przeciwwaga"),
                         Wzor("R", "opór monopolu nad płaską masą", "R = 73 / 2", "73 / 2", 36.5, "Ω", "monopol")]
    if a.topologia == wifi.DIPOL:
        return cwierc + [ulamek("t", "tuleja", 0.25, "t = λ / 4", "arrl_dipol", "przeciwwaga"),
                         Wzor("R", "opór dipola półfalowego", "R = 73", "drut cienki, daleko od ziemi", 73.0, "Ω", "arrl_dipol")]
    if a.topologia == wifi.BIQUAD:
        return [ulamek("b", "bok kwadratu", 0.258, "b = 0,258 · λ", "ansof_biquad", "bok"), ulamek("h", "oś drutu nad blachą", 0.12, "h = 0,12 · λ", "ansof_biquad", "odstep")]
    return [ulamek("l1", "dolny odcinek", 0.5, "l1 = λ / 2", "andrews", "promiennik"), ulamek("s", "pętla fazująca, zwarta na końcu", 0.25, "s = λ / 4", "andrews", "petla"),
            ulamek("l2", "górny odcinek", 0.5, "l2 = λ / 2", "andrews", "gorny"), ulamek("p", "przeciwwaga, od osi", 0.25, "p = λ / 4", "monopol", "przeciwwaga")]


def _wyniki_wifi(a, wyniki):
    if not wyniki:
        return ()
    s = min(wyniki.skan, key=lambda x: abs(x[0] - a.f))[1]
    kable = [swr for _, swr in wyniki.kable]
    lista = [("SWR w paśmie", f"do {min(wyniki.swr, 99):.2f}"), ("Impedancja w środku pasma", f"{teoria.zespolona(s.impedancja)} Ω"),
             ("Największy zysk", f"{s.zysk:.1f} dBi, elewacja {s.elewacja:.0f}°"),
             ("Zmiana odbicia na gęstszej siatce", f"{wyniki.zmiana_odbicia:.3f}, wynik {'zbieżny' if wyniki.zbiezny else 'niepewny'}")]
    if kable:
        lista.insert(1, ("SWR z kablem 0,5-1,25 λ prosto w dół", f"od {min(kable):.2f} do {min(max(kable), 99):.2f}"))
    return lista
