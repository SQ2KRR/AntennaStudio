# Stan projektu, 0.3.3-beta.1

## Pliki
| Plik | Rola | Zależności |
|---|---|---|
| `obliczenia.py`, `krzywe.py` | parametry i wymiary QFH, helis, spiral | numpy |
| `symulacja.py`, `strojenie.py` | metoda momentów, dobór wymiarów | numpy |
| `wifi.py` | anteny Wi-Fi: siatki, strojenie, wyniki | numpy |
| `druty.py`, `rysunki.py` | wykaz drutów, widoki, rozwinięcie, schematy SVG | numpy |
| `raport.py`, `raport_wifi.py`, `rejestr.py` | oceny, CSV, JSON, instrukcja, źródła wzorów | numpy |
| `dokument.py`, `pliki.py` | PDF, PNG i komplet plików raportu | PySide |
| `montaz/` | **wspólny pakiet złącza**: definicja JSON, gwinty, bryły obu stron | definicja: brak; bryły: Part |
| `geometria*.py`, `mechanika.py` | szkielety, reflektory, podstawy, osłony | Part |
| `uchwyty.py`, `geometria_uchwytow.py` | uchwyty SMA i kanały na przewód | Part |
| `rura.py`, `geometria_rury.py`, `obiekty_rury.py` | stacja w rurze: wymiary i płytki, bryły, obiekty z eksportem | `rura`: brak; reszta: FreeCAD |
| `obiekty.py`, `obiekty_wifi.py`, `obiekty_uchwytow.py`, `gniazdo.py` | zapis w FCStd, części, eksport, gniazdo i stacja | FreeCAD |
| `panel_bazowy.py`, `panel*.py`, `widzety.py`, `wykresy.py` | interfejs | PySide |

## Zasady, których trzeba pilnować
- `montaz/` nie importuje niczego spoza siebie, bo ma być skopiowany do Enclosure Studio.
- Metal, złącza i przewody to `App::FeaturePython` z kształtem w polu `Podglad`. Dzięki temu FreeCAD nie potrafi ich
  wyeksportować do druku. Nie zmieniaj tego pola na `Shape`.
- Nazwy szkieletów, topologii, pól `Mechanika`, `AntenaWifi`, `Uchwyt` i `Kanal` trafiają do FCStd. Zmiana nazwy wymaga migracji.
- Zmiana wymiarów pochodnych złącza wymaga nowej wersji formatu.
- Schemat (`rysunki.py`) i siatka symulacji muszą używać tej samej kolejności ramion.

- Rura trzyma odnośniki do anten, a antena na rurze ma właściwość `Miejsce`. Po każdej przebudowie anteny `obiekty_rury.ustaw_anteny`
  dosuwa jej głowicę do końca rury.
- Gwint dławika wycina się po scaleniu ścian. W odwrotnej kolejności bryła jest poprawna, ale FreeCAD nie umie jej dalej ciąć.

## Wymagania pakietu V2
| Wymaganie | Stan |
|---|---|
| Audyt RF, L5, bibliografia, A/B, seria długości | gotowe; przyczyna opisana warunkowo, bez pomiaru |
| Długości z krzywych, cięcie, gięcia, widoki, schemat, PDF, SVG, PNG, CSV | gotowe |
| Blokada „gotowe elektrycznie” bez układu fazującego | gotowa |
| Osłony: walec, kopuła, stożek; cztery mocowania | gotowe; samej osłony nie da się podzielić na segmenty |
| Uszczelka labiryntowa | brak; jest TPU, O-ring i sznur |
| Uchwyty SMA, trzy wkręty, blokada, próbka, edycja | gotowe; wymiary złączy krawędziowych trzeba zmierzyć |
| Kanał: punkty, łuki, pokrywa, automat | gotowe; automat szuka tylko w jednej płaszczyźnie, z dwoma załamaniami |
| Tryb prosty, podpowiedzi, postęp, przerywanie | gotowe |
| Instalator | gotowy; próbowany tylko na Linuksie |
| Wspólne złącze i gniazdo w obudowie | gotowe na obudowach testowych |
| **Współpraca z prawdziwym Enclosure Studio** | **niezweryfikowana**: brak jego kodu w pakiecie |
| Wi-Fi: cztery anteny | gotowe w modelu, bez pomiarów |
| Szerokopasmowa QFH z elementami pasożytniczymi | brak zweryfikowanego modelu; zamiast nich QFH z dwoma oknami i spirala |
| Porównanie z openEMS | niewykonane; solvera nie było |

## Świadomie pominięte
Taśmy na dielektryku (Mo 2016, Wang 2018), skończony reflektor, środek fazowy, projekt dipleksera, symetryzatora i układu fazującego.
Powód jest ten sam: brak modelu, który dałoby się tu sprawdzić.

## Następne kroki
0. Stacja BS: próbka dławika, sanki z prawdziwymi płytkami, potem SWR obu anten bez osłony i w osłonie.
1. Próbka złącza G 1/2 i próbka pasowania SMA z twojej drukarki; poprawić luzy.
2. Pomiar NanoVNA jednej QFH i jednego monopolu, bez osłony i z osłoną. To pierwsza prawdziwa kalibracja.
3. Próba A/B dla L5 według docs/AUDYT_RF.md.
4. Skopiować `montaz/` do Enclosure Studio i wczytać pliki z `docs/przyklady/`.
