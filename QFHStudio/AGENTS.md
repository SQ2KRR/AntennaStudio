# Rozwój Generatora Anten

Przeczytaj STAN_PROJEKTU.md, SDK/README.md, SDK/ZRODLA.md i raport testów. Nie zmieniaj nazw klas odczytywanych z FCStd ani definicji istniejących pól bez migracji. Zachowaj pracę offline i wspólny pakiet montażu. Oddziel metal od druku. Polskie identyfikatory bez znaków diakrytycznych, dokumentacja i komunikaty po polsku.

Jedynym źródłem numeru programu jest package.xml. Format X.Y, Y od 0 do 9. Przy nowej dużej możliwości, zmianie obsługi lub niezgodności danych ze starszym programem zwiększ X o jeden i wyzeruj Y. W pozostałych przypadkach zwiększ Y o jeden. Po X.9 przejdź do kolejnego X.0. Nie powtarzaj wydanych numerów, nie przemianowuj wydań historycznych. Cały zestaw ma wspólny numer, także nazwy paczek i dokumentacja. Tylko jeśli narzędzie tego wymaga, dodaj trzeci człon zero na jego wejściu. Przy tym samym X dane muszą działać w obie strony. Zawsze obsługuj starsze pliki. Przed wydaniem uzasadnij numer, sprawdź jego zgodność, opisz osobno zmiany, wyniki i ograniczenia. Nie zmieniaj tych zasad bez zgody właściciela.

Nową antenę dodaj jako podklasę `Rodzina` według SDK/README.md. Bez teorii ze źródłem, zasilania, złącza, uchwytów i rysunków nie trafia na listę. Część bez obliczeń radiowych dodaj jako moduł API 1 w osobnym katalogu. Wskaż stronę, wzór, zakres i niezależny przykład liczbowy. Sprawdź wartości graniczne, kolizje, szczelność siatek, ponowne otwarcie i przywrócenie parametrów. Nie przedstawiaj symulacji jako pomiaru.

Własny kod publikujemy na MIT; zachowujemy oddzielne licencje oraz informacje o źródłach cudzych składników.
