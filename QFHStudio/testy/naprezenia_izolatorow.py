"""Naprężenia w izolatorach metodą elementów skończonych: siatka gmsh, obliczenia CalculiX. Uruchamianie jak w sprawdz_konstrukcje.py.

Potrzebne programy `gmsh` i `ccx` w ścieżce. Materiał jest jednorodny (PETG, 2000 MPa), więc wynik porównuje kształty,
a nie zastępuje próby prawdziwego wydruku, w którym warstwy trzymają się słabiej.
SILA to obciążenie w niutonach, domyślnie 300.
"""
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import FreeCAD  # noqa: F401  uruchamia jądro CAD
import numpy as np
from qfh_studio.konstrukcje.izolatory import Izolator
from qfh_studio.konstrukcje.wytrzymalosc import JAJKO, PLYTKA, ZEBROWANY

DRUT, POD_DRUTEM = 2.26, 1.0        # mm; bliżej drutu niż 1 mm rządzi sam docisk, liczony osobno
OPCJE_SIATKI = "Mesh.MeshSizeMin=1.0;\nMesh.MeshSizeMax=4.5;\nMesh.MeshSizeFromCurvature=10;\nMesh.ElementOrder=2;\nMesh.SecondOrderLinear=1;\n"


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


def sily(xyz, k, sila):
    """Drut i linka naciskają na dno swoich łuków prostopadle do niego; obie siły się równoważą."""
    wynik = np.zeros_like(xyz)
    # (łuk, y jego środka, strona wypukła, osie płaszczyzny łuku)
    for luk, y0, strona, plaszczyzna in ((k.drut, k.drut.srodek, 1, (1, 2)), (k.linka, k.szczyt_linki - k.linka.srodek, -1, (1, 0) if k.ksztalt == JAJKO else (1, 2))):
        a, c = (xyz[:, plaszczyzna[0]] - y0) * strona, xyz[:, plaszczyzna[1]]
        w_bok = xyz[:, 3 - sum(plaszczyzna)]
        ro = np.hypot(a, c)
        na_dnie = (a > 0) & (abs(np.hypot(ro - luk.promien, w_bok) - luk.r) < 0.06) & (luk.promien - ro > 0.766 * luk.r)
        nacisk = np.zeros_like(xyz)
        nacisk[na_dnie, plaszczyzna[0]] = -a[na_dnie] / ro[na_dnie] * strona
        nacisk[na_dnie, plaszczyzna[1]] = -c[na_dnie] / ro[na_dnie]
        wynik += nacisk * sila / abs(nacisk[:, 1].sum())
    return wynik


def policz(xyz, elementy, obciazenie):
    """Tensor naprężenia w każdym węźle, w MPa."""
    srodek = xyz[:, 1].mean()
    a, b, c = (int(np.argmin(np.linalg.norm(xyz - np.array(p), axis=1))) + 1 for p in ((0, srodek, 0), (0, xyz[:, 1].max(), 0), (0, srodek, xyz[:, 2].max())))
    with open("proba.inp", "w") as plik:
        plik.write("*NODE,NSET=NALL\n" + "".join(f"{i},{x:.6f},{y:.6f},{z:.6f}\n" for i, (x, y, z) in enumerate(xyz, 1)))
        plik.write("*ELEMENT,TYPE=C3D10,ELSET=EALL\n" + "".join(f"{i}," + ",".join(str(n + 1) for n in e) + "\n" for i, e in enumerate(elementy, 1)))
        plik.write("*MATERIAL,NAME=PETG\n*ELASTIC\n2000,0.38\n*SOLID SECTION,ELSET=EALL,MATERIAL=PETG\n*STEP\n*STATIC\n")
        # Trzy węzły odbierają bryle swobodę ruchu; siły się równoważą, więc prawie nic nie przenoszą.
        plik.write(f"*BOUNDARY\n{a},1,3\n{b},1,1\n{b},3,3\n{c},1,1\n*CLOAD\n")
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


def zbadaj(ksztalt, stopien, sila):
    k = Izolator(ksztalt, DRUT, 0.0, stopien)
    bryla = k.bryla()
    xyz, elementy = siatka(bryla)
    obciazenie = sily(xyz, k, sila)
    tensor = policz(xyz, elementy, obciazenie)
    dalej = odleglosc(xyz, xyz[np.linalg.norm(obciazenie, axis=1) > 0]) > POD_DRUTEM
    g = np.linalg.eigvalsh(tensor[dalej])
    zastepcze = np.sqrt(((g[:, 0] - g[:, 1]) ** 2 + (g[:, 1] - g[:, 2]) ** 2 + (g[:, 2] - g[:, 0]) ** 2) / 2)
    # Jajko stoi w druku na końcu, a pozostałe leżą, więc warstwy są prostopadłe do innej osi.
    os_warstw = 1 if ksztalt == JAJKO else 0
    warstwy = tensor[dalej][:, os_warstw, os_warstw]
    print(f"{ksztalt:10} stopień {stopien}: {bryla.Volume / 1000:4.0f} cm³, naprężenie zastępcze {zastepcze.max():5.1f} MPa, rozrywanie warstw {warstwy.max():4.1f} MPa", flush=True)


if __name__ == "__main__":
    sila = float(os.environ.get("SILA", "300"))
    print(f"Siła {sila:.0f} N, drut Ø {DRUT} mm")
    dom = os.getcwd()
    with TemporaryDirectory() as roboczy:
        os.chdir(roboczy)
        for ksztalt in (JAJKO, ZEBROWANY, PLYTKA):
            for stopien in range(3):
                zbadaj(ksztalt, stopien, sila)
        os.chdir(dom)
