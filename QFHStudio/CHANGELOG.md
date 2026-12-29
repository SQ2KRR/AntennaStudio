# Historia zmian • 4.0

## Następne wydanie — poprawka sanek BS (29.12.2026)

- Wymiary zmierzonej płytki NodeMCU: 25,6 × 48,3 mm; boczne ograniczniki i luz 0,2 mm na stronę.
- Rzeczywista geometria CAD zweryfikowana; oczekuje na próbę wydruku.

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
