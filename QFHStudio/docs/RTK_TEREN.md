# QFH RTK i Teren w Generatorze Anten 12.0

Ten plik opisuje wzorce **RTK** i **Teren**, ich składanie i to, co o nich wiadomo. Opis pól projektu JSON jest w [FORMAT_JSON.md](FORMAT_JSON.md),
a instalacja w [INSTALACJA.md](INSTALACJA.md).

## Co jest sprawdzone, a co nie

| Co | Stan |
|---|---|
| Wymiary drutu w modelu, zgodność panelu, pliku JSON, dokumentu FCStd i brył | sprawdzone programowo i w CAD |
| Bryły, zamknięte siatki, brak kolizji sztywnych części, praca gwintów, drożny kanał kabla | sprawdzone w CAD |
| Zamknięty zarys komory Teren z uszczelkami w modelu | sprawdzone w CAD |
| Pasowanie gwintów, ścisk uszczelek, szczelność | **wymaga wydruku i próby** |
| SWR, polaryzacja, zysk, praca RTK | **wymaga pomiaru RF**; symulacja liczy sam drut w powietrzu |

Program nie potwierdza klasy IP ani wytrzymałości. Profil „Pancerna” to grubsze części, a nie odporność wojskowa.

## Wymiary wzorców

| Wzorzec | Ø po zewnętrznej stronie drutu | Ø w osi drutu | Duża ramka | Mała ramka |
|---|---:|---:|---:|---:|
| RTK_95, Teren_95 | 47,5892 | 45,8052 | 68,4 | 49,4 |
| RTK_100, Teren_100 | 50 | 48,216 | 72 | 52 |
| RTK_105, Teren_105 | 52,4108 | 50,6268 | 75,6 | 54,6 |

Wymiary w mm, wysokości ramek w osi drutu. Drut miedziany 2,5 mm², średnica gołej żyły 1,784 mm, skręt 0,5 obrotu, RHCP.
Seria skaluje oś drutu: średnica gotowa to `d + (D − d) · k`. Drut, gwinty i gniazdo SMA zostają takie same.

Jeśli 72 i 52 mm zmierzyłeś po zewnętrznej stronie drutu, zaznacz **Wysokości mierzone po zewnętrznej stronie drutu** i dopiero potem wpisz liczby.
Samo przełączenie tego pola przelicza wskazania o jedną średnicę drutu i nie zmienia modelu.

Wzorzec 100% odtwarza trzy zmierzone wymiary czarnej anteny, a nie wszystkie jej szczegóły.

## Dwa wzorce, dwa połączenia szkieletu z talerzem

| | RTK | Teren |
|---|---|---|
| Połączenie szkieletu z talerzem | szkielet wkręcany w talerz, M20 × 1,5, 8 zwojów | trzpień M20 × 1,5 przez talerz, nakrętka od spodu |
| Kabel przy dokręcaniu | obraca się ze szkieletem: podłącz go po dokręceniu | stoi w miejscu |
| Komora | puszka na gniazdo SMA, w dnie otwór na kabel | komora terenowa: zamknięte dno, uszczelka TPU, SMA z boku |
| Wysokość komory | 20 mm | 36 mm |

W panelu to lista **Połączenie szkieletu z talerzem**. Oprócz tych dwóch są jeszcze konstrukcja wsuwana na dwa wkręty M3 i szkielet w jednej bryle z talerzem.

Trzy różne połączenia, których nie należy mylić:

1. **Szkielet – talerz**: lista wyżej. Gwint trzpienia M10 do M36 wybierasz w tej samej sekcji.
2. **Osłona – talerz**: trzy wkręty M3 i pierścień TPU w rowku na obwodzie talerza. Sekcja **Osłona i wyposażenie**.
3. **Całość – maszt**: gwint wewnętrzny G 1/2 pod komorą. Sekcja **Mocowanie**. W komorze terenowej gwint jest ślepy, a dno nad nim pełne.

## Zmiana względem 11.0, o której trzeba wiedzieć

W 11.0 rowek O-ringu pod kołnierzem leżał 0,45–0,63 mm od gwintu. Taka ścianka w druku FDM to jedna ścieżka albo żadna.
W 12.0 między rowkiem a gwintem i między rowkiem a brzegiem kołnierza zostaje co najmniej 1,2 mm.

| | 11.0 | 12.0 |
|---|---|---|
| Kołnierz szkieletu M20 | Ø 28 mm | **Ø 31 mm** |
| O-ring pod kołnierz | 22 × 2 mm | **24 × 2 mm** |
| Rowek czołowy | 2,6 × 1,6 mm | 2,6 × 1,6 mm (20% ścisku) |
| Ścianka rury szkieletu w profilu pancernym | 2 mm | **3 mm** |

Części z 11.0 i 12.0 nie są przez to wymienne w miejscu kołnierza. Wartości są punktem startowym do prób, tak jak w 11.0.

## Co wydrukować i co kupić

Dokładny wykaz dla każdego modelu jest w pliku `Wykaz_czesci.md` w jego folderze w paczce modeli.

**Teren** – druk sztywny (PETG albo ASA): szkielet, talerz, nakrętka trzpienia, komora, osłona. Druk z TPU: uszczelka osłony, uszczelka komory.
Do kupienia: O-ring 24 × 2 mm, O-ring 6 × 1 mm pod gniazdo SMA, gniazdo SMA na nakrętkę, kabel, drut miedziany 2,5 mm², 3 wkręty do tworzywa 3 × 8 mm, 4 wkręty 3 × 20 mm.

**RTK** – jak wyżej, ale bez nakrętki trzpienia, bez uszczelki komory i bez O-ringu pod SMA.

## Kolejność

1. **Próbki.** Wydrukuj próbkę trzpienia i próbkę nakrętki z folderu `0_Najpierw_probki_M20`, z tego samego materiału i w tym samym ustawieniu co części właściwe.
   Wkręcaj palcami. Ciasny gwint popraw polem **Luz gwintu trzpienia** (krok 0,05 mm) i wydrukuj próbkę jeszcze raz. Sprawdź też O-ring 24 × 2 mm w rowku.
2. **Druty.** Przeprowadź kabel przez szkielet i ułóż druty według `QFH_rozwiniecie.svg` i `QFH_schemat.svg`. Zostaw wolny koniec kabla od strony talerza.
3. **Szkielet i talerz.** Włóż O-ring w czysty rowek pod kołnierzem.
   Teren: przełóż kabel i trzpień przez talerz, trzymaj szkielet za kołnierz i dokręć nakrętkę od spodu ręką.
   RTK: wkręć szkielet w talerz do oporu kołnierza. Nie dokręcaj przez skrzydła ani przez drut.
4. **Gniazdo SMA.** Teren: O-ring 6 × 1 mm na gwint gniazda, gniazdo od zewnątrz tak, żeby O-ring trafił w wybranie pod sześciokątem, nakrętka od środka komory.
   Przylutuj kabel przed zamknięciem komory.
5. **Komora.** Teren: uszczelka TPU w rowek komory, talerz na komorę, cztery wkręty M3 dokręcane na krzyż w dwóch przejściach.
6. **Pomiar bez osłony**, potem druga uszczelka TPU w rowek na obwodzie talerza, osłona i trzy wkręty M3.

## Wymienne szkielety jako strojenie mechaniczne

Szkielety 95, 100 i 105% mają ten sam trzpień M20 i ten sam kołnierz. Wkręcają się więc w jeden talerz, a wymiana szkieletu nie wymaga rozbierania komory.
To najprostszy wykonalny sposób strojenia mechanicznego: trzy szkielety, jeden komplet talerza, komory i kabla, porównanie A–B–A na tym samym stanowisku.
Talerz i osłona wzorca 105% są największe; czy mniejsze szkielety mieszczą się pod jego osłoną, mówi plik `Kontrola_paczki.txt` w paczce modeli.

To propozycja sprawdzona tylko w CAD. Powtarzalność położenia po wymianie i trwałość gwintu po wielu skręceniach wymagają wydruku i prób.

## Ograniczenia

- Symulacja liczy drut w powietrzu. Plastik szkieletu i osłony przesuwa rezonans w dół; dla pełnego walca z PETG zmierzono ok. 7%. Tego wpływu program nie liczy.
- Pomiar SWR nie potwierdza polaryzacji RHCP, zysku ani jakości pracy RTK.
- Uszczelki i O-ringi są w modelu w stanie swobodnym. Objętość, o którą zachodzą na sztywne części, to zamierzony ścisk, a nie kolizja.
- Kanał w trzpieniu M20 ma Ø 12 mm i przepuszcza zaciśnięty wtyk SMA. W M16 i mniejszych kabel trzeba przeciągnąć przed założeniem wtyku; program o tym uprzedza.
