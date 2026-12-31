"""Kontrola plików STL dostarczonych do druku. Uruchom z katalogiem rozpakowanej paczki modeli jako argumentem.

Paczka 12.0 ma plik `wykaz_stl.txt` z jawnym wykazem: zestaw plików na dysku musi być dokładnie taki jak w wykazie.
Paczka odniesienia 11.0 wykazu nie ma; dla niej zostaje dawna kontrola liczby plików (24).
Każda siatka musi być zamknięta, a nakrętka i próbki muszą mieć zwoje: sama poprawna siatka tego nie dowodzi.
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

WYKAZ = "wykaz_stl.txt"
GWINT_M20 = 20.0
STARE_Z_GWINTEM = ("docisk", "nakretka", "trzpien", "walec")                # nazwy z paczki 11.0, gwint między z = 1 a 7 mm
NOWE_Z_GWINTEM = ("_docisk", "probka_pierscienia", "probka_trzpienia")       # końcówki nazw z paczki 12.0


def trojkaty_z(plik):
    trojkaty = np.fromfile(plik, dtype="3f4,(3,3)f4,u2", offset=84)["f1"]
    assert len(trojkaty) > 0 and np.isfinite(trojkaty).all(), plik
    return trojkaty


def zamknieta(trojkaty, plik):
    """Każda krawędź należy do dokładnie dwóch trójkątów i biegnie w nich w przeciwne strony."""
    _, indeksy = np.unique(trojkaty.reshape(-1, 3), axis=0, return_inverse=True)
    boki = Counter((a, b) for i, j, k in indeksy.reshape(-1, 3) for a, b in ((i, j), (j, k), (k, i)))
    assert all(a != b and n == 1 and boki[b, a] == 1 for (a, b), n in boki.items()), plik


def zwoje(punkty, plik, od_z=None, do_z=None):
    """W pasie promieni gwintu M20 × 1,5 są wierzchołki na wielu wysokościach i na całej głębokości zarysu."""
    r = np.linalg.norm(punkty[:, :2], axis=1)
    w_pasie = (r > GWINT_M20 / 2 - 1.0) & (r < GWINT_M20 / 2 + 1.0)
    if od_z is not None:
        w_pasie &= (punkty[:, 2] > od_z) & (punkty[:, 2] < do_z)
    promienie = r[w_pasie]
    assert len(np.unique(punkty[w_pasie, 2])) > 100, f"{plik}: w miejscu gwintu nie ma zwojów"
    assert np.ptp(promienie) > 0.7 and 9 <= min(promienie) < 9.4 and 9.8 < max(promienie) < 10.2, f"{plik}: zarys gwintu {min(promienie):.2f}-{max(promienie):.2f} mm"
    return min(promienie), max(promienie)


def sprawdz(plik):
    trojkaty = trojkaty_z(plik)
    zamknieta(trojkaty, plik)
    punkty = trojkaty.reshape(-1, 3).astype(float)
    opis = ""
    if plik.stem in STARE_Z_GWINTEM:
        opis = " gwint %.2f-%.2f mm" % zwoje(punkty, plik, 1, 7)
    elif plik.stem.endswith(NOWE_Z_GWINTEM):
        # Części leżą na stole obok siebie, więc oś gwintu to środek ich obrysu, a nie początek układu.
        punkty[:, :2] -= (punkty[:, :2].min(axis=0) + punkty[:, :2].max(axis=0)) / 2
        opis = " gwint %.2f-%.2f mm" % zwoje(punkty, plik)
    print(f"{plik.name}: siatka zamknięta, {len(trojkaty)} trójkątów{opis}")


def pliki_paczki(folder):
    pliki = sorted(folder.rglob("*.stl"))
    wykaz = folder / WYKAZ
    if not wykaz.exists():
        assert len(pliki) == 24, f"paczka odniesienia 11.0 ma 24 pliki STL, a tu jest {len(pliki)}"
        return pliki
    oczekiwane = {wiersz.strip() for wiersz in wykaz.read_text(encoding="utf-8").splitlines() if wiersz.strip()}
    obecne = {plik.relative_to(folder).as_posix() for plik in pliki}
    assert obecne == oczekiwane, f"brakuje: {sorted(oczekiwane - obecne)}; nadmiarowe: {sorted(obecne - oczekiwane)}"
    return pliki


if __name__ == "__main__":
    wszystkie = pliki_paczki(Path(sys.argv[1]))
    for plik in wszystkie:
        sprawdz(plik)
    print(f"Sprawdzono {len(wszystkie)} plików STL.")
