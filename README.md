# Antenna Studio

**0.3.3-beta.1 — publiczna wersja testowa / public beta**

FreeCAD workbench for parametric GNSS and Wi-Fi antenna design, RF simulation and mechanically printable supports. Offline.

![Rzeczywisty podgląd generatora QFH](QFHStudio/docs/obrazy/m2_antena.png)

[**Pobierz ZIP instalacyjny / Download ZIP**](https://github.com/SQ2KRR/AntennaStudio/raw/refs/heads/main/wydania/Antenna_Studio_0.3.3-beta.1.zip) · [Instrukcja PDF](QFHStudio/docs/INSTRUKCJA.pdf) · [Historia zmian](QFHStudio/CHANGELOG.md) · [Raport testów](QFHStudio/RAPORT_TESTOW.md)

## Możliwości / Features

- Anteny GNSS QFH, helisy i spirale; wybrane anteny Wi-Fi 2,4 GHz: monopol, dipol tulejowy, biquad, kolinearna.
- Dobór wymiarów, symulacja radiowa i eksport wykresów, dokumentacji drutów oraz modeli do druku.
- Drukowane szkielety, podstawy, osłony, uchwyty SMA/RP-SMA, kanały przewodów i złącza obudowy.
- Projektowanie stacji w rurze, mocowania elektroniki oraz składanie anteny z obudową.
- Praca offline, bez kont i usług sieciowych.

| Antena Wi-Fi | Stacja antenowa w rurze |
|---|---|
| ![Antena Wi-Fi w FreeCAD](QFHStudio/docs/obrazy/m6_wifi.png) | ![Stacja w rurze w FreeCAD](QFHStudio/docs/obrazy/m10_rura.png) |

## Instalacja (Linux / Windows)

Pobierz **ZIP instalacyjny**, nie automatyczną paczkę kodu z przycisku Code. Wypakuj osobno [Instaluj.FCMacro](QFHStudio/Instaluj.FCMacro), uruchom w FreeCAD i wskaż ZIP. Makro tworzy kopię poprzedniej wersji poza katalogiem Mod.

Ręcznie: sprawdź w konsoli Pythona FreeCAD `App.getUserAppDataDir()`. Przy zamkniętym FreeCAD przenieś poprzedni katalog QFHStudio poza Mod i rozpakuj ZIP do katalogu Mod wskazanego przez FreeCAD. Oczekiwany plik: `Mod/QFHStudio/InitGui.py`. Nazwa katalogu pozostaje QFHStudio ze względu na zgodność zapisanych projektów.

Przykład dla instalacji Flatpak FreeCAD 26.3 (tylko po potwierdzeniu ścieżki):

```bash
MOD="$HOME/.var/app/org.freecad.FreeCAD/data/FreeCAD/v26-3/Mod"
mkdir -p "$MOD"
unzip -o "$(xdg-user-dir DOWNLOAD)/Antenna_Studio_0.3.3-beta.1.zip" -d "$MOD"
```

Nie nakładaj plików nowej wersji na istniejący katalog. Wymaga FreeCAD 1.0 lub nowszego, NumPy; zgodność z Windows wymaga sprawdzenia.

## Praktyczna próba / Prototype

[Zobacz rzeczywisty prototyp anteny QFH z odbiornikiem RTK w Enclosure Studio](https://github.com/SQ2KRR/EnclosureStudio#próba-terenowa--trawiator-rtk). Próba potwierdza uzyskanie RTK FIX w skonstruowanym zestawie, nie stanowi pomiaru charakterystyki anteny. Zgodność całego złącza między dodatkami wymaga dodatkowego testu.

## Status i ograniczenia

Wyniki radiowe programu są symulacjami metalu w powietrzu. Nie uwzględniają wszystkich skutków dielektryka, przewodów, osłony i otoczenia. Nie zastępują pomiarów VNA, polaryzacji ani pomiarów zysku. Wersja beta; nowe konstrukcje nie zostały niezależnie wydrukowane, sprawdzone pod kątem szczelności ani zweryfikowane radiowo.

- Składnia 53 plików Python i makr oraz CRC ZIP sprawdzone.
- Niezależnie zaliczono 27/27 testów instalatora, montażu i stacji rurowej.
- Raport z dostarczonej paczki deklaruje 115/115 testów jednostkowych oraz testy brył w FreeCAD 26.3; nie powtarzano testów brył przy publikacji.
- SHA-256 ZIP: `d35c12137e71c4554ec424e1682d091971c2c98719f91c47bf91e910ff6f769f`.

[Pełna dokumentacja](QFHStudio/README.md) · [Stacja w rurze — instrukcja](QFHStudio/docs/STACJA_BS.pdf) · [Integracja Enclosure Studio](QFHStudio/docs/INTEGRACJA_ENCLOSURE_STUDIO.md)

Kod: LGPL-2.1-or-later. [Licencja](QFHStudio/LICENSE).
