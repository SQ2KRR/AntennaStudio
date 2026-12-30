"""Teoria i wzory anten z osobnych edytorów: QFH, helisy i Wi-Fi. Ten sam układ strony co w pozostałych. Bez FreeCAD-a."""
from qfh_studio.jezyk import T

from math import hypot, pi, radians, tan

from . import druty, krzywe, obliczenia as obl, wifi
from .konstrukcje import teoria, literatura
from .konstrukcje.podstawy import Wzor
from .konstrukcje.zlacza import LINIE_75, domyslna_linia

KABEL, LINIA = 50.0, 75.0


# --- QFH i helisa --------------------------------------------------------

def strona_qfh(p, wyniki=()):
    """Przy dwóch antenach jedna w drugiej strony stoją pod sobą, bo każda ma własne wymiary."""
    strony = []
    for i, b in enumerate(p.pasma):
        warunki = T("Pasmo {0:g}-{1:g} MHz, środek {2:g} MHz, drut Ø {3:g} mm.").format(b.dol, b.gora, b.f, p.drut)
        wynik = wyniki[i] if i < len(wyniki) else None
        budowa = {obl.HELISA: _strona_helisy, obl.SPIRALA: _strona_spirali, obl.KEEN: _strona_keena}.get(p.topologia, _strona_petli)
        strony.append(budowa(p, b, warunki, wynik))
    klucz = p.topologia
    tresc = "<hr>".join(strony) + literatura.strona(klucz)
    if len(p.pasma) > 1:
        tresc += literatura.strona("qfh_podwojna")
    return tresc


def _strona_keena(p, b, warunki, wynik):
    m = obl.petle_w_powietrzu(p, b)
    lam = obl.dlugosc_fali(b.f)
    dl = b.dlugosc or 1.0
    wzory = [_dlugosc_fali(b.f),
             Wzor("L", T("długość ramienia bez korekty gięcia"), "L = 0,75 · k · λ", f"k = {dl:.4f}", 0.75 * dl * lam, "mm", "keen_roboczy"),
             Wzor("D", T("średnica walca"), "D = (D/H) · H", f"D/H = {p.smuklosc:.3f}", 2*m.promien, "mm", "keen_roboczy"),
             Wzor("H", T("wysokość ramienia"), "L = D/2 + √(H² + (πD/2)²)", T("rozwiązanie równania dla D/H"), m.duza, "mm", "keen_roboczy")]
    return teoria.zloz(obl.NAZWY_ANTEN[p.topologia], T("Cztery ramiona o jednakowej długości. To nie klasyczna QFH z dwiema nierównymi pętlami."),
                       warunki, wzory, T("Wzór pasma Keena i zakres stosowalności nie zostały niezależnie potwierdzone z pełnego tekstu. Wariant eksperymentalny."),
                       wyniki=_wyniki_kolowe(wynik, b))


def _strona_spirali(p, b, warunki, wynik):
    m = krzywe.spirala(p)
    logarytmiczna = m.rodzaj == krzywe.LOGARYTMICZNA
    wzory = [_dlugosc_fali(b.f),
             Wzor("r1", T("promień wewnętrzny"), "r1 = d_wewn · λ_min / 2", f"d_wewn = {p.krzywa.srednica_wewn:.4f}", m.r_wewn, "mm", "spirala_geo"),
             Wzor("r2", T("promień zewnętrzny"), "r2 = max(c_zewn · λ_max / 2π, 1,5 r1)", f"c_zewn = {p.krzywa.obwod_zewn:.4f}", m.r_zewn, "mm", "spirala_geo"),
             Wzor("b", T("wzrost promienia"), "b = ln(r2/r1)/(2πN)" if logarytmiczna else "b = (r2-r1)/(2πN)", f"N = {m.zwoje:g}", m.wzrost, "" if logarytmiczna else "mm/rad", "spirala_geo"),
             Wzor("L", T("długość ramienia"), "L = ∫ √(r²+(dr/dφ)²) dφ", f"φ = 0…{2*pi*m.zwoje:.3f}", m.dlugosc, "mm", "spirala_geo")]
    return teoria.zloz(obl.NAZWY_ANTEN[p.topologia], T("Spirala {0}, ramion: {1}. ").format(m.rodzaj, m.ramiona) + ("r = r1 · exp(bφ)." if logarytmiczna else "r = r1 + bφ."),
                       warunki, wzory, T("Drutowa spirala nie jest samokomplementarną spiralą drukowaną. Rzeczywisty balun, podłoże i reflektor wymagają walidacji."),
                       wyniki=_wyniki_kolowe(wynik, b))


def _strona_petli(p, b, warunki, wynik):
    opis = (T("Dwie skręcone pętle, każda o obwodzie ok. jednej fali. Większa jest trochę za długa, mniejsza za krótka, więc ich prądy różnią się w fazie o ok. 90° "
            "co może dać polaryzację kołową w szerokim zakresie elewacji. Zasilanie jest u góry, a kabel biegnie osią w dół."))
    dopasowanie = (T("Wprost, 50 Ω: docelowo reaktancje obu pętli częściowo się znoszą. Rzeczywista faza, dopasowanie i prądy wspólne wymagają weryfikacji."), [])
    return teoria.zloz(obl.NAZWY_ANTEN[p.topologia], opis, warunki, _wzory_petli(p, b), T("Kalkulator jest wzorem empirycznym i służy tylko jako punkt startowy."),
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
    for znak, symbol, nazwa in ((1, "L1", T("obwód dużej pętli")), (-1, "L2", T("obwód małej pętli"))):
        k = srednia * (1 + znak * roznica)
        wzory.append(Wzor(symbol, nazwa, f"{symbol} = k · λ", f"{k:.3f} · {lam:.1f}", m[symbol], "mm", "coppens", symbol))
    wzory.append(Wzor("D", T("średnica walca w osi drutu"), "D = (L1 + L2) / 4 / (1 + √(1/s² + (πN)²))", T("s = D/H = {0:.2f}, skręt N = {1:.2f} obrotu").format(p.smuklosc, p.skret),
                      m["D"], "mm", "kilgus", "D"))
    for symbol, obwod, nazwa in (("H1", "L1", T("wysokość dużej pętli")), ("H2", "L2", T("wysokość małej pętli"))):
        wzory.append(Wzor(symbol, nazwa, f"{symbol} = √(({obwod}/2 - D)² - (πDN)²)", f"{obwod} = {m[obwod]:.1f}, D = {m['D']:.1f}", m[symbol], "mm", "kilgus", symbol))
    return wzory


def _petle_po_strojeniu(p, b):
    return _wymiary_petli(obl.petle_w_powietrzu(p, b))


def _strona_helisy(p, b, warunki, wynik):
    opis = (T("Drut zwinięty w spiralę o obwodzie ok. jednej fali nad reflektorem. Fala biegnie wzdłuż zwojów i promieniuje do przodu, z polaryzacją kołową zgodną z kierunkiem nawinięcia."))
    zalozenia = T("Wzory Krausa dotyczą pojedynczej helisy walcowej, pochylenia 12-15° i więcej niż 3 zwojów. Kierunkowość jest oszacowaniem.")
    k = p.krzywa
    szacunek = krzywe.szacunek_krausa(k.obwod, k.kat, k.zwoje, k.ramiona, k.stozek)
    if szacunek.poza_zakresem:
        zalozenia += T(" Poza zakresem: ") + "; ".join(szacunek.poza_zakresem) + T(". Nie stosujemy wzorów zysku i impedancji.")
    h = krzywe.helisa(p)
    w = {"C": 2 * pi * h.r_dol, "D": 2 * h.r_dol, "S": h.skok, "G": None} if wynik else None
    if w:
        w["G"] = _srodek(wynik, b).zysk_zgodny
    return teoria.zloz(obl.NAZWY_ANTEN[p.topologia], opis, warunki, _wzory_helisy(p, b), zalozenia, w,
                       _dopasowanie_helisy(p, b) if wynik else None, _wyniki_kolowe(wynik, b)) + literatura.porownanie_helisy(
                           b.f, 2*h.r_dol, h.skok, k.zwoje, p.drut, k.ramiona, k.stozek)


def _wzory_helisy(p, b):
    lam, k = obl.dlugosc_fali(b.f), p.krzywa
    start = k
    s = krzywe.szacunek_krausa(k.obwod, k.kat, k.zwoje, k.ramiona, k.stozek)
    skok = start.obwod * tan(radians(start.kat))
    geometria = [_dlugosc_fali(b.f),
            Wzor("C", T("obwód zwoju"), "C = c · λ", f"{start.obwod:g} · {lam:.1f}", start.obwod * lam, "mm", "kraus", "C"),
            Wzor("D", T("średnica w osi drutu"), "D = C / π", f"{start.obwod * lam:.1f} / π", start.obwod * lam / pi, "mm", "kraus", "D"),
            Wzor("S", T("skok zwoju"), "S = C · tan α", f"{start.obwod * lam:.1f} · tan {start.kat:g}°", skok * lam, "mm", "kraus", "S")]
    if s.poza_zakresem:
        return geometria
    return geometria + [Wzor("R", T("opór wejściowy"), "R = 140 · C / λ", f"140 · {start.obwod:g}", s.opor, "Ω", "kraus"),
            Wzor("G", T("kierunkowość, polaryzacja zgodna"), "G = 10 log (15 · (C/λ)² · N · S/λ)", f"N = {k.zwoje:g}, S/λ = {skok:.3f}", s.kierunkowosc, "dBi", "kraus", "G"),
            Wzor("Θ", T("szerokość wiązki połowy mocy"), "Θ = 52 / (C/λ · √(N · S/λ))", f"C/λ = {start.obwod:g}", s.wiazka, "°", "kraus")]


def _dopasowanie_helisy(p, b):
    if p.krzywa.ramiona != 1 or abs(p.opor - druty.OPOR_ZA_LINIA_75) > 1:
        return druty.polozenie_wejsc(p)[1], []
    kabel = LINIE_75[domyslna_linia(b.f)]
    lam = obl.dlugosc_fali(b.f)
    wzory = [Wzor("R", T("opór anteny, przy którym gniazdo widzi 50 Ω"), "R = Zt² / Z0", "75² / 50", LINIA ** 2 / KABEL, "Ω", "linia"),
             Wzor("lt", T("długość ekranowanej części linii"), "lt = VF · λ / 4", f"{kabel.vf:g} · {lam:.1f} / 4", kabel.vf * lam / 4, "mm", "linia")]
    return T("Linia λ/4 z kabla {0} (75 Ω) między gniazdem a początkiem drutu. SWR liczymy względem {1:g} Ω, czyli tego, co ta linia zamienia na 50 Ω.").format(T(kabel.nazwa), p.opor), wzory


def _srodek(wynik, b):
    return min(wynik.w_oknach and wynik.skan, key=lambda x: abs(x[0] - b.f))[1]


def _wyniki_kolowe(wynik, b):
    if not wynik:
        return ()
    s, najgorszy = _srodek(wynik, b), max(w.swr for w in wynik.w_oknach)
    return [(T("SWR w wymaganym paśmie"), T("do {0:.2f}").format(min(najgorszy, 99))), (T("Impedancja w środku pasma"), f"{teoria.zespolona(s.impedancja)} Ω"),
            (T("Zysk w osi, polaryzacja zgodna"), f"{s.zysk_zgodny:.1f} dBic"), (T("Współczynnik osiowy AR"), f"{s.osiowosc:.1f} dB"),
            (T("Zmiana odbicia na gęstszej siatce"), T("{0:.3f}, wynik {1}").format(wynik.zbieznosc.odbicie, T('zbieżny') if wynik.zbieznosc.dobra else T('niepewny')))]


def _dlugosc_fali(f):
    return Wzor("λ", T("długość fali"), "λ = 299792,458 / f", f"299792,458 / {f:g}", obl.dlugosc_fali(f), "mm", "fala")


# --- Wi-Fi ---------------------------------------------------------------

OPISY_WIFI = {
    wifi.MONOPOL: T("Pionowy drut ćwierćfalowy nad czterema przeciwwagami. Przeciwwagi zastępują drugą połowę dipola, a pochylone w dół podnoszą opór z ok. 25-35 do ok. 50 Ω."),
    wifi.DIPOL: T("Pionowy dipol półfalowy, w którym dolnym ramieniem jest metalowa tuleja nasunięta na kabel. Tuleja otwarta u dołu zatrzymuje prąd płynący po ekranie."),
    wifi.BIQUAD: T("Dwie pętle o obwodzie jednej fali przed blachą."),
    wifi.KOLINEARNA: T("Dwa odcinki promieniujące jeden nad drugim. Zwarta pętla między nimi odwraca fazę, dzięki czemu oba prądy płyną w tę samą stronę i zysk w poziomie rośnie.")}
ZALOZENIA_WIFI = T("Każdy koniec drutu i gniazdo mają pojemność, której proste ułamki fali nie uwzględniają. SWR zależy też od długości kabla, bo część prądu płynie po jego ekranie.")


def strona_wifi(a, wyniki=None):
    wzory = [_dlugosc_fali(a.f), *_wzory_wifi(a)]
    w = {x.wymiar: getattr(a, x.wymiar) * a.fala for x in wzory if x.wymiar} if wyniki else None
    warunki = T("Pasmo {0:g}-{1:g} MHz, środek {2:g} MHz, drut Ø {3:g} mm.").format(a.dol, a.gora, a.f, a.drut)
    return teoria.zloz(wifi.NAZWY[a.topologia], OPISY_WIFI[a.topologia], warunki, wzory, ZALOZENIA_WIFI, w,
                       (T("Wprost, 50 Ω. Dopasowanie daje sam dobór długości."), []) if wyniki else None, _wyniki_wifi(a, wyniki)) + literatura.strona(
                           {"monopol": "monopol_wifi", "dipol": "dipol_wifi"}.get(a.topologia, a.topologia), a.f,
                           {"bok": a.bok * a.fala, "h": a.odstep * a.fala} if a.topologia == wifi.BIQUAD else None)


def _wzory_wifi(a):
    lam = a.fala

    def ulamek(symbol, nazwa, krotnosc, rownanie, zrodlo, wymiar):
        return Wzor(symbol, nazwa, rownanie, f"{krotnosc:g} · {lam:.1f}", krotnosc * lam, "mm", zrodlo, wymiar)

    cwierc = [ulamek("l", T("promiennik"), 0.25, "l = λ / 4", "monopol", "promiennik")]
    if a.topologia == wifi.MONOPOL:
        return cwierc + [ulamek("p", T("przeciwwaga, od osi"), 0.25, "p = λ / 4", "monopol", "przeciwwaga"),
                         Wzor("R", T("opór monopolu nad płaską masą"), "R = 73 / 2", "73 / 2", 36.5, "Ω", "monopol")]
    if a.topologia == wifi.DIPOL:
        return cwierc + [ulamek("t", T("tuleja"), 0.25, "t = λ / 4", "arrl_dipol", "przeciwwaga"),
                         Wzor("R", T("opór dipola półfalowego"), "R = 73", T("drut cienki, daleko od ziemi"), 73.0, "Ω", "arrl_dipol")]
    if a.topologia == wifi.BIQUAD:
        return [ulamek("b", T("bok kwadratu"), 0.258, "b = 0,258 · λ", "ansof_biquad", "bok"), ulamek("h", T("oś drutu nad blachą"), 0.12, "h = 0,12 · λ", "ansof_biquad", "odstep")]
    return [ulamek("l1", T("dolny odcinek"), 0.5, "l1 = λ / 2", "andrews", "promiennik"), ulamek("s", T("pętla fazująca, zwarta na końcu"), 0.25, "s = λ / 4", "andrews", "petla"),
            ulamek("l2", T("górny odcinek"), 0.5, "l2 = λ / 2", "andrews", "gorny"), ulamek("p", T("przeciwwaga, od osi"), 0.25, "p = λ / 4", "monopol", "przeciwwaga")]


def _wyniki_wifi(a, wyniki):
    if not wyniki:
        return ()
    s = min(wyniki.skan, key=lambda x: abs(x[0] - a.f))[1]
    kable = [swr for _, swr in wyniki.kable]
    lista = [(T("SWR w paśmie"), T("do {0:.2f}").format(min(wyniki.swr, 99))), (T("Impedancja w środku pasma"), f"{teoria.zespolona(s.impedancja)} Ω"),
             (T("Największy zysk"), T("{0:.1f} dBi, elewacja {1:.0f}°").format(s.zysk, s.elewacja)),
             (T("Zmiana odbicia na gęstszej siatce"), T("{0:.3f}, wynik {1}").format(wyniki.zmiana_odbicia, T('zbieżny') if wyniki.zbiezny else T('niepewny')))]
    if kable:
        lista.insert(1, (T("SWR z kablem 0,5-1,25 λ prosto w dół"), T("od {0:.2f} do {1:.2f}").format(min(kable), min(max(kable), 99))))
    return lista
