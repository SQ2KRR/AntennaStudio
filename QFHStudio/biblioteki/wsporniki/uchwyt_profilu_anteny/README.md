# Kostka antenowa na profil — 1.0

Moduł API 1, wbudowany w Generator Anten 7.1 (oddzielny od automatycznych złożeń anten).
Nie wymaga osobnej instalacji. W karcie „Projekt” wybierz kategorię
„Części i moduły”, potem kostkę antenową. Wygeneruj, zapisz FCStd, eksportuj jedynie części
drukowane do STL/3MF. Próbki metalu są opcjonalne i nie stanowią elementów do druku.

## Dwie konstrukcje

- Izolowana: dolny korpus przykręcony do profilu dwiema śrubami poza rurką;
  górna szczęka dociskana dwiema śrubami do ślepych otworów wkładek.
  Rurka bez wiercenia. Sprawdź omomierzem brak połączenia rurki z boomem.
- Centralna: jeden otwór przez obie szczęki, rurkę i boom, jedna śruba.
  Z metalową śrubą można uzyskać połączenie galwaniczne; z nylonową będzie
  ono izolowane, jeśli nie ma innych połączeń. Nie ma bezpośredniego styku
  rurki z profilem. Nie stosować do zwierania rozciętego wibratora.
  Przewiercenie elementu i pustego profilu osłabia konstrukcję; nie zgniataj
  przekroju, rozważ odpowiednie tulejki dystansowe i próbę obciążenia.

Profil 10–60 mm w obu niezależnych wymiarach, element Ø2–20 mm, pełny lub
rurowy. Ranty centrujące opcjonalnie 0–10 mm. Odstęp powierzchniowy 2,5–25 mm
zależnie od pozostałych wymiarów; wysokość osi h = odstęp + Ø rurki / 2.
Otwór montażowy = nominalna średnica śruby + 0,4 mm. Podkładki i wkładki
dobierz do realnego osprzętu; nie są modelowane jako oddzielne bryły.
Domyślnie Ø8, profil 20×20, odstęp 7,5 mm (oś 11,5 mm) i M4.
Otwory wkładek oraz luzy regulowane. Wersja izolowana jest dłuższa od centralnej;
sprawdź, czy zmieści się pomiędzy sąsiednimi elementami anteny.

## Przykładowe ustawienia mechaniczne (nie nowe receptury RF)

| Zastosowanie | Profil Al | Element Al | Mocowanie |
|---|---|---|---|
| 2 m | 20×20×2 | Ø10×2 | izolowane, M4 |
| 70 cm | 12×12×1 | Ø3 pełny | izolowane, M3, odstęp 5,5 mm |
| 70 cm / konstrukcja sztywniejsza | 20×20×2 | Ø5 pełny | izolowane, M4 |
| 2 m / pasywne elementy | 25×25×2 | Ø10×1,5 | centralne, M5 |

Długości elementów, odstępy osi i wysokość nad boomem dobieraj z konkretnego
projektu anteny. Izolacja galwaniczna nie oznacza braku wpływu boomu na RF.
Model nie liczy korekcji boomu ani zmiany impedancji i charakterystyki
przez śrubę lub dielektryk. Wymiary z jednego sposobu mocowania nie muszą
pasować do drugiego. Przed użyciem wykonaj pomiar VNA i próbę mechaniczną.

## Druk i montaż

Wydrukuj dwie szczęki i sprawdź pasowanie na rzeczywistym profilu. Rozważ ASA
do pracy na zewnątrz; dobierz ustawienia do tworzywa i wykonaj próbę obciążenia.
Wkładki termiczne nie mogą przebić dna otworu. Górna szczęka może być drukowana
na płaszczyźnie podziału, dolna z rantami wymaga oceny mostkowania, podpór
lub ułożenia na boku. Sprawdź orientację warstw w strefach śrub, pełzanie,
odporność UV, zabezpieczenie przed poluzowaniem i korozją. Brak certyfikacji
wytrzymałości i prób pogodowych.

## Odniesienia konstrukcyjne

- DG7YBN / SM7DTT, *Building Yagi Antennas*:
  https://dg7ybn.de/Building/Building.htm — przykłady izolowanych obejm
  dla 20×20 mm, większych profili i 7,5 mm odstępu powierzchniowego.
- DG7YBN, *Yagi Element Configuration Tool, manual v1.51*:
  https://www.dg7ybn.de/Yagi_Ele_Conf_Tool/Pics/Yagi_Element_Conf_Manual_v1_51.pdf
  — rozróżnienie sposobów prowadzenia elementów i korekcji boomu.

Moduł jest własną konstrukcją parametryczną, a nie reprodukcją rysunków.
Wersja modułu 1.0 zachowuje manifest i kod wersji ZIP; 7.0 odczyta jego projekt, jeżeli zainstalowano w niej ten moduł.
