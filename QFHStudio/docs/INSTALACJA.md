# Instalacja Generatora Anten 13.0

Paczka `GeneratorAnten-13.0.zip` jest kompletna. Nie trzeba przed nią wgrywać 9.1, 10.0, 11.0 ani 12.0.

Wersja 13.0 zmienia panel i dodaje dokumentację modelu. Anteny, dokumenty i projekty JSON są takie same jak w 12.0, więc wszystko, co niżej napisano o 12.0 i o powrocie do 11.0, dotyczy także 13.0.

Wymagania: FreeCAD 1.0 albo nowszy, pakiet `numpy` (jest w każdej oficjalnej paczce FreeCAD-a). Dodatek działa bez internetu.
Sprawdzono go w FreeCAD 26.3.0 z Qt 6.12.1 i Pythonem 3.15.3 pod Linuksem. Na FreeCAD 1.1.3 nie był uruchamiany w tej sesji:
kod nie używa niczego, czego 1.0 by nie miał, ale pierwsze uruchomienie u siebie potraktuj jako próbę.

## 1. Kopia zapasowa

Makro instalacyjne robi kopię samo: poprzednia wersja dodatku trafia do folderu `QFHStudio_kopia_<data>` obok folderu `Mod`.
Osobno skopiuj tylko to, czego makro nie obejmuje:

- swoje projekty `.FCStd` i `.json` zapisane w 11.0. Program 12.0 je otwiera, ale projekt JSON zapisany w 12.0 nie otworzy się już w 11.0;
- paczkę `GeneratorAnten-11.0.zip`, jeśli chcesz mieć drogę powrotu bez kopii z makra.

## 2. Instalacja makrem (Linux Mint, także Flatpak)

1. Rozpakuj `GeneratorAnten-13.0.zip` w dowolnym miejscu. W środku jest folder `QFHStudio` z plikiem `Instaluj.FCMacro`.
2. W FreeCAD-zie wybierz **Makro → Makra…**, wskaż folder z tym plikiem i kliknij **Wykonaj**.
3. Okno pokaże folder docelowy. Kliknij **Wybierz ZIP i zainstaluj…** i wskaż nierozpakowany plik `GeneratorAnten-13.0.zip`.
4. Uruchom FreeCAD ponownie.

Makro samo znajduje właściwy folder `Mod`, również we Flatpaku i w wydaniach z folderem wersji (na przykład `v26-3/Mod`).
Flatpak widzi domyślnie tylko część dysku: jeśli okno wyboru pliku nie pokazuje paczki, przenieś ją do folderu **Pobrane** albo **Dokumenty**.

Zip ma ten sam układ co poprzednie wydania (jeden folder `QFHStudio`), więc narzędzie, którym instalujesz dodatki z plików ZIP, przyjmie go tak jak 9.1.

## 3. Instalacja ręczna

Folder `Mod` wskaże sam FreeCAD. W konsoli Pythona (**Widok → Panele → Konsola Pythona**) wpisz:

```python
import FreeCAD; print(FreeCAD.getUserAppDataDir() + "Mod")
```

Zamknij FreeCAD. Przenieś stary folder `Mod/QFHStudio` poza `Mod` (to jest kopia zapasowa), a na jego miejsce rozpakuj folder `QFHStudio` z paczki.
Nie rozpakowuj nowej wersji na starą: zostałyby pliki, których nowa wersja już nie ma.

## 4. Sprawdzenie wersji

- W nagłówku każdego panelu dodatku, pod nazwą **Generator Anten**, jest numer: na przykład `QFH i helisa · 13.0`.
- W konsoli Pythona: `from qfh_studio.program import PODPIS; print(PODPIS)` wypisuje `Generator Anten 13.0`.
- W pliku `Mod/QFHStudio/package.xml` jest wiersz `<version>13.0.0</version>`. To jedyne źródło numeru; trzeci człon dopisuje menedżer dodatków.
- W panelu **QFH i helisa** na górze są sekcje **Wzorzec i projekt JSON**, **Wymiary z suwmiarki**, **Połączenie szkieletu z talerzem**
  z listą czterech konstrukcji oraz **Profil konstrukcji i faktury**.

Jeśli po instalacji widać starą wersję, w folderze `Mod` są dwa foldery z dodatkiem. Zostaw tylko `QFHStudio`.

## 5. Powrót do 11.0

- **Makrem:** uruchom `Instaluj.FCMacro` i kliknij **Przywróć poprzednią wersję**. Wersja 12.0 staje się wtedy kopią, więc niczego nie tracisz.
- **Ręcznie:** zamknij FreeCAD, usuń `Mod/QFHStudio` i wstaw w to miejsce folder z kopii albo z paczki `GeneratorAnten-11.0.zip`.

Po powrocie do 11.0:

- dokumenty `.FCStd` zapisane w 12.0 otwierają się i przebudowują (sprawdzone kodem 11.0 na wzorcach RTK i Teren). 11.0 pomija dwa nowe ustawienia,
  ściankę rury w osi i szkielet w jednej bryle z talerzem, a po przebudowie model ma kształty z 11.0, bez O-ringów w wykazie części;
- projekty JSON zapisane w 12.0 (pole `format` równe `GeneratorAnten-QFH-2`) nie wczytają się. Użyj projektów zapisanych w 11.0;
- części wydrukowane z 12.0 nie pasują do części z 11.0 w miejscu kołnierza szkieletu: 12.0 ma kołnierz Ø 31 mm i O-ring 24 × 2 mm, a 11.0 Ø 28 mm i 22 × 2 mm.
  Nie mieszaj szkieletu i talerza z różnych wersji.
