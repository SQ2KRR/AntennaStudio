"""Podpowiedzi po najechaniu kursorem: opisy wspólnych kontrolek i jeden przełącznik dla wszystkich paneli."""

from .widzety import Lista, QtCore, QtWidgets


def preferencje():
    # Panel bazowy korzysta z tego modułu, więc import nie może stać na górze.
    from .panel_bazowy import preferencje as pobierz
    return pobierz()


OPISY={
 'Cel: SWR najwyżej':'Dopuszczalny współczynnik fali stojącej względem zadanej impedancji. Im bliżej 1, tym mniejsze odbicie.',
 'Cel: AR najwyżej':'Stosunek osi elipsy polaryzacji w dB. Zero oznacza idealną polaryzację kołową.',
 'Cel: zysk realizowany co najmniej':'Wymagany zysk w wybranej polaryzacji z uwzględnieniem niedopasowania wejścia.',
 'Impedancja odniesienia dla SWR':'Ustaw impedancję toru, względem której oceniasz odbicia. Zmiana liczby nie tworzy fizycznego dopasowania.',
 'Piętra wsporników':'Liczba poziomów podparcia drutu na rurze. Zwiększenie skraca wolne odcinki między podporami.',
 'Podział na segmenty':'Liczba odcinków ułatwiających wydruk długiego szkieletu na mniejszym stole.',
 'Luz drutu w rowku i otworach':'Dobierz do zmierzonej średnicy wraz z izolacją i tolerancji wydruku. Wykonaj próbkę.',
 'Luz między częściami (na promieniu)':'Wartość jednostronna. Różnica średnic jest dwa razy większa.',
 'Średnica kabla':'Wymiar zewnętrzny wraz z płaszczem. Uwzględnij lokalne zgrubienia przy złączu.',
 'Pochylenie zwoju':'Kąt przewodnika względem płaszczyzny prostopadłej do osi helisy. Wpływa na skok.',
 'Obwód zwoju':'Obwód w wielokrotnościach długości fali. Średnica wynosi obwód podzielony przez π.',
 'Wysokość nad reflektorem':'Odstęp w długościach fali. Zmienia fazę fali odbitej i impedancję wejścia.',
 'Przerwa w środku, bez wymagań':'Pomiń zakres między oknami przy ocenie wyników. Nie oznacza tłumienia w tym zakresie.',
 'Początek przerwy':'Górna granica dolnego okna roboczego w MHz.',
 'Koniec przerwy':'Dolna granica górnego okna roboczego w MHz.',
 'Częstotliwość środkowa':'Średnia arytmetyczna obu częstotliwości granicznych.',
 'Szerokość pasma':'Różnica górnej i dolnej granicy. Szerokość względna to ta różnica podzielona przez środek pasma.',
 'Dolna częstotliwość':'Najniższa częstotliwość oceniana przy strojeniu anteny.',
 'Górna częstotliwość':'Najwyższa częstotliwość oceniana przy strojeniu anteny.',
 'Rezonans z pomiaru VNA (projektowany: środek)':'Wprowadź zmierzony rezonans prototypu. Korekta zmienia skalę kolejnego wydruku.'}

# Przyciski i pola wyboru według napisu. Sekcje mają własny opis, bo ich napis zaczyna się strzałką.
PRZYCISKI = {
    'Projekt': 'Ustawienia anteny i jej mocowania.',
    'Wyniki': 'Wykresy i liczby z symulacji. Dostępne po zbudowaniu anteny.',
    'Rysunki': 'Złożenie z wykazem części, miejsce złącza, druty do ucięcia i schemat połączeń.',
    'Wymiary…': 'Wymiary każdej części do druku i pole twojej drukarki.',
    'Zbuduj antenę': 'Dobiera wymiary, tworzy model i odświeża wyniki oraz rysunki.',
    'Utwórz model': 'Tworzy albo przebudowuje model z bieżących ustawień.',
    'Utwórz': 'Tworzy albo przebudowuje część z bieżących ustawień.',
    'Zbuduj stację': 'Tworzy rurę, sanki, głowice i ustawia anteny na końcach.',
    'Wykonaj gniazdo': 'Wycina gniazdo jako nowy obiekt. Oryginalna obudowa zostaje bez zmian.',
    'Przerwij': 'Kończy obliczenia. Projekt zostaje taki, jaki był.',
    'Wewnętrzna': 'Wyniki anteny na wyższe pasmo.',
    'Zewnętrzna': 'Wyniki anteny na niższe pasmo.',
    'Zapisz serię długości -10…+10%…': 'Tabela wyników dla drutów krótszych i dłuższych. Pomaga zaplanować próbę, nie jest jej wynikiem.',
    'L1 + L5, jedna QFH': 'Jedna antena z dwoma oknami i jednym kablem.',
    'L1 + L5, podwójna QFH': 'Dwie anteny jedna w drugiej, każda z własnym kablem i gniazdem. Do zestawów RTK.',
    'L1 + L2, podwójna QFH': 'Dwie anteny jedna w drugiej dla odbiorników L1 i L2.',
    'GNSS L1, QFH': 'GPS L1, Galileo E1 i GLONASS G1 w jednej antenie.',
    'L1, helisa kierunkowa': 'Skupia wiązkę w jednym kierunku. Nie nadaje się do odbioru z całego nieba.',
    'Dolne GNSS, QFH': 'L5, L2 i E6 w jednej szerokiej antenie.',
    'Jedna antena': 'Jedna para pętli na jeden zakres.',
    'Dwie, jedna w drugiej': 'Mniejsza antena na wyższe pasmo stoi wewnątrz większej.',
    'Dolna i górna': 'Wpisujesz granice pasma.',
    'Środek i szerokość': 'Wpisujesz środek pasma i jego szerokość.',
    'Popraw skalę według rezonansu': 'Przelicza skalę wydruku ze zmierzonego rezonansu. Klikaj raz na jeden pomiar.',
    'Popraw skalę z pliku S1P (NanoVNA)…': 'Porównuje zmierzoną krzywą SWR z policzoną i proponuje skalę.',
    'Dobierz D/H do pasma': 'Program sam szuka stosunku średnicy do wysokości. Wyłącz, żeby ustawić go ręcznie.',
    'Dobierz wymiary do pasma': 'Program sam szuka obwodu i pochylenia zwoju. Wyłącz, żeby ustawić je ręcznie.',
    'Dobierz skręt do pasma': 'Program sam szuka skrętu spirali. Zwykle wychodzi blisko pół obrotu.',
    'Reflektor pod spiralą': 'Blacha pod anteną kieruje całą moc w jedną stronę.',
    '1,5 mm²': 'Drut instalacyjny o średnicy 1,38 mm.',
    '2,5 mm²': 'Drut instalacyjny o średnicy 1,78 mm.',
    '4 mm²': 'Drut instalacyjny o średnicy 2,26 mm.',
    '6 mm²': 'Drut instalacyjny o średnicy 2,76 mm.',
    'RHCP': 'Polaryzacja prawoskrętna. Tak nadają GPS, Galileo, GLONASS i satelity pogodowe.',
    'LHCP': 'Polaryzacja lewoskrętna. Obie strony łącza muszą mieć tę samą.',
    'Wymiary z kalkulatora, bez strojenia symulacją': 'Wymiary prosto ze wzoru J. Coppensa. Symulacja tylko je sprawdzi.',
    'Rowek między żebrami': 'Drut leży na ściance między dwoma żebrami. Ścianka może być cienka.',
    'Rowek wcięty w ściankę': 'Drut chowa się w ściance. Potrzebna grubsza ścianka.',
    'Rurka na kabel w osi': 'Prowadzi kabel prosto przez środek, gdzie najmniej przeszkadza antenie.',
    'Szablony do gięcia drutu': 'Osobne części, na których zegniesz pętle na wymiar.',
    'Boczny wylot kabla': 'Kabel wychodzi z boku płyty, więc można ją przykręcić do ściany.',
    'Wczytaj definicję JSON…': 'Wczytuje złącze zapisane tu albo w dodatku do obudów.',
    'Zapisz definicję JSON i STEP…': 'Zapisuje złącze, żeby obudowa dostała pasujące gniazdo.',
    'Osłona pogodowa': 'Klosz zdejmowany od góry. Plastik przesuwa rezonans, więc zmierz SWR z osłoną.',
    'Rowek na sznur uszczelniający 2 mm': 'Rowek w talerzu pod osłoną na sznur lub O-ring 2 mm.',
    'Otwory odpływowe': 'Dwa otwory w talerzu, którymi wypływa skroplona woda.',
    'Otwory wentylacyjne u dołu osłony': 'Osiem otworów 2 mm. Ograniczają skraplanie, nie zastępują odpływu.',
    'Komora na wzmacniacz LNA': 'Puszka pod anteną ze słupkami na płytkę wzmacniacza.',
    'Zacisk odciążający kabel': 'Osobna część, która trzyma kabel, żeby nie ciągnął za lut.',
    'Anteny Wi-Fi 2,4 GHz…': 'Otwiera edytor monopolu, dipola tulejowego i anteny kolinearnej.',
    'Uchwyty SMA i kanały na przewód…': 'Otwiera edytor osobnych mocowań złącza i prowadzenia kabla.',
    'Połącz antenę z obudową…': 'Otwiera panel, który wycina gniazdo anteny w ścianie obudowy.',
    'Pokazuj podpowiedzi': 'Okienka ze wskazówką przy pierwszym otwarciu panelu.',
    'Przywróć ukryte podpowiedzi': 'Włącza z powrotem okienka oznaczone „Nie pokazuj ponownie”.',
    'Dobierz długości symulacją': 'Program skraca albo wydłuża druty, aż SWR będzie najmniejszy w całym paśmie.',
    'Uchwyt SMA': 'Osobna część trzymająca gniazdo.',
    'Kanał na przewód': 'Korytko z pokrywą, które prowadzi kabel po zadanej trasie.',
    'SMA': 'Gniazdo z otworem w środku, spotykane w sprzęcie GNSS i pomiarowym.',
    'RP-SMA': 'Odwrócony styk, spotykany w routerach Wi-Fi. Skręci się z SMA, ale nie połączy żyły.',
    'Zawleczka blokująca złącze': 'Wsuwany klin, który nie pozwala złączu się obrócić.',
    'Żebra wspornika': 'Wzmacniają uchwyt przy dokręcaniu wtyku.',
    'Siodełko na opaskę zaciskową': 'Miejsce na opaskę, która odciąża kabel.',
    'Uszy na wkręty do obudowy': 'Boczne uszy do przykręcenia uchwytu.',
    'Próbka pasowania': 'Mały wydruk do sprawdzenia luzu przed drukiem całości.',
    'Dodaj zaznaczone punkty modelu': 'Zaznacz w 3D wierzchołki, przez które ma iść kabel.',
    'Miejsca na opaski przy końcach': 'Szczeliny na opaski zaciskowe na obu końcach kanału.',
    'Uszy na wkręty 2 mm': 'Mocowanie kanału do ściany.',
    'Ustaw na zaznaczonej ścianie': 'Zaznacz płaską ścianę w 3D, a część stanie na jej środku.',
    'Sprawdź kolizje z zaznaczonymi bryłami': 'Podaje objętość wspólną z zaznaczonymi częściami.',
    'Połącz w jedną bryłę z zaznaczoną': 'Tworzy nową bryłę z obu części. Oryginały zostają.',
    'Odśwież listę anten z dokumentu': 'Szuka w dokumencie anten zbudowanych po otwarciu tego panelu.',
    'Siodło na maszt albo ramię, dwie opaski ślimakowe': 'Wyprofilowana podkładka między rurą a masztem.',
    'Próbka gwintu dławika i wkręta M3': 'Mały wydruk do sprawdzenia, czy dławik i wkręty pasują.',
    'STEP całej stacji…': 'Złożenie ze wszystkimi częściami, do dalszej pracy w CAD.',
    'Weź złącze z zaznaczonej anteny': 'Przepisuje definicję złącza z anteny zaznaczonej w drzewie.',
    'Weź zaznaczoną ścianę obudowy': 'Zaznacz w 3D płaską ścianę, w której ma być gniazdo.',
    'Złóż stację z zaznaczoną anteną': 'Ustawia antenę w gnieździe i sprawdza kolizje.',
    'Zapisz obudowę z gniazdem (STEP i STL)…': 'Pliki obudowy po wycięciu gniazda.',
    'Utwórz i zapisz przejściówkę…': 'Część, która łączy dwa różne złącza.'}

# Listy według nazwy kontrolki w panelu; ta sama nazwa wszędzie znaczy to samo.
LISTY = {
    'lista': 'Gotowe zakresy częstotliwości. Własny zakres wpiszesz niżej.',
    'kalibracja': 'O ile wydruk ma być mniejszy od symulacji. Bez pomiaru zostaw 1.',
    'topologia': 'Rodzaj anteny. Zmiana ustawia typowe wartości dla nowej konstrukcji.',
    'ramiona': 'Kilka ramion wymaga układu fazującego, którego program nie projektuje.',
    'rodzaj_spirali': 'Kształt ramienia: stały odstęp albo stały kąt.',
    'szkielet': 'Na czym leży drut. Im mniej plastiku przy drucie, tym mniejsze przesunięcie rezonansu.',
    'rodzaj': 'Sposób połączenia anteny z obudową.',
    'rozmiar': 'Rozmiar gwintu rurowego albo metrycznego.',
    'montaz': 'Nakrętka od środka albo gwint w samej ściance.',
    'uszczelka': 'Czym uszczelnić styk anteny z obudową.',
    'wkret': 'Wkręt sam nacina plastik. Program dobiera otwór pilotowy i przelotowy.',
    'mocowanie': 'Na czym stoi antena: rura, płyta, gwint albo złącze do obudowy.',
    'gwint': 'Rozmiar gwintu podstawy.',
    'rura_masztu': 'Średnica rury, na której stanie antena.',
    'sruba': 'Śruby zacisku albo płyty.',
    'oslona_ksztalt': 'Ostrołuk i stożek drukują się bez podpór.',
    'oslona_mocowanie': 'Jak osłona trzyma się talerza.',
    'gorna': 'Co stanie na górnym końcu rury.',
    'dolna': 'Co zawiśnie na dolnym końcu rury.',
    'dlawik': 'Dławik kablowy, którym wyjdzie zasilanie.',
    'docelowe': 'Rodzaj złącza po drugiej stronie przejściówki.',
    'docelowy_gwint': 'Rozmiar gwintu po drugiej stronie przejściówki.',
    'zlacze': 'Gniazdo, dla którego powstanie uchwyt. Wymiary sprawdź suwmiarką.',
    'konstrukcja': 'Jak złącze trafia do uchwytu: od góry, z boku albo przez otwór.',
    'tyl': 'Co podtrzymuje tył złącza.',
    'przekroj': 'Kanał otwarty albo z pokrywą.',
    'pasmo': 'Całe pasmo albo jeden kanał Wi-Fi.',
    'drut_listy': 'Przekrój drutu instalacyjnego. Do symulacji trafia jego średnica.'}


class Filtr(QtCore.QObject):
    """Zatrzymuje dymki, gdy użytkownik je wyłączył."""

    def eventFilter(self, pole, zdarzenie):
        return zdarzenie.type() == QtCore.QEvent.ToolTip and not preferencje().GetBool("Dymki", True)


def dodaj_pomoc(panel):
    """Przełącznik na górze panelu i filtr dymków na wszystkich jego kontrolkach."""
    panel.filtr = Filtr(panel)
    panel.dymki = QtWidgets.QCheckBox("Podpowiedzi techniczne")
    panel.dymki.setToolTip("Dymki z wyjaśnieniem po najechaniu kursorem na ustawienie.")
    panel.dymki.setChecked(preferencje().GetBool("Dymki", True))
    panel.dymki.toggled.connect(_zmien_wszedzie)
    uklad = panel.widget().layout()
    if hasattr(uklad, "insertWidget"):
        uklad.insertWidget(0, panel.dymki)
    else:
        uklad.addWidget(panel.dymki)
    if hasattr(panel, "formularz"):
        # Formularz powstaje od nowa przy każdej zmianie anteny, więc sam zakłada filtr nowym kontrolkom.
        panel.formularz.filtr = panel.filtr
    for kontrolka in (panel, *panel.findChildren(QtWidgets.QWidget)):
        _opisz(kontrolka)
        kontrolka.installEventFilter(panel.filtr)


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
