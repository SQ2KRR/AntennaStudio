"""Siatka trójkątów do druku. Jedno miejsce decyduje, które siatki są dobre, więc część sprawdzona przy budowie na pewno da się zapisać."""
from qfh_studio.jezyk import T

# (odchyłka w mm, kąt w radianach). Kolejność od najładniejszej; ostatnie są grubsze, ale nadal poniżej warstwy druku.
DOKLADNOSCI = ((0.04, 0.2), (0.05, 0.15), (0.03, 0.25), (0.06, 0.3), (0.05, 0.27), (0.02, 0.12), (0.03, 0.35), (0.08, 0.32), (0.1, 0.2), (0.15, 0.3), (0.12, 0.4))
NAJWIEKSZA_LUKA = 6     # krawędzi; większa dziura to zgubiona ściana, a nie szczelina
PRZY_BUDOWIE = 4        # tyle dokładności próbuje budowa części; przy zapisie dochodzą następne


def _siatki(bryla, ile=None):
    import MeshPart     # moduł siatek ładuje się długo, a potrzebny jest dopiero przy budowie albo zapisie
    for liniowa, katowa in DOKLADNOSCI[:ile]:
        yield MeshPart.meshFromShape(Shape=bryla, LinearDeflection=liniowa, AngularDeflection=katowa)


def czysta(bryla):
    """Czy da się z niej zrobić siatkę szczelną i bez trójkątów, które się przecinają."""
    k = bryla.copy()
    k.translate(-k.BoundBox.Center)     # daleko od zera zaokrąglanie liczb samo robi przecięcia
    return any(s.isSolid() and not s.hasSelfIntersections() for s in _siatki(k, PRZY_BUDOWIE))


def szczelna(bryla):
    """Przy niektórych dokładnościach FreeCAD gubi w siatce całą ścianę albo krzyżuje trójkąty, więc próbujemy kilku."""
    szczelne, dziurawe = [], []
    for siatka in _siatki(bryla):
        if not siatka.isSolid():
            dziurawe.append(siatka)
        elif not siatka.hasSelfIntersections():
            return siatka
        else:
            szczelne.append(siatka)
    if szczelne:
        return min(szczelne, key=lambda s: len(s.getSelfIntersections()))
    # Na dnie zwoju gwintu zostają szczeliny o szerokości zero: brakuje pojedynczych trójkątów.
    for siatka in dziurawe:
        siatka.removeDuplicatedPoints()
        siatka.fillupHoles(NAJWIEKSZA_LUKA, 0)
        siatka.harmonizeNormals()
        if siatka.isSolid() and abs(siatka.Volume / bryla.Volume - 1) < 0.01:
            return siatka
    raise RuntimeError(T("Nie powstała szczelna siatka STL. Zmień lekko wymiary części."))
