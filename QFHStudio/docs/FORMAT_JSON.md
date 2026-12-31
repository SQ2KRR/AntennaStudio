# Format projektu anteny `GeneratorAnten-QFH-2`

Ten plik powstaje ze skryptu `docs/zbuduj_format_json.py`. Nie poprawiaj go ręcznie: popraw opis w skrypcie i uruchom go ponownie.

Projekt anteny to jeden plik JSON z pełnymi ustawieniami panelu **QFH i helisa**. Zapisuje go przycisk **Zapisz projekt JSON…**, a czyta
**Wczytaj projekt JSON…** albo **Edytuj albo wklej JSON…**. Plik nie zawiera brył ani wyników symulacji: po wczytaniu program buduje model od nowa.

## Dwa różne pliki JSON

| Plik | Pole `format` | Co opisuje | Gdzie się go wczytuje |
|---|---|---|---|
| Projekt anteny | `GeneratorAnten-QFH-2` | całą antenę: drut, szkielet, mocowanie, osłonę, komorę | sekcja **Wzorzec i projekt JSON** |
| Definicja złącza | `studio.zlacze-montazowe` | tylko złącze montażowe między anteną a obudową | przycisk JSON w sekcji **Mocowanie** |

Wczytanie jednego w miejsce drugiego kończy się komunikatem, który mówi, gdzie ten plik pasuje. Definicja złącza może być częścią projektu:
leży wtedy jako tekst w polu `mechanika.zlacze`.

Raport z przycisku na karcie **Rysunki** zapisuje jeszcze `QFH_projekt.json` z parametrami i wynikami symulacji. To raport do czytania,
a nie projekt: nie ma pola `format` i program go nie wczytuje.

## Budowa pliku

```json
{
  "format": "GeneratorAnten-QFH-2",
  "antena": { … },
  "mechanika": { … },
  "strojenie": { … },
  "wymiary_mm": { "srednica_zewnetrzna": 50.0, "duza": 72.0, "mala": 52.0 }
}
```

Pole `wymiary_mm` występuje wtedy i tylko wtedy, gdy `mechanika.suwmiarka` ma wartość `true`. Antena dostaje wtedy dokładnie te wymiary,
a pola `antena.smuklosc`, `pasma[0].dlugosc` i `pasma[0].rozstrojenie` są z nich wyliczane przy wczytaniu.

## Wersje formatu i starsze pliki

| Wersja | Zapisuje ją | Co doszło |
|---|---|---|
| 1 | Generator Anten 10.0 i 11.0 | w 11.0 pola mechaniki: `obrotowa`, `romby_klosza`, `romby_bazy`, `podzialka`, `wypuklosc`, `uszczelniona_komora` |
| 2 | Generator Anten 12.0 | `antena.rura_scianka`, `mechanika.jednoczesciowa` |

Program czyta wszystkie wersje od 1 do 2. W starszym pliku brakujące pola dostają wartości, przy których model wychodzi taki jak w programie,
który ten plik zapisał. Plik w bieżącej wersji musi mieć wszystkie pola. Plik z nowszego programu jest odrzucany z prośbą o aktualizację.

Program 11.0 nie przeczyta pliku w wersji 2. Żeby wrócić do 11.0, zachowaj projekty zapisane w 11.0.

## Co program sprawdza przy wczytaniu

- Plik ma najwyżej 500 000 znaków i jest poprawnym JSON-em. Wartości `NaN` i `Infinity` są odrzucane.
- Każda sekcja ma dokładnie te pola, które opisują tabele. Brakujące i nieznane pola są wymieniane z nazwy.
- Każde pole ma właściwy typ, a liczba mieści się w zakresie z tabeli. Komunikat podaje ścieżkę pola, jego wartość i dozwolony zakres,
  na przykład: *Pole „antena.scianka” ma wartość 99 mm, a dozwolony zakres to 1-3 mm.*
- Teksty są tylko porównywane z listą dozwolonych wartości. Nic z pliku nie jest wykonywane jako kod.
- Po wczytaniu projekt przechodzi tę samą kontrolę co przed budową, więc zestaw, którego nie da się zbudować, dostaje powód odmowy.

Zapis idzie najpierw do pliku tymczasowego obok, a dopiero cały plik zastępuje poprzedni. Przerwany zapis nie niszczy dobrego projektu.

## Sekcja `antena`

| Pole | Typ | Domyślnie | Zakres albo dozwolone wartości | Znaczenie |
|---|---|---|---|---|
| `pasma` | lista | | | Lista jednego albo dwóch pasm (dwa: anteny jedna w drugiej). Pola pasma opisuje osobna tabela. |
| `drut` | liczba | 1,784 | 0,3 – 30 mm | Średnica gołego drutu. Drut 2,5 mm² ma 1,784 mm. |
| `scianka` | liczba | 2 | 1 – 3 mm | Grubość ścianki szkieletu. |
| `rowek_wciety` | true / false | false |  | Rowek na drut wcięty w ściankę zamiast rowka między żebrami. Dotyczy walca. |
| `luz_drutu` | liczba | 0,3 | 0 – 2 | Luz drutu w rowku i otworach, na średnicy. |
| `luz_pasowania` | liczba | 0,2 | 0 – 2 | Luz między częściami formy, na promieniu. |
| `promien_giecia` | liczba | 3 | 0,15 – 60 mm | Promień gięcia drutu w narożach pętli. |
| `smuklosc` | liczba | 0,44 | 0,25 – 1,35 | Stosunek średnicy do wysokości (D/H). Przy wymiarach z suwmiarki wynika z `wymiary_mm`. |
| `skret` | liczba | 0,5 | 0,25 – 0,75 | Skręt pętli w obrotach. Klasyczna QFH ma 0,5. |
| `topologia` | tekst | `"klasyczna"` | `"klasyczna"`, `"keen"`, `"helisa"`, `"spirala"` | Rodzaj anteny. |
| `szkielet` | tekst | `"walec"` | `"walec"`, `"azurowy"`, `"skrzydla"`, `"wsporniki"` | Kształt formy, na której leży drut. |
| `rura` | liczba | 0,45 | 0,3 – 0,7 | Promień rury w osi jako część promienia anteny. Dotyczy skrzydeł i wsporników. |
| `wsporniki` | liczba całkowita | 3 | 1 – 12 | Liczba pięter wsporników. |
| `segmenty` | liczba całkowita | 1 | 1 – 8 | Na ile części wzdłuż osi dzieli się forma. |
| `stopka` | liczba | 0 | 0 – 400 mm | Wysokość stopki szkieletu pod drutami. 0 = dobiera program, gdy jest podstawa. |
| `kabel` | liczba | 2,5 | 0,5 – 20 mm | Średnica kabla zasilającego. |
| `kanal` | true / false | true |  | Rurka na kabel w osi walca. |
| `prawoskretna` | true / false | true |  | true = RHCP, false = LHCP. |
| `obnizenie` | liczba | 0,042 | 0 – 1 | Obniżenie anteny zewnętrznej względem wewnętrznej, jako część wysokości. Ustala strojenie. |
| `obrot` | liczba | 45 | 0 – 360 ° | Obrót anteny zewnętrznej względem wewnętrznej. Ustala strojenie. |
| `opor` | liczba | 50 | 10 – 1000 Ω | Impedancja odniesienia dla SWR. |
| `swr_cel` | liczba | 2 | 1,05 – 20 | Cel: SWR najwyżej. |
| `osiowosc_cel` | liczba | 3 | 0,1 – 40 | Cel: współczynnik osiowy (AR) najwyżej, w dB. |
| `zysk_cel` | liczba | 1 | -30 – 30 | Cel: zysk realizowany co najmniej, w dBic. |
| `elewacja_cel` | liczba | 90 | 0 – 90 ° | Od tej elewacji sprawdzany jest zysk. 90 = tylko zenit. |
| `krzywa` | obiekt | | | Parametry helisy i spirali. Osobna tabela. |
| `znaki` | true / false | false |  | Nacięcia oznaczające ramiona na brzegu walca. |
| `rura_scianka` | liczba | 0 | 0 – 4 mm | Ścianka rury w osi: 0 albo 1–4 mm. 0 = dobiera program: tyle co `scianka`, najwyżej 2 mm. Od formatu 2. |

## Jedno pasmo w `antena.pasma`

| Pole | Typ | Domyślnie | Zakres albo dozwolone wartości | Znaczenie |
|---|---|---|---|---|
| `f` | liczba | 1500 | 88 – 6000 MHz | Częstotliwość środkowa. |
| `szerokosc` | liczba | 20 | 0 – 3600 MHz | Szerokość wymaganego pasma, najwyżej 60% częstotliwości. |
| `skala` | liczba | 1 | 0,6 – 1,3 | Kalibracja z pomiaru: mnoży wymiary drutu przy budowie. 1 = bez kalibracji. |
| `dlugosc` | liczba | 0 | 0 – 5 | Średnia długość pętli w długościach fali. 0 = jeszcze niestrojona; program policzy ją sam. |
| `rozstrojenie` | liczba | 0 | -0,5 – 0,5 | Względna różnica długości dużej i małej pętli. Ustala strojenie albo `wymiary_mm`. |
| `przerwa_od` | liczba | 0 | 0 – 6000 MHz | Początek przerwy w paśmie (0 = bez przerwy). W przerwie cele nie obowiązują. |
| `przerwa_do` | liczba | 0 | 0 – 6000 MHz | Koniec przerwy w paśmie. |

## Sekcja `antena.krzywa`

| Pole | Typ | Domyślnie | Zakres albo dozwolone wartości | Znaczenie |
|---|---|---|---|---|
| `ramiona` | liczba całkowita | 1 | 1 – 8 | Liczba ramion helisy albo spirali. |
| `zwoje` | liczba | 6 | do 1 000 000 | Liczba zwojów. |
| `kat` | liczba | 13 | do 1 000 000 | Pochylenie zwoju helisy, w stopniach. |
| `obwod` | liczba | 1,05 | do 1 000 000 | Obwód zwoju helisy w długościach fali. |
| `stozek` | liczba | 1 | do 1 000 000 | Stożek helisy: średnica góra / dół. |
| `rodzaj` | tekst | `"archimedes"` | `"archimedes"`, `"logarytmiczna"` | Rodzaj spirali płaskiej. |
| `obwod_zewn` | liczba | 1,4 | do 1 000 000 | Obwód zewnętrzny spirali w długościach najdłuższej fali. |
| `srednica_wewn` | liczba | 0,05 | do 1 000 000 | Odstęp zasilania spirali w długościach najkrótszej fali. |
| `reflektor` | true / false | true |  | Reflektor pod spiralą. |
| `odstep` | liczba | 0,25 | do 1 000 000 | Wysokość spirali nad reflektorem w długościach fali. |

## Sekcja `mechanika`

| Pole | Typ | Domyślnie | Zakres albo dozwolone wartości | Znaczenie |
|---|---|---|---|---|
| `mocowanie` | tekst | `"brak"` | `"brak"`, `"zlacze"`, `"rura"`, `"gwint_zewnetrzny"`, `"gwint_wewnetrzny"`, `"obejma"`, `"dwie_sruby"`, `"cztery_sruby"`, `"krociec"` | Dolne przyłącze całości do masztu albo obudowy. To inne połączenie niż szkielet z talerzem. |
| `stopka` | true / false | true |  | Stopka szkieletu wchodząca w podstawę. |
| `gwint` | tekst | `"G 1/2"` | `"G 1/4"`, `"G 3/8"`, `"G 1/2"`, `"G 3/4"`, `"G 1"`, `"M16x1,5"`, `"M20x1,5"`, `"M22x1,5"`, `"M25x1,5"`, `"M30x2"`, `"wlasny"` | Gwint dolnego przyłącza. |
| `gwint_srednica` | liczba | 20 | 6 – 120 | Średnica gwintu własnego. |
| `gwint_skok` | liczba | 1,5 | 0,5 – 6 | Skok gwintu własnego. |
| `luz_gwintu` | liczba | 0,3 | 0 – 2 | Luz gwintu dolnego przyłącza, na średnicy. |
| `dlugosc` | liczba | 16 | 6 – 120 | Długość gwintu albo obejmy dolnego przyłącza. |
| `srednica_rury` | liczba | 21,3 | 8 – 120 | Średnica rury masztu dla obejmy i króćca. |
| `sruba` | liczba całkowita | 5 | 3, 4, 5, 6 | Rozmiar śrub mocowania (M). |
| `rozstaw` | liczba | 50 | 5 – 500 | Rozstaw śrub płyty. |
| `grubosc` | liczba | 5 | 3 – 20 | Grubość płyty podstawy albo obejmy. |
| `wylot_boczny` | true / false | false |  | Kabel wychodzi bokiem płyty zamiast przez środek. |
| `oslona` | true / false | false |  | Osłona pogodowa. |
| `oslona_scianka` | liczba | 1,6 | 0,8 – 5 | Grubość ścianki osłony. |
| `oslona_luz` | liczba | 2 | 0 – 50 | Odstęp osłony od drutu. |
| `uszczelka` | true / false | false |  | Rowek i uszczelka TPU pod osłoną. |
| `odplyw` | true / false | false |  | Otwory odpływowe. W komorze terenowej dno zostaje zamknięte. |
| `komora` | true / false | false |  | Komora pod talerzem. |
| `plytka_dlugosc` | liczba | 40 | 5 – 200 | Długość płytki LNA w komorze. |
| `plytka_szerokosc` | liczba | 25 | 5 – 200 | Szerokość płytki LNA w komorze. |
| `komora_wysokosc` | liczba | 20 | 5 – 200 | Wysokość komory. Komora terenowa ma co najmniej 36 mm. |
| `gniazdo_sma` | true / false | false |  | Gniazdo w bocznej ściance komory. |
| `zacisk` | true / false | false |  | Zacisk odciążający kabel. |
| `szablony` | true / false | false |  | Szablony do gięcia drutu. |
| `probka` | true / false | false |  | Próbki pasowania gwintów do wydrukowania przed całością. |
| `zlacze` | tekst | `""` |  | Definicja złącza montażowego jako tekst JSON w formacie `studio.zlacze-montazowe`. Pusta, gdy mocowanie nie jest złączem. |
| `oslona_ksztalt` | tekst | `"walec"` | `"walec"`, `"ostroluk"`, `"kopula"`, `"stozek"` | Kształt osłony. |
| `oslona_mocowanie` | tekst | `"wkrety"` | `"wkrety"`, `"gwint"`, `"bagnet"`, `"zatrzask"` | Sposób mocowania osłony do talerza. |
| `oslona_zapas` | liczba | 0 | 0 – 200 | Dodatkowa wysokość osłony nad anteną. |
| `wentylacja` | true / false | false |  | Otwory wentylacyjne u dołu osłony. |
| `rura` | tekst | `""` |  | Definicja końca rury obudowy jako tekst JSON. Ustawia ją edytor obudowy rurowej. |
| `odwrocona` | true / false | false |  | Antena wisi pod obudową rurową. |
| `gniazdo_typ` | tekst | `"sma_n"` | `"sma4"`, `"sma2"`, `"sma_n"`, `"rpsma4"`, `"n4"`, `"uhf4"`, `"bnc"`, `"f"` | Rodzaj gniazda w komorze. |
| `slupki` | true / false | true |  | Słupki pod płytkę LNA w komorze. Komora terenowa ich nie ma. |
| `stopka_m` | liczba całkowita | 0 | 0, 10, 12, 16, 20, 24, 30, 36 | Gwint trzpienia szkieletu (M). 0 = bez gwintu: szkielet wsuwany albo w jednej bryle z talerzem. |
| `luz_stopki` | liczba | 0,15 | 0,05 – 0,45 | Luz gwintu trzpienia, na średnicy. |
| `teren` | liczba całkowita | 0 | 0, 1, 2 | Profil konstrukcji: 0 zwykła, 1 wzmocniona, 2 pancerna. To grubości części, a nie klasa wytrzymałości. |
| `molet_klosza` | true / false | false |  | Faktura chwytu na osłonie. |
| `molet_podstawy` | true / false | false |  | Faktura chwytu na komorze albo brzegu talerza. |
| `suwmiarka` | true / false | false |  | Antena ma dokładnie wymiary z `wymiary_mm`, bez strojenia. |
| `po_zewnatrz` | true / false | false |  | Wysokości w `wymiary_mm` są mierzone po zewnętrznej stronie drutu, a nie w jego osi. |
| `obrotowa` | true / false | false |  | Trzpień przechodzi przez talerz i trzyma go nakrętka od spodu. Wymaga `stopka_m` 16, 20 albo 24 i komory terenowej. |
| `romby_klosza` | true / false | false |  | Molet diamentowy na osłonie zamiast prostego. |
| `romby_bazy` | true / false | false |  | Molet diamentowy na komorze zamiast prostego. |
| `podzialka` | liczba | 6 | 3 – 12 | Podziałka moletu diamentowego. |
| `wypuklosc` | liczba | 0,65 | 0,3 – 1,2 | Wysokość faktury ponad ściankę. |
| `uszczelniona_komora` | true / false | false |  | Komora terenowa: gniazdo SMA z boku, zamknięte dno, uszczelka TPU na styku z talerzem. |
| `jednoczesciowa` | true / false | false |  | Szkielet i talerz w jednej bryle. Wyklucza `stopka_m` i `obrotowa`. Od formatu 2. |

## Sekcja `strojenie`

| Pole | Typ | Domyślnie | Zakres albo dozwolone wartości | Znaczenie |
|---|---|---|---|---|
| `smuklosc` | true / false | true |  | Program dobiera D/H do pasma. |
| `skret` | true / false | true |  | Program dobiera skręt do pasma. |
| `srednica_max` | liczba | 0 | 0 – 3000 mm | Największa dopuszczalna średnica anteny. 0 = bez ograniczenia. |
| `wysokosc_max` | liczba | 0 | 0 – 5000 mm | Największa dopuszczalna wysokość anteny. 0 = bez ograniczenia. |

## Sekcja `wymiary_mm`

| Pole | Zakres | Znaczenie |
|---|---|---|
| `srednica_zewnetrzna` | 0,1 – 3000 mm | Średnica anteny po zewnętrznej stronie drutu. |
| `duza` | 0,1 – 5000 mm | Wysokość dużej ramki: w osi drutu albo, przy `po_zewnatrz`, po jego zewnętrznej stronie. |
| `mala` | 0,1 – 5000 mm | Wysokość małej ramki, mierzona tak samo. |
