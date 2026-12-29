"""Projekt konstrukcji jako zwykłe dane: to, co trafia do FCStd i pliku JSON, oraz przejęcie projektów z wersji 1.x."""

from math import isnan, nan

from . import RODZINY, pola_konstrukcji, rf, uzupelnij

SILNIK = 4      # 3: wzorce Yagi i Biquada; 2: stare rozstawy Yagi; 1: projekty 1.x
# Nazwy pól z wersji 1.x, które znaczą to samo. Pozostałe zmieniły sens, więc dostają wartości domyślne.
DAWNE_POLA = {"drut": "drut", "luz": "luz", "szcz": "szcz", "boom": "boom", "wys": "wys", "liczba": "ile", "odstep": "odstep",
              "tau": "tau", "sigma": "sigma", "rurka": "rurka", "scianka": "scianka_n"}


def do_slownika(rodzina, p, w, d, o):
    return {"id": rodzina.KLUCZ, "silnik": SILNIK, "p": p, "w": w, "dopasowanie": d.klucz,
            "wynik": {"skan": [_z_punktu(x) for x in o.skan], "charakterystyka": [list(x) for x in o.charakterystyka],
                      "rewizja_rf": 52 if o.aktualny_model else 51, "zmiana_odbicia": o.zmiana_odbicia, "bez_nosnika": o.bez_nosnika and _z_punktu(o.bez_nosnika)}}


def ze_slownika(dane):
    """(rodzina, ustawienia, wymiary, dopasowanie, wynik)."""
    rodzina = RODZINY[dane["id"]]
    # Brak nowych pól w dawnym zapisie oznacza dawne wartości, nie nowe domyślne formularza.
    p = uzupelnij(rodzina, dane["p"]) | dane["p"]
    d, zapis = rf.DOPASOWANIA[dane["dopasowanie"]], dane["wynik"]
    skan = tuple(_na_punkt(x) for x in zapis["skan"])
    pasmo = tuple(x for x in skan if p["dol"] - 1e-6 <= x.f <= p["gora"] + 1e-6)
    wynik = rf.Wynik(skan, pasmo, d, p["f"], tuple(tuple(x) for x in zapis["charakterystyka"]), zapis["zmiana_odbicia"],
                     _na_punkt(zapis["bez_nosnika"]) if zapis.get("bez_nosnika") else None,
                     zapis.get("rewizja_rf", 51) >= 52 or rodzina.KLUCZ not in ("krzyzowa", "biquad", "double", "biquad_yagi"))
    return rodzina, p, dane["w"], d, wynik


def _z_punktu(x):
    # JSON nie zna nieliczby, a czyta go też człowiek, więc brak wartości zapisujemy jako null.
    return [None if isnan(v) else v for v in (x.f, x.z.real, x.z.imag, x.z_gniazda.real, x.z_gniazda.imag, x.zysk, x.tyl, x.ar)]


def _na_punkt(v):
    f, r, x, rg, xg, zysk, tyl, ar = (nan if y is None else y for y in v)
    return rf.Punkt(f, complex(r, x), complex(rg, xg), zysk, tyl, ar)


def z_dawnego(dane, dol, gora):
    """Ustawienia projektu 1.x w nowym formularzu. Wymiary drutów zostaną policzone od nowa."""
    stare, rodzina = dane["p"], RODZINY[dane["id"]]
    p = {nowe: stare[klucz] for klucz, nowe in DAWNE_POLA.items() if klucz in stare}
    if "boom" in stare:
        p["nosnik"] = "druk" if stare.get("druk") else "profil" if stare.get("wys") else "rurka"
    pola = {x.klucz: x for x in pola_konstrukcji(rodzina, (dol + gora) / 2)}
    pasujace = {k: x for k, x in p.items() if k in pola and _w_zakresie(pola[k], x)}
    return uzupelnij(rodzina, {"dol": dol, "gora": gora, **pasujace})


def _w_zakresie(pole, x):
    if pole.opcje:
        return x in [k for k, _ in pole.opcje]
    return pole.od <= x <= pole.do
