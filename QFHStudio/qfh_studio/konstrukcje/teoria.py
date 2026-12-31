"""Okno „Teoria i wzory”: skąd jest każda liczba, co z nią zrobiła symulacja i czego model nie wie. Bez FreeCAD-a."""
from qfh_studio.jezyk import T, znak

import re
from html import escape

from . import nosnik, literatura
from .podstawy import ZRODLA, Wzor, fala
from .rf import swr
from .rodzina import linia_cwiercfalowa

STYL = """<style>
body{font-family:'DejaVu Sans','Noto Sans',sans-serif;font-size:13px}
h2{margin:14px 0 4px 0;font-size:18px} h3{margin:14px 0 4px 0;font-size:15px}
td,th{padding:5px 9px;border-bottom:1px solid #8a93a0} th{text-align:left} code{font-family:'DejaVu Sans Mono',monospace}
</style>"""


def przecinki(tekst):
    return re.sub(r"(?<=\d)[.,](?=\d)", znak(), tekst)


def _liczba(x, jednostka):
    if jednostka == "szt.":
        return f"{x:.0f}"
    miejsca = 1 if abs(x) >= 100 else 2 if abs(x) >= 1 else 4
    return f"{x:.{miejsca}f}"


def _wiersz(x, w, klucze):
    """Jeden wzór: równanie, podstawienie, wynik i to, co zostało po strojeniu."""
    wynik = f"{_liczba(x.wartosc, x.jednostka)} {T(x.jednostka)}".strip()
    po = ""
    if x.wymiar and w and x.wymiar in w:
        zmiana = 100 * (w[x.wymiar] / x.wartosc - 1) if x.wartosc else 0.0
        po = f"<b>{_liczba(w[x.wymiar], x.jednostka)} {T(x.jednostka)}</b>" + (f"<br>{zmiana:+.1f}%" if abs(zmiana) >= 0.05 else T("<br>bez zmian"))
    numer = klucze.setdefault(x.zrodlo, len(klucze) + 1)
    return (f"<tr><td><b>{escape(T(x.symbol))}</b><br>{escape(x.opis)}</td><td><code>{escape(x.rownanie)}</code><br>{escape(x.podstawienie)}</td>"
            f"<td><b>{wynik}</b></td><td>{po}</td><td>[{numer}]</td></tr>")


def tabela(wzory, numery, w=None):
    """`numery` ({klucz źródła: numer}) są wspólne dla całej strony, więc to samo źródło ma wszędzie ten sam numer."""
    wiersze = "".join(_wiersz(x, w, numery) for x in wzory)
    naglowek = T("<tr><th>Wielkość</th><th>Wzór i podstawienie</th><th>Z teorii</th><th>Po symulacji</th><th>Źródło</th></tr>")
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
    uzyta = Wzor("Z0", T("opór widziany przez gniazdo"), "Z = Zt² / R", f"{d.zt:g}² / {r:.1f}", d.zt ** 2 / r, "Ω", "linia")
    return [*linia_cwiercfalowa(p, d, r), uzyta]


# Aproksymacja wynikająca z symetrii idealnego modelu.
ZERO_POLA = {
    "pod": T("Symetryczne elementy i idealnie symetryczne zasilanie ograniczają niektóre składowe pola w płaszczyźnie nośnika."),
    "os": T("Pętla i nośnik leżą w płaszczyźnie symetrii idealnego zasilania; rzeczywisty kabel i mocowania mogą tę symetrię zaburzyć."),
    "osemki": T("Pręty przechodzą przez środki pętli. W idealnym modelu symetria ogranicza sprzężenie podłużne, lecz nie gwarantuje braku prądu w rzeczywistej konstrukcji.")}
GRUBOSC = (T("Symulacja przybliża metal nośnika walcami. Nie obejmuje szczegółów gwintu, śrub, strat materiałowych "
           "ani wszystkich prądów wspólnych; wynik wymaga pomiaru."))
TOLERANCJA = T(" Utrzymuj symetrię i sprawdź wpływ przesunięć doświadczalnie; nie ma uniwersalnej tolerancji dla każdego pasma.")
IZOLUJE = T("Nośnik nie przewodzi, ale jest dielektrykiem. Symulacja nie uwzględnia jego przenikalności ani strat; zmierz gotową antenę. Nie zastępuj go metalem bez ponownego liczenia.")
POD_OSEMKAMI = T("Nośnik biegnie pod środkiem ósemek, gdzie pole wzdłuż niego jest silne. Metal w tym miejscu może istotnie zmienić dopasowanie i charakterystykę; użyj laminatu, PVC albo drewna. Wpływ dielektryka nie jest liczony.")
BEZ_NOSNIKA = T("Ten projekt policzyła starsza wersja programu, która nie widziała metalowego nośnika. Kliknij „Zbuduj antenę”, żeby policzyć go na nowo.")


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
        opis += TOLERANCJA
    rownanie = ("r = Ø / 2", f"{n.szer:g} / 2") if n.okragly else ("r = 0,58 · √(a · b)", f"0,58 · √({n.szer:g} · {n.wys:g})")
    wzory = [Wzor("r", T("promień walca o tym samym wpływie"), *rownanie, n.promien_zastepczy, "mm", "walec")]
    zrodla = ["vk2ku"] if rodzina.UKLAD_NOSNIKA == "pod" else ["plaszczyzna_h", "vk2ku"]
    return opis, zrodla, wzory, [(T("Antena w środku pasma, te same druty bez nośnika"), f"{zespolona(bez.z)} Ω, SWR {swr(bez.z_gniazda):.2f}, {bez.zysk:.1f} dBi"),
                                 (T("Z nośnikiem, tak jak w modelu"), f"{zespolona(s.z)} Ω, SWR {s.swr:.2f}, {s.zysk:.1f} dBi")]


def strona(rodzina, p, w=None, d=None, wynik=None):
    """Treść okna dla konstrukcji z tego pakietu. Przed obliczeniem pokazuje samą teorię."""
    warunki = T("Pasmo {0:g}-{1:g} MHz, środek {2:g} MHz, przewodnik Ø {3:g} mm.").format(p['dol'], p['gora'], p['f'], p['drut'])
    if rodzina.KLUCZ == "moxon" and not 1e-5 <= p["drut"] / fala(p["f"]) <= 1e-2:
        warunki += T(" UWAGA: średnica poza zakresem równań MoxGen; wymiar startowy ekstrapolowany.")
    try:
        wzory = rodzina.wzory(p)
        wym = w or {x.wymiar:x.wartosc for x in wzory if x.wymiar}
    except ValueError as e:
        if rodzina.KLUCZ != "lpda":
            raise
        return STYL + T("<h2>LPDA — nieprawidłowe dane teorii</h2><p>") + escape(str(e)) + "</p>" + (
            T("<p>Zapisane wymiary pozostają w dokumencie; popraw dane przed ponownym obliczeniem.</p>") if w else "")
    porownanie = literatura.strona(rodzina.KLUCZ, p["f"], wym, p=p,
        polozenia=rodzina.polozenia(p,wym) if rodzina.KLUCZ=="yagi" else None,
        blacha=rodzina.reflektor(p,wym))
    if rodzina.KLUCZ == "lpda":
        porownanie += literatura.porownanie_lpda(p,wym,rodzina.dipole(p,wym))
    if not wynik:
        return zloz(rodzina.NAZWA, rodzina.OPIS, warunki, wzory, rodzina.ZALOZENIA) + porownanie
    opis = T("{0}. Antena w środku pasma ma {1} Ω.").format(d.nazwa, zespolona(wynik.srodek.z))
    if rodzina.KLUCZ == "krzyzowa":
        opis = T("Trójnik z dwiema liniami λ/4 75 Ω: wspólne wejście {0} Ω; pierwsza gałąź {1} Ω.").format(zespolona(wynik.srodek.z_gniazda), zespolona(wynik.srodek.z))
    return zloz(rodzina.NAZWA, rodzina.OPIS, warunki, wzory, rodzina.ZALOZENIA, w, (opis, wzory_zasilania(p, d, wynik)), _wyniki(wynik),
                _nosnik(rodzina, p, w, d, wynik)) + porownanie


def zloz(nazwa, opis, warunki, wzory, zalozenia, w=None, dopasowanie=None, wyniki=(), nosnik_anteny=None):
    """Wspólny układ strony: wymiary, dopasowanie, wynik, zastrzeżenia, źródła.

    `dopasowanie`: (zdanie, [Wzor]), `wyniki`: [(nazwa, wartość)], `nosnik_anteny`: wynik `_nosnik`.
    """
    numery = {}
    tresc = [STYL, f"<h2>{escape(nazwa)}</h2>", f"<p>{escape(opis)}</p>", f"<p>{escape(warunki)}</p>",
             T("<h3>Skąd są wymiary</h3>"), tabela(wzory, numery, w)]
    if dopasowanie:
        zdanie, wzory_linii = dopasowanie
        tresc += [T("<h3>Dopasowanie do 50 Ω</h3>"), f"<p>{escape(zdanie)}</p>", tabela(wzory_linii, numery) if wzory_linii else ""]
    if nosnik_anteny:
        zdanie, zrodla, wzory_nosnika, wiersze = nosnik_anteny
        odsylacze = " ".join(f"[{numery.setdefault(z, len(numery) + 1)}]" for z in zrodla)
        tresc += [T("<h3>Wpływ nośnika na antenę</h3>"), f"<p>{escape(zdanie)} {odsylacze}</p>", tabela(wzory_nosnika, numery) if wzory_nosnika else "", _pary(wiersze)]
    if wyniki:
        tresc.append(T("<h3>Wynik symulacji</h3>{0}").format(_pary(wyniki)))
    else:
        tresc.append(T("<p>Kliknij „Zbuduj antenę”, a obok teorii pojawią się wymiary po symulacji.</p>"))
    tresc += [T("<h3>Dlaczego symulacja zmienia wzory</h3>"), f"<p>{escape(DLACZEGO)}</p>", T("<h3>Czego model nie obejmuje</h3>"),
              f"<p>{escape(zalozenia)} {escape(ZASTRZEZENIA)}</p>", T("<h3>Źródła</h3>")]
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


DLACZEGO = (T("Wzory z literatury powstały dla konkretnej średnicy przewodu i jednej częstotliwości. Grubszy pręt rezonuje przy innej długości, "
            "a sąsiednie elementy się rozstrajają. Program liczy prądy w tych samych drutach metodą momentów (R. F. Harrington, 1968) "
            "i przesuwa tylko kilka wymiarów, tak żeby w całym paśmie zmieścić się w celu SWR."))
ZASTRZEZENIA = (T("Model nie widzi też plastiku uchwytów, śrub, strat w metalu, masztu ani kabla. Plastik zwykle obniża rezonans, "
                "dlatego ostatni krok to pomiar i „Skala wykonania”."))


def _wyniki(o):
    s = o.srodek
    wiersze = [(T("SWR w paśmie"), T("do {0:.2f}").format(o.swr) if o.swr < 99 else T("ponad 99")), (T("Zysk w środku pasma"), f"{s.zysk:.1f} dBi ({s.zysk - 2.15:.1f} dBd)"), (T("Zysk realizowany (niedopasowanie 50 Ω, bez strat materiałowych)"), f"{s.zysk_realizowany:.2f} dBi")]
    if s.tyl == s.tyl and s.przod_tyl > 0.5:
        wiersze.append((T("Przód do tyłu"), f"{s.przod_tyl:.0f} dB"))
    if s.ar == s.ar:
        wiersze.append((T("Współczynnik osiowy"), f"{s.ar:.1f} dB"))
    if not o.aktualny_model:
        wiersze.append((T("Stan modelu"), T("Wynik starszego modelu RF – zbuduj antenę ponownie.")))
    wiersze.append((T("Zmiana odbicia na gęstszej siatce"), f"{o.zmiana_odbicia:.3f}, " + (T("wynik zbieżny") if o.zbiezny else T("wynik niepewny"))))
    return wiersze


def ubytek_na_brzegach(o):
    """O ile dB słabszy sygnał odda antena w najgorszym miejscu pasma niż pośrodku: razem niedopasowanie i zmiana zysku."""
    return max(0.0, o.srodek.zysk_realizowany - min(x.zysk_realizowany for x in o.pasmo))


NAJWIEKSZY_UBYTEK = 6.0     # dB, czyli jeden stopień S-metra


def _ocena_odbioru(o):
    ubytek = ubytek_na_brzegach(o)
    zdanie = T("Tylko do odbioru: SWR w środku {0:.2f}, na brzegach do {1:.1f}. Najsłabsza stacja w paśmie traci przez to {2:.1f} dB").format(o.srodek.swr, min(o.swr, 99), ubytek)
    return ("●", zdanie, "ok") if ubytek <= NAJWIEKSZY_UBYTEK else ("▲", zdanie, "uwaga")


def ocena(o, cel, odbior=False):
    """(znak, zdanie, poziom) do komunikatu."""
    if not o.aktualny_model:
        return "▲", T("Wynik starszego modelu RF: zbuduj antenę ponownie, aby wykonać poprawione obliczenia"), "uwaga"
    if not o.zbiezny:
        return "▲", (T("SWR do {0:.2f}, ale wynik zależy tu od gęstości siatki (przewody lub reflektor). Zweryfikuj model pomiarem. Dobierz zapas technologiczny do długości fali i zmieniaj wymiary symetrycznie, małymi krokami").format(min(o.swr, 99))), "uwaga"
    if o.swr <= cel:
        return "●", T("SWR do {0:.2f} w całym paśmie, cel {1:g}").format(o.swr, cel), "ok"
    if odbior:
        return _ocena_odbioru(o)
    if o.srodek.swr <= cel:
        return "▲", T("SWR w środku {0:.2f}, na brzegach do {1:.2f}: pasmo jest szersze, niż ta antena obejmie").format(o.srodek.swr, min(o.swr, 99)), "uwaga"
    return "▲", T("SWR do {0:.2f}, cel {1:g} niespełniony").format(min(o.swr, 99), cel), "uwaga"
