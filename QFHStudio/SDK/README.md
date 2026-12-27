# Rozbudowa Generatora Anten

Są dwie drogi. **Moduł API 1** dodaje część mechaniczną: wspornik, obejmę, izolator. **Podklasa `Rodzina`** dodaje antenę, bo ta potrzebuje symulacji, zasilania i rysunków.

## Nowa antena

1. W `qfh_studio/konstrukcje/pretowe.py` albo `petlowe.py` napisz podklasę `Rodzina`. Podaj `KLUCZ`, `NAZWA`, `OPIS`, `ZAKRES`, `PASMO`, `ZALOZENIA`, `MIEJSCA` złącza i `DOPASOWANIA`.
2. Metoda `wzory(p)` zwraca listę `Wzor`: symbol, wzór, podstawienie, wartość, klucz źródła. Źródło dopisz do `ZRODLA` w `podstawy.py`. Z tej listy powstaje okno teorii.
3. Metoda `przewody(p, w)` zwraca listę `Przewod`. Te same osie liczy symulacja, rysują rysunki i wycina druk.
4. `STROJONE` wymienia wymiary, które wolno poprawić, z granicami krotności. Im mniej, tym bliżej literatury.
5. Ustaw `UKLAD_NOSNIKA`. Metal może leżeć tylko tam, gdzie nie ma pola wzdłuż niego: sprawdza to test `test_nie_ma_pola_wzdluz_nosnika`, dopisz do niego nową antenę.
6. Dopisz klasę do `RODZINY` w `konstrukcje/__init__.py`, a w `montaz.py` funkcję `buduj_…`, która składa uchwyty, nośnik, gniazdo i kabel.
7. Zdania o podłączeniu i składaniu dopisz w `opisy.py`.
8. Uruchom `KONSTRUKCJE=klucz` z `testy/sprawdz_konstrukcje.py` i `testy/sprawdz_katalog.py`. Porównaj wynik z niezależnym programem albo publikacją i zapisz to w `ZRODLA.md`.

Rysunki, wykaz, eksport, dokumentacja, złącza i maszt są wspólne. Nie trzeba ich pisać.

## Moduł API 1

Skopiuj SZABLON_WSPORNIKA. Nadaj unikalne id. W katalogu przykładu uruchom polecenie `zip -j ../modul.zip manifest.json model.py`. W Bibliotece użyj instalatora ZIP. Aktualizacja zastępuje pakiet o tym samym id, dlatego zachowaj własną kopię. Ręczna instalacja wymaga struktury <katalog pokazany w Bibliotece>/<kategoria>/<id>/manifest.json. Nie dodawaj pakietów do katalogu Mod/QFHStudio przy zwykłej instalacji.

### Manifest

JSON w UTF-8. Pola obowiązkowe pokazuje przykład. Id zawiera 2–49 znaków a–z, 0–9 i podkreślenie, zaczyna się literą. Wersja modułu jest niezależna od wydania programu. Nie używaj id wbudowanych. Parametry mają postać [etykieta, jednostka, minimum, maksimum, domyślna, podpowiedź]. „szt.” oznacza liczbę całkowitą, przy granicach 0 i 1 przełącznik. Zachowaj klucze i zakresy starszych parametrów. Nowe pola muszą mieć sensowną wartość domyślną. Kategorie na dysku porządkują źródła, nie ograniczają częstotliwości.

### Geometria

Ustaw silnik na python. Silniki obejma, krzyzak i izolator pozwalają zrobić odmianę wbudowanej części samym manifestem, z kompletem jej kluczy. Moduły anten z wersji 1.x (silniki yagi, quad i inne) są odrzucane z wyjaśnieniem, bo nie mają zasilania ani teorii. Zaimplementuj funkcję buduj(p) w model.py. Słownik zawiera zadeklarowane parametry oraz f w MHz, vf jako ułamek i linia oraz opor w omach. Zwróć parę (części, opis). Części są listą trójek (nazwa, bryła Part, do_druku). Opis jest listą napisów. Wpis True oznacza dokładnie jedną poprawną bryłę do druku. Metal, przewody i gotowe profile zawsze False. X wzdłuż boomu, Y wzdłuż wibratora, Z do góry. Jednostki długości to mm. Dla parametrów x, y, z program sprawdza obwiednię części względem wymiarów stołu i wysokości.

Nie modyfikuj dokumentu, okien ani plików z funkcji buduj. Nie stosuj sieci. Sprawdź granice przed wykonaniem kosztownych operacji. Przy niepoprawnych danych zgłoś ValueError z konkretną poradą. Kod Pythona działa z uprawnieniami FreeCAD. Instaluj wyłącznie przejrzane, zaufane moduły. Obsługa wyjątków nie izoluje błędów natywnego jądra CAD. ZIP do 2 MB, pliki w korzeniu, dopuszczalne dodatkowo README.md i test_model.py. Testy nie są wykonywane przy instalacji.

## Przekazanie innemu AI

Przekaż AGENTS.md, katalog SDK i manifest najbliższego modelu. Dla modułu poproś o sam jego katalog z testem, bez zmian rdzenia. Wymagaj źródeł i obliczeń niezależnych od implementacji. Uruchom test_model.py w środowisku FreeCAD. Porównaj skrajne nastawy i przykład referencyjny. Wzorcowy test brył zawiera testy/sprawdz_modele.py. Moduł API 1 nie ma symulacji, dlatego nie nadaje się na antenę.
