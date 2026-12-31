# Raport tłumaczeń 12.0

Języki: polski (źródłowy), angielski, rosyjski. Mechanizm bez zmian: `qfh_studio/jezyk.py`, katalogi `qfh_studio/jezyki/en.json` i `ru.json`,
wspólna preferencja języka dodatków SQ2KRR.

## Co zrobiono

| | 11.0 | 12.0 |
|---|---:|---:|
| Wpisy w każdym katalogu | 2908 | 3149 |
| Napisy `T("…")` w kodzie bez tłumaczenia | 4 | 0 |
| Polskie napisy sekcji RTK/Teren poza `T()` | cały `panel_teren.py` (ani jednego wywołania `T()`), `projekt_json.py`, `teren.py`, `przekroj_stopki` | 0 |
| Kontrolki sekcji RTK/Teren bez podpowiedzi | wszystkie | 0 |

Przetłumaczone w 12.0: sekcje **Wzorzec i projekt JSON**, **Wymiary z suwmiarki**, **Połączenie szkieletu z talerzem**, **Profil konstrukcji i faktury**,
okno edycji JSON, okno serii, pytanie o zastąpienie anteny, wszystkie komunikaty i błędy projektu JSON, powody odmowy budowy, nazwy nowych części w drzewie
(nakrętka trzpienia, O-ringi, próbki, uszczelka komory), opisy nowych właściwości, kroki instrukcji montażu dla nowych połączeń i rysunek przekroju połączenia.

Szablon jest tłumaczony przed wstawieniem wartości, a pola formatowania (`{0}`, `{1:g}`, `{2:.1f}`) są w każdym języku te same co w polskim wzorze.
Liczby w interfejsie mają przecinek po polsku i rosyjsku, a kropkę po angielsku. W pliku JSON liczby są zawsze z kropką, zgodnie ze standardem.

## Audyt

`testy/test_tlumaczenia.py` (bez FreeCAD-a, pół sekundy) sprawdza:

1. każdy stały napis przekazany do `T()` albo `Tn()` ma wpis w obu katalogach;
2. oba katalogi mają te same klucze;
3. pola formatowania w tłumaczeniu są takie same jak w kluczu;
4. żadne tłumaczenie nie jest puste;
5. angielski katalog nie zawiera polskich liter;
6. rosyjskie tłumaczenie napisu ze słowami ma cyrylicę i nie ma polskich liter;
7. pliki są posortowane i zapisane jednolicie;
8. w plikach `panel_teren.py`, `teren.py`, `projekt_json.py` i `profile.py` nie ma polskiego napisu poza `T()`.

`testy/sprawdz_panel_qfh.py` uruchomiony trzy razy (`SQ2KRR_JEZYK=pl`, `en`, `ru`) otwiera panel w prawdziwym oknie FreeCAD-a i zbiera napisy,
podpowiedzi i pozycje list nowych sekcji. W języku innym niż polski żaden z nich nie może zawierać polskich liter, a po rosyjsku dłuższe napisy muszą mieć cyrylicę.
Każde z trzech uruchomień buduje też ten sam wzorzec RTK 100% i porównuje wymiary drutu i liczbę części, więc język nie wpływa na model.

Wyniki uruchomień są w `RAPORT_TESTOW.md`.

## Świadome wyjątki

- **Zmiana języka wymaga ponownego uruchomienia FreeCAD-a.** Tak działa wspólny moduł języka wszystkich dodatków SQ2KRR: napisy są tłumaczone przy tworzeniu kontrolek.
  Okno wyboru języka o tym uprzedza. Zmiany w otwartym panelu nie ma i 12.0 jej nie dodaje. Próba „PL → EN → RU → PL” to cztery uruchomienia, a nie przełączanie w locie.
- **Klucze i wartości projektu JSON** zostają po polsku w każdym języku: `antena.scianka`, `mechanika.stopka_m`, `"skrzydla"`, `"gwint_wewnetrzny"`. To identyfikatory zapisywane na dysku.
  Komunikat o błędzie jest przetłumaczony, a nazwa pola w nim nie.
- **Nazwy właściwości w dokumencie FCStd** (`SciankaRury`, `MStopkaM`) i nazwy rodzajów części (`walec`, `docisk`) nie są tłumaczone, bo czyta je kod przy otwieraniu pliku.
  Opis właściwości mechaniki w edytorze właściwości to nazwa pola bez podkreśleń, po polsku bez ogonków; tak było w 9.1.
- **Nazwiska i wydawca** w cytowaniu książki (Bieńkowski, Lipiński, WKŁ) zostają w oryginale.
- **Dokumentacja** (`docs/*.md`, `README.md`, `CHANGELOG.md`) jest po polsku. Strony projektu po angielsku i rosyjsku tworzy osobny skrypt standardu i 12.0 ich nie zmienia.
- **Lista wartości, które model ma inne niż wpisane**, używa nazw pól z projektu JSON, więc jest taka sama w każdym języku.

## Czego nie sprawdzono automatycznie

- Zachodzenia napisów na siebie na rysunkach SVG i uciętych napisów w panelu. Rysunek przekroju połączenia i panel obejrzano na zrzutach w trzech językach; wynik jest w raporcie testów.
- Odmiany rzeczowników po liczebnikach w języku rosyjskim. Napisy z liczbą są ułożone tak, żeby odmiana nie była potrzebna (na przykład „Сохранено проектов: 3”).
- Tłumaczeń napisów starszych edytorów nie czytano ponownie zdanie po zdaniu. Audyt potwierdza, że istnieją, mają właściwy alfabet i zgodne pola formatowania.
