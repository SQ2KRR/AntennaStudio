# Antenna Studio 0.3.3-beta.1

Dodatek do FreeCAD-a (dawniej QFH Studio): anteny QFH, helisy i spirale od 88 MHz do 6 GHz oraz anteny Wi-Fi 2,4 GHz.
Dobiera wymiary do pasma, sprawdza je w symulacji i buduje komplet do druku: szkielet, podstawę, osłonę, uchwyty złączy
i gniazdo w obudowie. Działa lokalnie, bez kont i usług sieciowych.

**Wersja beta.** Wyniki radiowe to symulacje metalu w powietrzu. Nie wykonano pomiarów ani wydruków pasowania.

| Dokument | Treść |
|---|---|
| [docs/INSTRUKCJA.pdf](docs/INSTRUKCJA.pdf) | instalacja i obsługa ze zrzutami |
| [docs/STACJA_BS.pdf](docs/STACJA_BS.pdf) | stacja BS w rurze: druk, druty, składanie |
| [docs/AUDYT_RF.md](docs/AUDYT_RF.md) | słabszy odbiór L5: możliwe przyczyny, liczby, próba A/B |
| [docs/INTEGRACJA_ENCLOSURE_STUDIO.md](docs/INTEGRACJA_ENCLOSURE_STUDIO.md) | wspólne złącze dla drugiego dodatku |
| [RAPORT_TESTOW.md](RAPORT_TESTOW.md) | co sprawdzono, a czego nie |

## Instalacja
Najprościej makrem: wypakuj z ZIP-a plik `Instaluj.FCMacro`, uruchom go we FreeCAD-zie (**Makro > Makra…**) i wskaż ZIP.
Poprzednia wersja zostaje w kopii, a inne dodatki są nietknięte.

Ręcznie: w konsoli Pythona FreeCAD-a wpisz `App.getUserAppDataDir()`, usuń z podkatalogu `Mod` stary folder `QFHStudio`
i rozpakuj tam ZIP. Ma powstać `Mod/QFHStudio/InitGui.py`. Potem uruchom FreeCAD ponownie.

Folder nadal nazywa się `QFHStudio`, bo do pakietu `qfh_studio` odwołują się zapisane projekty.
Projekty z wersji 0.1.0-0.3.2 otwierają się bez zmian wymiarów. Zrób kopię pliku FCStd, bo starsza wersja nie przeczyta nowego zapisu.

## Użycie
Kliknij zestaw albo wpisz pasmo, potem **Zbuduj antenę**. Liczenie trwa do ok. minuty i można je przerwać.
Zakładka **Wyniki** pokazuje wykresy; stamtąd zapiszesz CSV, JSON, rysunki drutów, schemat i instrukcję montażu w PDF.
Dwuklik na antenę w drzewie otwiera projekt do edycji. Dodanie podstawy czy osłony nie zmienia wymiarów drutu.

| Sekcja | Co ustawia |
|---|---|
| Pasmo | rodzaj anteny, dolna i górna częstotliwość albo środek i szerokość, pasma GNSS, przerwa bez wymagań, kalibracja i pomiar |
| Konstrukcja radiowa | dobór wymiarów, ramiona, zwoje, drut, cele: SWR, AR, zysk realizowany od wybranej elewacji, największe wymiary |
| Szkielet | walec, walec ażurowy, skrzydła, wsporniki; segmenty, szablony do gięcia |
| Mocowanie | Złącze Studio (gwint G 1/2 i inne, kołnierz, bagnet, obejma), głowica obudowy rurowej, proste gwinty, płyta na śruby, króciec, próbki |
| Osłona i wyposażenie | walec, ostrołuk, kopuła, stożek; wkręty, gwint, bagnet, zatrzaski; uszczelka, odpływ, komora LNA, zacisk kabla |

Osobne panele: **Anteny Wi-Fi 2,4 GHz**, **Uchwyty SMA i kanały na przewód**, **Połącz antenę z obudową**, **Stacja BS w obudowie rurowej**.

## Druty w podglądzie i eksport do druku
Przełącznik **Pokaż druty w podglądzie** ukrywa druty i reflektor. Przyciski **STL** i **3MF** nigdy ich nie zapisują;
3MF zawiera wszystkie drukowane części obok siebie, a uszczelki z TPU trafiają do drugiego pliku. Także polecenie Plik → Eksportuj w FreeCAD-zie
pomija druty, bo są tylko rysunkiem bez bryły. W projekcie ze starszej wersji najpierw kliknij antenę dwukrotnie
w drzewie, wtedy stare druty zamienią się w podgląd. STEP zawiera całe złożenie razem z drutami.

## Rodzaje anten
| Antena | Zasilanie | Do czego | Impedancja odniesienia |
|---|---|---|---|
| QFH klasyczna | jeden kabel | szeroka wiązka, jedno lub dwa pasma | 50 Ω |
| QFH Keena | dwa symetryzatory i przesuwnik 90° | szersze pasmo | opór w rezonansie |
| Helisa osiowa, 1, 2 lub 4 ramiona | kabel przez reflektor, transformator; przy kilku ramionach także fazowanie | duży zysk w jednym kierunku | 140 Ω |
| Spirala płaska, 2 lub 4 ramiona | symetryzator; przy 4 ramionach dwa i przesuwnik 90° | całe pasmo GNSS bez przerwy | 200 Ω, różnicowo |
| Wi-Fi: monopol, dipol tulejowy, biquad, kolinearna | jeden kabel albo gniazdo SMA / RP-SMA | 2400-2483,5 MHz | 50 Ω |

Reflektor wycina się z blachy; do helis i spiral raport dołącza szablon SVG 1:1.

## Jak czytać wynik
Każde kryterium (SWR, AR, skrętność, zysk realizowany) ma osobną ocenę: spełniono, nie spełniono, nie obliczono albo
poza zakresem modelu. „Wszystkie cele naraz” to ich część wspólna, a „co najmniej” oznacza, że zakres urwał się na
końcu skanu. Program zagęszcza siatkę dwukrotnie i nie uznaje wyniku, który się przy tym zmienia.
Źródło, zakres i niepewność każdego wzoru są w zakładce **Wyniki**, w instrukcji i w `qfh_studio/rejestr.py`.

## Kalibracja
Domyślnie jej nie ma: skala 1,00 to wymiary drutu w powietrzu. Do wyboru jest skala 0,93 dla **pełnego walca z PETG**
w paśmie L (jeden opublikowany pomiar) albo własna, z pomiaru VNA. W 0.2.0 wartość 0,93 była domyślna.

## Podstawa do anteny już wydrukowanej
Otwórz jej projekt, wybierz mocowanie i odznacz **Przedłużona stopka**. Pełny walec wejdzie w płytkie gniazdo (2,2 mm),
więc trzeba go wkleić. Formy na rurze nie mają gładkiego miejsca na dole i wymagają stopki.

## Strojenie po wydruku
Zmierz antenę NanoVNA i zapisz S11 do pliku S1P, z zapasem 15% z każdej strony pasma. Przycisk
**Popraw skalę z pliku S1P** porówna całą krzywą z modelem. Możesz też wpisać rezonans ręcznie:
nowa skala = stara × zmierzona / projektowana. Pomiar SWR nie dowodzi polaryzacji RHCP.

## Czego model nie widzi
Symulacja liczy sam drut w powietrzu: bez plastiku, strat, kabli, osłony, masztu, śrub i symetryzatorów. Reflektor jest
nieskończony, więc promieniowanie do tyłu nie jest znane. Środka fazowego program nie liczy. Ostatecznie decyduje pomiar.

## Źródła
- Wzory startowe: kalkulator QFH, John Coppens (ON6JC).
- Antena fazowana: K. M. Keen, *Electronics Letters* 46(8), 2010, DOI 10.1049/el.2010.0372.
- Helisa i spirale: *Circularly Polarized Antenna Technology*, rozdziały 5 i 7 (wzory Krausa 5.9-5.12).
- Anteny Wi-Fi: wymiary z własnej symulacji porównanej z NEC2; pętla fazująca według H. W. Andrews, TR 178, 1953.
- Gwint G: ISO 228-1. Kołnierz SMA: rysunki Amphenol RF i Samtec. Pełna lista w `qfh_studio/rejestr.py`.
- Pomysł drukowanej formy z prowadnicami: Marshall Jose (KerwoodDerby), „QFH v1.2”. Kod i geometria napisane od nowa.

Licencja: LGPL-2.1-or-later.
