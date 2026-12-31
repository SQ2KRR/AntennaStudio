# Generator Anten 11.0

## 11.0 • QFH z nakrętką, molet diamentowy i serie pomiarowe

W panelu QFH i helisa wybierz **RTK 100% · nakrętka**, następnie **Użyj wzorca** i **Zbuduj antenę**. Podstawowe modele z gwintem bezpośrednim nadal są dostępne. Warianty 95, 100 i 105% mają jednakowy przekrój drutu i nominalny gwint M20×1,5. Tryb z nakrętką wymaga terenowej komory z bocznym SMA na nakrętkę, osłony na wkręty oraz niezależnego dolnego gwintu wewnętrznego. Wariant ma zamknięte dno. Instrukcję zawiera docs/RTK_TEREN.md.

Przełącznik wskazań wysokości przelicza osie na wymiary zewnętrzne i odwrotnie. Średnica zawsze zawiera drut. Edytor JSON sprawdza definicję przed wczytaniem. Funkcja serii zapisuje trzy projekty w wybranym folderze bez nadpisywania. Skaluje osie pętli i przelicza współczynniki przy skali wydruku 1. Przy wczytywaniu starszego JSON zachowuje jego kalibrację. Wymiary z suwmiarki wyłączają automatyczne strojenie. Dodatkowe wzorce L1, L5, 137 MHz i helisa 2,4 GHz są ustawieniami początkowymi do strojenia.

Wybór profilu ustawia grubości i liczbę żeber. Wzór prosty lub diamentowy można wybrać osobno na osłonie i komorze SMA. Podziałka jest orientacyjna, aby liczba rombów na obwodzie była całkowita. Wąski pas na samym talerzu bez komory pozostaje prosty. W Rysunkach dostępny jest przekrój stopki. Dobór gwintu jest uruchamiany przyciskiem, nie zmienia wymiarów roboczych anteny.


## Wariant 10.0 z bezpośrednim wkręcaniem

W panelu QFH i helisa wybierz RTK 100%, następnie „Użyj wzorca RTK” i „Zbuduj antenę”. Zastosowanie wzorca rozpoczyna nowy projekt. Można też otworzyć model FCStd po instalacji dodatku. Wzorce są w qfh_studio/wzorce. Przy zmianie rozmiaru anteny wybierz osobny wzorzec, nie skaluj STL. Gwinty i drut mają zachować wymiary.

W trybie suwmiarki średnicę mierz po drucie. Domyślne wysokości mierzone są między osiami drutu. Jeśli suwmiarką objąłeś również drut na obu końcach, zaznacz pomiar zewnętrzny i wpisz odczyty ponownie. Wymiary zastępują automatyczne strojenie. Porównaj L1, L5 i czas do FIX w tych samych warunkach. Osłona, dielektryk i montaż mogą zmienić wynik. Historyczne pliki 10.0 dla 95/105% zmieniają skalę wydruku, więc symulacja nie opisuje różnicy między wydrukami.

JSON projektu jest osobny od JSON złącza. Zapisuje ustawienia panelu QFH i helisy, bez historii, wyników i zmian wykonanych ręcznie w bryłach. W trybie ręcznym edytuj wymiary_mm. Trzy liczby w mm mają pierwszeństwo przed współczynnikami pętli. W trybie automatycznym program po wczytaniu może ponownie dobrać geometrię.

Szkielet RTK ma gwint M20×1,5 o długości 12 mm i przelot Ø12 w trzpieniu. Dobierz O-ring 22×2 mm (średnica wewnętrzna × przekrój) do rowka czołowego Ø21,4–26,6 mm o głębokości 1,6 mm. Wkręć szkielet z wolnym końcem przewodu, zanim przylutujesz przewód do bocznego SMA. Nie skręcaj przewodu. Pod urządzeniem pozostaje niezależny gwint wewnętrzny G 1/2. Sprawdź najpierw parę próbną z tego samego materiału, w tej samej orientacji i z tymi samymi ustawieniami druku. Luz promieniowy 0,15 mm to punkt wyjścia.

Szkielet gwintowany wymaga pojedynczej QFH na skrzydłach lub wspornikach, bez segmentacji, z osłoną. Dobór rozmiaru jest ręczny. Uszczelkę osłony drukuj osobno z TPU. W profilu pancernym stosuj dołączony profil TPU zamiast sznura 2 mm. Wkręty pokrywy leżą poniżej rowka. Przed drukiem dobierz podpory, szczególnie pod kołnierzem i w komorze. Pliki STL zawierają wyłącznie części drukowane. Wymiary i montaż nowej stopki sprawdzaj w modelu 3D, starsze rysunki i opisy mogą wskazywać mocowanie wsuwane. Uszczelnienie SMA, styku komory z talerzem i dolnego przyłącza wymaga osobnego sprawdzenia. Nie deklarujemy klasy IP ani odporności mechanicznej.


## Nowości 9.1

- **Terenowa puszka z uszczelką** do dipola i Delta Loop na linkach. Naciąg drutu bierze gruba korona z trzema uchami, a pod nią wisi skrzynka: słupy śrub na zewnątrz uszczelki, wpust, uszczelka TPU w rowku, pokrywa z moletem. Osobne pierścienie z TPU uszczelniają gniazdo i zaciski M5, a kabel bez gniazda przechodzi przez dławik. W nowych projektach jest domyślna. Do wyboru zostaje też puszka bez uszczelki, z odpływem.
- **Koniec z ostrymi krawędziami.** Drukowane części anten i modułów mają zaokrąglone naroża i fazy. Otwory i pasowania się nie zmieniły.
- **Gładkie izolatory.** Jajko, żebrowany i płytka mają nowe, obłe kształty, a wyloty kanałów rozszerzają się, żeby krawędź nie przecinała drutu ani linki.
- **Poprawiony błąd:** wkręt docisku rdzenia wystawał ponad brzeg puszki, więc pokrywa z 9.0 opierała się na jego łbie. Wnęka jest teraz głębsza.

![Terenowa puszka zasilania](docs/obrazy/puszka_terenowa.png)

## Nowości 9.0

- **Nowe izolatory do anten z drutu.** Drut leży na szerokim łuku, a nie na krawędzi otworu. Domyślne „jajko” działa jak ceramiczne: drut i linka przechodzą przez siebie, więc plastik jest ściskany, a po pęknięciu antena zostaje na linkach. Do wyboru są też izolator żebrowany i płytka.
- **Wytrzymałość w każdej antenie.** Nowa sekcja formularza ma trzy stopnie (zwykła, wzmocniona, pancerna) i trzy style: masywny, żebrowany i skręcany śrubami na wylot. Obejmuje uchwyty, skrzynki, obejmy, głowice, piasty, izolatory i puszkę. W stylu skręcanym maszt trzymają stalowe cybanty zamiast nakładki.
- **Mocniejsza puszka na linkach.** Drut ciągnie teraz ucho za ucho przez pełną belkę. W 8.0 całą siłę brała ścianka 4 mm.
- **Program podaje siły:** ile ciągnie drut przy silnym wietrze, ile trzymają części i ile kilogramów powiesić na próbę. Gdy zapas jest za mały, ostrzega.
- Osobne edytory (QFH, helisa, Wi‑Fi, uchwyty, stacja BS) mają przyciski „Zwykła, Wzmocniona, Pancerna”, które ustawiają grubości jednym kliknięciem.
- Nowy moduł w „Części i moduły”: mocny izolator jako osobna część.
- **Poprawiony błąd:** w pierwszym narożu każdej pętli (Quad, Delta Loop, pętla) rowek nie był rozwiercony, więc zagięty drut do niego nie wchodził. Dotyczy też wcześniejszych wersji. Jeśli masz już wydrukowany taki uchwyt, rozwierć to naroże wiertłem o średnicy rowka.

![Kształty izolatorów i style wzmocnienia](docs/obrazy/wytrzymalosc.png)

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

Dodatek do FreeCAD-a. Wybierasz pasmo i antenę, a program liczy wymiary, dobiera je symulacją i buduje kompletny projekt:
metal, uchwyty do druku 3D, nośnik, obejmę na maszt, złącze i rysunki. Dawniej nazywał się Antenna Studio, a wcześniej QFH Studio.

![Panel z gotową anteną](docs/obrazy/n1_panel.png)

## Nowości 4.0

- Dzielone obejmy na pojedynczy nośnik izolacyjny w pięciu rodzinach, bez punktowego docisku do rurki.
- Pokrywy puszek wibratora na wkręty, z uszczelką TPU albo zatrzaskowe w sześciu rodzinach.
- Osobny plik 3MF dla uszczelki TPU.
- Poprzednie sposoby mocowania pozostają domyślne. Więcej w [opisie nośników i uchwytów](docs/NOSNIKI_I_UCHWYTY.md).

## Co dostajesz dla każdej anteny
- **Teoria i wzory…** • skąd jest każdy wymiar: wzór, podstawione liczby, źródło i wartość po symulacji.
- **Złącze** • rodzaj, miejsce montażu, podgląd i przycisk, który pokazuje je w modelu.
- **Nośnik i maszt** • gotowy profil o własnej szerokości i wysokości, gotowa rurka, nośnik drukowany albo pręty gwintowane z drukowanymi tulejkami. Metalowy nośnik jest policzony razem z anteną.
- **Wytrzymałość** • trzy stopnie grubości i trzy style wzmocnienia drukowanych części, a dla anten na linkach także kształt izolatora.
- **Cztery rysunki** • złożenie z wykazem części, zasilanie wibratora, elementy do ucięcia, złącze z otworami.
- **Pliki** • STL, 3MF, STEP, a w komplecie dokumentacji PDF, SVG, wykaz CSV i szablon blachy 1:1.

## Anteny
| Antena | Pasmo w programie | Zasilanie i złącze |
|---|---|---|
| Yagi-Uda | 50-2600 MHz | wprost albo linia λ/4 z dwóch kabli 75 Ω |
| QQ (Cubical Quad) | 28-2600 MHz | wprost albo linia λ/4 75 Ω |
| Moxon | 45-1500 MHz | wprost |
| Delta Loop | 3,5-1500 MHz | linia λ/4 75 Ω |
| Biquad i podwójny biquad | 400-6000 MHz | gniazdo w środku reflektora |
| Biquad Yagi | 1000-6000 MHz | gniazdo w środku reflektora |
| LPDA | 80-3000 MHz | gniazdo przy zwarciu linii |
| Yagi krzyżowa | 100-600 MHz | trójnik z odcinkami 75 Ω, polaryzacja kołowa |
| Ground Plane | 45-3000 MHz | promiennik na gnieździe |
| Dipol półfalowy | 1,8-3000 MHz | wprost |
| QFH klasyczna, jedna albo dwie jedna w drugiej | 300-6000 MHz | jeden kabel, gniazdo w podstawie |
| Helisa osiowa, jedno ramię | 1150-6000 MHz | linia λ/4 75 Ω pod reflektorem |
| Wi-Fi: monopol, dipol tulejowy, kolinearna | 2400-2483,5 MHz | jeden kabel albo gniazdo |

Lista w panelu pokazuje tylko anteny, które mają sens w wybranym paśmie. Powód pominięcia pozostałych widać po włączeniu **Opcji zaawansowanych**.

## Instalacja
1. Wypakuj z ZIP-a sam plik `Instaluj.FCMacro`, a ZIP zostaw nierozpakowany.
2. We FreeCAD-zie: **Makro > Makra…**, wskaż folder z tym plikiem, wybierz go i kliknij **Wykonaj**.
3. Wskaż ZIP i uruchom FreeCAD ponownie. Poprzednia wersja zostaje w kopii.

Folder dodatku nadal nazywa się `QFHStudio`, bo do pakietu `qfh_studio` odwołują się zapisane projekty.
Projekty z wersji 0.1-1.3 otwierają się bez zmiany wymiarów. Zrób kopię plików FCStd: wersje 1.x nie odczytają nowych projektów. Między 2.0 i 2.1 pliki działają w obie strony. W 3.0 dodano nowe rodzaje nośników i moduły; starsza wersja nie zna tych ustawień. Zachowaj kopię projektu przed przebudową.

## Czego program nie wie
Symulacja liczy goły metal w powietrzu, razem z metalowym nośnikiem, ale bez plastiku, śrub, strat, masztu i kabla. Nie wykonano pomiarów radiowych ani wydruków próbnych tej wersji.
Zostaw zapas na elementach zasilanych, zmierz antenę i wpisz poprawkę w polu **Skala wykonania**.

## Dokumenty
| Dokument | Treść |
|---|---|
| [docs/INSTRUKCJA.pdf](docs/INSTRUKCJA.pdf) | obsługa ze zrzutami |
| [docs/STACJA_BS.pdf](docs/STACJA_BS.pdf) | stacja BS w rurze: druk, druty, składanie |
| [docs/AUDYT_RF.md](docs/AUDYT_RF.md) | słabszy odbiór L5: możliwe przyczyny i próba A/B |
| [docs/INTEGRACJA_ENCLOSURE_STUDIO.md](docs/INTEGRACJA_ENCLOSURE_STUDIO.md) | wspólne złącze dla dodatku do obudów |
| [SDK/ZRODLA.md](SDK/ZRODLA.md) | źródła wzorów i granice stosowania |
| [RAPORT_TESTOW.md](RAPORT_TESTOW.md) | co sprawdzono, a czego nie |
| [CHANGELOG.md](CHANGELOG.md) | historia zmian |

## Nowości 3.0

- W grupie Nośnik i uchwyty: gładki pręt oraz rurka izolacyjna z rzeczywistym otworem, od Ø4 mm; materiał i grubość ścianki są w wykazie części.
- W grupie Części i moduły: Uchwyt elementu anteny (obejma skręcana na 1–2 pręty, docisk elementu lub zatrzask na pojedynczy nośnik) i Puszka zasilania wibratora (wkręty, zatrzask lub pokrywa z uszczelką TPU; przepust kabla lub własnego gniazda).
- W Biquadach opcjonalne końcowe strojenie z rzeczywistą płaską blachą; w teorii zysk realizowany z uwzględnieniem niedopasowania.
- [Materiały nośników, sposób montażu i ograniczenia](docs/NOSNIKI_I_UCHWYTY.md).

Licencja: MIT.


## Uzupełnienie publikacyjne 29.12.2026

Własny kod: MIT. Panel ustawień automatycznie przyjmuje czytelny rozmiar po otwarciu, z zachowaniem innych doków. W teście Qt poza FreeCAD panel osiągnął 461 × 900 pikseli; pełna próba w FreeCAD pozostaje do wykonania.
