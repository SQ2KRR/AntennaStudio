"""Okno „Teoria i wzory”: skąd jest każda liczba, co z nią zrobiła symulacja i czego model nie wie. Bez FreeCAD-a."""

import re
from html import escape

from . import nosnik
from .podstawy import ZRODLA, Wzor, fala
from .rf import swr
from .rodzina import linia_cwiercfalowa

STYL = """<style>
body{font-family:'DejaVu Sans','Noto Sans',sans-serif;font-size:13px}
h2{margin:14px 0 4px 0;font-size:18px} h3{margin:14px 0 4px 0;font-size:15px}
td,th{padding:5px 9px;border-bottom:1px solid #8a93a0} th{text-align:left} code{font-family:'DejaVu Sans Mono',monospace}
</style>"""


def przecinki(tekst):
    return re.sub(r"(?<=\d)\.(?=\d)", ",", tekst)


def _liczba(x, jednostka):
    if jednostka == "szt.":
        return f"{x:.0f}"
    miejsca = 1 if abs(x) >= 100 else 2 if abs(x) >= 1 else 4
    return f"{x:.{miejsca}f}"


def _wiersz(x, w, klucze):
    """Jeden wzór: równanie, podstawienie, wynik i to, co zostało po strojeniu."""
    wynik = f"{_liczba(x.wartosc, x.jednostka)} {x.jednostka}".strip()
    po = ""
    if x.wymiar and w and x.wymiar in w:
        zmiana = 100 * (w[x.wymiar] / x.wartosc - 1) if x.wartosc else 0.0
        po = f"<b>{_liczba(w[x.wymiar], x.jednostka)} {x.jednostka}</b>" + (f"<br>{zmiana:+.1f}%" if abs(zmiana) >= 0.05 else "<br>bez zmian")
    numer = klucze.setdefault(x.zrodlo, len(klucze) + 1)
    return (f"<tr><td><b>{escape(x.symbol)}</b><br>{escape(x.opis)}</td><td><code>{escape(x.rownanie)}</code><br>{escape(x.podstawienie)}</td>"
            f"<td><b>{wynik}</b></td><td>{po}</td><td>[{numer}]</td></tr>")


def tabela(wzory, numery, w=None):
    """`numery` ({klucz źródła: numer}) są wspólne dla całej strony, więc to samo źródło ma wszędzie ten sam numer."""
    wiersze = "".join(_wiersz(x, w, numery) for x in wzory)
    naglowek = "<tr><th>Wielkość</th><th>Wzór i podstawienie</th><th>Z teorii</th><th>Po symulacji</th><th>Źródło</th></tr>"
    return f"<table cellspacing='0' width='100%'>{naglowek}{wiersze}</table>"


def _spis_zrodel(numery):
    return "".join(f"<p>[{n}] {_zrodlo(k)}</p>" for k, n in numery.items())


def _zrodlo(klucz):
    z = ZRODLA[klucz]
    odnosnik = f" <a href='{escape(z.adres)}'>{escape(z.adres.split('/')[2])}</a>" if z.adres else ""
    return f"{escape(z.tytul)}: {escape(z.miejsce)}.{odnosnik}"


def wzory_zasilania(p, d, wynik):
    """Linia ćwierćfalowa policzona dla rezystancji, którą naprawdę ma antena."""
    if not d.zt:
        return []
    r = wynik.srodek.z.real
    uzyta = Wzor("Z0", "opór widziany przez gniazdo", "Z = Zt² / R", f"{d.zt:g}² / {r:.1f}", d.zt ** 2 / r, "Ω", "linia")
    return [*linia_cwiercfalowa(p, d, r), uzyta]


# Dlaczego metal w tym miejscu nie prowadzi prądu wzdłuż nośnika.
ZERO_POLA = {
    "pod": "Elementy są poziome i symetryczne, a nośnik leży dokładnie pod ich środkami. W tej pionowej płaszczyźnie nie ma pola elektrycznego wzdłuż nośnika, więc nie płynie w nim prąd podłużny.",
    "os": "Pętla jest zasilana w środku dolnego boku, a nośnik leży w pionowej płaszczyźnie symetrii. Nie ma tam pola elektrycznego wzdłuż nośnika, więc nie płynie w nim prąd podłużny.",
    "osemki": "P1 i P2 leżą tak samo daleko nad i pod środkiem ósemki. Dlatego na wysokości środka, czyli tam, gdzie biegną pręty, nie ma pola elektrycznego wzdłuż pręta i nie płynie w nim prąd podłużny."}
GRUBOSC = ("Zostaje grubość metalu: pole magnetyczne nie wchodzi do środka, więc indukcyjność elementów maleje, a nie rośnie. Stal zachowuje się tu jak każdy metal, "
           "bo prąd płynie przy samej powierzchni. Ten wpływ jest policzony i wymiary są do niego dobrane.")
TOLERANCJA = " Kilka milimetrów wyżej lub niżej to pole już jest: trzymaj pręty na wysokości środka z dokładnością do {:.1f} mm (λ/60)."
IZOLUJE = "Nośnik nie przewodzi, ale jest dielektrykiem. Symulacja nie uwzględnia jego przenikalności ani strat; zmierz gotową antenę. Nie zastępuj go metalem bez ponownego liczenia."
POD_OSEMKAMI = "Nośnik biegnie pod środkiem ósemek, gdzie pole wzdłuż niego jest silne. Metal dałby tam SWR ok. 3 i 3 dB mniej zysku, dlatego użyj laminatu, PVC albo drewna. Wpływ dielektryka nie jest liczony."
BEZ_NOSNIKA = "Ten projekt policzyła starsza wersja programu, która nie widziała metalowego nośnika. Kliknij „Zbuduj antenę”, żeby policzyć go na nowo."


def _nosnik(rodzina, p, w, d, wynik):
    """(opis, [klucz źródła], [Wzor], wiersze wyniku) albo None, gdy antena nie ma nośnika."""
    n = nosnik.nosnik(nosnik.Plan(rodzina, p, w, d))
    if not n:
        return None
    if not n.metalowy:
        return POD_OSEMKAMI if rodzina.UKLAD_NOSNIKA == "osemki" and not n.szpilka else IZOLUJE, [], [], []
    bez, s = wynik.bez_nosnika, wynik.srodek
    if not bez:
        return BEZ_NOSNIKA, [], [], []
    opis = f"{ZERO_POLA[rodzina.UKLAD_NOSNIKA]} {GRUBOSC}"
    if rodzina.UKLAD_NOSNIKA == "osemki":
        opis += TOLERANCJA.format(fala(p["f"]) / 60)
    rownanie = ("r = Ø / 2", f"{n.szer:g} / 2") if n.okragly else ("r = 0,58 · √(a · b)", f"0,58 · √({n.szer:g} · {n.wys:g})")
    wzory = [Wzor("r", "promień walca o tym samym wpływie", *rownanie, n.promien_zastepczy, "mm", "walec")]
    zrodla = ["vk2ku"] if rodzina.UKLAD_NOSNIKA == "pod" else ["plaszczyzna_h", "vk2ku"]
    return opis, zrodla, wzory, [("Antena w środku pasma, te same druty bez nośnika", f"{zespolona(bez.z)} Ω, SWR {swr(bez.z_gniazda):.2f}, {bez.zysk:.1f} dBi"),
                                 ("Z nośnikiem, tak jak w modelu", f"{zespolona(s.z)} Ω, SWR {s.swr:.2f}, {s.zysk:.1f} dBi")]


def strona(rodzina, p, w=None, d=None, wynik=None):
    """Treść okna dla konstrukcji z tego pakietu. Przed obliczeniem pokazuje samą teorię."""
    warunki = f"Pasmo {p['dol']:g}-{p['gora']:g} MHz, środek {p['f']:g} MHz, przewodnik Ø {p['drut']:g} mm."
    if not wynik:
        return zloz(rodzina.NAZWA, rodzina.OPIS, warunki, rodzina.wzory(p), rodzina.ZALOZENIA)
    opis = f"{d.nazwa}. Antena w środku pasma ma {zespolona(wynik.srodek.z)} Ω."
    return zloz(rodzina.NAZWA, rodzina.OPIS, warunki, rodzina.wzory(p), rodzina.ZALOZENIA, w, (opis, wzory_zasilania(p, d, wynik)), _wyniki(wynik),
                _nosnik(rodzina, p, w, d, wynik))


def zloz(nazwa, opis, warunki, wzory, zalozenia, w=None, dopasowanie=None, wyniki=(), nosnik_anteny=None):
    """Wspólny układ strony: wymiary, dopasowanie, wynik, zastrzeżenia, źródła.

    `dopasowanie`: (zdanie, [Wzor]), `wyniki`: [(nazwa, wartość)], `nosnik_anteny`: wynik `_nosnik`.
    """
    numery = {}
    tresc = [STYL, f"<h2>{escape(nazwa)}</h2>", f"<p>{escape(opis)}</p>", f"<p>{escape(warunki)}</p>",
             "<h3>Skąd są wymiary</h3>", tabela(wzory, numery, w)]
    if dopasowanie:
        zdanie, wzory_linii = dopasowanie
        tresc += ["<h3>Dopasowanie do 50 Ω</h3>", f"<p>{escape(zdanie)}</p>", tabela(wzory_linii, numery) if wzory_linii else ""]
    if nosnik_anteny:
        zdanie, zrodla, wzory_nosnika, wiersze = nosnik_anteny
        odsylacze = " ".join(f"[{numery.setdefault(z, len(numery) + 1)}]" for z in zrodla)
        tresc += ["<h3>Wpływ nośnika na antenę</h3>", f"<p>{escape(zdanie)} {odsylacze}</p>", tabela(wzory_nosnika, numery) if wzory_nosnika else "", _pary(wiersze)]
    if wyniki:
        tresc.append(f"<h3>Wynik symulacji</h3>{_pary(wyniki)}")
    else:
        tresc.append("<p>Kliknij „Zbuduj antenę”, a obok teorii pojawią się wymiary po symulacji.</p>")
    tresc += ["<h3>Dlaczego symulacja zmienia wzory</h3>", f"<p>{escape(DLACZEGO)}</p>", "<h3>Czego model nie obejmuje</h3>",
              f"<p>{escape(zalozenia)} {escape(ZASTRZEZENIA)}</p>", "<h3>Źródła</h3>"]
    # Źródła zostają bez zmian, bo kropka oddziela tam numery rozdziałów.
    return przecinki_w_tekscie("".join(tresc)) + _spis_zrodel(numery)


def _pary(wiersze):
    if not wiersze:
        return ""
    return "<table cellspacing='0'>" + "".join(f"<tr><td>{escape(a)}</td><td><b>{escape(c)}</b></td></tr>" for a, c in wiersze) + "</table>"


def przecinki_w_tekscie(html):
    """Przecinek dziesiętny wszędzie poza znacznikami, bo w nich są adresy i rozmiary."""
    return "".join(c if c.startswith("<") else przecinki(c) for c in re.split(r"(<[^>]*>)", html))


def zespolona(z):
    return f"{z.real:.0f} {'+' if z.imag >= 0 else '-'} j{abs(z.imag):.0f}"


DLACZEGO = ("Wzory z literatury powstały dla konkretnej średnicy przewodu i jednej częstotliwości. Grubszy pręt rezonuje przy innej długości, "
            "a sąsiednie elementy się rozstrajają. Program liczy prądy w tych samych drutach metodą momentów (R. F. Harrington, 1968) "
            "i przesuwa tylko kilka wymiarów, tak żeby w całym paśmie zmieścić się w celu SWR.")
ZASTRZEZENIA = ("Model nie widzi też plastiku uchwytów, śrub, strat w metalu, masztu ani kabla. Plastik zwykle obniża rezonans, "
                "dlatego ostatni krok to pomiar i „Skala wykonania”.")


def _wyniki(o):
    s = o.srodek
    wiersze = [("SWR w paśmie", f"do {o.swr:.2f}" if o.swr < 99 else "ponad 99"), ("Zysk w środku pasma", f"{s.zysk:.1f} dBi ({s.zysk - 2.15:.1f} dBd)"), ("Zysk realizowany (niedopasowanie 50 Ω, bez strat materiałowych)", f"{s.zysk_realizowany:.2f} dBi")]
    if s.tyl == s.tyl and s.przod_tyl > 0.5:
        wiersze.append(("Przód do tyłu", f"{s.przod_tyl:.0f} dB"))
    if s.ar == s.ar:
        wiersze.append(("Współczynnik osiowy", f"{s.ar:.1f} dB"))
    wiersze.append(("Zmiana odbicia na gęstszej siatce", f"{o.zmiana_odbicia:.3f}, " + ("wynik zbieżny" if o.zbiezny else "wynik niepewny")))
    return wiersze


def ocena(o, cel):
    """(znak, zdanie, poziom) do komunikatu."""
    if not o.zbiezny:
        return "▲", (f"SWR do {min(o.swr, 99):.2f}, ale reaktancja wibratora zależy tu od gęstości siatki. "
                     "Zostaw wibratorowi po kilka milimetrów zapasu i przytnij go według pomiaru"), "uwaga"
    if o.swr <= cel:
        return "●", f"SWR do {o.swr:.2f} w całym paśmie, cel {cel:g}", "ok"
    if o.srodek.swr <= cel:
        return "▲", f"SWR w środku {o.srodek.swr:.2f}, na brzegach do {min(o.swr, 99):.2f}: pasmo jest szersze, niż ta antena obejmie", "uwaga"
    return "▲", f"SWR do {min(o.swr, 99):.2f}, cel {cel:g} niespełniony", "uwaga"
