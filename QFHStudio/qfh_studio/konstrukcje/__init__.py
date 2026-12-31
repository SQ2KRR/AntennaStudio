"""Katalog konstrukcji: jedno miejsce, w którym teoria, symulacja i mechanika spotykają się pod wspólną nazwą."""
from qfh_studio.jezyk import T

from dataclasses import replace

from . import nosnik, petlowe, pionowe, pola, pretowe, wytrzymalosc
from .podstawy import Pole, fala
from .zlacza import GNIAZDA, LINIE_75, domyslna_linia

RODZINY = {r.KLUCZ: r for r in (pretowe.Yagi(), petlowe.Quad(), pretowe.Moxon(), petlowe.Delta(), petlowe.Biquad(), petlowe.PodwojnyBiquad(),
                                petlowe.BiquadYagi(), pretowe.Lpda(), pretowe.YagiKrzyzowa(), pretowe.GroundPlane(), pretowe.Dipol(),
                                petlowe.DipolPetlowy(), petlowe.Petla(), pionowe.PiecOsmych(), pionowe.JPole(), pionowe.QfhNaRamionach())}
NA_RURZE = ("gp", "piec_osmych")     # głowica z gniazdem i przeciwwagami w jego kołnierzu
PROSTE = ("dipol", "petlowy", "petla", "gp", "piec_osmych", "jpole", "qfh_ramiona", "delta", "qq")
ODBIOR = 0.3            # względna szerokość pasma, do której sam odbiór znosi antenę strojoną pośrodku
NA_LINKACH = {"dipol": 65.0, "delta": 52.0}      # MHz; poniżej antena jest już tak duża, że wisi na izolatorach
SZCZELINA_GP = 1.5      # mm nad kołnierzem, na tyle wystaje izolator gniazda


def pasuje(rodzina, dol, gora, odbior=False):
    """„” albo powód, dla którego tej konstrukcji nie ma sensu proponować w tym paśmie.

    Odbiornikowi nie szkodzi wysoki SWR, tylko ubywa mu trochę sygnału, więc przy samym odbiorze wolno wyjść szerzej.
    """
    od, do = rodzina.ZAKRES
    if dol < od or gora > do:
        return T("działa w zakresie {0:g}-{1:g} MHz").format(od, do)
    szerokosc = 2 * (gora - dol) / (gora + dol)
    if szerokosc > (max(ODBIOR, 2 * rodzina.PASMO) if odbior else 2 * rodzina.PASMO):
        return T("za wąska: pasmo ma {0:.0f}%, a ona ok. {1:.0f}%").format(100 * szerokosc, 100 * rodzina.PASMO)
    if rodzina.KLUCZ == "lpda" and szerokosc < 0.08:
        return T("ma sens dopiero w szerokim paśmie")
    return ""


def pola_konstrukcji(rodzina, f):
    """Wszystkie ustawienia formularza z wartościami domyślnymi dla danej częstotliwości."""
    lista = [_dla_czestotliwosci(x, f) for x in rodzina.pola()]
    lista += pola.pola_materialu(f, pola.domyslna_srednica(f, rodzina.SREDNICA))
    if rodzina.KLUCZ in ("jpole", "petlowy") and f < 60:
        # Domyślny drut 2,26 mm jest dla anten na linkach, a te dwie muszą być sztywne.
        lista = [replace(x, domyslna=10.0) if x.klucz == "drut" else x for x in lista]
    zlacza = pola.pola_zasilania(f, rodzina.MIEJSCA, rodzina.DOPASOWANIA, rodzina.KLUCZ == "krzyzowa")
    if rodzina.KLUCZ in NA_RURZE:
        # Przeciwwagi siedzą w otworach kołnierza, więc gniazdo na nakrętkę tu nie pasuje.
        dozwolone = tuple(o for o in zlacza[0].opcje if o[0] in GNIAZDA and len(GNIAZDA[o[0]].miejsca) == 4)
        zlacza = (replace(zlacza[0], opcje=dozwolone), *zlacza[1:])
        najgrubszy = GNIAZDA[zlacza[0].domyslna].otwor
        lista = [replace(x, domyslna=max(d for d in pola.SREDNICE if d <= min(najgrubszy, x.domyslna))) if x.klucz == "drut" else x for x in lista]
    lista += zlacza
    if rodzina.NOSNIK:
        lista += _nosnik_rodziny(rodzina, pola.pola_nosnika(f, rodzina.NOSNIK, rodzina.ROZPORKI))
    elif rodzina.ROZPORKI:
        lista.append(pola.pola_nosnika(f, rozporki=True)[-1])
    if rodzina.KLUCZ in ("yagi", "moxon", "dipol", "petlowy", "krzyzowa", "biquad_yagi"):
        lista.append(Pole("obejmy_n", T("Uchwyty na gładkim nośniku"), "wsuwane",
                          T("Obejma dzielona na śruby nylonowe M3, bez punktowego docisku do rurki. Nie zmienia położenia elementu."),
                          grupa=pola.NOSNIK, opcje=(("wsuwane", T("Wsuwane z blokadą")), ("dzielone", T("Dzielone na śruby M3"))),
                          gdy=("nosnik", ("pret_izol", "rurka_izol"))))
    if rodzina.KLUCZ in ("yagi", "moxon", "dipol", "petlowy", "krzyzowa", "qq", "petla", "delta"):
        lista.append(_pokrywa(_na_linkach(rodzina, f)))
    maszt = pola.pola_masztu(f)
    if rodzina.KLUCZ in (*NA_RURZE, "jpole"):
        # Ta antena stoi na maszcie, więc nie ma obejmy, którą można by wyłączyć.
        maszt = tuple(replace(x, gdy=()) for x in maszt if x.klucz in ("maszt_fi", "material_masztu"))
    if rodzina.KLUCZ == "qfh_ramiona":
        maszt = tuple(replace(x, gdy=(), etykieta=T("Średnica rury nośnej"), podpowiedz=T("Rura PVC z hydrauliki, w osi anteny. Metalowa popsuje antenę."))
                      for x in maszt if x.klucz == "maszt_fi")
    return tuple(lista + list(maszt)) + wytrzymalosc.pola(_na_linkach(rodzina, f))


def _pokrywa(na_linkach):
    if na_linkach:
        return Pole("pokrycie_w", T("Puszka zasilania"), "wkrety",
                    T("Terenowa ma uszczelkę w rowku, pierścienie pod gniazdem i śrubami oraz dławik na kabel. Bez uszczelki puszka dostaje otwór odpływowy."),
                    grupa=pola.ZASILANIE, opcje=(("tpu", T("Terenowa, z uszczelką TPU")), ("wkrety", T("Bez uszczelki, z odpływem"))))
    return Pole("pokrycie_w", T("Pokrywa puszki wibratora"), "wkrety",
                T("Zatrzaski i uszczelka wymagają prób fizycznych. Przepusty przewodów uszczelnia się osobno."),
                grupa=pola.ZASILANIE, opcje=(("wkrety", T("Na wkręty")), ("tpu", T("Na wkręty z uszczelką TPU")), ("zatrzask", T("Zatrzaskowa"))))


def _na_linkach(rodzina, f):
    return f < NA_LINKACH.get(rodzina.KLUCZ, 0.0)


def pola_nowego_projektu(rodzina, f):
    """Praktyczne wartości startowe formularza, bez zmiany migracji starszych zapisów."""
    lista = pola_konstrukcji(rodzina, f)
    nowe = {}
    if rodzina.KLUCZ in ("yagi", "krzyzowa", "biquad_yagi"):
        nowe.update(nosnik="rurka_izol", obejmy_n="dzielone" if f > 300 else "wsuwane")
    if _na_linkach(rodzina, f):
        # Cała siła wisi tu na plastiku, a puszka moknie cały rok, więc zapas i uszczelka mają być od razu.
        nowe.update(moc="mocna", pokrycie_w="tpu")
    if f > 800:
        nowe.update(material_masztu="gfrp", material_srub_masztu="pa")
        # Ground Plane ma rurę mieszczącą wtyk; nie zmniejszamy jej w ciemno.
        if rodzina.KLUCZ not in NA_RURZE:
            nowe["maszt_fi"] = 12.0 if f > 1000 else 16.0
    return tuple(replace(x, domyslna=nowe[x.klucz]) if x.klucz in nowe else x for x in lista)


def _nosnik_rodziny(rodzina, lista):
    """Dwie anteny ograniczają wybór nośnika."""
    zmiany = {"krzyzowa": _dla_krzyzowej, "biquad_yagi": _dla_osemek}.get(rodzina.KLUCZ)
    return [zmiany(x) for x in lista if not (rodzina.KLUCZ == "biquad_yagi" and x.klucz == "ile_szpilek")] if zmiany else lista


def _dla_krzyzowej(x):
    """Dwie płaszczyzny potrzebują nośnika, który po obrocie o 90° wygląda tak samo."""
    return replace(x, opcje=tuple(o for o in x.opcje if o[0] != "szpilka")) if x.klucz == "nosnik" else x


def _dla_osemek(x):
    """Pręty przez środki pętli wykorzystują symetrię modelu. Pozostałe nośniki są izolacyjne."""
    if x.klucz == "nosnik":
        nazwy = {"szpilka": T("Dwa pręty przez środki pętli"), "profil": T("Profil pod środkiem, laminat albo drewno"), "rurka": T("Rurka pod środkiem, laminat albo PVC")}
        return replace(x, opcje=tuple((k, nazwy.get(k, n)) for k, n in x.opcje),
                       podpowiedz=T("Pręty w środkach pętli wykorzystują symetrię modelu, lecz rzeczywiste prądy mogą się różnić. Nośnik poza środkami wybierz izolacyjny. Wymagany pomiar."))
    return replace(x, gdy=("nosnik", ("szpilka",))) if x.klucz == "material_n" else x


def _dla_czestotliwosci(x, f):
    if x.klucz == "szcz" and x.domyslna > fala(f) / 40:
        return replace(x, domyslna=max(2.0, round(fala(f) / 40, 1)))
    if x.klucz == "fi_promiennika":
        return replace(x, domyslna=10.0 if f < 120 else 6.0 if f < 200 else 4.0)
    if x.klucz == "fi_linii":
        return replace(x, domyslna=min((6.0, 8.0, 10.0, 12.0, 16.0, 20.0), key=lambda d: abs(d - fala(f) / 45)))
    return x


def uzupelnij(rodzina, p):
    """Dopisuje do ustawień to, co wynika z wybranych części: promień kołnierza i skrócenie linii."""
    f = (p["dol"] + p["gora"]) / 2
    domyslne = {x.klucz: x.domyslna for x in pola_konstrukcji(rodzina, f)}
    gniazdo = GNIAZDA.get(p.get("gniazdo", domyslne["gniazdo"]))
    linia = p.get("linia", domyslne.get("linia", domyslna_linia(f)))
    return {**domyslne, "x": 220.0, "y": 220.0, "z": 220.0, **p, "f": f, "linia": linia, "szcz_gp": SZCZELINA_GP,
            "r_kolnierza": gniazdo.promien_otworow if gniazdo else 6.1, "vf": p.get("vf_wlasne") or LINIE_75[linia].vf}


def klucz_obliczen(rodzina, p):
    """Dwa projekty o tym samym kluczu mają te same prądy, więc wystarczy złożyć model od nowa."""
    metal = bool(rodzina.NOSNIK) and nosnik.material(rodzina, p) == nosnik.METAL
    pomijane = set(pola.MECHANICZNE) - set(pola.PRZY_METALU if metal or rodzina.KLUCZ == "krzyzowa" else ())
    return rodzina.KLUCZ, metal, tuple(sorted((k, v) for k, v in p.items() if k not in pomijane))


def policz(rodzina, p, postep=lambda u: None):
    """(wymiary z symulacji, dopasowanie, wynik)."""
    w, d = rodzina.dostroj(p, lambda u: postep(0.75 * u))
    return w, d, rodzina.oblicz(p, w, d, lambda u: postep(0.75 + 0.24 * u))


def zloz(rodzina, p, w, d):
    """Komplet części. Wymaga FreeCAD-a, dlatego import jest dopiero tutaj."""
    from . import montaz
    budowa = {"yagi": montaz.buduj_yagi, "krzyzowa": montaz.buduj_krzyzowa, "moxon": montaz.buduj_moxon, "dipol": montaz.buduj_dipol,
              "qq": montaz.buduj_quad, "delta": montaz.buduj_delta, "biquad": montaz.buduj_biquad, "double": montaz.buduj_podwojny,
              "biquad_yagi": montaz.buduj_biquad_yagi, "gp": montaz.buduj_gp, "piec_osmych": montaz.buduj_gp, "petlowy": montaz.buduj_petlowy, "petla": montaz.buduj_quad,
              "jpole": montaz.buduj_jpole, "qfh_ramiona": montaz.buduj_qfh, "lpda": montaz.buduj_lpda}[rodzina.KLUCZ]
    q = montaz.Projekt(rodzina, p, rodzina.wykonanie(p, w), d)
    budowa(q)
    from .audyt_montazu import uwagi_rf
    q.uwagi.extend(uwagi_rf(q))
    from .wzorce import uwagi_projektu
    q.uwagi.extend(uwagi_projektu(rodzina.KLUCZ,p))
    if q.moc.stopien and p["f"] > 300:
        q.uwagi.append(T("UWAGA RF: grubszy plastik tuż przy elementach może obniżyć rezonans, a model go nie liczy. Zmierz antenę i popraw „Skala wykonania”."))
    return q


__all__ = ["RODZINY", "Pole", "klucz_obliczen", "pasuje", "pola_konstrukcji", "policz", "uzupelnij", "zloz"]
