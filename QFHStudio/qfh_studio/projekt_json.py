"""Jawne wymiary gotowej QFH oraz przenośna definicja panelu."""
import json
from dataclasses import asdict, replace
from math import hypot, pi, sqrt, isfinite
from . import obliczenia as o, mechanika as mech, krzywe, strojenie


def pomiar(p, zewn=False):
    a = o.uloz(p).petle[0]
    dodatek = p.drut if zewn else 0
    return [round(x, 6) for x in (2*a.promien+p.drut,a.duza+dodatek,a.mala+dodatek)]


def odwroc(p, wymiary, zewn=False):
    if p.topologia != o.KLASYCZNA or len(p.pasma)!=1:
        raise ValueError("Suwmiarka wymaga jednej klasycznej QFH.")
    d,h,l = wymiary
    b = p.pasma[0]
    d -= p.drut
    if zewn:
        h -= p.drut
        l -= p.drut
    if not (0 < d <= 3000 and 0 < l < h <= 5000 and b.f>0 and b.skala>0):
        raise ValueError("Sprawdź średnicę i kolejność wysokości ramek.")
    # Odwrotność petle_z_wspolczynnikow. Skala nie może drugi raz powiększyć pomiaru.
    a,c = [2*(d+hypot(z,pi*d*p.skret)) for z in (h,l)]
    smuklosc = 1/sqrt(((a+c)/(4*d)-1)**2-(pi*p.skret)**2)
    b = replace(b,dlugosc=(a+c)/(2*o.dlugosc_fali(b.f)*b.skala),rozstrojenie=(a-c)/(a+c))
    wynik = replace(p,pasma=(b,),smuklosc=smuklosc)
    gotowy = o.normalizuj(wynik)[0]
    if any(abs(x-y)>0.00001 for x,y in zip(pomiar(gotowy,zewn),wymiary)):
        raise ValueError("Wymiary wychodzą poza zakres generatora. Sprawdź D/H i drut.")
    return wynik


def zapisz(p,m,s):
    dane = dict(format="GeneratorAnten-QFH-1",antena=asdict(p),mechanika=asdict(m),strojenie=asdict(s))
    if m.suwmiarka:
        dane["wymiary_mm"] = dict(zip(("srednica_zewnetrzna","duza","mala"),pomiar(p,m.po_zewnatrz)))
    return json.dumps(dane,ensure_ascii=False,indent=2,allow_nan=False)


def sprawdz(dane,wzor):
    if isinstance(wzor,dict):
        if not isinstance(dane,dict) or dane.keys()!=wzor.keys():
            raise ValueError("Niepełna lub nieznana definicja pól JSON.")
        for k,v in wzor.items():
            sprawdz(dane[k],v)
    elif isinstance(wzor,(tuple,list)):
        if not isinstance(dane,list) or len(dane) not in (1,2):
            raise ValueError("Oczekiwano jednego albo dwóch pasm.")
        for b in dane:
            sprawdz(b,wzor[0])
    elif type(wzor) is float:
        if type(dane) not in (float,int) or not isfinite(dane):
            raise ValueError("Oczekiwano liczby skończonej.")
    elif type(dane)!=type(wzor):
        raise ValueError("Nieprawidłowy typ pola JSON.")


def wczytaj(tekst):
    if len(tekst)>500000:
        raise ValueError("Zbyt duża definicja.")
    d=json.loads(tekst)
    if not isinstance(d,dict) or d.get("format")!="GeneratorAnten-QFH-1":
        raise ValueError("Wybierz JSON projektu anteny, a nie definicję złącza.")
    a=d["antena"]
    sprawdz(a,asdict(o.Parametry((o.Pasmo(1500.),))))
    wzor=asdict(mech.Mechanika())
    for nazwa in ("obrotowa","romby_klosza","romby_bazy","podzialka","wypuklosc","uszczelniona_komora"):
        d["mechanika"].setdefault(nazwa,wzor[nazwa])
    sprawdz(d["mechanika"],wzor)
    sprawdz(d["strojenie"],asdict(strojenie.Swoboda()))
    a["pasma"]=tuple(o.Pasmo(**b) for b in a["pasma"])
    a["krzywa"]=krzywe.Krzywa(**a["krzywa"])
    p,m,s=o.Parametry(**a),mech.Mechanika(**d["mechanika"]),strojenie.Swoboda(**d["strojenie"])
    if (m.stopka_m not in (0,*mech.detale.ROZMIARY) or m.teren not in (0,1,2)
            or m.mocowanie not in mech.MOCOWANIA or m.gniazdo_typ not in mech.GNIAZDA
            or p.topologia not in o.TOPOLOGIE or not 1<=p.segmenty<=100 or not 1<=p.wsporniki<=100
            or any(not o.F_MIN<=b.f<=o.F_MAX for b in p.pasma)):
        raise ValueError("Nieobsługiwane parametry projektu.")
    if m.suwmiarka:
        w=d["wymiary_mm"]
        sprawdz(w,dict(srednica_zewnetrzna=0.,duza=0.,mala=0.))
        p=odwroc(p,[w[k] for k in ("srednica_zewnetrzna","duza","mala")],m.po_zewnatrz)
    return p,m,s
