# Podstawy obliczeń i ograniczenia

Wymiary w milimetrach, częstotliwość f w MHz. Długość fali w próżni wynosi 299792,458 / f mm. Długości drutów są mierzone w osi.
Pełne wzory z podstawionymi liczbami pokazuje w programie okno **Teoria i wzory**. Odnośniki są w `qfh_studio/konstrukcje/podstawy.py`.

## Droga każdej anteny

1. Wymiary startowe ze wzorów z literatury.
2. Metoda momentów liczy prądy w tych samych drutach, które potem rysuje program.
3. Program poprawia kilka wymiarów, w podanych granicach, tak żeby zmieścić się w celu SWR w całym paśmie. Odejście od literatury jest karane.
4. Wynik jest liczony drugi raz na gęstszej siatce. Różnica powyżej 0,06 współczynnika odbicia oznacza „wynik niepewny”.

## Wzorce konstrukcyjne od 6.0

Dane liczbowe w `qfh_studio/konstrukcje/wzorce.py`: niezależnie od solvera, z jawnie podaną częstotliwością, średnicą (gdy dostępna), położeniami i opisem mechaniki. DK7ZB: nominalny środek deklarowanego pasma 430–440 MHz, nie pomiar rezonansu. DG7YBN: kolumna boomu izolacyjnego, 6 mm, połówki pomnożone przez dwa. Kraus: kalkulator przed strojeniem; nie utożsamiać z końcowym prototypem autora. Nie przenosimy wyników pomiarów przez skalowanie. Różne średnice, końcówki zasilania i mocowania mogą silnie zmienić impedancję.

## Źródła liczbowe 7.0

Dodatkowe punkty startowe i porównania są w `wzorce.GEOMETRIE`. Wybieralne: 5 Moxonów, 2 dipole, 1 Delta Loop, 1 GP. Porównawcze: 2 Quady HB9V i 2 GP (KC1GHT, LB5JJ). Wartości w mm lub jawnych stosunkach. Źródła Moxonów są częściowo zależne od Cebika, RSGB obejmuje dwa pasma w jednej publikacji; nie liczymy ich jako niezależnych potwierdzeń. Przykłady helis i LPDA w `literatura.py`: odrębne geometrie, porównanie wymiarowe bez utożsamienia zasilania. Podstawowe tabele i linki są lokalne (105 pozycji w 19 grupach); otwarcie oryginału wymaga sieci. Licencje publikacji i zdjęć pozostają przy autorach.

LPDA: wzór Hamwaves (12) dla najkrótszego dipola. Źródło stosuje średnicę najkrótszego, a model ma stałą średnicę wszystkich elementów. Dla bardzo grubych prętów wartość może być niedodatnia — błąd danych, nie wynik do strojenia. Zachowujemy dotychczasowe wymiary zapisanego projektu do czasu ponownego zbudowania.

## Kostka mechaniczna na profil (7.1)

Wbudowany moduł 1.0, własna konstrukcja na podstawie praktycznych mocowań DG7YBN / SM7DTT: https://dg7ybn.de/Building/Building.htm oraz instrukcji korekcji boomu https://www.dg7ybn.de/Yagi_Ele_Conf_Tool/Pics/Yagi_Element_Conf_Manual_v1_51.pdf. Oś rurki h = odstęp powierzchniowy + Ø/2; przykładowo 7,5 + 8/2 = 11,5 mm. Bez obliczenia korekcji RF; oddzielna od automatycznych złożeń anten. [Instrukcja kostki](../biblioteki/wsporniki/uchwyt_profilu_anteny/README.md).

## Anteny dodane w 8.0

Porównanie z NEC2 (PyNEC, `testy/porownaj_nec2.py`): drut 2 mm, szczelina 40 mm, ta sama geometria, środek pasma.

| Antena | MHz | Program | NEC2 |
|---|---|---|---|
| petlowy | 145.0 | 278-21j Ω, 2.1 dBi | 278-19j Ω, 2.1 dBi |
| petla | 145.0 | 128-4j Ω, 3.3 dBi | 127-2j Ω, 3.4 dBi |
| piec_osmych | 145.0 | 69-246j Ω, 0.3 dBi | 66-237j Ω, 0.3 dBi |
| jpole | 145.0 | 52+1j Ω, 1.8 dBi | 53+4j Ω, 1.3 dBi |
| qfh_ramiona | 137.5 | 52+3j Ω, 4.3 dBi | 50+4j Ω, 4.4 dBi |
| petlowy | 98.0 | 289+15j Ω, 2.1 dBi | 291+20j Ω, 2.1 dBi |
| jpole | 98.0 | 47-6j Ω, 1.9 dBi | 49-3j Ω, 1.4 dBi |
| piec_osmych | 98.0 | 68-255j Ω, 0.3 dBi | 66-247j Ω, 0.3 dBi |
| qfh_ramiona | 98.0 | 83-2j Ω, 4.3 dBi | 81-4j Ω, 4.4 dBi |

Przy grubych prętach i szczelinie krótszej od średnicy NEC2 nie jest wiarygodny, dlatego porównujemy cienki drut. Cewka 5/8 λ: wzór Wheelera dla cewki jednowarstwowej. Rdzeń FT240-43: AL = 1075 nH ± 20%, Ø 61 × 35,55 × 12,7 mm.

## Anteny

| Antena | Skąd wymiary | Co poprawia symulacja i czego trzeba pilnować |
|---|---|---|
| Yagi-Uda | P. P. Viezbicke, NBS TN 688 (1976), tabela 1. Średnica przeliczona przez reaktancję elementu | Długość wibratora, odstęp reflektora i direktorów, pierwszy direktor. Metalowy nośnik pod prętami jest policzony razem z anteną |
| QQ | ARRL Antenna Book, rozdz. 12: 1005/f, 1030/f, 975/f stopy | Obwody ramek i rozstaw. Powyżej VHF to przeniesienie w skali |
| Moxon | L. B. Cebik (W4RNL), równania regresji A-D z programu MoxGen | Długość ramy i szczelina końców |
| Delta Loop | NVARC Signal, marzec 2026, s. 16: obwód 1005/f stopy | Obwód i kształt trójkąta. Na KF antena wisi na linkach, a wysokość nad ziemią nie jest liczona |
| Biquad | AN-SOF: bok 0,258 λ, odstęp 0,12 λ | Bok i odstęp. Reflektor ma skończone wymiary |
| Podwójny biquad | Martybugs: reflektor 110 × 220 mm, odstęp 15 mm przy 2,4 GHz | Bok i odstęp. Dwa skrzyżowania drutu bez styku |
| Biquad Yagi | Andrew McNeil, Long Biquad Yagi Template: 19 i 17 mm przy 2400 MHz, skala 2400/f | Szablon nie podaje miejsca zasilania. Jego wymiary dają w symulacji ok. 22 Ω, dlatego ósemka zasilana stoi dalej od blachy, niż w szablonie |
| LPDA | R. L. Carrel (1961), rozdz. 3 i 4; ON4AA, wzory na Bar, Bs i linię | Linia z dwóch rurek jest częścią modelu. Zmiany rozstawu rurek zmieniają SWR w całym paśmie |
| Yagi krzyżowa | ARRL: druga Yagi przesunięta o λ/4, zasilanie w fazie odcinkami 75 Ω | Obie płaszczyzny są liczone razem. Skrętność wynika z pola, nie z założenia |
| Ground Plane | Teoria obrazu: połowa dipola, opuszczone przeciwwagi podnoszą opór | Promiennik i kąt przeciwwag |
| Dipol | ARRL: 468/f stopy | Długość. Na KF wysokość nad ziemią nie jest liczona |
| QFH | J. Coppens (ON6JC), geometria pętli według C. C. Kilgusa (1970) | Edytor QFH. Rejestr źródeł jest w `qfh_studio/rejestr.py` |
| Helisa | J. D. Kraus, wzory 5.9-5.12 | Opór ok. 140 Ω zamienia linia λ/4 75 Ω. Reflektor jest nieskończony |
| Wi-Fi: monopol, dipol, kolinearna | Własna symulacja, pętla fazująca według H. W. Andrews, TR 178 (1953) | Wymiary bez zmian względem 1.3 |

## Dopasowanie

Linia λ/4 zamienia opór R na Zt² / R, więc Zt = √(50 · R). Jeden kabel 75 Ω pasuje do ok. 112 Ω, dwa równolegle (37,5 Ω) do ok. 28 Ω według metody DK7ZB.
Długość to VF · λ / 4. Współczynnik VF różni się między kablami tego samego typu: wpisz wartość z karty swojego kabla.

## Metalowy nośnik

Prąd wzdłuż nośnika nie płynie, gdy nośnik leży w płaszczyźnie symetrii, w której znika podłużne pole elektryczne (przewodniki w płaszczyźnie H pętli: US 6333717).
Zostaje grubość. Walec o promieniu r zastępują dipole na jednostkę długości: elektryczny 2π·ε0·r²·E⊥ oraz magnetyczne -π·r²·H∥ i -2π·r²·H⊥.
Profil a × b ma r = 0,58·√(a·b). Znak zgadza się z pomiarami G. Fletchera (VK2KU): metal zmniejsza indukcyjność elementu.

| Antena, nośnik | Bez nośnika | Wzór z programu | Pełna siatka powierzchni |
|---|---|---|---|
| Biquad Yagi 2,4 GHz, 2 × Ø4 | 41,6 - j3,1 Ω | 39,8 - j5,0 Ω | 39,9 - j4,8 Ω |
| Biquad Yagi 2,4 GHz, 2 × Ø10 | 41,6 - j3,1 Ω | 31,7 - j14,2 Ω | 32,8 - j10,8 Ω |
| Yagi 23 cm, rurka Ø10 pod prętami | 40,5 - j8,0 Ω | 40,1 - j13,1 Ω | 40,1 - j12,9 Ω |
| Moxon 23 cm, rurka Ø10 | 51,0 + j1,6 Ω | 47,7 - j2,1 Ω | 47,6 - j2,1 Ω |

NEC2 z tą samą siatką daje taki sam kierunek i wielkość zmian: przy 2 × Ø4 z 38,8 + j4,9 na 37,0 + j3,0 Ω.
Wzór przestaje być dokładny, gdy nośnik ma ponad λ/10 grubości. Straty w stalowych prętach Biquad Yagi wynoszą ok. 0,01-0,02 dB.

## Liczby kontrolne w testach

| Sprawdzenie | Oczekiwane | Źródło |
|---|---|---|
| Dipol półfalowy z cienkiego drutu | 73 + j42,5 Ω, 2,15 dBi | teoria dla prądu sinusoidalnego |
| Yagi z tabeli NBS bez strojenia | zysk w granicach 1 dB od pomiaru | NBS TN 688 |
| Moxon ze wzorów | SWR poniżej 1,7, tył ponad 18 dB niżej | W4RNL |
| Biquad | 10,5 ± 0,5 dBi, bok 0,258 ± 0,012 λ | AN-SOF |
| Pojedyncza pętla quad | 120 ± 20 Ω | ARRL Antenna Book |
| Yagi krzyżowa | właściwa skrętność, AR poniżej 1 dB | definicja polaryzacji |

## Czego program nie liczy

Plastiku, śrub, strat w metalu, masztu, ziemi, kabla ani wytrzymałości. Uchwyty, obejmy i tulejki to własne konstrukcje bez analizy MES.
Wymiary gniazd pochodzą z rysunków producentów, a przed wierceniem trzeba je sprawdzić suwmiarką. Nie użyto cudzych plików STL.

## Aktualizacja 5.2

Katalog w qfh_studio/konstrukcje/zrodla_konstrukcji.json: wszystkie 19 grup, rozróżnienie teorii, konstrukcji, relacji pomiarowej, wariantu i indeksu. DG5YGI, 2442 MHz: b=30,90 mm i h=16,38 mm do osi drutu. Bieńkowski i Lipiński, WKŁ 1978, rozdz. 3.2.3 (s. 137–139), transformator ćwierćfalowy. Trójnik Yagi krzyżowej: dwie linie 75 Ω, Z wejściowe przy identycznych niezależnych gałęziach na środku wynosi 75²/(2Za). Pełny model rozwiązuje macierz admitancji portów. Oryginały: odnośniki w oknie teorii. Nie redystrybuujemy książek, zdjęć ani modeli.
