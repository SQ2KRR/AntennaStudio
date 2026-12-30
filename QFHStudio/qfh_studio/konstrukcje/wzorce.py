"""Źródłowe wymiary, niezależne od silnika RF. Jednostki: MHz i mm.

Wartości w osi przewodników. Nie kopiujemy zdjęć ani modeli autorów.
Zachowujemy rozstawy nierównomierne i jawnie rozróżniamy warianty montażu.
"""
from qfh_studio.jezyk import T
from dataclasses import dataclass
from math import isfinite

UWAGI_RF = ("UWAGA RF:", "RF NOTE:", "ВНИМАНИЕ, РЧ:")   # projekt zapisany w jednym języku można otworzyć w innym


@dataclass(frozen=True)
class WzorzecYagi:
    klucz: str
    nazwa: str
    f: float
    srednica: float
    polozenia: tuple
    dlugosci: tuple
    zrodlo: str
    montaz: str
    zysk_dbi: float

    def wymiary(self, f):
        if not isfinite(f) or f <= 0:
            raise ValueError(T("Częstotliwość musi być dodatnia i skończona."))
        k = self.f / f
        x = self.polozenia
        l = self.dlugosci
        return {"l_R": l[0]*k, "l_W": l[1]*k,
                **{f"l_D{i}": l[i+1]*k for i in range(1,4)},
                "a_R": (x[1]-x[0])*k, "a_D": (x[2]-x[1])*k,
                "a_2": (x[3]-x[2])*k, "a_3": (x[4]-x[3])*k}

DK = "https://dk7zb.darc.de/70cm/5.htm"
DG = "https://www.dg7ybn.de/432MHz/70_5.htm"
# DK7ZB: środek deklarowanego pasma 430–440 MHz, nie podana częstotliwość rezonansu.
YAGI = {
    x.klucz: x for x in (
        WzorzecYagi("dk7zb_4", "DK7ZB 50 Ω, Ø4 mm", 435, 4,
                     (0,155,238,420,590), (334,325,303,301,292), DK,
                     T("Wariant szerokopasmowy; dławik kabla wg autora. Generator stosuje własny montaż, nie odtwarza całej mechaniki."), 10.85),
        WzorzecYagi("dk7zb_6", "DK7ZB 50 Ω, Ø6 mm", 435, 6,
                     (0,155,238,420,590), (332,323,298,296,286), DK,
                     T("Wariant szerokopasmowy; dławik kabla wg autora. Generator stosuje własny montaż, nie odtwarza całej mechaniki."), 10.85),
        WzorzecYagi("dg7ybn_6", "DG7YBN YBN 70-5m, Ø6 mm", 432, 6,
                     (0,91,133,266,480), (336,323,311.5,302.5,277), DG,
                     T("Kolumna dla boomu z tworzywa i izolatorów; długości podwojone z tabeli połówek. Wersja z dipolem prostym, nie pętlowym."), 10.3),
    )
}

def dla_yagi(p):
    """Pole ukryte przy innej liczbie elementów nie zmienia projektu."""
    return YAGI.get(p.get("wzorzec_yagi")) if int(p["ile"]) == 5 else None

def uwagi_yagi(p, wzorzec):
    f = p["f"]
    d = wzorzec.srednica * wzorzec.f / f
    uwagi = [T("Średnica odpowiadająca skali źródła: {0:.3f} mm; wybrana: {1:.3f} mm.").format(d, p['drut']),
             T("Rozstaw i długości skalowane geometrycznie, bez gwarancji RF. Szczelina, złącze, dławik i mocowania są parametrami własnymi.")]
    if abs(p["drut"]/d-1) > .05:
        uwagi.append(T("UWAGA RF: średnica różni się o ponad 5% od podobieństwa geometrycznego. Włącz strojenie; nie traktuj wymiarów jako gotowego projektu autora."))
    if abs(f/wzorzec.f-1) > .03:
        uwagi.append(T("UWAGA RF: częstotliwość poza okolicą pasma źródłowego. Skala nie przenosi pomiarów ani wpływu dielektryka."))
    return uwagi

@dataclass(frozen=True)
class WzorzecBiquad:
    klucz: str
    nazwa: str
    f: float
    bok: float
    h: float
    srednica: float | None
    reflektor: tuple[float, float]
    url: str
    uwaga: str

    def wymiary(self, f):
        if not isfinite(f) or f <= 0:
            raise ValueError(T("Częstotliwość musi być dodatnia i skończona."))
        k = self.f / f
        return {"bok": self.bok*k, "h": self.h*k}

BIQUAD = {v.klucz: v for v in (
    WzorzecBiquad("marty_2400", T("Martybugs, 2,4 GHz"), 2400, 30.5, 15, 1.6, (123,123),
                   "https://martybugs.net/wireless/biquad/", T("Odstęp przybliżony; ekran kabla do samego zasilania; reflektor płaski.")),
    WzorzecBiquad("dg5ygi_2442", "DG5YGI, 2442 MHz", 2442, 30.90, 16.38, 1.5, (133,83),
                   "https://subd.de/13cm_dquad.html", T("Blacha netto 133 × 83 mm z opisu budowy, mimo odmiennych wymiarów w wykazie materiału. Zaokrąglone naroża uproszczone do prostokąta.")),
    WzorzecBiquad("kraus_5750", T("DG8GB / Kraus, 5750 MHz – punkt startowy"), 5750, 12.7, 6.5, .59, (60,60),
                   "https://www.gunthard-kraus.de/CD_Kraus-Publications/Alle_Publikationen/2020-4_Entwurf%20einer%20Biquad-Antenne%20f%C3%BCr%205%2C8%20GHz/04_UKW_S203_210.pdf",
                   T("Kalkulator z rys. 1 przed optymalizacją; autor uzyskał najpierw rezonans ok. 5650 MHz, później korygował ramiona. Model i zasilanie nie są identyczne.")),
)}

def dla_biquada(p):
    return BIQUAD.get(p.get("wzorzec_biquad"))

def uwagi_biquada(p, ref):
    t = [ref.uwaga, T("Wzorzec dotyczy boku i wysokości; reflektor źródłowy można wyłączyć. Średnicę drutu, szczelinę i złącze wybiera użytkownik.")]
    if ref.srednica:
        d = ref.srednica*ref.f/p["f"]
        t.append(T("Średnica odpowiadająca skali źródła: {0:.3f} mm; wybrana: {1:.3f} mm.").format(d, p['drut']))
        if abs(p["drut"]/d-1)>.05:
            t.append(T("UWAGA RF: średnica różni się o ponad 5% od podobieństwa geometrycznego. Sprawdź symulację i pomiar."))
    if abs(p["f"]/ref.f-1)>.03:
        t.append(T("UWAGA RF: skalowanie poza okolicą pasma źródłowego nie przenosi wyników pomiaru."))
    return t

# Wzorce dodatkowych rodzin. Jednostki: mm, poza jawnie wskazanymi stosunkami.
@dataclass(frozen=True)
class WzorzecGeometrii:
    klucz: str
    rodzina: str
    nazwa: str
    f: float
    srednica: float | None
    dane: tuple
    url: str
    uwaga: str
    wybieralny: bool = True
    liczba: int | None = None

    def wymiary(self, f):
        if not isfinite(f) or f <= 0:
            raise ValueError(T("Częstotliwość musi być dodatnia i skończona."))
        return {k: v if k in STOSUNKI else v*(self.f/f) for k,v in self.dane}

STOSUNKI = ("k_R", "k_D", "k_a")
OPISY = {"A":T("Szerokość"), "B":T("Końcówka wibratora"), "C":T("Szczelina między końcówkami"),
         "D":T("Końcówka reflektora"), "l_W":T("Długość promiennika"), "l_P":T("Droga od osi do końca przeciwwagi"),
         "o_W":T("Obwód pętli zasilanej"), "k_R":"R/W", "k_D":"D/W", "a":T("Rozstaw pętli"),
         "obwod":T("Obwód trójkąta"), "k_a":T("Podstawa / obwód")}
# Liczby źródłowe, a nie odtworzenie cudzych modeli. Wzorce porównawcze nie są wybieralne.
GEOMETRIE = {r.klucz:r for r in (
    WzorzecGeometrii("s59ekl_433","moxon","S59EKL 433,5 MHz",433.5,2,
        (("A",248),("B",31.9),("C",12.5),("D",47.9)),
        "https://s59ekl.si/wp-content/uploads/2024/04/moxon_70cm_2.pdf",
        T("Drut aluminiowy, drewniane rozpórki, izolacyjna rura PVC 23 mm, opaski; dane z rodziny równań Cebika.")),
    WzorzecGeometrii("dressel_432","moxon",T("Dressel 432,7 MHz"),432.7,1.628,
        (("A",248.8),("B",32.6),("C",12),("D",47.9)),
        "https://web.stanford.edu/group/scpnt/gpslab/pubs/theses/LouisDresselThesis2018.pdf#page=52",
        T("Tabela 3.2, s. 36, drut 14 AWG Cu na styropianie; MoxGen, nie niezależna teoria.")),
    WzorzecGeometrii("dressel_782","moxon",T("Dressel 782 MHz"),782,1.628,
        (("A",137.1),("B",17.1),("C",7.5),("D",26.6)),
        "https://web.stanford.edu/group/scpnt/gpslab/pubs/theses/LouisDresselThesis2018.pdf#page=52",
        T("Tabela 3.2; ta sama średnica 14 AWG co przy 432,7 MHz, inne proporcje.")),
    WzorzecGeometrii("cebik_146","moxon",T("Cebik 145,9 MHz (jedna rama)"),145.9,3/16*25.4,
        tuple(zip(("A","B","C","D"),(29.05*25.4,3.81*25.4,1.4*25.4,5.59*25.4))),
        "https://zanotowane.pl/1173/1228/",
        T("QST VIII 2001, tabela 1; geometria jednej ramy z pary skrzyżowanej. Rurki nylonowe utrzymują szczelinę C; brak układu fazującego w naszym modelu.")),
    WzorzecGeometrii("cebik_436","moxon",T("Cebik 435,6 MHz (jedna rama)"),435.6,.0808*25.4,
        tuple(zip(("A","B","C","D"),(9.72*25.4,1.25*25.4,.49*25.4,1.88*25.4))),
        "https://zanotowane.pl/1173/1228/",
        T("QST VIII 2001, tabela 1 (tekst podaje 435,5 MHz); pojedyncza rama, nie skrzyżowany zestaw. Izolacyjna rurka na końcach.")),
    WzorzecGeometrii("rsgb_145","dipol","RSGB 145 MHz",145,2,(("l_W",992),),
        "https://www.rsgbshop.org/acatalog/PDF/RC_Handbook_12_sample.pdf#page=15",
        T("P. Swallow G8EZE, Radio Communication Handbook, s. 16.1, rys. 16.3: prosty dipol, drewno, przewód koncentryczny i dławik.")),
    WzorzecGeometrii("rsgb_435","dipol","RSGB 432–438 MHz",435,2,(("l_W",326),),
        "https://www.rsgbshop.org/acatalog/PDF/RC_Handbook_12_sample.pdf#page=15",
        T("S. 16.1, długość od końca do końca, 435 MHz jako środek podanego pasma.")),
    WzorzecGeometrii("pd8jo_145","delta","PD8JO 145,150 MHz",145.15,None,
        (("obwod",2109),("k_a",1/3)),
        "https://www.pd8jo.nl/2025/06/26/building-a-2m-loop-antenna-for-some-144mhz-ham-radio-fun/",
        T("Trzy boki po 703 mm, odcinek kabla 75 Ω 355 mm; obwód cięcia przyjęto jako obwód osiowy. Zasilanie i szczelina własne.")),
    WzorzecGeometrii("hb9v_432","qq",T("HB9V 432,2 MHz — geometria, bez gamma"),432.2,None,
        (("o_W",709),("k_R",726/709),("k_D",688/709),("a",164)),
        "https://hb9v.ch/en/antenne-quad-cubique-formules-calcul-metres-gamma-match/",
        T("Obwody z tabeli, nie długości cięcia z zapasem. Źródło stosuje zamknięty wibrator i gamma match, generator rozciętą pętlę; nie przenosi dopasowania."),False,4),
    WzorzecGeometrii("hb9v_145","qq",T("HB9V 145 MHz — geometria, bez gamma"),145,None,
        (("o_W",2113),("k_R",2165/2113),("k_D",2050/2113),("a",488)),
        "https://hb9v.ch/en/antenne-quad-cubique-formules-calcul-metres-gamma-match/",
        T("Tabela szczegółowa czterech pętli; rozpórki krzyżowe z izolatora. Gamma match wymaga osobnego modelu."),False,4),
    WzorzecGeometrii("m0ukd_gp","gp",T("M0UKD — przeciwwagi wydłużone"),435,None,
        (("l_W",299792.458/435*.25*.95),("l_P",299792.458/435*.28*.95)),
        "https://m0ukd.com/calculators/quarter-wave-ground-plane-antenna-calculator/",
        T("Wzory 0,95·λ/4 i 0,95·0,28·λ; dla porównania przyjmujemy drogę prądu od osi. Nie jest to fizyczna długość drutu od otworu kołnierza; typowo cztery przeciwwagi.")),
    WzorzecGeometrii("kc1ght_gp","gp",T("KC1GHT 70 cm — model 4NEC2"),437,1.6256,
        (("l_W",162),("l_P",181)),
        "https://www.kc1ght.com/antennas/uhf-ground-plane-antenna",
        T("Wymiary symulacyjne kalkulatora M0UKD, minimum SWR autora przy 437 MHz; w prototypie użyto grubszego drutu i SO-239. Porównanie drogi prądu, nie długości cięcia."),False),
    WzorzecGeometrii("lb5jj_gp","gp",T("LB5JJ 433,775 MHz — pomiar autora"),433.775,8,
        (("l_W",159),("l_P",157)),
        "https://github.com/radiohyperactivity/433MHz-GP-Antenna",
        T("Długości rur po strojeniu, maszt Al 35 mm, inny układ nasad i zasilania; nie utożsamiać długości rur z drogą prądu od osi."),False),
)}

def dla_rodziny(klucz, p):
    ref = GEOMETRIE.get(p.get("wzorzec_"+klucz))
    if not ref or ref.rodzina != klucz or not ref.wybieralny:
        return None
    if klucz == "dipol" and p.get("kat",180) != 180:
        return None
    return ref

def pole_geometrii(klucz, gdy=()):
    from .podstawy import Pole
    return Pole("wzorzec_"+klucz, T("Punkt wyjścia z literatury"), "wzory",
        T("Dotychczasowe wzory lub geometria publikacji. Średnica, zasilanie i mocowania pozostają osobne; sprawdź symulację i pomiar."),
        opcje=(("wzory",T("Dotychczasowe wzory")),*((r.klucz,r.nazwa) for r in GEOMETRIE.values() if r.rodzina==klucz and r.wybieralny)),gdy=gdy)

def wzory_geometrii(klucz, p):
    from .podstawy import Wzor, fala
    ref = dla_rodziny(klucz,p)
    if not ref:
        return None
    f = p["f"]
    return [Wzor("λ",T("Długość fali"),"λ = 299792,458 / f",f"299792,458 / {f:g}",fala(f),"mm","fala")] + [
        Wzor(k,OPISY[k],T("Stosunek ze źródła") if k in STOSUNKI else "w = w_ref · f_ref / f",
             f"{v:g}" if k in STOSUNKI else f"{v:g} · {ref.f:g} / {f:g}",
             v if k in STOSUNKI else v*(ref.f/f),"" if k in STOSUNKI else "mm",ref.klucz,k)
        for k,v in ref.dane]

def uwagi_geometrii(p, ref):
    t = [ref.uwaga,T("Wymiary są punktem startowym, nie potwierdzeniem parametrów. Szczelina, złącze, mocowanie i dielektryki mogą zmienić wynik.")]
    if ref.srednica:
        d=ref.srednica*ref.f/p["f"]
        t.append(T("Średnica odpowiadająca skali źródła: {0:.3f} mm, wybrana: {1:.3f} mm.").format(d, p['drut']))
        if abs(p["drut"]/d-1)>.05:
            t.append(T("UWAGA RF: średnica różni się o ponad 5% od skali źródła."))
    else:
        t.append(T("Brak jednoznacznej średnicy przewodnika źródłowego; nie można ocenić podobieństwa średnic."))
    if abs(p["f"]/ref.f-1)>.03:
        t.append(T("UWAGA RF: skalowanie poza okolicą pasma źródłowego nie przenosi wyników pomiaru."))
    return t


def uwagi_projektu(klucz,p):
    """Krótki zapis w wykazie części i na panelu, niezależny od otwarcia teorii."""
    if klucz=="yagi":
        ref=dla_yagi(p)
        uwagi=uwagi_yagi(p,ref) if ref else []
    elif klucz=="biquad":
        ref=dla_biquada(p)
        uwagi=uwagi_biquada(p,ref) if ref else []
    else:
        ref=dla_rodziny(klucz,p)
        uwagi=uwagi_geometrii(p,ref) if ref else []
    if not ref:
        return []
    wynik=[T("Punkt wyjścia geometrii: {0}. Nie jest to kompletna kopia anteny źródłowej.").format(ref.nazwa)]
    wynik.extend(u for u in uwagi if u.startswith(UWAGI_RF))
    if getattr(ref,"srednica",None) is None:
        wynik.append(T("UWAGA RF: brak jednoznacznej średnicy w źródle; sprawdź wpływ wybranego przewodnika."))
    if not p.get("dobierz",True):
        wynik.append(T("UWAGA RF: wyłączono dobór wymiarów ze wzorca. Zmierz dopasowanie przed nadawaniem."))
    return wynik
