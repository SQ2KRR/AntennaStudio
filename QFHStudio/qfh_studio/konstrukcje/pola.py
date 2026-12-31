"""Ustawienia wspólne dla wszystkich konstrukcji: materiał, nośnik, gniazdo i zasilanie."""
from qfh_studio.jezyk import T

from . import rf
from .podstawy import Pole
from .zlacza import GNIAZDA, KABEL_BEZ_GNIAZDA, KABLE, LINIE_75, domyslna_linia, domyslne_gniazdo, domyslny_kabel

MATERIAL, NOSNIK, ZASILANIE, MASZT = T("Drut i dopasowanie"), T("Nośnik i uchwyty"), T("Złącze i zasilanie"), T("Maszt")

# Średnice, które łatwo kupić: druty instalacyjne, potem pręty i rurki.
SREDNICE = (0.8, 1.0, 1.38, 1.78, 2.26, 2.76, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0)

NOSNIKI = (("szpilka", T("Pręty gwintowane i tulejki (wariant specjalny)")), ("profil", T("Gotowy profil, własna szerokość i wysokość")),
           ("rurka", T("Gotowa rurka okrągła (metal lub izolator)")), ("pret_izol", T("Gładki pręt izolacyjny Ø4–12 mm")), ("rurka_izol", T("Rurka izolacyjna z laminatu lub tworzywa")), ("druk", T("Nośnik drukowany, składany z odcinków")))
MIEJSCA = {
    "wibrator": T("W skrzynce przy wibratorze"), "koniec": T("Na końcu nośnika, za anteną"), "blacha": T("W środku reflektora, od tyłu"),
    "podstawa": T("Pod promiennikiem, w osi rury"), "tyl_linii": T("Z tyłu, przy zwarciu linii"),
    "odczep": T("W skrzynce przy odczepie"), "dol_rury": T("Na rurze pod anteną")}


# Ustawienia, które nie zmieniają prądów w drutach. Po ich zmianie wystarczy złożyć model od nowa.
MECHANICZNE = ("moc", "styl", "izolator", "obejmy_n", "pokrycie_w", "gniazdo", "miejsce", "kabel", "luz", "skala", "nosnik", "material_n", "boom", "wys", "scianka_n", "scianka_rurki", "tworzywo_n", "szpilka_m", "ile_szpilek", "rurka", "maszt", "maszt_fi", "material_masztu", "material_srub_masztu", "x", "y", "z")
# Metalowy nośnik zmienia prądy, a od gniazda, kabla i grubości skrzynki zależy, jak nisko pod elementami leży.
PRZY_METALU = ("moc", "styl", "nosnik", "boom", "wys", "szpilka_m", "ile_szpilek", "gniazdo", "miejsce", "kabel", "luz")
# To, co leży w warsztacie i powtarza się z projektu na projekt.
MATERIALY = ("moc", "styl", "izolator", "obejmy_n", "pokrycie_w", "drut", "luz", "gniazdo", "kabel", "linia", "nosnik", "material_n", "boom", "wys", "scianka_n", "scianka_rurki", "tworzywo_n", "szpilka_m", "ile_szpilek", "rurka", "maszt", "maszt_fi", "material_masztu", "material_srub_masztu")


def domyslna_srednica(f, cel=0.006):
    """Najbliższa handlowa średnica. Ok. 0,006 λ daje sztywny element i jeszcze mieści się w modelu cienkiego drutu."""
    fala = 299792.458 / f
    if f < 60:
        return 2.26
    return min(SREDNICE, key=lambda d: abs(d / fala - cel))


def _opcje(slownik):
    return tuple((k, T(v.nazwa)) for k, v in slownik.items())


def pola_materialu(f, srednica):
    return (
        Pole("drut", T("Średnica drutu lub pręta"), srednica, T("Średnica samego metalu, bez izolacji. Wpływa na długości: grubszy drut daje szersze pasmo."),
             "mm", 0.3, 25.0, MATERIAL),
        Pole("luz", T("Luz pasowania"), 0.3, T("O tyle otwory i rowki są szersze od wkładanej części, na całej średnicy. Sprawdź na jednym uchwycie."),
             "mm", 0.05, 1.0, MATERIAL),
        Pole("dobierz", T("Dobierz wymiary symulacją"), True, T("Wyłączone: wymiary prosto ze wzorów z literatury, bez poprawki. Zobacz okno „Teoria i wzory”."),
             "tak", grupa=MATERIAL, zaawansowane=True),
        Pole("skala", T("Skala wykonania"), 1.0, T("Poprawka po pomiarze: zmierzony rezonans podzielony przez projektowany. 1 oznacza wymiary z symulacji."),
             "", 0.8, 1.2, MATERIAL, True))


def pola_zasilania(f, miejsca, dopasowania, z_trojnikiem=False):
    # Gniazdo powyżej swojej granicznej częstotliwości psuje dopasowanie, więc nie ma go na liście.
    gniazda = _opcje({k: g for k, g in GNIAZDA.items() if g.f_max >= f})
    lista = [Pole("gniazdo", T("Rodzaj złącza"), domyslne_gniazdo(f), T("Wybrane gniazdo pojawi się w modelu, na rysunkach i w otworach."), grupa=ZASILANIE,
                  opcje=(*gniazda, (KABEL_BEZ_GNIAZDA, T("Bez gniazda, kabel wychodzi z anteny"))))]
    if len(miejsca) > 1:
        lista.append(Pole("miejsce", T("Miejsce złącza"), miejsca[0], T("Gdzie w antenie ma siedzieć gniazdo. Przycisk „Pokaż złącze” wskaże je w modelu."),
                          grupa=ZASILANIE, opcje=tuple((m, MIEJSCA[m]) for m in miejsca)))
    lista.append(Pole("kabel", T("Kabel w antenie"), domyslny_kabel(f), T("Odcinek 50 Ω między gniazdem a punktami P1 i P2. Średnica ustala otwory."), grupa=ZASILANIE,
                      opcje=_opcje(KABLE), zaawansowane=True))
    if len(dopasowania) > 1:
        opcje = (("auto", T("Dobierz sam")),) + tuple((k, rf.DOPASOWANIA[k].nazwa) for k in dopasowania)
        lista.append(Pole("dopasowanie", T("Dopasowanie do 50 Ω"), "auto", T("Linia ćwierćfalowa z kabla 75 Ω zamienia opór anteny na 50 Ω. „Wprost” obywa się bez niej."),
                          grupa=ZASILANIE, opcje=opcje, zaawansowane=True))
    if z_trojnikiem or any(rf.DOPASOWANIA[k].zt for k in dopasowania):
        kiedy = T("Dwa równe odcinki łączą obie Yagi z trójnikiem.") if z_trojnikiem else T("Używany tylko wtedy, gdy antena potrzebuje dopasowania.")
        lista.append(Pole("linia", T("Kabel linii λ/4"), domyslna_linia(f), kiedy, grupa=ZASILANIE,
                          opcje=_opcje(LINIE_75), zaawansowane=True))
        lista.append(Pole("vf_wlasne", T("Skrócenie linii λ/4 z karty kabla"), 0.0, T("Stosunek prędkości fali w kablu do prędkości światła. 0 oznacza typową wartość dla wybranego kabla."),
                          "", 0.0, 0.95, ZASILANIE, True))
    return tuple(lista)


def pola_nosnika(f, rodzaj="profil", rozporki=False):
    """Domyślne przekroje rosną z długością fali, bo z nią rośnie ciężar i długość."""
    bok = 10.0 if f > 1000 else 12.0 if f > 300 else 20.0 if f > 100 else 30.0
    szpilka = ("nosnik", ("szpilka",))
    lista = [
        Pole("nosnik", T("Nośnik (boom)"), rodzaj, T("Na czym siedzą elementy. Uchwyty dopasują się do wybranego przekroju."), grupa=NOSNIK, opcje=NOSNIKI),
        Pole("material_n", T("Materiał nośnika"), "metal", T("Metal zmienia pracę anteny. Model uwzględnia uproszczone walce, nie wszystkie prądy ani szczegóły mocowań; wymaga pomiaru."), grupa=NOSNIK,
             opcje=(("metal", T("Metal: stal, aluminium, mosiądz")), ("izolator", T("Nie przewodzi: laminat, PVC, poliamid, drewno"))),
             gdy=("nosnik", ("profil", "rurka", "szpilka"))),
        Pole("boom", T("Szerokość profilu albo średnica rurki"), bok, T("Wymiar zewnętrzny. Dla rurki to jej średnica."), "mm", 4.0, 60.0, NOSNIK,
             gdy=("nosnik", ("profil", "rurka", "pret_izol", "rurka_izol", "druk"))),
        Pole("wys", T("Wysokość profilu"), bok, T("Wymiar pionowy profilu, niezależny od szerokości."), "mm", 5.0, 60.0, NOSNIK,
             gdy=("nosnik", ("profil", "druk"))),
        Pole("scianka_n", T("Ścianka nośnika drukowanego"), 2.0, T("Grubość ścianek pustego w środku profilu."), "mm", 1.2, 6.0, NOSNIK, True,
             gdy=("nosnik", ("druk",))),
        Pole("scianka_rurki", T("Ścianka rurki izolacyjnej"), 1.0, T("Grubość ścianki kupnej rurki, nie może osiągnąć połowy średnicy."), "mm", 0.3, 10.0, NOSNIK,
             gdy=("nosnik", ("rurka_izol",))),
        Pole("tworzywo_n", T("Materiał izolacyjny"), "gfrp", T("Wybierz materiał rzeczywisty. Wpływ dielektryka na RF nie jest jeszcze liczony."), grupa=NOSNIK,
             opcje=(("gfrp", T("Laminat szklany GFRP")), ("pvc", "PVC"), ("pa", T("Poliamid")), ("pom", "POM"), ("inne", T("Inne nieprzewodzące"))),
             gdy=("nosnik", ("pret_izol", "rurka_izol"))),
        Pole("szpilka_m", T("Gwint pręta"), 3 if f > 4000 else 4 if f > 1000 else 6, T("Pręt M3-M8 z marketu. Drukowane tulejki mają otwór większy o luz."), grupa=NOSNIK, gdy=szpilka,
             opcje=tuple((m, f"M{m}") for m in (3, 4, 5, 6, 8))),
        Pole("ile_szpilek", T("Liczba prętów"), 2, T("Dwa pręty stoją jeden nad drugim i ograniczają obrót elementów. Metalowe pręty mogą zmienić strojenie; wybierz izolator albo sprawdź pomiarem."), grupa=NOSNIK, gdy=szpilka,
             opcje=((2, T("Dwa pręty")), (1, T("Jeden pręt")))),
    ]
    if rozporki:
        lista.append(Pole("rurka", T("Średnica rozpórek"), 25.0 if f < 60 else 10.0 if f < 200 else 6.0,
                          T("Rurki z włókna szklanego albo kołki drewniane. Używane, gdy uchwyt nie mieści się na drukarce w całości."), "mm", 3.0, 40.0, NOSNIK, True))
    return tuple(lista)


def pola_masztu(f):
    return (Pole("maszt", T("Obejma na maszt"), True, T("Dwuczęściowy zacisk na pionową rurę za anteną."), "tak", grupa=MASZT),
            Pole("maszt_fi", T("Średnica masztu"), 20.0 if f > 1000 else 32.0, T("Zewnętrzna średnica rury masztu."), "mm", 8.0, 60.0, MASZT,
                 gdy=("maszt", (True,))),
            Pole("material_masztu", T("Materiał masztu"), "metal", T("Maszt nie jest uwzględniony w symulacji RF. Dobierz przekrój i materiał do obciążenia."), grupa=MASZT,
                 opcje=(("metal", T("Metal (stal lub aluminium)")), ("gfrp", T("Laminat szklany GFRP"))), gdy=("maszt", (True,))),
            Pole("material_srub_masztu", T("Śruby i nakrętki obejmy"), "stal", T("Poliamid ogranicza sprzężenie RF, ale wymaga sprawdzenia wytrzymałości, pełzania i warunków atmosferycznych."), grupa=MASZT,
                 opcje=(("stal", T("Stal")), ("pa", T("Poliamid (nylon)"))), gdy=("maszt", (True,))))
