"""Wymienna stopka QFH. Płaszczyzna oporowa na wysokości długości gwintu."""
from math import pi, sin, cos
import FreeCAD as App
import Part
from .montaz import gwinty

ROZMIARY = {16:1.5, 20:1.5, 24:1.5, 30:2., 36:2.}
V = App.Vector


def wymiary(m):
    d = m.stopka_m
    skok = ROZMIARY[d]
    g = gwinty.Gwint(f"M{d}", d, skok)
    # Całkowity luz promieniowy dzielimy między obie części.
    return g, 8*skok, d/2+4, min(6., d/2-4)


def walec(r, a, b):
    return Part.makeCylinder(r, b-a, V(0,0,a))


def trzpien(bryla, m):
    g, h, r, kanal = wymiary(m)
    if m.obrotowa:
        dlugosc = 11 + 6*g.skok
        gwint = gwinty.bryla(g, dlugosc, m.luz_stopki)
        gwint.translate(V(0,0,-dlugosc))
        gora = bryla.cut(walec(500,-1,2))
        return gwint.fuse(walec(r,0,4)).fuse(gora).cut(walec(kanal,-dlugosc-1,4.1)).removeSplitter()
    gwint = gwinty.bryla(g, h, m.luz_stopki)
    gora = bryla.cut(walec(500, -1, h+2))
    stopa = gwint.fuse(walec(r, h, h+4)).fuse(gora)
    return stopa.cut(walec(kanal, -1, h+4.1)).removeSplitter()


def gniazdo(m):
    g, h, r, kanal = wymiary(m)
    if m.obrotowa:
        return [], [walec(g.srednica/2+0.25,-12,1), pierscien(r-2,-1.6,1,2.6)]
    otwor = gwinty.bryla(g, h+2*g.skok, m.luz_stopki, True)
    otwor.translate(V(0,0,-g.skok))
    # Rowek czołowy pod pierścień 2 mm. Dno poniżej końca trzpienia.
    rowek = walec(r-0.7,h-1.6,h+1).cut(walec(r-3.3,h-2,h+2))
    return [walec(r+0.5,-1,h)], [otwor, rowek, walec(kanal,-30,1)]


def molet(r, dol, gora, zeby, wysokosc, zebra=0):
    """Proste radełkowanie z ciągłym rdzeniem i gładkimi marginesami."""
    n = max(24, round(2*pi*r/2.6/8)*8)
    punkty = []
    for i in range(2*n):
        kat = pi*i/n
        szczyt = wysokosc if zeby else 0
        if zebra and i % (2*n//zebra) == 1:
            szczyt += 1.4
        promien = r + (szczyt if i%2 else 0)
        punkty.append(V(promien*cos(kat), promien*sin(kat), dol))
    bryla = Part.Face(Part.makePolygon(punkty+punkty[:1])).extrude(V(0,0,gora-dol))
    return bryla.cut(walec(r-0.35,dol-1,gora+1))


def romby(r, dol, gora, skok, wypuklosc):
    """Siatka ostrosłupów z podstawą rombową. Grzbiety nie naruszają ścianki."""
    n = min(64,max(12,round(2*pi*r/skok))) * 2
    ile = max(2,min(8,round((gora-dol)/skok*2)))
    promien = (r+0.12)/cos(pi/n)
    def punkt(i,j):
        kat = 2*pi*i/n
        szczyt = 0 < j < ile and (i+j)%2
        a = promien + (wypuklosc if szczyt else 0)
        return V(a*cos(kat),a*sin(kat),dol+(gora-dol)*j/ile)
    def sciana(*w):
        return Part.Face(Part.makePolygon([*w,w[0]]))
    rzedy = [[punkt(i,j) for i in range(n)] for j in range(ile+1)]
    sciany = [sciana(*reversed(rzedy[0])),sciana(*rzedy[-1])]
    for j,(dolny,gorny) in enumerate(zip(rzedy,rzedy[1:])):
        for i in range(n):
            k=(i+1)%n
            a,b,c,d=dolny[i],dolny[k],gorny[k],gorny[i]
            if (i+j)%2:
                a,b,c,d=b,c,d,a
            sciany.extend((sciana(a,b,c),sciana(a,c,d)))
    bryla = Part.makeSolid(Part.makeShell(sciany))
    if not bryla.isValid():
        raise ValueError("Nie udało się zamknąć powierzchni moletu.")
    return bryla.cut(walec(r-0.35,dol-1,gora+1))


def nakretka(m):
    """Zwoje narzędzia i trzpienia mają wspólny początek fazy."""
    g,h,r,k = wymiary(m)
    narzedzie = gwinty.bryla(g, 9*g.skok, m.luz_stopki, True)
    narzedzie.translate(V(0,0,-11-7*g.skok))
    dol = -11-5*g.skok
    rdzen = walec(r-0.18,dol,-11)
    return rdzen.fuse(molet(r,dol,-11,True,0.9)).cut(narzedzie).removeSplitter()


def pierscien(r, dol, gora, szerokosc):
    return walec(r+szerokosc/2,dol,gora).cut(walec(r-szerokosc/2,dol-1,gora+1))
