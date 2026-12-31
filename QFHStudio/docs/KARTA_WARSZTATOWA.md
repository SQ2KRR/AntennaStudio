# Karta warsztatowa: QFH RTK / Teren 12.0

Karta do wydrukowania i wypełnienia długopisem. Wszystkie pola wyników są puste: program niczego tu nie zmierzył.
Modele są sprawdzone tylko w CAD. Pasowanie, szczelność i odbiór rozstrzyga ta karta.

Data: ____________  Model (folder z paczki): ____________  Materiał i drukarka: ____________________________

## Etap 1. Próbka M20 i docisk O-ringu

Części: `probka_trzpienia.stl`, `probka_pierscienia.stl` z folderu `0_Najpierw_probki_M20`, O-ring 24 × 2 mm.
Druk z tego samego materiału, w tym samym ustawieniu osi i z tymi samymi nastawami co części właściwe.

| Kontrola | Wynik | Uwagi |
|---|---|---|
| Trzpień wkręca się w pierścień palcami na całej długości | tak / nie | |
| Luz gwintu ustawiony w panelu (start 0,15 mm) | ______ mm | |
| O-ring 24 × 2 mm leży w rowku 2,6 × 1,6 mm i wystaje ponad czoło | tak / nie | |
| Po dokręceniu kołnierz opiera się na czole, a O-ring nie wychodzi bokiem | tak / nie | |
| Ścianka między rowkiem a gwintem jest cała, bez szczelin między ścieżkami | tak / nie | |

Gwint za ciasny: zwiększ **Luz gwintu trzpienia** o 0,05 mm i wydrukuj próbkę jeszcze raz. Nie poprawiaj go siłą ani nożem na gotowej części.

## Etap 2. Pusta komora, bez elektroniki

Złóż talerz, komorę, uszczelkę TPU, gniazdo SMA z O-ringiem 6 × 1 mm i zaślepkę na gnieździe. Bez płytki, bez kabla pod napięciem.
Wkręty M3 dokręcaj na krzyż w dwóch przejściach.

| Kontrola | Wynik | Uwagi |
|---|---|---|
| Uszczelka TPU mieści się w rowku na całym obwodzie | tak / nie | |
| Talerz siada na komorze bez szczeliny widocznej pod światło | tak / nie | |
| Zanurzenie albo natrysk: czas ______ min, głębokość ______ cm | sucho / mokro | |
| Miejsce przecieku, jeśli jest (SMA, wkręt, styk talerza, gwint G 1/2, kołnierz szkieletu) | | |
| Suchy papier włożony do komory po próbie | suchy / mokry | |

Nie wpisuj klasy IP. Ta próba mówi tylko, czy ten egzemplarz przeciekł w tych warunkach.

## Etap 3. Kompletna antena

| Kontrola | Wynik | Uwagi |
|---|---|---|
| Średnica po zewnętrznej stronie drutu (wzór: 47,59 / 50,00 / 52,41 mm) | ______ mm | |
| Wysokość dużej ramki w osi drutu (wzór: 68,4 / 72,0 / 75,6 mm) | ______ mm | |
| Wysokość małej ramki w osi drutu (wzór: 49,4 / 52,0 / 54,6 mm) | ______ mm | |
| Kierunek skrętu zgodny ze schematem (RHCP) | tak / nie | |
| Ciągłość: żyła – ramiona, ekran – ramiona według schematu | tak / nie | |
| SWR bez osłony: minimum przy ______ MHz, wartość ______ | | plik .s1p: __________ |
| SWR z osłoną: minimum przy ______ MHz, wartość ______ | | plik .s1p: __________ |

Pomiar SWR nie potwierdza polaryzacji, zysku ani jakości RTK. Plik `.s1p` można wczytać w panelu przyciskiem pomiaru: program przeliczy kalibrację.

## Etap 4. Odbiór: porównanie A–B–A

To samo miejsce, ten sam kabel, odbiornik, mocowanie i ustawienia. Kolejność: antena A, antena B, znowu antena A.
Jeśli dwa przebiegi A różnią się od siebie tak samo jak A od B, wynik nie rozstrzyga i trzeba powtórzyć.

Test osłony i test wymiarów to dwa osobne porównania. Nie zmieniaj obu rzeczy naraz.

| | A (1) | B | A (2) |
|---|---|---|---|
| Antena (model, skala, z osłoną czy bez) | | | |
| Godzina początku i czas trwania | | | |
| Czas do FIX | | | |
| Udział FIX w czasie próby | | | |
| Liczba utrat FIX | | | |
| C/N0 L1: średnie / najlepsze | | | |
| C/N0 L5: średnie / najlepsze | | | |
| Liczba satelitów z mocnym sygnałem na L1 i L5 jednocześnie | | | |
| Wiek poprawek | | | |
| Pogoda, przesłonięcia, uwagi | | | |

Wniosek (dopiero po obu przebiegach A): ____________________________________________________________
