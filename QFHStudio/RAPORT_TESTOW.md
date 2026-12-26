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
