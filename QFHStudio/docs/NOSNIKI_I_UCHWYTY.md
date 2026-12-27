# Nośniki izolacyjne i części anten — 3.0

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
