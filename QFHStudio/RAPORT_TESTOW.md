# Raport 13.0 — 1 stycznia 2027

FreeCAD 26.3, Linux, okno pod xvfb. Na FreeCAD 1.1.3, w Flatpaku i z PySide2 wydania 13.0 nie uruchamiano. Żadnej części nikt nie wydrukował.

Wydanie 13.0 zmienia panel i dodaje wspólną dokumentację modelu. Nie zmienia żadnego pliku w `qfh_studio/konstrukcje/`, `qfh_studio/montaz/`, `biblioteki/` ani `SDK/`, dlatego z prób 12.0 powtórzono tylko te, które dotyczą okna, instrukcji i tłumaczeń.

| Próba | Polecenie | Wynik |
|---|---|---|
| Panel w standardzie i dokumentacja: Yagi 430–440 MHz z biblioteki oraz monopol Wi-Fi | `testy/test_standard_panelu.py` w oknie | 6 z 6 |
| Testy jednostkowe | `python -m unittest discover -s testy -p "test_*.py"` bez okna | 267 testów, 51 pominiętych w tym trybie, pozostałe przeszły |
| Dokument domyślnej anteny QFH (1164–1610 MHz) | skrypt w oknie: budowa, `skladanie()`, dokument, PDF | walec i druty na rysunku, 3 kroki składania, 4 zdania o zasilaniu |
| `sprawdz_okno.py` | jak w 12.0 | zatrzymuje się w `proba_nosnika` tak samo jak w 12.0 (opis niżej) |

Usterki znalezione w trakcie prac nad 13.0 i poprawione przed wydaniem:

- Dokumentacja anteny QFH i Wi-Fi kończyła się błędem, bo druty i złącze nie mają właściwości `Shape`, tylko kształt poglądowy `Podglad`. Teraz trafiają na rysunek jako części kupne.
- W PDF po tabeli ustawień dłuższej niż strona znikały następne rozdziały. Przyczyna była we wspólnym module dokumentacji; pilnuje tego test w Uszczelkach (`testy/test_dokumentacja_wspolna.py`).

Pozostałych skryptów `sprawdz_*` nie powtarzano. Niżej jest raport 12.0 bez zmian.

# Raport 12.0 — 31 grudnia 2026

FreeCAD 26.3.0, Qt 6.12.1 (PySide6), Python 3.15.3, OpenCASCADE 8.0.2, numpy 2.5.5, Linux, okno pod xvfb.
Na FreeCAD 1.1.3, w Flatpaku i z PySide2 wydania 12.0 nie uruchamiano.

Żadnej części nikt nie wydrukował, nie skręcił, nie zanurzył i nie zmierzył. „Sprawdzone” znaczy tu: policzone programem albo zmierzone w modelu CAD.

Liczby z różnych wierszy nie sumują się: te same wzorce przechodzą przez kilka prób.

## Wyniki

| Próba | Polecenie | Wynik |
|---|---|---|
| Kompilacja | `python -m compileall -q .` | kod wyjścia 0 |
| Testy jednostkowe z FreeCAD-em na ścieżce Pythona | `python -m unittest discover -s testy` | 261 testów, wszystkie zaliczone, żaden niepominięty, 289 s |
| Testy jednostkowe w zwykłym Pythonie | to samo bez FreeCAD-a na ścieżce | 261 testów: 216 zaliczonych, 45 pominiętych (wymagają FreeCAD-a), 284 s |
| Wzorce RTK w bryłach (test z 11.0) | `testy/rtk_freecad.py` | przechodzi, 92 s |
| Połączenia w bryłach | `testy/polaczenia_freecad.py` | wszystkie próby przechodzą; 2141 s i 460 s w dwóch uruchomieniach (zmienna `PROBY`), razem około 43 min |
| Dokumenty FCStd z 11.0 | `testy/stare_projekty_freecad.py` | przechodzi, 69 s |
| Panel QFH w oknie, po polsku | `SQ2KRR_JEZYK=pl freecad testy/sprawdz_panel_qfh.py` | 71 kontroli, 0 błędów, 146 s; uruchomiony dwa razy, na początku i na końcu kolejki PL → EN → RU → PL |
| Panel QFH w oknie, po angielsku | `SQ2KRR_JEZYK=en …` | 74 kontrole, 0 błędów, 146 s |
| Panel QFH w oknie, po rosyjsku | `SQ2KRR_JEZYK=ru …` | 75 kontroli, 0 błędów, 149 s |
| Paczka modeli przez panel | `CEL=… freecad docs/zbuduj_paczke_modeli.py` | 6 modeli i próbki, „PACZKA OK” |
| Pliki STL paczki z jawnym wykazem | `python testy/sprawdz_teren.py <paczka>` | 39 plików, wszystkie siatki zamknięte, gwint w nakrętkach i próbkach |
| Starsze edytory w bryłach | `testy/bryly_freecad.py` | 0 błędów, 1711 s |
| Złącza, uchwyty, Wi-Fi, gniazdo | `testy/bryly_montazu_freecad.py` | przechodzi, 723 s |
| Stacja w rurze | `testy/bryly_rury_freecad.py` | przechodzi, 136 s |
| Zapis, otwarcie, projekty z 1.3 | `testy/sprawdz_zapis.py` | przechodzi, 31 s |
| Części i moduły | `testy/sprawdz_modele.py` | przechodzi, 49 s |
| Całe okno dodatku | `freecad testy/sprawdz_okno.py` | 8 z 9 prób; `proba_nosnika` nie przechodzi tak samo jak w czystym 9.1 |

Anteny z katalogu, puszki, izolatory i wsporniki z 9.1: wydanie 12.0 nie zmienia żadnego pliku w `qfh_studio/konstrukcje/`, `qfh_studio/montaz/`, `biblioteki/` ani `SDK/`.
Dlatego `testy/sprawdz_konstrukcje.py` uruchomiono w trybie skróconym `PELNA=0` (jeden wariant na pasmo): 61 wariantów, 0 błędów, 211 s.
Pełnego przebiegu (ponad 1200 nastaw, jak w raporcie 9.1) nie powtarzano. `testy/sprawdz_puszke.py`: wszystkie próby przechodzą (dławiki, krawędzie, izolatory, uszczelki, śruby, szczelność zarysu).

`testy/sprawdz_teren.py` na paczce odniesienia `QFH-RTK-Teren-11.0.zip` nie był uruchamiany, bo tej paczki nie dostałem. Uruchomiono go na paczce modeli 12.0.

## Testy jednostkowe

261 testów: 209 z 11.0 i 52 nowe.

| Plik | Testów | Co sprawdza |
|---|---:|---|
| `test_projekt_json.py` | 29 | wzorce bez zmian po zapisie, wymiary serii 95/100/105, plik 11.0 i 10.0, typy, zakresy z jednostką, brak i nadmiar pól, obce pliki, `NaN`, wersje, brak wykonania kodu z pliku, przerwany zapis, opis formatu zgodny z kodem |
| `test_polaczenia.py` | 15 | cztery konstrukcje, tabela gwintów, ścianki przy rowku O-ringu ≥ 1,2 mm, ścisk 20%, 11 powodów odmowy, gwint nigdy niepodmieniany, wartości wpisane i wykonane, profile |
| `test_tlumaczenia.py` | 8 | komplet kluczy, pola formatowania, alfabet, napisy poza `T()` |

Bez FreeCAD-a na ścieżce Pythona 45 testów jest pomijanych z powodem „brak FreeCAD-a na ścieżce Pythona”: `test_projekt_json` (29), `test_polaczenia` (15) i `test_sanki_esp_cad` (1).
Ten ostatni w 11.0 kończył się błędem importu; teraz jest pomijany tak jak pozostałe i przechodzi, gdy FreeCAD jest na ścieżce.

## Połączenia w bryłach (`polaczenia_freecad.py`)

Każda linia to osobna budowa od zera. Cztery liczby przy gwincie to objętość wspólna w mm³: po złożeniu, po odkręceniu ruchem śrubowym w prawo, przy próbie odkręcenia w lewo i przy zsuwaniu prosto.
Dwie pierwsze muszą być zerem, dwie ostatnie duże. Zero po złożeniu potwierdza druga, niezależna operacja (odjęcie brył), bo jądro CAD potrafi dla dwóch gwintów zwrócić pustą część wspólną.

| Próba | Wynik |
|---|---|
| Teren_95, Teren_100, Teren_105: nakrętka od spodu M20 | 12 części; gwint (0; 0; 91,6; 90,7); kanał drożny; po sklejeniu zamknięta pustka 342, 381 i 425 cm³; dno pełne; ścisk uszczelki osłony 200–217 mm³, komory 116 mm³ |
| RTK_100: szkielet wkręcany M20 | 9 części; gwint (0; 0; 132,7; 128,1); kanał drożny; wnętrze otwarte przez kanał kabla w dnie, zgodnie z projektem |
| Szkielet i talerz w jednej bryle | 9 części, bez osobnego talerza; kanał drożny; zamknięta pustka 314 cm³ |
| Wsuwana, dwa wkręty | 10 części, bez O-ringu i nakrętki |
| Szkielet wkręcany M12, M16, M24, M30 | gwint pracuje, kanał drożny |
| Szkielet wkręcany M10 z kablem 1,8 mm | gwint pracuje, kanał drożny |
| Nakrętka od spodu M16, M24 | gwint pracuje, kanał drożny |
| M10 z kablem 2,5 mm; M36; nakrętka M12 i M30 | odmowa z powodem, dokument pusty, bez otwartej transakcji |
| Próbki M10, M12, M16, M20, M24, M30, M36 | pierścień wkręca się na trzpień; obie siatki czyste |
| Wymienne szkielety | szkielet 95% i 100% na talerzu, z nakrętką i pod osłoną wzorca 105%: bez kolizji, gwint pracuje, odstęp od osłony 7,9 i 5,7 mm |
| A–B–A w jednym projekcie (RTK, Teren, RTK) | te same części, objętości i parametry; liczba obiektów w dokumencie bez zmian |
| Celowy błąd w trakcie budowy | parametry, bryły i liczba obiektów bez zmian, transakcja zamknięta, ponowna budowa działa |
| Eksport Teren_100 | 7 plików STL o zamkniętych siatkach, bez drutów i części kupnych; 3MF osobno dla TPU; STEP wczytany z powrotem ma 33 bryły |

## Dokumenty z 11.0 (`stare_projekty_freecad.py`)

Pliki `testy/dane/fcstd_11_0/*.FCStd` powstały z kodu 11.0 bez zmian.

- Ustawienia odczytane z dokumentu 11.0 są takie same jak w projekcie JSON 11.0; nowe pola mają wartości „jak w 11.0”.
- Zmiana odstępu osłony i przebudowa: zmienia się osłona, drut nie.
- Cofnij i ponów z historii dokumentu przywracają parametry.
- Po powrocie do ustawień z pliku model jest taki sam jak zbudowany od zera w osobnym dokumencie.
- Względem brył zapisanych przez 11.0 bez zmian są: druty, osłona, uszczelka osłony, złącze, a w Teren także nakrętka. Inaczej wychodzą szkielet i talerz (kołnierz Ø 31, rowek pod O-ring 24 × 2), w Teren także komora (wybranie pod O-ring gniazda). Dochodzą O-ringi jako części kupne.
- Zapis, zamknięcie, otwarcie i przeliczenie dają te same ustawienia i bryły.

W drugą stronę: kod 11.0 otwiera i przebudowuje dokumenty zapisane przez 12.0 (wzorce RTK i Teren); pomija dwa nowe ustawienia i buduje kształty z 11.0.

Dokument FCStd zapisuje liczby z 16 cyframi znaczącymi, więc `rozstrojenie` wraca z pliku z różnicą 2·10⁻¹⁷. Wymiary drutu po zaokrągleniu do 10⁻⁶ mm są te same.

## Panel w oknie (`sprawdz_panel_qfh.py`)

Dziesięć prób w każdym języku; wszystkie kontrole przeszły.

- Dziesięć wzorców: wzorzec → panel → odczyt bez żadnej różnicy.
- RTK 100%: panel = projekt JSON = dokument FCStd; drut w bryle 50,000 × 50,000 × 73,784 mm (72 + drut); 9 części; komunikat podaje `antena.stopka` dobraną przez program.
- Zmiana ścianki zapala pasek o nieaktualnym modelu; „Przywróć wymiary profilu” go gasi.
- Suwmiarka: zmiana odniesienia zmienia tylko pole `po_zewnatrz`; wyłączenie i włączenie zachowuje wymiary, dobór i kalkulator; wyszarzone pola mają powód.
- Helisa i dwie anteny wyłączają suwmiarkę z komunikatem; powrót do QFH odblokowuje pole, a wpisane wymiary zostają.
- Cztery konstrukcje trafiają z listy do projektu; nakrętka wymusza komorę terenową z podaniem powodu; „Dobierz gwint” z M36 wybiera M20 i mówi o zmianie.
- Okno „Edytuj albo wklej JSON…” klikane przyciskami: błąd nazywa pole i zakres, tekst zostaje, poprawiony trafia do panelu.
- Seria 95/100/105 ma wymiary wzorca; druga seria trafia do `Seria_QFH_2`.
- Antena strojona (L1): strojenie i budowa 53–65 s; po zmianie mechaniki przebudowa 18–22 s i ten sam drut; projekt JSON po strojeniu daje w nowym dokumencie ten sam drut bez strojenia; „Zastąp” buduje w tym samym dokumencie.
- Języki: po angielsku i rosyjsku żaden napis, podpowiedź ani pozycja listy nowych sekcji nie ma polskich liter; po rosyjsku dłuższe napisy mają cyrylicę; rysunek przekroju to poprawny XML.

Zrzuty panelu (470 × 980) i rysunku przekroju w trzech językach obejrzano: bez uciętych i zachodzących napisów. Pierwszy zrzut pokazał ucięty napis pola komory terenowej; napis jest skrócony.
Pola luzu, podziałki i wypukłości pokazywały kropkę dziesiętną po polsku; mają teraz przecinek.

## Paczka modeli

`docs/zbuduj_paczke_modeli.py` buduje każdy wzorzec przez panel, zapisuje FCStd, JSON, STL, 3MF, STEP, rysunki i raport, a potem zamyka dokument, otwiera go z pliku i buduje od nowa.

| Model | Wymiary drutu z modelu [mm] | Części | Plików STL | Po ponownym otwarciu i przebudowie |
|---|---|---:|---:|---|
| RTK_95 | 47,5892 / 68,4 / 49,4 | 9 | 5 | te same ustawienia i objętości |
| RTK_100 | 50 / 72 / 52 | 9 | 5 | te same |
| RTK_105 | 52,4108 / 75,6 / 54,6 | 9 | 5 | te same |
| Teren_95 | 47,5892 / 68,4 / 49,4 | 12 | 7 | te same |
| Teren_100 | 50 / 72 / 52 | 12 | 7 | te same |
| Teren_105 | 52,4108 / 75,6 / 54,6 | 12 | 7 | te same |

Próbki: trzpień, nakrętka i gwint do masztu, 3 pliki STL. Razem 39 plików STL; `sprawdz_teren.py` potwierdza zgodność z wykazem, zamknięte siatki i zwoje M20 w nakrętkach (promienie 9,26–10,08 mm) i próbce trzpienia (9,00–9,93 mm).

## Usterki znalezione próbami w trakcie prac nad 12.0

- Szkielet w jednej bryle miał zatkany kanał kabla między z = 1 a 8,5 mm. Wykryła to próba drożności; kanał jest przeprowadzony przez cokół.
- O-ringi trafiały na rysunku złożeniowym do grupy „Do wydrukowania”. Są teraz częściami kupnymi.
- Instrukcja kazała wkładać gniazdo SMA od środka komory; wybranie pod O-ring jest na zewnątrz, pod sześciokątem. Tekst poprawiony.
- Trzy pola wyboru i pole rowka uszczelki traciły podpowiedź (wykryła to `proba_podpowiedzi` w `sprawdz_okno.py`).
- Jądro CAD zwraca dla dwóch gwintów przesuniętych o pół skoku pustą część wspólną (M20: 0 mm³ przy 0,5 skoku, 49 mm³ przy 0,35). Próba gwintu sprawdza dlatego dwa położenia i potwierdza zera drugą operacją.

## Znane niezaliczone

- `proba_nosnika` w `sprawdz_okno.py`: zdanie o starszej wersji w teorii projektu z pliku 2.0. Nie przechodzi od co najmniej 7.4 i tak samo w czystym 9.1; 12.0 tego nie dotyka. Test zostaje.

# Raport 11.0 — 31 grudnia 2026

## 11.0 • FreeCAD 1.0, Linux, PySide2 poza ekranem

Trzy modele Teren zapisano i otwarto ponownie. Zweryfikowano 21 siatek modeli i 3 próbki. Kontrola krawędzi i przekroju gwintu w testy/sprawdz_teren.py. Pierwszą wadliwą wersję docisku bez rdzenia wykryto pomiarem przekroju, po korekcie objętość wynosi 2725,17 mm³. Zerowa objętość przecięcia par szkielet–docisk, docisk–komora, docisk–talerz, szkielet–talerz i talerz–komora w każdej wersji. Przetestowano odczyt 10 wzorców, dobór M20 dla 6 RTK, serię JSON, zmianę wskazań wysokości i parsowanie 12 SVG. Brak badań fizycznych i pełnej regresji. Testy wydań historycznych poniżej.


FreeCAD 1.0, Linux. Trzy warianty RTK zapisano i otwarto, 15 siatek STL zamkniętych bez samoprzecięć. Część wspólna stopki i talerza miała dla każdego wariantu objętość 0 mm³. Sprawdzono także dwie siatki próbek. Panel sprawdzono poza ekranem z PySide2. Bez wydruku, badań radiowych, pomiarów szczelności i pełnej regresji.

# Raport 9.1

FreeCAD 26.3, Linux. Puszki, uszczelek ani nowych izolatorów nikt jeszcze nie wydrukował, nie zanurzył i nie obciążył.

- Szczelność zarysu puszki: po sklejeniu wszystkich brył wnęka jest zamknięta w 36 odmianach (trzy stopnie, trzy style, cztery wyjścia kabla). Próba kontrolna na puszce z odpływem poprawnie zgłasza otwór. To dowód, że żaden otwór nie omija uszczelki, a nie próba wodna.
- Uszczelki: obwodowa ugina się o 15% wysokości, płaskie pierścienie o 20%. Każda mieści się w swoim rowku. Odległość między śrubami pokrywy wynosi najwyżej 50 mm.
- Wzmocnienia: 1284 nastawy we wszystkich 16 rodzinach, bez błędów. 93 nastawy program odrzucił z wyjaśnieniem, tak samo jak w 9.0.
- Dotychczasowe nastawy: 1296, bez błędów, 13 odrzuconych z wyjaśnieniem. Doszły do nich wszystkie rodzaje pokryw.
- Próba sprawdza teraz także siatkę do druku. Pierwszy przebieg wykazał 13 złych nastaw QQ: zatrzaski pokrywy bez miejsca na 2,4 GHz, skrzynkę w stylu skręcanym na 6 m i piastę na prętach gwintowanych. Są poprawione. Po ostatniej poprawce (piasta i zatrzaski) powtórzono 48 nastaw, których dotyczyła, a nie cały przebieg.
- Zaokrąglanie z OpenCASCADE zamykało cały FreeCAD na jednym z uchwytów QQ. Nowa metoda go nie używa; ten kształt jest w stałej próbie `sprawdz_puszke.py`.
- Naprężenia (gmsh i CalculiX, 300 N, drut Ø 2,26 mm, stopień wzmocniony): jajko 3,3 MPa, żebrowany 3,4 MPa, płytka 5,3 MPa, korona puszki 4,3 MPa. Tabela jest w instrukcji, rozdział 5. Liczone inną miarą niż w 9.0, więc tych liczb nie należy porównywać z poprzednimi.
- Moduły „Części i moduły”: 11 z 11 poprawnych. Starsze edytory: 345 brył bez błędów.
- Testy jednostkowe: 208 zaliczonych. Test `test_sanki_esp_cad` wymaga FreeCAD w ścieżce Pythona i nie był uruchamiany; tej części nie zmieniano.
- Okno FreeCAD: cały katalog, nowa antena na linkach z puszką terenową, uszczelki w osobnym pliku 3MF, zmiana na puszkę bez uszczelki, dokumentacja, stare pliki. Panel obejrzany w motywie jasnym i ciemnym. Próba `proba_nosnika` nie przechodzi, tak samo jak w 7.4 (zdanie o projektach z 2.0).

## Raport 9.0 — 31 grudnia 2026

FreeCAD 26.3, Linux. Żadnej wzmocnionej części ani izolatora nikt jeszcze nie wydrukował i nie obciążył.

- Wzmocnienia: 1248 nastaw we wszystkich 16 rodzinach (dwa mocniejsze stopnie, trzy style, różne nośniki, obejmy i kształty izolatorów). Bez błędów: jedna poprawna bryła na część, brak kolizji, stół 220 mm. 93 nastawy program odrzucił z wyjaśnieniem: 48 przez dawny limit średnicy obejm dzielonych (Ø 4–12 mm), a 45 na najwyższych pasmach, gdzie grubsze części się nie mieszczą.
- Dotychczasowe nastawy, stopień „zwykła”: 1206 nastaw bez błędów, 13 odrzuconych z wyjaśnieniem.
- Próba kolizji liczy teraz bryła po bryle i dzięki temu znalazła nierozwiercone pierwsze naroże pętli. Błąd był w Quadzie, Delta Loop i pętli, także w poprzednich wersjach. Jest poprawiony.
- Naprężenia w izolatorach (gmsh i CalculiX, 300 N, drut Ø 2,26 mm, stopień wzmocniony): jajko 4,3 MPa, żebrowany 4,3 MPa, płytka 6,5 MPa. Pełna tabela jest w instrukcji, rozdział 5. Materiał jest tam jednorodny, a prawdziwy wydruk trzyma słabiej między warstwami.
- Moduły „Części i moduły”: 11 z 11 poprawnych, w tym nowy mocny izolator w 18 nastawach.
- Testy jednostkowe: 208 zaliczonych, w tym 13 nowych. Test `test_sanki_esp_cad` wymaga FreeCAD w ścieżce Pythona i nie był uruchamiany; tej części nie zmieniano.
- Okno FreeCAD: cały katalog, zmiana stopnia, stylu i izolatora w Delta Loop na 49 m, przyciski w czterech edytorach, jajko ustawione w pliku STL na płaskim końcu, dokumentacja, stare pliki. Nowa sekcja obejrzana w motywie jasnym i ciemnym. Próba `proba_nosnika` nie przechodzi, tak samo jak w 7.4 (zdanie o projektach z 2.0).

## Raport 8.2 — 31 grudnia 2026

Wersja 8.2 zmienia tylko nazwę na liście środowisk i w menu; obliczenia i bryły są z 8.0.

## Raport 8.1 — 31 grudnia 2026

Wersja 8.1 zmienia tylko okno i wygląd panelu; obliczenia i bryły są z 8.0. Panel sprawdzono w oknie FreeCAD 26.3 pod Linuksem, w motywie jasnym i ciemnym.

## Raport 8.0 — 31 grudnia 2026

FreeCAD 26.3, Linux. Wyniki radiowe to symulacja. Żadnej z nowych części nikt jeszcze nie wydrukował ani nie złożył.

- Nowe anteny wobec NEC2 (cienki drut, ta sama geometria): opór i zysk zgodne w granicach kilku procent i 0,5 dB. Tabela jest w `SDK/ZRODLA.md`.
- Bryły każdej konstrukcji z różnymi złączami i nośnikami: poprawne, bez kolizji i na stole 220 mm. Razem 1201 wariantów bez błędów; 14 nastaw program odrzucił z wyjaśnieniem. Po ostatniej poprawce uchwytu GP powtórzono 37 wariantów GP i 5/8 λ.
- Testy jednostkowe: 195 zaliczonych. Test `test_sanki_esp_cad` wymaga FreeCAD w ścieżce Pythona i nie był uruchamiany; tej części nie zmieniano.
- Okno FreeCAD: 229 zestawień pasma i anteny, budowa dipola pętlowego na FM i Delta Loop na 49 m, przybliżanie części, ukrywanie poprzednich projektów, dokumentacja, pliki z wersji 1.x.
- Próby `proba_nosnika` i `proba_dokowania` w `sprawdz_okno.py` nie przechodzą, tak samo jak w 7.4: pierwsza przez zdanie o projektach z 2.0, druga przez panel QFH szerszy o 11 pikseli.

# Raport 7.3 — 30 grudnia 2026

FreeCAD 26.3, Linux. Wyniki radiowe to dalej symulacja, a obudowy w tej wersji nikt nie wydrukował.

- Testy jednostkowe po polsku: 17 z 17 plików zaliczonych.
- Bryły stacji BS: wymiary 188/188, stacja 80/80, osłony, wsuwanie, półki, maszt i przewody bez błędów. Próby masztu i przewodów wykrywają błędy geometrii z 7.2.
- Sanki NodeMCU: płytka 48,3 × 25,6 mm ma 0,2 mm luzu z każdej strony, a przesunięta o 0,25 mm trafia w ogranicznik.
- Okna po angielsku i rosyjsku: cały katalog anten, osiem zbudowanych anten z dokumentacją, edytory QFH, Wi-Fi, uchwytów i rury. Polskie zostały tylko nazwy własne, tytuły książek i nagłówki kolumn w plikach CSV.

# Raport 7.2 — 30 grudnia 2026

- Zmieniono tylko sposób instalacji i import Qt. Obliczenia i geometria są takie same jak w 7.1.
- Dodatek zainstalowany z repozytorium uruchamia się w FreeCAD 26.3 pod Linuksem, a panel się otwiera.
- Testy jednostkowe: zaliczone. Prób brył w FreeCAD nie powtarzano.

# Raport 7.1 — 28 grudnia 2026

Integracja kostki z pełną paczką 7.0 (SHA-256 `3fb841c77bed800021d2fcf8b19f7c93f78431b21e441b6d15b1b642f475d52b`). Moduł 1.0 zachował manifest i kod. Format 4, obliczenia oraz mechanika wcześniejszych anten bez zmian.

- Test katalogu: 8/8, w tym identyczna kopia lokalna i konflikt po zmianie jej kodu. Test instalatora: 7/7.
- FreeCADCmd: wszystkie 10 modułów wbudowanych i przykład SDK poprawne w domyślnych i wybranych skrajnych nastawach. Nowa kostka: 14/14 geometrie i szczelne siatki, 6/6 niedozwolonych nastaw odrzuconych.
- Nowa kostka: oba warianty, z odczytem parametrów z FCStd, eksportem dwóch szczelnych STL i jednym 3MF zawierającym dwie siatki, bez próbek metalu.
- Instrukcje PDF odbudowano; sprawdzono tekst, metadane pierwszej strony. Nie powtarzano całej regresji RF, nie testowano okna w docelowym Flatpaku, nie wykonano wydruków i pomiarów. Wyniki poprzedniej wersji zachowano poniżej jako historyczne.

## Raport historyczny 7.0 — 28 grudnia 2026

Baza 6.0, SHA-256 `56b204b7c498c296a2377f9f4850af5a07b1f80e2a3f38e0a6ea8f41b13bc2b3`. Format 4, odczyt 3, 2 i migracja 1.x; źródłowych ustawień 7.0 i zmienionego punktu startowego LPDA nie odtworzy 6.0. Nie jest to wydanie zweryfikowane fizycznie.

## Konstrukcje źródłowe i mechanika

| Rodzina | Zweryfikowane liczby | Mechanika i ograniczenie |
|---|---|---|
| Moxon | S59EKL 433,5 MHz A/B/C/D 248/31,9/12,5/47,9 mm; Dressel 432,7 i 782 MHz (tabela 3.2); Cebik QST VIII 2001 tabela 1 (145,9/435,6 MHz) | Drewniane rozpórki, izolacyjna rura PVC, styropian albo rurki nylonowe między końcówkami. W1CDN zastosował drukowaną ramę i opaski; podaje strojoną szczelinę 5 mm przy 430 MHz, nie pełne wymiary, więc bez automatycznego wzorca. Źródła MoxGen zależne od Cebika |
| Dipol | G8EZE RSGB s. 16.1: 992 mm dla 145 MHz i 326 mm dla 432–438 MHz | Ø2 mm; drewno, przewód odprowadzony od ramion, dławik. Dla V nie używamy wzorca prostego |
| Delta | PD8JO: obwód 2109 mm, bok 703 mm, odcinek 75 Ω 355 mm | Odcinek transformujący zależy od rzeczywistego kabla; nie utożsamiać cięcia i obwodu osiowego z dokładnym zasilaniem. Praktyczne źródło zgodne z przybliżonym wzorem długości |
| GP | M0UKD: 0,95λ/4 i 0,95·0,28λ; KC1GHT 162/181 mm; LB5JJ 159/157 mm po dostrojeniu | KC1GHT gniazdo SO-239, końcówki oczkowe; LB5JJ rurki Al 8 mm, aluminiowy maszt 35 mm. Długość fizyczna rur nie równa drodze prądu od osi. Te dwa przykłady nie są wybieralne |
| Quad | HB9V 432,2 MHz: obwody 726/709/688 mm, odstęp 164 mm; 145 MHz: 2165/2113/2050 mm, 488 mm | Cztery pętle, skrzyżowane izolacyjne rozpórki, zamknięty wibrator i gamma match. IW5EDI 2,4 GHz: 4 pętle na podporach izolacyjnych, bez kompletu wymiarów i dopasowania; przykłady tylko porównawcze |
| Helisa | Hecker 2425 MHz: rura Ø42 mm, drut 1 mm, skok 42 mm, 13 zwojów; Mictronics 5800 MHz: Ø wewn. 17–17,5 mm, drut 1 mm, skok 11,8 mm, 8 zwojów | Reflektory Ø130 i 40×40 mm; paski dopasowujące, w drugim również odcinek początkowy o stałej wysokości. Generator stosuje własne mocowanie i linię; porównuje liczby, nie wynik RF autorów |
| LPDA | JEEMECS 2019, s. 27, tab. 1: 400/800 MHz, τ=0,826, σ=0,15, 8 dipoli, 375–98 mm, Ø5 mm; Hamwaves równanie (12) | Dwie równoległe rurki, przemienne połączenie dipoli, zwarty koniec. OE3MZC/Lindemann: specjalna antena harmoniczna, nie ciągła LPDA. Wzór na impedancję poprawiony; wynik źródłowy Z0=58,21 Ω korzysta z innego oszacowania impedancji prętów |

Biblioteka 19 grup / 105 przypisań; 13 rekordów wymiarowych nowych rodzin (9 wybieralnych, 4 tylko porównawcze), dodatkowo 2 helisy i jedna LPDA. Nie wszystkie pozycje są niezależnymi badaniami ani zgodnymi topologicznie projektami. Nie skopiowano modeli ani ilustracji z publikacji.

## Próby programowe i CAD

- Testy ukierunkowane ostatecznego kodu: 33/33 (wzorce 6.0 i 7.0, poprawki 5.2, audyt montażu, katalog), dodatkowo osobny test dotychczasowej LPDA 470–694 MHz: 1/1.
- Pierwszy pełny przebieg w trakcie prac: 179 testów, 172 zaliczone, 6 pominiętych, 1 błąd numeru w jeszcze nieodświeżonej dokumentacji; test katalogu po poprawce 7/7. Drugi pełny przebieg po poprawce LPDA, przed odświeżeniem instrukcji: 180 testów, 173 zaliczone, 6 pominiętych, ten sam jeden błąd numeru dokumentacji. Po odświeżeniu dokumentacji i dodaniu ostrzeżeń wykonano końcowe 33/33. Nie uruchomiono trzeciego pełnego przebiegu.
- FreeCADCmd: 10/10 złożeń startowych i 5/5 dostrojonych. Części przeznaczone do druku mają pojedynczą prawidłową bryłę; kontrola objętości przecięć >0,02 mm³ między drukiem i pozostałymi częściami (z wyłączeniem śrub i kabla). To nie jest pełna kontrola siatki STL/3MF ani mechanicznej nośności.
- Zapis do FCStd i ponowne otwarcie Moxona S59EKL z zachowaniem wyboru, wymiarów i ich ponownego wyliczenia. Sprawdzono rzeczywiste dołączenie ostrzeżenia do wykazu i komunikatu złożenia Moxona. Formularz Qt: wybór czterech rodzin, ukrywanie wyboru dipola przy kącie V i zachowanie ustawienia po powrocie do 180°.
- Helisy: sprawdzono ręczne parametry porównań 2425 MHz (Ø43, skok 42, 13 zwojów) i 5800 MHz (Ø18,25, skok 11,8, 8 zwojów). Model z idealną masą dał odpowiednio Z=148−j54 Ω i 115−j51 Ω, zysk zgodnej polaryzacji 10,92 i 12,73 dBic. Nie jest to odtworzenie dopasowania ani pomiarów autorów. Dla 5800 MHz 3 części druku (2 segmenty walca, stopa) mają poprawne bryły i szczelne siatki; bez ponownego audytu kolizji.
- Instrukcja PDF odbudowana w Qt; obejrzano pierwsze dwie strony. Nie przeprowadzono ponownej kontroli wszystkich historycznych rysunków ani wydruku.

## Wyniki symulacji — nie pomiary

| Antena | MHz (środek, ±0,5%) | SWR startowe w środku | SWR maks. po dostrojeniu | ΔΓ |
|---|---:|---:|---:|---:|
| Moxon S59EKL | 433,5 | 1,358 | 1,108 | 0,0323 |
| Dipol RSGB | 435 | 1,434 | 1,448 | 0,0161 |
| Delta PD8JO | 145,15 | 3,164 | 1,089 | 0,0075 |
| Delta PD8JO | 435 | 3,213 | 1,100 | 0,0077 |
| GP M0UKD | 435 | 1,372 | 1,120 | 0,0139 |
| GP M0UKD | 2400 | 1,053 | 1,086 | 0,0197 |
| Quad, 4 pętle, wzory własne | 432,2 | 4,284 | 1,671 | 0,0481 |
| Quad, 4 pętle, wzory własne | 2400 | 7,906 | 1,227 | 0,0144 |
| LPDA, 400–800 MHz | 600 | — | **2,828** | 0,0114 |

SWR startowe na częstotliwości środka, dostrojone dla pełnego pasma ±0,5%, poza LPDA (całe 400–800 MHz). W Quad punkt startowy z dopasowaniem wprost, faktyczny wybór dopasowania po strojeniu także wprost. LPDA 400–800 startowa Z0 76,14 Ω, po dostrojeniu 137,05 Ω (górna granica przeszukiwania), zwarty odcinek 160,20 mm; SWR 400/600/800 MHz: 1,95/1,66/2,24. Nie zapewnia SWR <2. Źródło JEEMECS zmierzyło również wartości >2 na brzegach pasma. Trzeba rozszerzyć przeszukiwanie geometrii oraz sprawdzić model linii i obszaru aktywnego, nie tylko dopasowanie. ΔΓ poniżej 0,06 w podanych przypadkach nie potwierdza zgodności z rzeczywistością.

## Otwarte zadania

- Niezależne źródła liczb dla pozostałych rodzin i pasm, przede wszystkim QFH Keen, QFH dwupasmowa, Biquad Yagi 5,8 GHz, helisa wieloramienna, spirala. QFH klasyczna zachowana.
- Quad gamma match i paski dopasowujące helis wymagają osobnego modelu RF/mechaniki; obecnie nie są dostępne jako kompletne wzorce.
- Sprawdzić LPDA w niezależnym NEC i pomiarze prototypu; dopracować pasmo 400–800 MHz oraz parametry geometrii. Pomiar VNA Wi-Fi, wpływ obudowy, dielektryków, złączy, masztów i wsporników. Fizyczna próba wytrzymałości.
- W chwili tego testu archiwum miało LGPL-2.1-or-later; publiczne wydanie 7.1 ma MIT zgodnie z decyzją właściciela.

# Raport 6.0 — 28 grudnia 2026

Baza 5.2, SHA-256 02632ddc021b03cfb9985d2560fae5cd66b0a3ff19b4ea913596b6d07d8bdc14. Duża zmiana możliwości i schematu: nierówne rozstawy Yagi oraz wybór źródłowej geometrii startowej. Zgodność wsteczna 2/1.x, format nowy 3. Nie jest to wydanie zweryfikowane fizycznie.

## Wyniki bez strojenia
| Wzorzec | MHz | SWR środka | Zysk modelu dBi | CAD |
|---|---:|---:|---:|---|
| DK7ZB Ø4 | 435 | 1,104 | 10,778 | 44 części |
| DK7ZB Ø6 | 435 | 1,086 | 10,784 | 44 |
| DG7YBN Ø6 | 432 | 1,480 | 10,275 | 44 |
| DK7ZB Ø4 skalowany, Ø1,343 | 1296 | 1,101 | 10,779 | 47 |
| Martybugs | 2400 | 1,537 | 10,381 | 22 |
| DG5YGI, Ø1,5, reflektor 133 × 83 | 2442 | 1,134 | 10,130 | 22 |
| DG8GB, wymiary kalkulatora | 5750 | 1,152 | 10,734 | 22 |

## Wyniki po strojeniu
| Wzorzec / pasmo MHz | SWR maks | SWR środka | Zysk dBi | Zmiana odbicia | Zbieżność |
|---|---:|---:|---:|---:|---|
| DK7ZB Ø4, 430–440 | 1,111 | 1,080 | 10,752 | 0,0147 | tak |
| DG7YBN Ø6, 430–440 | 1,314 | 1,157 | 10,234 | 0,0759 | **nie** |
| Martybugs, 2400–2483,5 | 1,327 | 1,090 | 10,411 | 0,0038 | tak |
| Kraus, 5725–5875 | 1,265 | 1,090 | 10,745 | 0,0051 | tak |

DG7YBN: przy gęstości 44 odc./λ Z=51,34+j7,28 Ω, przy 88 Z=56,52+j0,91 Ω, przy 132 Z=57,22−j3,81 Ω. Nie uznawać SWR za wiarygodny mimo podobnego zysku. Nie maskowano odchylenia przez zmianę progu zbieżności.

- 7/7 złożeń w punkcie startowym i 4/4 złożeń dostrojonych: poprawne pojedyncze bryły drukowane, brak niezamierzonych kolizji powyżej 0,02 mm³ w kontrolowanych parach (nie badano śrub ani kabli, wyłączono pary samych części niedrukowanych).
- FreeCAD 1.0: rzeczywisty zapis do FCStd i ponowne odczytanie wzorca DK7ZB Ø4 — zachowane pozycje i identyfikator. Qt: kontrola zależnego pola Yagi i wyboru Biquada — OK.
- 6 nowych testów jednostkowych + 12 z wcześniejszych poprawek, wszystkie zaliczone. Kontrola składni i ZIP. Pełna regresja uruchomiona w trakcie prac przed ostatnim włączeniem wymiarów reflektora ze źródła: 173 testy, 167 zaliczonych, 6 pominiętych, bez błędów (390,497 s). Końcowe 18 testów powtórzono po tej zmianie oraz końcowe 11 złożeń CAD, próbę FCStd i kontrolę formularza.
- 19 grup / 98 przypisań źródeł, 6 wybieralnych wariantów. Trzy wzorce Biquada mają opcjonalny wymiar reflektora zgodny z opisem konstrukcji; DG5YGI netto 133 × 83 mm, nie odtwarzano zaokrągleń naroży. Trzy warianty Yagi nie są trzema niezależnymi publikacjami; inne źródła również wskazano. Nie wprowadzano wymiarów źródeł o innej konstrukcji zasilania (gamma, dipol pętlowy) jako zamienników.
- Bieńkowski i Lipiński, WKŁ 1978, §6.2.1.3 i §6.3.5, s. 434 i 467–469: źródło sprawdzone w kopii użytkownika. Nie dołączamy pełnej książki, ilustracji ani skanów.
- Porównanie zostało przeprowadzone tym samym solverem, nie niezależnym NEC. Brak VNA, pomiarów zysku i próby wytrzymałości. Nie przenosimy pomiarów na inne częstotliwości. Nie przebudowano klasycznej QFH.

# Raport uzupełniający 5.2 — 28 grudnia 2026

- Regresja dotychczasowego zestawu: 158 testów, 152 zaliczone, 6 pominiętych, bez błędów (433 s); uruchomiono w trakcie prac nad 5.2, przed ostatnimi korektami. Osobno końcowe 9/9 testów nowych regresji.
- FreeCAD 1.0, pełne złożenia: Biquad Yagi 5761 MHz (45 części, SWR środka 1,099), Biquad Yagi 2441,75 MHz (45, 1,199), Yagi krzyżowa 435 MHz (59, 1,202, AR 0,143 dB), Double Biquad 5761 MHz (22, 1,123). Poprawne bryły i kontrola kolizji z wyłączeniem śrub, kabla i celowych styków. SWR i AR są wynikami modelu, nie pomiarami.
- Biquad 2442 MHz bez strojenia, skończona krata: SWR maks. 1,310, różnica zespolonego współczynnika odbicia po zagęszczeniu siatki 0,002023 w środku pasma. To test zbieżności, nie niezależny solver.
- Lokalna biblioteka: 19 grup, 95 przypisań źródeł (w tym pozycje powtarzające się i porównawcze), minimum trzy wpisy na grupę. Nie wszystkie źródła dostarczają wymiarów dokładnie tej topologii i pasma. Porównanie numeryczne Biquada z DG5YGI; nie ma jeszcze kompletnych zestawów wymiarów źródłowych dla każdego typu.
- Odtworzono instrukcję PDF 5.2 (15 stron), zachowano format projektów; geometria klasycznej QFH bez zmian. Nie wykonano pomiarów VNA, prób wydruków i wytrzymałości, pełnej weryfikacji graficznej ani niezależnego solvera. Nie rozwiązano wszystkich ograniczeń szerokopasmowej LPDA. Licencja bez zmian.

# Raport uzupełniający 5.1 — 28 grudnia 2026

- Baza: paczka GeneratorAnten-5.0.zip, SHA-256 d63e71cc84ceaaf654881690049e3913948af41cd8bef35f970310568a5eb3fe.
- FreeCAD 1.0: odtworzono stary wariant Yagi 2400–2483,5 MHz z Ø20 mm masztem i śrubami M5 × 60. Obwiednia śruby w osi Y 63,25 mm; kontrola λ/2 zgłasza ostrzeżenie.
- Pięć nowych ustawień startowych: Yagi 868 MHz i Wi-Fi, Biquad Yagi, Biquad, GP Wi-Fi; poprawne pojedyncze bryły drukowane oraz bez nowych kolizji z częściami poza kontrolowanymi stykami śrub i elastycznym kablem względem starych średnic. Dodatkowo wariant nośnika gwintowanego izolacyjnego: nakrętki i podkładki PA.
- Regresja montażu 4.0: 31/31 konfiguracji. Dziewięć modułów fabrycznych oraz przykład SDK: poprawne bryły. 24/24 szybkie testy jednostkowe, w tym 3 nowe; pełną regresję uruchomiono, wynik niepotwierdzony na etapie pakowania. Składnia 113 plików Python, instrukcja PDF 5.1 (15 stron).
- Odkryto znany już w bazie 5.0 problem Yagi krzyżowej 1240–1300 MHz z wymiarami teoretycznymi: wtyk nie mieści się za skrzynką; po wyłączeniu gniazda uchwyty płaszczyzn zachodzą na siebie. Osobny temat, nie usunięto w 5.1.
- Nie wykonano pomiarów RF ani prób mechanicznych, w tym wytrzymałości nylonu i masztu pod obciążeniem. Nie zweryfikowano pełnego GUI w Flatpak. Na etapie wcześniejszych prób decyzja licencyjna była odłożona; 29.12.2026 właściciel potwierdził MIT dla własnego kodu.

# Raport uzupełniający 5.0 — 28 grudnia 2026

FreeCAD 1.0.0, Linux.

- Wszystkie 161 plików katalogu QFHStudio pobrano i zweryfikowano względem sum blobów Git bazy 4.0.
- Próba katalogu i brył: 9 modułów fabrycznych, warianty oraz przykład SDK.
- Nowe geometrie: 14 wariantów czterech modułów; pomiary objętości i przekrojów, drożność, ślepe otwory, odrzucanie czterech złych konfiguracji, eksport i ponowny odczyt STEP tulejki.
- Pięć nowych ustawień startowych zbudowano w freecadcmd: Yagi 2 m, 70 cm i Wi-Fi, Yagi krzyżowa 70 cm, Biquad Yagi Wi-Fi. Ujawniono ograniczenie obejm do Ø4–12 mm; poprawiono dobór dla 2 m i powtórzono próbę.
- Regresja montażu 4.0: 31/31 konfiguracji bez nowych kolizji powyżej 0,02 mm³, osie przewodników i klucz RF bez zmian względem pary porównawczej.
- Regresja jednostkowa: 46/46 testów katalogu, uruchomienia, instalatora, nośników i obliczeń; następnie 3/3 testy zapisu po poprawce migracji, w tym nowy test braku pól. 47 różnych testów, łącznie 49 uruchomień.
- Składnia 110 plików Python. Odtworzono instrukcję PDF 5.0 (15 stron).
- Brak fizycznych pomiarów RF, wydruków i pełnej kontroli GUI w FreeCAD 26.3 Flatpak.

# Raport uzupełniający 4.0 — 27 grudnia 2026

Środowisko: Linux, FreeCAD 1.0, Python 3.13, jądro CAD freecadcmd, bez prób fizycznych.

- 31 wariantów nowych złożeń: 21 wariantów Ø8 mm (obejmy, pokrywy i ich kombinacje) oraz 10 wariantów z prętami Ø4 i rurkami Ø12 mm. Wszystkie drukowane części poprawne, pojedyncze bryły. Porównano z odpowiadającym dotychczasowym wariantem: brak nowych kolizji powyżej 0,02 mm³ (pominięto giętki kabel i wkręty samogwintujące, jak w dotychczasowej próbie). Osie przewodników i klucz RF identyczne.
- Wykryto kolizję uszu obejmy Biquad Yagi z drutem przy Ø4 mm; poprawiono wycięcie rowków i powtórzono próby skrajne i cały zestaw 31.
- 21 poprzednich złożeń z kupnymi nośnikami i sześć konfiguracji niezależnych modułów nadal przechodzi próbę CAD.
- 17 wybranych testów jednostkowych 3.0 (katalog, RF, izolowane nośniki) poprawnie.
- Zapis FCStd Yagi z obejmami i uszczelką, ponowne otwarcie, kontrola danych i wyłączenia części kupnych z druku, 11 szczelnych STL, dwa poprawne pliki 3MF (osobno TPU), eksport STEP zakończony poprawnie.
- Instrukcję PDF odtworzono, zrzuty ekranów pochodzą z wcześniejszych wydań.
- Nie sprawdzono fizycznego zacisku rurek, nośności, zatrzasków, szczelności, VNA i pełnej regresji GUI FreeCAD 26.3. Wpływ dielektryków wciąż nie jest modelowany.

Próby uruchamia się skryptami testy/sprawdz_montaz_40.py i testy/sprawdz_zapis_40.py w freecadcmd (patrz testy/sprawdz_konstrukcje.py). Raport historyczny 3.0 i 2.1 poniżej.

---

# Raport uzupełniający 3.0 — 27 grudnia 2026

Próby tej wersji w Linux, FreeCAD 1.0, Python 3, bez pomiarów sprzętowych:
- 17 wybranych testów jednostkowych (katalog, metalowy nośnik, nowe pola i RF) zakończonych poprawnie.
- 21 kompletnych złożeń w jądrze FreeCAD: Yagi, Moxon, QQ, Delta, dipol, Biquad Yagi i Yagi krzyżowa, każde z prętem Ø4 oraz rurką Ø8/12. Poprawne bryły, rzeczywiste wydrążenie rurek i wyłączenie nośnika z listy części drukowanych.
- Sześć konfiguracji nowych modułów — kontrola przecięć brył (bez celowo ściskanej uszczelki); dodatkowo poprawne bryły pozostałych wariantów katalogowych, w tym otworów gniazda 2-śrubowego.
- Ponowna próba samodzielnego uruchomienia skryptu 21 złożeń w innym trybie uruchomienia FreeCAD zakończyła się kodem 1 bez diagnostyki; nie zastępuje udanej wcześniejszej próby. Nie zaliczono całego zestawu regresji ani testu na FreeCAD Flatpak 26.3.
- Opcjonalne strojenie na skończonym reflektorze: w przykładowym projekcie modelowe SWR 1,320 → 1,255, zysk 10,454 → 10,450 dBi. To wynik obliczeń, nie pomiar.
- Odtworzono PDF instrukcji; zrzuty ekranów pochodzą z wcześniejszego wydania.
- Brak prób wytrzymałości, szczelności, wydruku i pomiarów VNA; dielektryki pozostają poza modelem RF.

Poniższy raport historyczny dotyczy 2.1, nie jest powtórzeniem całej regresji w 3.0.

---

# Raport testów 2.1

27 grudnia 2026. Linux, FreeCAD 26.3.0, Python 3.12, PySide6, okno na wirtualnym ekranie.
**Wszystkie wyniki radiowe to symulacje. Nie wykonano żadnego pomiaru ani wydruku.**

## Pytanie: czy pręty w pętlach Biquad Yagi psują antenę

Wersja 2.0 nie liczyła metalowych prętów. Sprawdzono je na trzy sposoby przy 2400-2483,5 MHz, dla tych samych drutów:

| Układ | Silnik dodatku | NEC2 |
|---|---|---|
| bez prętów | SWR 1,62 | SWR 1,65 |
| 2 × M4 w środku pętli, prąd wzdłuż pręta | 1,62 | 1,65 |
| 2 × M4 w środku pętli, pełna powierzchnia z prądami wirowymi | +0,08 | +0,07 |
| te same pręty 6,3 mm wyżej | 2,46 | 2,32 |
| jeden pręt 10 mm nad środkiem ósemki | 3,67 | 3,23 |
| jeden pręt 25 mm nad środkiem ósemki | 2,29 | 2,20 |

- W środku pętli pole elektryczne wzdłuż pręta wynosi zero z dokładnością obliczeń. Zostaje mały wpływ grubości, który 2.1 liczy i wyrównuje wymiarami.
- Straty w stali: 0,007 dB przy 2,4 GHz i 0,018 dB przy 5,2 GHz.
- Ten sam test dla każdej anteny z nośnikiem wykazał dwa błędy opisane w CHANGELOG.md: metalowy profil pod ósemkami i pary prętów obok siebie.
- Kabel prowadzony wzdłuż nośnika zmienia SWR o najwyżej 0,03, a w QQ na 2,4 GHz do 0,3.

## Co sprawdzono

| Zakres | Test | Wynik |
|---|---|---|
| Teoria, metalowy nośnik wobec pełnej siatki, zapis, instalator, start środowiska, QFH, Wi-Fi | `python -m unittest discover -s testy` | 150 z 150 |
| Każda antena w każdym proponowanym paśmie, z nośnikiem w symulacji | `sprawdz_katalog.py` | 109 projektów, 0 błędów, w tych samych 6 co w 2.0 SWR przekracza cel |
| Każde złącze, miejsce, nośnik, materiał i gwint, zgodność nośnika w symulacji i w modelu | `sprawdz_konstrukcje.py` | 804 warianty, 0 błędów, 11 odmów z wyjaśnieniem |
| Projekty zapisane prawdziwą wersją 1.3 i 2.0 | `sprawdz_zapis.py`, `sprawdz_okno.py` | otwierają się i przebudowują |
| Projekt z 2.1 otwarty kodem 2.0 | ręcznie | czyta się i składa |
| Prawdziwe okno, sześć paneli, dokumentacja | `sprawdz_okno.py` | bez błędów |
| Paczka zainstalowana makrem, start środowiska | ręcznie | bez błędów |

Brył QFH, helis, gwintów i stacji w rurze nie sprawdzano ponownie, bo ich kod się nie zmienił. Ich wyniki są w raporcie 2.0.

## Czego nie sprawdzono

- Pomiarów, wydruków, wpływu plastiku, śrub i masztu.
- FreeCAD-a 1.0 i 1.1 z PySide2, Windowsa oraz twojego Flatpaka.

# Raport testów 2.0

27 grudnia 2026. Linux, FreeCAD 26.3.0, Python 3.12, PySide6, okno na wirtualnym ekranie.
**Wszystkie wyniki radiowe to symulacje. Nie wykonano żadnego pomiaru ani wydruku.**

## Co sprawdzono

| Zakres | Test | Wynik |
|---|---|---|
| Teoria wobec literatury, dopasowanie, zapis, QFH, Wi-Fi, złącza, instalator, start środowiska | `python -m unittest discover -s testy` | 144 z 144 |
| Każda antena w każdym proponowanym paśmie: strojenie, bryły, kolizje, pole druku 220 mm, zapis i odczyt | `sprawdz_katalog.py` | 109 projektów, 0 błędów, w 6 SWR przekracza cel |
| Każdy rodzaj złącza, miejsce i nośnik w kilku pasmach | `sprawdz_konstrukcje.py` | 642 warianty, 0 błędów, 9 odmów z wyjaśnieniem |
| Bryły QFH, helis, spiral, podstaw, osłon i gwintów | `bryly_freecad.py` | 0 błędów |
| Złącze Studio, przejściówki, eksport, stacja | `bryly_montazu_freecad.py` | 1209 sprawdzeń, 0 błędów |
| Stacja BS w rurze | `bryly_rury_freecad.py` | 304 z 304 |
| Gniazda QFH, helisy i Wi-Fi | `sprawdz_gniazda.py` | bez błędów |
| Zapis FCStd i pięć grup oraz sześć anten zapisanych prawdziwą wersją 1.3 | `sprawdz_zapis.py` | otwierają się, objętości wydruków bez zmian |
| Moduły API 1, gabaryty, Bluetooth, odbicie lustrzane | `sprawdz_modele.py`, `sprawdz_gabaryty.py`, `sprawdz_bluetooth.py`, `sprawdz_odbicie.py` | bez błędów |
| Prawdziwe okno: 158 wyborów w katalogu, dymek na każdej kontrolce, złącze, dokumentacja, pliki 1.3, sześć kart naraz | `sprawdz_okno.py` | bez błędów |
| Paczka zainstalowana makrem na miejsce 1.3, start środowiska, menu, wszystkie panele | ręcznie | bez błędów |

Dziewięć odmów to połączenia, których nie da się wykonać, na przykład wtyk N w za cienkiej rurze masztu. Program podaje wtedy, co zmienić.

## Gdzie cel SWR 2 nie jest spełniony

Panel mówi to wprost i zostawia decyzję tobie. W środku pasma wszystkie mają SWR poniżej 1,5.

| Pasmo | Antena | SWR na brzegu |
|---|---|---|
| 80 m | dipol, Delta Loop | 3,23 i 2,94 |
| Lotnictwo VHF | dipol, GP | 2,63 i 2,47 |
| 49 m | dipol | 2,14 |
| 10 m | dipol | 2,09 |

Te pasma są szersze, niż jeden drut potrafi objąć. Zawęź zakres do części, której używasz.

## Czego nie sprawdzono

- Pomiarów SWR, zysku i polaryzacji. Wydruków i pasowania. Wytrzymałości i szczelności.
- Wpływu plastiku, masztu i kabla na strojenie.
- FreeCAD-a 1.0 i 1.1 z PySide2, Windowsa oraz twojego Flatpaka. Kod ma dla nich osobne gałęzie, ale bez próby.
- Współpracy z prawdziwym Enclosure Studio.
- W Yagi zasilanej przez dwa kable 75 Ω reaktancja wibratora zależy od gęstości siatki. Panel ostrzega o tym i każe zostawić zapas na wibratorze.

# Raport testów 1.3

Delta Loop ma narożniki z otworami na odciągi. Wzorniki Biquad Yagi i Double Biquad przeliczają wymiary. QQ ma regulowaną ściankę, wzmocnienia i opcję M3 dla drukowanej ramki. Stare grupy zachowują geometrię do przebudowy. Przed przebudową sprawdź ustawienia. W starszej wersji nowe parametry nie sterują przebudową.

Sprawdzono w FreeCAD 1.0 geometrię katalogu oraz przypadki 1296 MHz, w tym przelot i przestrzeń pod podkładki Ø7 mm dla rury i profilu 12 mm. Nie sprawdzono fizycznego wykonania, wytrzymałości, strojenia ani pracy z FreeCAD 26.3 Flatpak.

# Raport testów 1.2

Zmiany dotyczą opisów pasma, gabarytów i kontroli pola drukarki. Testy na Linux, FreeCAD 1.0.0 i PySide2 poza ekranem.

Sprawdzono 36 pozycji katalogu, przejście na zakres własny, QFH Bluetooth ze skrzydłami i dwoma szablonami, ponowny odczyt oznaczenia Bluetooth w FCStd, wymiary trzech części w porównaniu z siatką eksportu (różnice poniżej 0,25 mm), obrót 90°, przekroczenie wysokości oraz dokowanie i obsługę paneli.

Nie sprawdzono w rzeczywistym oknie FreeCAD 26.3 Flatpak i PySide6, na drukarce ani w pomiarach RF. Obrys QFH jest przybliżeniem na podstawie siatki. W starszych plikach bez oznaczeń nie można odróżnić Wi-Fi od Bluetooth na podstawie częstotliwości. Poprzednie raporty poniżej.

# Raport testów 1.1

Poprawka paneli i przełączania anten. Linux, FreeCAD 1.0.0 i PySide2.

- sprawdz_dokowanie.py • okno Qt z panelami Model i Zadania, prawa kolumna od góry, przejście RTK → Bluetooth po zakończeniu zadania, kliknięcie przycisku z przechwyceniem wywołania obliczeń, dostępność przy trzech wysokościach, ukrycie paneli. Test nie uruchamia symulacji RF.
- sprawdz_bluetooth.py • osobny test w freecadcmd, budowa QFH Bluetooth 2400–2483,5 MHz i odczyt parametrów z dokumentu, kontrola poprawności bryły bez strojenia.
- sprawdz_panel.py • uruchomienie paneli, biquad, Wi-Fi QFH, dwupasmowe RTK i zachowanie parametrów QQ.
- Aktualizacja 1.0 do 1.1 w tymczasowym katalogu, kontrola kopii i porównanie plików po instalacji.

Brak weryfikacji pełnego GUI FreeCAD 26.3 Flatpak i PySide6, strojenia, wydruku i pomiarów. Wyniki poniżej dotyczą poprzedniego wydania.

# Raport testów 1.0

## Co zmieniono

Nowe wejście do programu, katalog częstotliwości, 13 modułów, własne profile, podpowiedzi, schematy, dopasowanie, wydruki, API 1, dwa szablony. Naprawiono także tworzenie PDF pod Qt 5 i utratę obrotu przy odbiciu lustrzanym.

## Co sprawdzono

Linux, FreeCAD 1.0.0, PySide2 w trybie pozaekranowym. Testy brył należy uruchamiać poleceniem freecadcmd. Próba wykonania starych testów zwykłym interpreterem z importem Part kończyła się awarią w makeCompound. Program konsolowy FreeCAD wykonał tę operację prawidłowo.

- testy/sprawdz_modele.py • 17 przypadków z 13 modułów, poprawność brył i kolizje między wydrukami a resztą modelu. QQ dla 145, 435 i 2442 MHz. Yagi dla 144, 435 i 2442 MHz. Dla wzorca 144 MHz sprawdzono 475,3 mm na ramię. Oba szablony SDK wygenerowały poprawne kształty.
- testy/sprawdz_zapis.py • QQ 435 MHz, utworzenie dokumentu, zapis i odczyt FCStd, przebudowa grupy, liczba i szczelność STL, poprawność obu plików SVG. Brak drutu w STL.
- testy/sprawdz_panel.py • uruchomienie katalogu i pięciu edytorów, przekazanie pasma Wi-Fi do QFH, biquad, RTK z dwoma pasmami, zmiana częstotliwości z zachowaniem średnicy.
- testy/test_katalogu.py • sześć testów obejmujących wersję, wykrywanie, izolację błędnego opisu, instalację i aktualizację, zgodę na Python oraz odrzucanie ścieżek spoza katalogu. Naprawiono rozpoznawanie katalogu tymczasowego jako zainstalowanego modułu.
- Wybrany zestaw testów katalogu, instalatora, rejestru, montażu, rury, uchwytów i kontrolek • 48 zaliczonych, 6 pominiętych z braku QtTest. Testy stacji rurowej 304/304.
- W starszym teście helis lewoskrętnych dwie płyty nakładały się. Przed poprawką wspólna objętość płyt helisy jednoramiennej wynosiła 21 500 mm³. Po poprawce testy/sprawdz_odbicie.py wykazał 0 mm³ dla par płyt i stopy w trzech przypadkach, w tym helisy stożkowej i czteroramiennej. Nie zaliczono całego dawnego pakietu na podstawie tych prób.
- Zbudowano instrukcję PDF, sprawdzono odczyt tekstu, obejrzano układ stron i zrzuty paneli.

## Czego nie potwierdzono

Nie zakończono pełnego zestawu długich testów strojenia, montażu i geometrii na końcowym kodzie. Brak prób w pełnym oknie FreeCAD 1.1.3, PySide6, Windows i Flatpak oraz odczytu wszystkich archiwalnych FCStd. Nie sprawdzono fizycznego pasowania, druku, wytrzymałości, szczelności, działania RF ani zgodności dowolnych modułów zewnętrznych. Nie ma izolacji procesu Pythona. Obliczenia nowych modeli mechanicznych odbywają się w wątku GUI i mogą blokować okno. Przed drukiem sprawdź luzy, miejsce na przewody i ułożenie części. Przed nadawaniem dokonaj pomiaru dopasowania.

## Wyniki historyczne

# Raport testów, 0.3.3-beta.1 (26 grudnia 2026)

Środowisko: FreeCAD 26.3.0, Python 3.14, PySide6, Linux (Ubuntu 24.04), ekran wirtualny.
**Wszystkie wyniki radiowe to symulacje. Nie wykonano żadnego pomiaru ani wydruku.** Żaden test nie został pominięty.

| Zakres | Wynik |
|---|---|
| Testy jednostkowe: obliczenia, złącze, Wi-Fi, druty, rysunki, uchwyty, instalator, kontrolki (`python -m unittest discover -s testy`) | 115 z 115 |
| Bryły z poprzednich wersji (`testy/bryly_freecad.py`) | 345 z 345 |
| Złącze, przejściówki, znaki ramion, kanały, eksport, stacja (`testy/bryly_montazu_freecad.py`) | 178 z 178 |
| Uchwyty SMA: 6 złączy, 5 konstrukcji, 3 wkręty, płytki, pochylenie | 840 z 840 |
| Anteny Wi-Fi z trzema mocowaniami, z osłoną i bez | 80 z 80 |
| Osłony: 3 kształty, 4 mocowania, QFH i helisa LHCP nad reflektorem | 111 z 111 |
| Stacja BS w rurze (`testy/bryly_rury_freecad.py`): 9 zestawów wymiarów, wsuwanie sanek, podparcie płytek, ostrołuk, złożenie, eksport, zapis, zmiana i zdejmowanie anten | 304 z 304 |
| Projekty z 0.1.0 (dwa), 0.2.0 i 0.3.1 (cztery) po otwarciu i przebudowie | objętości bez zmian |
| Paczka ZIP zainstalowana makrem w czystym profilu: budowa stacji BS, zmiana rury i anteny, cofanie, błędne dane, eksport, zapis i odczyt | przeszło |

## Co mierzą testy brył
- Jedna poprawna bryła, szczelna siatka, objętość siatki zgodna z bryłą.
- Kolizje między wszystkimi częściami oraz z drutem, złączem i przewodem.
- Luz gwintu mierzony od osi: G 1/2 i G 3/4 po skręceniu mają 0,300 mm. Po przesunięciu o pół skoku zwoje wchodzą w siebie,
  więc gwint trzyma.
- Złącze SMA pociągnięte do przodu, wepchnięte, uniesione, przesunięte w bok i obrócone o 15° trafia na plastik.
- Uszczelki z TPU są celowo za grube: ścisk uszczelki osłony wynosi 15%, uszczelki rury 25%.
- Pliki 3MF nie zawierają metalu ani z przycisku, ani z polecenia FreeCAD-a.

## Stacja BS: obie anteny razem
Wspólny model obu anten, z obrysami płytek i przewodem GNSS jako biernymi drutami, bez plastiku i masztu.

| Układ | GNSS w zenicie, 1176 / 1575 / 1602 MHz [dBic] | SWR | Izolacja 2,4 GHz | SWR Wi-Fi |
|---|---|---|---|---|
| Same anteny | 2,1 / 3,1 / 3,1 | 1,2 / 1,2 / 1,5 | 42-45 dB | 1,02 |
| Z płytkami i przewodem | 2,0 / 3,0 / 3,1 | 1,2 / 1,2 / 1,5 | 42-45 dB | 1,02 |

SWR Wi-Fi dotyczy 2441,75 MHz; w całym paśmie do 1,10. Wymiary płytek pochodzą ze zdjęć i pomiarów użytkownika, nie z dokumentacji producenta.

## Anteny Wi-Fi
Porównanie z NEC2 (nec2c), 2440 MHz, wymiary startowe przed strojeniem, te same druty.

| Antena | Z dodatek [Ω] | Z NEC2 [Ω] | Zysk dodatek / NEC2 [dBi] |
|---|---|---|---|
| Monopol | 44-j9 | 46-j5 | 1,8 / 1,8 |
| Dipol tulejowy | 94-j15 | 94-j12 | 2,5 / 2,9 |
| Biquad | 49-j11 | 44-j10 | 10,3 / 10,8 |
| Kolinearna | 233-j38 | 236-j49 | 4,1 / 4,1 |

Dla dipola i biquadu bilans mocy NEC2 jest zawyżony o 9% i 13%, co tłumaczy różnicę zysku.

Po strojeniu, 2400-2483,5 MHz, najgorsza wartość w paśmie:

| Antena | SWR | SWR z kablem 0,5-1,25 λ | Zysk realizowany [dBi] | Zmiana odbicia po zagęszczeniu |
|---|---|---|---|---|
| Monopol | 1,16 | do 1,53 | 1,8 | poniżej 0,06 |
| Dipol tulejowy | 1,26 | do 1,52 | 1,4 | poniżej 0,06 |
| Biquad | 1,28 | nie dotyczy | 10,2, reflektor nieskończony | poniżej 0,06 |
| Kolinearna | 1,97 | do 2,05 | 3,5 | poniżej 0,06 |

Kolinearna spełnia cel SWR 2 na styk, a z kablem lekko go przekracza.

## Długości drutów
Wzór i sumowanie gęstych punktów krzywej różnią się o mniej niż 0,001 mm dla klasycznej QFH i anteny Keena, a dla helis
i spiral o mniej niż 0,2%.

## L5 w klasycznej QFH
Tabele i wnioski są w docs/AUDYT_RF.md.

## Porównanie z NEC2 (nec2c 1.3.1): helisy i spirale
Ta sama siatka i te same wejścia. Reflektor: nieskończona idealna masa. Wymiary domyślne, bez strojenia.

| Antena | f [MHz] | Z dodatek [Ω] | Z NEC2 [Ω] | RHCP dodatek / NEC2 [dBic] | LHCP dodatek / NEC2 [dBic] |
|---|---|---|---|---|---|
| Helisa, 6 zwojów | 1559 | 154-j57 | 153-j59 | 9,9 / 9,9 | -12,0 / -12,0 |
| Helisa, 6 zwojów | 1610 | 144-j59 | 142-j60 | 10,2 / 10,2 | -13,5 / -13,4 |
| Helisa, 4 ramiona, 1 zwój | 1584,5 | 120-j96 | 119-j94 | 8,1 / 8,0 | poniżej -80 |
| Helisa stożkowa 0,7, 4 zwoje | 1584,5 | 148-j52 | 148-j54 | 8,5 / 8,4 | -17,9 / -18,0 |
| Spirala, 2 ramiona, bez reflektora | 1176 | 502+j112 | 498+j88 | 3,0 / 3,1 | -4,4 / -4,4 |
| Spirala, 2 ramiona, bez reflektora | 1575 | 427+j1 | 415-j13 | 4,2 / 4,2 | -14,7 / -14,6 |
| Spirala, 4 ramiona, reflektor | 1176 | 258+j156 | 265+j165 | 8,7 / 8,8 | -29,7 / -29,7 |
| Spirala, 4 ramiona, reflektor | 1575 | 482-j79 | 460-j82 | 7,9 / 8,0 | -29,6 / -29,3 |
| Spirala logarytmiczna, 2 ramiona | 1387 | 426+j266 | 450+j242 | 2,0 / 2,2 | -1,4 / -1,3 |

Helisy liczono drutem 1,5 mm, spirale 0,5 mm. Przy grubszym drucie spiral NEC2 podawał o ok. 0,7 dB więcej zysku,
ale jego własny bilans mocy był wtedy zawyżony o 15-20%. Bilans mocy dodatku zgadza się w testach do 3%.

## Anteny po strojeniu
Drut 1,784 mm, cele: SWR 2, AR 3 dB. Najgorsza wartość w paśmie, z gęstego skanu. Siatka zbieżna w każdym wierszu.

| Antena i pasmo [MHz] | Odniesienie | SWR | AR [dB] | Zysk realizowany [dBic] |
|---|---|---|---|---|
| QFH, L5 i L1 w dwóch oknach | 50 Ω | 1,65 | 2,9 | 1,9 |
| Helisa, 6 zwojów, 1559-1610 | 140 Ω | 1,24 | 1,4 | 11,8 |
| Helisa, 6 zwojów, 1215-1610 | 140 Ω | 1,46 | 2,9 | 9,9 |
| Helisa, 4 ramiona, 1 zwój, 1559-1610 | 140 Ω | 1,13 | 0,0 | 8,5 |
| Spirala, 4 ramiona, reflektor, 1164-1610 | 200 Ω | 1,46 | 1,0 | 6,8 |
| Spirala, 2 ramiona, bez reflektora, 1164-1610 | 200 Ω | 1,21 | 2,6 | 3,8 |
| Spirala, 2 ramiona, reflektor, 1164-1610 | 200 Ω | 1,26 | **4,9** | 6,9 |

Dwuramienna spirala nad reflektorem nie spełnia celu AR w całym paśmie GNSS i program tak ją ocenia.
AR 0,0 dB dla czterech ramion wynika z założenia idealnego fazowania; prawdziwy przesuwnik go pogorszy.

## Antena Keena
Drut 3,7 mm, 1600 MHz, ramię 0,75 fali, SWR 1,5 względem oporu w rezonansie. Pasmo w procentach.

| H/λ | Publikacja | 0.2.0 | 0.3.0 |
|---|---|---|---|
| 0,30 | 20,5 | 20,6 | 20,3 |
| 0,35 | 17,1 | 18,4 | 17,3 |
| 0,40 | 14,1 | 14,9 | 14,2 |
| 0,45 | 11,6 | 11,8 | 11,4 |
| 0,50 | 8,8 | 9,2 | 8,6 |
| 0,55 | 6,7 | 6,6 | 6,4 |

Zgodność poprawiła się po zagęszczeniu siatki. Dla H/λ = 0,25 model nie znalazł rezonansu, więc wiersza nie porównano.

## Klasyczna QFH
Porównanie z NEC2 dla klasycznej QFH wykonano w 0.2.0 i jej siatka się nie zmieniła. Pilnuje tego test `Symulacja.test_zgodnosc_z_nec2`.

## Niesprawdzone
- **Współpraca z prawdziwym Enclosure Studio**: gniazdo wykonywano w obudowach testowych, także z kilku brył i ustawionych na skos.
- Pomiary: SWR, AR, zysk, charakterystyka, odbiór GNSS, C/N0, RSSI, wpływ Wi-Fi na GNSS.
- Wydruk i pasowanie: gwinty, bagnet, zatrzaski, uszczelki, uchwyty SMA, wkręty 2,7 i 3 mm. Druk bez podpór w slicerze.
- Windows, Linux Mint, AppImage, Flatpak oraz FreeCAD 1.0 i 1.1. Instalator próbowano tylko na Linuksie.
- Wpływ plastiku, osłony, śrub i skończonego reflektora; openEMS nie był dostępny.
- Szczelność; projekt nie gwarantuje klasy IP.

## Uzupełnienie publikacyjne 29.12.2026

Własny kod: MIT. Panel ustawień automatycznie przyjmuje czytelny rozmiar po otwarciu, z zachowaniem innych doków. W teście Qt poza FreeCAD panel osiągnął 461 × 900 pikseli; pełna próba w FreeCAD pozostaje do wykonania.
