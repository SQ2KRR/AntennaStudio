# Stan projektu, 4.0

Nowe pola mechaniczne: obejmy_n (wsuwane/dzielone) i pokrycie_w (wkrety/tpu/zatrzask). Brak wpływu na klucz RF. Nosnik.Plan utrzymuje położenie przewodów, bryly.Skrzynka tworzy alternatywne pokrywy, montaz._obejma_elementu rozdziela korpus wybranych rodzin. W projekcie starszym brak pól oznacza dotychczasowe mocowania. Eksport 3MF rozdziela TPU według nazwy części. Nie zmieniono formatu SILNIK=2.

Następne kroki: dzielone piasty QQ i Delta, dwa gładkie nośniki w automatycznych złożeniach, obejmy masztu i kołnierze bez punktowego docisku, pomiary wytrzymałości i VNA, model dielektryków oraz niezależna weryfikacja RF. Samodzielne moduły API 1 zachowano. Nie deklarować szczelności ani wytrzymałości bez prób.

# Stan projektu, 3.0

Nowe moduły API 1 w biblioteki/wsporniki/uchwyt_elementu i puszka_wibratora; w qfh_studio/konstrukcje/nosnik.py nowe opcje izolacyjne. Zachowane klasy i czytnik danych 2.x; nie usuwać dawnych ustawień. Wersja 2.x nie zna nowych wartości pól.

Testy: test_nosnikow_30.py, sprawdz_nosniki_izolacyjne.py, sprawdz_modele.py. Najpierw wydrukować próbkę uchwytu i pokrywy, potem pomiar VNA. Dalsza praca: włączenie wariantów obejm i pokryw do automatycznego złożenia anten, pełna geometria metalowa dla wszystkich rodzin, model dielektryków i niezależna weryfikacja openEMS. Nie przedstawiać tych zadań jako wykonanych.

# Stan projektu, 2.1

## Układ
| Miejsce | Rola | Zależności |
|---|---|---|
| `package.xml`, `program.py` | jedyne źródło nazwy i wersji | brak |
| `konstrukcje/` | anteny: wzory (`pretowe`, `petlowe`), symulacja (`rf`), dobór (`rodzina`), złącza, pola formularza, teoria, opisy, wykaz | numpy |
| `konstrukcje/nosnik.py`, `walce.py` | położenie nośnika wspólne dla symulacji i brył, wpływ metalu na antenę | numpy |
| `konstrukcje/bryly.py`, `montaz.py`, `widok.py`, `rysunki.py` | części, złożenie, rzuty, arkusze SVG | Part |
| `studio.py` | panel główny | PySide, FreeCAD |
| `formularz.py`, `karty_projektu.py`, `okno_teorii.py`, `karta_biblioteki.py`, `pomoc.py` | elementy panelu i dymki | PySide |
| `projekt_modulu.py`, `dokumentacja.py` | zapis w FCStd, eksport, komplet plików | FreeCAD, PySide |
| `obliczenia.py`, `symulacja.py`, `strojenie.py`, `wifi.py`, `druty.py`, `raport*.py` | QFH, helisa, Wi-Fi: wymiary, metoda momentów, raporty | numpy |
| `panel.py`, `panel_wifi.py`, `panel_mechaniki.py`, `teoria_edytorow.py`, `rysunki_edytorow.py` | edytory tych anten | PySide |
| `mechanika.py`, `geometria*.py`, `obiekty*.py` | podstawy, osłony, bryły i obiekty tych anten | Part, FreeCAD |
| `montaz/` | wspólne złącze dla dodatku do obudów | definicja: brak; bryły: Part |
| `uchwyty.py`, `rura.py`, `gniazdo.py` i ich panele | uchwyty SMA, stacja w rurze, gniazdo w obudowie | Part, FreeCAD |
| `katalog.py`, `warsztat.py` | pasma, moduły API 1, obejma, krzyżak, izolator | Part |

Droga danych: formularz → `konstrukcje.uzupelnij` → `Rodzina.dostroj` → `konstrukcje.zloz` → `projekt_modulu` i `rysunki`.

## Zasady, których trzeba pilnować
- Antena trafia na listę tylko wtedy, gdy ma teorię ze źródłem, zasilanie, złącze, uchwyty i rysunki. Inaczej jej nie dodajemy.
- `montaz/` nie importuje niczego spoza siebie.
- Metalowy nośnik stoi tylko w płaszczyźnie symetrii, w której nie ma pola wzdłuż niego. Jego położenie liczy wyłącznie `nosnik.py`. Pilnuje tego test `MetalowyNosnik`.
- Metal i części kupne to `App::FeaturePython` z kształtem w polu `Podglad`. Dzięki temu nie trafią do druku. Nie zmieniaj tego pola na `Shape`.
- Nazwy klas, poleceń i pól zapisanych w FCStd zostają. Zmiana wymaga migracji w `konstrukcje/zapis.py` albo `obiekty.py`.
- Rysunki i symulacja biorą geometrię z tych samych przewodów. Nie rysuj wymiaru, którego nie ma w modelu.
- Gwint dławika wycina się po scaleniu ścian. W odwrotnej kolejności FreeCAD nie umie dalej ciąć bryły.

## Czego brakuje
- Pomiarów. Żadna antena z 2.x nie została zmierzona ani wydrukowana.
- Wpływu plastiku na rezonans. Jest tylko ręczna **Skala wykonania**.
- Skończonego reflektora helisy.
- Próby z prawdziwym Enclosure Studio: złącze sprawdzono na obudowach testowych.

## Następne kroki
1. Wydruk jednego uchwytu i próbki złącza, korekta luzów.
2. NanoVNA: jedna Yagi albo biquad, jedna QFH. To pierwsza prawdziwa kalibracja.
3. Próba A/B dla L5 według docs/AUDYT_RF.md.

# Historia

# Stan projektu, 1.3

Delta Loop ma narożniki z otworami na odciągi. Wzorniki Biquad Yagi i Double Biquad przeliczają wymiary. QQ ma regulowaną ściankę, wzmocnienia i opcję M3 dla drukowanej ramki. Stare grupy zachowują geometrię do przebudowy. Przed przebudową sprawdź ustawienia. W starszej wersji nowe parametry nie sterują przebudową.

Sprawdzono w FreeCAD 1.0 geometrię katalogu oraz przypadki 1296 MHz, w tym przelot i przestrzeń pod podkładki Ø7 mm dla rury i profilu 12 mm. Nie sprawdzono fizycznego wykonania, wytrzymałości, strojenia ani pracy z FreeCAD 26.3 Flatpak.

# Stan projektu, 1.2

Opisy pasm w informacje.py, pomiar modeli i porównanie wymiarów w gabaryty.py. Zachowano zgodność FCStd dzięki opcjonalnym polom ZastosowanieAS i PasmoAS.
Wejście przez studio.py. Dane modułów w biblioteki, odczyt i instalacja przez katalog.py. Bryły w warsztat.py, utrwalenie przez projekt_modulu.py. Zasady rozbudowy i ograniczenia zebrano w SDK. Zachowano obiekty i format wcześniejszych edytorów. Pozostaje weryfikacja wydruków i RF oraz migracja dawnych edytorów do API modułów.
