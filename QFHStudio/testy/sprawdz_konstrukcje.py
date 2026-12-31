"""Bryły wszystkich konstrukcji: poprawność, czysta siatka, brak kolizji i mieszczenie się na stole. Uruchom:

    freecadcmd -c "import runpy; runpy.run_path('testy/sprawdz_konstrukcje.py', run_name='__main__')"

Samo `freecadcmd plik.py` wykonuje plik dwa razy i przemilcza wyjątki.

Kolejne argumenty w zmiennej KONSTRUKCJE (np. „yagi,qq”) zawężają próbę. PELNA=0 to jeden wariant na pasmo,
a PELNA=moc to każdy stopień i styl wzmocnienia, także z obejmami dzielonymi i na szpilkach. STYL=sruby zostawia tylko ten styl.
"""
import itertools
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import FreeCAD  # noqa: F401  uruchamia jądro CAD
from qfh_studio import konstrukcje as k
from qfh_studio.konstrukcje import nosnik
from qfh_studio.konstrukcje.bryly import poprawna
from qfh_studio.konstrukcje.rysunki_czesci import cel
from qfh_studio.siatka import czysta

PASMA = {"yagi": ((144, 146), (430, 440), (1290, 1300), (2400, 2483.5)), "qq": ((50, 51), (144, 146), (430, 440), (1290, 1300), (2400, 2483.5)),
         "moxon": ((50, 51), (144, 146), (430, 440), (1290, 1300)), "delta": ((5.9, 6.2), (14, 14.35), (144, 146), (430, 440), (1290, 1300)),
         "biquad": ((430, 440), (863, 870), (2400, 2483.5), (5150, 5850)), "double": ((863, 870), (2400, 2483.5), (5150, 5850)),
         "biquad_yagi": ((1290, 1300), (2400, 2483.5), (5150, 5350)), "lpda": ((88, 108), (118, 136.975), (144, 440), (470, 694), (1000, 3000)),
         "krzyzowa": ((144, 146), (435, 438)), "gp": ((50, 52), (88, 108), (144, 146), (430, 440), (2400, 2483.5)), "dipol": ((7, 7.2), (144, 146), (430, 440), (2400, 2483.5)),
         "petlowy": ((50, 52), (88, 108), (144, 146), (430, 440)), "petla": ((88, 108), (144, 146), (430, 440)), "piec_osmych": ((88, 108), (144, 146), (430, 440)),
         "jpole": ((50, 52), (88, 108), (144, 146), (174, 230)), "qfh_ramiona": ((88, 108), (136.5, 138.5), (174, 230))}
# Odstęp z pasowania to 0,15 mm na stronę, więc stykające się części mają objętość wspólną równą zeru.
NAJWIEKSZA_KOLIZJA = 0.02       # mm³
NAJWIEKSZY_SCISK = 0.25         # część objętości uszczelki
POMIJANE = {("kabel", "druk"), ("kabel", "kabel")}  # kabel jest giętki, w podglądzie zakręca pod kątem prostym


def warianty(rodzina, f):
    """Każde złącze z każdym miejscem i każdy nośnik, bez mnożenia wszystkiego przez wszystko."""
    pola = {x.klucz: x for x in k.pola_konstrukcji(rodzina, f)}
    yield {}
    for nazwa in ("nosnik", "material_n", "gniazdo", "miejsce", "pokrycie_w", "ile_szpilek", "szpilka_m", "ile"):
        for wartosc, _ in pola[nazwa].opcje if nazwa in pola else ():
            zmiany = {nazwa: wartosc}
            if nazwa in ("ile_szpilek", "szpilka_m"):
                if "szpilka" not in dict(pola["nosnik"].opcje):
                    continue
                zmiany["nosnik"] = "szpilka"
            yield zmiany
    if "miejsce" in pola:
        for g in {"sma2", "n4", "bnc"} & {klucz for klucz, _ in pola["gniazdo"].opcje}:
            yield {"gniazdo": g, "miejsce": "koniec"}


def wzmocnienia(rodzina, f):
    """Stopnie i style, a do nich te nośniki, na których wzmocniona część ma najmniej miejsca."""
    pola = {x.klucz: x for x in k.pola_konstrukcji(rodzina, f)}
    nosniki = [{}]
    if "nosnik" in pola:
        nosniki += [{"nosnik": x} for x in ("rurka_izol", "szpilka") if x in dict(pola["nosnik"].opcje)]
    if "obejmy_n" in pola:
        nosniki.append({"nosnik": "rurka_izol", "obejmy_n": "dzielone"})
    if "izolator" in pola:
        nosniki = [{"izolator": x, "pokrycie_w": "tpu"} for x, _ in pola["izolator"].opcje] + [{"pokrycie_w": "tpu", "gniazdo": "kabel"}, {"gniazdo": "bnc"}]
    nosniki.append({"material_srub_masztu": "pa"})
    for stopien, _ in pola["moc"].opcje[1:]:
        for styl in (x for x, _ in pola["styl"].opcje if os.environ.get("STYL", x) == x):
            for n in nosniki:
                yield {"moc": stopien, "styl": styl, **n}


def objetosc_wspolna(a, c):
    """Bryła po bryle: na złożeniu z wielu stycznych kawałków jądro CAD potrafi się wywrócić."""
    return sum(x.common(y).Volume for x in a.Solids for y in c.Solids if x.BoundBox.intersect(y.BoundBox))


def kolizje(czesci):
    for a, c in itertools.combinations([x for x in czesci if not x.ksztalt.isNull()], 2):
        if not (a.druk or c.druk) or {(a.rodzaj, c.rodzaj), (c.rodzaj, a.rodzaj)} & POMIJANE:
            continue
        if not a.ksztalt.BoundBox.intersect(c.ksztalt.BoundBox):
            continue
        if "Wkręt" in a.nazwa or "Wkręt" in c.nazwa:
            continue        # wkręt samogwintujący z założenia wcina się w plastik
        wspolna = objetosc_wspolna(a.ksztalt, c.ksztalt)
        if _scisk(a, c, wspolna) or _scisk(c, a, wspolna):
            continue
        if wspolna > NAJWIEKSZA_KOLIZJA:
            yield f"{a.nazwa} × {c.nazwa}: {wspolna:.3f} mm³"


def _scisk(uszczelka, druga, wspolna):
    """Uszczelka jest narysowana w stanie swobodnym, więc to, co ją dociska, ma w nią wchodzić. W rowku korpusu musi się mieścić cała."""
    return uszczelka.nazwa.startswith("Uszczelka") and not druga.nazwa.startswith("Puszka") and wspolna < NAJWIEKSZY_SCISK * uszczelka.ksztalt.Volume


def rozjazd_nosnika(q):
    """Metal policzony w symulacji musi stać w modelu w tym samym miejscu."""
    osie = [c.ksztalt.BoundBox.Center for c in q.czesci if c.rodzaj == "nosnik" and ("Nośnik" in c.nazwa or "Pręt gwintowany" in c.nazwa)]
    for x in nosnik.walce(nosnik.Plan(q.rodzina, q.p, q.w, q.dopasowanie)):
        if not any(abs(o.y - x.y) < 0.01 and abs(o.z - x.z) < 0.01 for o in osie):
            yield f"symulacja widzi nośnik w ({x.y:.1f}, {x.z:.1f}), a w modelu go tam nie ma"


def sprawdz(rodzina, dol, gora, zmiany):
    p = k.uzupelnij(rodzina, {"dol": dol, "gora": gora, **zmiany})
    w = rodzina.start(p)
    d = rodzina._dopasowania(p)[0]
    q = k.zloz(rodzina, p, w, d)
    bledy = []
    for c in q.czesci:
        if c.druk and (len(c.ksztalt.Solids) != 1 or not poprawna(c.ksztalt)):
            bledy.append(f"niepoprawna bryła {c.nazwa}")
        if c.druk and not czysta(c.ksztalt):
            bledy.append(f"{c.nazwa}: siatka do druku ma dziury albo przecina sama siebie")
        if c.druk and not cel(c.nazwa):
            bledy.append(f"{c.nazwa}: arkusz „Drukuj i kup” nie mówi, po co ta część")
        if c.druk:
            r = c.ksztalt.BoundBox
            if sorted((r.XLength, r.YLength, r.ZLength))[1] > 220 or max(r.XLength, r.YLength, r.ZLength) > 220.1:
                bledy.append(f"{c.nazwa} nie mieści się na stole: {r.XLength:.0f} × {r.YLength:.0f} × {r.ZLength:.0f}")
    if not any(c.rodzaj == "zlacze" for c in q.czesci) and p["gniazdo"] != "kabel":
        bledy.append("brak złącza w modelu")
    return q, bledy + list(rozjazd_nosnika(q)) + list(kolizje(q.czesci))


if __name__ == "__main__":
    wybrane = [x for x in os.environ.get("KONSTRUKCJE", "").split(",") if x] or list(k.RODZINY)
    zle = odmowy = razem = 0
    for klucz in wybrane:
        r = k.RODZINY[klucz]
        for pasmo in PASMA[klucz]:
            for zmiany in {"1": warianty, "moc": wzmocnienia}.get(os.environ.get("PELNA", "1"), lambda *_: [{}])(r, pasmo[1]):
                t = time.time()
                razem += 1
                try:
                    q, bledy = sprawdz(r, *pasmo, zmiany)
                except ValueError as odmowa:
                    odmowy += 1
                    print(f"  – {klucz} {pasmo[0]} {zmiany}: {odmowa}", flush=True)
                    continue
                except Exception as blad:
                    zle += 1
                    print(f"  X {klucz} {pasmo[0]} {zmiany}: {type(blad).__name__} {blad}", flush=True)
                    continue
                if bledy:
                    zle += 1
                    print(f"  X {klucz} {pasmo[0]} {zmiany}: " + "; ".join(bledy[:4]), flush=True)
        print(f"{klucz}: gotowe", flush=True)
    print(f"KONSTRUKCJE: {razem} wariantów, błędów {zle}, odmów z wyjaśnieniem {odmowy}")
