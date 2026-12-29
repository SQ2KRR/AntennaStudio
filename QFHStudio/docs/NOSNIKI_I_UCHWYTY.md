# Nośniki izolacyjne i części anten — 5.0

## Materiały

Dobierz przekrój do długości i obciążeń. Ø4–12 mm to wygodny zakres dla małych anten UHF i mikrofalowych, nie norma wytrzymałościowa. Dłuższy nośnik może wymagać większego przekroju.

Przykłady dostępnych wyrobów:
- GFRP Ø4 × 1000 mm: https://carboncenter-sklep.pl/pret-z-wlokna-szklanego-4x1000-mm-pultruzja-p-469.html
- GFRP Ø6/4 × 1000 mm: https://carboncenter-sklep.pl/rura-z-wlokna-szklanego-6x4x1000-mm-pultruzja-p-406.html
- GFRP Ø8/6 × 1000 mm: https://carboncenter-sklep.pl/rura-z-wlokna-szklanego-8x6x1000-mm-pultruzja-p-408.html
- GFRP Ø10/8 × 1000 mm: https://carboncenter-sklep.pl/rura-z-wlokna-szklanego-10x8x1000-mm-pultruzja-p-412.html
- GFRP Ø12/10 × 2000 mm: https://carboncenter-sklep.pl/rura-z-wlokna-szklanego-12x10x2000mm-pultruzja-p-1601.html

Nie zastępuj włókna szklanego węglowym. Namioty i wędki mogą zawierać metalowe tuleje i włókno węglowe. Rurka pultrudowana jest mocna wzdłuż osi, ale może pęknąć przy nadmiernym ściskaniu promieniowym. Do cienkich rurek używaj obejm rozkładających siłę; nie dokręcaj wkrętów na siłę.

## Obsługa

W projekcie anteny wybierz Nośnik i uchwyty → Gładki pręt izolacyjny albo Rurka izolacyjna. Wprowadź rzeczywistą średnicę, materiał i dla rurki grubość ścianki. Program nie wyznacza wytrzymałości mechanicznej. Wykaz części opisuje zakupiony materiał.

W Części i moduły dostępne są dwa niezależne modele:
- Uchwyt elementu anteny: jeden lub dwa nośniki, obejma, poprzeczny docisk elementu; zatrzask wyłącznie na jeden nośnik.
- Puszka zasilania wibratora: pokrywa skręcana albo zatrzaskowa; w wersji skręcanej można dodać uszczelkę TPU; przepust na przewód lub otwór montażowy gniazda (nakrętka lub kołnierz 2 śruby). Zmierz gniazdo, sprawdź nakrętkę i dostępny gwint.

Puszka ma uszy montażowe, nie automatyczną obejmę na boom. Odciąż przewód osobną opaską. Nie przenoś sił na połączenia lutowane. Wyreguluj szczelinę P1-P2 według projektu anteny. Puszka nie gwarantuje IP. Zatrzaski i TPU wymagają fizycznej próby pasowania i trwałości.

## RF

Izolator nie jest powietrzem: materiał wpływa na pole, a obecna metoda obliczeniowa nie modeluje dielektryków. Przy metalowym nośniku obowiązuje symetria zasilania; model walca nie liczy asymetrycznych prądów podłużnych. Zmierz SWR po złożeniu, także z kablem i osłoną. Zysk realizowany uwzględnia wyłącznie niedopasowanie, nie straty kabla i tworzywa.

Dodatkowe strojenie skończonego reflektora jest opcjonalne; nie jest globalną optymalizacją wszystkich direktorów. Podstawy i dane praktyczne: https://martybugs.net/wireless/biquad/, https://www.mathworks.com/help/antenna/ug/analysis-of-biquad-yagi-for-wifi-applications.html oraz https://www.dg7ybn.de/Building/Building.htm.

## Montaż z obejmami i pokrywą do wyboru (4.0)

W Yagi-Uda, Yagi krzyżowej, Moxonie, dipolu sztywnym i Biquad Yagi wybierz nośnik **Gładki pręt izolacyjny** lub **Rurka izolacyjna**, a poniżej **Uchwyty na gładkim nośniku → Dzielone na śruby M3**. Program zachowuje osie przewodników i dodaje dolne obejmy oraz śruby nylonowe M3 × 12 z nakrętkami. Obejmy zakładasz promieniowo; nie trzeba zdejmować sąsiednich elementów. Nie ściskaj cienkiej rurki aż do deformacji. Obejma masztu, kołnierz reflektora i osobna płytka złącza zachowują poprzednią konstrukcję.

Dla Yagi-Uda, Yagi krzyżowej, Moxona, dipola, QQ i Delty wybierz **Złącze i zasilanie → Pokrywa puszki wibratora**: na wkręty, na wkręty z płaską uszczelką TPU 1 mm albo zatrzaskowa. Pokrywa jest dopasowana do właściwej lokalizacji zasilania; otwory, przejścia ramion i dopasowanie RF nie zmieniają położenia. Zatrzaski są po bokach, mają płytkie kieszenie i wymagają próbki. Uszczelka płaska nie zapewnia szczelności całej puszki — osobno zabezpiecz przepusty.

Eksport 3MF z uszczelką tworzy dwa pliki, odpowiednio na tworzywo sztywne i TPU. W STL uszczelka jest osobną częścią. Wczytaj plik uszczelki oddzielnie i wybierz właściwy profil TPU. Domyślne opcje montażu zachowują zachowanie wersji 3.0.

Nie ma jeszcze automatycznych dzielonych piast QQ/Delty ani dwóch gładkich nośników w złożeniu anteny; samodzielny moduł uchwytu obsługuje dwa pręty. Biquad z reflektorem, GP, LPDA, QFH, helisa i Wi-Fi mają inne rozwiązania zasilania. Brak fizycznej próby śrub, zatrzasków, uszczelki, obciążeń wiatrem i pomiarów RF.

## Warsztat i źródła DIY (5.0)

| Moduł | Zastosowanie | Parametry krytyczne |
|---|---|---|
| Tulejka izolacyjna przez boom | Yagi z przewodnikiem przechodzącym przez metalowy profil | Średnica przewodnika, otworu, oba luzy, długość wsunięcia, kołnierz; drukuj dwie sztuki. |
| Wzornik wiercenia boomu | Współosiowe otwory w dwóch ścianach prostokątnego lub okrągłego nośnika | Przekrój, luz, wiertło, jedna/dwie stacje, rozstaw. Nie jest stalową tuleją wiertarską. |
| Piasta rozpórek | Ramy Moxona, Quad, Delta | Średnice prętów i osi, liczba ramion, kąt X, głębokość ślepych gniazd. |
| Izolator końcówek Moxona | Zachowanie szczeliny między reflektorem a wibratorem | Średnica przewodnika, głębokość wsunięcia, szczelina metal–metal. |

Źródła praktyczne: [DG7YBN](https://www.dg7ybn.de/Building/Building.htm), [DK7ZB](https://dk7zb.darc.de/PVC-Yagis/PVC-details.htm), [N4CF](https://mdodd.com/n4cf/moxon_4u.html). Są to inspiracje konstrukcyjne; nowe modele nie są kopiami źródłowych rysunków ani walidacją obliczeń RF. Korzystaj z wymiarów własnej anteny. W szczególności nie przenoś korekt boomu pomiędzy odmiennymi sposobami mocowania.

Wydruk próbny i pomiar suwmiarką przed drukiem kompletu. W piastach i tulejkach zapewnij niezależne zabezpieczenie przed zsuwaniem oraz sprawdź odporność na warunki atmosferyczne. Nie deklarujemy wytrzymałości, szczelności, skuteczności anteny ani przydatności do instalacji na wysokości bez prób i oceny konstrukcyjnej.
