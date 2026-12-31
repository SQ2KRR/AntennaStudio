"""Naprężenia w izolatorach i w koronie puszki metodą elementów skończonych: siatka gmsh, obliczenia CalculiX. Uruchamianie jak w sprawdz_konstrukcje.py.

Potrzebne programy `gmsh` i `ccx` w ścieżce. Materiał jest jednorodny (PETG, 2000 MPa), więc wynik porównuje kształty,
a nie zastępuje próby prawdziwego wydruku, w którym warstwy trzymają się słabiej.
Podajemy naprężenie, które przekracza mniej niż 10 mm³ plastiku: maksimum z jednego węzła zależy głównie od siatki.
SILA to obciążenie w niutonach, domyślnie 300, a SIATKA to liczba elementów na pełny łuk (do sprawdzenia, czy wynik od niej nie zależy).
"""
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import FreeCAD  # noqa: F401  uruchamia jądro CAD
import numpy as np
from qfh_studio.konstrukcje import bryly as b
from qfh_studio.konstrukcje.izolatory import Izolator
from qfh_studio.konstrukcje.puszka import Puszka
from qfh_studio.konstrukcje.wytrzymalosc import JAJKO, PLYTKA, ZEBROWANY, Moc

POMIJANA_OBJETOSC = 10.0            # mm³
DRUT, POD_DRUTEM = 2.26, 1.0        # mm; bliżej drutu niż 1 mm rządzi sam docisk, liczony osobno
OPCJE_SIATKI = "Mesh.MeshSizeMin=0.6;\nMesh.MeshSizeMax=4.5;\nMesh.MeshSizeFromCurvature=" + os.environ.get("SIATKA", "11") + ";\nMesh.ElementOrder=2;\nMesh.SecondOrderLinear=1;\n"


def siatka(bryla):
    """(położenia węzłów, numery węzłów czworościanów liczone od zera)."""
    bryla.exportStep("izolator.step")
    Path("izolator.geo").write_text(OPCJE_SIATKI + 'Merge "izolator.step";\n')
    subprocess.run(["gmsh", "izolator.geo", "-3", "-order", "2", "-format", "inp", "-o", "siatka.inp"], capture_output=True, check=True)
    wezly, elementy, dzial, zebrane = {}, [], "", []
    for wiersz in open("siatka.inp"):
        if wiersz.startswith("*"):
            naglowek = wiersz.upper().replace(" ", "")
            dzial = "wezly" if naglowek.startswith("*NODE") else "elementy" if "TYPE=C3D10" in naglowek else ""
            continue
        liczby = [x for x in wiersz.replace(" ", "").strip().split(",") if x]
        if dzial == "wezly":
            wezly[int(liczby[0])] = [float(x) for x in liczby[1:4]]
        elif dzial == "elementy":
            # Jeden element zajmuje dwa wiersze: numer i dziesięć węzłów.
            zebrane += liczby
            while len(zebrane) >= 11:
                elementy.append([int(x) for x in zebrane[1:11]])
                zebrane = zebrane[11:]
    uzyte = sorted({n for e in elementy for n in e})
    numer = {n: i for i, n in enumerate(uzyte)}
    return np.array([wezly[n] for n in uzyte]), [[numer[n] for n in e] for e in elementy]


def luki_izolatora(k):
    """[(łuk, y jego środka, strona wypukła, osie płaszczyzny łuku)]"""
    return [(k.drut, k.drut.srodek, 1, (1, 2)), (k.linka, k.szczyt_linki - k.linka.srodek, -1, (1, 0) if k.ksztalt == JAJKO else (1, 2))]


def sily(xyz, luki, sila):
    """Drut i linka naciskają na dno swoich łuków prostopadle do niego; obie siły się równoważą."""
    wynik = np.zeros_like(xyz)
    for luk, y0, strona, plaszczyzna in luki:
        a, c = (xyz[:, plaszczyzna[0]] - y0) * strona, xyz[:, plaszczyzna[1]]
        w_bok = xyz[:, 3 - sum(plaszczyzna)]
        ro = np.hypot(a, c)
        na_dnie = (a > 0) & (abs(np.hypot(ro - luk.promien, w_bok) - luk.r) < 0.06) & (luk.promien - ro > 0.766 * luk.r)
        nacisk = np.zeros_like(xyz)
        nacisk[na_dnie, plaszczyzna[0]] = -a[na_dnie] / ro[na_dnie] * strona
        nacisk[na_dnie, plaszczyzna[1]] = -c[na_dnie] / ro[na_dnie]
        wynik += nacisk * sila / abs(nacisk[:, 1].sum())
    return wynik


def podpory(xyz):
    """Trzy węzły, które odbierają bryle swobodę ruchu: jeden w środku i dwa na skrajach."""
    srodek = xyz[:, 1].mean()
    return [int(np.argmin(np.linalg.norm(xyz - np.array(p), axis=1))) for p in ((0, srodek, 0), (0, xyz[:, 1].max(), 0), (0, srodek, xyz[:, 2].max()))]


def policz(xyz, elementy, obciazenie):
    """Tensor naprężenia w każdym węźle, w MPa."""
    n1, n2, n3 = (n + 1 for n in podpory(xyz))
    with open("proba.inp", "w") as plik:
        plik.write("*NODE,NSET=NALL\n" + "".join(f"{i},{x:.6f},{y:.6f},{z:.6f}\n" for i, (x, y, z) in enumerate(xyz, 1)))
        plik.write("*ELEMENT,TYPE=C3D10,ELSET=EALL\n" + "".join(f"{i}," + ",".join(str(n + 1) for n in e) + "\n" for i, e in enumerate(elementy, 1)))
        plik.write("*MATERIAL,NAME=PETG\n*ELASTIC\n2000,0.38\n*SOLID SECTION,ELSET=EALL,MATERIAL=PETG\n*STEP\n*STATIC,SOLVER=ITERATIVE CHOLESKY\n")
        plik.write(f"*BOUNDARY\n{n1},1,3\n{n2},1,1\n{n2},3,3\n{n3},1,1\n*CLOAD\n")
        plik.writelines(f"{i},{j},{v:.7g}\n" for i, f in enumerate(obciazenie, 1) for j, v in enumerate(f, 1) if v)
        plik.write("*EL FILE\nS\n*END STEP\n")
    subprocess.run(["ccx", "proba"], capture_output=True, check=True)
    tensor, czyta = np.zeros((len(xyz), 3, 3)), False
    for wiersz in open("proba.frd"):
        if wiersz.startswith(" -4"):
            czyta = wiersz.split()[1] == "STRESS"
        elif wiersz.startswith(" -3"):
            czyta = False
        elif czyta and wiersz.startswith(" -1"):
            xx, yy, zz, xy, yz, zx = (float(wiersz[13 + 12 * j:25 + 12 * j]) for j in range(6))
            tensor[int(wiersz[3:13]) - 1] = [[xx, xy, zx], [xy, yy, yz], [zx, yz, zz]]
    return tensor


def odleglosc(xyz, od):
    czesci = [np.sqrt(((xyz[i:i + 2000, None] - od[None]) ** 2).sum(2)).min(1) for i in range(0, len(xyz), 2000)]
    return np.concatenate(czesci)


def objetosci(xyz, elementy):
    """Ile mm³ przypada na każdy węzeł."""
    e = np.array(elementy)
    a, c, d, f = (xyz[e[:, i]] for i in range(4))
    czesc = abs(np.einsum("ij,ij->i", np.cross(c - a, d - a), f - a)) / 60
    return np.bincount(e.ravel(), np.repeat(czesc, 10), len(xyz))


def miarodajne(naprezenie, objetosc):
    """Największa wartość po odrzuceniu najbardziej wytężonych 10 mm³."""
    kolejno = np.argsort(-naprezenie)
    return naprezenie[kolejno[np.searchsorted(np.cumsum(objetosc[kolejno]), POMIJANA_OBJETOSC)]]


def zbadaj(ksztalt, stopien, sila):
    k = Izolator(ksztalt, DRUT, 0.0, stopien)
    # Jajko stoi w druku na końcu, a pozostałe leżą, więc warstwy są prostopadłe do innej osi.
    opisz(ksztalt, stopien, k.bryla(), luki_izolatora(k), sila, 1 if ksztalt == JAJKO else 0)


def zbadaj_korone(stopien, sila):
    """Dwa druty ciągną koronę w przeciwne strony. Skrzynka pod nią nie bierze w tym udziału, więc jest ucięta."""
    p = Puszka(0.0, DRUT, None, 5.0, True, Moc(stopien))
    korona = p.korpus().common(b.blok((-60, 60), (-200, 200), (p.zg - 8, 100)))
    opisz("korona", stopien, korona, [(p.ucho, p.y_ucha, -1, (1, 2)), (p.ucho, -p.y_ucha, 1, (1, 2))], sila, 0)


def opisz(nazwa, stopien, bryla, luki, sila, os_warstw):
    xyz, elementy = siatka(bryla)
    obciazenie = sily(xyz, luki, sila)
    tensor = policz(xyz, elementy, obciazenie)
    # Siatka nie jest symetryczna, więc podpory przenoszą resztki siły i w jednym węźle pokazują naprężenie, którego w wydruku nie ma.
    dalej = (odleglosc(xyz, xyz[np.linalg.norm(obciazenie, axis=1) > 0]) > POD_DRUTEM) & (odleglosc(xyz, xyz[podpory(xyz)]) > 3.0)
    g = np.linalg.eigvalsh(tensor[dalej])
    zastepcze = np.sqrt(((g[:, 0] - g[:, 1]) ** 2 + (g[:, 1] - g[:, 2]) ** 2 + (g[:, 2] - g[:, 0]) ** 2) / 2)
    warstwy, objetosc = tensor[dalej][:, os_warstw, os_warstw], objetosci(xyz, elementy)[dalej]
    print(f"{nazwa:10} stopień {stopien}: {bryla.Volume / 1000:4.0f} cm³, naprężenie zastępcze {miarodajne(zastepcze, objetosc):5.1f} MPa, rozrywanie warstw {miarodajne(warstwy, objetosc):4.1f} MPa", flush=True)


if __name__ == "__main__":
    sila = float(os.environ.get("SILA", "300"))
    print(f"Siła {sila:.0f} N, drut Ø {DRUT} mm")
    dom = os.getcwd()
    with TemporaryDirectory() as roboczy:
        os.chdir(roboczy)
        for ksztalt in (JAJKO, ZEBROWANY, PLYTKA):
            for stopien in range(3):
                zbadaj(ksztalt, stopien, sila)
        for stopien in range(3):
            zbadaj_korone(stopien, sila)
        os.chdir(dom)
