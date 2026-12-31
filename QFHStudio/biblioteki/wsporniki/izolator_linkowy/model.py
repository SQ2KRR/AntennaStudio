"""Ten sam izolator, który trafia do dipola i Delta Loop na linkach, jako osobna część."""
from math import radians

from FreeCAD import Vector as V
import Part  # noqa: F401  ładuje bryły, zanim użyje ich moduł konstrukcji

from qfh_studio.jezyk import T
from qfh_studio.konstrukcje import wytrzymalosc
from qfh_studio.konstrukcje.izolatory import Izolator


def buduj(p):
    ksztalt = wytrzymalosc.IZOLATORY[round(p["ksztalt"]) - 1][0]
    k = Izolator(ksztalt, p["drut"], radians(p["kat"]) / 2, round(p["stopien"]) - 1)
    bryla = k.bryla()
    # Ustawienie jak do druku: jajko na płaskim końcu, pozostałe na płaskim boku.
    jajko = ksztalt == wytrzymalosc.JAJKO
    bryla.rotate(V(), V(1, 0, 0) if jajko else V(0, 1, 0), 90 if jajko else -90)
    bryla.translate(V(0, 0, -bryla.BoundBox.ZMin))
    return [(T("Izolator"), bryla, True)], [
        T("Trzyma na stałe ok. {0:.0f} N przy pełnym wypełnieniu, linka Ø {1:g} mm. To obliczenie, nie próba: obciąż izolator na ziemi, zanim go zawiesisz.").format(k.nosnosc, k.linka.d),
        T("PETG albo ASA, wypełnienie 100%. Bryła stoi już tak, jak ma leżeć na stole."),
        T("Drut i linkę przewlecz przez dwa osobne kanały i skręć ich końce.")]
