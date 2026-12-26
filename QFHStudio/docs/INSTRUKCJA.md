# Antenna Studio 0.3.3, instrukcja użytkownika

Dodatek do FreeCAD-a: anteny GNSS i Wi-Fi do druku 3D, ich podstawy, osłony, uchwyty złączy i połączenie z obudową.
Działa lokalnie, bez konta i bez internetu. To wersja beta: wyniki radiowe są symulacją, a pasowań nie potwierdzono wydrukiem.

## 1. Instalacja i aktualizacja

### Makrem
1. Wypakuj z ZIP-a sam plik `Instaluj.FCMacro`, a ZIP zostaw nierozpakowany.
2. We FreeCAD-zie: **Makro > Makra…**, wskaż folder z tym plikiem, wybierz go i kliknij **Wykonaj**.
3. Kliknij **Wybierz ZIP i zainstaluj…**, wskaż ZIP i uruchom FreeCAD ponownie.

![Okno instalatora](m0_instalator.png)

Makro zmienia tylko folder `QFHStudio`. Poprzednia wersja trafia do kopii obok folderu `Mod`, a przycisk
**Przywróć poprzednią wersję** ją odzyska. Uszkodzona paczka niczego nie zmienia.

### Ręcznie
W konsoli Pythona FreeCAD-a wpisz `App.getUserAppDataDir()`. Usuń z podkatalogu `Mod` stary folder `QFHStudio` i rozpakuj tam ZIP.
Ma powstać `Mod/QFHStudio/InitGui.py`. Ścieżka z konsoli jest właściwa także dla Flatpaka, AppImage i Windows.

Przed aktualizacją zrób kopię plików FCStd: starsza wersja nie przeczyta nowego zapisu.

## 2. Pierwsza antena
1. Wybierz środowisko **Antenna Studio**. Panel otworzy się po prawej.
2. Kliknij zestaw, na przykład **L1 + L5, jedna QFH**.
3. Kliknij **Zbuduj antenę**. Liczenie trwa około minuty; pasek pokazuje postęp, a **Przerwij** kończy bez zmian.
4. Przeczytaj ocenę na dole panelu.
5. Kliknij **3MF** albo **STL**. Drutów i blachy w tych plikach nigdy nie ma.

![Gotowa antena](m2_antena.png)

- ● spełniono, ▲ uwaga, ■ błąd.
- Pozostałe ustawienia odsłania **Opcje zaawansowane**. Ukryte zachowują swoje wartości.
- Kółko myszy przewija panel i nigdy nie zmienia suwaków.
- Projekt otworzysz ponownie dwuklikiem w drzewie. **Zacznij nowy projekt** zostawia obecny i zaczyna następny.
- Podpowiedzi wyłączysz i przywrócisz w sekcji **Uchwyty, obudowa i pomoc**.

## 3. Wyniki i dokumentacja
Zakładka **Wyniki** pokazuje SWR, impedancję, zysk, współczynnik osiowy i kształt wiązki. Pas w tle to wymagane pasmo.

![Wyniki](m3_wyniki.png)

**Zapisz raport, rysunki i instrukcję PDF…** tworzy:

| Plik | Zawartość |
|---|---|
| `…_instrukcja.pdf` i `.md` | druty, części, schemat, kolejność montażu, wyniki, źródła wzorów |
| `…_widoki`, `…_rozwiniecie`, `…_schemat` (SVG i PNG) | widoki z góry, z boku i izometryczny, miejsca gięć, połączenia |
| `…_wykaz_drutow.csv` | każdy drut: średnica, długość w osi, zapasy, cięcie, gięcia, końce |
| `…_wyniki.csv`, `…_projekt.json` | liczby z symulacji i parametry |
| `QFH_model.s1p` (albo `.s2p`, `.s4p`) | model do porównania z VNA |

**Zapisz serię długości** liczy antenę dla drutów od -10 do +10%. To plan próby warsztatowej, a nie jej wynik.

## 4. Druty i lutowanie
- **W osi** to długość elektryczna i geometryczna. **Uciąć** to ta długość plus zapas na lutowanie, po 5 mm na lutowany koniec.
- Gięcia mierz od początku uciętego drutu.
- A to duża pętla, B mała. A1 i B1 łączysz z żyłą (P1), A2 i B2 z ekranem (P2). Na dole łączysz A1 z A2 oraz B1 z B2.
- Pętle A i B krzyżują się na dole bez styku.
- **Znaki ramion na brzegu walca** (Szkielet, opcje zaawansowane) dodają nacięcia: jedno przy A1, dwa przy B1, trzy przy A2, cztery przy B2.
- Zamiana końców tylko jednej pętli kieruje wiązkę w dół, chociaż SWR zostaje dobry.
- Napis „Gotowość elektryczna: nie” oznacza, że antena potrzebuje układu fazującego, którego dodatek nie projektuje.

## 5. Podstawa, złącze i osłona

![Mocowanie](m4_mocowanie.png)

**Złącze Studio** to wspólny opis dla anteny i obudowy: gwint G 1/2 z kanałem w osi, inne gwinty, kołnierz na 2 albo 4 wkręty, bagnet i obejma.

- **Nakrętka od środka**: antena się nie obraca, więc przewód się nie skręca. To ustawienie domyślne.
- **Wkręcany w ściankę**: podłącz przewód dopiero po dokręceniu.
- Kanał 11 mm przepuszcza gotowy wtyk SMA. Panel ostrzega, gdy wtyczka nie przejdzie albo zostaje za mało plastiku.
- G to gwint rurowy walcowy. Nie pasuje do NPT ani do stożkowego R/BSPT.
- **Próbka do sprawdzenia pasowania** drukuje małe kawałki obu stron. Zrób ją przed całością.

Osłona może być walcem, ostrołukiem, kopułą albo stożkiem, na wkręty, gwint, bagnet lub zatrzaski. Zalecane: wkręty, naturalny PETG albo ASA,
ścianka 1-2 mm, odstęp od drutu 5-15 mm. Uszczelka i odpływ są osobnymi opcjami. Szczelności projekt nie gwarantuje,
a wpływ osłony na rezonans trzeba zmierzyć.

## 6. Połączenie z obudową

![Stacja](m9_stacja.png)

1. Zbuduj antenę ze **Złączem Studio** w tym samym dokumencie co obudowa.
2. Otwórz **Połącz antenę z obudową** i kliknij **Weź złącze z zaznaczonej anteny**.
3. Zaznacz płaską ścianę i kliknij **Weź zaznaczoną ścianę obudowy**. W razie potrzeby przesuń złącze.
4. **Wykonaj gniazdo**. Oryginalna obudowa zostaje bez zmian i tylko się ukrywa.
5. **Złóż stację z zaznaczoną anteną**. Program sprawdzi zgodność stron i kolizje.
6. **Zapisz obudowę z gniazdem**. Użyj tego przycisku zamiast zwykłego eksportu, bo sprawdza, czy siatka gwintu jest szczelna.

Jeśli ścianka ma inną grubość niż założona w antenie, panel to powie. Popraw ją w złączu anteny i zbuduj antenę ponownie.
Do tego samego gniazda pasuje każda antena z tym samym złączem, na przykład GNSS i Wi-Fi.
Gdy obudowa ma już inne złącze, użyj sekcji **Przejściówka do innego złącza**.

## 7. Anteny Wi-Fi 2,4 GHz

![Wi-Fi](m6_wifi.png)

| Antena | Kierunek | SWR w modelu | Zysk w modelu | Trudność |
|---|---|---|---|---|
| Monopol z przeciwwagami | dookólna | do 1,2 | 1,8 dBi | mała |
| Dipol tulejowy | dookólna | do 1,3 | 1,5 dBi | średnia |
| Biquad z reflektorem | kierunkowa | do 1,3 | 10 dBi, reflektor nieskończony | średnia |
| Kolinearna | dookólna, bardziej płaska | do 2,0 | 4 dBi | duża |

- Zacznij od monopolu. Długości drutów dobiera symulacja tej anteny, a nie wzór dla QFH.
- **SMA i RP-SMA** mają ten sam gwint, ale inny styk. Skręcą się ze sobą i nie zadziałają.
- Linia „Z kablem” pokazuje, jak bardzo SWR zależy od długości przewodu. Duża różnica oznacza prąd na ekranie.
- Nadajnik Wi-Fi może pogorszyć odbiór GNSS. Bezpiecznej odległości nie da się podać bez próby: porównaj C/N0 z Wi-Fi wyłączonym i włączonym.

## 8. Uchwyty SMA

![Uchwyt SMA](m7_uchwyt.png)

1. Wybierz złącze i **zmierz je suwmiarką**. Liczby z kart katalogowych są punktem startowym, a grubość kołnierza zawsze zmierz.
2. Wybierz konstrukcję: wsuwany od góry lub z boku, dzielony z pokrywą, wspornik na nakrętkę albo na kołnierz.
3. Wydrukuj **próbkę pasowania**: kieszeń kołnierza, otwór gwintu, pilot i otwór przelotowy.
4. Ustaw uchwyt współrzędnymi albo na zaznaczonej ścianie. Możesz sprawdzić kolizje i połączyć go z bryłą.

Złącze trzyma kieszeń i zawleczka, a przewód opaska zaciskowa, więc siły nie idą przez lutowanie.
Pilot 1,8 mm pod wkręt 2 mm sprawdził się w praktyce; 2,4 i 2,7 mm to propozycje do próby.

## 9. Kanał na przewód

![Kanał](m8_kanal.png)

Wpisz punkty trasy, po jednym w wierszu, albo zaznacz wierzchołki modelu. Zakręty dostają łuki o podanym promieniu gięcia.
**Sam znajdź drogę** omija zaznaczone bryły trasą z najwyżej dwoma załamaniami. Kanał otwarty i z pokrywą musi być płaski,
a rurka może iść w trzech wymiarach.

## 10. Stacja BS w obudowie rurowej

![Stacja BS](m10_rura.png)

Ikona z rurą i dwiema antenami albo **Antenna Studio > Stacja BS w obudowie rurowej**. Przycisk **Zbuduj stację** tworzy rurę na LC29H-BS
i NodeMCU-32, QFH L1 + L5 na górze i QFH Wi-Fi pod spodem.

- Na każdym końcu możesz wybrać nową antenę, gotową QFH z dokumentu albo głowicę z gniazdem G 1/2 dla innych anten.
- Dwuklik na antenę otwiera jej własny panel. Po zmianie głowica zostaje na końcu rury.
- STL i 3MF w tym panelu zapisują całą stację, uszczelki z TPU osobno.

Druk, druty i składanie opisuje `docs/STACJA_BS.pdf`.

## 11. Druk i montaż
- Orientacja w plikach STL i 3MF jest już ustawiona. Kopułę i ostrołuk drukuje się krawędzią na stole. Kopuła zwykle wymaga podpór, ostrołuk nie.
- Uszczelki z TPU są w osobnym pliku 3MF.
- Gwinty drukuj warstwą do 0,2 mm. Gdy są za ciasne, zwiększ luz promieniowy, zamiast skalować całą część.
- Montaż: druty, lutowanie, pomiar SWR bez osłony, osłona, drugi pomiar.

## 12. Strojenie po wydruku
Zmierz antenę NanoVNA i zapisz S1P z zapasem 15% z każdej strony pasma. **Popraw skalę z pliku S1P** porówna krzywą z modelem
i zmieni wymiary następnego wydruku. Pomiar SWR nie dowodzi polaryzacji RHCP.

## 13. Gdy coś nie działa
| Objaw | Co zrobić |
|---|---|
| Nie widać środowiska | Sprawdź, czy istnieje `Mod/QFHStudio/InitGui.py`, bez podwójnego folderu |
| Czerwony komunikat | Szczegóły są w **Widok > Panele > Widok raportu** |
| L5 słabsze od L1 | `docs/AUDYT_RF.md`: kolejność sprawdzania i próba A/B |
| Rezonans za nisko | To normalny wpływ plastiku. Popraw skalę z pomiaru |
| Gniazdo nie powstaje | Kołnierz musi cały leżeć na płaskiej ścianie; przesuń go albo zmniejsz |
| Druty w pliku ze starszej wersji | Kliknij antenę dwukrotnie w drzewie, wtedy zamienią się w podgląd |

## 14. Czego program nie wie
Symulacja liczy goły metal w powietrzu: bez plastiku, osłony, strat, masztu i konkretnego gniazda. Reflektor jest nieskończony.
Nie wykonano pomiarów radiowych, prób szczelności ani wydruków pasowania tej wersji.
