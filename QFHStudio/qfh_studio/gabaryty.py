"""Gabaryty rzeczywistych brył. Metal liczy się do złożenia, ale nie do druku."""
from qfh_studio.jezyk import T, znak
from . import obiekty

LUZ_NUMERYCZNY = 1e-5
LUZNE = ('szablon_', 'para_', 'probka', 'zacisk', 'slupek')


def ramka(bryla):
    # Zwykła BoundBox może objąć punkty sterujące splajnu poza anteną.
    return bryla.optimalBoundingBox(False, False)


def wymiary(b):
    return b.XLength, b.YLength, b.ZLength


def pomiar(projekt):
    grupa = hasattr(projekt, 'Wytworzone')
    czesci = projekt.Wytworzone if grupa else obiekty.czesci(projekt)
    wydruki = []
    calosc = None
    for czesc in czesci:
        bryla = obiekty.ksztalt_czesci(czesc)
        if bryla.isNull():
            continue
        if grupa or not czesc.Rodzaj.startswith(LUZNE):
            if calosc is None:
                calosc = ramka(bryla)
            else:
                calosc.add(ramka(bryla))
        if 'Shape' in czesc.PropertiesList and (grupa or czesc.Rodzaj not in obiekty.METALOWE):
            druk = bryla if grupa else obiekty.bryla_do_druku(czesc)
            wydruki.append((czesc.Label, wymiary(ramka(druk))))
    if calosc is None:
        raise ValueError(T('Brak geometrii do pomiaru.'))
    return wymiary(calosc), wydruki


POZA_POLEM = T('Poza polem w tym ułożeniu')


def rozmiar(liczby):
    return ' × '.join(f'{x:.2f}'.rstrip('0').rstrip('.').replace(".", znak()) for x in liczby) + ' mm'


def ocena(wymiar, pole):
    def pasuje(a):
        return all(x <= y + LUZ_NUMERYCZNY for x, y in zip(a, pole))
    if pasuje(wymiar):
        return 'OK'
    x, y, z = wymiar
    if pasuje((y, x, z)):
        return T('Obróć na stole o 90°')
    return POZA_POLEM


def srednica_qfh(projekt):
    """Przybliżony obrys wirujący szkieletu z drutem, bez podstawy i osłony."""
    if 'Podwojna' not in projekt.PropertiesList or hasattr(projekt,'Miejsce'):
        return None
    p = obiekty.odczytaj(projekt)
    if not p.qfh or not obiekty.obl.uloz(p).miesci_sie:
        return None
    r2 = 0
    for czesc in obiekty.czesci(projekt):
        if czesc.Rodzaj in ('walec','druty'):
            ksztalt = obiekty.ksztalt_czesci(czesc)
            if not ksztalt.Placement.isIdentity():
                return None
            punkty = ksztalt.tessellate(0.05)[0]
            r2 = max(r2, max((q.x*q.x + q.y*q.y for q in punkty), default=0))
    return 2*r2**0.5 if r2 else None
