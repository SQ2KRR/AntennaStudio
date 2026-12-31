"""Każda antena w każdym paśmie, na które program ją proponuje: strojenie, bryły i dane do pliku.

Uruchamianie jak w sprawdz_konstrukcje.py. Zmienna CZESC („0/2”, „1/2”) dzieli próbę na procesy.
"""
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from sprawdz_konstrukcje import kolizje
from qfh_studio import katalog, konstrukcje as k
from qfh_studio.konstrukcje import zapis

STOL, SWR_CEL = 220.1, 2.0


def pary():
    znane = set()
    for kategoria, pasma in katalog.PASMA.items():
        if kategoria in (katalog.GNSS, katalog.CZESCI):
            continue
        for nazwa, (dol, gora) in pasma.items():
            for klucz, r in k.RODZINY.items():
                if not k.pasuje(r, dol, gora, kategoria in katalog.ODBIORCZE) and (klucz, dol, gora) not in znane:
                    znane.add((klucz, dol, gora))
                    yield nazwa, r, dol, gora


def sprawdz(r, dol, gora):
    p = k.uzupelnij(r, {"dol": dol, "gora": gora})
    w, d, o = k.policz(r, p)
    q = k.zloz(r, p, w, d)
    # Zapis i odczyt mają oddać dokładnie ten sam wynik.
    assert zapis.ze_slownika(json.loads(json.dumps(zapis.do_slownika(r, p, w, d, o))))[4].swr == o.swr
    bledy = list(kolizje(q.czesci))
    for c in q.czesci:
        if c.druk:
            ramka = c.ksztalt.BoundBox
            boki = sorted((ramka.XLength, ramka.YLength, ramka.ZLength))
            if boki[2] > STOL or not c.ksztalt.isValid() or len(c.ksztalt.Solids) != 1:
                bledy.append(f"{c.nazwa}: {boki}")
    return o, d, bledy


if __name__ == "__main__":
    ktora, ile = map(int, os.environ.get("CZESC", "0/1").split("/"))
    zle = ponad = 0
    wybrane = [x for x in os.environ.get("KONSTRUKCJE", "").split(",") if x]
    lista = [x for x in pary() if not wybrane or x[1].KLUCZ in wybrane][ktora::ile]
    for nazwa, r, dol, gora in lista:
        t = time.time()
        try:
            o, d, bledy = sprawdz(r, dol, gora)
        except Exception as blad:
            zle += 1
            print(f"X {nazwa} {r.KLUCZ}: {type(blad).__name__} {blad}", flush=True)
            continue
        zle += bool(bledy)
        ponad += o.swr > SWR_CEL
        znak = "X" if bledy else "▲" if o.swr > SWR_CEL else "●"
        print(f"{znak} {nazwa:20} {r.KLUCZ:12} SWR {min(o.swr, 99):5.2f} (środek {min(o.srodek.swr, 99):.2f})  {o.srodek.zysk:5.1f} dBi  {d.klucz:7} {time.time() - t:5.1f} s "
              f"{'' if o.zbiezny else 'NIEZBIEŻNY '}{'; '.join(bledy[:3])}", flush=True)
    print(f"KATALOG: {len(lista)} projektów, błędów {zle}, powyżej celu SWR {ponad}")
