"""Panel w prawdziwym oknie FreeCAD-a. Uruchom `freecad testy/sprawdz_okno.py` (bez ekranu: pod xvfb-run); wynik trafia do pliku OKNO.txt w folderze tymczasowym."""
import os
import sys
import tempfile
import time
import traceback
from pathlib import Path

DOM = Path(__file__).resolve().parents[1] if "__file__" in globals() else Path(os.environ["DODATEK"])
sys.path.insert(0, str(DOM))
WYNIK = Path(tempfile.gettempdir()) / "OKNO.txt"
DZIENNIK = open(WYNIK, "w", encoding="utf-8", buffering=1)

import FreeCAD as App
import FreeCADGui as Gui

try:
    from PySide6 import QtCore, QtWidgets
except ImportError:
    from PySide2 import QtCore, QtWidgets


def napisz(*tekst):
    print(*tekst, file=DZIENNIK)


def zdarzenia(ile=10):
    for _ in range(ile):
        QtWidgets.QApplication.processEvents()
        time.sleep(0.01)


def zbuduj(panel, limit=240):
    panel.rozpocznij()
    poczatek = time.time()
    while panel.obliczenia_trwaja and time.time() - poczatek < limit:
        zdarzenia(1)
    zdarzenia()
    assert panel._projekt_istnieje(), panel.stan.text()
    return time.time() - poczatek


def bez_podpowiedzi(panel):
    """Kontrolki, które coś robią, a nie mają dymka ani u siebie, ani u rodzica w obrębie panelu."""
    from qfh_studio.widzety import Lista, PoleLiczby
    zle = []
    for w in panel.findChildren(QtWidgets.QWidget):
        if not isinstance(w, (QtWidgets.QAbstractButton, Lista, PoleLiczby)) or w.objectName().startswith("qt_") or type(w).__name__ == "QToolButton":
            continue
        rodzic = w
        while rodzic is not None and rodzic is not panel and not rodzic.toolTip():
            rodzic = rodzic.parentWidget()
        if rodzic is None or rodzic is panel:
            zle.append(getattr(w, "text", lambda: "")() or type(w).__name__)
    return zle


def wybierz(s, kategoria, typ, pasmo=None):
    s.kategoria.ustaw(kategoria)
    s.zmien_kategorie()
    if pasmo:
        s.pasmo.ustaw(pasmo)
        s.zmien_pasmo()
    assert s.typ.findData(typ) >= 0, (kategoria, typ)
    s.typ.ustaw(typ)
    s.zmien_antene()


def proba_katalogu(s):
    """Każde pasmo ma co wybrać, a każda konstrukcja formularz z gniazdem."""
    from qfh_studio import katalog
    ile = 0
    for kategoria, pasma in katalog.PASMA.items():
        s.kategoria.ustaw(kategoria)
        s.zmien_kategorie()
        for nazwa in pasma:
            s.pasmo.ustaw(nazwa)
            s.zmien_pasmo()
            assert s.typ.count(), (kategoria, nazwa)
            for i in range(s.typ.count()):
                s.typ.setCurrentIndex(i)
                s.zmien_antene()
                ile += 1
                if s.rodzina:
                    assert "gniazdo" in s.formularz.wiersze and s.tresc_teorii()
                    assert not s.podglad_zlacza.pixmap().isNull()
    napisz("KATALOG W OKNIE OK", ile)


def proba_podpowiedzi(s):
    from qfh_studio import panel, panel_rury, panel_stacji, panel_uchwytow, panel_wifi
    s.zaawansowane.setChecked(True)
    wybierz(s, "Krótkofalarstwo", "k:yagi")
    for p in (s, panel.pokaz(), panel_wifi.pokaz(), panel_uchwytow.pokaz(), panel_rury.pokaz(), panel_stacji.pokaz()):
        zdarzenia()
        assert not bez_podpowiedzi(p), (type(p).__name__, bez_podpowiedzi(p))
    s.zaawansowane.setChecked(False)
    napisz("PODPOWIEDZI OK")


def proba_zlacza(s):
    """Zmiana złącza nie liczy anteny od nowa, a przycisk pokazuje złącze i wraca do zwykłego widoku."""
    from qfh_studio import projekt_modulu as pm
    wybierz(s, "Krótkofalarstwo", "k:yagi")
    napisz("  Yagi:", round(zbuduj(s), 1), "s")
    s.formularz.ustaw({"gniazdo": "bnc", "miejsce": "koniec", "nosnik": "szpilka"})
    czas = zbuduj(s)
    assert "BNC" in pm.zlacza(s.projekt)[0].Label and czas < 15, czas
    s.pokaz_zlacze.click()
    zdarzenia()
    assert all(o.ViewObject.Transparency > 50 for o in pm.drukowane(s.projekt))
    s.pokaz_zlacze.click()
    assert not any(o.ViewObject.Transparency for o in pm.drukowane(s.projekt))
    s.pokaz_druty.setChecked(False)
    assert not any(o.Visibility for o in s.projekt.Wytworzone if pm.rodzaj(o) != "druk")
    s.pokaz_druty.setChecked(True)
    napisz("ZŁĄCZE OK")


def proba_nosnika(s):
    """Metal nie może trafić pod środek ósemek, a projekt z 2.0 po przebudowaniu dostaje nośnik policzony z anteną."""
    stary = App.openDocument(str(DOM / "testy" / "dane" / "projekty_2_0.FCStd"))
    for g in [o for o in stary.Objects if hasattr(o, "ProjektAnteny")]:
        s.otworz(g)
        zdarzenia()
        assert "Nie udało" not in s.stan.text(), s.stan.text()
        osemki = s.rodzina.KLUCZ == "biquad_yagi"
        assert s.formularz.wiersze["material_n"].isHidden() == osemki
        assert ("laminatu" if osemki else "starsza wersja") in s.tresc_teorii()
        zbuduj(s)
        assert (s.wynik[-1].bez_nosnika is None) == osemki
        napisz("  ", g.Label, "->", s.stan.text()[:80])
        if osemki:
            s.formularz.ustaw({"nosnik": "szpilka"})
            s.formularz.pokaz_zalezne()
            assert not s.formularz.wiersze["material_n"].isHidden() and "ile_szpilek" not in s.formularz.wiersze
            zbuduj(s)
            assert s.wynik[-1].bez_nosnika and "środkiem ósemki" in s.tresc_teorii()
    s._nowy()
    App.closeDocument(stary.Name)
    napisz("NOŚNIK OK")


def proba_dokumentacji(s):
    from qfh_studio import dokumentacja
    for i in range(4):
        s.karty.setCurrentIndex(i)
        zdarzenia()
    with tempfile.TemporaryDirectory() as folder:
        pliki = dokumentacja.zapisz(s.projekt, s._podaj_zlozenie(), s.wynik, s.rysunki.svg, folder)
        napisz("  ", [Path(x).name for x in pliki])
        assert sum(x.endswith(".pdf") for x in pliki) == 3 and sum(x.endswith(".svg") for x in pliki) >= 4
    s.teoria.click()
    zdarzenia()
    assert "NBS" in s.okno_teorii.tresc.toPlainText() and "Po symulacji" in s.okno_teorii.tresc.toPlainText()
    s.okno_teorii.hide()
    napisz("DOKUMENTACJA OK")


def proba_plikow(s):
    """Dwuklik na grupie po zapisaniu i otwarciu, a potem projekty z wersji 1.3."""
    from qfh_studio import obiekty, panel, panel_wifi
    folder = tempfile.mkdtemp()
    s.projekt.Document.saveAs(os.path.join(folder, "yagi.FCStd"))
    nazwa, doc = s.projekt.Name, s.projekt.Document.Name
    s._nowy()
    App.closeDocument(doc)
    grupa = App.openDocument(os.path.join(folder, "yagi.FCStd")).getObject(nazwa)
    zdarzenia()
    assert grupa.ViewObject.Proxy.doubleClicked(grupa.ViewObject)
    assert s.projekt is grupa and s.formularz.wartosci()["gniazdo"] == "bnc", s.stan.text()
    assert s.rysunki.svg("zlacze").startswith("<svg")
    App.closeDocument(grupa.Document.Name)
    stary = App.openDocument(str(DOM / "testy" / "dane" / "projekty_1_3.FCStd"))
    for g in [o for o in stary.Objects if hasattr(o, "ProjektAnteny")]:
        s.otworz(g)
        napisz("  ", g.Label, "->", s.typ.currentText(), "|", s.stan.text()[:70])
        assert "Nie udało" not in s.stan.text(), s.stan.text()
    for o in [o for o in stary.Objects if o.Name.startswith("Antena")]:
        # Plik próbny powstał bez okna, więc zamiast dwukliku wołamy od razu to, co on otwiera.
        p = (panel_wifi if obiekty.jest_wifi(o) else panel).pokaz(o)
        zdarzenia()
        assert p.projekt is o and p.tresc_teorii() and p.rysunki.svg("zlozenie").startswith("<svg"), o.Label
        napisz("  ", o.Label, "->", p.topologia.currentText())
    App.closeDocument(stary.Name)
    napisz("PLIKI OK")


def proba_radia(s):
    """Zgłoszenie do 7.4: w FM była tylko LPDA, a delta na 49 m nie pokazywała żadnej części."""
    from qfh_studio import projekt_modulu as pm
    wybierz(s, "Radiofonia FM", "k:petlowy")
    lista = [s.typ.itemData(i) for i in range(s.typ.count())]
    assert lista[0] == "k:dipol" and {"k:petla", "k:qq", "k:gp", "k:piec_osmych", "k:jpole", "k:qfh_ramiona"} <= set(lista), lista
    zbuduj(s)
    assert "Tylko do odbioru" in s.stan.text(), s.stan.text()
    s._nowy()
    wybierz(s, "Radiofonia AM", "k:delta")
    zbuduj(s)
    starsze = [o for o in s.projekt.Document.Objects if hasattr(o, "ProjektAnteny") and o != s.projekt]
    assert starsze and not any(c.Visibility for g in starsze for c in g.Wytworzone)
    nazwy = {o.Nazwa for o in pm.drukowane(s.projekt)}
    assert {"Puszka zasilania z uszami", "Izolator naroża 1"} <= nazwy and pm.zlacza(s.projekt), nazwy
    assert any(getattr(o, "OsDrutu", ()) for o in s.projekt.Wytworzone)
    widok = Gui.activeDocument().activeView()
    zdjecie = os.environ.get("ZDJECIA")
    s.karty.setCurrentIndex(0)
    if zdjecie:
        zdarzenia(60)
        Gui.getMainWindow().grab().save(f"{zdjecie}/calosc.png")
    calosc = widok.getCameraNode().height.getValue()
    s.czesc.setCurrentIndex(1)
    s.pokaz_czesc()
    zdarzenia()
    assert widok.getCameraNode().height.getValue() < calosc / 20
    if zdjecie:
        s.karty.setCurrentIndex(2)
        s.rysunki.lista.setCurrentIndex(1)
        s.rysunki.odswiez()
        zdarzenia(60)
        Gui.getMainWindow().grab().save(f"{zdjecie}/czesc.png")
    s.czesc.setCurrentIndex(0)
    s.pokaz_czesc()
    s._nowy()
    assert s.czesc.isHidden()
    napisz("RADIO OK")


def proba_wytrzymalosci(s):
    """Stopień, styl i kształt izolatora zmieniają części, a przyciski w pozostałych edytorach ustawiają suwaki."""
    from qfh_studio import panel, panel_rury, panel_uchwytow, panel_wifi, studio
    from qfh_studio import projekt_modulu as pm

    def objetosc(poczatek):
        return next(o.Shape.Volume for o in pm.drukowane(s.projekt) if o.Nazwa.startswith(poczatek))

    wybierz(s, "Radiofonia AM", "k:delta")
    pola = s.formularz.wiersze
    assert pola["moc"].wartosc() == "mocna" and not pola["izolator"].isHidden() and not pola["styl"].isHidden()
    assert pola["pokrycie_w"].wartosc() == "tpu", "nowa antena na linkach ma mieć od razu szczelną puszkę"
    zbuduj(s)
    uszczelki = sorted(o.Nazwa for o in pm.drukowane(s.projekt) if o.Nazwa.startswith("Uszczelka"))
    assert uszczelki == ["Uszczelka gniazda TPU", "Uszczelka pokrywy TPU", "Uszczelka zacisku TPU", "Uszczelka zacisku TPU"], uszczelki
    with tempfile.TemporaryDirectory() as katalog:
        pliki = pm.eksportuj_3mf(s.projekt, katalog)
        assert len(pliki) == 2 and "uszczelki_TPU" in pliki[1], pliki
        assert pm.eksportuj_stl(s.projekt, katalog)
    puszka, jajko = objetosc("Puszka"), objetosc("Izolator")
    # Jajka z naroży stoją w antenie ukosem, a w pliku do druku mają stać na płaskim końcu.
    for o in pm.drukowane(s.projekt):
        if o.Nazwa.startswith("Izolator"):
            na_stole = pm.do_druku(o.Shape)
            stopa = sum(f.Area for f in na_stole.Faces if f.BoundBox.ZMax < 0.02)
            assert stopa > 200 and abs(na_stole.BoundBox.ZMin) < 0.05, (o.Nazwa, stopa, na_stole.BoundBox.ZMin)
    for klucz, wartosc in (("moc", "pancerna"), ("styl", "zebra"), ("izolator", "zebrowany")):
        pola[klucz].kontrolka.ustaw(wartosc)
    zbuduj(s)
    assert objetosc("Puszka") > puszka and objetosc("Izolator") > jajko, s.stan.text()
    assert " N" in s.stan.text() or any("Siły" in u for u in s.projekt.Uwagi), s.stan.text()
    zdjecie = os.environ.get("ZDJECIA")
    if zdjecie:
        s.karty.setCurrentIndex(0)
        s.czesc.setCurrentIndex(1)
        s.pokaz_czesc()
        zdarzenia(80)
        Gui.getMainWindow().grab().save(f"{zdjecie}/wytrzymalosc.png")
    pola["pokrycie_w"].kontrolka.ustaw("wkrety")
    zbuduj(s)
    assert not any(o.Nazwa.startswith("Uszczelka") for o in pm.drukowane(s.projekt)), "puszka bez uszczelki"
    pola["moc"].kontrolka.ustaw("zwykla")
    assert pola["styl"].isHidden()
    s._nowy()
    for modul, suwak, grubosci in ((panel, lambda p: p.scianka, (2.0, 3.0)), (panel_wifi, lambda p: p.mechanika.pola_mocowania["grubosc"], (5.0, 10.0)),
                                   (panel_uchwytow, lambda p: p.pola["scianka"], (3.0, 6.0)), (panel_rury, lambda p: p.pola["scianka"], (3.2, 6.0))):
        p = modul.pokaz()
        from qfh_studio.widzety import Wzmocnienie
        przyciski = p.findChildren(Wzmocnienie)[0].findChildren(QtWidgets.QPushButton)
        for guzik, ile in ((przyciski[2], grubosci[1]), (przyciski[0], grubosci[0])):
            guzik.click()
            assert abs(suwak(p).wartosc() - ile) < 1e-6, (modul.__name__, suwak(p).wartosc())
        if zdjecie:
            zdarzenia(40)
            Gui.getMainWindow().grab().save(f"{zdjecie}/{modul.__name__.split('.')[-1]}.png")
    studio.pokaz()
    napisz("WYTRZYMALOSC OK")


def proba_dokowania(s):
    from qfh_studio.panel_bazowy import schowaj_panele
    okno = Gui.getMainWindow()
    assert okno.dockWidgetArea(s) == QtCore.Qt.RightDockWidgetArea
    schowaj_panele()
    assert s.isHidden()
    from qfh_studio import panel, panel_rury, panel_stacji, panel_uchwytow, panel_wifi, studio
    assert studio.pokaz() is s and not s.isHidden()
    for modul in (panel, panel_wifi, panel_uchwytow, panel_stacji, panel_rury, studio):
        modul.pokaz()
        zdarzenia()
        # Nazwy sześciu kart nie mogą poszerzać kolumny kosztem widoku 3D.
        assert s.width() < 520, (modul.__name__, s.width())
    napisz("DOKOWANIE OK")


def calosc():
    try:
        Gui.getMainWindow().resize(1660, 1030)
        from qfh_studio import panel_bazowy, studio
        # Okienka powitalne zatrzymałyby próbę bez człowieka przed ekranem.
        App.ParamGet(panel_bazowy.PREFERENCJE).SetBool("Podpowiedzi", False)
        s = studio.pokaz()
        proby = (proba_katalogu, proba_radia, proba_wytrzymalosci, proba_podpowiedzi, proba_zlacza, proba_dokumentacji, proba_plikow, proba_dokowania, proba_nosnika)
        # PROBY=wytrzymalosci,zlacza zawęża próbę do wymienionych.
        wybrane = [f"proba_{x}" for x in os.environ.get("PROBY", "").split(",") if x]
        for proba in proby:
            if not wybrane or proba.__name__ in wybrane:
                proba(s)
        napisz("OKNO OK")
    except Exception:
        napisz(traceback.format_exc())
    finally:
        DZIENNIK.close()
        os._exit(0)


QtCore.QTimer.singleShot(3000, calosc)
