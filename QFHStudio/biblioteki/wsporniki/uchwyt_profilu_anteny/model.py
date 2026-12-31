"""Parametryczna kostka antenowa: X wzdłuż boomu, Y wzdłuż rurki, Z do góry.

Wariant izolowany nie wymaga wiercenia przewodnika. Wariant przelotowy
przewiduje centralny otwór montażowy; nie modeluje styku elektrycznego.
"""
from qfh_studio.jezyk import T
from math import isfinite, ceil
from FreeCAD import Vector as V
import Part

from qfh_studio.konstrukcje.krawedzie import zlagodz

LUZ_OTWORU = 0.4
MIN_POD_WKLADKA = 1.5
MIN_MOSTEK_RURKI = 2.0
DODATEK_NAKRETKI = 5.0
EPS = 0.05

def blok(x1, x2, y1, y2, z1, z2):
    return Part.makeBox(x2-x1, y2-y1, z2-z1, V(x1,y1,z1))

def walec_z(srednica, x, y, z1, z2):
    return Part.makeCylinder(srednica/2,z2-z1,V(x,y,z1),V(0,0,1))

def walec_y(srednica, x, y1, y2, z):
    return Part.makeCylinder(srednica/2,y2-y1,V(x,y1,z),V(0,1,0))

def wymiary(p):
    """Wspólne wymiary otworów, szczęk i próbek; mm."""
    klucze = ("szer_bomu","wys_bomu","scianka_bomu","element","scianka_elementu",
              "odstep","sruba_bomu","sruba_docisku","otwor_wkladki","glebokosc_wkladki",
              "scianka","luz_elementu","luz_bomu","prowadzenie","przelot","podglad")
    if any(not isfinite(p[k]) for k in klucze):
        raise ValueError(T("Wprowadź skończone liczby."))
    b,H,t,d,td = (p[k] for k in klucze[:5])
    s, luz, luz_b, rant = (p[k] for k in ("scianka","luz_elementu","luz_bomu","prowadzenie"))
    odst, sr, sd = (p[k] for k in ("odstep","sruba_bomu","sruba_docisku"))
    if not (b>0 and H>0 and 0<2*t<min(b,H)):
        raise ValueError(T("Ścianka boomu musi być cieńsza niż połowa jego najmniejszego wymiaru."))
    if not (d>0 and 0<=2*td<d):
        raise ValueError(T("Ścianka rurki musi być cieńsza niż połowa średnicy; 0 oznacza pręt."))
    if s<2 or luz<0 or luz_b<0 or rant<0 or rant>H:
        raise ValueError(T("Sprawdź minimalną ściankę, luzy i wysokość bocznych rantów."))
    if sr not in (3,4,5,6) or sd not in (3,4,5):
        raise ValueError(T("Wybierz całkowitą średnicę nominalną śruby z zakresu formularza."))
    centralny = bool(p["przelot"])
    r = (d+luz)/2
    h = odst+d/2
    podzial = max(0.5,luz+0.2)/2
    gora_dolu, dol_gory = h-podzial, h+podzial
    gora = h+r+s
    if odst-luz/2 < s:
        raise ValueError(T("Zwiększ odstęp: pod otworem musi pozostać minimalna ścianka."))
    pol_y = (b+luz_b)/2+s
    # Śruby nie mogą przeciąć bocznej ścianki profilu.
    if b-2*t < sr+LUZ_OTWORU+1:
        raise ValueError(T("Śruba mocująca jest za duża w stosunku do wolnego prześwitu profilu."))
    if centralny:
        if d < sr+LUZ_OTWORU+MIN_MOSTEK_RURKI:
            raise ValueError(T("Śruba centralna za duża dla tej średnicy elementu. Zmniejsz śrubę lub użyj wariantu izolowanego."))
        pol_x = max(r+s, sr/2+s+2)
        pol_korpusu = pol_x
        x_doc = x_bom = ()
        gr_flanszy = gora_dolu
    else:
        rw=p["otwor_wkladki"]/2
        if rw<=0 or p["glebokosc_wkladki"]<=0:
            raise ValueError(T("Otwór wkładki i jego głębokość muszą być dodatnie."))
        if p["glebokosc_wkladki"]+MIN_POD_WKLADKA>gora_dolu:
            raise ValueError(T("Za mało tworzywa pod wkładką. Zwiększ odstęp lub zmniejsz jej głębokość."))
        if p["otwor_wkladki"]<sd*0.75:
            raise ValueError(T("Otwór wkładki zbyt mały w stosunku do śruby docisku."))
        rr=max(rw,(sd+LUZ_OTWORU)/2)
        x = r+rr+s
        x_doc=(-x,x)
        # Zostaw miejsce na podkładkę i przytrzymanie śruby kluczem.
        pol_korpusu=x+max(rr,sd)+s
        x_m=pol_korpusu+sr+2
        x_bom=(-x_m,x_m)
        pol_x=x_m+sr+s
        gr_flanszy=min(gora_dolu,max(s,4.0))
    return dict(b=b,H=H,t=t,d=d,td=td,s=s,r=r,h=h,pol_y=pol_y,pol_x=pol_x,
                pol_korpusu=pol_korpusu,gora_dolu=gora_dolu,dol_gory=dol_gory,gora=gora,
                x_doc=x_doc,x_bom=x_bom,gr_flanszy=gr_flanszy,centralny=centralny,
                sr=sr,sd=sd,rant=rant,luz_b=luz_b)

def buduj(p):
    w=wymiary(p)
    b,H,t,d,td=(w[k] for k in ("b","H","t","d","td"))
    X,Y,K=(w[k] for k in ("pol_x","pol_y","pol_korpusu"))
    lo,hi,top=(w[k] for k in ("gora_dolu","dol_gory","gora"))
    h,r,s=(w[k] for k in ("h","r","s"))
    dol=blok(-X,X,-Y,Y,0,w["gr_flanszy"])
    if w["gr_flanszy"]<lo:
        dol=dol.fuse(blok(-K,K,-Y,Y,w["gr_flanszy"]-EPS,lo))
    if w["rant"]>0:
        kraw=(b+w["luz_b"])/2
        for y1,y2 in ((-Y,-kraw),(kraw,Y)):
            dol=dol.fuse(blok(-X,X,y1,y2,-w["rant"],EPS))
    gora=blok(-K,K,-Y,Y,hi,top)
    kanal=walec_y(2*r,0,-Y-1,Y+1,h)
    dol,gora=(zlagodz(x.removeSplitter(),V(0,0,1),min(2.5,0.6*s),min(1.2,0.3*s)) for x in (dol,gora))
    dol=dol.cut(kanal)
    gora=gora.cut(kanal)
    otw=w["sr"]+LUZ_OTWORU
    if w["centralny"]:
        os=walec_z(otw,0,0,-H-1,top+1)
        dol=dol.cut(os); gora=gora.cut(os)
    else:
        for x in w["x_bom"]:
            dol=dol.cut(walec_z(otw,x,0,-1,w["gr_flanszy"]+1))
        for x in w["x_doc"]:
            dol=dol.cut(walec_z(p["otwor_wkladki"],x,0,lo-p["glebokosc_wkladki"],lo+1))
            gora=gora.cut(walec_z(w["sd"]+LUZ_OTWORU,x,0,hi-1,top+1))
    dol,gora=dol.removeSplitter(),gora.removeSplitter()
    if any(not t.isValid() or len(t.Solids)!=1 or t.Volume<=0 for t in (dol,gora)):
        raise ValueError(T("Nie udało się utworzyć jednej bryły szczęki. Sprawdź nastawy."))
    czesci=[("Korpus kostki na boom",dol,True),("Docisk rurki",gora,True)]
    if p["podglad"]:
        bx,by=X+10,Y+10
        boom=blok(-bx,bx,-b/2,b/2,-H,0).cut(blok(-bx-1,bx+1,-b/2+t,b/2-t,-H+t,-t))
        el=walec_y(d,0,-by,by,h)
        if td:
            el=el.cut(walec_y(d-2*td,0,-by-1,by+1,h))
        if w["centralny"]:
            os=walec_z(otw,0,0,-H-1,top+1)
            boom=boom.cut(os); el=el.cut(os)
        else:
            for x in w["x_bom"]:
                boom=boom.cut(walec_z(otw,x,0,-H-1,1))
        czesci.extend([("Próbka profilu Al – nie drukować",boom.removeSplitter(),False),
                        ("Próbka elementu Al – nie drukować",el.removeSplitter(),False)])
    opis=[T("Boom {0:g} × {1:g} mm; element Ø{2:g} mm; powierzchnia–powierzchnia {3:g} mm, oś elementu {4:g} mm nad profilem.").format(b, H, d, p['odstep'], h),
          T("Kostka {0:.1f} × {1:.1f} mm, rant {2:g} mm. Otwór montażowy Ø{3:g} mm.").format(2*X, 2*Y, w['rant'], otw),
          T("Rurki i profil w podglądzie są krótkimi próbkami metalu, nie są przeznaczone do druku ani cięcia całej anteny.")]
    if w["centralny"]:
        dl=5*ceil((top+H+DODATEK_NAKRETKI)/5)
        opis += [T("Jedna śruba M{0:g}, orientacyjnie {1:g} mm z podkładkami i nakrętką; zmierz rzeczywisty pakiet.").format(w['sr'], dl),
                 T("Centralny otwór przez obie szczęki, element i profil; wiercenie w rurce osłabia ją. Nie zgniataj cienkich ścianek, rozważ właściwie dobrane tulejki dystansowe."),
                 T("Metalowa śruba może elektrycznie łączyć metale; usuń izolujące powłoki w przewidzianych miejscach styku i zmierz ciągłość. To nie jest bezpośredni styk rurki z boomem — pozostaje odstęp."),
                 T("UWAGA RF: tylko reflektor i direktory o geometrii przewidzianej dla tego mocowania. Nie zwieraj rozciętego dipola. Nie przenoś wymiarów i SWR z wersji izolowanej.")]
    else:
        dl=5*ceil((w["gr_flanszy"]+H+DODATEK_NAKRETKI)/5)
        doc=top-hi+(hi-lo)+p["glebokosc_wkladki"]
        opis += [T("Dwie śruby M{0:g} do boomu, rozstaw {1:.1f} mm; orientacyjnie {2:g} mm przy przejściu przez cały profil.").format(w['sr'], 2*w['x_bom'][1], dl),
                 T("Dwa otwory w docisku Ø{0:g} mm, rozstaw {1:.1f} mm; otwory wkładek Ø{2:g} × {3:g} mm. Śrubę docisku dobierz do wkładki: nie za długą (dostępna droga ok. {4:.1f} mm).").format(w['sd']+LUZ_OTWORU, 2*w['x_doc'][1], p['otwor_wkladki'], p['glebokosc_wkladki'], doc),
                 T("Nie wierć rurki antenowej. Wkładki i śruby docisku nie mogą dotykać elementu ani boomu. Śruby mocujące leżą poza obrysem rurki. Sprawdź izolację omomierzem."),
                 T("UWAGA RF: izolacja galwaniczna nie usuwa sprzężenia pojemnościowego z metalowym boomem; zmierz antenę.")]
    opis += [T("Zrób próbkę pasowania w docelowym materiale. Do pracy na zewnątrz rozważ ASA; wytrzymałość, odporność UV i pełzanie uchwytu trzeba sprawdzić. Nie jest to obliczenie bezpieczeństwa mocowania na maszcie.")]
    return czesci,opis
