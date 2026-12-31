"""Panel QFH w prawdziwym oknie FreeCAD-a: wzorce, zgodność panelu, JSON, FCStd i geometrii, tryby, nieaktualny model, języki.

Uruchom `freecad testy/sprawdz_panel_qfh.py` (bez ekranu: pod xvfb-run). Wynik trafia do pliku OKNO.txt w folderze tymczasowym;
ostatni wiersz to „PANEL QFH OK” albo lista usterek. Język panelu ustawia zmienna SQ2KRR_JEZYK (pl, en, ru):
próba tłumaczeń to trzy uruchomienia, po jednym na język.
"""
import json
import os
import sys
import tempfile
import time
import traceback
from dataclasses import asdict
from pathlib import Path

DOM = Path(__file__).resolve().parents[1] if "__file__" in globals() else Path(os.environ["DODATEK"])
sys.path.insert(0, str(DOM))
WYNIK = Path(tempfile.gettempdir()) / "OKNO.txt"
DZIENNIK = open(WYNIK, "w", encoding="utf-8", buffering=1)
WZORCE = DOM / "qfh_studio" / "wzorce"
POLSKIE = set("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ")

import FreeCAD as App  # noqa: E402

try:
    from PySide6 import QtCore, QtWidgets
except ImportError:
    from PySide2 import QtCore, QtWidgets

usterki = []


def napisz(*tekst):
    print(*tekst, file=DZIENNIK)


def sprawdz(nazwa, warunek, opis=""):
    napisz(("  OK    " if warunek else "  BŁĄD  ") + nazwa + (f" | {opis}" if opis and not warunek else ""))
    if not warunek:
        usterki.append(nazwa)


def zdarzenia(ile=10):
    for _ in range(ile):
        QtWidgets.QApplication.processEvents()
        time.sleep(0.01)


def zbuduj(panel, limit=400):
    panel.rozpocznij()
    poczatek = time.time()
    while panel.obliczenia_trwaja and time.time() - poczatek < limit:
        zdarzenia(1)
    zdarzenia()
    return time.time() - poczatek


def stan(panel):
    return {"antena": asdict(panel.odczytaj()), "mechanika": asdict(panel.odczytaj_mechanike()), "strojenie": asdict(panel.odczytaj_swobode())}


def roznice(a, b, sciezka=""):
    wynik = []
    for klucz, x in a.items():
        y = b.get(klucz)
        if isinstance(x, dict):
            wynik += roznice(x, y, f"{sciezka}{klucz}.")
        elif isinstance(x, (list, tuple)) and x and isinstance(x[0], dict):
            for i, (u, v) in enumerate(zip(x, y)):
                wynik += roznice(u, v, f"{sciezka}{klucz}[{i}].")
        elif isinstance(x, float) and isinstance(y, (int, float)):
            if abs(x - y) > 1e-6:
                wynik.append(f"{sciezka}{klucz}: {x:g} -> {y:g}")
        elif x != y:
            wynik.append(f"{sciezka}{klucz}: {x!r} -> {y!r}")
    return wynik


def z_pliku(nazwa):
    from qfh_studio import projekt_json as pj
    p, m, s = pj.wczytaj((WZORCE / f"{nazwa}.json").read_text(encoding="utf-8"))
    return {"antena": asdict(p), "mechanika": asdict(m), "strojenie": asdict(s)}


def gabaryt_drutu(projekt):
    from qfh_studio import obiekty
    skrzynka = next(obiekty.ksztalt_czesci(c) for c in obiekty.czesci(projekt) if c.Rodzaj == "druty").BoundBox
    return round(skrzynka.XLength, 4), round(skrzynka.YLength, 4), round(skrzynka.ZLength, 4)


def proba_wzorcow(panel):
    napisz("Wzorce: wzorzec -> panel -> odczyt bez żadnej zmiany")
    for plik in sorted(WZORCE.glob("*.json")):
        panel.teren.wczytaj(plik)
        zdarzenia()
        sprawdz(plik.stem, not roznice(z_pliku(plik.stem), stan(panel)), roznice(z_pliku(plik.stem), stan(panel))[:6])
    panel.teren.wczytaj(WZORCE / "RTK_100.json")
    zdarzenia()
    zaznaczone = [g.text() for g in panel.gotowe_druty.grupa.buttons() if g.isChecked()]
    sprawdz("przycisk drutu 2,5 mm² zaznaczony dla Ø 1,784", len(zaznaczone) == 1 and "2" in zaznaczone[0], zaznaczone)
    panel.drut.pole.setValue(1.9)
    zdarzenia()
    sprawdz("własna średnica drutu odznacza przyciski", not any(g.isChecked() for g in panel.gotowe_druty.grupa.buttons()))


def proba_budowy(panel):
    from qfh_studio import obiekty, projekt_json as pj
    napisz("Budowa RTK_100: panel = JSON = FCStd = geometria")
    App.newDocument("RTK")
    panel.teren.wczytaj(WZORCE / "RTK_100.json")
    zdarzenia()
    czas = zbuduj(panel)
    sprawdz("projekt powstał", panel._projekt_istnieje(), panel.stan.text()[:300])
    projekt = panel.projekt
    wzor = z_pliku("RTK_100")
    w_dokumencie = {"antena": asdict(obiekty.odczytaj(projekt)), "mechanika": asdict(obiekty.odczytaj_mechanike(projekt)), "strojenie": asdict(obiekty.odczytaj_swobode(projekt))}
    sprawdz("FCStd = projekt JSON", not roznice(wzor, w_dokumencie), roznice(wzor, w_dokumencie)[:6])
    sprawdz("panel po budowie = projekt JSON", not roznice(wzor, stan(panel)), roznice(wzor, stan(panel))[:6])
    sprawdz("JSON z panelu = plik wzorca", json.loads(panel.teren.tekst()) == json.loads((WZORCE / "RTK_100.json").read_text(encoding="utf-8")))
    sprawdz("drut w modelu: Ø 50 po zewnętrznej stronie, 72 + drut wysokości", gabaryt_drutu(projekt) == (50.0, 50.0, 73.784), gabaryt_drutu(projekt))
    sprawdz("pomiar modelu 50 / 72 / 52", pj.pomiar(obiekty.odczytaj(projekt)) == [50.0, 72.0, 52.0])
    rodzaje = sorted(c.Rodzaj for c in obiekty.czesci(projekt))
    sprawdz("model ma 9 części, w każdym języku te same", rodzaje == ["druty", "komora", "oring_stopki", "oslona", "podstawa", "przewod", "uszczelka_oslony", "walec", "zlacze"], rodzaje)
    sprawdz("komunikat podaje wartość dobraną przez program", "antena.stopka = " in panel.stan.text(), panel.stan.text()[-400:])
    sprawdz("po budowie model jest aktualny", not panel.sprawdz_aktualnosc() and not panel.nieaktualne.isVisibleTo(panel))
    napisz(f"  budowa {czas:.0f} s")


def proba_zmian(panel):
    napisz("Zmiana ustawień po budowie")
    panel.scianka.ustaw(2.5)
    zdarzenia(120)      # znacznik odświeża zegar panelu
    sprawdz("znacznik nieaktualnego modelu po zmianie ścianki", panel.nieaktualne.isVisibleTo(panel))
    sprawdz("profil wymienia zmianę ręczną", panel.teren.przywroc.isEnabled() and "2" in panel.teren.opis_profilu.text().split(":")[-1], panel.teren.opis_profilu.text())
    panel.teren.przywroc.click()
    zdarzenia(120)
    sprawdz("przywrócenie profilu gasi znacznik", panel.scianka.wartosc() == 3.0 and not panel.nieaktualne.isVisibleTo(panel))
    sprawdz("po przywróceniu przycisk jest wyłączony i mówi dlaczego", not panel.teren.przywroc.isEnabled() and panel.teren.przywroc.toolTip())


def proba_suwmiarki(panel):
    from qfh_studio import obliczenia as obl, projekt_json as pj
    napisz("Wymiary z suwmiarki")
    przed = stan(panel)
    dobor = panel.auto_smuklosc.isChecked(), panel.auto_skret.isChecked(), panel.kalkulator.isChecked()
    panel.teren.zewn.setChecked(True)
    zdarzenia()
    zmienione = roznice(przed, stan(panel))
    sprawdz("zmiana odniesienia wysokości nie zmienia anteny", zmienione == ["mechanika.po_zewnatrz: False -> True"], zmienione)
    sprawdz("pola pokazują wysokości większe o drut", [round(x.value(), 3) for x in panel.teren.liczby] == [50.0, 73.784, 53.784])
    panel.teren.zewn.setChecked(False)
    zdarzenia()
    sprawdz("powrót odniesienia daje stan wyjściowy", not roznice(przed, stan(panel)))
    for pole in (panel.smuklosc, panel.kalkulator, panel.auto_smuklosc):
        sprawdz(f"wyszarzone pole ma powód w podpowiedzi ({type(pole).__name__})", not pole.isEnabled() and len(pole.toolTip()) > 30)
    panel.teren.recznie.setChecked(False)
    zdarzenia(120)
    sprawdz("wyłączenie trybu nie przestawia doboru ani kalkulatora", dobor == (panel.auto_smuklosc.isChecked(), panel.auto_skret.isChecked(), panel.kalkulator.isChecked()))
    sprawdz("po wyłączeniu trybu model jest oznaczony jako nieaktualny", panel.nieaktualne.isVisibleTo(panel))
    panel.teren.recznie.setChecked(True)
    zdarzenia(120)
    sprawdz("ponowne włączenie zachowuje wpisane wymiary", not roznice(przed, stan(panel)) and not panel.nieaktualne.isVisibleTo(panel), roznice(przed, stan(panel))[:6])
    App.newDocument("L1")
    panel.teren.wczytaj(WZORCE / "L1.json")
    zdarzenia()
    antena = obl.normalizuj(panel.parametry_do_zapisu())[0]
    panel.teren.recznie.setChecked(True)
    zdarzenia()
    wpisane = [x.value() for x in panel.teren.liczby]
    sprawdz("włączenie trybu wypełnia pola wymiarami anteny z panelu", all(abs(a - b) < 1e-6 for a, b in zip(wpisane, pj.pomiar(antena))), (wpisane, pj.pomiar(antena)))
    panel.teren.recznie.setChecked(False)
    zdarzenia()


def proba_strojonej(panel):
    """Antena strojona symulacją: sama mechanika jej nie przestraja, a projekt JSON opisuje dokładnie to, co zbudowano."""
    from qfh_studio import obiekty, panel_teren, projekt_json as pj
    napisz("Antena strojona: mechanika, JSON i zastąpienie projektu")
    App.newDocument("L1")
    panel.teren.wczytaj(WZORCE / "L1.json")
    zdarzenia()
    strojenie = zbuduj(panel)
    sprawdz("L1 zbudowana po strojeniu", panel._projekt_istnieje(), panel.stan.text()[:300])
    drut, dokument = gabaryt_drutu(panel.projekt), panel.projekt.Document
    dostrojona = obiekty.odczytaj(panel.projekt)
    zapisany = panel.teren.tekst()
    pasmo = json.loads(zapisany)["antena"]["pasma"][0]
    sprawdz("projekt JSON zawiera wymiary po strojeniu", pasmo["dlugosc"] == dostrojona.pasma[0].dlugosc > 0 and pasmo["rozstrojenie"] == dostrojona.pasma[0].rozstrojenie)
    panel.mechanika.pola_wyposazenia["oslona_luz"].ustaw(panel.mechanika.pola_wyposazenia["oslona_luz"].wartosc() + 1.0)
    panel.scianka.ustaw(2.5)
    zdarzenia(120)
    sprawdz("zmiana mechaniki oznacza model jako nieaktualny", panel.nieaktualne.isVisibleTo(panel))
    przebudowa = zbuduj(panel)
    po = obiekty.odczytaj(panel.projekt)
    sprawdz("sama mechanika nie przestraja anteny", gabaryt_drutu(panel.projekt) == drut and po.pasma == dostrojona.pasma and (po.smuklosc, po.skret) == (dostrojona.smuklosc, dostrojona.skret),
            (gabaryt_drutu(panel.projekt), drut))
    napisz(f"  strojenie i budowa {strojenie:.0f} s, przebudowa po zmianie mechaniki {przebudowa:.0f} s")
    ile_obiektow = len(dokument.Objects)
    # Ten sam projekt z pliku w nowym dokumencie: ma powstać ta sama antena, bez ponownego strojenia.
    panel.teren.decyzja = panel_teren.NOWY_DOKUMENT
    panel.teren.zastosuj(pj.wczytaj(zapisany), "L1")
    zdarzenia()
    sprawdz("wczytanie do nowego dokumentu nie rusza poprzedniego", len(dokument.Objects) == ile_obiektow and App.ActiveDocument is not dokument)
    z_pliku_czas = zbuduj(panel)
    sprawdz("antena z projektu JSON ma ten sam drut co zbudowana", gabaryt_drutu(panel.projekt) == drut, (gabaryt_drutu(panel.projekt), drut))
    sprawdz("budowa z projektu JSON nie stroi od nowa", z_pliku_czas < max(20, strojenie * 0.7), f"{z_pliku_czas:.0f} s wobec {strojenie:.0f} s")
    # Świadome zastąpienie: nowy wzorzec w tym samym projekcie.
    drugi = panel.projekt.Document
    ile_obiektow = len(drugi.Objects)
    panel.teren.decyzja = panel_teren.ZASTAP
    panel.teren.wczytaj(WZORCE / "RTK_100.json")
    zdarzenia(120)
    sprawdz("po wyborze „Zastąp” stary model jest oznaczony jako nieaktualny", panel.projekt is not None and panel.nieaktualne.isVisibleTo(panel))
    zbuduj(panel)
    sprawdz("zastąpienie buduje w tym samym dokumencie i projekcie", panel.projekt.Document is drugi and gabaryt_drutu(panel.projekt) == (50.0, 50.0, 73.784),
            (len(drugi.Objects), ile_obiektow, gabaryt_drutu(panel.projekt)))
    panel.teren.decyzja = panel_teren.NOWY_DOKUMENT


def proba_trybow(panel):
    """Przejście do helisy albo do dwóch anten wyłącza wymiary z suwmiarki jawnie, a powrót pozwala je znowu włączyć."""
    from qfh_studio import obliczenia as obl
    napisz("Zmiana rodzaju anteny przy włączonych wymiarach z suwmiarki")
    App.newDocument("Tryby")
    panel.teren.wczytaj(WZORCE / "RTK_100.json")
    zdarzenia()
    panel.topologia.ustaw(obl.HELISA)
    panel._zmien_rodzaj()
    zdarzenia()
    sprawdz("helisa wyłącza wymiary z suwmiarki i mówi o tym", not panel.teren.recznie.isChecked() and not panel.teren.recznie.isEnabled()
            and len(panel.teren.recznie.toolTip()) > 30 and "QFH" in panel.stan.text(), panel.stan.text()[:200])
    sprawdz("po wyłączeniu projekt nie ma już trybu suwmiarki", not panel.odczytaj_mechanike().suwmiarka)
    panel.topologia.ustaw(obl.KLASYCZNA)
    panel._zmien_rodzaj()
    zdarzenia()
    sprawdz("powrót do QFH odblokowuje pole, ale go nie zaznacza", panel.teren.recznie.isEnabled() and not panel.teren.recznie.isChecked())
    panel.teren.recznie.setChecked(True)
    zdarzenia()
    sprawdz("wpisane wymiary przetrwały zmianę rodzaju anteny", [round(x.value(), 4) for x in panel.teren.liczby] == [50.0, 72.0, 52.0], [x.value() for x in panel.teren.liczby])
    panel.tryb.ustaw(1)
    panel.pokaz_zalezne()
    zdarzenia()
    sprawdz("dwie anteny wyłączają wymiary z suwmiarki", not panel.teren.recznie.isChecked() and not panel.teren.recznie.isEnabled())
    panel.tryb.ustaw(0)
    panel.pokaz_zalezne()
    zdarzenia()


def proba_konstrukcji(panel):
    from qfh_studio import obiekty, panel as modul, teren
    napisz("Konstrukcje, dobór gwintu i powrót do zestawu")
    panel.teren.wczytaj(WZORCE / "Teren_100.json")
    zdarzenia()
    for i in range(panel.teren.konstrukcja.count()):
        rodzaj = panel.teren.konstrukcja.itemData(i)
        panel.teren.konstrukcja.ustaw(rodzaj)
        zdarzenia()
        m = panel.odczytaj_mechanike()
        obiekty.przygotuj(panel.odczytaj(), m)
        sprawdz(f"konstrukcja „{rodzaj}” z panelu trafia do projektu i daje się zbudować", teren.konstrukcja(m) == rodzaj)
        z_gwintem = rodzaj in (teren.GWINT, teren.NAKRETKA)
        sprawdz(f"„{rodzaj}”: lista gwintów {'włączona' if z_gwintem else 'wyszarzona z powodem'}", panel.teren.gwint.isEnabled() == z_gwintem and len(panel.teren.gwint.toolTip()) > 30)
    panel.teren.konstrukcja.ustaw(teren.NAKRETKA)
    zdarzenia()
    sprawdz("nakrętka wymusza komorę terenową i mówi dlaczego", panel.teren.szczelna.isChecked() and not panel.teren.szczelna.isEnabled() and len(panel.teren.szczelna.toolTip()) > 30)
    panel.teren.konstrukcja.ustaw(teren.GWINT)
    panel.teren.gwint.ustaw(36)
    zdarzenia()
    panel.teren.dobierz()
    zdarzenia()
    sprawdz("dobór gwintu wybiera M20 i mówi o zmianie", panel.teren.gwint.wartosc() == 20 and "M36" in panel.stan.text() and "M20" in panel.stan.text(), panel.stan.text())
    panel._wybierz_zestaw(*modul.ZESTAWY[0][1:])
    zdarzenia()
    m = panel.odczytaj_mechanike()
    sprawdz("gotowy zestaw po wzorcu nie dziedziczy jego mechaniki", (m.stopka_m, m.obrotowa, m.suwmiarka, m.jednoczesciowa, m.uszczelniona_komora, m.teren) == (0, False, False, False, False, 0),
            (m.stopka_m, m.obrotowa, m.suwmiarka, m.jednoczesciowa, m.uszczelniona_komora, m.teren))


def proba_edytora(panel):
    """Okno „Edytuj albo wklej JSON…” klikane tak jak przez użytkownika: błąd zostawia tekst do poprawy, poprawny projekt trafia do panelu."""
    napisz("Okno edycji JSON")
    panel.teren.wczytaj(WZORCE / "RTK_100.json")
    zdarzenia()
    wynik = {}

    def obsluz(proba=0):
        okna = [w for w in QtWidgets.QApplication.topLevelWidgets() if isinstance(w, QtWidgets.QDialog) and w.isVisible()]
        if not okna:
            # Na obciążonym komputerze okno pojawia się później; bez ponowienia modalne okno czekałoby w nieskończoność.
            if proba < 100:
                QtCore.QTimer.singleShot(200, lambda: obsluz(proba + 1))
            return
        okno = okna[0]
        try:
            pole = okno.findChild(QtWidgets.QPlainTextEdit)
            sprawdzenie, wczytanie = okno.findChildren(QtWidgets.QPushButton)[:2]
            dobry = pole.toPlainText()
            zly = dobry.replace('"scianka": 3.0', '"scianka": 99')
            pole.setPlainText(zly)
            sprawdzenie.click()
            zdarzenia()
            wynik["komunikat"] = " ".join(e.text() for e in okno.findChildren(QtWidgets.QLabel))
            wczytanie.click()
            zdarzenia()
            wynik["po_bledzie"] = okno.isVisible() and pole.toPlainText() == zly
            pole.setPlainText(dobry.replace('"scianka": 3.0', '"scianka": 2.5'))
            wczytanie.click()
            zdarzenia()
            wynik["zamkniete"] = not okno.isVisible()
        except Exception as blad:
            wynik["blad"] = repr(blad)
        finally:
            if okno.isVisible():
                okno.reject()
    QtCore.QTimer.singleShot(300, obsluz)
    panel.teren.edytuj()
    zdarzenia()
    sprawdz("błąd w edytorze nazywa pole i zakres", "antena.scianka" in wynik.get("komunikat", "") and "99" in wynik.get("komunikat", ""), wynik)
    sprawdz("po błędzie okno zostaje otwarte z tekstem do poprawy", wynik.get("po_bledzie"), wynik)
    sprawdz("poprawiony tekst trafia do panelu i zamyka okno", wynik.get("zamkniete") and panel.scianka.wartosc() == 2.5, (wynik, panel.scianka.wartosc()))


def proba_serii(panel):
    from qfh_studio import projekt_json as pj
    napisz("Seria i zapis")
    panel.teren.wczytaj(WZORCE / "RTK_100.json")
    zdarzenia()
    wzor = {95: [47.5892, 68.4, 49.4], 100: [50.0, 72.0, 52.0], 105: [52.4108, 75.6, 54.6]}
    with tempfile.TemporaryDirectory() as folder:
        projekt = pj.wczytaj(panel.teren.tekst())
        pierwsza = panel.teren.zapisz_serie(*projekt, pj.procenty_serii(95, 105, 5), folder)
        for procent, wymiary in wzor.items():
            zapisane = json.loads((pierwsza / f"QFH_{procent}.json").read_text(encoding="utf-8"))["wymiary_mm"]
            sprawdz(f"seria {procent}%: {wymiary}", all(abs(zapisane[k] - w) < 1e-4 for k, w in zip(pj.WYMIARY, wymiary)), zapisane)
        druga = panel.teren.zapisz_serie(*projekt, [100], folder)
        sprawdz("druga seria trafia do nowego podkatalogu", druga != pierwsza and len(list(pierwsza.glob("*.json"))) == 3)


def proba_jezyka(panel):
    """W języku innym niż polski żaden napis ani podpowiedź nowych sekcji nie może zostać po polsku."""
    from qfh_studio.jezyk import jezyk
    napisz(f"Język panelu: {jezyk()}")
    panel.zaawansowane.setChecked(True)
    panel.teren.recznie.setChecked(True)
    zdarzenia()
    teksty, bez_podpowiedzi = [], []
    for kontrolka in panel.teren.findChildren(QtWidgets.QWidget):
        teksty.append(kontrolka.toolTip())
        if isinstance(kontrolka, (QtWidgets.QAbstractButton, QtWidgets.QLabel)):
            teksty.append(kontrolka.text())
        if isinstance(kontrolka, QtWidgets.QComboBox):
            teksty += [kontrolka.itemText(i) for i in range(kontrolka.count())]
        if isinstance(kontrolka, (QtWidgets.QAbstractButton, QtWidgets.QComboBox, QtWidgets.QAbstractSpinBox)) and not kontrolka.toolTip():
            bez_podpowiedzi.append(type(kontrolka).__name__ + ":" + (kontrolka.text() if hasattr(kontrolka, "text") else ""))
    teksty += [panel.nieaktualne.text(), panel.nieaktualne.toolTip(), panel.rura_scianka.toolTip(), panel.gotowe_druty.toolTip(), panel.smuklosc.toolTip()]
    sprawdz("każda kontrolka nowych sekcji ma podpowiedź", not bez_podpowiedzi, bez_podpowiedzi[:10])
    sprawdz("sekcje mają napisy", len([t for t in teksty if t]) > 60, len([t for t in teksty if t]))
    if jezyk() != "pl":
        po_polsku = sorted({t[:70] for t in teksty if POLSKIE & set(t)})
        sprawdz(f"brak polskich napisów w języku {jezyk()}", not po_polsku, po_polsku[:10])
    if jezyk() == "ru":
        bez_cyrylicy = sorted({t[:70] for t in teksty if len(t) > 25 and not any("а" <= z <= "я" for z in t.lower())})
        sprawdz("dłuższe napisy są po rosyjsku", not bez_cyrylicy, bez_cyrylicy[:10])
    panel.teren.recznie.setChecked(False)
    # Rysunek przekroju w tym języku: poprawny XML i plik do obejrzenia obok zrzutu panelu.
    import xml.etree.ElementTree as ET
    from qfh_studio import projekt_json as pj, rysunki_edytorow
    for nazwa in ("RTK_100", "Teren_100"):
        m = pj.wczytaj((WZORCE / f"{nazwa}.json").read_text(encoding="utf-8"))[1]
        svg = rysunki_edytorow.przekroj_stopki(m, 11.0)
        try:
            ET.fromstring(svg)
            poprawny = True
        except ET.ParseError as blad:
            poprawny = str(blad)
        sprawdz(f"rysunek przekroju {nazwa} to poprawny XML", poprawny is True, poprawny)
        (WYNIK.parent / f"przekroj_{nazwa}_{jezyk()}.svg").write_text(svg, encoding="utf-8")
        if jezyk() != "pl":
            sprawdz(f"rysunek przekroju {nazwa} bez polskich napisów", not POLSKIE & set(svg))
    panel.resize(470, 1000)
    zdarzenia(30)
    panel.widget().grab().save(str(WYNIK.parent / f"panel_qfh_{jezyk()}.png"))


def calosc():
    try:
        from qfh_studio import panel as modul
        panel = modul.pokaz()
        zdarzenia(30)
        panel.teren.pytaj = False       # bez ekranu nikt nie odpowie na pytanie o zastąpienie anteny
        proby = (proba_jezyka, proba_wzorcow, proba_budowy, proba_zmian, proba_suwmiarki, proba_trybow, proba_konstrukcji, proba_edytora, proba_serii, proba_strojonej)
        # PROBY=jezyka,wzorcow zawęża próbę do wymienionych.
        wybrane = [f"proba_{x}" for x in os.environ.get("PROBY", "").split(",") if x]
        for proba in proby:
            if not wybrane or proba.__name__ in wybrane:
                proba(panel)
        napisz("PANEL QFH OK" if not usterki else f"USTERKI: {usterki}")
    except Exception:
        napisz(traceback.format_exc())
    finally:
        DZIENNIK.close()
        os._exit(0)


QtCore.QTimer.singleShot(3000, calosc)
