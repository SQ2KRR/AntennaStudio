"""Rejestr modeli: skąd jest każdy wzór, gdzie obowiązuje i który test go pilnuje.

Test `test_rejestru.py` sprawdza, że żadne pole nie jest puste, a podany test istnieje.
"""
from qfh_studio.jezyk import T

from dataclasses import dataclass


@dataclass(frozen=True)
class ModelWzoru:
    klucz: str
    nazwa: str
    zrodlo: str
    miejsce: str        # równanie, tabela albo strona
    jednostki: str
    zakres: str
    dowod: str          # tożsamość geometryczna, wzór empiryczny, symulacja, pomiar, norma
    zalozenia: str
    niepewnosc: str
    test: str           # klasa.metoda w katalogu testy
    wersja: str = "1"


MODELE = (
    ModelWzoru(
        "mom", T("Metoda momentów dla cienkich drutów"), T("R. F. Harrington, Field Computation by Moment Methods (1968); "
        "implementacja własna"), T("równanie potencjałów mieszanych, funkcje trójkątne"), "mm, MHz, Ω, dBic",
        T("średnica drutu do 0,02 λ; przewodniki w powietrzu; masa tylko nieskończona i idealna"),
        T("symulacja porównana z NEC2 i bilansem mocy"),
        T("brak plastiku, strat, kabla, symetryzatora i skończonego reflektora; szczelina zasilania ma długość odcinka"),
        T("wobec NEC2 zwykle do 10% impedancji i 0,3 dB zysku; każdy projekt ma osobną kontrolę zbieżności"),
        "Symulacja.test_zgodnosc_z_nec2", "2"),
    ModelWzoru(
        "petla", T("Długość pętli QFH na walcu"), T("geometria; C. C. Kilgus, Resonant quadrifilar helix design (1970)"),
        "L = 2 sqrt(H² + (πDN)²) + 2D", "mm", T("dowolne wymiary, bez łuków gięcia i szczeliny zasilania"),
        T("tożsamość geometryczna"), T("to długość drutu, a nie warunek rezonansu"), T("dokładna dla osi drutu"),
        "Kalkulator.test_wspolny_walec_nie_zmienia_obwodu"),
    ModelWzoru(
        "coppens", T("Kalkulator QFH"), "J. Coppens (ON6JC), jcoppens.com/ant/qfh/calc",
        T("mnożniki 1,026 i 0,975; tabela skrócenia według średnicy drutu"), "mm, MHz",
        T("dwie pętle samofazujące; tabela jest w mm, więc nie skaluje się z częstotliwością"),
        T("wzór empiryczny"), T("zasilanie u góry, obwód pętli ok. jednej fali"),
        T("nieznana; używany tylko jako punkt startowy strojenia"),
        "Kalkulator.test_przyklad_ze_strony_rf_wireless_world"),
    ModelWzoru(
        "keen_geometria", T("Wymiary anteny Keena"), "K. M. Keen, Electronics Letters 46(8), 2010, 10.1049/el.2010.0372",
        T("równanie 1, tabela 1"), T("długości fali"), T("cztery ramiona 0,75 λ, pół obrotu, zasilanie górne, H/λ 0,25-0,55"),
        T("tożsamość geometryczna"), T("s + r = 0,75 λ nominalnie"), T("zgodność z zaokrągloną tabelą do 0,006 λ"),
        "Keen.test_srednice_z_tabeli_1"),
    ModelWzoru(
        "keen_pasmo", T("Pasmo anteny Keena"), "K. M. Keen, Electronics Letters 46(8), 2010, 10.1049/el.2010.0372",
        T("równanie 3, tabela 1"), T("procent, B = 200 (f2 - f1) / (f2 + f1)"),
        T("D/H 0,382-1,32; drut 4 mm przy 1600 MHz (0,0213 λ); SWR do 1,5 względem oporu w rezonansie"),
        T("wzór empiryczny z symulacji NEC autora"), T("para symetryzatorów; nie dotyczy zamkniętych pętli klasycznej QFH"),
        T("do 0,56 punktu procentowego od tabeli autora"), "Keen.test_wzor_pasma_wobec_tabeli"),
    ModelWzoru(
        "kraus", T("Helisa osiowa"), T("Circularly Polarized Antenna Technology, rozdz. 5, wzory J. D. Krausa"),
        T("równania 5.9-5.12, s. 163-164"), T("długości fali, stopnie, Ω, dBi"),
        T("jeden przewód na walcu, pochylenie 12-15°, C/λ 0,75-1,33, więcej niż 3 zwoje"), T("wzór empiryczny"),
        T("tryb osiowy nad reflektorem; kierunkowość, a nie zysk realizowany"),
        T("kierunkowość zwykle zawyżona: w tym programie symulacja daje ok. 2-4 dB mniej"),
        "Helisa.test_przyklad_5_1_z_ksiazki"),
    ModelWzoru(
        "archimedes", T("Spirala Archimedesa"), T("Circularly Polarized Antenna Technology, rozdz. 7"),
        T("równanie 7.1; długość łuku z całki"), T("mm, radiany"), "b > 0", T("tożsamość geometryczna"),
        T("krzywa jest osią drutu; odstęp liczony promieniowo"), T("dokładna"),
        "Spirala.test_dlugosci_ze_wzoru_i_z_calkowania"),
    ModelWzoru(
        "logarytmiczna", T("Spirala logarytmiczna"), T("geometria; Circularly Polarized Antenna Technology, rozdz. 7.3"),
        "r = r0 exp(bφ), L = sqrt(1 + b²) (r2 - r1) / b", "mm, radiany", "b > 0", T("tożsamość geometryczna"),
        T("krzywa jest osią drutu"), T("dokładna"), "Spirala.test_dlugosci_ze_wzoru_i_z_calkowania"),
    ModelWzoru(
        "promien_aktywny", T("Strefa promieniowania spirali"), T("Circularly Polarized Antenna Technology, rozdz. 7.2, s. 232"),
        "r = λ / 2π", "mm", T("tryb podstawowy spirali dwuramiennej"), T("przybliżenie"),
        T("nie wyznacza promieni końców ani pasma"), T("rząd wielkości"), "Spirala.test_promien_aktywny"),
    ModelWzoru(
        "kalibracja_petg", T("Skala 0,93 dla walca z PETG"), T("M. Jose (KerwoodDerby), opis formy QFH v1.2"),
        T("rozstrojenie w dół o ok. 7%"), T("bezwymiarowa"), T("pełny walec z PETG ze ścianką 3 mm, pasmo L"),
        T("pojedynczy pomiar autora formy"), T("wymiary wydruku = 0,93 wymiarów z symulacji"),
        T("nieznana dla innych szkieletów, materiałów i pasm"), "Kalibracja.test_domyslnie_brak_kalibracji"),
    ModelWzoru(
        "kalibracja_pomiar", T("Skala z pomiaru"), T("podobieństwo elektromagnetyczne"), T("nowa = stara × f zmierzona / f projektowana"),
        T("bezwymiarowa"), T("małe przesunięcia; ten sam szkielet, materiał i drut"), T("przybliżenie iteracyjne"),
        T("drut i plastik nie skalują się razem z anteną, więc korektę trzeba powtórzyć"), T("zależy od pomiaru"),
        "Pomiar.test_s1p_i_przesuniecie"),
    ModelWzoru(
        "bspp", T("Gwint rurowy G"), T("ISO 228-1 (zarys Whitwortha 55°)"), T("głębokość 0,640327 P"), "mm",
        T("gwint walcowy BSPP; nie dotyczy R/BSPT ani NPT"), T("norma"),
        T("wierzchołki ścięte zamiast zaokrąglonych"), T("pasowanie wydruku wymaga próbki"), "Gwinty.test_wymiary_z_norm"),
    ModelWzoru(
        "metryczny", T("Gwint metryczny"), T("ISO 68-1 i ISO 724"), "d2 = d - 0,6495 P, D1 = d - 1,0825 P, d3 = d - 1,2269 P", "mm",
        T("gwint walcowy 60°"), T("norma"), T("wierzchołki i dna płaskie"), T("pasowanie wydruku wymaga próbki"),
        "Gwinty.test_wymiary_z_norm"),
)

MODELE += (
    ModelWzoru(
        "mom_wifi", T("Metoda momentów, drut o różnej grubości"), T("R. F. Harrington, Field Computation by Moment Methods (1968); implementacja własna"),
        T("równanie potencjałów mieszanych; rurka dipola jako klatka 8 drutów"), "mm, MHz, Ω, dBi",
        T("2300-2600 MHz; drut do 0,02 λ; metal w powietrzu; reflektor biquadu nieskończony"), T("symulacja porównana z NEC2"),
        T("brak plastiku, strat, osłony i konkretnego gniazda SMA"), T("wobec NEC2 do 13% impedancji i 0,6 dB zysku"),
        "Wifi.test_zgodnosc_z_nec2"),
    ModelWzoru(
        "kolinearna", T("Pętla fazująca anteny kolinearnej"), "H. W. Andrews, The Collinear Antenna Array, Cruft Laboratory TR 178 (1953), DTIC AD0027101",
        T("zasada: odcinki półfalowe łączy odcinek, który odwraca fazę prądu"), T("długości fali"),
        T("jeden odcinek górny i jeden dolny"), T("zasada fizyczna; wymiary dobiera symulacja"),
        T("pętla zwarta na końcu, bez dielektryka"), T("rezonans czuły na pół milimetra pętli"), "Wifi.test_kolinearna_ma_prady_w_fazie"),
    ModelWzoru(
        "kanaly", T("Kanały Wi-Fi 2,4 GHz"), T("IEEE 802.11, pasmo 2,4 GHz"), T("f = 2407 + 5 n MHz, kanał 14: 2484 MHz"), "MHz",
        T("kanały 1-14, szerokość 20 MHz"), T("norma"), T("dopuszczone kanały zależą od kraju"), T("dokładna"), "Wifi.test_kanaly"),
    ModelWzoru(
        "kolnierz_sma", T("Kołnierz gniazda SMA"), T("rysunki Amphenol RF 901-9204 i Samtec SMA-J-C4"), T("bok 12,7 mm, otwory 2,6 mm co 8,64 mm"), "mm",
        T("gniazda panelowe z kołnierzem na 4 otwory"), T("karta katalogowa"), T("inne gniazda trzeba zmierzyć"), T("tolerancje producenta"),
        "Wifi.test_przeciwwagi_zaczynaja_sie_w_kolnierzu"),
    ModelWzoru(
        "zlacze_studio", T("Wspólne złącze anteny i obudowy"), T("definicja studio.zlacze-montazowe 1.0 tego programu"), T("pakiet montaz, plik definicja.py"), "mm",
        T("G 1/2, G 3/4, G 1, M20, M25, kołnierze, bagnet, obejma"), T("definicja geometryczna"),
        T("luz 0,3 mm dzielony po połowie między strony"), T("pasowanie wydruku wymaga próbki obu stron"), "Definicja.test_zapis_i_odczyt"),
)

WEDLUG_KLUCZA = {m.klucz: m for m in MODELE}


def uzyte(p, m=None):
    """Modele, na których opiera się dany projekt."""
    klucze = {"klasyczna": ["mom", "petla", "coppens"], "keen": ["mom", "keen_geometria", "keen_pasmo"],
              "helisa": ["mom", "kraus"], "spirala": ["mom", p.krzywa.rodzaj, "promien_aktywny"]}[p.topologia]
    if any(b.skala != 1 for b in p.pasma):
        klucze += ["kalibracja_petg" if any(b.skala == 0.93 for b in p.pasma) else "kalibracja_pomiar"]
    if m is not None and m.mocowanie.startswith("gwint"):
        klucze.append("bspp" if m.gwint.startswith("G ") else "metryczny")
    if m is not None and m.mocowanie == "zlacze":
        klucze.append("zlacze_studio")
    return [WEDLUG_KLUCZA[k] for k in klucze]


def uzyte_wifi(a, m=None):
    klucze = ["mom_wifi", "kanaly"] + ["kolinearna"] * (a.topologia == "kolinearna") + ["kolnierz_sma"] * (a.topologia in ("monopol", "kolinearna"))
    if a.skala != 1:
        klucze.append("kalibracja_pomiar")
    if m is not None and m.mocowanie == "zlacze":
        klucze.append("zlacze_studio")
    return [WEDLUG_KLUCZA[k] for k in klucze]
