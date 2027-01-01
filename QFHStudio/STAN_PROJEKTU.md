# Stan projektu, 13.0

## 13.0 — 1.01.2027, wydanie do prób

Punkt wyjścia to 12.0. Żaden plik w `qfh_studio/konstrukcje/`, `qfh_studio/montaz/`, `biblioteki/` ani `SDK/` nie jest zmieniony.

- `qfh_studio/panel_wspolny.py` i `qfh_studio/dokumentacja_wspolna.py` to kopie wspólnych modułów z `SQ2KRR/standard`; nie poprawia się ich ręcznie.
- `panel_bazowy.przelacznik_trybu()` oddaje wspólny przełącznik zamiast pola „Opcje zaawansowane”. Nazwa `self.zaawansowane` i ustawienie `Zaawansowane` zostają, więc panele pochodne działają bez zmian.
- `qfh_studio/miniatury.py` rysuje znaki anten z danych (`ZNAKI`): 16 rodzin katalogu, 4 anteny QFH i 4 Wi-Fi. Nowa rodzina bez wpisu zostaje na liście bez rysunku.
- `qfh_studio/dokumentacja_modelu.py` składa dokument z tego, co stoi w dokumencie FreeCAD: części drukowane z bryły, metal, śruby i złącza z kształtu poglądowego (`Podglad`), także w antenach QFH i Wi-Fi. Rysunki wykonawcze drutów i wyniki obliczeń zostają w kartach **Rysunki** i **Wyniki**.
- Kolejność składania i zdania o zasilaniu podaje panel metodą `skladanie()`: biblioteka konstrukcji bierze je z `konstrukcje/opisy.py`, antena QFH z `raport.kolejnosc_skladania` i `raport.zasilanie`, antena Wi-Fi z `raport_wifi.kolejnosc_skladania`. Dwie ostatnie funkcje wydzielono z instrukcji w Markdown, której treść się nie zmieniła.
- Sprawdzono w FreeCAD 26.3 pod Linuksem: `testy/test_standard_panelu.py` w oknie na wirtualnym ekranie (Yagi 430–440 MHz z biblioteki i monopol Wi-Fi) oraz skryptem dokument domyślnej anteny QFH. Wyniki są w `RAPORT_TESTOW.md`. Skryptów `sprawdz_*` z 12.0, poza `sprawdz_okno.py`, nie powtarzano.
- `sprawdz_okno.py` zatrzymuje się w `proba_nosnika` tak samo jak w 12.0; opisuje to `RAPORT_TESTOW.md`.
- Nie sprawdzono: FreeCAD 1.1.3, Flatpak, PySide2, Windows. Niczego nie wydrukowano.

## 12.0 — 31.12.2026, wydanie do prób

Punkt wyjścia to paczka 11.0. Zakres i to, czego nie zrobiono, opisuje `docs/ZGODNOSC_12_0.md`; wyniki prób `RAPORT_TESTOW.md`.

Co warto wiedzieć przed zmianami w edytorze QFH:

- `teren.py`: połączenie szkieletu z talerzem. Jedna tabela `ROZMIARY` (gwint: skok) i stałe rowka O-ringu na górze pliku. `konstrukcja(m)` i `pola_konstrukcji(rodzaj, gwint)` tłumaczą cztery konstrukcje na trzy pola mechaniki (`stopka_m`, `obrotowa`, `jednoczesciowa`) i z powrotem. `zastrzezenia` zwraca powody odmowy, `uwagi` to, o czym trzeba wiedzieć przy montażu.
- O-ring pod kołnierz ma średnicę wewnętrzną d + 4 mm, kołnierz promień d/2 + 5,5 mm. Po obu stronach rowka zostaje `OBOK_ROWKA` = 1,2 mm; pilnuje tego `test_polaczenia`. Nie zmniejszaj kołnierza bez przeliczenia tych ścianek.
- `obiekty.przygotuj(p, m)` to jedyne miejsce, w którym projekt jest sprawdzany i uzupełniany przed budową. Rzuca `ValueError` z powodem albo zwraca uwagi. Niczego nie poprawia po cichu: każda zmiana wpisanej wartości ma uwagę, a `obiekty.zmiany` zestawia wpisane z wykonanym.
- `obiekty.buduj` najpierw woła `przygotuj`, dopiero potem otwiera transakcję. Błąd w trakcie budowy trafia do `wycofaj`. `zakoncz_budowe` jest wspólne dla edytorów Wi-Fi, uchwytów i rury.
- Dokument FCStd i projekt JSON przechowują wartości wpisane. Wartości wykonane (stopka, podniesiona komora) wylicza `przygotuj` przy każdej budowie.
- `projekt_json.py`: format `GeneratorAnten-QFH-2`. Nowe pole dataclass dopisz do `DODANE` pod numerem wersji, w której doszło, dodaj zakres do `ZAKRESY`, opis do `docs/zbuduj_format_json.py` i uruchom ten skrypt. Test nie przejdzie bez opisu i bez odświeżonego `docs/FORMAT_JSON.md`.
- `profile.py`: jedna tabela grubości dla edytorów QFH, uchwytów, kanału i rury. Anteny z katalogu mają nadal `konstrukcje/wytrzymalosc.py` z 9.0.
- `panel_teren.Wymiary`: sekcje wzorca, suwmiarki, połączenia i profilu. Tryb suwmiarki niczego nie przestawia w pozostałych sekcjach; `Panel.pokaz_zalezne` wyszarza dobór i kalkulator i podaje powód przez `widzety.dostepna`.
- `Panel.zbudowane` to stan panelu, z którego powstał model. Zegar co 0,7 s porównuje go z bieżącym i pokazuje pasek o nieaktualnym modelu. Suwaki ustawiane z programu nie zgłaszają zmian, dlatego nie da się tego oprzeć na sygnałach.
- `Panel._klucz_strojenia` obejmuje tryb suwmiarki: wymiary z suwmiarki nigdy nie są brane za wynik strojenia.
- `Parametry.rura_scianka`: 0 znaczy „jak w 11.0” (najwyżej 2 mm). Profil wzmocniony ustawia 2,5 mm, pancerny 3 mm.
- Import FreeCAD-a w zwykłym Pythonie usuwa z modułu głównego nazwę `Path`. W skryptach uruchamianych poza FreeCAD-em importuj `pathlib` po modułach dodatku.
- Ramka `BoundBox` bryły bez siatki bywa za duża (drut: 59,6 zamiast 50,0 mm). Wymiary drutu sprawdzaj przez `projekt_json.pomiar` albo w oknie FreeCAD-a, gdzie bryła ma już siatkę.

Testy dodane w 12.0: `test_projekt_json.py`, `test_polaczenia.py`, `test_tlumaczenia.py` (jednostkowe), `polaczenia_freecad.py`, `stare_projekty_freecad.py` (bryły), `sprawdz_panel_qfh.py` (okno, trzy języki).
Paczkę modeli tworzy `docs/zbuduj_paczke_modeli.py`.

Niesprawdzone: wydruk którejkolwiek części, pasowanie gwintów, szczelność, pomiar RF, FreeCAD 1.1.3, Flatpak, Windows.
Niewykonane: średnica drutu z izolacją, faktury i Wzory Powierzchni, podwójna QFH L1/L5, uszczelka wargowa, przerwanie budowy brył, projekt JSON dla innych rodzin.

# Stan 11.0

## 11.0 • wydanie do prób

Nowy sposób montażu z dociskiem od dołu, komora SMA z pierścieniem TPU, molet diamentowy i serie JSON uzasadniają zmianę głównego numeru. Zachowano odczyt poprzedniego formatu JSON i wartości domyślne starszych dokumentów FCStd. Wersja eksperymentalna. Szczegóły w docs/RTK_TEREN.md.


Wersja 10.0 dodaje projekt JSON, sterowanie wymiarami z suwmiarki i wymienne szkielety. Zmiana głównego numeru wynika z rozszerzenia obsługi i właściwości FCStd. Stare projekty przyjmują domyślnie stopkę wsuwaną. Wersja eksperymentalna.

# Stan 9.1

## 9.1 — 31.12.2026

- `konstrukcje/krawedzie.py`: zaokrąglenia i fazy. Bryła jest cięta na warstwy o stałym zarysie, zarys zaokrągla geometria na płaszczyźnie, a z niego powstaje nowa bryła. Nie używaj `makeFillet` ani `makeChamfer` na złożonych bryłach: przy zachodzących łukach OpenCASCADE kończy cały proces, a Python tego nie złapie.
- `bryly.scal(dodaj, odejmij, os)` obrabia części o stałym zarysie wzdłuż `os` (kierunek warstw), zanim wytnie otwory. `os=None` zostawia krawędzie, gdy składasz z gotowych kawałków.
- `siatka.py`: jedyne miejsce, w którym powstaje siatka do druku. `czysta` sprawdza część przy budowie, `szczelna` daje siatkę do zapisu.
- `bryly.najgladsza` próbuje obróbki od pełnej do żadnej i bierze pierwszą z czystą siatką.
- `konstrukcje/puszka.py`: terenowa puszka anten na linkach. Wymiary uszczelki i wpustu są stałymi na górze pliku. Moduł jest samodzielny.
- `sprawdz_puszke.py`: szczelność zarysu (po sklejeniu brył wnęka ma być zamknięta), ścisk uszczelek, rozstaw śrub, krawędzie i wyloty izolatorów.
- `naprezenia_izolatorow.py` liczy też koronę puszki i podaje naprężenie, które przekracza mniej niż 10 mm³ plastiku; maksimum z jednego węzła zależało od siatki.

Niesprawdzone: wydruk puszki, uszczelek i nowych izolatorów, próba wodna, obciążenie, Windows.

## 9.0 — 31.12.2026

- `konstrukcje/wytrzymalosc.py`: klasa `Moc` (stopień i styl) mówi każdej części, ile dodać; tam też szacunek sił i pola formularza. `Plan.moc` i `Nosnik.moc` podają ją dalej.
- `konstrukcje/izolatory.py`: `Luk` to drut zawrócony na plastiku. Ta sama klasa robi kanały w izolatorach i w uszach puszki.
- Pola `moc` i `styl` są w `PRZY_METALU`, bo grubsza skrzynka obniża metalowy nośnik. Przy izolacyjnym zmiana nie wymaga nowej symulacji.
- `sprawdz_konstrukcje.py`: `PELNA=moc` sprawdza każdy stopień i styl. Kolizje liczy teraz bryła po bryle; wcześniejszy sposób nie widział drutu w nierozwierconym narożu pętli.
- `naprezenia_izolatorow.py` wymaga programów `gmsh` i `ccx`.

Niesprawdzone: wydruk i obciążenie którejkolwiek wzmocnionej części i izolatora, wpływ grubszego plastiku na rezonans, Windows.

## 8.0 — 31.12.2026

- Nowe pliki: `konstrukcje/pionowe.py` (5/8 λ, J-pole, duża QFH), `stojace.py` i `wiszace.py` (mechanika), `rysunki_czesci.py` („Drukuj i kup”, zbliżenia, schematy). Dipol pętlowy i pętla są w `petlowe.py`.
- `katalog.ODBIORCZE` wymienia zastosowania, w których tylko się słucha. `konstrukcje.pasuje(..., odbior=True)` dopuszcza tam pasmo do 30%.
- `Rodzina.TOROIDY` to symetryzatory dla wersji na linkach, `Rodzina.czestotliwosci_strojenia` zawęża strojenie do pasma, które antena umie objąć.
- `Czesc.os` i własność `OsDrutu` w FCStd prowadzą linię cienkiego drutu. Format zapisu 4 bez zmian; nowych rodzin 7.x nie otworzy, stąd numer 8.0.
- Każda drukowana część musi mieć opis w `rysunki_czesci.CELE`; pilnuje tego `sprawdz_konstrukcje.py`.

Niesprawdzone: wydruk, złożenie i pomiar którejkolwiek z nowych anten, wytrzymałość uszu i izolatorów, moc na rdzeniu, Windows. Próba `proba_nosnika` w `sprawdz_okno.py` nie przechodzi od co najmniej 7.4 (plik `projekty_2_0.FCStd`, zdanie o starszej wersji programu).

## 7.3 — 30.12.2026

- Interfejs, rysunki, instrukcje i teoria po polsku, angielsku i rosyjsku. Katalogi: `qfh_studio/jezyki`.
- Stacja BS w rurze: dławik naprzeciw siodła, okna sanek otwarte do krawędzi, sanki NodeMCU na płytkę 48,3 × 25,6 mm z ogranicznikami bocznymi. Zapis projektu bez zmian; po otwarciu starszego projektu i przebudowie rura i sanki dostają nowy kształt.
- Próby `maszt` i `przewody` w `testy/bryly_rury_freecad.py` odrzucają geometrię z 7.2, a przechodzą obecną.

Niesprawdzone: wydruk i złożenie poprawionej obudowy, Windows.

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

**Licencja:** MIT dla własnego kodu, zgodnie z decyzją właściciela z 29.12.2026. Licencje cudzych składników pozostają bez zmian.

## Zmiany 5.1 — osprzęt w pobliżu pola anteny

Nowy projekt z częstotliwością środkową powyżej 800 MHz proponuje maszt GFRP i śruby wraz z nakrętkami obejmy z poliamidu. Dla konstrukcji z obejmą średnica startowa to Ø16 mm do 1 GHz i Ø12 mm powyżej 1 GHz. Ground Plane zachowuje średnicę potrzebną dla wtyku. To propozycje materiałowe, nie potwierdzona nośność; dobierz materiał i przekrój do warunków oraz obciążeń. Można nadal wybrać stal i metalowy maszt. Starsze zapisane projekty zachowują średnice i przy braku pól domyślną stal/metal.

Wykaz części złożenia antenowego określa materiał każdej śruby, wkrętu, nakrętki i podkładki. Gwintowany nośnik izolacyjny otrzymuje nakrętki i podkładki poliamidowe. Pozostałe krótkie wkręty stalowe nie znikają i są jawnie wymienione.

Po złożeniu audyt ostrzega o pominiętych metalowych elementach, maszcie, złączu i kablu. Dodatkowo sprawdza największy wymiar obwiedni każdej bryły osprzętu metalowego względem połowy fali w całym zadanym paśmie (margines przesiewowy ±20%). Oznacza możliwe sprzężenie, a nie obliczony rezonans; obejmuje także kierunki inne niż równoległy, a rzeczywisty wymiar masztu nie jest znany. Nie jest to dowód, że inne części są obojętne RF. Ostrzeżenia są widoczne w komunikacie, dokumentacji i zapisane w nowych projektach. W starszych plikach program zaleca ponowną budowę.

## Nowości 5.0 — wersja rozwojowa po przeglądzie DIY

- W kategorii **Części i moduły**: tulejka izolacyjna przez boom (dwie sztuki na element), otwarty wzornik wiercenia profilu lub rurki, piasta trzech lub czterech rozpórek i izolator końcówek Moxona.
- Nowy formularz Yagi, Yagi krzyżowej i Biquad Yagi proponuje kupną rurkę izolacyjną GFRP; dla domyślnej średnicy 4–12 mm (powyżej 300 MHz) także obejmy dzielone. Dla większych średnic pozostają wsuwane. Otwarcie wcześniejszego projektu zachowuje jego wartości.
- Ostrzeżenia RF oddzielają model walcowy metalu i założenie symetrii od rzeczywistego zachowania anteny. Nie obliczono wpływu dielektryków, gwintów, nakrętek i prądów wspólnych.
- Nowe części są samodzielnymi modelami parametrycznymi, nie automatycznym wariantem złożenia anteny. Nie zmieniono wzorów, siatki RF ani formatu zapisu.

Kolejny etap: integracja tulejek i przyrządów z tabelą pozycji złożenia, próby mechaniczne, porównanie Yagi z referencyjnym projektem i pomiar VNA.

Nowe pola mechaniczne: obejmy_n (wsuwane/dzielone) i pokrycie_w (wkrety/tpu/zatrzask). Brak wpływu na klucz RF. Nosnik.Plan utrzymuje położenie przewodów, bryly.Skrzynka tworzy alternatywne pokrywy, montaz._obejma_elementu rozdziela korpus wybranych rodzin. W projekcie starszym brak pól oznacza dotychczasowe mocowania. Eksport 3MF rozdziela TPU według nazwy części. Nie zmieniono formatu SILNIK=2.

Następne kroki: dzielone piasty QQ i Delta, dwa gładkie nośniki w automatycznych złożeniach, obejmy masztu i kołnierze bez punktowego docisku, pomiary wytrzymałości i VNA, model dielektryków oraz niezależna weryfikacja RF. Samodzielne moduły API 1 zachowano. Nie deklarować szczelności ani wytrzymałości bez prób.

# Stan projektu, 3.0

Nowe moduły API 1 w biblioteki/wsporniki/uchwyt_elementu i puszka_wibratora; w qfh_studio/konstrukcje/nosnik.py nowe opcje izolacyjne. Zachowane klasy i czytnik danych 2.x; nie usuwać dawnych ustawień. Wersja 2.x nie zna nowych wartości pól.

Testy: test_nosnikow_30.py, sprawdz_nosniki_izolacyjne.py, sprawdz_modele.py. Najpierw wydrukować próbkę uchwytu i pokrywy, potem pomiar VNA. Dalsza praca: włączenie wariantów obejm i pokryw do automatycznego złożenia anten, pełna geometria metalowa dla wszystkich rodzin, model dielektryków i niezależna weryfikacja openEMS. Nie przedstawiać tych zadań jako wykonanych.

# Stan projektu, 2.1

## Układ
| Miejsce | Rola | Zależności |
|---|---|---|
| `package.xml`, `program.py` | jedyne źródło nazwy i wersji | brak |
| `konstrukcje/` | anteny: wzory (`pretowe`, `petlowe`), symulacja (`rf`), dobór (`rodzina`), złącza, pola formularza, teoria, opisy, wykaz | numpy |
| `konstrukcje/nosnik.py`, `walce.py` | położenie nośnika wspólne dla symulacji i brył, wpływ metalu na antenę | numpy |
| `konstrukcje/bryly.py`, `montaz.py`, `widok.py`, `rysunki.py` | części, złożenie, rzuty, arkusze SVG | Part |
| `studio.py` | panel główny | PySide, FreeCAD |
| `formularz.py`, `karty_projektu.py`, `okno_teorii.py`, `karta_biblioteki.py`, `pomoc.py` | elementy panelu i dymki | PySide |
| `projekt_modulu.py`, `dokumentacja.py` | zapis w FCStd, eksport, komplet plików | FreeCAD, PySide |
| `obliczenia.py`, `symulacja.py`, `strojenie.py`, `wifi.py`, `druty.py`, `raport*.py` | QFH, helisa, Wi-Fi: wymiary, metoda momentów, raporty | numpy |
| `panel.py`, `panel_wifi.py`, `panel_mechaniki.py`, `teoria_edytorow.py`, `rysunki_edytorow.py` | edytory tych anten | PySide |
| `mechanika.py`, `geometria*.py`, `obiekty*.py` | podstawy, osłony, bryły i obiekty tych anten | Part, FreeCAD |
| `montaz/` | wspólne złącze dla dodatku do obudów | definicja: brak; bryły: Part |
| `uchwyty.py`, `rura.py`, `gniazdo.py` i ich panele | uchwyty SMA, stacja w rurze, gniazdo w obudowie | Part, FreeCAD |
| `katalog.py`, `warsztat.py` | pasma, moduły API 1, obejma, krzyżak, izolator | Part |

Droga danych: formularz → `konstrukcje.uzupelnij` → `Rodzina.dostroj` → `konstrukcje.zloz` → `projekt_modulu` i `rysunki`.

## Zasady, których trzeba pilnować
- Antena trafia na listę tylko wtedy, gdy ma teorię ze źródłem, zasilanie, złącze, uchwyty i rysunki. Inaczej jej nie dodajemy.
- `montaz/` nie importuje niczego spoza siebie.
- Metalowy nośnik stoi tylko w płaszczyźnie symetrii, w której nie ma pola wzdłuż niego. Jego położenie liczy wyłącznie `nosnik.py`. Pilnuje tego test `MetalowyNosnik`.
- Metal i części kupne to `App::FeaturePython` z kształtem w polu `Podglad`. Dzięki temu nie trafią do druku. Nie zmieniaj tego pola na `Shape`.
- Nazwy klas, poleceń i pól zapisanych w FCStd zostają. Zmiana wymaga migracji w `konstrukcje/zapis.py` albo `obiekty.py`.
- Rysunki i symulacja biorą geometrię z tych samych przewodów. Nie rysuj wymiaru, którego nie ma w modelu.
- Gwint dławika wycina się po scaleniu ścian. W odwrotnej kolejności FreeCAD nie umie dalej ciąć bryły.

## Czego brakuje
- Pomiarów. Żadna antena z 2.x nie została zmierzona ani wydrukowana.
- Wpływu plastiku na rezonans. Jest tylko ręczna **Skala wykonania**.
- Skończonego reflektora helisy.
- Próby z prawdziwym Enclosure Studio: złącze sprawdzono na obudowach testowych.

## Następne kroki
1. Wydruk jednego uchwytu i próbki złącza, korekta luzów.
2. NanoVNA: jedna Yagi albo biquad, jedna QFH. To pierwsza prawdziwa kalibracja.
3. Próba A/B dla L5 według docs/AUDYT_RF.md.

# Historia

# Stan projektu, 1.3

Delta Loop ma narożniki z otworami na odciągi. Wzorniki Biquad Yagi i Double Biquad przeliczają wymiary. QQ ma regulowaną ściankę, wzmocnienia i opcję M3 dla drukowanej ramki. Stare grupy zachowują geometrię do przebudowy. Przed przebudową sprawdź ustawienia. W starszej wersji nowe parametry nie sterują przebudową.

Sprawdzono w FreeCAD 1.0 geometrię katalogu oraz przypadki 1296 MHz, w tym przelot i przestrzeń pod podkładki Ø7 mm dla rury i profilu 12 mm. Nie sprawdzono fizycznego wykonania, wytrzymałości, strojenia ani pracy z FreeCAD 26.3 Flatpak.

# Stan projektu, 1.2

Opisy pasm w informacje.py, pomiar modeli i porównanie wymiarów w gabaryty.py. Zachowano zgodność FCStd dzięki opcjonalnym polom ZastosowanieAS i PasmoAS.
Wejście przez studio.py. Dane modułów w biblioteki, odczyt i instalacja przez katalog.py. Bryły w warsztat.py, utrwalenie przez projekt_modulu.py. Zasady rozbudowy i ograniczenia zebrano w SDK. Zachowano obiekty i format wcześniejszych edytorów. Pozostaje weryfikacja wydruków i RF oraz migracja dawnych edytorów do API modułów.

## Uzupełnienie publikacyjne 29.12.2026

Własny kod: MIT. Panel ustawień automatycznie przyjmuje czytelny rozmiar po otwarciu, z zachowaniem innych doków. W teście Qt poza FreeCAD panel osiągnął 461 × 900 pikseli; pełna próba w FreeCAD pozostaje do wykonania.
