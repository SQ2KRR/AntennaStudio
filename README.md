<!-- Ten plik tworzy SQ2KRR/standard/zbuduj.py. Zmieniaj dane w SQ2KRR/standard/projekty/GeneratorAnten.json. -->
<p align="center"><img src="grafiki/naglowek.webp" width="100%" alt="Generator Anten"></p>

# Generator Anten (Antenna Generator) 13.0

**Polski** · [English](README.en.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Русский](README.ru.md)

**Projektowanie anten: wymiary, symulacja i części do druku 3D.**

Podajesz częstotliwość i typ anteny, a dodatek dobiera wymiary, liczy parametry i buduje model z mocowaniami. Działa bez internetu. Dawniej Antenna Studio i QFH Studio.

| Wersja | Stan | Wymagania | Licencja |
|:---:|:---:|:---:|:---:|
| 13.0 | do prób | FreeCAD 1.0+ | [MIT](LICENSE) |

### [⬇ Pobierz wersję 13.0](https://github.com/SQ2KRR/GeneratorAnten/raw/main/wydania/GeneratorAnten-13.0.zip)

<table>
<tr>
<td width="33%" align="center"><img src="grafiki/prototyp/qfh-rtk-fix.webp" alt="Wydrukowana antena QFH z odbiornikiem RTK"><br><sub>Wydrukowana antena QFH z odbiornikiem RTK</sub></td>
<td width="33%" align="center"><img src="grafiki/prototyp/qfh-oslona-statyw-marmur.webp" alt="Antena QFH w osłonie na statywie, tło zmienione"><br><sub>Antena QFH w osłonie na statywie, tło zmienione</sub></td>
<td width="33%" align="center"><img src="QFHStudio/docs/obrazy/n5_zlozenie.png" alt="Rysunek złożeniowy"><br><sub>Rysunek złożeniowy</sub></td>
</tr>
</table>

## Możliwości

- Dipol, dipol pętlowy, pętla, GP, 5/8 λ, J-pole, QFH, Delta Loop, QQ, Yagi, Moxon, LPDA, biquad, helisy i Wi-Fi
- Wzory ze źródłami, dobór wymiarów i symulacja parametrów
- Uchwyty na nośnik i maszt, złącza, puszki i osłony
- Trzy stopnie wytrzymałości i trzy style wzmocnienia części, mocne izolatory do anten z drutu
- Terenowa puszka z uszczelką TPU do dipola i Delta Loop na linkach
- QFH RTK z wymiarów z suwmiarki: cztery połączenia szkieletu z talerzem, komora z uszczelką TPU, projekt w pliku JSON
- Rysunki złożeniowe i arkusz „Drukuj i kup”
- Eksport STL, 3MF, STEP, PDF, SVG i CSV
- Tryb prosty i zaawansowany, opis każdego ustawienia oraz dokumentacja modelu: rysunek złożeniowy z numerami części, widok rozstrzelony i przekrój, do PDF albo HTML

## Instalacja

**Z menedżera dodatków FreeCAD.** Usuń z katalogu `Mod` kopię zainstalowaną ręcznie. W ustawieniach menedżera, w tabeli **Custom repositories**, dodaj adres `https://github.com/SQ2KRR/GeneratorAnten` i gałąź `main`. Potem znajdź dodatek na liście i zainstaluj go.

**Ręcznie z paczki:**

1. Pobierz paczkę i wypakuj z niej `QFHStudio/Instaluj.FCMacro`.
2. Uruchom makro w FreeCAD i wskaż pobrany plik ZIP.
3. Uruchom FreeCAD ponownie i wybierz środowisko **Generator Anten**.

## Pierwsze kroki

1. W karcie **Projekt** wybierz rodzaj anteny, na przykład **QFH klasyczna**, i wpisz pasmo oraz średnicę drutu.
2. Naciśnij **Zbuduj antenę**. Obejrzyj wyniki oraz okno **Teoria i wzory**.
3. Zapisz części do STL lub 3MF, a rysunek złożeniowy i wykaz części do PDF.
4. Zbuduj antenę według wykazu i zmierz ją. Przykład z długościami drutów: [antena QFH krok po kroku](dokumentacja/ANTENA_QFH_KROK_PO_KROKU.md).

## Zanim użyjesz

- Wyniki RF pochodzą z modelu obliczeniowego. Parametry gotowej anteny trzeba zmierzyć.
- Wytrzymałość części i izolatorów jest obliczona. Przed zawieszeniem anteny obciąż je na ziemi.
- Prototyp QFH uzyskał RTK FIX, ale jego zysku i charakterystyki nie zmierzono.
- Modele QFH RTK i Teren z wydania 12.0 sprawdzono tylko w CAD. Nikt ich jeszcze nie wydrukował ani nie zmierzył.
- Folder `QFHStudio` zachowuje starą nazwę, żeby otwierały się wcześniejsze projekty.

## Dokumentacja

- [Antena QFH krok po kroku](dokumentacja/ANTENA_QFH_KROK_PO_KROKU.md)
- [Jak zbudować stację bazową RTK](QFHStudio/docs/STACJA_BS.md)
- [QFH RTK i Teren: składanie](QFHStudio/docs/RTK_TEREN.md)
- [Instrukcja PDF](QFHStudio/docs/INSTRUKCJA.pdf)
- [Lista anten](QFHStudio/README.md)
- [Raport testów](QFHStudio/RAPORT_TESTOW.md)
- [Galeria stacji bazowej](https://github.com/SQ2KRR/GeneratorPudelek/blob/main/grafiki/prototyp/bs/README.md)
- [Historia zmian](QFHStudio/CHANGELOG.md)
- [Szczegółowy opis](dokumentacja/OPIS_SZCZEGOLOWY.md)
- [Zgłoś błąd](https://github.com/SQ2KRR/GeneratorAnten/issues)

## Licencja

Kod i dokumentacja projektu: [MIT](LICENSE). Biblioteki i materiały innych autorów zachowują własne licencje.

---

<p align="center"><a href="https://github.com/SQ2KRR">Wszystkie projekty</a> · <a href="https://github.com/SQ2KRR/SQ2KRR/blob/main/KONSTYTUCJA.md">Zasady projektów</a></p>
