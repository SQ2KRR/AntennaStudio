# Generator Anten 2.0

**Publiczne wydanie 2.0 • 27 grudnia 2026 r.**

Dodatek do FreeCAD do projektowania anten, obliczeń i symulacji oraz przygotowywania części mechanicznych do druku 3D. Dawniej Antenna Studio i QFH Studio. Działa offline.

![Panel Generatora Anten 2.0](QFHStudio/docs/obrazy/n1_panel.png)

[**Pobierz ZIP instalacyjny 2.0**](https://github.com/SQ2KRR/GeneratorAnten/raw/refs/heads/main/wydania/GeneratorAnten-2.0.zip) · [Kod źródłowy ZIP](https://github.com/SQ2KRR/GeneratorAnten/archive/refs/heads/main.zip) · [Instrukcja PDF](QFHStudio/docs/INSTRUKCJA.pdf) · [Historia zmian](QFHStudio/CHANGELOG.md) · [Raport testów](QFHStudio/RAPORT_TESTOW.md)

## Co oferuje wersja 2.0

- Yagi-Uda, QQ, Moxon, Delta Loop, biquad, LPDA, dipol, GP, QFH, helisy i anteny Wi-Fi.
- Wzory ze źródłami, dobór wymiarów i symulacje parametrów anteny.
- Uchwyty na nośnik i maszt, złącza, prowadzenie przewodów, drukowane osłony oraz integracja z Generatorem Pudełek.
- Rysunki złożeniowe i wykonawcze, wykaz części oraz eksport STL, 3MF, STEP, PDF, SVG i CSV.

![Rysunek złożeniowy](QFHStudio/docs/obrazy/n5_zlozenie.png)

## Przykład z działania wersji 2.0 — helisa osiowa 2,4 GHz

Zrzuty z FreeCAD 26.3 wykonane przez autora 27.12.2026. Program wygenerował model z osłoną i uchwytami, rysunek złożeniowy z wykazem części oraz wykresy obliczeniowe.

![Helisa osiowa — rysunek złożeniowy z wykazem części](grafiki/program/helisa-osiowa-rysunek-zlozeniowy.webp)

![Helisa osiowa — model 3D i wyniki obliczeń RF](grafiki/program/helisa-osiowa-wyniki.webp)

Wyniki wykresów są obliczeniowe. Parametry rzeczywistej anteny wymagają pomiarów.

## Instalacja

Pobierz paczkę instalacyjną 2.0. Wypakuj z niej plik `QFHStudio/Instaluj.FCMacro`, uruchom w FreeCAD, wskaż ZIP i uruchom program ponownie. Alternatywnie rozpakuj archiwum i skopiuj katalog `QFHStudio` do katalogu `Mod` wskazanego przez `App.getUserAppDataDir()` w konsoli Pythona FreeCAD. Przy zamkniętym FreeCAD przenieś poprzednią wersję poza `Mod`. Dla FreeCAD 26.3 z Flatpaka w Linux Mint typowa ścieżka to `~/.var/app/org.freecad.FreeCAD/data/FreeCAD/v26-3/Mod`.

Zachowano techniczną nazwę katalogu `QFHStudio` ze względu na zgodność zapisanych projektów. Po ponownym uruchomieniu FreeCAD wybierz **Generator Anten**.

## Rzeczywisty prototyp QFH / Real-world QFH prototype

26 grudnia 2026 r. — własnoręcznie wykonana antena GNSS QFH z miedzianymi elementami promieniującymi, drukowanym szkieletem prowadzącym drut i podstawą montażową. Fotografie rzeczywistego egzemplarza, nie wizualizacje CAD.

| Widok z boku / Side view | Widok z góry / Top view |
|:---:|:---:|
| <img src="grafiki/prototyp/qfh-bok.jpg" height="340" alt="Wydrukowany szkielet QFH i miedziane przewody"> | <img src="grafiki/prototyp/qfh-gora.jpg" height="340" alt="Górna część anteny i połączenia przewodów"> |

### Próba terenowa z odbiornikiem RTK / RTK field test

![Rzeczywista antena QFH połączona z odbiornikiem RTK, ekran FIX, SV 40, 1,6 cm](grafiki/prototyp/qfh-rtk-fix.webp)

Odbiornik uzyskał RTK FIX. Na zdjęciu: 40 satelitów (SV 40), wskazywana dokładność 1,6 cm, wiek poprawek 0,5 s. Jest to odczyt odbiornika, nie niezależny pomiar błędu pozycji ani charakterystyki antenowej.

The printed support simplifies repeatable wire shaping. The receiver reached RTK FIX; the indicated 1.6 cm is a receiver estimate, not independently measured accuracy or antenna gain.

[Obudowa odbiornika / Receiver enclosure](https://github.com/SQ2KRR/GeneratorPudelek) · Szczelność i parametry RF wymagają odrębnych pomiarów.

### Drugi prototyp — mocowanie rurowe 1/2″ / Second prototype — 1/2″ threaded mount

<p align="center"><img src="grafiki/prototyp/qfh-mocowanie-1-2-druk.webp" width="360" alt="Druk czerwonego szkieletu anteny GNSS oraz elementów mocowania z gwintem 1/2 cala"></p>

26.12.2026 — kolejny rzeczywisty wydruk z Antenna Studio: szkielet anteny GNSS (wariant GLONASS/RTK), podstawa i mocowanie z gwintem rurowym 1/2″. Planowana jest osobna osłona rurowa drukowana w innym kolorze. Zdjęcie przedstawia etap produkcji; montaż, pasowanie i wyniki odbioru tej wersji nie są jeszcze potwierdzone.

A second real-world print from Antenna Studio: GNSS antenna former (GLONASS/RTK variant), base and 1/2-inch threaded mount. A separate tubular radome in another colour is planned. Printing is in progress; assembly and RF performance have not yet been verified.


## Stan wydania

Użytkownik potwierdził uruchomienie wersji 2.0 w FreeCAD 26.3. Wyniki RF są wynikami modelu obliczeniowego. Wpływ materiałów, kabli, otoczenia i montażu wymaga pomiarów fizycznych. Szczegóły w [raporcie testów](QFHStudio/RAPORT_TESTOW.md).

[Dokumentacja i lista anten](QFHStudio/README.md) · [Stacja w rurze](QFHStudio/docs/STACJA_BS.pdf) · [Generator Pudełek](https://github.com/SQ2KRR/GeneratorPudelek)

Licencja: LGPL-2.1-or-later.
