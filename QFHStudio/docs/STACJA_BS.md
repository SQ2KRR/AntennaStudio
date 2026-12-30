# Stacja BS w obudowie rurowej, instrukcja montażu

Rura mieści odbiornik LC29H-BS i NodeMCU-32. Na górze stoi QFH dla L1 i L5, pod spodem wisi taka sama QFH dla Wi-Fi 2,4 GHz.
Całość ma ok. 380 mm wysokości. Rura ma Ø 65 mm, a z uszami na wkręty 83 mm.

**Obudowę z wersji 7.2 wydrukowano i złożono częściowo, a obecną sprawdzono tylko w programie.** Wyniki radiowe są symulacją gołego drutu. Szczelność i SWR trzeba sprawdzić.

## Co poprawiono w 7.3

- **Dławik jest po stronie przeciwnej do masztu.** Wcześniej siedział pod siodłem i trafiał w prosty maszt.
- **Sanki mają okna otwarte aż do krawędzi.** Przewód z głowicy ma gdzie skręcić, z góry i z dołu, na obie strony.
- **Sanki NodeMCU mają wymiary zmierzonej płytki** (48,3 × 25,6 mm) i ograniczniki, które nie pozwalają jej przesunąć się na boki.

Zmieniły się trzy części: rura i oba rodzaje sanek. Głowice, osłony, siodło, uszczelki i anteny z wersji 7.2 zostają.
Poprawki sprawdzono tylko w programie, razem z masztem Ø 25, 32 i 48 mm, dławikiem i przewodami. Tej wersji nikt jeszcze nie złożył.

![Przekrój](obrazy/bs_przekroj.png)

<p align="center"><img src="https://raw.githubusercontent.com/SQ2KRR/GeneratorAnten/main/grafiki/prototyp/stacja-bs-na-maszcie.webp" height="560" alt="Złożony prototyp stacji BS przypięty do anteny samochodowej"></p>

Złożony prototyp autora, wydrukowany przed wersją 7.3 i przypięty do anteny na dachu samochodu. Tło nad dachem zmieniono cyfrowo.

## 1. Zanim wydrukujesz całość

Wydrukuj **Próbkę gwintu dławika i wkręta** oraz oba rodzaje sanek. Zmierz na swoich płytkach wymiary, których nie znam dokładnie:

| Co | Przyjęta wartość |
|---|---|
| Przewody stojące nad LC29H-BS, od spodu płytki | do 17 mm |
| Wtyk SMA razem z łukiem przewodu | 39 mm |
| Goldpiny z przylutowanymi przewodami pod NodeMCU | do 15 mm |
| NodeMCU-32: długość, szerokość, grubość płytki | 48,3 × 25,6 × 1,6 mm |
| Otwory w LC29H-BS: rozstaw i odległość od krawędzi | 16 mm i 2,5 mm |

Między przewodami odbiornika a ścianką rury zostaje ok. 2 mm.

## 2. Części do druku

Pliki 3MF mają już ustawioną orientację i nie wymagają podpór. Rozłóż części na stole w slicerze.

| Część | Wymiary na stole [mm] | Objętość |
|---|---|---|
| Rura | 72 × 77 × 122 | 131 cm³ |
| Sanki pod NodeMCU | 58 × 121 × 21 | 16 cm³ |
| Sanki pod odbiornik | 58 × 121 × 9 | 11 cm³ |
| Siodło na maszt | 50 × 50 × 18 | 35 cm³ |
| Wsporniki QFH GNSS | 45 × 45 × 104 | 16 cm³ |
| Głowica górna | 72 × 72 × 26 | 67 cm³ |
| Osłona GNSS | 65 × 65 × 140 | 42 cm³ |
| Wsporniki QFH Wi-Fi | 28 × 28 × 59 | 6 cm³ |
| Głowica dolna | 72 × 72 × 36 | 56 cm³ |
| Osłona Wi-Fi | 49 × 49 × 86 | 19 cm³ |
| Uszczelki z TPU: 2 do rury, 2 do osłon | do 67 × 67 × 2 | 3 cm³ |

- **Materiał:** PLA wystarczy do przymiarki. Na dach drukuj z PETG albo ASA, bo PLA mięknie w słońcu już przy ok. 55-60°C.
- **Osłony i wsporniki anten:** kolor naturalny albo jasny, bez sadzy, włókna węglowego i brokatu metalicznego.
- **Rura i głowice:** 4 obrysy, wypełnienie od 40%. Kolor dowolny.
- **Uszczelki:** TPU, wypełnienie najwyżej 60%, żeby dały się ścisnąć.

## 3. Co kupić

| Element | Ilość |
|---|---|
| Wkręt M3 × 10 do plastiku albo zwykły: głowice (8), siodło (4) | 12 |
| Wkręt M3 × 8: osłony | 6 |
| Wkręt M3 × 6: rurki anten w głowicach, **nie dłuższe**, bo w środku idzie przewód | 4 |
| Wkręt 2 × 10: odbiornik | 2 |
| Dławik PG7 (w programie także PG9, PG11 i PG13,5) | 1 |
| Opaska ślimakowa szerokości do 12 mm, na średnicę masztu | 2 |
| Drut miedziany Ø 1,78 mm (żyła 2,5 mm²) | ok. 1 m |
| Cienki przewód 50 Ω z wtykiem SMA na jednym końcu | 250 mm |
| Cienki przewód 50 Ω z wtykiem IPEX na jednym końcu | 300 mm |

Kanały w głowicach mają Ø 3,5 mm. Wtyk przez nie nie przejdzie: przewód wsuwa się wolnym końcem od strony rury.
Przewód przylutuj do anteny dopiero potem.

## 4. Druty

| Antena | Znak | Sztuk | Uciąć | W osi |
|---|---|---|---|---|
| GNSS | A1, A2, duża pętla | 2 | **146,2 mm** | 136,2 mm |
| GNSS | B1, B2, mała pętla | 2 | **115,6 mm** | 105,6 mm |
| Wi-Fi | A1, A2, duża pętla | 2 | **81,8 mm** | 71,8 mm |
| Wi-Fi | B1, B2, mała pętla | 2 | **75,6 mm** | 65,6 mm |

Zapas to 5 mm na każdym końcu, tylko na lutowanie. Gięcia, schemat połączeń i rysunki są w osobnych instrukcjach obu anten.

- Żyła: A1 i B1. Ekran: A2 i B2. Na dole łączą się końce tej samej pętli: A1 z A2 oraz B1 z B2.
- Pętle A i B krzyżują się na dole **bez styku**.
- Zamiana końców tylko jednej pętli kieruje wiązkę w przeciwną stronę, chociaż SWR zostaje dobry.
- Antenę Wi-Fi zbuduj tak samo jak GNSS, a dopiero gotową odwróć. „Góra” z rysunków jest wtedy na dole stacji.

## 5. Składanie

![Kolejność części](obrazy/bs_calosc.png)

1. Włóż rurkę każdej anteny w gniazdo głowicy. Przez dwa otwory gniazda nawierć ją wiertłem 2,5 mm i wkręć wkręty M3 × 6.
2. Wsuń przewody wolnym końcem przez głowice, przylutuj druty i zmierz SWR. Pod głowicą GNSS zostaw 60 mm przewodu z wtykiem SMA,
   a przy Wi-Fi ok. 170 mm z wtykiem IPEX.
3. Włóż uszczelkę w rowek głowicy, nasuń osłonę i przykręć ją trzema wkrętami M3 × 8. Zmierz SWR jeszcze raz.
4. Odbiornik przykręć na słupkach sanek wkrętami 2 × 10, gniazdem SMA do góry. NodeMCU wciśnij między noski, gniazdem USB do góry
   i złączem IPEX w dół. Przewody między płytkami przełóż przez okna w sankach.
5. Włóż uszczelkę i przykręć **dolną** głowicę do rury. Wkręć dławik i przełóż przewód zasilający z zapasem 170 mm.
   Przewód Wi-Fi poprowadź przez dolne okno sanek, a potem razem z zasilaniem wyprowadź górą rury.
6. Złóż sanki plecami do siebie i wsuń je od góry w prowadnice tylko trochę. Podłącz IPEX, zasilanie i SMA, dopóki wszystko jest na wierzchu.
   Przewody przypnij opaskami 2,5 mm w szczelinach sanek.
7. Opuść sanki razem z górną głowicą. Zapas przewodów zwinie się w dolnej komorze. Włóż uszczelkę i dokręć głowicę na krzyż.

Żeby zajrzeć do środka, odkręć cztery wkręty górnej głowicy i wyjmij ją razem z sankami. Dławik poluzuj, a rura zostaje na maszcie.

## 6. Połączenia elektryczne

| LC29H-BS | NodeMCU-32 |
|---|---|
| TX | GPIO 16 |
| RX | GPIO 17 |
| GND | GND |
| zasilanie | bez zmian: to samo napięcie, na którym moduł działa teraz |

Zasilaj układ dopiero po podłączeniu obu anten.

## 7. Zawieszenie

- Siodło przykręć czterema wkrętami i przypnij do masztu dwiema opaskami. Obrócone o 90° pasuje do poziomego ramienia.
- **Antena GNSS ma wystawać nad koniec masztu.** Najlepiej, żeby maszt kończył się na wysokości siodła.
- Kabel zasilający wychodzi po stronie przeciwnej do masztu. Zrób na nim pętlę w dół, żeby woda nie spływała do dławika.
- Antena Wi-Fi ma wisieć z boku masztu, na ramieniu co najmniej 15 cm od rury stalowej. Maszt tuż obok zasłania jedną stronę.
- Na górne krawędzie osłony Wi-Fi daj cienki pasek silikonu: tam spływa woda.
- Dwa otwory 2,5 mm w dolnej głowicy i otwór w czubku osłony odprowadzają skropliny. Nie zaklejaj ich.

## 8. Co mówi symulacja

Obie anteny liczone razem, z obrysami płytek i przewodem GNSS, bez plastiku i masztu.

| Wielkość | Wynik |
|---|---|
| GNSS, zysk w zenicie: L5 / L1 | 2,0 / 3,0 dBic |
| GNSS, SWR: L5 / L1 | 1,2 / 1,2 |
| Wpływ płytek i anteny Wi-Fi na zysk GNSS | do 0,1 dB w zenicie, do 0,3 dB przy 10° |
| Izolacja między antenami przy 2,4 GHz | 42-45 dB |
| Wi-Fi, SWR | 1,1 |
| Wi-Fi, zysk na wysokości bazy / 10° niżej / 30° niżej / prosto w dół | -1,8 / -0,3 / 1,7 / 3,7 dBic |

- Antena Wi-Fi świeci w dół, więc najlepiej działa z bazą zawieszoną **wyżej niż robot**. Na tej samej wysokości jest słabsza od zwykłego prętu.
- Robot ma zwykle antenę o polaryzacji liniowej. Odejmij wtedy ok. 3 dB. W zamian sygnał nie znika, gdy robot się przechyli.
- Dla bazy na wysokości robota wybierz na dole **Głowicę z gniazdem G 1/2** i zbuduj monopol albo dipol z panelu Wi-Fi.
- Plastik przesunie rezonans w dół. Wsporniki dotykają drutu tylko w kilku miejscach, więc przesunięcie powinno być mniejsze niż ok. 7%
  zmierzone dla pełnego walca z PETG, ale ile dokładnie, pokaże dopiero pomiar. Wynik wpisz w panelu anteny jako skalę.

## 9. Zmiany w programie

Otwórz `Stacja_BS.FCStd` z zainstalowanym Generatorem Anten. Dwuklik na **Stacja BS w rurze** zmienia rurę, dławik i siodło.
Dwuklik na antenę zmienia jej wymiary, a głowica sama ustawia się na końcu rury. Przyciski STL i 3MF w panelu stacji zapisują wszystkie części.
