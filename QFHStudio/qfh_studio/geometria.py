"""Bryły walców i drutów (Part/OpenCASCADE)."""

from dataclasses import replace
from functools import lru_cache
from math import atan2, cos, pi, radians, sin

import FreeCAD as App
import Part

from . import obliczenia as obl

Z = App.Vector(0, 0, 1)
STYK = 0.1              # zakładka, żeby bryły naprawdę się zrosły
SCIANKA_KANALU = 1.2
PLAT = 1.2              # grubość żeber podpierających kanał kabla
WYSOKOSC_PLATA = 4.0
# Długie skręcone ściany mają wielkie ramki i OpenCASCADE porównuje każdą z każdą.
# Podział skrzydła na odcinki skraca sklejanie kilka razy.
# Kolejne wartości to próby zapasowe, gdy bryła wyjdzie uszkodzona.
ODCINKI_SKRZYDLA = (8, 7, 5, 3)


def _wektor(promien, kat, z=0.0):
    return App.Vector(promien * cos(radians(kat)), promien * sin(radians(kat)), z)


def _walec(promien, wysokosc, z=0.0):
    return Part.makeCylinder(promien, wysokosc, App.Vector(0, 0, z))


def _rura(zewnetrzny, wewnetrzny, wysokosc, z=0.0):
    return _walec(zewnetrzny, wysokosc, z).cut(_walec(wewnetrzny, wysokosc + 2, z - 1))


def _wyciagnij(punkty, kat, grubosc):
    """Obrys (promień, z) w płaszczyźnie przechodzącej przez oś, pogrubiony symetrycznie."""
    obrys = Part.Face(Part.makePolygon([App.Vector(r, -grubosc / 2, z) for r, z in punkty + punkty[:1]]))
    bryla = obrys.extrude(App.Vector(0, grubosc, 0))
    bryla.rotate(App.Vector(), Z, kat)
    return bryla


# --- Spirale -------------------------------------------------------------

def _spirala(promien, wysokosc, skret, kat, od, do):
    """Linia lewoskrętna; `od` i `do` to wysokości nad dolnym drutem pętli."""
    linia = Part.makeLongHelix(wysokosc / skret, do - od, promien, 0, True)
    linia.translate(App.Vector(0, 0, od))
    linia.rotate(App.Vector(), Z, kat - 360 * skret * od / wysokosc)
    return linia


def _pas(promien, wysokosc, skret, kat, od, do, promien_od, promien_do, szerokosc):
    """Taśma o przekroju prostokątnym wzdłuż spirali: żebro albo rowek."""
    b = szerokosc / 2
    return _wzdluz_spirali(promien, wysokosc, skret, kat, od, do,
                           ((promien_od, -b), (promien_do, -b), (promien_do, b), (promien_od, b)))


def _wzdluz_spirali(promien, wysokosc, skret, kat, od, do, przekroj, odcinki=1):
    """Przekrój to punkty (promień, w bok) w płaszczyźnie prostopadłej do spirali."""
    granice = [od + (do - od) * n / odcinki for n in range(odcinki + 1)]
    krawedzie = [k for a, b in zip(granice, granice[1:])
                 for k in _spirala(promien, wysokosc, skret, kat, a, b).Edges]
    kat_startu = kat - 360 * skret * od / wysokosc
    promieniowo = _wektor(1, kat_startu)
    styczna = _wektor(2 * pi * skret * promien, kat_startu - 90, wysokosc).normalize()
    w_bok = styczna.cross(promieniowo)
    poczatek = App.Vector(0, 0, od)
    rogi = [poczatek + promieniowo * r + w_bok * b for r, b in przekroj]
    profil = Part.makePolygon(rogi + rogi[:1])
    return Part.Wire(krawedzie).makePipeShell([profil], True, True)


def _petle(petle):
    """(wysokość, kąt dolnego ramienia) każdego z czterech drutów."""
    return [(h, kat + strona) for h, kat in ((petle.duza, 0), (petle.mala, 90)) for strona in (0, 180)]


def _ramiona_dolne(p, petle):
    """(wysokość pętli, kąt) dolnych ramion; w antenie Keena druty kończą się na spirali."""
    return [] if p.keen else [(petle.duza, 0), (petle.mala, 90)]


def _kat_gorny(petle, kat):
    return kat - 360 * petle.skret


def _wysokosc_zebra(p):
    """Mniej niż drut, więc żebro nie zaczepi o drugi walec."""
    return min(0.85 * p.drut, 3.0)


def _zebra(p, petle, promien_walca, z_gory, szerokosc):
    margines = p.promien_giecia + 1
    zebra = []
    for h, kat in _petle(petle):
        rozstaw = p.drut + p.luz_drutu + szerokosc
        pochylenie = atan2(h, petle.droga_w_poziomie)
        odchylenie = rozstaw / sin(pochylenie) / 2 / promien_walca * 180 / pi
        for znak in (-1, 1):
            zebro = _pas(promien_walca, h, petle.skret, kat + znak * odchylenie, margines, h - margines,
                         promien_walca - 0.3, promien_walca + _wysokosc_zebra(p), szerokosc)
            zebro.translate(App.Vector(0, 0, z_gory - h))
            zebra.append(zebro)
    return zebra


def _rowki(p, petle, promien_walca, glebokosc, z_gory):
    # Rowek jest odrobinę szerszy od otworu i wychodzi poza niego. Przy równych
    # wymiarach powierzchnie są styczne i OpenCASCADE gubi bryłę.
    szerokosc, zakladka = p.drut + p.luz_drutu + 0.14, 0.37 * p.drut
    rowki = []
    for h, kat in _petle(petle):
        rowek = _pas(promien_walca, h, petle.skret, kat, -zakladka, h + zakladka,
                     promien_walca - glebokosc - 0.07, promien_walca + 1, szerokosc)
        rowek.translate(App.Vector(0, 0, z_gory - h))
        rowki.append(rowek)
    return rowki


# --- Otwory --------------------------------------------------------------

def _otwor(srednica, zasieg, kat, z):
    return Part.makeCylinder(srednica / 2, 2 * zasieg, _wektor(-zasieg, kat, z), _wektor(1, kat))


def _wyciecie_gorne(srednica, zasieg, kat, z, wysokosc):
    """Otwarte od góry, bo drutu zagiętego na obu końcach nie da się przewlec przez otwór."""
    szczelina = _wyciagnij([(-zasieg, z), (zasieg, z), (zasieg, z + wysokosc), (-zasieg, z + wysokosc)],
                           kat, srednica)
    return [_otwor(srednica, zasieg, kat, z), szczelina]


def _otwory_petli(p, petle, z_gory):
    srednica, zasieg = p.drut + p.luz_drutu, 2 * petle.promien
    otwory = []
    for h, kat in _ramiona_dolne(p, petle):
        otwory.append(_otwor(srednica, zasieg, kat, z_gory - h))
    for kat in (0, 90):
        otwory += _wyciecie_gorne(srednica, zasieg, _kat_gorny(petle, kat), z_gory, p.drut + obl.NAD_DRUTEM + 1)
    return otwory


# --- Wnętrze -------------------------------------------------------------

def _krzyzak(z, promien_wnetrza, promien_kanalu):
    """Płaty rosną od ścianki ku osi pod kątem 45°, więc nie potrzebują podpór."""
    zasieg, przy_osi = promien_wnetrza + STYK, promien_kanalu + STYK
    szczyt = z + zasieg + WYSOKOSC_PLATA
    obrys = [(zasieg, z), (zasieg, szczyt), (przy_osi, szczyt), (przy_osi, z + zasieg - przy_osi)]
    return [_wyciagnij(obrys, kat, PLAT) for kat in (0, 90, 180, 270)]


def _kanal(p, petle, promien_wnetrza, z_gory, liczba_kabli):
    """Rurka na kable w osi; pusta lista, gdy w tak małym walcu nie ma na nią miejsca."""
    promien = p.kabel * liczba_kabli / 2 + p.luz_drutu
    zewnetrzny = promien + SCIANKA_KANALU
    z_dolu = z_gory - petle.mala + p.drut / 2 + 1.5
    z_konca = z_gory - p.drut / 2 - 2
    z_startu = z_dolu + promien_wnetrza - zewnetrzny
    if zewnetrzny + 1 > promien_wnetrza or z_konca - z_startu < promien_wnetrza + WYSOKOSC_PLATA:
        return []
    return ([_rura(zewnetrzny, promien, z_konca - z_startu, z_startu)]
            + _krzyzak(z_dolu, promien_wnetrza, promien)
            + _krzyzak(z_konca - promien_wnetrza - WYSOKOSC_PLATA - STYK, promien_wnetrza, promien))


def _azur(p, uklad, i):
    """Otwory w ściance między drutami; przy drucie i na końcach zostaje pełny pas."""
    petle, z_gory, promien = uklad.petle[i], uklad.z_gory[i], uklad.promien_zewnetrzny[i]
    pas = (p.drut + p.luz_drutu) / 2 + obl.szerokosc_zebra(p, petle) + 1.5
    dol, gora = z_gory - petle.mala + 3, z_gory - p.drut - max(4.0, 0.3 * promien)
    # Małe okna biegną wzdłuż drutu. W dużej antenie byłyby mostem nie do wydrukowania.
    if promien < 40:
        return _okna_wzdluz_drutu(petle, z_gory, promien, uklad.scianka[i], dol, gora, pas)
    wysokosc = 0.75 * promien
    rzedy = int((gora - dol) / (wysokosc + 2.5))
    romby = []
    for n in range(rzedy):
        z = dol + (gora - dol) * (n + 0.5) / rzedy
        for kat, polowa in _przerwy_miedzy_drutami(petle, z_gory - z, promien, wysokosc / 2, pas):
            # Boki pod 50° drukują się bez podpór.
            pol = min(polowa, wysokosc / 2 / 1.2)
            if pol > 1.5:
                romby.append(_romb(promien, uklad.scianka[i], kat, z, pol, pol * 1.2))
    return romby


def _okna_wzdluz_drutu(petle, z_gory, promien, scianka, dol, gora, pas):
    rzedy = max(1, round((gora - dol) / 16))
    wysokosc = (gora - dol) / rzedy - 3
    srednia = (petle.duza + petle.mala) / 2
    pochylenie = atan2(srednia, petle.droga_w_poziomie)
    okna = []
    for n in range(rzedy):
        z = dol + (n + 0.5) * (gora - dol) / rzedy
        for kat, polowa in _przerwy_miedzy_drutami(petle, z_gory - z, promien, 0.0, pas / sin(pochylenie)):
            # Pętle mają różny skok, więc na końcach okna pole jest trochę węższe.
            rozjazd = 360 * petle.skret * (1 / petle.mala - 1 / petle.duza) * wysokosc / 4
            szerokosc = 2 * (polowa - radians(rozjazd) * promien) * sin(pochylenie)
            if szerokosc < 3:
                continue
            od = z - wysokosc / 2
            okno = _pas(promien, srednia, petle.skret, kat - 360 * petle.skret * (od - z) / srednia, 0, wysokosc,
                        promien - scianka - 1.5, promien + 3, szerokosc)
            okno.translate(App.Vector(0, 0, od))
            okna.append(okno)
    return okna


def _przerwy_miedzy_drutami(petle, w_dol, promien, zapas, pas):
    """(kąt środka, połowa wolnej szerokości w mm) czterech pól na danej głębokości pod górą."""
    def kat_drutu(n, glebokosc):
        # Poniżej małej pętli jej drutu już nie ma, ale pole i tak dzielimy tak samo.
        h = petle.mala if n % 2 else petle.duza
        return n * 90 - 360 * petle.skret + 360 * petle.skret * glebokosc / h
    pola = []
    for n in range(4):
        # Druty biegną ukosem, więc liczy się najwęższe miejsce na wysokości całego rombu.
        lewy = max(kat_drutu(n, w_dol + s) for s in (-zapas, 0, zapas))
        prawy = min(kat_drutu(n + 1, w_dol + s) for s in (-zapas, 0, zapas))
        polowa = radians(prawy - lewy) / 2 * promien - pas
        pola.append(((lewy + prawy) / 2, polowa))
    return pola


def _romb(promien, scianka, kat, z, pol_szerokosci, pol_wysokosci):
    srodek = promien - scianka - 1
    rogi = [App.Vector(srodek, y, z + dz) for y, dz in
            ((-pol_szerokosci, 0), (0, -pol_wysokosci), (pol_szerokosci, 0), (0, pol_wysokosci))]
    romb = Part.Face(Part.makePolygon(rogi + rogi[:1])).extrude(App.Vector(scianka + 2 + pol_szerokosci, 0, 0))
    romb.rotate(App.Vector(), Z, kat)
    return romb


# --- Pasowanie dwóch walców ----------------------------------------------

def _noski(petle, promien_walca, promien_pasowania, z_krawedzi):
    """Trzymają współosiowość u góry; leżą między drutami."""
    # Skos 45° nie wymaga podpór, ale zbyt wysoki nosek wszedłby na spiralę drutu.
    skos = min(promien_pasowania - promien_walca, obl.najwyzszy_skos(petle))
    punkty = [(promien_walca - STYK, z_krawedzi - 2 - skos), (promien_pasowania, z_krawedzi - 2),
              (promien_pasowania, z_krawedzi), (promien_walca - STYK, z_krawedzi)]
    noski = []
    for kat in (_kat_gorny(petle, k) for k in (45, 135, 225, 315)):
        obrys = Part.Face(Part.makePolygon([_wektor(r, kat - 8, z) for r, z in punkty + punkty[:1]]))
        noski.append(obrys.revolve(App.Vector(), Z, 16))
    return noski


def _okna(p, petle, z_gory, obrot):
    """Dostęp lutownicy do dolnych drutów anteny zewnętrznej, a przy okazji mniej plastiku."""
    szerokosc = 0.7 * petle.promien
    z_szczytu = z_gory - petle.duza - p.drut / 2 - 2.5
    z_luku = z_szczytu - szerokosc / 2
    if z_luku < obl.KOLNIERZ + 1:
        return []
    okna = []
    # Okna stoją między dolnymi drutami anteny zewnętrznej, a te są o `obrot` dalej.
    for kat in (45 - obrot, 135 - obrot):
        punkty = [App.Vector(-3 * petle.promien, y, z) for y, z in
                  ((-szerokosc / 2, obl.KOLNIERZ), (szerokosc / 2, obl.KOLNIERZ),
                   (szerokosc / 2, z_luku), (0, z_szczytu), (-szerokosc / 2, z_luku))]
        okno = Part.Face(Part.makePolygon(punkty + punkty[:1])).extrude(App.Vector(6 * petle.promien, 0, 0))
        okno.rotate(App.Vector(), Z, kat)
        okna.append(okno)
    return okna


def _otwory_ustalajace(p, uklad):
    """Dolne druty anteny zewnętrznej przebijają oba walce i ustalają ich kąt oraz wysokość."""
    zewnatrz, z_gory = uklad.petle[1], uklad.z_gory[1]
    return [_otwor(p.drut + p.luz_drutu, 2 * zewnatrz.promien, kat - p.obrot, z_gory - h)
            for h, kat in ((zewnatrz.duza, 0), (zewnatrz.mala, 90))]


# --- Całe części ---------------------------------------------------------

def forma(p, i):
    """Kopia gotowej formy. Segmenty i podstawa pytają o tę samą bryłę kilka razy."""
    return _forma(p, i).copy()


@lru_cache(maxsize=4)
def _forma(p, i):
    """Drukowana część i-tej anteny: 0 to wewnętrzna albo jedyna, 1 to zewnętrzna.

    Gotową bryłę zawsze sprawdzamy, bo OpenCASCADE potrafi bez błędu zgubić otwór.
    """
    uklad = obl.uloz(p)
    if not p.na_rurze:
        proby = (lambda: _walec_z_rowkiem(p, uklad, i),)
    elif len(uklad.petle) == 2 and uklad.miesci_sie and i == 1:
        return Part.Shape()   # skrzydła obu anten są na wspólnej rurze, w części 0
    else:
        proby = [lambda n=n: _forma_na_rurze(p, uklad, i, n) for n in ODCINKI_SKRZYDLA]
    for buduj in proby:
        bryla = buduj()
        if _poprawna(p, uklad, i, bryla):
            return bryla
    raise RuntimeError("OpenCASCADE nie skleił tej formy. Zmień lekko ściankę, luz albo średnicę drutu.")


def _poprawna(p, uklad, i, bryla):
    if bryla.ShapeType != "Solid" or not bryla.isValid():
        return False
    numery = (0, 1) if p.na_rurze and len(uklad.petle) == 2 and uklad.miesci_sie else (i,)
    osie = Part.makeCompound([_osie_drutow(p, uklad, j) for j in numery])
    return sum(k.Length for k in bryla.common(osie).Edges) < 1e-3 * p.drut


def _osie_drutow(p, uklad, i):
    """Linie w osi ramion i spiral. Nigdzie tam nie może być plastiku."""
    petle, z_gory = uklad.petle[i], uklad.z_gory[i]
    linie = []
    for h, kat in _petle(petle):
        spirala = _spirala(petle.promien, h, petle.skret, kat, 0, h)
        spirala.translate(App.Vector(0, 0, z_gory - h))
        linie += spirala.Edges
        for z, k in ((z_gory - h, kat), (z_gory, _kat_gorny(petle, kat)))[p.keen:]:
            linie.append(Part.makeLine(_wektor(0.2 * petle.promien, k, z), _wektor(petle.promien, k, z)))
    return _ustaw_w_ukladzie(p, uklad, i, Part.makeCompound(linie))


def _ustaw_w_ukladzie(p, uklad, i, ksztalt):
    """Obrót względem drugiej anteny, skrętność i miejsce na stole - wspólne dla druty() i kontroli."""
    if len(uklad.petle) == 2 and uklad.miesci_sie and i == 0:
        ksztalt.rotate(App.Vector(), Z, p.obrot)
    if not p.prawoskretna:
        ksztalt = ksztalt.mirror(App.Vector(), App.Vector(1, 0, 0))
    ksztalt.translate(_miejsce(uklad, i))
    return ksztalt


def _znaki_ramion(p, petle, promien, krawedz):
    """Nacięcia na górnym brzegu obok ramion: 1 = A1, 2 = B1, 3 = A2, 4 = B2. Leżą nad drutem i z boku jego wycięcia."""
    glebokosc, szerokosc, odstep = min(0.8, obl.NAD_DRUTEM / 2), 0.8, 1.9
    naciecia = []
    for ile, kat in ((1, 0), (2, 270), (3, 180), (4, 90)):
        srodek = _kat_gorny(petle, kat)
        for n in range(ile):
            w_bok = (p.drut + p.luz_drutu) / 2 + 1.6 + n * odstep
            naciecia.append(_wyciagnij([(0.6 * promien, krawedz - glebokosc), (promien + 1, krawedz - glebokosc),
                                        (promien + 1, krawedz + 1), (0.6 * promien, krawedz + 1)],
                                       srodek + w_bok / promien * 180 / pi, szerokosc))
    return naciecia


def _walec_z_rowkiem(p, uklad, i):
    petle, z_gory = uklad.petle[i], uklad.z_gory[i]
    promien = uklad.promien_zewnetrzny[i]
    wnetrze = promien - uklad.scianka[i]
    krawedz = z_gory + p.drut / 2 + obl.NAD_DRUTEM - 1
    podwojna = len(uklad.petle) == 2 and uklad.miesci_sie
    dodaj, odejmij = [], _otwory_petli(p, petle, z_gory)
    if not uklad.glebokosc_rowka:
        dodaj += _zebra(p, petle, promien, z_gory, obl.szerokosc_zebra(p, petle))
    if podwojna and i == 0:
        pasowanie = uklad.promien_zewnetrzny[1] - uklad.scianka[1] - p.luz_pasowania
        dodaj += [_rura(pasowanie, wnetrze, obl.KOLNIERZ)] + _noski(petle, promien, pasowanie, krawedz)
        odejmij += _okna(p, petle, z_gory, p.obrot) + _otwory_ustalajace(p, uklad)
    bryla = _rura(promien, wnetrze, krawedz)
    if uklad.glebokosc_rowka:
        for rowek in _rowki(p, petle, promien, uklad.glebokosc_rowka, z_gory):
            bryla = bryla.cut(rowek)
    if p.szkielet == obl.AZUROWY:
        odejmij += _azur(p, uklad, i)
    if p.znaki and not p.keen:
        odejmij += _znaki_ramion(p, petle, promien, krawedz)
    bryla = (bryla.fuse(dodaj) if dodaj else bryla).cut(odejmij)
    if p.kanal and not (podwojna and i == 1):
        kanal = _kanal(p, petle, wnetrze, z_gory, 2 if podwojna else 1)
        bryla = bryla.fuse(kanal) if kanal else bryla
    return _wykoncz(p, uklad, i, bryla)


def _wykoncz(p, uklad, i, bryla):
    bryla = _uprosc(bryla)
    if bryla.ShapeType == "Compound" and len(bryla.Solids) == 1:
        bryla = bryla.Solids[0]
    # Wspólna rura ma już wewnętrzną antenę obróconą.
    if len(uklad.petle) == 2 and uklad.miesci_sie and i == 0 and not p.na_rurze:
        bryla.rotate(App.Vector(), Z, p.obrot)
    if not p.prawoskretna:
        bryla = bryla.mirror(App.Vector(), App.Vector(1, 0, 0))
    bryla.translate(_miejsce(uklad, i))
    return bryla


def _uprosc(bryla):
    """Scala sąsiednie ściany. Bywa, że scalanie psuje dobrą bryłę; wtedy zostaje podzielona."""
    # Praca na kopii, bo removeSplitter() potrafi uszkodzić także oryginał.
    try:
        prostsza = bryla.copy().removeSplitter()
    except Part.OCCError:
        return bryla
    return prostsza if prostsza.isValid() else bryla


def _miejsce(uklad, i):
    """Walce, które się w siebie nie mieszczą, stawiamy obok siebie."""
    if uklad.miesci_sie or i == 0:
        return App.Vector()
    return App.Vector(1.3 * sum(uklad.promien_zewnetrzny) + 10, 0, 0)


def _skrzydla(p, petle, uklad, promien, z_gory, odcinki):
    """Cztery skręcone płaty od rury do drutu, każdy z rowkiem na zewnętrznej krawędzi."""
    od_rury = uklad.promien_rury - 0.5 * obl.scianka_rury(p, uklad)
    skrzydla = []
    for h, kat in _petle(petle):
        kawalki = _platy(p, petle, h, kat, od_rury, promien, odcinki)
        for kawalek in kawalki:
            kawalek.translate(App.Vector(0, 0, z_gory - h))
        kawalki += _tunele(p, petle, h, kat, od_rury, promien, z_gory)
        kawalki.append(_zastrzal(p, od_rury, promien, kat, z_gory - h))
        if p.szkielet == obl.WSPORNIKI:
            kawalki.append(_zastrzal(p, od_rury, promien, _kat_gorny(petle, kat), z_gory))
        skrzydla += _sklej_stykajace(kawalki)
    return skrzydla


def _platy(p, petle, h, kat, od_rury, promien, odcinki):
    """Jeden płat na całą wysokość albo krótkie wsporniki; wysokości liczone od dolnego ramienia."""
    przekroj = _przekroj_skrzydla(p, od_rury, promien)
    if p.szkielet == obl.SKRZYDLA:
        # Płat kończy się trochę poza osią ramienia; koniec dokładnie w osi psuł wiercenie tunelu.
        zakladka = 0.13 * p.drut
        return [_wzdluz_spirali(promien, h, petle.skret, kat, -zakladka, h + zakladka, przekroj, odcinki)]
    dlugosc = max(5.0, 2.5 * p.drut)
    czesci = []
    for n in range(1, p.wsporniki + 1):
        z = h * n / (p.wsporniki + 1)
        podpora = _zastrzal(p, od_rury, promien, kat - 360 * petle.skret * z / h, h + z)
        podpora.translate(App.Vector(0, 0, -h))
        # OpenCASCADE psuje sklejenie, gdy krawędzie płata i podpory prawie się pokryją; inna długość je rozsuwa.
        for krotnosc in (1.0, 0.9, 1.1, 0.8, 1.2):
            pol = krotnosc * dlugosc / 2
            wspornik = _wzdluz_spirali(promien, h, petle.skret, kat, z - pol, z + pol, przekroj).fuse(podpora)
            if wspornik.isValid():
                break
        czesci.append(wspornik)
    return czesci


def _sklej_stykajace(kawalki):
    """Skleja to, co się styka. Wsporniki jednego drutu łączy dopiero rura."""
    bryla = kawalki[0]
    for kawalek in kawalki[1:]:
        bryla = bryla.fuse(kawalek)
    return bryla.Solids


def _przekroj_skrzydla(p, od_rury, promien):
    """Płat zakończony rynienką na drut. Jeden przekrój, bo sklejanie z osobnych taśm trwa pół minuty."""
    # Rynienka jest odrobinę szersza od otworu, z tego samego powodu co rowek w walcu.
    rowek = (p.drut + p.luz_drutu) / 2 + 0.07
    brzeg, plat = rowek + 1.0, p.scianka / 2
    warga = promien + _wysokosc_zebra(p)
    # Skos zamiast półki, żeby pogrubienie drukowało się bez podpór.
    skos = promien - 1.2 - max(0.0, brzeg - plat)
    pol = [(od_rury, plat), (max(skos, od_rury + 0.1), plat), (promien - 1.2, brzeg), (warga, brzeg),
           (warga, rowek), (promien, rowek)]
    return pol + [(r, -b) for r, b in reversed(pol)]


def _tunele(p, petle, h, kat, od_rury, promien, z_gory):
    """Poziome ramiona biegną wewnątrz skrzydła, więc płat musi być tam grubszy od drutu."""
    r = (p.drut + p.luz_drutu) / 2 + obl.SCIANKA_TUNELU
    return [Part.makeCylinder(r, promien - od_rury, _wektor(od_rury, k, z), _wektor(1, k))
            for z, k in ((z_gory - h, kat), (z_gory, _kat_gorny(petle, kat)))]


def _zastrzal(p, od_rury, promien, kat, z):
    """Podpiera dolne ramię: sięga stołu albo schodzi do rury pod kątem 45°, bez podpór druku."""
    r = (p.drut + p.luz_drutu) / 2 + obl.SCIANKA_TUNELU
    dol = z - 0.8 * r
    if dol < 3:
        dol = 0.0
    przy_rurze = max(od_rury, promien - dol)
    obrys = [(promien, z), (promien, dol), (przy_rurze, max(0.0, dol - (promien - przy_rurze)))]
    if przy_rurze > od_rury:
        obrys.append((od_rury, 0.0))
    obrys.append((od_rury, z))
    # Powtórzony wierzchołek dałby krawędź o zerowej długości.
    return _wyciagnij([q for n, q in enumerate(obrys) if q != obrys[n - 1]], kat, p.scianka)


def _otwory_skrzydel(p, petle, promien, z_gory, z_krawedzi):
    """Zasięg kończy się tuż za krawędzią, żeby nie dziurawić skrzydeł drugiej anteny."""
    srednica, zasieg = p.drut + p.luz_drutu, promien + 0.5
    otwory = []
    for h, kat in _ramiona_dolne(p, petle):
        otwory.append(_otwor(srednica, zasieg, kat, z_gory - h))
    for kat in (0, 90):
        otwory += _wyciecie_gorne(srednica, zasieg, _kat_gorny(petle, kat), z_gory, z_krawedzi - z_gory + 1)
    return otwory


def _forma_na_rurze(p, uklad, i, odcinki):
    """Jedna antena albo obie naraz na wspólnej rurze (wtedy część 1 jest pusta)."""
    wspolna = len(uklad.petle) == 2 and uklad.miesci_sie
    r_rury = uklad.promien_rury * (uklad.petle[i].promien / uklad.petle[0].promien)
    uklad = replace(uklad, promien_rury=r_rury)
    r = (p.drut + p.luz_drutu) / 2 + obl.SCIANKA_TUNELU
    z_krawedzi = uklad.z_gory[1 if wspolna else i] + r
    dodaj, odejmij = [], []
    for j in ((0, 1) if wspolna else (i,)):
        petle, promien, z_gory = uklad.petle[j], uklad.promien_zewnetrzny[j], uklad.z_gory[j]
        plastik = _skrzydla(p, petle, uklad, promien, z_gory, odcinki)
        dziury = _otwory_skrzydel(p, petle, promien, z_gory, z_krawedzi)
        if wspolna and j == 0:
            for bryla in plastik + dziury:
                bryla.rotate(App.Vector(), Z, p.obrot)
        dodaj += plastik
        odejmij += dziury
    odejmij.append(_walec(r_rury - obl.scianka_rury(p, uklad), z_krawedzi + 2, -1))
    bryla = _walec(r_rury, z_krawedzi).fuse(dodaj)
    # Zwykle najszybciej wyciąć wszystko naraz. Gdy to zawiedzie, próba zapasowa tnie w dwóch porcjach.
    porcje = [odejmij] if odcinki == ODCINKI_SKRZYDLA[0] else [odejmij[::2], odejmij[1::2]]
    for porcja in porcje:
        bryla = bryla.cut(porcja)
    return _wykoncz(p, uklad, i, bryla)


# --- Podział na segmenty -------------------------------------------------

ZLACZE = 8.0   # wysokość pierścienia łączącego segmenty


def mozna_dzielic(p, uklad):
    """Pierścień złącza zabiera ok. 1,5 mm promienia, więc w wąskiej rurze zostałoby za mało na kabel."""
    if p.na_rurze:
        kable = len(uklad.petle) if uklad.miesci_sie else 1
        return uklad.promien_rury - obl.scianka_rury(p, uklad) - 1.7 > p.kabel * kable / 2 + p.luz_drutu
    return min(uklad.promien_zewnetrzny) - max(uklad.scianka) > 6


def segment(p, i, numer):
    """Część formy od dołu (numer 0). Dolna ma pierścień, który wchodzi w górną."""
    uklad, bryla = obl.uloz(p), forma(p, i)
    if p.segmenty == 1 or bryla.isNull() or not mozna_dzielic(p, uklad):
        return bryla
    promien = uklad.promien_zewnetrzny[i]
    wnetrze = promien - uklad.scianka[i]
    if p.na_rurze:
        r_rury = uklad.promien_rury * (uklad.petle[i].promien / uklad.petle[0].promien)
        wnetrze = r_rury - obl.scianka_rury(p, uklad)
    wysokosc, os = bryla.BoundBox.ZMax, _miejsce(uklad, i)
    od, do = (wysokosc * n / p.segmenty for n in (numer, numer + 1))
    czesc = bryla.common(_plaster(os, 4 * max(uklad.promien_zewnetrzny), od, do))
    if numer > 0:
        czesc = czesc.cut(_pierscien_zlacza(os, wnetrze, od, p.luz_pasowania))
    if numer < p.segmenty - 1:
        czesc = czesc.fuse(_pierscien_zlacza(os, wnetrze, do, 0.0))
    czesc = _uprosc(czesc)
    # Cięcie potrafi odłączyć okruch żebra; drukujemy tylko właściwy korpus.
    return max(czesc.Solids, key=lambda s: s.Volume)


def _plaster(os, bok, od, do):
    return Part.makeBox(2 * bok, 2 * bok, do - od, os + App.Vector(-bok, -bok, od))


def _pierscien_zlacza(os, wnetrze, z, luz):
    """Pierścień z klinem ustalającym kąt. Od spodu ma skos, więc nie potrzebuje podpór."""
    grubosc = 1.5
    w = wnetrze + (0.1 if luz else 0.3)
    obrys = [(w, z - 4 - grubosc), (w, z + luz), (wnetrze - 0.1 + luz / 2, z + luz),
             (wnetrze - 0.1 + luz / 2, z + ZLACZE + luz), (wnetrze - grubosc - luz, z + ZLACZE + luz),
             (wnetrze - grubosc - luz, z - 4)]
    pierscien = Part.Face(Part.makePolygon([App.Vector(r, 0, h) for r, h in obrys + obrys[:1]]))
    pierscien = pierscien.revolve(App.Vector(), Z, 360)
    klin = Part.makeBox(1.0 + luz, 2 + 2 * luz, ZLACZE - 2 + luz, App.Vector(wnetrze - 0.3, -1 - luz, z))
    pierscien = pierscien.fuse(klin)
    pierscien.translate(App.Vector(os.x, os.y, 0))
    return pierscien


def szablon(p, i, duza):
    """Walec do gięcia: połówka pętli owija go rowkiem, a ramiona leżą na końcach.

    Drut obejmuje tylko pół obwodu, więc gotowy zdejmuje się w bok.
    """
    uklad = obl.uloz(p)
    petle, r = uklad.petle[i], p.drut / 2
    h = petle.duza if duza else petle.mala
    promien, wysokosc = petle.promien, h - p.drut
    kat = 360 * petle.skret
    bryla = _walec(promien, wysokosc)
    zaokraglenie = min(p.promien_giecia, promien / 3)
    bryla = bryla.makeFillet(zaokraglenie, [k for k in bryla.Edges if len(k.Vertexes) == 1])
    rowek = _pas(promien, h, petle.skret, 0, -r, h + r, promien - r - 0.1, promien + 2, p.drut + p.luz_drutu)
    rowek.translate(App.Vector(0, 0, -r))
    # Płytkie rysy na czołach pokazują kierunek ramion, a otwór w osi ich koniec.
    rysa = [_wyciagnij([(0, z - 0.4), (promien + 1, z - 0.4), (promien + 1, z + 0.4), (0, z + 0.4)], k, 0.8)
            for z, k in ((0, 0), (wysokosc, -kat))]
    return _uprosc(bryla.cut([rowek, _walec(min(3.0, promien / 4), wysokosc + 2, -1)] + rysa)).Solids[0]


def druty(p, uklad, i):
    """Podgląd gotowej pętli z drutu; służy tylko do oglądania."""
    petle, z_gory, r = uklad.petle[i], uklad.z_gory[i], p.drut / 2
    # Przerwa w osi, gdzie druty lutuje się do kabla.
    od_osi = min(0.15 * petle.promien, 1.2 * p.drut)
    czesci = []
    for h, kat in _petle(petle):
        z_dolu = z_gory - h
        linia = _spirala(petle.promien, h, petle.skret, kat, 0, h)
        linia.translate(App.Vector(0, 0, z_dolu))
        styczna = _wektor(petle.droga_w_poziomie, kat - 90, h)
        profil = Part.Wire(Part.makeCircle(r, _wektor(petle.promien, kat, z_dolu), styczna))
        czesci.append(Part.Wire(linia.Edges).makePipeShell([profil], True, True))
        for z, k in ((z_dolu, kat), (z_gory, _kat_gorny(petle, kat)))[p.keen:]:
            czesci.append(Part.makeCylinder(r, petle.promien - od_osi, _wektor(od_osi, k, z), _wektor(1, k)))
            czesci.append(Part.makeSphere(r, _wektor(petle.promien, k, z)))
    return _ustaw_w_ukladzie(p, uklad, i, Part.makeCompound(czesci))
