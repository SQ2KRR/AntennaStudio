"""Uchwyt poprzecznego elementu anteny na jednym lub dwóch gładkich nośnikach."""
from qfh_studio.jezyk import T
from FreeCAD import Vector as V
import Part

from qfh_studio.konstrukcje.krawedzie import zlagodz


def blok(x, y, z, a, b, c):
    return Part.makeBox(a, b, c, V(x, y, z))


def walec(r, l, x, y, z, os):
    return Part.makeCylinder(r, l, V(x, y, z), V(*os))


def gladka(bryla, s):
    """Obrobiona przed wycięciem otworów, żeby pasowania zostały bez zmian."""
    return zlagodz(bryla, V(0, 0, 1), min(2.5, 0.6 * s), min(1.2, 0.3 * s))


def buduj(p):
    d, e, luz = p["boom"], p["drut"], p["luz"]
    r, re = (d + luz) / 2, (e + luz) / 2
    ile, sr, s = int(p["ile"]), p["sruba"], p["scianka"]
    rozstaw = p["rozstaw"] if ile == 2 else 0
    if ile == 2 and rozstaw < 2 * r + s:
        raise ValueError(T("Rozsuń osie nośników: pomiędzy otworami musi zostać ścianka."))
    if p["zatrzask"] and ile != 1:
        raise ValueError(T("Zatrzask tylko dla pojedynczej rurki; wybierz mocowanie skręcane."))
    osie = (-rozstaw / 2, rozstaw / 2) if ile == 2 else (0,)
    h = r + re + p["odstep"]
    if p["odstep"] < s:
        raise ValueError(T("Odstęp między przewodnikiem a nośnikiem musi pomieścić ściankę."))
    L = max(p["dlugosc"], 2 * (re + sr + s), 2 * sr + 4)
    y_sr = rozstaw / 2 + r + s + sr / 2 + 1
    W = 2 * (y_sr + sr / 2 + s)
    bore = [walec(r, L + 2, -L / 2 - 1, y, 0, (1, 0, 0)) for y in osie]
    top = h + re + s
    dol = -r - s
    # Przewodnik w otworze poprzecznym; dwa pasujące rowki w korpusie i docisku.
    przewodnik = walec(re, W + 2, 0, -W / 2 - 1, h, (0, 1, 0))
    if p["zatrzask"]:
        # Szczelina jest mniejsza od średnicy rurki, ramiona rozchylają się podczas wsuwania.
        # Uchwyt wymaga próbki, bo podatność zależy od tworzywa i orientacji druku.
        szcz = 0.74 * d
        bryla = blok(-L / 2, -r-s, dol, L, 2*(r+s), top-dol)
        wyciecie = blok(-L/2-1, -szcz/2, dol-1, L+2, szcz, -dol+1)
        bryla = gladka(bryla, s).cut([*bore, przewodnik, wyciecie]).removeSplitter()
        return [(T("Uchwyt zatrzaskowy"), bryla, True)], [
            T("Wsuwaj rurkę od dołu; nie zatrzaskuj na siłę. Wydrukuj próbkę z docelowego filamentu."),
            T("Przewodnik wsuń poprzecznie; zabezpiecz przed przesuwaniem odpowiednim klejem."),
            T("Ø nośnika {0:g} mm, Ø elementu {1:g} mm; odstęp powierzchni {2:g} mm.").format(d, e, p['odstep'])]
    rozdzial = 0.25
    dolny = blok(-L/2, -W/2, dol, L, W, -dol-rozdzial/2)
    sruby = [walec((sr+0.35)/2, r+s-dol+2, 0, y, dol-1, (0,0,1)) for y in (-y_sr,y_sr)]
    z_ucha = min(r+s, h-rozdzial/2)
    gorny = blok(-L/2,-W/2,rozdzial/2,L,W,z_ucha-rozdzial/2)
    if h-rozdzial/2 > z_ucha:
        gorny = gorny.fuse(blok(-L/2,-r-s,z_ucha-0.1,L,2*(r+s),h-rozdzial/2-z_ucha+0.1))
    gorny = gladka(gorny.removeSplitter(), s).cut([*bore, *sruby, przewodnik]).removeSplitter()
    dolny = gladka(dolny, s).cut([*bore,*sruby]).removeSplitter()
    # Docisk przewodnika ma własną płaszczyznę podziału i dwie śruby po bokach osi Y.
    x_sr = re + sr / 2 + s/2
    # Jeżeli długość korpusu nie wystarcza, odmów zamiast dać otwór poza bryłą.
    if 2*(x_sr+sr/2+s/2) > L:
        raise ValueError(T("Zwiększ długość uchwytu, aby zmieścić wkręty docisku elementu."))
    cap = gladka(blok(-L/2, -r-s, h+rozdzial/2, L, 2*(r+s), top-h-rozdzial/2), s).cut(przewodnik)
    # Otwór przelotowy w pokrywie i pilot w korpusie; śruby nie przecinają nośnika.
    for x in (-x_sr,x_sr):
        cap = cap.cut(walec((sr+0.35)/2, top-h+2,x,0,h-1,(0,0,1)))
        gorny = gorny.cut(walec(0.39*sr, min(5.5, h-r-0.6)+1,x,0,h-min(5.5,h-r-0.6),(0,0,1)))
    return [(T("Korpus"),gorny,True),(T("Dolna obejma"),dolny,True),(T("Docisk elementu"),cap,True)], [
        T("Nośniki: {0} × Ø{1:g} mm; rozstaw osi {2:g} mm. Element Ø{3:g} mm.").format(ile, d, rozstaw, e),
        T("Dwie śruby M{0:g} z nakrętkami i podkładkami (poliamid, jeśli nośność potwierdzona; w przeciwnym razie stal i pomiar RF); dwa wkręty stalowe Ø{1:g} do docisku (dobierz długość do głębokości).").format(sr, sr),
        T("Nie zgniataj rurki; dobierz luz na próbce. Śruby nylonowe w pobliżu pola RF, jeśli mechanicznie wystarczą.")]
