# Generator Anten 13.0

## 13.0 • Tryb prosty i zaawansowany, opis ustawienia, dokumentacja

Przełącznik **Prosty | Zaawansowany** jest u góry karty **Projekt** i zastępuje pole „Opcje zaawansowane”. Ukryte ustawienia zachowują wartości.
W trybie prostym kroki **Zastosowanie**, **Pasmo** i **Antena** mają numery. Lista anten pokazuje przy każdej pozycji jej rysunek.

Pasek **Co robi to ustawienie?** nad przyciskami opisuje pole, na którym stoi mysz albo kursor. Działa także przy wyłączonych dymkach i daje się zwinąć.

**Dokumentacja…** pod przyciskiem **Zbuduj antenę** otwiera opis zbudowanego projektu: rysunek złożeniowy z numerami części, listę części drukowanych
i kupnych, widok rozstrzelony, wnętrze w przekroju, kolejność składania, podłączenie kabla, ustawienia i wykaz materiałów. Okno zapisuje go w PDF albo w jednym pliku HTML.
Rysunki wykonawcze drutów, arkusz „Drukuj i kup” i wyniki obliczeń są jak dotąd w kartach **Rysunki** i **Wyniki**.

## 12.0 • Panel „QFH i helisa”: wzorce, wymiary z suwmiarki, połączenia, profil, projekt JSON

Wydanie do prób. Części z tego wydania nikt jeszcze nie wydrukował ani nie zmierzył. Instalację i powrót do 11.0 opisuje `INSTALACJA.md`,
składanie anten RTK i Teren `RTK_TEREN.md`, a pola projektu JSON `FORMAT_JSON.md`.

### Wzorzec i projekt JSON

Wybierz wzorzec z listy i kliknij **Użyj wzorca**. Panel ustawi się cały, a model powstanie po kliknięciu **Zbuduj antenę**.
Pod listą jest zdanie, ile o wzorcu wiadomo: wzorce RTK i Teren mają geometrię sprawdzoną w CAD, a pozostałe to punkty startowe do strojenia.

Gdy w panelu jest już zbudowana antena, program pyta, czy ją zastąpić, czy otworzyć nowy dokument. Niczego nie nadpisuje bez pytania.

**Zapisz projekt JSON…** zapisuje wszystkie ustawienia panelu razem z wymiarami po strojeniu, więc plik opisuje dokładnie tę antenę, którą zbudowałeś.
**Wczytaj projekt JSON…** czyta taki plik, także zapisany w 10.0 i 11.0. **Edytuj albo wklej JSON…** pokazuje projekt jako tekst:
**Sprawdź** mówi, które pole poprawić i w jakim zakresie, a po błędzie tekst zostaje w oknie.

**Zapisz serię…** zapisuje kilka projektów różniących się skalą osi drutu. Podajesz zakres i krok w procentach, na przykład od 95 do 105 co 5.
Drut, gwinty i gniazdo zostają takie same. Każda seria trafia do nowego podkatalogu `Seria_QFH`, `Seria_QFH_2` i tak dalej.

To inny plik niż definicja złącza montażowego z sekcji **Mocowanie**. Program rozpoznaje oba i mówi, gdzie który pasuje.

### Wymiary z suwmiarki

Zaznacz **Buduj według wymiarów z suwmiarki, bez strojenia**. Pola wypełnią się wymiarami anteny, którą widać w panelu, więc samo włączenie niczego nie zmienia.
Potem wpisz swoje trzy wymiary:

- **Średnica po zewnętrznej stronie drutu**: suwmiarką w poprzek anteny, razem z drutem;
- **Wysokość dużej ramki** i **Wysokość małej ramki**: w osi drutu. Jeśli mierzysz po zewnętrznej stronie drutu, zaznacz pole nad nimi; liczby przeliczą się o jedną średnicę drutu, a model zostanie ten sam.

Pod polami program pokazuje te same wymiary w obu odniesieniach. Antena dostaje dokładnie wpisane wymiary: symulacja je ocenia, ale ich nie poprawia.
Dobór D/H, skrętu i kalkulator są wtedy wyszarzone, a podpowiedź mówi dlaczego. Po wyłączeniu trybu wracają do stanu sprzed włączenia,
a wpisane wymiary czekają w polach na ponowne włączenie.

Tryb działa dla jednej klasycznej QFH. Przejście do helisy, spirali albo dwóch anten wyłącza go z komunikatem.

### Połączenie szkieletu z talerzem

| Konstrukcja | Kiedy | Co kupić |
|---|---|---|
| Wsuwana, dwa wkręty z boku | najprostsza; tak jak w 9.1 | 2 wkręty M3 |
| Wkręcana w talerz | gdy komora ma otwarte dno; kabel podłączasz po dokręceniu | O-ring pod kołnierz |
| Nakrętka od spodu | komora terenowa; szkielet i kabel się nie obracają | O-ring pod kołnierz |
| Szkielet i talerz w jednej bryle | gdy nie chcesz żadnego połączenia; po uszkodzeniu wymieniasz całość | — |

Gwint trzpienia wybierasz z listy od M10 × 1 do M36 × 2. **Dobierz gwint** wskaże rozmiar pasujący do rury szkieletu i kabla, a pod listą program podaje średnicę kołnierza,
kanału kabla i rozmiar O-ringu. Nakrętka od spodu jest dla M16, M20 i M24 i zawsze idzie z komorą terenową.

Zestaw, którego nie da się zbudować, program odrzuca z powodem, na przykład *Kanał w trzpieniu M10 ma Ø 3 mm, a kabel z luzem potrzebuje Ø 3,5 mm*.
Nigdy nie zmienia wybranego gwintu sam.

Zaznacz **Próbki pasowania do wydrukowania przed całością**: dostaniesz krótki trzpień i pierścień z tym samym gwintem i luzem.
Ciasny gwint popraw polem **Luz gwintu trzpienia** (opcje zaawansowane), a nie siłą.

**Komora terenowa** ma gniazdo SMA w bocznej ściance, zamknięte dno i uszczelkę TPU na styku z talerzem. Wymaga gniazda SMA na nakrętkę, osłony na wkręty i dolnego mocowania z gwintem wewnętrznym;
gdy czegoś brakuje, program wymienia wszystkie braki naraz.

### Profil konstrukcji i faktury

**Zwykła**, **Wzmocniona** albo **Pancerna** ustawia naraz ściankę szkieletu, ściankę rury w osi, osłonę, płytę podstawy, śruby, żebra osłony i rowek uszczelki.
Pod listą program wymienia, co profil ustawia w bieżącej konfiguracji i co zmieniłeś ręcznie. **Przywróć wymiary profilu** cofa tylko te ręczne zmiany.

Profil to grubości części, a nie klasa wytrzymałości. Nikt tych części nie obciążał.

Faktury chwytu (molet prosty albo diamentowy) włączasz osobno dla osłony i dla komory albo brzegu talerza.

### Po kliknięciu „Zbuduj antenę”

- Komunikat wymienia wartości **dobrane przez program** w miejsce zera (na przykład `antena.stopka = 41,216`) i osobno wartości **wykonane inaczej, niż wpisano**, z powodem.
  Nazwy są takie jak w projekcie JSON.
- Gdy potem zmienisz cokolwiek w panelu, nad przyciskiem pojawia się pasek: model, wyniki i pliki eksportu pokazują poprzedni stan. Znika po ponownej budowie albo po cofnięciu zmiany.
- Zmiana samej mechaniki (ścianki, osłona, komora) nie stroi anteny od nowa i nie zmienia drutu.
- Jeśli budowa się nie uda, w dokumencie zostaje poprzedni model.

## Nowości 9.1

- **Terenowa puszka z uszczelką** do dipola i Delta Loop na linkach. Naciąg drutu bierze gruba korona z trzema uchami, a pod nią wisi skrzynka: słupy śrub na zewnątrz uszczelki, wpust, uszczelka TPU w rowku, pokrywa z moletem. Osobne pierścienie z TPU uszczelniają gniazdo i zaciski M5, a kabel bez gniazda przechodzi przez dławik. W nowych projektach jest domyślna. Do wyboru zostaje też puszka bez uszczelki, z odpływem.
- **Koniec z ostrymi krawędziami.** Drukowane części anten i modułów mają zaokrąglone naroża i fazy. Otwory i pasowania się nie zmieniły.
- **Gładkie izolatory.** Jajko, żebrowany i płytka mają nowe, obłe kształty, a wyloty kanałów rozszerzają się, żeby krawędź nie przecinała drutu ani linki.
- **Poprawiony błąd:** wkręt docisku rdzenia wystawał ponad brzeg puszki, więc pokrywa z 9.0 opierała się na jego łbie. Wnęka jest teraz głębsza.

## Nowości 9.0

- **Nowe izolatory do anten z drutu.** Drut leży na szerokim łuku, a nie na krawędzi otworu. Domyślne „jajko” działa jak ceramiczne: drut i linka przechodzą przez siebie, więc plastik jest ściskany, a po pęknięciu antena zostaje na linkach. Do wyboru są też izolator żebrowany i płytka.
- **Wytrzymałość w każdej antenie.** Nowa sekcja formularza ma trzy stopnie (zwykła, wzmocniona, pancerna) i trzy style: masywny, żebrowany i skręcany śrubami na wylot. Obejmuje uchwyty, skrzynki, obejmy, głowice, piasty, izolatory i puszkę. W stylu skręcanym maszt trzymają stalowe cybanty zamiast nakładki.
- **Mocniejsza puszka na linkach.** Drut ciągnie teraz ucho za ucho przez pełną belkę. W 8.0 całą siłę brała ścianka 4 mm.
- **Program podaje siły:** ile ciągnie drut przy silnym wietrze, ile trzymają części i ile kilogramów powiesić na próbę. Gdy zapas jest za mały, ostrzega.
- Osobne edytory (QFH, helisa, Wi‑Fi, uchwyty, stacja BS) mają przyciski „Zwykła, Wzmocniona, Pancerna”, które ustawiają grubości jednym kliknięciem.
- Nowy moduł w „Części i moduły”: mocny izolator jako osobna część.
- **Poprawiony błąd:** w pierwszym narożu każdej pętli (Quad, Delta Loop, pętla) rowek nie był rozwiercony, więc zagięty drut do niego nie wchodził. Dotyczy też wcześniejszych wersji. Jeśli masz już wydrukowany taki uchwyt, rozwierć to naroże wiertłem o średnicy rowka.

## Nowości 8.0

- **Radio FM ma z czego wybierać.** Do LPDA dochodzą dipol, dipol pętlowy, pętla, QQ, pionowa λ/4, 5/8 λ, J-pole, QFH na ramionach, Delta Loop, Moxon i Yagi. Wcześniej program odrzucał je, bo wymagał od samego odbiornika takiego dopasowania jak od nadajnika.
- **Pięć nowych anten:** dipol pętlowy z symetryzatorem 4:1 z kabla, pętla pełnofalowa, pionowa 5/8 λ z drukowanym karkasem cewki, J-pole i duża QFH na rurze PVC (także 137 MHz).
- **Anteny z drutu na fale krótkie mają porządną mechanikę:** drukowaną puszkę z uszami na drut i linkę, miejscem na symetryzator FT240-43 i gniazdem w dnie oraz grube izolatory końców i naroży.
- **LPDA:** drukowana kostka trzyma każdy dipol w obu rurkach, a śruba przez rurkę robi styk. Dotyczy elementów od Ø 6 mm; cieńsze nadal się wlutowuje.
- **Nowy rysunek „Drukuj i kup”:** obrazek i zadanie każdej drukowanej części, a obok lista zakupów.
- **Widać małe części w dużej antenie:** cienki drut ma stałą grubość na ekranie, a lista pod kartami przybliża wybraną część do druku.
- Nowa antena chowa poprzednie, bo wszystkie stoją w tym samym miejscu.
- W pasmach odbiorczych program podaje, ile decybeli traci najsłabsza stacja. Bardzo szerokie pasmo stroi pośrodku.
- Dipol i Delta Loop na linkach mają teraz domyślnie rdzeń zamiast linii λ/4 z kabla 75 Ω. Linię można nadal wybrać w opcjach zaawansowanych. Starsze projekty otwierają się bez zmian, a nowe części dostają po przebudowie.

## Nowości 7.1 — kompletna biblioteka mechaniczna

- Fabryczna biblioteka zawiera dziesięć modułów, w tym nową kostkę antenową na profil kwadratowy lub prostokątny (10–60 mm) dla rurki lub pręta Ø2–20 mm. Dwa sposoby mocowania: izolowany bez wiercenia elementu i centralny z jedną śrubą. Wymiary, ranty, luzy, wkładki i śruby regulowane.
- W karcie „Projekt” wybierz kategorię „Części i moduły”, następnie „Kostka antenowa na profil kwadratowy lub prostokątny”. Nie instaluj osobnego ZIP-a. W karcie „Biblioteka” widać, które moduły są wbudowane, a które własne. Identyczną wcześniejszą kopię modułu pomijamy bez kasowania; przy zmienionym kodzie pojawia się ostrzeżenie.
- Pozostałe moduły: obejma dwudzielna, krzyżak QQ, izolator przelotowy, uchwyt elementu, puszka zasilania wibratora, tulejka izolacyjna przez boom, wzornik wiercenia, piasta rozpórek i izolator końcówek Moxona.
- Kostka jest niezależną częścią do druku, nie zastępuje automatycznie uchwytów Yagi ani nie zmienia obliczeń RF. Zachowano format 4, obliczenia anten, licencję i wszystkie dotychczasowe moduły. Projekty nowej kostki otworzy także 7.0 z wcześniej zainstalowanym modułem 1.0; bez niego bryły pozostają w FCStd, ale edycja parametrów wymaga modułu. 7.1 to integracja istniejącego modułu, nie zmiana formatu.

## Nowości 7.0 — dalsza weryfikacja konstrukcyjna

- Wybór źródłowej geometrii: Moxon (S59EKL 433,5 MHz, Dressel 432,7 i 782 MHz, Cebik 145,9 i 435,6 MHz), prosty dipol (RSGB 145 i 435 MHz), Delta Loop (PD8JO 145,150 MHz), Ground Plane (wzory M0UKD z dłuższymi przeciwwagami). Dotychczasowe wzory nadal domyślne. Wymiary skalowane przez f_ref/f; średnice, szczeliny, mechanikę i zasilanie dobiera się osobno. Wybrany wzorzec nie działa dla odwróconego V; nie zastępuje wymiarów kąta.
- Okno „Teoria i wzory” zestawia nasz projekt z liczbami publikacji. Quad HB9V (145 i 432,2 MHz), GP KC1GHT i LB5JJ są porównaniami, nie gotowymi wzorcami: inne zasilanie, maszt lub definicja długości. W szczególności Quad z gamma match nie jest równoważny naszemu rozciętemu wibratorowi. Dla źródłowych helis Hecker 2425 MHz i Mictronics 5800 MHz są porównania średnicy osiowej, skoku, drutu, liczby zwojów oraz ustawień C/λ i kąta; bez odtworzenia pasków dopasowujących i reflektorów.
- Nazwa wzorca i ostrzeżenia o skalowaniu, średnicy lub wyłączonym dostrojeniu są również w komunikacie projektu i wykazie części.
- LPDA: poprawiono równanie (12) Hamwaves — impedancja startowa linii wynika z długości i średnicy najkrótszego, nie najdłuższego dipola. Gdy wzór daje niedodatnią impedancję, program odrzuca obliczenia z czytelnym komunikatem. Tabela JEEMECS 2019 (400–800 MHz, 8 dipoli) jest porównaniem przy zgodnym stosunku krańców pasma, nie gwarancją SWR. Konstrukcja OE3MZC 2 m/70 cm używa trzeciej harmonicznej, dlatego nie jest wzorcem szerokopasmowej LPDA.
- Bieńkowski i Lipiński, §5.6.2, s. 387–389 (Quad) oraz §5.5.3.8, s. 366–367 (helisa) — rozstaw i dopasowanie są zależne, helisa osiowa i normalna to różne mody.
- Format projektu 4: wersja 7.0 odczytuje formaty 2 i 3 oraz migruje 1.x. Nowe wybory i poprawione obliczenia nie dają się odtworzyć w 6.0; przed aktualizacją zachowaj kopie FCStd. Numer 7.0 wynika z tej zmiany formatu. Nie zmieniono geometrii QFH, dotychczasowych wzorców Yagi/Biquada ani licencji.
- Przykład na 70 cm: wybierz Moxon S59EKL, 433,5 MHz, drut Ø2 mm; dla Wi-Fi wybierz GP, M0UKD, 2400 MHz, drut Ø1 mm, dopasowanie wprost. Dla wykonania anteny włącz dostrajanie i zmierz gotową konstrukcję. Nie przenoś SWR autorów przez skalowanie.

## Nowości 6.0 — konstrukcje referencyjne dostępne jako geometria

- Pięcioelementowa Yagi: w sekcji Antena wybierz „Punkt wyjścia Yagi”: NBS (dotychczasowy), DK7ZB 50 Ω dla 4 lub 6 mm albo DG7YBN YBN 70-5m dla 6 mm. Rozstawy D1–D2 i D2–D3 mogą być różne; te dwie odległości pozostają stałe podczas strojenia.
- Biquad: w sekcji Antena wybierz AN-SOF (dotychczasowy), Martybugs 2400 MHz, DG5YGI 2442 MHz lub DG8GB/Kraus 5750 MHz (kalkulator przed optymalizacją). Wybrany wzorzec ustala bok, odległość i opcjonalnie rozmiar reflektora (DG5YGI 133 × 83 mm, Martybugs 123 × 123 mm, Kraus 60 × 60 mm). Średnicę, szczelinę i mocowania ustaw osobno.
- Warianty źródłowe można skalować przez f_ref/f. Teoria porównuje pozycje i długości Yagi, bok i wysokość Biquada oraz, gdy dostępne, rozmiary blachy. Ostrzega przy odmiennych średnicach. Dodatkowo porównanie wymiarów Double Biquada z Martybugs. Bieńkowski i Lipiński, WKŁ 1978, §6.3.5 (s. 467–469): skalowanie Yagi 144→432 MHz nie zachowuje automatycznie oddziaływań mocowań, ziemi i sztywności.
- Dla wzorców Yagi automatyczny dobór zasilania zaczyna od bezpośredniego wejścia 50 Ω; nadal można ręcznie wybrać transformator. Włącz „Dobierz wymiary symulacją”, żeby dopasować geometrię do faktycznego przewodnika. Wyłączenie pozostawia wymiary startowe; to nie certyfikowane kopie anten autorów.
- Przykład 70 cm: 430–440 MHz, Yagi 5 elementów, DK7ZB Ø4, drut 4 mm (bez izolacji), domyślna izolowana rurka. Wyłącz dobór tylko do porównania liczb. Przykład 5,75 GHz: Biquad DG8GB, drut 0,59 mm, reflektor źródłowy 60 × 60 mm, szczelina i złącze według własnego wykonania. Pomiary gotowych anten obowiązkowe dla weryfikacji modelu.
- Format projektu 3 jest nowy ze względu na nierównomierne rozstawy (starsza wersja nie zna tych wymiarów); 6.0 nadal czyta format 2 i 1.x. Przed aktualizacją zachowaj kopię projektu, jeżeli chcesz wrócić do wersji 5.2. Domyślne geometrie NBS, AN-SOF i QFH niezmienione. Licencja bez zmian.

## Zmiany 5.2 — literatura i poprawki po audycie RF

- W oknie Teoria i wzory: lokalna biblioteka 19 grup, z opisami źródeł pierwotnych i porównawczych, m.in. Bieńkowski i Lipiński, OE1KDA, DK7ZB, DG7YBN, DG5YGI. Nie jest to katalog w pełni zweryfikowanych presetów. Dla Biquada porównanie wymiarów osi drutu z DG5YGI (2442 MHz), również w edytorze Wi-Fi.
- Yagi krzyżowa: model dwóch linii 75 Ω i wspólnego wejścia 50 Ω z uwzględnieniem wzajemnej admitancji. Osie pionowych prętów zgodne z położeniem nośnika także dla izolatora; nie pomijamy tej geometrii w kluczu obliczeń. Model linii bezstratny, bez rzeczywistych złączy.
- Biquad Yagi: tuleje obejm dzielonych skrócone do 6 mm, zachowując możliwość wydruku i blokadę. Wariant 5,8 GHz zbadany w CAD; potrzebna próba wytrzymałości. Nie zastępować izolatora metalem.
- Double Biquad: długość cięcia i kąty liczone w 3D, rysunek pozostaje rzutem z adnotacją o odchyleniach. Długość po osi łamanej, nie po uwzględnieniu rzeczywistego promienia gięcia.
- Reflektor: kontrola zbieżności w środku pasma na skończonej kracie, zagęszczone przewody i krata (10 → 14 oczek na falę). Nie jest to pełna walidacja pola ani całego pasma.
- LPDA: liczba elementów zaokrąglana w górę, bez poprzedniego marginesu 0,05. Moxon: ostrzeżenie o przekroczeniu zakresu średnicy MoxGen.
- Teoria spirali i QFH Keen opisuje ich własną geometrię zamiast klasycznej QFH; dla helisy Kraus tylko w zakresie stosowalności. Geometria sprawdzonej przez użytkownika klasycznej QFH niezmieniona.
- Format projektu zachowany, stare wyniki rodzin z poprawionym modelem RF oznaczane jako wymagające ponownego przeliczenia. Wydanie rozwojowe, bez pomiarów fizycznych. Licencja bez zmian.

## Zmiany 5.1 — osprzęt w pobliżu pola anteny

Nowy projekt z częstotliwością środkową powyżej 800 MHz proponuje maszt GFRP i śruby wraz z nakrętkami obejmy z poliamidu. Dla konstrukcji z obejmą średnica startowa to Ø16 mm do 1 GHz i Ø12 mm powyżej 1 GHz. Ground Plane zachowuje średnicę potrzebną dla wtyku. To propozycje materiałowe, nie potwierdzona nośność; dobierz materiał i przekrój do warunków oraz obciążeń. Można nadal wybrać stal i metalowy maszt. Starsze zapisane projekty zachowują średnice i przy braku pól domyślną stal/metal.

Wykaz części złożenia antenowego określa materiał każdej śruby, wkrętu, nakrętki i podkładki. Gwintowany nośnik izolacyjny otrzymuje nakrętki i podkładki poliamidowe. Pozostałe krótkie wkręty stalowe nie znikają i są jawnie wymienione.

Po złożeniu audyt ostrzega o pominiętych metalowych elementach, maszcie, złączu i kablu. Dodatkowo sprawdza największy wymiar obwiedni każdej bryły osprzętu metalowego względem połowy fali w całym zadanym paśmie (margines przesiewowy ±20%). Oznacza możliwe sprzężenie, a nie obliczony rezonans; obejmuje także kierunki inne niż równoległy, a rzeczywisty wymiar masztu nie jest znany. Nie jest to dowód, że inne części są obojętne RF. Ostrzeżenia są widoczne w komunikacie, dokumentacji i zapisane w nowych projektach. W starszych plikach program zaleca ponowną budowę.

## Nowości 5.0 — wersja rozwojowa po przeglądzie DIY

- W kategorii **Części i moduły**: tulejka izolacyjna przez boom (dwie sztuki na element), otwarty wzornik wiercenia profilu lub rurki, piasta trzech lub czterech rozpórek i izolator końcówek Moxona.
- Nowy formularz Yagi, Yagi krzyżowej i Biquad Yagi proponuje kupną rurkę izolacyjną GFRP; dla domyślnej średnicy 4–12 mm (powyżej 300 MHz) także obejmy dzielone. Dla większych średnic pozostają wsuwane. Otwarcie wcześniejszego projektu zachowuje jego wartości.
- Ostrzeżenia RF oddzielają model walcowy metalu i założenie symetrii od rzeczywistego zachowania anteny. Nie obliczono wpływu dielektryków, gwintów, nakrętek i prądów wspólnych.
- Nowe części są samodzielnymi modelami parametrycznymi, nie automatycznym wariantem złożenia anteny. Nie zmieniono wzorów, siatki RF ani formatu zapisu.

## 1. Instalacja i aktualizacja

### Makrem
1. Wypakuj z ZIP-a sam plik `Instaluj.FCMacro`, a ZIP zostaw nierozpakowany.
2. We FreeCAD-zie: **Makro > Makra…**, wskaż folder z tym plikiem, wybierz go i kliknij **Wykonaj**.
3. Kliknij **Wybierz ZIP i zainstaluj…**, wskaż ZIP i uruchom FreeCAD ponownie.

![Okno instalatora](obrazy/m0_instalator.png)

Makro zmienia tylko folder `QFHStudio`. Poprzednia wersja trafia do kopii obok folderu `Mod`, a przycisk
**Przywróć poprzednią wersję** ją odzyska. Uszkodzona paczka niczego nie zmienia.

### Ręcznie
W konsoli Pythona FreeCAD-a wpisz `App.getUserAppDataDir()`. Usuń z podkatalogu `Mod` stary folder `QFHStudio` i rozpakuj tam ZIP.
Ma powstać `Mod/QFHStudio/InitGui.py`. Ścieżka z konsoli jest właściwa także dla Flatpaka, AppImage i Windows.

Przed aktualizacją zrób kopię plików FCStd: starsza wersja nie przeczyta nowego zapisu.

## 2. Pierwsza antena

![Panel z gotową anteną](obrazy/n1_panel.png)

1. Wybierz środowisko **Generator Anten**. Panel otworzy się po prawej.
2. Ustaw **Zastosowanie** i **Pasmo**. Możesz też wpisać własny zakres **Od** i **Do**: w całym tym zakresie program pilnuje SWR.
3. Wybierz **Antenę**. Lista zawiera tylko konstrukcje, które mają sens w tym paśmie. **Opcje zaawansowane** pokazują, co pominięto i dlaczego.
4. Ustaw średnicę drutu, złącze, nośnik i maszt. Wartości domyślne dają gotowy projekt.
5. Kliknij **Zbuduj antenę**. Liczenie trwa od kilku sekund do paru minut. **Przerwij** kończy bez zmian.
6. Przeczytaj ocenę na dole: ● spełniono, ▲ uwaga, ■ błąd.
7. Kliknij **STL** albo **3MF**. Metalu, śrub i złącza w tych plikach nigdy nie ma.

QFH, helisa i anteny Wi-Fi mają osobny edytor. Otwiera go przycisk **Ustawienia anteny…**.

- Zmiana masztu albo luzu nie zmienia prądów w antenie, więc model składa się od nowa bez liczenia. Zmiana metalowego nośnika uruchamia symulację.
- **Skala wykonania** to poprawka po pomiarze: zmierzony rezonans podzielony przez projektowany.
- **Zachowaj moje materiały…** zapamiętuje drut, nośnik, złącze i maszt, które masz w warsztacie.
- Zapisany projekt otwiera dwuklik na grupie w drzewie. Projekty z wersji 1.x też, bez zmiany wymiarów.
- **Wymiary…** porównuje każdą część z polem drukarki. Wpisz tam swoje X, Y i Z.
- Każda kontrolka ma podpowiedź po najechaniu. Przełącznik **Podpowiedzi techniczne** na górze je wyłącza.

## 3. Teoria i wzory

![Okno z teorią](obrazy/n3_teoria.png)

**Teoria i wzory…** pokazuje, skąd jest każdy wymiar: wzór z podstawionymi liczbami, wartość z teorii, wartość po symulacji, różnicę w procentach
i źródło. Niżej są dopasowanie do 50 Ω, wynik, powody poprawek i to, czego model nie obejmuje. **Zapisz PDF…** zachowuje całą stronę.

Wzory z książek są punktem startu. Powstały dla jednej średnicy przewodu i jednej częstotliwości, dlatego program liczy prądy metodą momentów
i poprawia kilka wymiarów. Jeśli chcesz wymiarów prosto ze wzorów, wyłącz **Dobierz wymiary symulacją** w opcjach zaawansowanych.

## 4. Złącze

![Podgląd złącza w modelu](obrazy/n2_zlacze.png)

Sekcja **Złącze i zasilanie** ma trzy rzeczy: rodzaj, miejsce i podgląd z rozstawem otworów.

| Rodzaj | Do jakiej częstotliwości |
|---|---|
| SMA z kołnierzem na 4 lub 2 otwory, SMA na nakrętkę, RP-SMA | 6000 MHz |
| N, kołnierz na 4 otwory | 3000 MHz |
| F na nakrętkę | 2200 MHz |
| BNC na nakrętkę | 1000 MHz |
| UHF (SO-239) | 150 MHz |
| Bez gniazda, kabel wychodzi z anteny | bez ograniczenia |

Złączy ponad ich granicą nie ma na liście. Miejsce zależy od anteny: skrzynka przy wibratorze, koniec nośnika, środek reflektora, zwarcie linii LPDA,
kołnierz pod promiennikiem GP albo ścianka lub dno puszki przy QFH, helisie i Wi-Fi.

**Pokaż złącze** chowa śruby, nośnik i maszt, robi plastik przezroczystym i przybliża widok do złotego gniazda. Drugie kliknięcie wraca do zwykłego widoku.

SMA i RP-SMA mają ten sam gwint, ale inny styk. Skręcą się ze sobą i nie zadziałają.

## 5. Nośnik, uchwyty i maszt

| Nośnik | Co powstaje |
|---|---|
| Gotowy profil, własna szerokość i wysokość | uchwyty nasuwane na profil kwadratowy albo prostokątny, dociskane wkrętami 2 × 10 od spodu |
| Gotowa rurka okrągła | te same uchwyty z okrągłym otworem o wpisanej średnicy |
| Gładki pręt izolacyjny | pełny pręt z GFRP, PVC, PA, POM lub innego izolatora, od Ø4 mm |
| Rurka izolacyjna | kupna rurka o podanej średnicy i grubości ścianki, od Ø4 mm |
| Nośnik drukowany | odcinki mieszczące się na drukarce i łączniki |
| Pręty gwintowane i drukowane tulejki | dwa pręty M3-M8 jeden nad drugim albo jeden, tulejki o długości równej odstępom, nakrętki na końcach |

### Wytrzymałość części

Sekcja **Wytrzymałość** jest w każdej antenie, zaraz pod złączem.

| Ustawienie | Do wyboru |
|---|---|
| Wytrzymałość drukowanych części | **Zwykła**, **Wzmocniona** albo **Pancerna**. Rosną ścianki, podpory, chwyt na maszcie i śruby |
| Sposób wzmocnienia | **Masywny**: grube, pełne ściany, najprostszy w druku. **Żebrowany**: cieńsze ściany, a do tego żebra i zastrzały. **Skręcany na wylot**: długie śruby ściskają warstwy druku, a maszt trzymają cybanty |
| Kształt izolatorów (dipol i Delta Loop na linkach) | **Jajko**, **Żebrowany** albo **Płytka** |

![Kształty izolatorów i style wzmocnienia](obrazy/wytrzymalosc.png)

Wydruk najłatwiej pęka między warstwami. Styl skręcany pomaga właśnie na to, a masywny i żebrowany usztywniają samą część. Powyżej 300 MHz śruby ściskające warstwy są z poliamidu, bo stal stałaby zbyt blisko drutu.

Grubsza ściana jest mocniejsza dopiero z odpowiednim wydrukiem: co najmniej 5 obrysów i wypełnienie od 40%, a izolatory i puszka 100%. Materiał to PETG albo ASA. PLA mięknie na słońcu.

Gdy grubsze części nie mieszczą się w małej antenie, program odmawia i mówi, co zmienić. Powyżej 300 MHz dodatkowy plastik może obniżyć rezonans, a symulacja go nie liczy.

#### Puszka zasilania na linkach

![Terenowa puszka zasilania](obrazy/puszka_terenowa.png)

Dipol i Delta Loop na linkach mają w **Złącze i zasilanie → Puszka zasilania** dwie odmiany:

| Odmiana | Co dostajesz |
|---|---|
| **Terenowa, z uszczelką TPU** (domyślna w nowych projektach) | Uszczelka 2,2 × 2,6 mm w rowku, ścisk 15%, pierścienie pod gniazdem i zaciskami M5, dławik na kabel, gdy nie ma gniazda |
| **Bez uszczelki, z odpływem** | Ta sama puszka bez rowka. Brzeg uszczelniasz silikonem, a w dnie jest otwór Ø 3 mm na skropliny |

Jak ją złożyć:

1. Korpus drukuj tylną ścianą do stołu, pokrywę gładką stroną do stołu, z PETG albo ASA. Uszczelki drukuj z TPU 95A, płasko, z wypełnieniem 100%. W eksporcie 3MF są w osobnym pliku.
2. Przykręć gniazdo od dołu, z pierścieniem TPU pod kołnierzem. Gniazda na nakrętkę mają własny O-ring.
3. Włóż śruby M5 łbem do środka. Na zewnątrz idą kolejno: pierścień TPU, szeroka podkładka Ø 15 mm, nakrętka, koniec drutu, druga nakrętka.
4. Załóż rdzeń z uzwojeniem na słupek i dociśnij wkrętem M3 × 10.
5. Włóż torebkę żelu krzemionkowego. Uszczelkę ułóż w rowku na sucho, szerokim spodem w dół.
6. Dziewięć wkrętów M3 × 10 dokręcaj na krzyż i po trochu, aż pokrywa dotknie korpusu na całym obwodzie.

**Szczelność jest policzona, a nie sprawdzona.** Zanim zawiesisz antenę, zamknij w puszce suchą chusteczkę i zanurz ją na 30 minut w wodzie.

#### Izolatory i siły

Naprężenia obliczone dla siły 300 N i drutu Ø 2,26 mm, metodą elementów skończonych (`testy/naprezenia_izolatorow.py`). Materiał jest w obliczeniu pełny i jednorodny. Podana wartość to naprężenie, które przekracza mniej niż 10 mm³ plastiku. Wersja 9.0 podawała maksimum z jednego punktu, więc tych liczb nie porównuj z poprzednimi:

| Kształt | Zwykły | Wzmocniony | Pancerny | Plastik (wzmocniony) |
|---|---|---|---|---|
| Jajko | 5,2 MPa | 3,3 MPa | 2,7 MPa | 43 cm³ |
| Żebrowany | 4,9 MPa | 3,4 MPa | 2,6 MPa | 85 cm³ |
| Płytka | 7,5 MPa | 5,3 MPa | 4,2 MPa | 56 cm³ |
| Korona puszki | 6,9 MPa | 4,3 MPa | 3,2 MPa | cała puszka 215 cm³ |

Jajko jest tak samo mocne jak żebrowany, a zużywa połowę plastiku. Żebrowany ma za to najdłuższą drogę prądu po powierzchni, więc lepiej znosi deszcz, brud i dużą moc.

Najsłabszym miejscem jest nacisk cienkiego drutu na plastik. Program przyjmuje 10 MPa na stałe i z tego podaje nośność. Drut ciągnie według obliczenia dla wiatru 108 km/h i zwisu 3%: Delta Loop na 49 m ok. 110 N, dipol na 40 m ok. 330 N razem z puszką i kablem. Wynik dla twojej anteny jest w komunikacie po zbudowaniu.

**To są obliczenia. Nikt jeszcze nie zerwał takiego izolatora.** Zanim powiesisz antenę, obciąż każdy izolator i ucho na ziemi ciężarem podanym w kolejności montażu.

## Montaż z obejmami i pokrywą do wyboru (4.0)

W Yagi-Uda, Yagi krzyżowej, Moxonie, dipolu sztywnym i Biquad Yagi wybierz nośnik **Gładki pręt izolacyjny** lub **Rurka izolacyjna**, a poniżej **Uchwyty na gładkim nośniku → Dzielone na śruby M3**. Program zachowuje osie przewodników i dodaje dolne obejmy oraz śruby nylonowe M3 z nakrętkami. Obejmy zakładasz promieniowo; nie trzeba zdejmować sąsiednich elementów. Nie ściskaj cienkiej rurki aż do deformacji. Obejma masztu, kołnierz reflektora i osobna płytka złącza zachowują poprzednią konstrukcję.

Dla Yagi-Uda, Yagi krzyżowej, Moxona, dipola, QQ i Delty wybierz **Złącze i zasilanie → Pokrywa puszki wibratora** (dipol i Delta na linkach mają zamiast niej puszkę terenową, opisaną wyżej): na wkręty, na wkręty z płaską uszczelką TPU 1 mm albo zatrzaskowa. Pokrywa jest dopasowana do właściwej lokalizacji zasilania; otwory, przejścia ramion i dopasowanie RF nie zmieniają położenia. Zatrzaski są po bokach, mają płytkie kieszenie i wymagają próbki. Uszczelka płaska nie zapewnia szczelności całej puszki — osobno zabezpiecz przepusty.

Eksport 3MF z uszczelką tworzy dwa pliki, odpowiednio na tworzywo sztywne i TPU. W STL uszczelka jest osobną częścią. Wczytaj plik uszczelki oddzielnie i wybierz właściwy profil TPU. Domyślne opcje montażu zachowują zachowanie wersji 3.0.

Nie ma jeszcze automatycznych dzielonych piast QQ/Delty ani dwóch gładkich nośników w złożeniu anteny; samodzielny moduł uchwytu obsługuje dwa pręty. Biquad z reflektorem, GP, LPDA, QFH, helisa i Wi-Fi mają inne rozwiązania zasilania. Brak fizycznej próby śrub, zatrzasków, uszczelki, obciążeń wiatrem i pomiarów RF.

### Czy metalowy nośnik psuje antenę
To zależy od miejsca. Program stawia metal tylko w płaszczyźnie symetrii anteny, bo nie ma tam pola elektrycznego wzdłuż nośnika i pręt nie działa jak kolejny element.
Zostaje wpływ grubości: metal wypiera pole magnetyczne, więc indukcyjność elementów trochę maleje. Symulacja to liczy i poprawia wymiary.

Biquad Yagi na 2,4 GHz, te same druty, pręty M4:

| Gdzie jest pręt | SWR w paśmie | Zysk |
|---|---|---|
| bez prętów | 1,62 | 13,0 dBi |
| dwa pręty w środku pętli, tak jak w programie | 1,68 | 13,0 dBi |
| te same pręty 2 mm wyżej | 1,70 | 13,0 dBi |
| te same pręty 6 mm wyżej | 2,46 | 13,0 dBi |
| jeden pręt 4 mm nad środkiem ósemek | 2,20 | 12,6 dBi |
| jeden pręt 6-10 mm nad środkiem ósemek | 3,7 | 10,5-11,4 dBi |
| metalowy profil 10 × 10 mm pod środkiem ósemek | 2,73 | 9,5 dBi |

Wiersze z przesuniętym prętem nie zawierają małego wpływu grubości, który dolicza się dodatkowo.

- Metalowe pręty przez środki pętli Biquad Yagi są wariantem eksperymentalnym. Powyższe liczby dotyczą konkretnego uproszczonego modelu, nie stanowią uniwersalnej tolerancji. Domyślna jest teraz rurka izolacyjna.
- Profil albo rurka pod środkiem ósemek musi być z laminatu, PVC albo drewna.
- Nie umieszczaj metalowego wspornika przy szczelinie P1-P2 i kablu bez osobnej weryfikacji wpływu na antenę.
- W polu **Materiał nośnika** wybierz, co masz. Dla materiału, który nie przewodzi, symulacja pomija nośnik.

**Obejma na maszt** to dwuczęściowy zacisk na pionową rurę. Przy antenach z reflektorem wspornik przykręca się do blachy.
**Luz pasowania** dotyczy całej średnicy otworu. Wydrukuj najpierw jeden uchwyt i sprawdź go.

LPDA nie ma osobnego nośnika, bo dwie metalowe rurki są zarazem nośnikiem i linią zasilającą. W Yagi krzyżowej prętów nie ma na liście:
obrócone uchwyty trzeba osadzić na wspólnym profilu.

## 6. Rysunki i dokumentacja

![Rysunek złożeniowy](obrazy/n5_zlozenie.png)

Karta **Rysunki** ma cztery arkusze: **Złożenie** z numerami i wykazem części, **Zasilanie** z punktami P1 i P2 oraz linią dopasowującą,
**Elementy** z długościami i gięciami, **Złącze** z otworami. **Powiększ…** otwiera arkusz w osobnym oknie.

![Zasilanie wibratora](obrazy/n5_zasilanie.png)

**Zapisz dokumentację…** tworzy:

| Plik | Zawartość |
|---|---|
| `…_rysunki.pdf` i SVG | wszystkie arkusze |
| `…_teoria.pdf` | wzory, źródła, wartości po symulacji |
| `…_instrukcja.pdf` | cięcie, kolejność składania, zasilanie, wykaz części |
| `…_wykaz.csv` | lista części i zakupów |
| `…_szablon_blachy_1_1.svg` | reflektor z otworami do przyklejenia na blachę |
| `…_projekt.json` | parametry i wyniki |

Drukuj szablon w skali 100% i sprawdź linijką wymiar kontrolny. **STEP całego złożenia…** zapisuje także metal i części kupne.

## 7. Wyniki

![Wyniki](obrazy/n4_wyniki.png)

Karta **Wyniki** pokazuje SWR na gnieździe, impedancję samej anteny i charakterystykę. Pas w tle to twoje pasmo.
To symulacja metalu w powietrzu. Plastik zwykle obniża rezonans, dlatego zostaw zapas na elemencie zasilanym i przytnij go według pomiaru.

Program liczy każdą antenę na dwóch siatkach. Gdy wyniki się różnią, pisze „wynik niepewny” zamiast udawać dokładność.

## 8. Edytor QFH i helisy

![QFH w edytorze](obrazy/m2_antena.png)

Kliknij zestaw, na przykład **L1 + L5, jedna QFH**, i **Zbuduj antenę**. Edytor ma te same przyciski: **Teoria i wzory…**, **Pokaż złącze** i kartę **Rysunki**.
Helisa ma pod reflektorem linię λ/4 z kabla 75 Ω, która zamienia jej ok. 140 Ω na 50 Ω.

![Wyniki QFH](obrazy/m3_wyniki.png)

**Zapisz raport, rysunki i instrukcję PDF…** w karcie **Wyniki** dodaje wykaz drutów, wyniki CSV i model `QFH_model.s1p` do porównania z VNA.
**Zapisz serię długości** liczy antenę dla drutów od -10 do +10%. To plan próby warsztatowej, a nie jej wynik.

## 9. Druty i lutowanie QFH
- **W osi** to długość elektryczna i geometryczna. **Uciąć** to ta długość plus zapas na lutowanie, po 5 mm na lutowany koniec.
- Gięcia mierz od początku uciętego drutu.
- A to duża pętla, B mała. A1 i B1 łączysz z żyłą (P1), A2 i B2 z ekranem (P2). Na dole łączysz A1 z A2 oraz B1 z B2.
- Pętle A i B krzyżują się na dole bez styku.
- **Znaki ramion na brzegu walca** (Szkielet, opcje zaawansowane) dodają nacięcia: jedno przy A1, dwa przy B1, trzy przy A2, cztery przy B2.
- Zamiana końców tylko jednej pętli kieruje wiązkę w dół, chociaż SWR zostaje dobry.
- Napis „Gotowość elektryczna: nie” zobaczysz tylko w starych projektach z układem fazującym. Nowych takich anten program nie proponuje.

## 10. Podstawa i osłona QFH

![Mocowanie](obrazy/m4_mocowanie.png)

**Złącze Studio** to wspólny opis dla anteny i obudowy: gwint G 1/2 z kanałem w osi, inne gwinty, kołnierz na 2 albo 4 wkręty, bagnet i obejma.

- **Nakrętka od środka**: antena się nie obraca, więc przewód się nie skręca. To ustawienie domyślne.
- **Wkręcany w ściankę**: podłącz przewód dopiero po dokręceniu.
- Kanał 11 mm przepuszcza gotowy wtyk SMA. Panel ostrzega, gdy wtyczka nie przejdzie albo zostaje za mało plastiku.
- G to gwint rurowy walcowy. Nie pasuje do NPT ani do stożkowego R/BSPT.
- **Próbka do sprawdzenia pasowania** drukuje małe kawałki obu stron. Zrób ją przed całością.

Osłona może być walcem, ostrołukiem, kopułą albo stożkiem, na wkręty, gwint, bagnet lub zatrzaski. Zalecane: wkręty, naturalny PETG albo ASA,
ścianka 1-2 mm, odstęp od drutu 5-15 mm. Uszczelka i odpływ są osobnymi opcjami. Szczelności projekt nie gwarantuje,
a wpływ osłony na rezonans trzeba zmierzyć.

## 11. Połączenie z obudową

![Stacja](obrazy/m9_stacja.png)

1. Zbuduj antenę ze **Złączem Studio** w tym samym dokumencie co obudowa.
2. Otwórz **Połącz antenę z obudową** i kliknij **Weź złącze z zaznaczonej anteny**.
3. Zaznacz płaską ścianę i kliknij **Weź zaznaczoną ścianę obudowy**. W razie potrzeby przesuń złącze.
4. **Wykonaj gniazdo**. Oryginalna obudowa zostaje bez zmian i tylko się ukrywa.
5. **Złóż stację z zaznaczoną anteną**. Program sprawdzi zgodność stron i kolizje.
6. **Zapisz obudowę z gniazdem**. Użyj tego przycisku zamiast zwykłego eksportu, bo sprawdza, czy siatka gwintu jest szczelna.

Jeśli ścianka ma inną grubość niż założona w antenie, panel to powie. Popraw ją w złączu anteny i zbuduj antenę ponownie.
Do tego samego gniazda pasuje każda antena z tym samym złączem, na przykład GNSS i Wi-Fi.
Gdy obudowa ma już inne złącze, użyj sekcji **Przejściówka do innego złącza**.

## 12. Anteny Wi-Fi 2,4 GHz

![Wi-Fi](obrazy/m6_wifi.png)

| Antena | Kierunek | SWR w modelu | Zysk w modelu | Trudność |
|---|---|---|---|---|
| Monopol z przeciwwagami | dookólna | do 1,2 | 1,8 dBi | mała |
| Dipol tulejowy | dookólna | do 1,3 | 1,5 dBi | średnia |
| Kolinearna | dookólna, bardziej płaska | do 2,0 | 4 dBi | duża |

- Biquady są w głównym panelu, razem z reflektorem o prawdziwych wymiarach.
- Zacznij od monopolu. Długości drutów dobiera symulacja tej anteny, a nie wzór dla QFH.
- Linia „Z kablem” pokazuje, jak bardzo SWR zależy od długości przewodu. Duża różnica oznacza prąd na ekranie.
- Nadajnik Wi-Fi może pogorszyć odbiór GNSS. Bezpiecznej odległości nie da się podać bez próby: porównaj C/N0 z Wi-Fi wyłączonym i włączonym.

## 12a. Osobne uchwyty antenowe i puszki

Wybierz pasmo Części i moduły, następnie Uchwyt elementu anteny albo Puszka zasilania wibratora. Włącz moduł w Bibliotece, jeśli jest ukryty. Uchwyt ma wersję skręcaną na jeden lub dwa gładkie nośniki oraz zatrzaskową na jeden. W puszce ustaw ramiona, kabel lub przepust gniazda, uszy montażowe i pokrywę. Uszczelka TPU dotyczy tylko pokrywy; przepusty wymagają osobnego uszczelnienia. Próbki zatrzasków i pasowania są konieczne.

W Biquadach opcja zaawansowana „Dostrój z rzeczywistą blachą” dodaje lokalny krok optymalizacji na skończonym reflektorze. Symulacja wciąż nie obejmuje dielektryków, strat kabla ani wszystkich metalowych części mocujących.

## 13. Uchwyty SMA

![Uchwyt SMA](obrazy/m7_uchwyt.png)

1. Wybierz złącze i **zmierz je suwmiarką**. Liczby z kart katalogowych są punktem startowym, a grubość kołnierza zawsze zmierz.
2. Wybierz konstrukcję: wsuwany od góry lub z boku, dzielony z pokrywą, wspornik na nakrętkę albo na kołnierz.
3. Wydrukuj **próbkę pasowania**: kieszeń kołnierza, otwór gwintu, pilot i otwór przelotowy.
4. Ustaw uchwyt współrzędnymi albo na zaznaczonej ścianie. Możesz sprawdzić kolizje i połączyć go z bryłą.

Złącze trzyma kieszeń i zawleczka, a przewód opaska zaciskowa, więc siły nie idą przez lutowanie.
Pilot 1,8 mm pod wkręt 2 mm sprawdził się w praktyce; 2,4 i 2,7 mm to propozycje do próby.

## 14. Kanał na przewód

![Kanał](obrazy/m8_kanal.png)

Wpisz punkty trasy, po jednym w wierszu, albo zaznacz wierzchołki modelu. Zakręty dostają łuki o podanym promieniu gięcia.
**Sam znajdź drogę** omija zaznaczone bryły trasą z najwyżej dwoma załamaniami. Kanał otwarty i z pokrywą musi być płaski,
a rurka może iść w trzech wymiarach.

## 15. Stacja BS w obudowie rurowej

![Stacja BS](obrazy/m10_rura.png)

Ikona z rurą i dwiema antenami albo **Generator Anten > Stacja BS w obudowie rurowej**. Przycisk **Zbuduj stację** tworzy rurę na LC29H-BS
i NodeMCU-32, QFH L1 + L5 na górze i QFH Wi-Fi pod spodem.

- Na każdym końcu możesz wybrać nową antenę, gotową QFH z dokumentu albo głowicę z gniazdem G 1/2 dla innych anten.
- Dwuklik na antenę otwiera jej własny panel. Po zmianie głowica zostaje na końcu rury.
- STL i 3MF w tym panelu zapisują całą stację, uszczelki z TPU osobno.

Druk, druty i składanie opisuje `docs/STACJA_BS.pdf`.

## 16. Druk i montaż
- Orientacja w plikach STL i 3MF jest już ustawiona. Kopułę i ostrołuk drukuje się krawędzią na stole. Kopuła zwykle wymaga podpór, ostrołuk nie.
- Uszczelki z TPU są w osobnym pliku 3MF.
- Gwinty drukuj warstwą do 0,2 mm. Gdy są za ciasne, zwiększ luz promieniowy, zamiast skalować całą część.
- Montaż: druty, lutowanie, pomiar SWR bez osłony, osłona, drugi pomiar.

## 17. Strojenie po wydruku
Zmierz antenę NanoVNA i zapisz S1P z zapasem 15% z każdej strony pasma. **Popraw skalę z pliku S1P** porówna krzywą z modelem
i zmieni wymiary następnego wydruku. Pomiar SWR nie dowodzi polaryzacji RHCP.

## 18. Gdy coś nie działa
| Objaw | Co zrobić |
|---|---|
| Nie widać środowiska | Sprawdź, czy istnieje `Mod/QFHStudio/InitGui.py`, bez podwójnego folderu |
| Czerwony komunikat | Szczegóły są w **Widok > Panele > Widok raportu** |
| L5 słabsze od L1 | `docs/AUDYT_RF.md`: kolejność sprawdzania i próba A/B |
| Rezonans za nisko | To normalny wpływ plastiku. Popraw skalę z pomiaru |
| Gniazdo nie powstaje | Kołnierz musi cały leżeć na płaskiej ścianie; przesuń go albo zmniejsz |
| Druty w pliku ze starszej wersji | Kliknij antenę dwukrotnie w drzewie, wtedy zamienią się w podgląd |

## 19. Czego program nie wie
Symulacja liczy goły metal w powietrzu: bez plastiku, osłony, strat, masztu i konkretnego gniazda. Reflektor helisy jest nieskończony.
Nie wykonano pomiarów radiowych, prób szczelności ani wydruków pasowania tej wersji.
