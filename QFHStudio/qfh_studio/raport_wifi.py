"""Raport anteny Wi-Fi: podsumowanie, instrukcja montażu, CSV i JSON."""

import csv
import json
from dataclasses import asdict

from . import druty, rejestr, wifi
from .program import PODPIS
from .raport import SPELNIONO, ZNAKI, NIE_SPELNIONO, POZA_ZAKRESEM, _z_przecinkiem, po_polsku, sekcja_drutow, sekcja_zlozenia

def ocena(a, wyniki):
    if any(w.status != "ok" for w in wyniki.w_pasmie) or not wyniki.zbiezny:
        return POZA_ZAKRESEM
    return SPELNIONO if wyniki.swr <= a.swr_cel else NIE_SPELNIONO


def rozrzut_kabla(wyniki):
    return max(swr for _, swr in wyniki.kable) - min(swr for _, swr in wyniki.kable) if wyniki.kable else 0.0


def zloz(a, wyniki, uwagi):
    """(HTML, poziom) do panelu."""
    status = ocena(a, wyniki)
    zyski = [w.zysk_realizowany for w in wyniki.w_pasmie]
    wiersze = [f"<b>{wifi.NAZWY[a.topologia]}</b>, {a.dol:.0f}-{a.gora:.1f} MHz",
               f"{ZNAKI[status]} SWR: do {wyniki.swr:.2f} (cel do {a.swr_cel:g} przy {a.opor:.0f} Ω) – {status}",
               f"Zysk realizowany w modelu: {min(zyski):.1f} do {max(zyski):.1f} dBi",
               "Do ucięcia: " + "; ".join(f"{d.znak} {d.ciecie:.1f} mm" for d in _po_jednym(druty.wykaz_wifi(a)))]
    ostrzezenia = list(uwagi)
    if wyniki.kable:
        najgorsze = max(swr for _, swr in wyniki.kable)
        wiersze.append(f"Z kablem 0,5-1,25 λ pod anteną: SWR do {najgorsze:.2f}")
        if rozrzut_kabla(wyniki) > 0.5:
            ostrzezenia.append("Po ekranie kabla płynie prąd, więc jego długość zmienia wynik. Pomagają koraliki ferrytowe przy złączu.")
    if a.skala == 1:
        ostrzezenia.append("Bez kalibracji: plastik i osłona obniżą rezonans. Zostaw zapas i skracaj po pomiarze VNA.")
    if a.topologia == wifi.BIQUAD:
        ostrzezenia.append("Reflektor w modelu jest nieskończony, więc promieniowania do tyłu nie obliczono.")
    wiersze += [f"▲ {o}" for o in dict.fromkeys(ostrzezenia)]
    wiersze.append("To symulacja samego metalu w powietrzu, a nie pomiar.")
    return po_polsku("<br>".join(wiersze)), "ok" if status == SPELNIONO and not ostrzezenia else "uwaga"


def _po_jednym(lista):
    widziane = {}
    for d in lista:
        widziane.setdefault((d.nazwa, round(d.ciecie, 2)), d)
    return widziane.values()


OD_KOLNIERZA = "Długość promiennika „w osi” liczy się od kołnierza, razem ze stykiem gniazda. Po przylutowaniu zmierz całość i dotnij koniec."
ZASILANIE = {
    wifi.MONOPOL: ["Promiennik przylutuj do styku środkowego gniazda, a przeciwwagi do otworów w kołnierzu.", OD_KOLNIERZA,
                   "Od strony podstawy dokręć wtyk SMA przed włożeniem gniazda w słupek; potem nie będzie do niego dostępu."],
    wifi.KOLINEARNA: ["Promiennik z pętlą fazującą to jeden drut. Pętla jest zwarta tylko na końcu; przy osi jej przewody nie mogą się stykać.", OD_KOLNIERZA,
                      "Drut przyklej w rowku listwy kroplą kleju; nie używaj kleju z wypełniaczem metalicznym."],
    wifi.DIPOL: ["Zdejmij ekran z końca kabla, żyłę zlutuj z promiennikiem, a ekran z górną krawędzią rurki na całym obwodzie.",
                 "Dolny koniec rurki nie może dotykać ekranu: pierścień z izolacji ustala odstęp."],
    wifi.BIQUAD: ["Pętla to jeden drut. Oba początki idą do żyły, oba końce do ekranu; w środku nie mogą się stykać.",
                  "Kabel prowadź przez otwór w reflektorze aż do pętli, z ekranem połączonym z blachą w otworze."]}
KROKI = {
    wifi.MONOPOL: ["Utnij druty według tabeli i zegnij przeciwwagi szablonem kąta.", "Wsuń gniazdo z przeciwwagami w słupek od góry, rowkami.",
                   "Przykręć docisk dwoma wkrętami 2 × 10."],
    wifi.DIPOL: ["Włóż kabel w szczelinę masztu z boku, a rurkę wciśnij od góry."],
    wifi.BIQUAD: ["Wywierć reflektor według szablonu 1:1.", "Przykręć dystans do reflektora, a pętlę wciśnij w nacięcia nóżek."]}
KROKI[wifi.KOLINEARNA] = KROKI[wifi.MONOPOL] + ["Listwę wsuń w ramkę docisku i ułóż w niej drut z pętlą fazującą."]


def instrukcja(a, m, wyniki, czesci, rysunki=()):
    gniazdo = "RP-SMA" if a.rp_sma else "SMA"
    wiersze = sekcja_zlozenia(rysunki) + sekcja_drutow(druty.wykaz_wifi(a), rysunki)
    wiersze += ["", "## Części do wydrukowania", "", "| Część | Objętość |", "|---|---|"]
    wiersze += [f"| {nazwa} | {cm3:.1f} cm³ |" for nazwa, cm3 in czesci]
    if a.topologia != wifi.DIPOL:
        wiersze += ["", f"Do kupienia: gniazdo {gniazdo} panelowe z kołnierzem na 4 otwory. Kołnierz jest wspólny dla SMA i RP-SMA; różni się styk. "
                    "Routery i moduły Wi-Fi mają zwykle RP-SMA, a odbiorniki GNSS SMA."]
    wiersze += ["", "## Zasilanie", ""] + (["![Schemat połączeń](schemat.svg)", ""] if "schemat.svg" in rysunki else [])
    for zdanie in ZASILANIE[a.topologia]:
        wiersze += [zdanie, ""]
    wiersze += ["## Kolejność", ""]
    kroki = KROKI[a.topologia] + ["Przykręć podstawę, zmierz SWR bez osłony, potem z osłoną."]
    if m.oslona:
        kroki.append("Załóż osłonę. Szczelność sprawdź sam; projekt nie gwarantuje klasy IP.")
    wiersze += [f"{n}. {k}" for n, k in enumerate(kroki, 1)]
    wiersze += ["", "## Wynik symulacji", "", "| MHz | R [Ω] | X [Ω] | SWR | Zysk realizowany [dBi] | Kierunek (elewacja) |", "|---|---|---|---|---|---|"]
    for f, w in wyniki.skan:
        if a.dol - 1e-6 <= f <= a.gora + 1e-6:
            wiersze.append(f"| {f:.1f} | {w.impedancja.real:.0f} | {w.impedancja.imag:.0f} | {w.swr:.2f} | {w.zysk_realizowany:.1f} | {w.elewacja:.0f}° |")
    wiersze += ["", f"Ocena: SWR {ocena(a, wyniki)}. Zmiana odbicia po zagęszczeniu siatki: {wyniki.zmiana_odbicia:.3f}. "
                "Straty, plastik, osłona, skończony reflektor i konkretne gniazdo: nie obliczono, wymagają pomiaru.", ""]
    if wyniki.kable:
        wiersze += ["Wpływ prądu na ekranie kabla, czyli największe SWR w paśmie zależnie od długości kabla prowadzonego prosto w dół:", "",
                    "| Długość kabla | " + " | ".join(f"{x:g} λ" for x, _ in wyniki.kable) + " |", "|---" * (len(wyniki.kable) + 1) + "|",
                    "| SWR | " + " | ".join(f"{s:.2f}" for _, s in wyniki.kable) + " |", ""]
    wiersze += _obok_gnss()
    modele = ["## Użyte modele", "", "| Model | Źródło | Zakres | Dowód |", "|---|---|---|---|"]
    modele += [f"| {x.nazwa} | {x.zrodlo} | {x.zakres} | {x.dowod} |" for x in rejestr.uzyte_wifi(a, m)]
    naglowek = [f"# {wifi.NAZWY[a.topologia]} na {a.dol:.0f}-{a.gora:.1f} MHz, instrukcja montażu".replace(".", ","), "",
                f"{PODPIS}. Wyniki pochodzą z symulacji samego metalu w powietrzu, nie z pomiaru.", ""]
    return "\n".join(naglowek + [po_polsku(w) for w in wiersze] + modele) + "\n"


def _obok_gnss():
    return ["## Obok anteny GNSS", "",
            "Nadajnik Wi-Fi w tej samej stacji może pogorszyć odbiór GNSS: przesterować wzmacniacz anteny aktywnej albo wnieść szum przez zasilanie. "
            "Bezpiecznej odległości nie da się podać bez pomiaru, bo zależy od filtrów i kabli.", "",
            "1. Ustaw anteny jak najdalej od siebie i tak, żeby żadna nie zasłaniała drugiej nieba ani horyzontu.",
            "2. Zapisz C/N0 satelitów przez 10 minut z wyłączonym Wi-Fi, potem 10 minut z włączonym i obciążonym; powtórz trzy razy.",
            "3. Porównuj te same satelity. Spadek C/N0 tylko przy nadawaniu wskazuje na zakłócenia.",
            "4. Dla samej anteny Wi-Fi porównaj RSSI i utratę pakietów z anteną fabryczną: to samo miejsce, kanał i odległość.", ""]


def zapisz_csv(plik, wyniki):
    with open(plik, "w", newline="", encoding="utf-8-sig") as f:
        arkusz = csv.writer(f, delimiter=";")
        arkusz.writerow(["f_MHz", "status", "R_om", "X_om", "S11_dB", "SWR", "zysk_dBi", "zysk_realizowany_dBi", "elewacja_st"])
        for fr, w in wyniki.skan:
            liczby = (w.impedancja.real, w.impedancja.imag, w.s11_db, w.swr, w.zysk, w.zysk_realizowany, w.elewacja)
            arkusz.writerow([_z_przecinkiem(fr), w.status] + [_z_przecinkiem(x) for x in liczby])


def zapisz_json(plik, a, m, wyniki):
    dane = {"program": PODPIS, "zrodlo": "symulacja metalu w powietrzu, nie pomiar", "antena": asdict(a),
            "mechanika": asdict(m), "ocena_SWR": ocena(a, wyniki), "najwieksze_SWR": wyniki.swr, "zmiana_odbicia": wyniki.zmiana_odbicia,
            "wplyw_kabla": [{"dlugosc_fal": x, "SWR": s} for x, s in wyniki.kable],
            "druty": [{"znak": d.znak, "nazwa": d.nazwa, "w_osi_mm": round(d.dlugosc, 2), "ciecie_mm": round(d.ciecie, 2)} for d in druty.wykaz_wifi(a)]}
    with open(plik, "w", encoding="utf-8") as f:
        json.dump(dane, f, ensure_ascii=False, indent=2)
