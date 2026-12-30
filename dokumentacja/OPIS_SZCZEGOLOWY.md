> Szczegółowy opis przeniesiony ze strony głównej 30.12.2026. Aktualną wersję i pobieranie podaje [strona projektu](../README.md).

# Generator Anten 7.1

**Publiczne wydanie 7.1 do prób • 29 grudnia 2026 r. · MIT**

Dodatek do FreeCAD do projektowania anten, obliczeń i symulacji oraz przygotowywania części mechanicznych do druku 3D. Dawniej Antenna Studio i QFH Studio. Działa offline.

![Panel Generatora Anten — zrzut wcześniejszej wersji](../QFHStudio/docs/obrazy/n1_panel.png)

[**Pobierz ZIP instalacyjny 7.1**](https://github.com/SQ2KRR/GeneratorAnten/releases/tag/v7.1) · [Kod źródłowy ZIP](https://github.com/SQ2KRR/GeneratorAnten/archive/refs/heads/main.zip) · [Instrukcja PDF](../QFHStudio/docs/INSTRUKCJA.pdf) · [Historia zmian](../QFHStudio/CHANGELOG.md) · [Raport testów](../QFHStudio/RAPORT_TESTOW.md)

## Nowości 7.1

- Kompletna biblioteka mechaniczna, w tym kostka na profil kwadratowy lub prostokątny, tulejki, wzorniki wiercenia i uchwyty wsporników.
- Źródłowe geometrie anten, poprawki RF oraz format projektu 4; szczegóły w [pełnej historii zmian](../QFHStudio/CHANGELOG.md).
- Czytelny rozmiar panelu startowego; test Qt poza FreeCAD. Testy logiczne wcześniejszego archiwum 7.1: 176 zaliczonych, 6 pominiętych. Fizyczne pomiary RF i testy wydruku pozostają do wykonania.
- Własny kod: MIT, licencje i prawa cudzych materiałów pozostają przy autorach.

## Nowości w 4.0 (historia)

- Dzielone obejmy na pojedynczy nośnik izolacyjny Ø4–12 mm: Yagi-Uda, Moxon, dipol sztywny, Yagi krzyżowa oraz Biquad Yagi. Śruby nylonowe M3, bez punktowego docisku.
- Pokrywy puszek wibratora: wkręty, wkręty z płaską uszczelką TPU lub zatrzaski. Dostępne w Yagi-Uda, Moxon, dipolu, Yagi krzyżowej, QQ i Delcie.
- Eksport osobnych 3MF dla części sztywnych i uszczelek TPU. Zachowano dotychczasowe sposoby montażu jako domyślne.
- 31 wariantów nowych złożeń w CAD, 17 testów jednostkowych oraz zapis/ponowne otwarcie FCStd i eksport STL/3MF/STEP. Szczelność, wytrzymałość i RF wymagają prób fizycznych.

[Archiwalna paczka 3.0](../wydania/GeneratorAnten-3.0.zip) · [Instrukcja nośników i uchwytów](../QFHStudio/docs/NOSNIKI_I_UCHWYTY.md)

## Nowości w 3.0 (historia)

- Gładkie pręty i rurki izolacyjne od Ø4 mm, w tym GFRP, PVC, PA i POM; rzeczywista grubość ścianki i wykaz zakupionych części.
- Niezależny generator uchwytów na jeden lub dwa nośniki oraz puszek zasilania wibratora: wkręty, zatrzaski i opcjonalna uszczelka TPU (pokrywa skręcana).
- Opcjonalne końcowe strojenie biquada z rzeczywistymi wymiarami reflektora; dokładniejszy model długości pręta Biquad Yagi i zysk realizowany z uwzględnieniem niedopasowania.
- Wyniki są obliczeniowe: dielektryki, szczelność i wytrzymałość wymagają dalszej weryfikacji. Niezależne uchwyty i puszki nie są jeszcze automatycznie włączane do każdego projektu anteny.

[Nośniki i uchwyty — opis](../QFHStudio/docs/NOSNIKI_I_UCHWYTY.md) · [Archiwalna paczka 2.1](../wydania/GeneratorAnten-2.1.zip)

## Nowości w 2.1 (historia)

- Symulacja uwzględnia metalowy nośnik i dobiera do niego wymiary w antenach z osobnym nośnikiem.
- Dwa pręty w środkach pętli Biquad Yagi pozostają dopuszczalne w płaszczyźnie symetrii; profil pod ósemkami musi być nieprzewodzący.
- Poprawiono układ par prętów w dipolu i Delcie, kolizje podkładek oraz grubych prętów.
- Dodano wybór materiału nośnika i porównanie obliczeń z nośnikiem oraz bez niego.
- Projekty 2.0 pozostają zgodne. Po otwarciu kliknij **Zbuduj antenę**, aby przeliczyć projekt.

[Przykładowy raport teorii Biquad Yagi 2,4 GHz (PDF)](../QFHStudio/docs/Biquad_Yagi_2400_MHz_teoria_2.1.pdf) · [Archiwalna paczka 2.0](../wydania/GeneratorAnten-2.0.zip)

## Co oferuje Generator Anten

- Yagi-Uda, QQ, Moxon, Delta Loop, biquad, LPDA, dipol, GP, QFH, helisy i anteny Wi-Fi.
- Wzory ze źródłami, dobór wymiarów i symulacje parametrów anteny.
- Uchwyty na nośnik i maszt, złącza, prowadzenie przewodów, drukowane osłony oraz integracja z Generatorem Pudełek.
- Rysunki złożeniowe i wykonawcze, wykaz części oraz eksport STL, 3MF, STEP, PDF, SVG i CSV.

![Rysunek złożeniowy](../QFHStudio/docs/obrazy/n5_zlozenie.png)

## Przykład z działania wersji 2.0 — helisa osiowa 2,4 GHz

Zrzuty z FreeCAD 26.3 wykonane przez autora 27.12.2026. Program wygenerował model z osłoną i uchwytami, rysunek złożeniowy z wykazem części oraz wykresy obliczeniowe.

![Helisa osiowa — rysunek złożeniowy z wykazem części](../grafiki/program/helisa-osiowa-rysunek-zlozeniowy.webp)

![Helisa osiowa — model 3D i wyniki obliczeń RF](../grafiki/program/helisa-osiowa-wyniki.webp)

Wyniki wykresów są obliczeniowe. Parametry rzeczywistej anteny wymagają pomiarów.

## Instalacja

Pobierz paczkę instalacyjną 4.0. Wypakuj z niej plik `QFHStudio/Instaluj.FCMacro`, uruchom w FreeCAD, wskaż ZIP i uruchom program ponownie. Alternatywnie rozpakuj archiwum i skopiuj katalog `QFHStudio` do katalogu `Mod` wskazanego przez `App.getUserAppDataDir()` w konsoli Pythona FreeCAD. Przy zamkniętym FreeCAD przenieś poprzednią wersję poza `Mod`. Dla FreeCAD 26.3 z Flatpaka w Linux Mint typowa ścieżka to `~/.var/app/org.freecad.FreeCAD/data/FreeCAD/v26-3/Mod`.

Zachowano techniczną nazwę katalogu `QFHStudio` ze względu na zgodność zapisanych projektów. Po ponownym uruchomieniu FreeCAD wybierz **Generator Anten**.

## Rzeczywisty prototyp QFH / Real-world QFH prototype

26 grudnia 2026 r. — własnoręcznie wykonana antena GNSS QFH z miedzianymi elementami promieniującymi, drukowanym szkieletem prowadzącym drut i podstawą montażową. Fotografie rzeczywistego egzemplarza, nie wizualizacje CAD.

| Widok z boku / Side view | Widok z góry / Top view |
|:---:|:---:|
| <img src="../grafiki/prototyp/qfh-bok.jpg" height="340" alt="Wydrukowany szkielet QFH i miedziane przewody"> | <img src="../grafiki/prototyp/qfh-gora.jpg" height="340" alt="Górna część anteny i połączenia przewodów"> |

### Próba terenowa z odbiornikiem RTK / RTK field test

![Rzeczywista antena QFH połączona z odbiornikiem RTK, ekran FIX, SV 40, 1,6 cm](../grafiki/prototyp/qfh-rtk-fix.webp)

Odbiornik uzyskał RTK FIX. Na zdjęciu: 40 satelitów (SV 40), wskazywana dokładność 1,6 cm, wiek poprawek 0,5 s. Jest to odczyt odbiornika, nie niezależny pomiar błędu pozycji ani charakterystyki antenowej.

The printed support simplifies repeatable wire shaping. The receiver reached RTK FIX; the indicated 1.6 cm is a receiver estimate, not independently measured accuracy or antenna gain.

[Obudowa odbiornika / Receiver enclosure](https://github.com/SQ2KRR/GeneratorPudelek) · Szczelność i parametry RF wymagają odrębnych pomiarów.

### Drugi prototyp — mocowanie rurowe 1/2″ / Second prototype — 1/2″ threaded mount

<p align="center"><img src="../grafiki/prototyp/qfh-mocowanie-1-2-druk.webp" width="360" alt="Druk czerwonego szkieletu anteny GNSS oraz elementów mocowania z gwintem 1/2 cala"></p>

26.12.2026 — kolejny rzeczywisty wydruk z Antenna Studio: szkielet anteny GNSS (wariant GLONASS/RTK), podstawa i mocowanie z gwintem rurowym 1/2″. Planowana jest osobna osłona rurowa drukowana w innym kolorze. Zdjęcie przedstawia etap produkcji; montaż, pasowanie i wyniki odbioru tej wersji nie są jeszcze potwierdzone.

A second real-world print from Antenna Studio: GNSS antenna former (GLONASS/RTK variant), base and 1/2-inch threaded mount. A separate tubular radome in another colour is planned. Printing is in progress; assembly and RF performance have not yet been verified.


## Stacja bazowa RTK TRAWIATOR — rzeczywisty prototyp BS

Antena QFH na drukowanym wsporniku z miedzianymi elementami antenowymi, zdejmowana osłona, obudowa i płyta montażowa elektroniki. Konstrukcja wykonana według wcześniejszego projektu; zdjęcia przekazane 28.12.2026.

<p align="center"><a href="https://github.com/SQ2KRR/GeneratorPudelek/tree/main/grafiki/prototyp/bs"><img src="https://raw.githubusercontent.com/SQ2KRR/GeneratorPudelek/acfe7420a2583a7893fe408f0e13ef9ab6b83692/grafiki/prototyp/bs/02_antena_qfh.webp" height="420" alt="Rzeczywista stacja BS z odsłoniętą anteną QFH"></a></p>

![Stacja bazowa w widoku rozstrzelonym](https://raw.githubusercontent.com/SQ2KRR/GeneratorPudelek/acfe7420a2583a7893fe408f0e13ef9ab6b83692/grafiki/prototyp/bs/01_widok_rozstrzelony.webp)

[Galeria montażu i elektroniki](https://github.com/SQ2KRR/GeneratorPudelek/tree/main/grafiki/prototyp/bs) · [Generator Pudełek](https://github.com/SQ2KRR/GeneratorPudelek). Fotografie autora jedynie wykadrowane; nie przedstawiają wyniku nowych pomiarów RF ani badania szczelności.

### Przygotowanie uszczelnień stacji BS — 29.12.2026

![Stacja bazowa RTK, dwie osłony, korpus i cztery uszczelki — fotografia autora](https://raw.githubusercontent.com/SQ2KRR/GeneratorPudelek/39d0101c0148d1de38b44a6eeee0565c27e6b8db/grafiki/prototyp/bs/07_uszczelnienia_widok_rozstrzelony.webp)

Nowe fotografie dokumentują przygotowanie czterech pierścieni uszczelniających do montażu osłon i korpusu. Nie potwierdzają szczelności ani parametrów RF.

[Galeria montażu i uszczelnień BS](https://github.com/SQ2KRR/GeneratorPudelek/tree/main/grafiki/prototyp/bs) · [Uszczelki — zbliżenia profilu wargowego](https://github.com/SQ2KRR/Uszczelki/tree/main/dokumentacja/obrazy/wydruki)

## Stan wydania

4.0: próby CAD i eksportu zakończone poprawnie w FreeCAD 1.0; brak pełnego testu GUI Flatpak 26.3 oraz prób fizycznych. Dwa gładkie nośniki pozostają dostępne jako samodzielny moduł, nie automatyczne złożenie. Szczegóły w raporcie testów.

Wersja 3.0: sprawdzono 17 wybranych testów jednostkowych, 21 złożeń anten z nośnikami izolacyjnymi i nowe moduły w FreeCAD 1.0. Nie powtórzono pełnej regresji 2.1 ani nie wykonano prób fizycznych. Zrzuty przedstawiają poprzednie wersje. Szczegóły w raporcie testów.

Użytkownik potwierdził uruchomienie wersji 2.0 w FreeCAD 26.3. Raport dostarczonej wersji 2.1 opisuje 150 testów jednostkowych, 109 projektów anten oraz 804 warianty konstrukcyjne. Wersja 2.1 nie została jeszcze potwierdzona na komputerze użytkownika. Wyniki RF są wynikami modelu obliczeniowego. Wpływ materiałów, kabli, otoczenia i montażu wymaga pomiarów fizycznych. Szczegóły w [raporcie testów](../QFHStudio/RAPORT_TESTOW.md).

[Dokumentacja i lista anten](../QFHStudio/README.md) · [Stacja w rurze](../QFHStudio/docs/STACJA_BS.pdf) · [Generator Pudełek](https://github.com/SQ2KRR/GeneratorPudelek)

Licencja: MIT.

Od 28 grudnia 2026 r. aktualny kod własny na gałęzi głównej ma licencję [MIT](../LICENSE). Historyczne paczki ZIP i wcześniejsze wydania zachowują pierwotne licencje. Biblioteki i zasoby zewnętrzne zachowują własne licencje.
