"""Tworzy docs/FORMAT_JSON.md z definicji pól, zakresów i jednostek w kodzie.

Uruchom w Pythonie FreeCAD-a z katalogu dodatku: python docs/zbuduj_format_json.py
Test `testy/test_projekt_json.py` sprawdza, że każdy opis istnieje i że plik odpowiada kodowi.
"""
import sys
from dataclasses import fields
from pathlib import Path

DODATEK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(DODATEK))

from qfh_studio import krzywe, mechanika as mech, obliczenia as o, projekt_json as pj, strojenie  # noqa: E402

OPISY = {
    "antena": {
        "pasma": "Lista jednego albo dwóch pasm (dwa: anteny jedna w drugiej). Pola pasma opisuje osobna tabela.",
        "drut": "Średnica gołego drutu. Drut 2,5 mm² ma 1,784 mm.",
        "scianka": "Grubość ścianki szkieletu.",
        "rowek_wciety": "Rowek na drut wcięty w ściankę zamiast rowka między żebrami. Dotyczy walca.",
        "luz_drutu": "Luz drutu w rowku i otworach, na średnicy.",
        "luz_pasowania": "Luz między częściami formy, na promieniu.",
        "promien_giecia": "Promień gięcia drutu w narożach pętli.",
        "smuklosc": "Stosunek średnicy do wysokości (D/H). Przy wymiarach z suwmiarki wynika z `wymiary_mm`.",
        "skret": "Skręt pętli w obrotach. Klasyczna QFH ma 0,5.",
        "topologia": "Rodzaj anteny.",
        "szkielet": "Kształt formy, na której leży drut.",
        "rura": "Promień rury w osi jako część promienia anteny. Dotyczy skrzydeł i wsporników.",
        "wsporniki": "Liczba pięter wsporników.",
        "segmenty": "Na ile części wzdłuż osi dzieli się forma.",
        "stopka": "Wysokość stopki szkieletu pod drutami. 0 = dobiera program, gdy jest podstawa.",
        "kabel": "Średnica kabla zasilającego.",
        "kanal": "Rurka na kabel w osi walca.",
        "prawoskretna": "true = RHCP, false = LHCP.",
        "obnizenie": "Obniżenie anteny zewnętrznej względem wewnętrznej, jako część wysokości. Ustala strojenie.",
        "obrot": "Obrót anteny zewnętrznej względem wewnętrznej. Ustala strojenie.",
        "opor": "Impedancja odniesienia dla SWR.",
        "swr_cel": "Cel: SWR najwyżej.",
        "osiowosc_cel": "Cel: współczynnik osiowy (AR) najwyżej, w dB.",
        "zysk_cel": "Cel: zysk realizowany co najmniej, w dBic.",
        "elewacja_cel": "Od tej elewacji sprawdzany jest zysk. 90 = tylko zenit.",
        "krzywa": "Parametry helisy i spirali. Osobna tabela.",
        "znaki": "Nacięcia oznaczające ramiona na brzegu walca.",
        "rura_scianka": "Ścianka rury w osi: 0 albo 1–4 mm. 0 = dobiera program: tyle co `scianka`, najwyżej 2 mm. Od formatu 2.",
    },
    "pasmo": {
        "f": "Częstotliwość środkowa.",
        "szerokosc": "Szerokość wymaganego pasma, najwyżej 60% częstotliwości.",
        "skala": "Kalibracja z pomiaru: mnoży wymiary drutu przy budowie. 1 = bez kalibracji.",
        "dlugosc": "Średnia długość pętli w długościach fali. 0 = jeszcze niestrojona; program policzy ją sam.",
        "rozstrojenie": "Względna różnica długości dużej i małej pętli. Ustala strojenie albo `wymiary_mm`.",
        "przerwa_od": "Początek przerwy w paśmie (0 = bez przerwy). W przerwie cele nie obowiązują.",
        "przerwa_do": "Koniec przerwy w paśmie.",
    },
    "krzywa": {
        "ramiona": "Liczba ramion helisy albo spirali.",
        "zwoje": "Liczba zwojów.",
        "kat": "Pochylenie zwoju helisy, w stopniach.",
        "obwod": "Obwód zwoju helisy w długościach fali.",
        "stozek": "Stożek helisy: średnica góra / dół.",
        "rodzaj": "Rodzaj spirali płaskiej.",
        "obwod_zewn": "Obwód zewnętrzny spirali w długościach najdłuższej fali.",
        "srednica_wewn": "Odstęp zasilania spirali w długościach najkrótszej fali.",
        "reflektor": "Reflektor pod spiralą.",
        "odstep": "Wysokość spirali nad reflektorem w długościach fali.",
    },
    "mechanika": {
        "mocowanie": "Dolne przyłącze całości do masztu albo obudowy. To inne połączenie niż szkielet z talerzem.",
        "stopka": "Stopka szkieletu wchodząca w podstawę.",
        "gwint": "Gwint dolnego przyłącza.",
        "gwint_srednica": "Średnica gwintu własnego.",
        "gwint_skok": "Skok gwintu własnego.",
        "luz_gwintu": "Luz gwintu dolnego przyłącza, na średnicy.",
        "dlugosc": "Długość gwintu albo obejmy dolnego przyłącza.",
        "srednica_rury": "Średnica rury masztu dla obejmy i króćca.",
        "sruba": "Rozmiar śrub mocowania (M).",
        "rozstaw": "Rozstaw śrub płyty.",
        "grubosc": "Grubość płyty podstawy albo obejmy.",
        "wylot_boczny": "Kabel wychodzi bokiem płyty zamiast przez środek.",
        "oslona": "Osłona pogodowa.",
        "oslona_scianka": "Grubość ścianki osłony.",
        "oslona_luz": "Odstęp osłony od drutu.",
        "uszczelka": "Rowek i uszczelka TPU pod osłoną.",
        "odplyw": "Otwory odpływowe. W komorze terenowej dno zostaje zamknięte.",
        "komora": "Komora pod talerzem.",
        "plytka_dlugosc": "Długość płytki LNA w komorze.",
        "plytka_szerokosc": "Szerokość płytki LNA w komorze.",
        "komora_wysokosc": "Wysokość komory. Komora terenowa ma co najmniej 36 mm.",
        "gniazdo_sma": "Gniazdo w bocznej ściance komory.",
        "zacisk": "Zacisk odciążający kabel.",
        "szablony": "Szablony do gięcia drutu.",
        "probka": "Próbki pasowania gwintów do wydrukowania przed całością.",
        "zlacze": "Definicja złącza montażowego jako tekst JSON w formacie `studio.zlacze-montazowe`. Pusta, gdy mocowanie nie jest złączem.",
        "oslona_ksztalt": "Kształt osłony.",
        "oslona_mocowanie": "Sposób mocowania osłony do talerza.",
        "oslona_zapas": "Dodatkowa wysokość osłony nad anteną.",
        "wentylacja": "Otwory wentylacyjne u dołu osłony.",
        "rura": "Definicja końca rury obudowy jako tekst JSON. Ustawia ją edytor obudowy rurowej.",
        "odwrocona": "Antena wisi pod obudową rurową.",
        "gniazdo_typ": "Rodzaj gniazda w komorze.",
        "slupki": "Słupki pod płytkę LNA w komorze. Komora terenowa ich nie ma.",
        "stopka_m": "Gwint trzpienia szkieletu (M). 0 = bez gwintu: szkielet wsuwany albo w jednej bryle z talerzem.",
        "luz_stopki": "Luz gwintu trzpienia, na średnicy.",
        "teren": "Profil konstrukcji: 0 zwykła, 1 wzmocniona, 2 pancerna. To grubości części, a nie klasa wytrzymałości.",
        "molet_klosza": "Faktura chwytu na osłonie.",
        "molet_podstawy": "Faktura chwytu na komorze albo brzegu talerza.",
        "suwmiarka": "Antena ma dokładnie wymiary z `wymiary_mm`, bez strojenia.",
        "po_zewnatrz": "Wysokości w `wymiary_mm` są mierzone po zewnętrznej stronie drutu, a nie w jego osi.",
        "obrotowa": "Trzpień przechodzi przez talerz i trzyma go nakrętka od spodu. Wymaga `stopka_m` 16, 20 albo 24 i komory terenowej.",
        "romby_klosza": "Molet diamentowy na osłonie zamiast prostego.",
        "romby_bazy": "Molet diamentowy na komorze zamiast prostego.",
        "podzialka": "Podziałka moletu diamentowego.",
        "wypuklosc": "Wysokość faktury ponad ściankę.",
        "uszczelniona_komora": "Komora terenowa: gniazdo SMA z boku, zamknięte dno, uszczelka TPU na styku z talerzem.",
        "jednoczesciowa": "Szkielet i talerz w jednej bryle. Wyklucza `stopka_m` i `obrotowa`. Od formatu 2.",
    },
    "strojenie": {
        "smuklosc": "Program dobiera D/H do pasma.",
        "skret": "Program dobiera skręt do pasma.",
        "srednica_max": "Największa dopuszczalna średnica anteny. 0 = bez ograniczenia.",
        "wysokosc_max": "Największa dopuszczalna wysokość anteny. 0 = bez ograniczenia.",
    },
    "wymiary_mm": {
        "srednica_zewnetrzna": "Średnica anteny po zewnętrznej stronie drutu.",
        "duza": "Wysokość dużej ramki: w osi drutu albo, przy `po_zewnatrz`, po jego zewnętrznej stronie.",
        "mala": "Wysokość małej ramki, mierzona tak samo.",
    },
}

SEKCJE = (("antena", "Sekcja `antena`", o.Parametry), ("pasmo", "Jedno pasmo w `antena.pasma`", o.Pasmo), ("krzywa", "Sekcja `antena.krzywa`", krzywe.Krzywa),
          ("mechanika", "Sekcja `mechanika`", mech.Mechanika), ("strojenie", "Sekcja `strojenie`", strojenie.Swoboda))
TYPY = {bool: "true / false", int: "liczba całkowita", float: "liczba", str: "tekst"}

WSTEP = """# Format projektu anteny `{format}-{wersja}`

Ten plik powstaje ze skryptu `docs/zbuduj_format_json.py`. Nie poprawiaj go ręcznie: popraw opis w skrypcie i uruchom go ponownie.

Projekt anteny to jeden plik JSON z pełnymi ustawieniami panelu **QFH i helisa**. Zapisuje go przycisk **Zapisz projekt JSON…**, a czyta
**Wczytaj projekt JSON…** albo **Edytuj albo wklej JSON…**. Plik nie zawiera brył ani wyników symulacji: po wczytaniu program buduje model od nowa.

## Dwa różne pliki JSON

| Plik | Pole `format` | Co opisuje | Gdzie się go wczytuje |
|---|---|---|---|
| Projekt anteny | `{format}-{wersja}` | całą antenę: drut, szkielet, mocowanie, osłonę, komorę | sekcja **Wzorzec i projekt JSON** |
| Definicja złącza | `{zlacze}` | tylko złącze montażowe między anteną a obudową | przycisk JSON w sekcji **Mocowanie** |

Wczytanie jednego w miejsce drugiego kończy się komunikatem, który mówi, gdzie ten plik pasuje. Definicja złącza może być częścią projektu:
leży wtedy jako tekst w polu `mechanika.zlacze`.

Raport z przycisku na karcie **Rysunki** zapisuje jeszcze `QFH_projekt.json` z parametrami i wynikami symulacji. To raport do czytania,
a nie projekt: nie ma pola `format` i program go nie wczytuje.

## Budowa pliku

```json
{{
  "format": "{format}-{wersja}",
  "antena": {{ … }},
  "mechanika": {{ … }},
  "strojenie": {{ … }},
  "wymiary_mm": {{ "srednica_zewnetrzna": 50.0, "duza": 72.0, "mala": 52.0 }}
}}
```

Pole `wymiary_mm` występuje wtedy i tylko wtedy, gdy `mechanika.suwmiarka` ma wartość `true`. Antena dostaje wtedy dokładnie te wymiary,
a pola `antena.smuklosc`, `pasma[0].dlugosc` i `pasma[0].rozstrojenie` są z nich wyliczane przy wczytaniu.

## Wersje formatu i starsze pliki

| Wersja | Zapisuje ją | Co doszło |
|---|---|---|
| 1 | Generator Anten 10.0 i 11.0 | w 11.0 pola mechaniki: {dodane_11} |
| {wersja} | Generator Anten 12.0 | {dodane} |

Program czyta wszystkie wersje od 1 do {wersja}. W starszym pliku brakujące pola dostają wartości, przy których model wychodzi taki jak w programie,
który ten plik zapisał. Plik w bieżącej wersji musi mieć wszystkie pola. Plik z nowszego programu jest odrzucany z prośbą o aktualizację.

Program 11.0 nie przeczyta pliku w wersji {wersja}. Żeby wrócić do 11.0, zachowaj projekty zapisane w 11.0.

## Co program sprawdza przy wczytaniu

- Plik ma najwyżej {rozmiar} znaków i jest poprawnym JSON-em. Wartości `NaN` i `Infinity` są odrzucane.
- Każda sekcja ma dokładnie te pola, które opisują tabele. Brakujące i nieznane pola są wymieniane z nazwy.
- Każde pole ma właściwy typ, a liczba mieści się w zakresie z tabeli. Komunikat podaje ścieżkę pola, jego wartość i dozwolony zakres,
  na przykład: *Pole „antena.scianka” ma wartość 99 mm, a dozwolony zakres to 1-3 mm.*
- Teksty są tylko porównywane z listą dozwolonych wartości. Nic z pliku nie jest wykonywane jako kod.
- Po wczytaniu projekt przechodzi tę samą kontrolę co przed budową, więc zestaw, którego nie da się zbudować, dostaje powód odmowy.

Zapis idzie najpierw do pliku tymczasowego obok, a dopiero cały plik zastępuje poprzedni. Przerwany zapis nie niszczy dobrego projektu.
"""


def _wartosc(x):
    if isinstance(x, bool):
        return "true" if x else "false"
    if isinstance(x, str):
        return f'`"{x}"`'
    return f"{x:g}".replace(".", ",")


def _zakres(tabela, pole, wzor):
    zakres = pj.ZAKRESY.get(tabela, {}).get(pole)
    jednostka = pj.JEDNOSTKI.get(tabela, {}).get(pole, "")
    if isinstance(zakres, list):
        return ", ".join(_wartosc(x) for x in zakres)
    if zakres:
        return f"{_wartosc(zakres[0])} – {_wartosc(zakres[1])}" + (f" {jednostka}" if jednostka else "")
    return jednostka or ("" if isinstance(wzor, (bool, str)) else "do 1 000 000")


def _tabela(tabela, klasa, wzor):
    wiersze = ["| Pole | Typ | Domyślnie | Zakres albo dozwolone wartości | Znaczenie |", "|---|---|---|---|---|"]
    for pole in fields(klasa):
        wartosc = getattr(wzor, pole.name)
        if pole.name in ("pasma", "krzywa"):
            wiersze.append(f"| `{pole.name}` | {'lista' if pole.name == 'pasma' else 'obiekt'} | | | {OPISY[tabela][pole.name]} |")
            continue
        wiersze.append(f"| `{pole.name}` | {TYPY[type(wartosc)]} | {_wartosc(wartosc)} | {_zakres(tabela, pole.name, wartosc)} | {OPISY[tabela][pole.name]} |")
    return wiersze


def tresc():
    wzory = {"antena": o.Parametry((o.Pasmo(1500.0),)), "pasmo": o.Pasmo(1500.0), "krzywa": krzywe.Krzywa(), "mechanika": mech.Mechanika(), "strojenie": strojenie.Swoboda()}
    dodane = pj.DODANE[pj.WERSJA]
    tekst = WSTEP.format(format=pj.FORMAT, wersja=pj.WERSJA, zlacze=pj.definicja.FORMAT, rozmiar=f"{pj.NAJWIEKSZY_PLIK:,}".replace(",", " "),
                         dodane_11=", ".join(f"`{x}`" for x in dodane["mechanika"] if x != "jednoczesciowa"),
                         dodane="`antena.rura_scianka`, `mechanika.jednoczesciowa`")
    wiersze = [tekst]
    for tabela, tytul, klasa in SEKCJE:
        wiersze += [f"## {tytul}", "", *_tabela(tabela, klasa, wzory[tabela]), ""]
    wiersze += ["## Sekcja `wymiary_mm`", "", "| Pole | Zakres | Znaczenie |", "|---|---|---|"]
    wiersze += [f"| `{pole}` | {_zakres('wymiary_mm', pole, 0.0)} | {OPISY['wymiary_mm'][pole]} |" for pole in pj.WYMIARY]
    return "\n".join(wiersze) + "\n"


if __name__ == "__main__":
    (DODATEK / "docs" / "FORMAT_JSON.md").write_text(tresc(), encoding="utf-8")
    print("Zapisano docs/FORMAT_JSON.md")
