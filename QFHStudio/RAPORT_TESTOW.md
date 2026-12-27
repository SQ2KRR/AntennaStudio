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
