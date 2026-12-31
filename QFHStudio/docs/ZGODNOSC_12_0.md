# Zgodność wydania 12.0 z zadaniami 1–23

Punkt wyjścia: paczka `GeneratorAnten-11.0.zip` (katalog `QFHStudio`, `package.xml` 11.0.0). Paczki porównawczej `QFH-RTK-Teren-11.0.zip` nie dostałem,
więc test `testy/sprawdz_teren.py`, który porównuje z jej 24 plikami STL, nie był uruchamiany. Wydanie 10.0 też nie było dostępne; zgodność z nim sprawdza test na pliku 11.0 z usuniętymi polami, które doszły w 11.0.

Znaczenie statusów:

- **zaimplementowane** – jest w kodzie i w panelu;
- **sprawdzone programowo** – ma test, który przechodzi (nazwa testu w kolumnie „Jak sprawdzono”);
- **sprawdzone w CAD** – test buduje bryły w FreeCAD-zie i mierzy je;
- **wymaga wydruku** – geometria jest gotowa, ale rozstrzyga dopiero wydruk i próba;
- **wymaga pomiaru RF** – rozstrzyga dopiero pomiar anteny;
- **niewykonane** – nie ma tego w 12.0.

Jedno zadanie ma zwykle kilka statusów, bo składa się z kilku części. Żadna część 12.0 nie została wydrukowana ani zmierzona.

Środowisko prób: FreeCAD 26.3.0, Qt 6.12.1 (PySide6), Python 3.15.3, OpenCASCADE 8.0.2, Linux. Na FreeCAD 1.1.3 i w Flatpaku nie uruchamiano.

## P0. Co powstaje po kliknięciu „Zbuduj antenę”

| Nr | Zadanie | Status | Plik albo ekran | Jak sprawdzono | Ograniczenia |
|---|---|---|---|---|---|
| 1 | Zgodność ekranu, zapisu, osi i geometrii; brak cichych zmian; nieaktualne wyniki | zaimplementowane, sprawdzone programowo i w CAD | `panel.py` (`_stan`, `sprawdz_aktualnosc`, `parametry_do_zapisu`), `obiekty.zmiany`; pasek nad przyciskiem „Zbuduj antenę” | `sprawdz_panel_qfh.py`: wzorzec → panel → budowa → FCStd → gabaryt drutu w bryle (50,000 × 73,784 mm); zmiana samej mechaniki nie przestraja anteny strojonej; projekt JSON po strojeniu daje ten sam drut bez ponownego strojenia. `test_projekt_json`: kalibracja nie działa dwa razy | Stare wyniki zostają na karcie „Wyniki” i są tylko oznaczone jako nieaktualne. Rysunków nie porównywano liczbowo z modelem. Eksport sprawdza skrypt paczki modeli, nie klikanie przycisków |
| 2 | Tryby, wybór drutu, wyszarzone pola z przyczyną | zaimplementowane, sprawdzone programowo | sekcje „Wymiary z suwmiarki” i „Konstrukcja radiowa”; `widzety.dostepna` | `sprawdz_panel_qfh.py`: przycisk 2,5 mm² zaznaczony dla Ø 1,784 i odznaczony dla średnicy własnej; wyłączenie i włączenie suwmiarki zachowuje wymiary, dobór i kalkulator; wyszarzone pola mają powód | Powód jest w podpowiedzi, czyli widać go po najechaniu myszą |
| 3 | Sygnały przy odtwarzaniu, reset przy helisie i dwóch QFH, odniesienie wysokości, wzorzec w otwartym dokumencie | zaimplementowane, sprawdzone programowo | `panel_teren.py` (`_tylko_dla_jednej_qfh`, `_dokad`, `zastosuj`) | `sprawdz_panel_qfh.py`: helisa i dwie anteny wyłączają suwmiarkę z komunikatem; zmiana odniesienia zmienia tylko pole `po_zewnatrz`; „Zastąp” i „Nowy dokument” działają i nie ruszają drugiego dokumentu | Kolejność ustawiania pozostałych kontrolek w `Panel.ustaw` jest taka jak w 9.1; test obejmuje tylko wymienione przejścia. Pytania o zastąpienie nie klikano myszą, test podaje decyzję wprost |
| 4 | Jeden model dla GUI, JSON, FCStd, rysunków i eksportu; wartości zadane i wykonane; ścianka rury | zaimplementowane, sprawdzone programowo i w CAD | `obiekty.przygotuj`, `obiekty.zmiany`, `obliczenia.scianka_rury`, pole „Ścianka rury w osi”, `profile.py` | `test_polaczenia`: podniesiona komora i dobrana stopka trafiają do komunikatu; wzorce nie są poprawiane przy budowie; ścianka rury 3 mm w profilu pancernym, 2 mm przy zerze | FCStd i JSON przechowują wartości wpisane. Wartości wykonane program wylicza przy każdej budowie i pokazuje w komunikacie; nie ma ich w pliku |
| 5 | Walidacja połączeń, faza gwintów, odmowa z powodem, M20 bez zmiany | częściowo: zaimplementowane, sprawdzone programowo i w CAD; wymaga wydruku | `teren.zastrzezenia`, `teren.uwagi`, `obiekty._trzpien_szkieletu` | `test_polaczenia`: 11 powodów odmowy, gwint nigdy nie jest podmieniany. `polaczenia_freecad.py`: każdy gwint schodzi ruchem śrubowym w prawo, nie zsuwa się prosto i nie odkręca w lewo; kanał kabla drożny | **Niewykonane:** obliczany promień gięcia kabla (jest tylko stała wysokość komory 36 mm), kontrola dostępu narzędzi i łbów śrub, osobne nastawy fazy wejściowej i wybiegu. Nakrętka jest radełkowana, do dokręcania ręką |
| 6 | Droga wody, uszczelnienia, rowki, ścisk TPU | częściowo: zaimplementowane, sprawdzone w CAD; wymaga wydruku | `mechanika.uszczelka_komory`, `mechanika._oring_gniazda`, `teren.ROWEK`, `teren.oring` | `polaczenia_freecad.py`: po sklejeniu części Teren z uszczelkami wnętrze jest zamkniętą pustką; dno komory pełne w 60 sondach; ścisk uszczelek dodatni. `test_polaczenia`: ścianki przy rowku ≥ 1,2 mm, ścisk O-ringu 20% | **Niewykonane:** uszczelka wargowa, inne gniazda niż SMA na nakrętkę, uszczelnienie pod łbami wkrętów. Zamknięty zarys w CAD to nie szczelność: potrzebna próba wodna. Program nie deklaruje IP |
| 7 | Błąd bez częściowego modelu i otwartej transakcji | zaimplementowane, sprawdzone w CAD | `obiekty.buduj`, `obiekty.wycofaj`, `obiekty.zakoncz_budowe` | `polaczenia_freecad.py`: po celowym błędzie parametry, bryły i liczba obiektów bez zmian, transakcja zamknięta, ponowna budowa działa; po odmowie nowy dokument jest pusty | **Niewykonane:** przerwanie w trakcie budowy brył (20–90 s w wątku okna; „Przerwij” działa tylko podczas obliczeń), pamięć podręczna brył. Zawieszeń FreeCAD-a nie badano poza tym |

## P1. Mechanika, wzornictwo, ergonomia

| Nr | Zadanie | Status | Plik albo ekran | Jak sprawdzono | Ograniczenia |
|---|---|---|---|---|---|
| 8 | Cztery konstrukcje | zaimplementowane, sprawdzone w CAD; wymaga wydruku | lista „Połączenie szkieletu z talerzem”; `teren.py`, `mechanika._talerz` | `polaczenia_freecad.py`: każda konstrukcja to poprawne bryły o czystych siatkach bez kolizji; jednoczęściowa jest jedną bryłą z drożnym kanałem i bez osobnego talerza; osłona i komora osobno | Wspólna płaszczyzna odniesienia: wierzch talerza, z = 0. Szkielet jednoczęściowy wymaga podpór pod talerzem albo druku talerzem do stołu; nie sprawdzano ustawienia na stole |
| 9 | Rodzina gwintów z M10 × 1 i M12 × 1,5, dobór, próbki | zaimplementowane, sprawdzone w CAD; wymaga wydruku | lista gwintów, „Dobierz gwint”, „Próbki pasowania…”; `teren.ROZMIARY`, `teren.probki` | `polaczenia_freecad.py`: M10, M12, M16, M20, M24, M30 wkręcane i M16, M20, M24 z nakrętką budują się i pracują; próbki M10–M36 pasują do siebie; M36 i nakrętka M12/M30 są odrzucane z powodem | M10 wymaga kabla do 1,8 mm. M36 nie mieści się pod drutami Ø 50. Nakrętka tylko dla M16, M20, M24. Skoku, śrub i złączy program nie skaluje |
| 10 | Wspólne profile Zwykła, Wzmocniona, Pancerna | częściowo: zaimplementowane, sprawdzone programowo | `profile.py`; sekcja „Profil konstrukcji i faktury” | `test_polaczenia`: profile rosną monotonicznie, wzorce RTK mają wymiary profilu pancernego. `sprawdz_panel_qfh.py`: ręczna zmiana jest wymieniona, „Przywróć wymiary profilu” ją cofa | Profil QFH obejmuje ścianki szkieletu i rury, osłonę, płytę podstawy, śruby, żebra osłony i rowek uszczelki. **Niewykonane:** promienie przejść, kołnierze, słupki. Anteny z katalogu mają nadal własny mechanizm wytrzymałości z 9.0 (te same trzy nazwy, osobne reguły) |
| 11 | Integracja z Wzorami Powierzchni | **niewykonane** | — | Zbadano źródła: `SQ2KRR/WzoryPowierzchni` 1.8.0, licencja MIT, moduł `freecad/SurfaceStudio/moletowanie.py` (m.in. `zbuduj_pole`, `siatka_powierzchni`, `walec`) i `wzory.py` | Integracja oznacza przeniesienie algorytmu do Generatora Anten, bo dodatki mają zostać samodzielne. Nie zaczęto. Licencja na to pozwala |
| 12 | Faktury niezależnie dla części, nowe wzory | **niewykonane** (stan z 11.0) | „Faktura na osłonie”, „Faktura na podstawie albo komorze” | Molet prosty i diamentowy z 11.0 budują się we wzorcach Teren i RTK (`polaczenia_freecad.py`) | Brak: żebra jako osobny wzór, kratka, sześciokąty, skóra, faktura nakrętki, pierścienia i pokrywy, położenie i szerokość pasa, pole pod napis, limit złożoności |
| 13 | Układ panelu: podstawowe i zaawansowane | częściowo: zaimplementowane | panel „QFH i helisa” | Zrzuty panelu w trzech językach obejrzane; każda kontrolka nowych sekcji ma podpowiedź (`sprawdz_panel_qfh.py`) | U góry: wzorzec, wymiary, połączenie, profil; luz, podziałka i wypukłość są w opcjach zaawansowanych. **Niewykonane:** widok rozstrzelony z kolejnością montażu, osobne wymiary szkieletu, osłony i złożenia, sprawdzenie na ekranie 4K |

## P1. Tłumaczenia

| Nr | Zadanie | Status | Plik albo ekran | Jak sprawdzono | Ograniczenia |
|---|---|---|---|---|---|
| 14 | Przegląd dodatku w PL, EN, RU | zaimplementowane, sprawdzone programowo | `panel_teren.py`, `teren.py`, `projekt_json.py`, `obiekty.py`, `rysunki_edytorow.przekroj_stopki` | `test_tlumaczenia`: 0 napisów bez tłumaczenia, 0 polskich napisów poza `T()` w czterech plikach | Starszych edytorów nie czytano zdanie po zdaniu; audyt potwierdza komplet i alfabet |
| 15 | Zakres: pola, drzewo, właściwości, błędy, rysunki, instrukcje; zmiana języka | częściowo: zaimplementowane, sprawdzone programowo | `jezyki/en.json`, `jezyki/ru.json` (3149 wpisów) | `sprawdz_panel_qfh.py` w trzech językach: brak polskich napisów, cyrylica po rosyjsku, rysunek przekroju to poprawny XML bez polskich słów | Zmiana języka wymaga ponownego uruchomienia FreeCAD-a (wspólny moduł SQ2KRR). Zmiany w otwartym panelu nie ma |
| 16 | Szablon przed wartościami, pola formatowania, znaki, przecinek, identyfikatory | zaimplementowane, sprawdzone programowo | jak wyżej | `test_tlumaczenia`: pola formatowania zgodne w 3149 wpisach. `test_projekt_json`: JSON z kropką dziesiętną | Odmiany po liczebnikach w rosyjskim nie ma; napisy są ułożone tak, żeby nie była potrzebna |
| 17 | Audyt i próba PL → EN → RU → PL | zaimplementowane, sprawdzone programowo | `testy/test_tlumaczenia.py`, `docs/TLUMACZENIA.md` | Cztery uruchomienia panelu (pl, en, ru, pl): ten sam drut i te same 9 części w każdym języku | Zachodzenie napisów sprawdzono tylko wzrokowo na zrzutach panelu i rysunku przekroju, nie automatycznie |

## P1. JSON, strojenie, biblioteka

| Nr | Zadanie | Status | Plik albo ekran | Jak sprawdzono | Ograniczenia |
|---|---|---|---|---|---|
| 18 | Osobny JSON złącza i projektu, opis, wersje, migracje, błędy, bezpieczny zapis | zaimplementowane, sprawdzone programowo | `projekt_json.py`, `docs/FORMAT_JSON.md`, okno „Edytuj albo wklej JSON…” | `test_projekt_json` (29 testów): typy, zakresy z jednostką, brak i nadmiar pól, obce pliki, `NaN`, nieskończoności, wersje, plik 11.0 i 10.0, brak wykonania kodu, przerwany zapis, opis formatu zgodny z kodem | Okno edycji klika test `sprawdz_panel_qfh.py` (`proba_edytora`): po błędzie tekst zostaje, po poprawie trafia do panelu |
| 19 | Projekty dla pozostałych rodzin, seria z zakresem i krokiem, generowanie plików | częściowo: zaimplementowane, sprawdzone programowo | „Zapisz serię…”; `projekt_json.procenty_serii`, `wolny_katalog` | `test_projekt_json`: zakres, krok, odmowy, podkatalog bez nadpisywania. `sprawdz_panel_qfh.py`: seria 95/100/105 ma wymiary wzorca | Projekt JSON obejmuje edytor „QFH i helisa” (QFH, helisa, spirala). **Niewykonane:** pozostałe rodziny, wybór zmienianego parametru, automatyczne FCStd/STEP/STL/3MF dla serii (robi to skrypt paczki dla wzorców) |
| 20 | Podwójna QFH L1/L5 | **niewykonane** | — | — | Ostrzeżenie z 11.0 zostało i nie jest ukrywane. Program nie łączy dwóch wyjść RF |
| 21 | Biblioteka gotowych konstrukcji | częściowo (stan z 11.0) | lista wzorców | `sprawdz_panel_qfh.py`: 10 wzorców wczytuje się bez zmian; RTK, Teren i L1 są budowane | L5, helisa 2,4 GHz i QFH 137 MHz są punktami startowymi i w 12.0 nie były budowane. **Brak:** podwójna QFH, anteny pionowe 2,4 GHz i 868 MHz jako wzorce tego panelu (są w katalogu anten) |
| 22 | GNSS: okna L1 i L5, osie drutu, kalibracja, S1P | bez zmian względem 9.1 | karta „Wyniki”, raport | Testy 9.1 przechodzą (`test_obliczen`, `sprawdz_wzorce_*`); oś drutu w CAD zgodna z projektem (zadanie 1) | W 12.0 nie robiono nic nowego. Raport mówi, że liczy drut w powietrzu i że SWR nie potwierdza RHCP |
| 23 | Strojenie mechaniczne | propozycja, sprawdzone w CAD; wymaga wydruku i pomiaru RF | `docs/RTK_TEREN.md`, rozdział „Wymienne szkielety” | `polaczenia_freecad.py` (`proba_wymiany`): szkielety 95% i 100% wkręcają się w talerz wzorca 105% i mieszczą pod jego osłoną | To wymiana szkieletu, a nie regulacja. Regulacji wysokości ramek nie projektowano. Powtarzalność położenia po wymianie jest niesprawdzona |

## Testy i odbiór z rozdziału 8

| Wymaganie | Stan |
|---|---|
| `compileall` i `unittest discover` | wykonane, wynik w `RAPORT_TESTOW.md` |
| `rtk_freecad.py` i równoważne testy Teren i nowych trybów | wykonane: `rtk_freecad.py`, `polaczenia_freecad.py` |
| `sprawdz_teren.py` z paczką odniesienia | **niewykonane**: brak paczki `QFH-RTK-Teren-11.0.zip` |
| Stare FCStd i JSON: otwarcie, zmiana, przebudowa, zapis, ponowne otwarcie | JSON 11.0 i 10.0: wykonane. FCStd z 11.0 i z 2.0/1.3: wynik w raporcie testów. Cofnij/ponów z menu FreeCAD-a: **niewykonane** |
| Pełny interfejs we właściwym FreeCAD-zie | wykonane pod xvfb, FreeCAD 26.3.0 z PySide6; nie na 1.1.3 |
| Bryły, kolizje, gwinty, siatki, STEP i 3MF, metal poza wydrukiem, TPU osobno | wykonane dla wzorców RTK i Teren |
| Testy puszek, izolatorów i wsporników z 9.1 | wynik w raporcie testów |
| Karta warsztatowa | `docs/KARTA_WARSZTATOWA.md`, pola wyników puste |

## Pełna lista tego, co zostało

Do następnych wydań, w kolejności, w jakiej bym to robił:

1. **Osobna średnica drutu z izolacją** (rozdział 3 dokumentu). Nie zrobiłem tego połowicznie: rowek musi być nie tylko szerszy, ale i głębszy, inaczej oś przewodnika przesuwa się o połowę grubości izolacji i antena wychodzi większa od zmierzonej. To zmiana w około 60 miejscach geometrii QFH, helisy i spirali.
2. Zadanie 20: podwójna QFH L1/L5 ze wspólną podstawą i osłoną.
3. Zadania 11 i 12: faktury z Wzorów Powierzchni przeniesione do dodatku, niezależne dla części.
4. Zadanie 6: uszczelka wargowa, inne gniazda, uszczelnienie wkrętów.
5. Zadanie 5: promień gięcia kabla liczony z jego średnicy, dostęp narzędzi.
6. Zadanie 7: przerwanie budowy brył.
7. Zadanie 13: widok rozstrzelony, osobne wymiary szkieletu, osłony i złożenia.
8. Zadanie 19: projekt JSON dla pozostałych rodzin, seria z wyborem parametru i generowaniem plików.
9. Zadanie 21: brakujące wzorce i budowa wszystkich w teście.
10. Zadanie 10: jeden mechanizm profili także dla anten z katalogu.
11. Zadanie 23: regulacja wysokości ramek.
12. Próba na FreeCAD 1.1.3 i w Flatpaku, cofnij/ponów z menu, ekran 4K.

Czego nie da się zrobić bez sprzętu: wydruk próbek i części, próba wodna komory, pomiar SWR, porównanie A–B–A odbioru.
