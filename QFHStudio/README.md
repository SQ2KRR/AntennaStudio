# Generator Anten 2.1

Dodatek do FreeCAD-a. Wybierasz pasmo i antenę, a program liczy wymiary, dobiera je symulacją i buduje kompletny projekt:
metal, uchwyty do druku 3D, nośnik, obejmę na maszt, złącze i rysunki. Dawniej nazywał się Antenna Studio, a wcześniej QFH Studio.

![Panel z gotową anteną](docs/obrazy/n1_panel.png)

## Co dostajesz dla każdej anteny
- **Teoria i wzory…** • skąd jest każdy wymiar: wzór, podstawione liczby, źródło i wartość po symulacji.
- **Złącze** • rodzaj, miejsce montażu, podgląd i przycisk, który pokazuje je w modelu.
- **Nośnik i maszt** • gotowy profil o własnej szerokości i wysokości, gotowa rurka, nośnik drukowany albo pręty gwintowane z drukowanymi tulejkami. Metalowy nośnik jest policzony razem z anteną.
- **Cztery rysunki** • złożenie z wykazem części, zasilanie wibratora, elementy do ucięcia, złącze z otworami.
- **Pliki** • STL, 3MF, STEP, a w komplecie dokumentacji PDF, SVG, wykaz CSV i szablon blachy 1:1.

## Anteny
| Antena | Pasmo w programie | Zasilanie i złącze |
|---|---|---|
| Yagi-Uda | 50-2600 MHz | wprost albo linia λ/4 z dwóch kabli 75 Ω |
| QQ (Cubical Quad) | 28-2600 MHz | wprost albo linia λ/4 75 Ω |
| Moxon | 45-1500 MHz | wprost |
| Delta Loop | 3,5-1500 MHz | linia λ/4 75 Ω |
| Biquad i podwójny biquad | 400-6000 MHz | gniazdo w środku reflektora |
| Biquad Yagi | 1000-6000 MHz | gniazdo w środku reflektora |
| LPDA | 80-3000 MHz | gniazdo przy zwarciu linii |
| Yagi krzyżowa | 100-600 MHz | trójnik z odcinkami 75 Ω, polaryzacja kołowa |
| Ground Plane | 45-3000 MHz | promiennik na gnieździe |
| Dipol półfalowy | 1,8-3000 MHz | wprost |
| QFH klasyczna, jedna albo dwie jedna w drugiej | 300-6000 MHz | jeden kabel, gniazdo w podstawie |
| Helisa osiowa, jedno ramię | 1150-6000 MHz | linia λ/4 75 Ω pod reflektorem |
| Wi-Fi: monopol, dipol tulejowy, kolinearna | 2400-2483,5 MHz | jeden kabel albo gniazdo |

Lista w panelu pokazuje tylko anteny, które mają sens w wybranym paśmie. Powód pominięcia pozostałych widać po włączeniu **Opcji zaawansowanych**.

## Instalacja
1. Wypakuj z ZIP-a sam plik `Instaluj.FCMacro`, a ZIP zostaw nierozpakowany.
2. We FreeCAD-zie: **Makro > Makra…**, wskaż folder z tym plikiem, wybierz go i kliknij **Wykonaj**.
3. Wskaż ZIP i uruchom FreeCAD ponownie. Poprzednia wersja zostaje w kopii.

Folder dodatku nadal nazywa się `QFHStudio`, bo do pakietu `qfh_studio` odwołują się zapisane projekty.
Projekty z wersji 0.1-1.3 otwierają się bez zmiany wymiarów. Zrób kopię plików FCStd: wersje 1.x nie odczytają nowych projektów. Między 2.0 i 2.1 pliki działają w obie strony.

## Czego program nie wie
Symulacja liczy goły metal w powietrzu, razem z metalowym nośnikiem, ale bez plastiku, śrub, strat, masztu i kabla. Nie wykonano pomiarów radiowych ani wydruków próbnych tej wersji.
Zostaw zapas na elementach zasilanych, zmierz antenę i wpisz poprawkę w polu **Skala wykonania**.

## Dokumenty
| Dokument | Treść |
|---|---|
| [docs/INSTRUKCJA.pdf](docs/INSTRUKCJA.pdf) | obsługa ze zrzutami |
| [docs/STACJA_BS.pdf](docs/STACJA_BS.pdf) | stacja BS w rurze: druk, druty, składanie |
| [docs/AUDYT_RF.md](docs/AUDYT_RF.md) | słabszy odbiór L5: możliwe przyczyny i próba A/B |
| [docs/INTEGRACJA_ENCLOSURE_STUDIO.md](docs/INTEGRACJA_ENCLOSURE_STUDIO.md) | wspólne złącze dla dodatku do obudów |
| [SDK/ZRODLA.md](SDK/ZRODLA.md) | źródła wzorów i granice stosowania |
| [RAPORT_TESTOW.md](RAPORT_TESTOW.md) | co sprawdzono, a czego nie |
| [CHANGELOG.md](CHANGELOG.md) | historia zmian |

Licencja: LGPL-2.1-or-later.
