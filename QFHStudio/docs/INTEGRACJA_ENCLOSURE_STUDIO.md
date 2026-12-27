# Wspólne złącze anteny i obudowy

**Stan: strona Generatora Anten jest gotowa i sprawdzona na obudowach testowych. Z prawdziwym Enclosure Studio
nie próbowano, bo jego kodu nie było w pakiecie.** Ten dokument i folder `przyklady/` wystarczą, żeby dodać drugą stronę.

## Jak to działa bez zmian w Enclosure Studio
Generator Anten wykonuje gniazdo w dowolnej bryle dokumentu, także w wyniku innego dodatku:
1. Zbuduj obudowę w Enclosure Studio i antenę ze **Złączem Studio** w tym samym dokumencie.
2. W panelu **Antena i obudowa** weź złącze z anteny i zaznacz płaską ścianę obudowy.
3. **Wykonaj gniazdo**. Powstaje nowy obiekt zależny od obudowy; oryginał zostaje. Program sam mierzy ściankę.
4. **Złóż stację**: program ustawia antenę na gnieździe i szuka kolizji.

## Jak dodać drugą stronę w Enclosure Studio
Skopiuj cały folder `qfh_studio/montaz/`. Nie importuje niczego z Generatora Anten, potrzebuje tylko modułu `Part`.

```python
from .montaz import bryly, definicja

zlacze = definicja.z_json(tekst_pliku)                      # BladDefinicji z opisem, gdy plik jest zły
nowa_obudowa = bryly.osadz(bryla_obudowy, polozenie, zlacze)  # polozenie: z = 0 na ściance, +z na zewnątrz
powody = definicja.niezgodnosci(antena, zlacze)              # pusta lista: strony pasują
```

| Funkcja | Zwraca |
|---|---|
| `bryly.strona_obudowy(z)` | listy brył do dodania i do odjęcia od obudowy |
| `bryly.strona_anteny(z)` | listy brył strony anteny |
| `bryly.nakretka(z)`, `bryly.uszczelka(z)` | części luźne |
| `bryly.probka_pary(z)` | małe próbki obu stron do sprawdzenia luzu |
| `bryly.zmierz_scianke(bryla, polozenie, z)` | najmniejsza i największa grubość pod kołnierzem |

Oba dodatki działają osobno. Łączy je tylko plik JSON.

## Układ współrzędnych
- Milimetry. Płaszczyzna styku z = 0 to zewnętrzna powierzchnia ścianki obudowy, +z prowadzi do anteny.
- Oś z jest osią złącza i kanału przewodu.
- +x to znacznik kąta: pierwszy wkręt albo występ bagnetu. Szczyt zwoju gwintu przecina tu z = 0 po obu stronach,
  więc skręcona antena staje zawsze pod tym samym kątem.

## Wersje i walidacja
Format `studio.zlacze-montazowe`, wersja 1.0. Program odrzuca inną wersję główną, inne jednostki, nieznane pola
i wymiary spoza zakresu. Sekcja `pochodne` powtarza wymiary policzone z pozostałych; jeśli drugi program policzy je inaczej
o ponad 0,01 mm, plik zostanie odrzucony, zanim ktoś wydrukuje niepasujące części.

## Rodzaje i tolerancje
| Rodzaj | Rozmiary | Luz |
|---|---|---|
| gwint | G 1/2, G 3/4, G 1 (BSPP, ISO 228-1), M20×1,5, M25×1,5 | 0,3 mm na promieniu, po połowie na stronę |
| kołnierz | 2 albo 4 wkręty 2, 2,7 lub 3 mm × 10 | otwór przelotowy w kołnierzu |
| bagnet | 3 występy, obrót 50°, wkręt blokujący | 0,3 mm na promieniu, 0,5 mm w osi |
| obejma | rura 12-60 mm | zacisk śrubą |

Domyślne złącze: G 1/2 na nakrętkę od środka obudowy, kanał 11 mm, uszczelka TPU 2 mm ściskana o 25%, ścianka 3 mm.
Nakrętka pozwala dokręcić antenę bez skręcania przewodu. Gwint NPT i stożkowy R/BSPT nie pasują i nie są obsługiwane.

## Co trzeba jeszcze sprawdzić
1. Wydruk próbki obu stron i luz 0,3 mm na twojej drukarce.
2. Szczelność. Projekt nie gwarantuje klasy IP.
3. Import tych samych plików JSON w Enclosure Studio.
