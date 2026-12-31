"""Komplet plików jednej anteny: rysunki, teoria, instrukcja, wykaz, szablon wiercenia i dane projektu."""
from qfh_studio.jezyk import T, Tn

import csv
import json
from html import escape
from pathlib import Path

from . import dokument, projekt_modulu
from .konstrukcje import opisy, rysunki, teoria, wykaz
from .program import PODPIS

NAZWY_RODZAJOW = {"metal": T("Do ucięcia i zgięcia"), "druk": T("Do wydrukowania"), "nosnik": T("Nośnik, rury i pręty"), "blacha": T("Blacha"),
                  "zlacze": T("Złącze"), "kabel": T("Kabel"), "symetryzator": T("Symetryzator"), "sruba": T("Śruby")}


def zapisz(grupa, zlozenie, wynik, svg, katalog):
    """`svg(klucz)` oddaje rysunek, najlepiej już narysowany w panelu. Zwraca listę plików."""
    rodzina, p, w, d, o = wynik
    folder = Path(katalog)
    poczatek = projekt_modulu.przedrostek(grupa)

    def plik(koniec):
        return str(folder / f"{poczatek}_{koniec}")

    lista = [(klucz, svg(klucz)) for klucz, *_ in rysunki.RYSUNKI]
    for klucz, tresc in [*lista, ("szablon_blachy_1_1", rysunki.szablon_blachy(zlozenie))]:
        if tresc:
            Path(plik(klucz + ".svg")).write_text(tresc, encoding="utf-8")
    dokument.zapisz_rysunki_pdf(plik("rysunki.pdf"), [tresc for _, tresc in lista], rodzina.NAZWA)
    dokument.zapisz_html_pdf(plik("teoria.pdf"), teoria.strona(rodzina, p, w, d, o), T("{0}: teoria i wzory").format(rodzina.NAZWA))
    dokument.zapisz_html_pdf(plik("instrukcja.pdf"), instrukcja(zlozenie), T("{0}: instrukcja").format(rodzina.NAZWA))
    _zapisz_wykaz(plik("wykaz.csv"), zlozenie)
    dane = json.dumps(json.loads(grupa.ProjektAnteny), ensure_ascii=False, indent=1)
    Path(plik("projekt.json")).write_text(dane, encoding="utf-8")
    return sorted(str(x) for x in folder.glob(f"{poczatek}_*"))


def _zapisz_wykaz(plik, zlozenie):
    # BOM i średnik, bo tak polski arkusz kalkulacyjny otworzy plik bez pytania o kodowanie.
    with open(plik, "w", newline="", encoding="utf-8-sig") as f:
        zapis = csv.writer(f, delimiter=";")
        zapis.writerow(["Nr", T("Część"), T("Sztuk"), T("Opis"), T("Rodzaj")])
        zapis.writerows((n, nazwa, sztuk, opis, NAZWY_RODZAJOW[rodzaj]) for n, nazwa, sztuk, opis, rodzaj, _ in wykaz.pozycje(zlozenie))


def wykaz_w_wierszach(zlozenie):
    """Krótki wykaz, który zostaje w grupie dokumentu."""
    return [f"{sztuk} × {nazwa}" + (f" ({opis})" if opis else "") for _, nazwa, sztuk, opis, *_ in wykaz.pozycje(zlozenie)]


def instrukcja(q):
    """Kolejność prac i listy zakupów w jednym dokumencie HTML."""
    p = q.p
    tresc = [teoria.STYL, T("<h2>{0}: instrukcja wykonania</h2>").format(escape(q.rodzina.NAZWA)),
             T("<p>{0:g}-{1:g} MHz. {2}. Wymiary pochodzą z symulacji metalu w powietrzu, nie z pomiaru.</p>").format(p['dol'], p['gora'], PODPIS)]
    if q.uwagi:
        tresc.append(T("<h3>Uwagi do tego projektu</h3>") + _punkty(q.uwagi))
    tresc += [T("<h3>Drut i pręty</h3>"), _ciecie(q), T("<h3>Składanie</h3>"), _punkty(opisy.montaz(q)),
              T("<h3>Zasilanie wibratora</h3>"), _punkty(opisy.zasilanie(q)), T("<h3>Wykaz części</h3>"), _tabela(q)]
    return teoria.przecinki_w_tekscie("".join(tresc))


def _punkty(zdania):
    return "<ol>" + "".join(f"<li>{escape(z)}</li>" for z in zdania) + "</ol>"


def _ciecie(q):
    wiersze = "".join(f"<tr><td><b>{e.znak}</b></td><td>{escape(Tn(e.nazwa))}</td><td>{e.sztuk}</td><td>{e.dlugosc:.1f} mm</td><td>Ø {e.srednica:g} mm</td></tr>"
                      for e in wykaz.elementy(q))
    return T("<table cellspacing='0' width='100%'><tr><th>Znak</th><th>Element</th><th>Sztuk</th><th>Długość</th><th>Średnica</th></tr>{0}</table>").format(wiersze)


def _tabela(q):
    wiersze = "".join(f"<tr><td>{n}</td><td>{escape(nazwa)}</td><td>{sztuk}</td><td>{escape(opis)}</td></tr>"
                      for n, nazwa, sztuk, opis, *_ in wykaz.pozycje(q))
    return T("<table cellspacing='0' width='100%'><tr><th>Nr</th><th>Część</th><th>Sztuk</th><th>Opis</th></tr>{0}</table>").format(wiersze)
