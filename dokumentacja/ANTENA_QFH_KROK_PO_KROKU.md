# Antena QFH dla GNSS, krok po kroku

Wydrukowany wspornik prowadzi miedziany drut, więc antena wychodzi powtarzalnie. Taka antena autora, z odbiornikiem Quectel LC29H, uzyskała RTK FIX 26.12.2026.

## Potrzebne

| Element | Uwagi |
|---|---|
| Drut miedziany z żyły 2,5 mm², Ø 1,78 mm | około 0,6 m |
| Wspornik i podstawa z drukarki | u autora PLA; na dach lepiej PETG lub ASA, w jasnym kolorze |
| Cienki przewód 50 Ω z wtykiem do odbiornika | jak najkrótszy |

## Wykonanie

1. W Generatorze Anten wybierz **QFH klasyczna** dla L1 i L5. Wpisz średnicę drutu 1,78 mm i naciśnij **Zbuduj antenę**.
2. Wydrukuj części i utnij druty na długości z wykazu części. Dla anteny z projektu stacji bazowej są to:

   | Druty | Sztuk | Uciąć |
   |---|---|---|
   | A1, A2 – duża pętla | 2 | 146,2 mm |
   | B1, B2 – mała pętla | 2 | 115,6 mm |

   W tych długościach jest po 5 mm na końcach, na lutowanie.
3. Ułóż druty w rowkach. Na dole połącz A1 z A2 oraz B1 z B2. Pętle A i B krzyżują się tam **bez styku**.
4. Na górze przylutuj żyłę przewodu do A1 i B1, a ekran do A2 i B2. Zamiana końców tylko jednej pętli kieruje antenę w dół, chociaż SWR nadal wygląda dobrze.
5. Sprawdź omomierzem, czy pętle nie stykają się na dolnym skrzyżowaniu. Jeśli masz analizator, zmierz SWR z osłoną i bez niej.
6. Ustaw antenę pod otwartym niebem, z dala od metalu i ścian, i poczekaj na FIX.

## Dalej

- Cała stacja z rurą, elektroniką i drugą anteną: [instrukcja stacji bazowej](../QFHStudio/docs/STACJA_BS.md)
- Statyw z gwintem G 1/2: [Statywy](https://github.com/SQ2KRR/Statywy)

Zysku i charakterystyki gotowej anteny nie zmierzono. Wymiary egzemplarza z próby RTK mogły się różnić od podanych, bo nie zapisano jego projektu.
