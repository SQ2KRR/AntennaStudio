"""Podpowiedzi po najechaniu kursorem: opisy wspólnych kontrolek i jeden przełącznik dla wszystkich paneli."""
from qfh_studio.jezyk import T, przycisk_jezyka

from .widzety import Lista, QtCore, QtWidgets


def preferencje():
    # Panel bazowy korzysta z tego modułu, więc import nie może stać na górze.
    from .panel_bazowy import preferencje as pobierz
    return pobierz()


OPISY={
 'Cel: SWR najwyżej':T('Dopuszczalny współczynnik fali stojącej względem zadanej impedancji. Im bliżej 1, tym mniejsze odbicie.'),
 'Cel: AR najwyżej':T('Stosunek osi elipsy polaryzacji w dB. Zero oznacza idealną polaryzację kołową.'),
 'Cel: zysk realizowany co najmniej':T('Wymagany zysk w wybranej polaryzacji z uwzględnieniem niedopasowania wejścia.'),
 'Impedancja odniesienia dla SWR':T('Ustaw impedancję toru, względem której oceniasz odbicia. Zmiana liczby nie tworzy fizycznego dopasowania.'),
 'Piętra wsporników':T('Liczba poziomów podparcia drutu na rurze. Zwiększenie skraca wolne odcinki między podporami.'),
 'Podział na segmenty':T('Liczba odcinków ułatwiających wydruk długiego szkieletu na mniejszym stole.'),
 'Luz drutu w rowku i otworach':T('Dobierz do zmierzonej średnicy wraz z izolacją i tolerancji wydruku. Wykonaj próbkę.'),
 'Luz między częściami (na promieniu)':T('Wartość jednostronna. Różnica średnic jest dwa razy większa.'),
 'Średnica kabla':T('Wymiar zewnętrzny wraz z płaszczem. Uwzględnij lokalne zgrubienia przy złączu.'),
 'Pochylenie zwoju':T('Kąt przewodnika względem płaszczyzny prostopadłej do osi helisy. Wpływa na skok.'),
 'Obwód zwoju':T('Obwód w wielokrotnościach długości fali. Średnica wynosi obwód podzielony przez π.'),
 'Wysokość nad reflektorem':T('Odstęp w długościach fali. Zmienia fazę fali odbitej i impedancję wejścia.'),
 'Przerwa w środku, bez wymagań':T('Pomiń zakres między oknami przy ocenie wyników. Nie oznacza tłumienia w tym zakresie.'),
 'Początek przerwy':T('Górna granica dolnego okna roboczego w MHz.'),
 'Koniec przerwy':T('Dolna granica górnego okna roboczego w MHz.'),
 'Częstotliwość środkowa':T('Średnia arytmetyczna obu częstotliwości granicznych.'),
 'Szerokość pasma':T('Różnica górnej i dolnej granicy. Szerokość względna to ta różnica podzielona przez środek pasma.'),
 'Dolna częstotliwość':T('Najniższa częstotliwość oceniana przy strojeniu anteny.'),
 'Górna częstotliwość':T('Najwyższa częstotliwość oceniana przy strojeniu anteny.'),
 'Rezonans z pomiaru VNA (projektowany: środek)':T('Wprowadź zmierzony rezonans prototypu. Korekta zmienia skalę kolejnego wydruku.')}

# Przyciski i pola wyboru według napisu. Sekcje mają własny opis, bo ich napis zaczyna się strzałką.
PRZYCISKI = {
    'Projekt': T('Ustawienia anteny i jej mocowania.'),
    'Wyniki': T('Wykresy i liczby z symulacji. Dostępne po zbudowaniu anteny.'),
    'Rysunki': T('Złożenie z wykazem części, miejsce złącza, druty do ucięcia i schemat połączeń.'),
    'Wymiary…': T('Wymiary każdej części do druku i pole twojej drukarki.'),
    'Zbuduj antenę': T('Dobiera wymiary, tworzy model i odświeża wyniki oraz rysunki.'),
    'Utwórz model': T('Tworzy albo przebudowuje model z bieżących ustawień.'),
    'Utwórz': T('Tworzy albo przebudowuje część z bieżących ustawień.'),
    'Zbuduj stację': T('Tworzy rurę, sanki, głowice i ustawia anteny na końcach.'),
    'Wykonaj gniazdo': T('Wycina gniazdo jako nowy obiekt. Oryginalna obudowa zostaje bez zmian.'),
    'Przerwij': T('Kończy obliczenia. Projekt zostaje taki, jaki był.'),
    'Wewnętrzna': T('Wyniki anteny na wyższe pasmo.'),
    'Zewnętrzna': T('Wyniki anteny na niższe pasmo.'),
    'Zapisz serię długości -10…+10%…': T('Tabela wyników dla drutów krótszych i dłuższych. Pomaga zaplanować próbę, nie jest jej wynikiem.'),
    'L1 + L5, jedna QFH': T('Jedna antena z dwoma oknami i jednym kablem.'),
    'L1 + L5, podwójna QFH': T('Dwie anteny jedna w drugiej, każda z własnym kablem i gniazdem. Do zestawów RTK.'),
    'L1 + L2, podwójna QFH': T('Dwie anteny jedna w drugiej dla odbiorników L1 i L2.'),
    'GNSS L1, QFH': T('GPS L1, Galileo E1 i GLONASS G1 w jednej antenie.'),
    'L1, helisa kierunkowa': T('Skupia wiązkę w jednym kierunku. Nie nadaje się do odbioru z całego nieba.'),
    'Dolne GNSS, QFH': T('L5, L2 i E6 w jednej szerokiej antenie.'),
    'Jedna antena': T('Jedna para pętli na jeden zakres.'),
    'Dwie, jedna w drugiej': T('Mniejsza antena na wyższe pasmo stoi wewnątrz większej.'),
    'Dolna i górna': T('Wpisujesz granice pasma.'),
    'Środek i szerokość': T('Wpisujesz środek pasma i jego szerokość.'),
    'Popraw skalę według rezonansu': T('Przelicza skalę wydruku ze zmierzonego rezonansu. Klikaj raz na jeden pomiar.'),
    'Popraw skalę z pliku S1P (NanoVNA)…': T('Porównuje zmierzoną krzywą SWR z policzoną i proponuje skalę.'),
    'Dobierz D/H do pasma': T('Program sam szuka stosunku średnicy do wysokości. Wyłącz, żeby ustawić go ręcznie.'),
    'Dobierz wymiary do pasma': T('Program sam szuka obwodu i pochylenia zwoju. Wyłącz, żeby ustawić je ręcznie.'),
    'Dobierz skręt do pasma': T('Program sam szuka skrętu spirali. Zwykle wychodzi blisko pół obrotu.'),
    'Reflektor pod spiralą': T('Blacha pod anteną kieruje całą moc w jedną stronę.'),
    '1,5 mm²': T('Drut instalacyjny o średnicy 1,38 mm.'),
    '2,5 mm²': T('Drut instalacyjny o średnicy 1,78 mm.'),
    '4 mm²': T('Drut instalacyjny o średnicy 2,26 mm.'),
    '6 mm²': T('Drut instalacyjny o średnicy 2,76 mm.'),
    'RHCP': T('Polaryzacja prawoskrętna. Tak nadają GPS, Galileo, GLONASS i satelity pogodowe.'),
    'LHCP': T('Polaryzacja lewoskrętna. Obie strony łącza muszą mieć tę samą.'),
    'Wymiary z kalkulatora, bez strojenia symulacją': T('Wymiary prosto ze wzoru J. Coppensa. Symulacja tylko je sprawdzi.'),
    'Rowek między żebrami': T('Drut leży na ściance między dwoma żebrami. Ścianka może być cienka.'),
    'Rowek wcięty w ściankę': T('Drut chowa się w ściance. Potrzebna grubsza ścianka.'),
    'Rurka na kabel w osi': T('Prowadzi kabel prosto przez środek, gdzie najmniej przeszkadza antenie.'),
    'Szablony do gięcia drutu': T('Osobne części, na których zegniesz pętle na wymiar.'),
    'Boczny wylot kabla': T('Kabel wychodzi z boku płyty, więc można ją przykręcić do ściany.'),
    'Wczytaj definicję JSON…': T('Wczytuje złącze zapisane tu albo w dodatku do obudów.'),
    'Zapisz definicję JSON i STEP…': T('Zapisuje złącze, żeby obudowa dostała pasujące gniazdo.'),
    'Osłona pogodowa': T('Klosz zdejmowany od góry. Plastik przesuwa rezonans, więc zmierz SWR z osłoną.'),
    'Rowek na sznur uszczelniający 2 mm': T('Rowek w talerzu pod osłoną na sznur lub O-ring 2 mm.'),
    'Otwory odpływowe': T('Dwa otwory w talerzu, którymi wypływa skroplona woda.'),
    'Otwory wentylacyjne u dołu osłony': T('Osiem otworów 2 mm. Ograniczają skraplanie, nie zastępują odpływu.'),
    'Komora na wzmacniacz LNA': T('Puszka pod anteną ze słupkami na płytkę wzmacniacza.'),
    'Zacisk odciążający kabel': T('Osobna część, która trzyma kabel, żeby nie ciągnął za lut.'),
    'Anteny Wi-Fi 2,4 GHz…': T('Otwiera edytor monopolu, dipola tulejowego i anteny kolinearnej.'),
    'Uchwyty SMA i kanały na przewód…': T('Otwiera edytor osobnych mocowań złącza i prowadzenia kabla.'),
    'Połącz antenę z obudową…': T('Otwiera panel, który wycina gniazdo anteny w ścianie obudowy.'),
    'Pokazuj podpowiedzi': T('Okienka ze wskazówką przy pierwszym otwarciu panelu.'),
    'Przywróć ukryte podpowiedzi': T('Włącza z powrotem okienka oznaczone „Nie pokazuj ponownie”.'),
    'Dobierz długości symulacją': T('Program skraca albo wydłuża druty, aż SWR będzie najmniejszy w całym paśmie.'),
    'Uchwyt SMA': T('Osobna część trzymająca gniazdo.'),
    'Kanał na przewód': T('Korytko z pokrywą, które prowadzi kabel po zadanej trasie.'),
    'SMA': T('Gniazdo z otworem w środku, spotykane w sprzęcie GNSS i pomiarowym.'),
    'RP-SMA': T('Odwrócony styk, spotykany w routerach Wi-Fi. Skręci się z SMA, ale nie połączy żyły.'),
    'Zawleczka blokująca złącze': T('Wsuwany klin, który nie pozwala złączu się obrócić.'),
    'Żebra wspornika': T('Wzmacniają uchwyt przy dokręcaniu wtyku.'),
    'Siodełko na opaskę zaciskową': T('Miejsce na opaskę, która odciąża kabel.'),
    'Uszy na wkręty do obudowy': T('Boczne uszy do przykręcenia uchwytu.'),
    'Próbka pasowania': T('Mały wydruk do sprawdzenia luzu przed drukiem całości.'),
    'Dodaj zaznaczone punkty modelu': T('Zaznacz w 3D wierzchołki, przez które ma iść kabel.'),
    'Miejsca na opaski przy końcach': T('Szczeliny na opaski zaciskowe na obu końcach kanału.'),
    'Uszy na wkręty 2 mm': T('Mocowanie kanału do ściany.'),
    'Ustaw na zaznaczonej ścianie': T('Zaznacz płaską ścianę w 3D, a część stanie na jej środku.'),
    'Sprawdź kolizje z zaznaczonymi bryłami': T('Podaje objętość wspólną z zaznaczonymi częściami.'),
    'Połącz w jedną bryłę z zaznaczoną': T('Tworzy nową bryłę z obu części. Oryginały zostają.'),
    'Odśwież listę anten z dokumentu': T('Szuka w dokumencie anten zbudowanych po otwarciu tego panelu.'),
    'Siodło na maszt albo ramię, dwie opaski ślimakowe': T('Wyprofilowana podkładka między rurą a masztem.'),
    'Próbka gwintu dławika i wkręta M3': T('Mały wydruk do sprawdzenia, czy dławik i wkręty pasują.'),
    'STEP całej stacji…': T('Złożenie ze wszystkimi częściami, do dalszej pracy w CAD.'),
    'Weź złącze z zaznaczonej anteny': T('Przepisuje definicję złącza z anteny zaznaczonej w drzewie.'),
    'Weź zaznaczoną ścianę obudowy': T('Zaznacz w 3D płaską ścianę, w której ma być gniazdo.'),
    'Złóż stację z zaznaczoną anteną': T('Ustawia antenę w gnieździe i sprawdza kolizje.'),
    'Zapisz obudowę z gniazdem (STEP i STL)…': T('Pliki obudowy po wycięciu gniazda.'),
    'Utwórz i zapisz przejściówkę…': T('Część, która łączy dwa różne złącza.')}

# Listy według nazwy kontrolki w panelu; ta sama nazwa wszędzie znaczy to samo.
LISTY = {
    'lista': T('Gotowe zakresy częstotliwości. Własny zakres wpiszesz niżej.'),
    'kalibracja': T('O ile wydruk ma być mniejszy od symulacji. Bez pomiaru zostaw 1.'),
    'topologia': T('Rodzaj anteny. Zmiana ustawia typowe wartości dla nowej konstrukcji.'),
    'ramiona': T('Kilka ramion wymaga układu fazującego, którego program nie projektuje.'),
    'rodzaj_spirali': T('Kształt ramienia: stały odstęp albo stały kąt.'),
    'szkielet': T('Na czym leży drut. Im mniej plastiku przy drucie, tym mniejsze przesunięcie rezonansu.'),
    'rodzaj': T('Sposób połączenia anteny z obudową.'),
    'rozmiar': T('Rozmiar gwintu rurowego albo metrycznego.'),
    'montaz': T('Nakrętka od środka albo gwint w samej ściance.'),
    'uszczelka': T('Czym uszczelnić styk anteny z obudową.'),
    'wkret': T('Wkręt sam nacina plastik. Program dobiera otwór pilotowy i przelotowy.'),
    'mocowanie': T('Na czym stoi antena: rura, płyta, gwint albo złącze do obudowy.'),
    'gwint': T('Rozmiar gwintu podstawy.'),
    'rura_masztu': T('Średnica rury, na której stanie antena.'),
    'sruba': T('Śruby zacisku albo płyty.'),
    'oslona_ksztalt': T('Ostrołuk i stożek drukują się bez podpór.'),
    'oslona_mocowanie': T('Jak osłona trzyma się talerza.'),
    'gorna': T('Co stanie na górnym końcu rury.'),
    'dolna': T('Co zawiśnie na dolnym końcu rury.'),
    'dlawik': T('Dławik kablowy, którym wyjdzie zasilanie.'),
    'docelowe': T('Rodzaj złącza po drugiej stronie przejściówki.'),
    'docelowy_gwint': T('Rozmiar gwintu po drugiej stronie przejściówki.'),
    'zlacze': T('Gniazdo, dla którego powstanie uchwyt. Wymiary sprawdź suwmiarką.'),
    'konstrukcja': T('Jak złącze trafia do uchwytu: od góry, z boku albo przez otwór.'),
    'tyl': T('Co podtrzymuje tył złącza.'),
    'przekroj': T('Kanał otwarty albo z pokrywą.'),
    'pasmo': T('Całe pasmo albo jeden kanał Wi-Fi.'),
    'drut_listy': T('Przekrój drutu instalacyjnego. Do symulacji trafia jego średnica.')}


class Filtr(QtCore.QObject):
    """Zatrzymuje dymki, gdy użytkownik je wyłączył."""

    def eventFilter(self, pole, zdarzenie):
        return zdarzenie.type() == QtCore.QEvent.ToolTip and not preferencje().GetBool("Dymki", True)


def dodaj_pomoc(panel):
    """Wiersz na górze panelu (dymki i język) oraz filtr dymków na wszystkich jego kontrolkach."""
    panel.filtr = Filtr(panel)
    panel.dymki = QtWidgets.QCheckBox(T("Podpowiedzi techniczne"))
    panel.dymki.setToolTip(T("Dymki z wyjaśnieniem po najechaniu kursorem na ustawienie."))
    panel.dymki.setChecked(preferencje().GetBool("Dymki", True))
    panel.dymki.toggled.connect(_zmien_wszedzie)
    gora = QtWidgets.QHBoxLayout()
    gora.addWidget(panel.dymki, 1)
    gora.addWidget(przycisk_jezyka(panel))
    uklad = panel.widget().layout()
    if hasattr(uklad, "insertLayout"):
        uklad.insertLayout(0, gora)
    else:
        uklad.addLayout(gora)
    if hasattr(panel, "formularz"):
        # Formularz powstaje od nowa przy każdej zmianie anteny, więc sam zakłada filtr nowym kontrolkom.
        panel.formularz.filtr = panel.filtr
    for kontrolka in (panel, *panel.findChildren(QtWidgets.QWidget)):
        _opisz(kontrolka)
        kontrolka.installEventFilter(panel.filtr)


# Klucze to napisy z ekranu, więc idą w tym samym języku co kontrolki.
OPISY = {T(napis): opis for napis, opis in OPISY.items()}
PRZYCISKI = {T(napis): opis for napis, opis in PRZYCISKI.items()}


def _opisz(kontrolka):
    """Uzupełnia brakujące dymki. Opis nadany przy tworzeniu kontrolki ma pierwszeństwo."""
    for nazwa, lista in vars(kontrolka).items() if hasattr(kontrolka, "__dict__") else ():
        if isinstance(lista, Lista) and not lista.toolTip():
            lista.setToolTip(LISTY.get(nazwa, ""))
    if isinstance(kontrolka, QtWidgets.QAbstractButton) and not kontrolka.toolTip():
        kontrolka.setToolTip(OPISY.get(kontrolka.text()) or PRZYCISKI.get(kontrolka.text(), ""))


def _zmien_wszedzie(tak):
    from .panel_bazowy import _panele
    preferencje().SetBool("Dymki", tak)
    for panel in _panele.values():
        if hasattr(panel, "dymki"):
            panel.dymki.setChecked(tak)
