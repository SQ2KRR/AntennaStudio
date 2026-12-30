"""Komplet plików do katalogu: liczby, rysunki, wykaz materiałów i instrukcja PDF."""
from qfh_studio.jezyk import T

import os

from . import dokument, druty, geometria_krzywych, geometria_wifi, obiekty, raport, raport_wifi, rysunki_edytorow, teoria_edytorow, wifi
from .symulacja import zagniezdzone


def _zapisz(plik, tekst):
    with open(plik, "w", encoding="utf-8") as f:
        f.write(tekst)
    return plik


def _teoria(katalog, przedrostek, strona):
    plik = os.path.join(katalog, f"{przedrostek}_teoria.pdf")
    dokument.zapisz_html_pdf(plik, strona, T("Teoria i wzory"))
    return plik


def _dokumentacja(katalog, przedrostek, tytul, lista, instrukcja):
    """SVG i PNG każdego rysunku oraz instrukcja w Markdown i PDF. `instrukcja(nazwy plików)` zwraca tekst."""
    pliki = []
    for nazwa, svg in lista:
        pliki.append(_zapisz(os.path.join(katalog, f"{przedrostek}_{nazwa}.svg"), svg))
        dokument.zapisz_png(pliki[-1][:-3] + "png", svg)
        pliki.append(pliki[-1][:-3] + "png")
    markdown = instrukcja([f"{nazwa}.svg" for nazwa, _ in lista])
    for nazwa, _ in lista:
        markdown = markdown.replace(f"({nazwa}.svg)", f"({przedrostek}_{nazwa}.svg)")
    pliki.append(_zapisz(os.path.join(katalog, f"{przedrostek}_instrukcja.md"), markdown))
    pliki.append(os.path.join(katalog, f"{przedrostek}_instrukcja.pdf"))
    dokument.zapisz_pdf(pliki[-1], markdown, {f"{przedrostek}_{nazwa}.svg": dokument.obraz(svg) for nazwa, svg in lista}, tytul)
    return pliki


def _czesci(projekt):
    return [(c.Label, c.Shape.Volume / 1000 * obiekty.ile_sztuk(c)) for c in obiekty.drukowane(projekt)]


def raport_gnss(projekt, wyniki, katalog):
    p, m, _ = obiekty.przygotuj(obiekty.odczytaj(projekt), obiekty.odczytaj_mechanike(projekt))
    pliki = [os.path.join(katalog, n) for n in ("QFH_wyniki.csv", "QFH_projekt.json", "QFH_wykaz_drutow.csv")]
    raport.zapisz_csv(pliki[0], wyniki)
    raport.zapisz_json(pliki[1], p, m, wyniki)
    raport.zapisz_wykaz(pliki[2], druty.wykaz(p))
    # Wejścia podwójnej anteny opisuje jedna macierz, więc wystarczy plik z pierwszego wyniku.
    ile = 1 if zagniezdzone(p) else len(wyniki)
    for i, wynik in enumerate(wyniki[:ile]):
        koniec = f"_{i + 1}" if ile > 1 else ""
        pliki.append(raport.zapisz_touchstone(os.path.join(katalog, f"QFH_model{koniec}"), wynik))
    if not p.qfh:
        pliki.append(_zapisz(os.path.join(katalog, "szablon_1_1.svg"), geometria_krzywych.szablon_svg(p)))
    czesci = _czesci(projekt)
    pliki.append(_teoria(katalog, "QFH", teoria_edytorow.strona_qfh(p, wyniki)))
    return pliki + _dokumentacja(katalog, "QFH", projekt.Label, [(k, f()) for k, _, f in rysunki_edytorow.dla_qfh(projekt)],
                                 lambda nazwy: raport.instrukcja(p, m, wyniki, czesci, nazwy))


def seria(p, katalog, postep):
    pliki = []
    for i in range(len(p.pasma)):
        koniec = f"_{i + 1}" if len(p.pasma) > 1 else ""
        pliki.append(os.path.join(katalog, f"QFH_seria_dlugosci{koniec}.csv"))
        raport.zapisz_serie(pliki[-1], raport.seria(p, i, lambda u, i=i: postep((i + u) / len(p.pasma))))
    return pliki


def raport_anteny_wifi(projekt, wyniki, katalog):
    from . import obiekty_wifi
    a, m, _ = obiekty_wifi.przygotuj(obiekty_wifi.odczytaj(projekt), obiekty.odczytaj_mechanike(projekt))
    pliki = [os.path.join(katalog, n) for n in ("WiFi_wyniki.csv", "WiFi_projekt.json", "WiFi_wykaz_drutow.csv")]
    raport_wifi.zapisz_csv(pliki[0], wyniki)
    raport_wifi.zapisz_json(pliki[1], a, m, wyniki)
    raport.zapisz_wykaz(pliki[2], druty.wykaz_wifi(a))
    if a.topologia == wifi.BIQUAD:
        pliki.append(_zapisz(os.path.join(katalog, "WiFi_reflektor_1_1.svg"), geometria_wifi.szablon_svg(a, m)))
    czesci = _czesci(projekt)
    pliki.append(_teoria(katalog, "WiFi", teoria_edytorow.strona_wifi(a, wyniki)))
    return pliki + _dokumentacja(katalog, "WiFi", projekt.Label, [(k, f()) for k, _, f in rysunki_edytorow.dla_wifi(projekt)],
                                 lambda nazwy: raport_wifi.instrukcja(a, m, wyniki, czesci, nazwy))
