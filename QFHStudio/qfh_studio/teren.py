"""Połączenie szkieletu QFH z talerzem: wsuwane, gwintowane, z nakrętką od spodu albo w jednej bryle.

Płaszczyzna z = 0 to wierzch talerza. Trzpień wkręcany stoi w gnieździe nad talerzem i opiera się kołnierzem na jego czole.
Trzpień z nakrętką przechodzi przez talerz, a kołnierz leży na talerzu. Szkielet i kabel się wtedy nie obracają.
"""
from math import cos, pi, sin

import FreeCAD as App
import Part

from qfh_studio.jezyk import T

from .montaz import gwinty

V = App.Vector

WSUWANA, GWINT, NAKRETKA, JEDNA = "wsuwana", "gwint", "nakretka", "jedna"
KONSTRUKCJE = (WSUWANA, GWINT, NAKRETKA, JEDNA)
# Średnica: skok. Skoki drobnozwojne z ISO 261. Skoku, śrub ani złączy nie skalujemy razem z anteną.
ROZMIARY = {10: 1.0, 12: 1.5, 16: 1.5, 20: 1.5, 24: 1.5, 30: 2.0, 36: 2.0}
NA_NAKRETKE = (16, 20, 24)      # mniejszy trzpień jest za słaby na dokręcanie od spodu, większy nie mieści się w komorze
KANALY = {10: 1.5, 12: 2.0}     # promień kanału kabla w małych trzpieniach; w pozostałych d/2 - 4, najwyżej 6 mm
ZWOJE, ZWOJE_NAKRETKI = 8, 5
KOLNIERZ = 4.0                  # wysokość kołnierza oporowego
POD_GWINTEM = 2.0               # tyle plastiku musi zostać między dnem gwintu a kanałem kabla
OBOK_ROWKA = 1.2                # najcieńsza ścianka między rowkiem O-ringu a gwintem albo brzegiem
SZNUR_ORINGU = 2.0              # przekrój kupnego O-ringu pod kołnierzem
ROWEK = (2.6, 1.6)              # szerokość i głębokość rowka czołowego: 20% ścisku i miejsce na boki
WTYK_SMA = 9.5                  # średnica, przez którą przechodzi zaciśnięty wtyk SMA
LUZ_MIN, LUZ_MAX = 0.05, 0.45


def konstrukcja(m):
    """Która z czterech konstrukcji wynika z pól mechaniki."""
    if m.jednoczesciowa:
        return JEDNA
    if not m.stopka_m:
        return WSUWANA
    return NAKRETKA if m.obrotowa else GWINT


def pola_konstrukcji(rodzaj, gwint=20):
    """Pola mechaniki dla wybranej konstrukcji. Rozmiar gwintu zostaje taki, jaki wybrał użytkownik."""
    return dict(jednoczesciowa=rodzaj == JEDNA, obrotowa=rodzaj == NAKRETKA,
                stopka_m=(gwint or 20) if rodzaj in (GWINT, NAKRETKA) else 0)


def kanal(d):
    return KANALY.get(d, min(6.0, d / 2 - 4.0))


def promien_kolnierza(d):
    """Kołnierz przykrywa rowek O-ringu z zapasem po obu stronach."""
    return d / 2 + 5.5


def promien_nakretki(d):
    return d / 2 + 4.0


def oring(d):
    """(średnica wewnętrzna, przekrój) kupnego O-ringu pod kołnierz."""
    return d + 4.0, SZNUR_ORINGU


def wymiary(m):
    """(gwint, długość zazębienia, promień kołnierza, promień kanału kabla)"""
    d = m.stopka_m
    g = gwinty.Gwint(f"M{d}", d, ROZMIARY[d])
    return g, ZWOJE * g.skok, promien_kolnierza(d), kanal(d)


def dlugosc_trzpienia(m, talerz):
    """Tyle gwintu wystaje z kołnierza: przez talerz i nakrętkę albo na osiem zwojów w gnieździe."""
    g, h, _, _ = wymiary(m)
    return talerz + (ZWOJE_NAKRETKI + 1) * g.skok if m.obrotowa else h


def zastrzezenia(m, o, r_komory, talerz):
    """Powody, dla których tego połączenia nie da się zbudować. Pusta lista oznacza, że wymiary do siebie pasują."""
    g, h, r, k = wymiary(m)
    d, powody = m.stopka_m, []
    if not LUZ_MIN <= m.luz_stopki <= LUZ_MAX:
        powody.append(T("Luz gwintu stopki {0:.2f} mm jest poza zakresem {1:.2f}-{2:.2f} mm.").format(m.luz_stopki, LUZ_MIN, LUZ_MAX))
    pod_gwintem = g.srednica_rdzenia / 2 - m.luz_stopki / 2 - k
    if pod_gwintem < POD_GWINTEM:
        powody.append(T("Pod gwintem M{0} zostaje {1:.1f} mm ścianki, a potrzeba {2:.1f} mm. Wybierz większy gwint.").format(d, pod_gwintem, POD_GWINTEM))
    if o.kanal > k + 1e-6:
        powody.append(T("Kanał w trzpieniu M{0} ma Ø {1:g} mm, a kabel z luzem potrzebuje Ø {2:g} mm. Wybierz większy gwint albo cieńszy kabel.").format(d, 2 * k, 2 * o.kanal))
    if o.przylacze < k + 1.5:
        powody.append(T("Rura szkieletu Ø {0:.1f} mm jest za cienka na trzpień M{1}. Wybierz mniejszy gwint albo większy stosunek promieni rury.").format(2 * o.przylacze, d))
    if o.przylacze > r + 2:
        powody.append(T("Rura szkieletu Ø {0:.1f} mm jest szersza niż kołnierz Ø {1:g} mm trzpienia M{2}. Wybierz większy gwint albo mniejszy stosunek promieni rury.").format(2 * o.przylacze, 2 * r, d))
    if r + 3 >= o.drut:
        powody.append(T("Kołnierz Ø {0:g} mm trzpienia M{1} nie mieści się pod drutami anteny (Ø {2:.1f} mm). Wybierz mniejszy gwint albo konstrukcję wsuwaną.").format(2 * r, d, 2 * o.drut))
    if m.obrotowa:
        powody += _zastrzezenia_nakretki(m, d, r_komory)
    return powody


def _zastrzezenia_nakretki(m, d, r_komory):
    powody = []
    if d not in NA_NAKRETKE:
        powody.append(T("Nakrętka od spodu jest dostępna dla M16, M20 i M24, a wybrano M{0}.").format(d))
    # Nakrętkę dokręca się, zanim komora trafi pod talerz, ale potem musi się w niej zmieścić między słupkami wkrętów.
    zajete = promien_nakretki(d) + 0.9 + 0.5
    if r_komory - 6.5 < zajete:
        powody.append(T("Nakrętka Ø {0:.1f} mm nie mieści się między słupkami komory (zostaje Ø {1:.1f} mm). Wybierz mniejszy gwint.").format(2 * zajete - 1, 2 * (r_komory - 6.5)))
    return powody


def uwagi(m, o):
    """To, o czym trzeba wiedzieć przy montażu, choć nie blokuje budowy."""
    g, h, r, k = wymiary(m)
    lista = []
    if 2 * k < WTYK_SMA:
        lista.append(T("Przez kanał Ø {0:g} mm w trzpieniu M{1} nie przejdzie zaciśnięty wtyk SMA. Przeciągnij kabel, zanim założysz wtyk.").format(2 * k, m.stopka_m))
    if not m.obrotowa:
        lista.append(T("Szkielet wkręcasz razem z kablem, więc kabel podłącz dopiero po dokręceniu albo wybierz nakrętkę od spodu."))
    return lista


def walec(r, a, b):
    return Part.makeCylinder(r, b - a, V(0, 0, a))


def pierscien(r, dol, gora, szerokosc):
    return walec(r + szerokosc / 2, dol, gora).cut(walec(r - szerokosc / 2, dol - 1, gora + 1))


def _rowek_oringu(d, czolo):
    """Rowek czołowy pod O-ring; `czolo` to wysokość powierzchni, w której jest wycięty."""
    wewn, sznur = oring(d)
    return pierscien(wewn / 2 + sznur / 2, czolo - ROWEK[1], czolo + 1, ROWEK[0])


def bryla_oringu(m, talerz):
    """Podgląd kupnego O-ringu w rowku, w stanie swobodnym."""
    g, h, r, k = wymiary(m)
    wewn, sznur = oring(m.stopka_m)
    dno = (0.0 if m.obrotowa else h) - ROWEK[1]
    return Part.makeTorus(wewn / 2 + sznur / 2, sznur / 2, V(0, 0, dno + sznur / 2))


def trzpien(bryla, m, talerz):
    """Forma szkieletu z gwintowanym trzpieniem zamiast gładkiej stopki."""
    g, h, r, k = wymiary(m)
    dlugosc = dlugosc_trzpienia(m, talerz)
    gwint = gwinty.bryla(g, dlugosc, m.luz_stopki)
    if m.obrotowa:
        gwint.translate(V(0, 0, -dlugosc))
        gora = bryla.cut(walec(500, -1, 2))
        return gwint.fuse(walec(r, 0, KOLNIERZ)).fuse(gora).cut(walec(k, -dlugosc - 1, KOLNIERZ + 0.1)).removeSplitter()
    gora = bryla.cut(walec(500, -1, h + 2))
    return gwint.fuse(walec(r, h, h + KOLNIERZ)).fuse(gora).cut(walec(k, -1, h + KOLNIERZ + 0.1)).removeSplitter()


def gniazdo(m):
    """([dodaj], [odejmij]) w talerzu: gniazdo z gwintem albo gładki przelot pod trzpień z nakrętką."""
    g, h, r, k = wymiary(m)
    d = m.stopka_m
    if m.obrotowa:
        return [], [walec(d / 2 + 0.25, -50, 1), _rowek_oringu(d, 0.0)]
    otwor = gwinty.bryla(g, h + 2 * g.skok, m.luz_stopki, True)
    # Narzędzie zaczyna się o cały skok niżej, więc zwoje gniazda i trzpienia mają tę samą fazę.
    otwor.translate(V(0, 0, -g.skok))
    return [walec(r + 0.5, -1, h)], [otwor, _rowek_oringu(d, h), walec(k, -30, 1)]


def nakretka(m, talerz):
    """Zwoje narzędzia zaczynają się o cały skok poniżej początku trzpienia, więc mają tę samą fazę."""
    g, h, _, _ = wymiary(m)
    r = promien_nakretki(m.stopka_m)
    narzedzie = gwinty.bryla(g, (ZWOJE_NAKRETKI + 4) * g.skok, m.luz_stopki, True)
    narzedzie.translate(V(0, 0, -dlugosc_trzpienia(m, talerz) - g.skok))
    dol = -talerz - ZWOJE_NAKRETKI * g.skok
    rdzen = walec(r - 0.18, dol, -talerz)
    return rdzen.fuse(molet(r, dol, -talerz, True, 0.9)).cut(narzedzie).removeSplitter()


def jednolita(forma, podstawa):
    """Szkielet i talerz w jednej bryle. Kanał kabla zostaje drożny, bo oba mają go w osi."""
    calosc = forma.fuse(podstawa).removeSplitter()
    if len(calosc.Solids) != 1 or not calosc.isValid():
        raise ValueError(T("Szkielet nie łączy się z talerzem w jedną bryłę. Wybierz szkielet na rurze albo konstrukcję wsuwaną."))
    return calosc.Solids[0]


def probki(m):
    """Krótki trzpień i pierścień z tym samym gwintem i luzem: kwadrans druku zamiast całego szkieletu."""
    g, h, r, k = wymiary(m)
    wysokosc = 5 * g.skok
    sruba = gwinty.bryla(g, wysokosc, m.luz_stopki).fuse(molet(r - 1.0, wysokosc - 0.01, wysokosc + KOLNIERZ, True, 0.7))
    sruba = sruba.fuse(walec(r - 1.2, wysokosc - 0.01, wysokosc + KOLNIERZ)).cut(walec(k, -1, wysokosc + KOLNIERZ + 1)).removeSplitter()
    narzedzie = gwinty.bryla(g, wysokosc + 2 * g.skok, m.luz_stopki, True)
    narzedzie.translate(V(0, 0, -g.skok))
    obraczka = walec(promien_nakretki(m.stopka_m) - 0.18, 0, wysokosc).fuse(molet(promien_nakretki(m.stopka_m), 0, wysokosc, True, 0.9)).cut(narzedzie).removeSplitter()
    return sruba, obraczka


# --- Faktury -------------------------------------------------------------

def molet(r, dol, gora, zeby, wysokosc, zebra=0):
    """Proste radełkowanie z ciągłym rdzeniem i gładkimi marginesami."""
    n = max(24, round(2 * pi * r / 2.6 / 8) * 8)
    punkty = []
    for i in range(2 * n):
        kat = pi * i / n
        szczyt = wysokosc if zeby else 0
        if zebra and i % (2 * n // zebra) == 1:
            szczyt += 1.4
        promien = r + (szczyt if i % 2 else 0)
        punkty.append(V(promien * cos(kat), promien * sin(kat), dol))
    bryla = Part.Face(Part.makePolygon(punkty + punkty[:1])).extrude(V(0, 0, gora - dol))
    return bryla.cut(walec(r - 0.35, dol - 1, gora + 1))


def romby(r, dol, gora, skok, wypuklosc):
    """Siatka ostrosłupów o podstawie rombu. Grzbiety nie naruszają ścianki."""
    n = min(64, max(12, round(2 * pi * r / skok))) * 2
    ile = max(2, min(8, round((gora - dol) / skok * 2)))
    promien = (r + 0.12) / cos(pi / n)

    def punkt(i, j):
        kat = 2 * pi * i / n
        szczyt = 0 < j < ile and (i + j) % 2
        a = promien + (wypuklosc if szczyt else 0)
        return V(a * cos(kat), a * sin(kat), dol + (gora - dol) * j / ile)

    def sciana(*w):
        return Part.Face(Part.makePolygon([*w, w[0]]))
    rzedy = [[punkt(i, j) for i in range(n)] for j in range(ile + 1)]
    sciany = [sciana(*reversed(rzedy[0])), sciana(*rzedy[-1])]
    for j, (dolny, gorny) in enumerate(zip(rzedy, rzedy[1:])):
        for i in range(n):
            nastepny = (i + 1) % n
            a, b, c, d = dolny[i], dolny[nastepny], gorny[nastepny], gorny[i]
            if (i + j) % 2:
                a, b, c, d = b, c, d, a
            sciany.extend((sciana(a, b, c), sciana(a, c, d)))
    bryla = Part.makeSolid(Part.makeShell(sciany))
    if not bryla.isValid():
        raise ValueError(T("Nie udało się zamknąć powierzchni moletu. Zmień podziałkę albo wypukłość."))
    return bryla.cut(walec(r - 0.35, dol - 1, gora + 1))
