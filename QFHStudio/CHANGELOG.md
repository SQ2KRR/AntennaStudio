# Historia zmian

## 13.0 — 1.01.2027

Wydanie do prób. Numer 13.0, bo dochodzi dokumentacja modelu i wspólny układ panelu. Anteny, obliczenia i format projektu są takie same jak w 12.0.

- **Dokumentacja…** Nowy przycisk na dole panelu opisuje zbudowany projekt: rysunek złożeniowy z numerami części, lista części drukowanych i kupnych (metal, śruby, złącza), widok rozstrzelony, wnętrze w przekroju, kolejność składania, podłączenie kabla, ustawienia i wykaz materiałów. Zapiszesz ją w PDF albo w jednym pliku HTML. Kolejność składania i zasilanie to te same zdania co w instrukcji danej anteny. Rysunki wykonawcze drutów, arkusz „Drukuj i kup” i wyniki obliczeń zostają w kartach **Rysunki** i **Wyniki**.
- **Lista anten z rysunkami.** Każda rodzina z katalogu, antena QFH i antena Wi-Fi ma na liście swój znak, także w panelach „QFH i helisa” oraz Wi-Fi.
- **Przełącznik Prosty | Zaawansowany** u góry karty **Projekt** zastępuje pole „Opcje zaawansowane”. Kroki **Zastosowanie**, **Pasmo** i **Antena** są ponumerowane, a pasek **Co robi to ustawienie?** opisuje pole pod myszą także przy wyłączonych dymkach. Wszystko wygląda i działa tak samo jak w pozostałych dodatkach.
- **Zbuduj antenę** stoi pierwszy i ma całą szerokość panelu, a **Przerwij**, zapis STL i 3MF oraz **Dokumentacja…** są pod nim.
- Sprawdzono w FreeCAD 26.3 pod Linuksem, w oknie na wirtualnym ekranie. Skryptów `sprawdz_*` z 12.0, poza `sprawdz_okno.py`, nie powtarzano. Nie sprawdzono w Windows, we Flatpaku ani w FreeCAD 1.1.3. Niczego nie wydrukowano.

## 12.0 — 31.12.2026

Wydanie do prób. Numer 12.0, bo projekt JSON ma nowy format (wersja 2), którego 11.0 nie przeczyta. Pliki z 10.0 i 11.0 otwierają się w 12.0.

**Poprawność budowy QFH**

- **Model nie zmienia się po cichu.** Każda wartość, którą program wykonał inaczej, niż wpisano, trafia do komunikatu po budowie razem z powodem, a wartości dobrane w miejsce zera są wymienione osobno. Nazwy są takie jak w projekcie JSON, na przykład `mechanika.komora_wysokosc: 20 → 36`.
- **Znacznik nieaktualnego modelu.** Po każdej zmianie ustawień panel mówi, że model, wyniki i pliki eksportu pokazują poprzedni stan.
- **Wymiary z suwmiarki niczego nie przestawiają.** Włączenie trybu wypełnia pola wymiarami anteny z panelu, a wyłączenie zostawia dobór D/H, skrętu i kalkulator tak, jak były. W 11.0 wyłączenie zerowało wymiary po strojeniu i zaokrąglało D/H. Pola pamiętają sześć miejsc po przecinku.
- Helisa, spirala i dwie anteny wyłączają wymiary z suwmiarki jawnie, z komunikatem.
- **Wyszarzone pole mówi dlaczego** i co je odblokuje.
- Przycisk drutu jest zaznaczony tylko wtedy, gdy suwak ma jego średnicę. Dla 2,5 mm² to 1,784 mm; własna średnica nie zaznacza żadnego.
- Wczytanie wzorca albo projektu przy zbudowanej antenie pyta, czy ją zastąpić, czy otworzyć nowy dokument.
- Gotowy zestaw wybrany po wzorcu nie dziedziczy już jego gwintu, komory terenowej ani faktur.
- **Nieudana budowa nie zostawia połowy modelu.** Zestaw, którego nie da się zbudować, jest odrzucany przed pierwszą zmianą w dokumencie. Błąd w trakcie budowy wycofuje transakcję i przywraca poprzedni model.
- Projekt JSON anteny strojonej zawiera wymiary po strojeniu, więc opisuje to, co zbudowano. Wczytany z pliku buduje się bez ponownego strojenia.

**Połączenie szkieletu z talerzem**

- **Cztery konstrukcje na jednej liście:** wsuwana na dwa wkręty, wkręcana w talerz, z nakrętką od spodu i szkielet w jednej bryle z talerzem. W ostatniej powstaje jedna bryła z drożnym kanałem kabla, a osłona i komora zostają zdejmowane.
- **Gwinty trzpienia M10 × 1 i M12 × 1,5** obok M16, M20, M24, M30 i M36. Małe mają mniejszy kanał kabla; program mówi, gdy nie przejdzie przez niego zaciśnięty wtyk SMA.
- **Próbki pasowania** trzpienia i nakrętki dla wybranego rozmiaru.
- **Odmowa z konkretnym powodem:** za cienka ścianka pod gwintem, za wąski kanał na kabel, kołnierz pod drutami, nakrętka między słupkami komory. Program nigdy nie zmienia wybranego gwintu sam.
- **Kołnierz i O-ring.** W 11.0 rowek O-ringu leżał 0,45–0,63 mm od gwintu. Teraz po obu stronach rowka zostaje co najmniej 1,2 mm: kołnierz M20 ma Ø 31 mm zamiast 28, a O-ring 24 × 2 mm zamiast 22 × 2. Części 11.0 i 12.0 nie są w tym miejscu wymienne.
- **O-ring 6 × 1 mm pod gniazdo SMA** w komorze terenowej. O-ringi są częściami modelu i trafiają do wykazu jako kupne.
- Instrukcja montażu ma kroki dla każdej konstrukcji, a rysunek przekroju bierze wymiary z tej samej tabeli co bryły.

**Profile konstrukcji**

- Jedna tabela profili Zwykła, Wzmocniona i Pancerna dla wszystkich edytorów (`profile.py`).
- **Profil pancerny naprawdę pogrubia rurę szkieletu:** 3 mm zamiast 2. Nowe pole „Ścianka rury w osi”; zero zostawia dobór jak w 11.0.
- Panel pokazuje, które wymiary ustawia profil i które zmieniłeś ręcznie. Przycisk „Przywróć wymiary profilu” cofa tylko te zmiany.

**Projekt JSON**

- Format `GeneratorAnten-QFH-2` z opisem w `docs/FORMAT_JSON.md`. Pliki w wersji 1 otwierają się; brakujące pola dostają wartości, przy których model wychodzi jak w 11.0.
- Błąd wczytania podaje ścieżkę pola, jego wartość i dozwolony zakres z jednostką. Program wymienia brakujące i nieznane pola, odrzuca `NaN`, nieskończoności, obce pliki i pliki z nowszego programu.
- Edytor tekstu ma przycisk „Sprawdź”, a po błędzie tekst zostaje do poprawy.
- Zapis najpierw do pliku tymczasowego: przerwany zapis nie niszczy poprzedniego projektu.
- Definicja złącza montażowego to nadal osobny plik; wczytana w złym miejscu dostaje komunikat, gdzie pasuje.
- **Seria z zakresem i krokiem.** Każda seria trafia do nowego podkatalogu i nie nadpisuje poprzedniej.

**Tłumaczenia**

- Sekcje dodane w 10.0 i 11.0 są przetłumaczone na angielski i rosyjski: 241 nowych wpisów w każdym katalogu, każda kontrolka ma podpowiedź.
- Nowy test sprawdza komplet kluczy, pola formatowania, alfabet w każdym katalogu i napisy, które omijają tłumaczenie.

**Czego 12.0 nie robi**

Lista jest w `docs/ZGODNOSC_12_0.md`. Najważniejsze: nie ma osobnej średnicy drutu z izolacją, nowych faktur ani integracji z Wzorami Powierzchni, podwójna QFH L1/L5 zachowuje ostrzeżenie z 11.0, a żadnej części nikt jeszcze nie wydrukował ani nie zmierzył.

## 11.0 • wydanie do prób

Nowy sposób montażu z dociskiem od dołu, komora SMA z pierścieniem TPU, molet diamentowy i serie JSON uzasadniają zmianę głównego numeru. Zachowano odczyt poprzedniego formatu JSON i wartości domyślne starszych dokumentów FCStd. Wersja eksperymentalna. Szczegóły w docs/RTK_TEREN.md.


## 10.0 — wersja próbna

Wymiary ręczne, projekt JSON, profile terenowe, molet prosty i gwinty wymiennej stopki. Wzorce RTK 95/100/105%. Zmiana głównego numeru ze względu na nowy tryb projektowania.

## 9.1 — 31.12.2026

- **Terenowa puszka z uszczelką** do dipola i Delta Loop na linkach. Naciąg drutu bierze gruba korona z trzema uchami, a pod nią wisi skrzynka: słupy śrub na zewnątrz uszczelki, wpust, uszczelka TPU w rowku, pokrywa z moletem. Osobne pierścienie z TPU uszczelniają gniazdo i zaciski M5, a kabel bez gniazda przechodzi przez dławik. W nowych projektach jest domyślna. Do wyboru zostaje też puszka bez uszczelki, z odpływem.
- **Koniec z ostrymi krawędziami.** Drukowane części anten i modułów mają zaokrąglone naroża i fazy przy stole i na wierzchu. Otwory i pasowania się nie zmieniły. Części ze starszych edytorów (QFH, helisa, Wi‑Fi, uchwyty, stacja BS) są bez zmian.
- **Gładkie izolatory.** Jajko, żebrowany i płytka mają nowe, obłe kształty, a wyloty kanałów rozszerzają się, żeby krawędź nie przecinała drutu ani linki.
- Zaciski M5 są u góry puszki, blisko uszu, z szeroką podkładką i dwiema nakrętkami. Pokrywę trzyma dziewięć śrub M3 × 10.
- **Poprawiony błąd:** wkręt docisku rdzenia wystawał ponad brzeg puszki, więc pokrywa z 9.0 opierała się na jego łbie. Wnęka jest teraz głębsza.
- **Każda drukowana część anteny sprawdza swoją siatkę przy budowie.** Musi być szczelna i bez trójkątów, które się przecinają. Gdy ozdobna krawędź to psuje, program sam robi prostszą. Dzięki temu zapisują się do STL także części, z których 9.0 nie umiała zrobić pliku: słupek żebrowanego biquada na 863 MHz i uchwyty pętli QQ na 70 cm w stylu skręcanym.
- **Poprawiony błąd:** w jednoczęściowym uchwycie pętli na 2,4 GHz zatrzaski pokrywy nie miały miejsca i nie dało się jej założyć.
- W stylu skręcanym do nakrętek skrzynki wchodzi teraz klucz nasadowy.
- **Lista „Część do druku”** pokazuje część od przodu i lekko z góry. Wcześniej kamera patrzyła na nią od tyłu i od spodu.
- Dodatek nadal niczego nie potrzebuje: puszka jest częścią Generatora Anten i nie korzysta z żadnego innego dodatku.
- Projekty z 9.0 otwierają się bez zmian w ustawieniach. Po przebudowie dostają nową puszkę bez uszczelki; włączysz ją w polu „Puszka zasilania”. Wymiary anten i symulacja są te same.

## 9.0 — 31.12.2026

- **Nowe izolatory do anten z drutu.** Drut leży na szerokim łuku, a nie na krawędzi otworu. Domyślne „jajko” działa jak ceramiczne: drut i linka przechodzą przez siebie, więc plastik jest ściskany, a po pęknięciu antena zostaje na linkach. Do wyboru są też izolator żebrowany i płytka.
- **Wytrzymałość w każdej antenie.** Nowa sekcja formularza ma trzy stopnie (zwykła, wzmocniona, pancerna) i trzy style: masywny, żebrowany i skręcany śrubami na wylot. Obejmuje uchwyty, skrzynki, obejmy, głowice, piasty, izolatory i puszkę. W stylu skręcanym maszt trzymają stalowe cybanty zamiast nakładki.
- **Mocniejsza puszka na linkach.** Drut ciągnie teraz ucho za ucho przez pełną belkę. W 8.0 całą siłę brała ścianka 4 mm.
- **Program podaje siły:** ile ciągnie drut przy silnym wietrze, ile trzymają części i ile kilogramów powiesić na próbę. Gdy zapas jest za mały, ostrzega.
- Osobne edytory (QFH, helisa, Wi‑Fi, uchwyty, stacja BS) mają przyciski „Zwykła, Wzmocniona, Pancerna”, które ustawiają grubości jednym kliknięciem.
- Nowy moduł w „Części i moduły”: mocny izolator jako osobna część.
- **Poprawiony błąd:** w pierwszym narożu każdej pętli (Quad, Delta Loop, pętla) rowek nie był rozwiercony, więc zagięty drut do niego nie wchodził. Dotyczy też wcześniejszych wersji. Jeśli masz już wydrukowany taki uchwyt, rozwierć to naroże wiertłem o średnicy rowka.
- Starsze projekty otwierają się bez zmian w ustawieniach i mają stopień „zwykła”. Po przebudowie dostają nową puszkę i nowe izolatory. Wymiary anten i symulacja są te same.
- Numer 9.0, bo to duża nowa możliwość. Wersje 8.x otworzą projekt z 9.0, ale pominą ustawienia wytrzymałości.

## 8.2 — 31.12.2026

- Po angielsku i rosyjsku obok polskiej nazwy jest dopisek, co dodatek robi: **Generator Anten (Antenna Generator)**. Widać go na liście środowisk, w menu i na stronie projektu. Po polsku nazwa jest bez zmian.
- Anteny i obliczenia są takie same jak w 8.1.

## 8.1 — 31.12.2026

- Anteny i obliczenia są takie same jak w 8.0.
- **Panel zawsze otwiera się na pełną wysokość okna po prawej**, na zakładce obok „Zadań”. Wcześniej pusty panel „Zadania” zabierał miejsce i dodatek kulił się w dolnym rogu.
- Wygląd jest wspólny dla wszystkich dodatków SQ2KRR: ten sam nagłówek z przyciskami „?”, „◐” (wygląd), flagą i „☰”, te same kolory pól, list i przycisków.
- Przycisk „◐” daje cztery ustawienia: Auto (jak FreeCAD), Jasny, Ciemny i Wysoki kontrast. Wybór działa od razu we wszystkich dodatkach. Auto rozpoznaje teraz ciemny motyw FreeCAD, więc znikły białe pola na ciemnym tle.
- Szerokość panelu jest zapamiętywana i wspólna. Panel odpięty lub przeniesiony zostaje tam, gdzie go położysz.

## 8.0 — 31.12.2026

- **Radio FM ma z czego wybierać.** Do LPDA dochodzą dipol, dipol pętlowy, pętla, QQ, pionowa λ/4, 5/8 λ, J-pole, QFH na ramionach, Delta Loop, Moxon i Yagi. Wcześniej program odrzucał je, bo wymagał od samego odbiornika takiego dopasowania jak od nadajnika.
- **Pięć nowych anten:** dipol pętlowy z symetryzatorem 4:1 z kabla, pętla pełnofalowa, pionowa 5/8 λ z drukowanym karkasem cewki, J-pole i duża QFH na rurze PVC (także 137 MHz).
- **Anteny z drutu na fale krótkie mają porządną mechanikę:** drukowaną puszkę z uszami na drut i linkę, miejscem na symetryzator FT240-43 i gniazdem w dnie oraz grube izolatory końców i naroży.
- **LPDA:** drukowana kostka trzyma każdy dipol w obu rurkach, a śruba przez rurkę robi styk. Dotyczy elementów od Ø 6 mm; cieńsze nadal się wlutowuje.
- **Nowy rysunek „Drukuj i kup”:** obrazek i zadanie każdej drukowanej części, a obok lista zakupów.
- **Widać małe części w dużej antenie:** cienki drut ma stałą grubość na ekranie, a lista pod kartami przybliża wybraną część do druku.
- Nowa antena chowa poprzednie, bo wszystkie stoją w tym samym miejscu.
- W pasmach odbiorczych program podaje, ile decybeli traci najsłabsza stacja. Bardzo szerokie pasmo stroi pośrodku.
- Dipol i Delta Loop na linkach mają teraz domyślnie rdzeń zamiast linii λ/4 z kabla 75 Ω. Linię można nadal wybrać w opcjach zaawansowanych. Starsze projekty otwierają się bez zmian, a nowe części dostają po przebudowie.

## 7.4 — 31.12.2026

- **Przycisk języka z flagą w nagłówku panelu.** Do wyboru: Auto (jak FreeCAD), polski, angielski i rosyjski. Wygląda tak samo we wszystkich dodatkach SQ2KRR.
- Wybór języka jest wspólny: zmiana w jednym dodatku działa w pozostałych. Program proponuje ponowne uruchomienie FreeCAD, żeby cały interfejs zmienił się naraz.
- Anteny i obudowy są takie same jak w 7.3.

## 7.3 — 30.12.2026

- Program, rysunki, instrukcje, teoria i raporty po polsku, angielsku i rosyjsku. Język zmienisz w menu dodatku: „Język”. Po zmianie uruchom FreeCAD ponownie.
- Stacja BS: dławik wychodzi po stronie przeciwnej do masztu. Wcześniej był pod siodłem i trafiał w prosty maszt.
- Stacja BS: sanki mają okna otwarte do krawędzi, więc przewód anteny ma gdzie wyjść z głowicy.
- Sanki NodeMCU pasują do płytki 48,3 × 25,6 mm i mają ograniczniki boczne.
- Projekty z wersji 7.2 otwierają się bez zmian. Po przebudowie starsza stacja dostaje poprawioną rurę i sanki.

## 7.2 — 30.12.2026

- Dodatek można zainstalować i aktualizować z menedżera dodatków FreeCAD. Adres repozytorium podajesz raz w ustawieniach menedżera.
- Program korzysta z warstwy Qt dostarczanej przez FreeCAD.
- Instrukcja stacji BS opisuje dwa znane błędy obudowy. Geometria nie zmieniła się.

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

28 grudnia 2026. Poprawki po audycie masztu i osprzętu.

## Zmiany 5.1 — osprzęt w pobliżu pola anteny

Nowy projekt z częstotliwością środkową powyżej 800 MHz proponuje maszt GFRP i śruby wraz z nakrętkami obejmy z poliamidu. Dla konstrukcji z obejmą średnica startowa to Ø16 mm do 1 GHz i Ø12 mm powyżej 1 GHz. Ground Plane zachowuje średnicę potrzebną dla wtyku. To propozycje materiałowe, nie potwierdzona nośność; dobierz materiał i przekrój do warunków oraz obciążeń. Można nadal wybrać stal i metalowy maszt. Starsze zapisane projekty zachowują średnice i przy braku pól domyślną stal/metal.

Wykaz części złożenia antenowego określa materiał każdej śruby, wkrętu, nakrętki i podkładki. Gwintowany nośnik izolacyjny otrzymuje nakrętki i podkładki poliamidowe. Pozostałe krótkie wkręty stalowe nie znikają i są jawnie wymienione.

Po złożeniu audyt ostrzega o pominiętych metalowych elementach, maszcie, złączu i kablu. Dodatkowo sprawdza największy wymiar obwiedni każdej bryły osprzętu metalowego względem połowy fali w całym zadanym paśmie (margines przesiewowy ±20%). Oznacza możliwe sprzężenie, a nie obliczony rezonans; obejmuje także kierunki inne niż równoległy, a rzeczywisty wymiar masztu nie jest znany. Nie jest to dowód, że inne części są obojętne RF. Ostrzeżenia są widoczne w komunikacie, dokumentacji i zapisane w nowych projektach. W starszych plikach program zaleca ponowną budowę.

# Historia zmian • 5.0

28 grudnia 2026. Wersja rozwojowa.

## Nowości 5.0 — wersja rozwojowa po przeglądzie DIY

- W kategorii **Części i moduły**: tulejka izolacyjna przez boom (dwie sztuki na element), otwarty wzornik wiercenia profilu lub rurki, piasta trzech lub czterech rozpórek i izolator końcówek Moxona.
- Nowy formularz Yagi, Yagi krzyżowej i Biquad Yagi proponuje kupną rurkę izolacyjną GFRP; dla domyślnej średnicy 4–12 mm (powyżej 300 MHz) także obejmy dzielone. Dla większych średnic pozostają wsuwane. Otwarcie wcześniejszego projektu zachowuje jego wartości.
- Ostrzeżenia RF oddzielają model walcowy metalu i założenie symetrii od rzeczywistego zachowania anteny. Nie obliczono wpływu dielektryków, gwintów, nakrętek i prądów wspólnych.
- Nowe części są samodzielnymi modelami parametrycznymi, nie automatycznym wariantem złożenia anteny. Nie zmieniono wzorów, siatki RF ani formatu zapisu.

# Historia zmian • 4.0

27 grudnia 2026. Nowa duża możliwość — warianty montażu wybierane w projekcie anteny, a nie tylko jako niezależne moduły. Nowy numer główny; stare projekty zachowują domyślne wsuwane uchwyty i skręcane pokrywy.

- Dzielone obejmy z dwiema śrubami nylonowymi M3 × 12 w Yagi-Uda, Moxon, dipolu sztywnym, Yagi krzyżowej i Biquad Yagi; średnice izolacyjne Ø4–12 mm sprawdzane w CAD.
- Pokrywy puszek wibratora w Yagi, Moxon, dipolu, Yagi krzyżowej, QQ i Delcie: wkręty, płaska uszczelka TPU lub zatrzaski.
- Oddzielne pliki 3MF dla sztywnych części i uszczelek TPU. Zestaw STL pozostaje rozdzielony.
- Zasilanie i położenie przewodników bez zmiany. Nowe części w wykazie i złożeniu, instrukcja dopasowana.
- Przy nowych wariantach nie potwierdzono parametrów fizycznych; dalsze zadania w STAN_PROJEKTU.md.

# Historia zmian • 3.0

27 grudnia 2026. Nowe niezależne moduły konstrukcyjne i nowe wartości pól nośnika; poprzednia wersja nie zna tych nowych nastaw. Dlatego nowy numer główny.

- Gładkie pręty i rurki izolacyjne od Ø4 mm; GFRP, PVC, PA, POM i inne; rzeczywista ścianka rurki w bryle i wykazie.
- Niezależny moduł uchwytu elementu na jeden lub dwa nośniki, skręcany lub zatrzaskowy.
- Niezależny moduł puszki zasilania wibratora z pokrywą na wkręty lub zatrzaski, opcjonalnym rowkiem i uszczelką TPU, otworami na ramiona i przewód lub gniazdo.
- Biquad: dokładniejsza długość przedniej części metalowego pręta w modelu RF i opcjonalne końcowe strojenie na skończonej blasze.
- Wynik teorii pokazuje również zysk realizowany po niedopasowaniu do 50 Ω.
- Opisuje ograniczenia: brak modelu dielektryka, wciąż uproszczony model nośnika metalowego, brak pomiarów i prób wydruku.

# Historia zmian • 2.1

27 grudnia 2026. Zmienia się tylko druga cyfra, bo pliki działają w obie strony między 2.0 i 2.1.

## Poprawione błędy
- **Metalowy profil lub rurka pod środkiem Biquad Yagi.** Wersja 2.0 na to pozwalała, a SWR rósł wtedy do ok. 3 i zysk spadał o ok. 3 dB. Teraz ten nośnik ma opis „laminat, PVC albo drewno, nie metal”.
- **Dwa metalowe pręty obok siebie** działały jak linia dwuprzewodowa. W Delcie na 23 cm podnosiły SWR z 1,31 do 2,84, a w dipolu na 2,4 GHz z 1,51 do 2,33. Teraz stoją jeden nad drugim, w płaszczyźnie symetrii.
- **Symulacja nie widziała metalowego nośnika.** Teraz liczy go razem z drutami i dobiera do niego wymiary, we wszystkich antenach z nośnikiem.
- Podkładki dwóch prętów M8 zachodziły na siebie.
- Za grube pręty przy 5 GHz i w małej Delcie wchodziły w śruby gniazda albo pokrywę skrzynki. Teraz program odmawia i mówi, co zmienić.

## Nowe
- Pole **Materiał nośnika**: metal albo materiał, który nie przewodzi.
- W oknie **Teoria i wzory** część „Wpływ nośnika na antenę”: dlaczego metal może tam być, wzór, źródła i porównanie z nośnikiem i bez.

Projekt z 2.0 po otwarciu wygląda jak dawniej. Kliknij **Zbuduj antenę**, żeby policzyć go z nośnikiem.

# Historia zmian • 2.0

27 grudnia 2026. Numer główny rośnie, bo zmienia się obsługa, a projektów z 2.0 nie odczyta starsza wersja. Projekty z 0.1-1.3 nadal się otwierają, bez zmiany wymiarów.

## Nazwa
Dodatek nazywa się teraz **Generator Anten**. Nazwa i wersja są zapisane tylko w `package.xml`. Folder `QFHStudio`, pakiet, klasy i polecenia zostają, bo odwołują się do nich zapisane pliki.

## Nowe
- Jeden silnik dla Yagi, QQ, Moxona, Delty, biquadów, LPDA, Yagi krzyżowej, GP i dipola: wzór ze źródłem, dobór wymiarów metodą momentów, SWR, zysk, tłumienie tyłu, kontrola na gęstszej siatce.
- Dopasowanie do 50 Ω w projekcie: wprost, linia λ/4 z jednego kabla 75 Ω albo z dwóch. Yagi krzyżowa ma policzony trójnik i skrętność.
- Okno **Teoria i wzory** dla każdej anteny, także QFH, helisy i Wi-Fi.
- Osiem rodzajów złączy, wybór miejsca, podgląd w panelu i przycisk **Pokaż złącze**.
- Nośnik: gotowy profil o własnej szerokości i wysokości, rurka, nośnik drukowany albo pręty gwintowane z drukowanymi tulejkami. Obejma na maszt.
- Reflektory biquadów mają prawdziwe wymiary, otwory i szablon wiercenia 1:1.
- Rysunki: złożenie z wykazem części, zasilanie wibratora, elementy, złącze. Zapis do PDF i SVG, do tego teoria, instrukcja i wykaz CSV.
- QFH, helisa i Wi-Fi: gniazdo na ściance albo dnie puszki, jako osobna część.
- Helisa ma pod reflektorem linię λ/4 z kabla 75 Ω.

## Usunięte z nowych projektów
| Co | Dlaczego |
|---|---|
| QFH Keena, spirala płaska, helisy dwu- i czteroramienne | wymagają symetryzatorów i przesuwników fazy, których program nie projektuje |
| QFH poniżej 300 MHz, helisa poniżej 1150 MHz | formy nie mieszczą się na stole 220 mm |
| Biquad z edytora Wi-Fi | zastąpiony biquadem z prawdziwym reflektorem |
| Wzorniki gięcia Biquad Yagi i Double Biquad | zastąpione kompletnymi antenami |
| Pasma AM długie i średnie, 3 cm, Wi-Fi 6 GHz | żadna antena z programu nie daje tam kompletnego projektu |
| Karta Zasilanie z kalkulatorem linii, SDK/SZABLON_ANTENY | linia jest liczona razem z anteną |

Stare pliki z tymi antenami nadal się otwierają i przebudowują.

# Historia zmian • 1.3

Delta Loop ma narożniki z otworami na odciągi. Wzorniki Biquad Yagi i Double Biquad przeliczają wymiary. QQ ma regulowaną ściankę, wzmocnienia i opcję M3 dla drukowanej ramki. Stare grupy zachowują geometrię do przebudowy. Przed przebudową sprawdź ustawienia. W starszej wersji nowe parametry nie sterują przebudową.

Sprawdzono w FreeCAD 1.0 geometrię katalogu oraz przypadki 1296 MHz, w tym przelot i przestrzeń pod podkładki Ø7 mm dla rury i profilu 12 mm. Nie sprawdzono fizycznego wykonania, wytrzymałości, strojenia ani pracy z FreeCAD 26.3 Flatpak.

# Historia zmian • 1.2

Opisy zastosowania, pasma i zakresów w katalogu oraz edytorach. Pomiar brył w widoku i panelu, lista wymiarów części, opcjonalne pola FCStd i ustawienia przestrzeni drukarki.

# Historia zmian • 1.1

Przywrócono prawą stronę, oddzielono karty dodatku od Modelu i Zadań oraz przeniesiono generowanie poza obszar przewijania. Bluetooth nie ładuje już wstępnie L1. Zakończony wątek nie blokuje następnego wyboru. Niezmieniony zapis projektów.

# Historia zmian • 1.0

Naprawiono też odbicie lustrzane obróconych brył w FreeCAD 1.0 oraz zgodność zapisu PDF z Qt 5.

27 grudnia 2026. Nowy katalog zastosowań, panel po lewej, dymki, QQ i Yagi, dodatkowe rodziny i wzorniki, rozstawy, podział profili, obejmy, edycja grup, wykazy, schematy, API i przykłady modułów. Zachowano dotychczasowe edytory oraz nazwy obiektów.

# Historia zmian

## 0.3.3-beta.1 (26 grudnia 2026)

### Dodane
- **Stacja BS w obudowie rurowej**: rura z sankami na LC29H-BS i NodeMCU-32, dławik PG7-PG13,5 z prawdziwym gwintem, siodło na maszt,
  uszczelki z TPU, próbka. Na końcach dowolne QFH z dokumentu albo głowica z gniazdem G 1/2. Osobny panel i eksport całej stacji.
- Gotowa para anten: QFH L1 + L5 i QFH Wi-Fi 2,4 GHz tej samej budowy, policzone razem.
- Mocowanie „Głowica obudowy rurowej” i osłona ostrołukowa, którą drukuje się bez podpór.
- Uszczelka osłony z TPU dla głowicy rury (dotąd tylko rowek na sznur) oraz odpływ w szczycie osłony odwróconej.
- docs/STACJA_BS.pdf: części, druty, składanie, połączenia, zawieszenie.

Pozostałe anteny i ich wymiary są bez zmian.

## 0.3.2-beta.1 (26 grudnia 2026)

### Dodane
- **Złącze Studio**: wspólny opis złącza anteny i obudowy (JSON z wersją i kontrolą wymiarów). G 1/2, G 3/4, G 1, M20, M25,
  kołnierze, bagnet, obejma; kanał w osi, uszczelka, nakrętka, próbki obu stron.
- **Połączenie z obudową**: gniazdo w zaznaczonej ścianie dowolnej bryły, pomiar ścianki, złożenie stacji ze sprawdzeniem kolizji,
  przejściówka między dwoma złączami.
- **Anteny Wi-Fi 2,4 GHz**: monopol, dipol tulejowy, biquad, kolinearna. Własny model, wpływ długości kabla, uchwyty SMA i osłony.
- **Dokumentacja drutów**: długości z zapasem, gięcia, końce, trzy widoki, rozwinięcie, schemat połączeń, wykaz CSV, instrukcja PDF.
- Tabela wszystkich pasm GNSS w raporcie, seria długości od -10 do +10%, diagnostyka słabego L5 (docs/AUDYT_RF.md).
- Osłony: kopuła i stożek, mocowanie na bagnet, zatrzaski i gwint, dodatkowa wysokość, wentylacja, osłona także nad reflektorem.
- Kanał na przewód po punktach z łukami, z pokrywą albo jako rurka, z automatycznym omijaniem brył.
- Znaki ramion na brzegu walca, tryb prosty i zaawansowany, instrukcja PDF ze zrzutami.

### Zmienione
- Uchwyty SMA napisane od nowa: edytowalne obiekty, wymiary z kart katalogowych, zawleczka, siodełko na opaskę, próbka pasowania.
  Uchwyty utworzone w 0.3.1 otwierają się jako zwykłe bryły.
- Instalator sprawdza paczkę przed zmianą, przywraca starą wersję po błędzie i ma przycisk powrotu.
- 3MF zapisuje uszczelki z TPU w osobnym pliku. Zapis FCStd ma wersję schematu 4.

### Naprawione
- Antena LHCP z reflektorem dostawała lewy gwint mocujący.
- Siatki niektórych gwintów miały na dnie zwoju szczeliny o zerowej szerokości.
- Obrócona w dokumencie część zapisywała się do STL w obróconym położeniu.
- Okno podpowiedzi nie blokuje już programu.

## 0.3.1-beta.1 (26 grudnia 2026)
- Generator uchwytów i prostych kanałów, podpowiedzi, makro instalacyjne.

## 0.3.0-beta.1 (25 grudnia 2026)
Nowa nazwa: Antenna Studio. Zmiany wynikają z audytu wersji 0.1.0 oraz z uwag po pierwszym wydruku.

### Dodane
- Helisa osiowa z 1, 2 lub 4 ramionami, także stożkowa, oraz spirala płaska Archimedesa i logarytmiczna z 2 lub 4 ramionami.
  Do nich szkielety, reflektor, podstawy i komora, dobór wymiarów i szablon SVG 1:1.
- Przełącznik drutów w podglądzie i eksport 3MF.
- Rejestr modeli: źródło, zakres, jednostki, założenia, niepewność i test pilnujący każdego wzoru.
- Osobna ocena każdego kryterium, kontrola zbieżności siatki, zysk realizowany, także od wybranej elewacji.
- Model w formacie Touchstone (S1P, S2P, S4P) do porównania z VNA.

### Naprawione
- Druty trafiały do plików 3MF i STL przy eksporcie poleceniem FreeCAD-a, nawet ukryte. Teraz nie mają bryły.
- Podpora anteny zewnętrznej mogła przeciąć drut wewnętrznej (podwójna QFH na rurze ze wspornikami). Budowa kończyła się błędem.
- Rura ze wspornikami przy części wymiarów nie dawała się skleić. Po poprawce 180 z 180 losowych układów powstało poprawnie.
- Eksport próbuje więcej dokładności siatki, bo przy części wymiarów FreeCAD gubił w niej całą ścianę.
- Antena Keena dla wąskiego pasma wychodziła smukła i prawie nie promieniowała w zenicie. Dobór D/H sprawdza teraz także zysk.
- Siatka anteny Keena była za rzadka: reaktancja różniła się od zbieżnej o ok. 20 Ω.
- SWR i AR nie są już sztucznie ograniczane. Wynik niefizyczny ma status błędu, a nie wielką liczbę.
- Pomiar S1P z |S11| ≥ 1 jest odrzucany.

### Zmienione
- **Domyślnie nie ma kalibracji** (skala 1,00). Wcześniej nowy projekt dostawał 0,93. Zapisane projekty zachowują swoją skalę.
- Cel zysku dotyczy zysku realizowanego, czyli po odjęciu strat niedopasowania. Dawny wynik na styk może teraz go nie spełniać.
- Strojenie najpierw spełnia cele AR i zysku, a dopiero potem poprawia SWR.
- Zapis FCStd ma wersję schematu 3.

## 0.2.0-beta.1 (25 grudnia 2026)

### Naprawione
- Najechanie kursorem na suwak zmieniało wartość. Motyw FreeCAD-a włącza śledzenie myszy, a suwak nie sprawdzał przycisku.
- Zmiana częstotliwości mogła po cichu zmienić szerokość pasma.
- Dwie anteny stojące obok siebie nakładały się w widoku, a wewnętrzna traciła obrót względem zewnętrznej.
  Wydruki z 0.1.0 są poprawne, błąd dotyczył położenia w dokumencie.
- Scalanie ścian potrafiło uszkodzić dobrą bryłę.
- Pliki STL stoją teraz dokładnie na stole.

### Dodane
- Dobór D/H i skrętu do pasma, z blokadą i limitem wymiarów. Wcześniej program zmieniał tylko obwody pętli.
- Pasmo podawane granicami albo środkiem, pasma GNSS, dwa rozłączne okna dla jednej anteny.
- Gęsty skan końcowy i rozdzielne zakresy, w których cele są naprawdę spełnione.
- Antena Keena jako osobna topologia z własnym zasilaniem.
- Walec ażurowy, rura ze wspornikami, podział na segmenty, szablony do gięcia.
- Podstawy: prawdziwe gwinty G i metryczne, obejma, płyty, króciec. Próbka gwintu.
- Osłona, rowek na uszczelkę, odpływ, komora LNA, zacisk kabla.
- Zakładka wyników z wykresami, eksport CSV, JSON, instrukcji i STEP, odczyt pomiaru S1P.
- Pasek postępu i przerywanie obliczeń.

### Zmienione
- Panel ma zwijane sekcje i zakładki Projekt oraz Wyniki.
- AR jest liczony fizycznie, niezależnie od kierunku polaryzacji; zła skrętność to osobne ostrzeżenie.
- Program mówi o każdej wartości, którą musiał ograniczyć.
- Zapis FCStd ma wersję schematu 2. Projekty z 0.1.0 są przenoszone automatycznie.

## 0.1.0 (25 grudnia 2026)
- Pierwsza wersja: pojedyncza i podwójna antena, walec i skrzydła, strojenie obwodów, eksport STL.

## Uzupełnienie publikacyjne 29.12.2026

Własny kod: MIT. Panel ustawień automatycznie przyjmuje czytelny rozmiar po otwarciu, z zachowaniem innych doków. W teście Qt poza FreeCAD panel osiągnął 461 × 900 pikseli; pełna próba w FreeCAD pozostaje do wykonania.
