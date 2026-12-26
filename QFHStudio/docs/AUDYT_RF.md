# Audyt radiowy 0.3.2: słabszy odbiór L5

Wszystkie liczby pochodzą z symulacji gołego drutu w powietrzu. Nie wykonano żadnego pomiaru.

## Wniosek
**Najbardziej prawdopodobne są dwa wyjaśnienia, a rozstrzyga to, jaki zestaw zbudowano.**

- Jeśli to QFH dobrana tylko do L1, słabe L5 wynika wprost z projektu. Dwie różne pętle nie oznaczają dwóch pasm:
  ich różnica daje przesunięcie fazy o 90°, czyli polaryzację kołową w **jednym** paśmie.
- Jeśli to zestaw „L1 + L5, jedna QFH”, model przewiduje w L5 tylko ok. 1 dB mniej niż w L1. Większa różnica wskazuje wtedy
  na wykonanie albo tor za anteną, a nie na projekt.

Bez pomiaru nie da się wskazać przyczyny z pewnością.

## Ta sama antena w różnych pasmach
Zysk realizowany RHCP w zenicie, z uwzględnieniem niedopasowania do 50 Ω. Drut 1,784 mm.

| Antena | L5: SWR | L5: zysk | L1: SWR | L1: zysk |
|---|---|---|---|---|
| QFH tylko na L1 | 35,6 | **-7,9 dBic** | 1,0 | 4,1 dBic |
| QFH tylko na L5 | 1,1 | 4,8 dBic | 11,7 | -3,1 dBic |
| Jedna QFH, L1 i L5 w dwóch oknach | 1,2 | 2,1 dBic | 1,2 | 3,1 dBic |
| Podwójna QFH, wyjście L1 | 21,7 | -7,8 dBic | 1,6 | 3,2 dBic |
| Podwójna QFH, wyjście L5 | 1,6 | 3,0 dBic | 18,3 | -7,0 dBic |

Pełna tabela dla L5, E5b, L2, E6, L1 i G1, także na elewacji 30° i 10°, trafia do każdej instrukcji montażu.

## Czułość na długość drutu
Jedna QFH na L1 i L5, obie pętle zmienione tak samo. Najmniejszy zysk realizowany w wymaganym paśmie.

| Zmiana długości | -10% | -5% | 0 | +5% | +10% |
|---|---|---|---|---|---|
| Największe SWR | 18,4 | 6,9 | 1,7 | 3,9 | 6,0 |
| Najmniejszy zysk | -4,7 dBic | -1,2 dBic | 1,9 dBic | -0,1 dBic | -1,4 dBic |

Plastik obniża rezonans tak, jakby drut był dłuższy. Dla pełnego walca z PETG opublikowano jeden pomiar: ok. 7%.
Taką serię dla swojej anteny zapiszesz przyciskiem **Zapisz serię długości**. To plan próby, a nie jej wynik.

## Błąd połączenia
Zamiana końców tylko jednej pętli kieruje wiązkę w dół: w modelu przy 1584 MHz zenit spada z 4,1 do ok. -6 dBic,
a nadir rośnie do 3,6 dBic, przy prawie niezmienionym SWR. **Dobry SWR nie wyklucza więc tego błędu.**

## Kolejność sprawdzania
1. Który zestaw zbudowano i jakie ma długości drutów. Porównaj je z wykazem w instrukcji.
2. Połączenia: A1 i B1 do żyły, A2 i B2 do ekranu, na dole A1 z A2 oraz B1 z B2. Pętle nie mogą się dotykać.
3. SWR w obu pasmach NanoVNA, z tym samym kablem.
4. Czy antena jest pasywna czy aktywna. Pasywna z długim kablem traci na nim sygnał; filtr albo wzmacniacz może przenosić tylko L1.
5. Czy odbiornik ma włączone L5. Nadaje je tylko część satelitów GPS, a GLONASS nie nadaje go wcale, więc satelitów będzie mniej.
6. Próba A/B z anteną fabryczną: ten sam odbiornik, kabel, miejsce, wysokość i kierunek. Zamieniaj anteny co 10 minut, co najmniej
   trzy razy. Zapisuj C/N0 osobno dla satelity i pasma, elewację, FIX albo FLOAT i czas do FIX.

## Która antena na L1 i L5
| Wariant | Zalety | Wady |
|---|---|---|
| Dwie osobne QFH | najwięcej zysku w każdym paśmie | dwa kable, dwa środki fazowe |
| Podwójna QFH | ok. 3 dBic w obu pasmach | dwa kable albo diplekser, trudniejszy montaż |
| Jedna QFH, dwa okna | jeden kabel, prosta | ok. 1-2 dB mniej, mały zapas pasma |
| Spirala nad reflektorem | całe GNSS bez przerwy | szeroka, wymaga układu fazującego |

## Co sprawdzono w obliczeniach
- Jednostki, znak polaryzacji, kolejność ramion i wejść: schemat jest rysowany z tej samej konwencji co siatka symulacji.
- Długości drutów: wzór zgadza się z sumowaniem gęstych punktów prawdziwej krzywej co do 0,001 mm.
- Zbieżność: każdy projekt jest liczony drugi raz na dwa razy gęstszej siatce.
- NEC2: klasyczna QFH, helisy, spirale i cztery anteny Wi-Fi (RAPORT_TESTOW.md). openEMS nie był dostępny, więc wpływ plastiku
  pozostaje nieznany.

## Źródła
- C. C. Kilgus, „Resonant quadrafilar helix”, IEEE Trans. Antennas Propag. 17, 1969, DOI 10.1109/TAP.1969.1139459.
- C. C. Kilgus, „Multielement, fractional turn helices”, IEEE Trans. Antennas Propag. 16, 1968, s. 499-500.
- K. M. Keen, Electronics Letters 46(8), 2010, DOI 10.1049/el.2010.0372. Dotyczy anteny fazowanej, nie dwóch samofazujących pętli.
- J. Coppens (ON6JC), kalkulator QFH, jcoppens.com/ant/qfh/calc. Wzór empiryczny, tylko punkt startowy.
- Częstotliwości: IS-GPS-200 (L1, L2), IS-GPS-705 (L5), Galileo OS SIS ICD, GLONASS ICD.
- Quectel, Antenna Design Guide, rozdział o separacji GNSS od nadajników.
- H. W. Andrews, „The Collinear Antenna Array”, Cruft Laboratory TR 178, 1953, DTIC AD0027101.

Pełnych tekstów płatnych artykułów nie dołączono. Zakres każdego wzoru jest w `qfh_studio/rejestr.py`.
