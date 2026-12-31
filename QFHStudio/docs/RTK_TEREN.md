# TRAWIATOR RTK • QFH 11.0

## Zacznij od Proba_M20

Wydrukuj trzy części próbne z tego samego materiału, w tym samym ustawieniu osi i przy tych samych parametrach co właściwe elementy. Włóż trzpień od góry w talerz, nakręć od dołu nakrętkę. Sprawdź najpierw bez pierścienia, następnie z O-ringiem 22 × 2 mm. Wkręcaj palcami. Jeżeli gwint zacina się, sprawdź pierwszą warstwę i nadlewki. W panelu generatora dostępna jest korekta luzu promieniowego. Po zmianie luzu przebuduj obie części gwintu. Nie skaluj jednej części w programie do druku.

## Wybór anteny

| Folder | Ø zewnętrzna z drutem | Duża ramka | Mała ramka |
|---|---:|---:|---:|
| Teren_95 | 47,5892 | 68,4 | 49,4 |
| Teren_100 | 50 | 72 | 52 |
| Teren_105 | 52,4108 | 75,6 | 54,6 |

Wymiary w mm. Wysokości w osiach drutu. Miedź 2,5 mm², przyjęta średnica 1,784 mm, skręt 0,5 obrotu. Teren_100 odtwarza trzy podane wymiary, nie wszystkie szczegóły czarnej anteny. Jeżeli 72 i 52 mm to wysokości mierzone po zewnętrznych powierzchniach, włącz pomiar zewnętrzny i dopiero potem wpisz 72 oraz 52. Zmiana samego przełącznika przelicza wskazania i zachowuje geometrię.

W każdym folderze są pliki FreeCAD, JSON i STL oraz cztery rysunki SVG. Otwórz stopka.svg i schemat.svg. Użyj rozwiniecie.svg do przygotowania drutów. Rysunki są poglądowe, posługuj się opisanymi wymiarami. Przed drukiem sprawdź podpory pod kołnierzem i w przewieszeniach komory. Nie drukuj plików z różnych folderów jako jednego kompletu bez kontroli wymiarów.

## Kolejność montażu

1. Wydrukuj sztywne części walec (szkielet), podstawa (talerz), docisk (nakrętka), komora i oslona. Dwa pliki uszczelka_* są przeznaczone do TPU. Osobno przygotuj O-ring 22 × 2 mm. Jego rowek ma szerokość 2,6 i głębokość 1,6 mm.
2. Przymierz gniazdo SMA do komory i sprawdź jego długość, grubość ścianki i miejsce na nakrętkę. Przeprowadź kabel przez szkielet. Zamontuj druty zgodnie ze schematem. Pozostaw wolny koniec kabla od strony komory.
3. Umieść O-ring w talerzu. Przełóż kabel i trzpień M20×1,5 przez otwór. Od spodu nasuń docisk na kabel i dokręć na trzpieniu, trzymając szkielet za kołnierz. Trzpień ma 20 mm, nakrętka 7,5 mm. Podłączenie przewodu do SMA wykonaj po dokręceniu. Sprawdź promień gięcia kabla.
4. Włóż pierścień TPU do górnego rowka komory, dopasuj talerz. Przewidziano cztery otwory pod M3. Talerz ma 11 mm grubości, piloty w komorze 12 mm. Przymierz wkręty do tworzywa o średnicy 3 mm i długości pod łbem 20 mm. Sprawdź położenie śrub przed dokręceniem.
5. Umieść drugą uszczelkę TPU w rowku na obwodzie talerza. Nasuń kopułę i wyrównaj trzy otwory. Przy ściance 3,2 mm i pilocie ok. 7 mm zacznij od wkrętów do tworzywa 3 × 8 mm. Sprawdź zakleszczenie i docisk. Mocowanie do statywu ma oddzielny gwint wewnętrzny G 1/2. Spód komory jest zamknięty. Przewód wychodzi z boku przez SMA.

## Weryfikacja

Modele mają poglądowy przewód i gniazdo. Uszczelki TPU pokazano przed ściśnięciem. Wymagają próby na materiale docelowym. Nie ma potwierdzonej szczelności, wytrzymałości ani parametrów odbioru. Przed montażem elektroniki sprawdź szczelność pustej komory, w tym SMA i połączeń śrubowych. Najpierw porównaj anteny bez osłon na tym samym stanowisku, potem powtórz z osłonami. Zapisuj C/N0 L1 i L5, liczbę mocnych par, czas do FIX i utraty FIX.
