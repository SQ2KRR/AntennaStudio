"""Samodzielna puszka wibratora, z otworami na dwie połówki i kabel."""
from qfh_studio.jezyk import T
from FreeCAD import Vector as V
import Part

from qfh_studio.konstrukcje.krawedzie import zlagodz

NAROZE = 3.0        # mm; rowek i uszczelka biegną współśrodkowo z tym zaokrągleniem


def blok(x,y,z,a,b,c):
    return Part.makeBox(a,b,c,V(x,y,z))


def walec(r,l,x,y,z,os=(0,0,1)):
    return Part.makeCylinder(r,l,V(x,y,z),V(*os))


def slupek(x,y,z,a,b,h,r):
    """Prostopadłościan z zaokrąglonymi pionowymi krawędziami."""
    return zlagodz(blok(x,y,z,a,b,h),V(0,0,1),r,0)


def pierscien(x,y,z,a,b,h,s,r):
    return slupek(x,y,z,a,b,h,r).cut(slupek(x+s,y+s,z-0.1,a-2*s,b-2*s,h+0.2,max(r-s,0.4)))


def buduj(p):
    L,W,H,s = p["dlugosc"], p["szerokosc"], p["wysokosc"], p["scianka"]
    e,k,luz,sr = p["drut"],p["kabel"],p["luz"],p["sruba"]
    if min(L,W) < 2*s+4*sr+10 or H < max(e,k)+2*s+2:
        raise ValueError(T("Puszka zbyt mała na przewodniki, ścianki i słupki. Zwiększ wymiary."))
    if p["uszczelka"] and p["zatrzask"]:
        raise ValueError(T("Uszczelka wymaga równomiernego docisku: wybierz pokrywę na wkręty."))
    if p["uszczelka"] and s < 3.2:
        raise ValueError(T("Dla rowka na uszczelkę ustaw ściankę co najmniej 3,2 mm."))
    dno=s
    # Faza tylko od spodu: górny brzeg ma cały dotykać pokrywy.
    korpus=zlagodz(blok(-L/2,-W/2,0,L,W,H+5),V(0,0,1),NAROZE,min(1.2,0.4*s)).cut(blok(-L,-W,H,2*L,2*W,6)).cut(blok(-L/2+s,-W/2+s,dno,L-2*s,W-2*s,H-dno+1))
    r=(e+luz)/2
    fi_gniazda=p.get("przepust_gniazda",0)
    rk=((fi_gniazda or k)+luz)/2
    rozstaw=p.get("rozstaw_gniazda",0)
    rg=p.get("sruba_gniazda",2)/2 + 0.15
    if rk+s+1 > min(W,H)/2:
        raise ValueError(T("Przepust gniazda nie mieści się w ściance."))
    if fi_gniazda and rozstaw and (rozstaw/2<rk+rg+0.5 or rozstaw/2+rg+s>W/2):
        raise ValueError(T("Otwory kołnierza zachodzą na przepust albo krawędź; zmień rozstaw lub szerokość."))
    z_e=H/2
    # Dwie boczne ścianki: szczelina między ramionami wibratora znajduje się we wnętrzu.
    for znak in (-1,1):
        y=-W/2-1 if znak<0 else W/2-s-1
        korpus=korpus.cut(walec(r,s+2,0,y,z_e,(0,1,0)))
    korpus=korpus.cut(walec(rk,s+2,-L/2-1,0,z_e,(1,0,0)))
    if fi_gniazda and rozstaw:
        for y in (-rozstaw/2,rozstaw/2):
            korpus=korpus.cut(walec(rg,s+2,-L/2-1,y,z_e,(1,0,0)))
    # Dwa uszy montażowe z otworami, poza komorą elektryczną.
    uszy=[]
    for znak in (-1,1):
        x=znak*(L/2+4)
        u=zlagodz(blok(x-5,-5,0,10,10,s),V(0,0,1)).cut(walec((sr+0.5)/2,s+2,x,0,-1))
        uszy.append(u)
    korpus=korpus.fuse(uszy)
    lid=zlagodz(blok(-L/2,-W/2,H+0.15,L,W,p["pokrywa"]),V(0,0,1),NAROZE,min(0.6,0.25*p["pokrywa"]))
    if p["zatrzask"]:
        # Dwa zewnętrzne elastyczne języki z niewielkim zaczepem,
        # wchodzącym w płytkie podcięcie ścianki. Nie są uszczelnieniem.
        for znak in (-1,1):
            y= W/2+luz/2 if znak>0 else -W/2-luz/2-1.6
            tab=blok(-4,y,H-6,8,1.6,6.3)
            most=blok(-4,W/2-0.5 if znak>0 else -W/2-luz/2-1.6,H+0.15,8,2.1+luz/2,p["pokrywa"])
            zaczep=blok(-3,W/2-0.65 if znak>0 else -W/2-luz/2-0.1,H-5.8,6,0.8+luz/2,1.2)
            lid=lid.fuse([tab,most,zaczep])
            korpus=korpus.cut(blok(-3.3,W/2-0.8 if znak>0 else -W/2-0.1,H-6,6.6,0.9,1.6))
    else:
        R=sr/2+1.6
        for x in (-L/2+s+R, L/2-s-R):
            for y in (-W/2+s+R, W/2-s-R):
                # Słupek przecina dno; otwór pilotujący jest ślepy.
                # Przyległe żebro łączy słupek ze ścianą.
                korpus=korpus.fuse(walec(R,H-dno+0.4,x,y,dno-0.4))
                korpus=korpus.cut(walec(sr*0.39,min(7.5,H-dno-0.8)+0.4,x,y,H-min(7.5,H-dno-0.8)))
                lid=lid.cut(walec((sr+0.35)/2,p["pokrywa"]+1,x,y,H))
    wyniki=[("Korpus puszki",korpus.removeSplitter(),True),("Pokrywa",lid.removeSplitter(),True)]
    if p["uszczelka"]:
        # Rowek ma głębokość 0,8; uszczelka wystaje 0,25 mm przed dociskiem.
        row=pierscien(-L/2+0.7,-W/2+0.7,H-0.8,L-1.4,W-1.4,0.9,1.8,NAROZE-0.7)
        wyniki[0]=(wyniki[0][0],korpus.cut(row).removeSplitter(),True)
        uszcz=pierscien(-L/2+0.85,-W/2+0.85,H-0.8,L-1.7,W-1.7,1.05,1.5,NAROZE-0.85)
        wyniki.append(("Uszczelka TPU",uszcz,True))
    opis=[T("Dwa ramiona Ø{0:g} mm; ").format(e) + (T("przepust gniazda Ø{0:g} mm, rozstaw {1:g} mm. ").format(fi_gniazda, rozstaw) if fi_gniazda else T("kabel Ø{0:g} mm. ").format(k)) + T("Wewnątrz ustal szczelinę zasilania według projektu RF."),
          T("Przewód odciąż osobną obejmą/opaską poza puszką. Nie przenoś sił na lutowanie."),
          T("Zatrzaski wymagają próbki pasowania i trwałości.") if p["zatrzask"] else T("Cztery wkręty stalowe Ø{0:g} mm; dobierz długość do ślepego pilota, nie przebijaj dna.").format(sr),
          T("Uszczelka tylko pokrywy; przepusty wymagają osobnego uszczelnienia i próby szczelności.") if p["uszczelka"] else T("Puszka nie ma potwierdzonej szczelności.")]
    return wyniki,opis
