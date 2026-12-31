"""Opisy pasm i pomiar ostatniego modelu. Żadnych dodatkowych obiektów w FCStd."""
from qfh_studio.jezyk import T, znak
import FreeCAD as App
from . import gabaryty as gab, wyglad
from .program import NAZWA
from .widzety import QtCore, QtWidgets as W, guzik, etykieta, PoleLiczby


def liczba(f):
    return f'{f:.4f}'.rstrip('0').rstrip('.').replace(".", znak())


def opis_zakresu(dol, gora):
    return (liczba(dol) if dol == gora else liczba(dol)+'–'+liczba(gora))+' MHz'


def zakresy(panel):
    if hasattr(panel, 'pasma'):
        ile = 2 if panel.tryb.wartosc() == 1 and panel.topologia.wartosc() == 'klasyczna' else 1
        wynik = []
        for b in panel.pasma[:ile]:
            dol, gora = b.dol.wartosc(), b.gora.wartosc()
            if b.przerwa.isChecked():
                wynik.extend([(dol,b.przerwa_od.wartosc()),(b.przerwa_do.wartosc(),gora)])
            else:
                wynik.append((dol,gora))
        return wynik
    return [(panel.dol.wartosc(),panel.gora.wartosc())]


def powiaz(panel, kategoria='', pasmo=''):
    panel.dane_pasma = (kategoria, pasmo, zakresy(panel))
    odswiez(panel)


def odswiez(panel):
    biezace = zakresy(panel)
    kat, nazwa, poczatkowe = getattr(panel,'dane_pasma',('','',[]))
    if biezace != poczatkowe:
        kat, nazwa = '', 'Własny zakres'
    naglowek = ' • '.join(x for x in (T('Pasmo'),T(kat),T(nazwa) or T('Własny zakres')) if x)
    if hasattr(panel, 'pasma'):
        for pasmo in panel.pasma:
            pasmo.lista.setItemText(0, (T(kat)+' • '+T(nazwa)) if kat and nazwa else T('Własny zakres'))
    else:
        panel.pasmo.setItemText(panel.pasmo.count()-1, (T(kat)+' • '+T(nazwa)) if kat and nazwa else T('Własny zakres'))
    sekcja = panel.sekcja_pasma
    sekcja.naglowek.setToolTip(naglowek)
    sekcja.tytul = naglowek.replace(T('Nawigacja satelitarna GNSS'),'GNSS').replace(T(' (dwie QFH)'),'')
    sekcja._pokaz(sekcja.naglowek.isChecked())
    panel.opis_czestotliwosci.setText('  /  '.join(opis_zakresu(*z) for z in biezace))
    return kat, nazwa


def podlacz(panel):
    if hasattr(panel,'pasma'):
        for pasmo in panel.pasma:
            for pole in (pasmo.dol,pasmo.gora,pasmo.srodek,pasmo.szerokosc,pasmo.przerwa_od,pasmo.przerwa_do):
                pole.zmieniono.connect(lambda *_: odswiez(panel))
            pasmo.przerwa.toggled.connect(lambda *_: odswiez(panel))
            pasmo.lista.activated.connect(lambda *_: odswiez(panel))
        panel.tryb.zmieniono.connect(lambda *_: odswiez(panel))
        panel.topologia.activated.connect(lambda *_: odswiez(panel))
    else:
        for pole in (panel.dol,panel.gora):
            pole.zmieniono.connect(lambda *_: odswiez(panel))
        panel.pasmo.activated.connect(lambda *_: odswiez(panel))
    odswiez(panel)


def zapisz(panel):
    kat, nazwa = odswiez(panel)
    projekt = panel.projekt
    for klucz, wartosc in [('ZastosowanieAS',kat),('PasmoAS',nazwa)]:
        if klucz not in projekt.PropertiesList:
            projekt.addProperty('App::PropertyString',klucz,T('Antena'))
            projekt.setEditorMode(klucz,1)
        setattr(projekt,klucz,wartosc)


def przywroc(panel):
    p = panel.projekt
    kat = getattr(p,'ZastosowanieAS','')
    powiaz(panel,kat,getattr(p,'PasmoAS',''))
    if hasattr(panel,'zestawy_gnss'):
        panel.zestawy_gnss.setVisible(not kat or 'GNSS' in kat)
    panel.karta_wymiarow.zmierz()


def preferencje():
    return App.ParamGet('User parameter:BaseApp/Preferences/Mod/QFHStudio/Drukarka')


def pole_druku():
    return tuple(preferencje().GetInt(k,220) for k in 'XYZ')


class Karta(W.QWidget):
    def __init__(self,panel):
        super().__init__(panel)
        self.panel = panel
        self.dane = self.nakladka = None
        self.pole = pole_druku()
        u = W.QHBoxLayout(self)
        u.setContentsMargins(0,0,0,0)
        self.tekst = etykieta('','opis')
        self.tekst.setTextFormat(QtCore.Qt.PlainText)
        u.addWidget(self.tekst,1)
        u.addWidget(guzik(T('Wymiary…'),self.szczegoly))
        wyglad.zmiana().zmieniono.connect(self._po_zmianie_wygladu)
        self.hide()

    def _po_zmianie_wygladu(self):
        if self.dane:
            self.odswiez()

    def wyczysc(self):
        self.dane = None
        self.usun_nakladke()
        self.hide()

    def zmierz(self,pole=None):
        self.wyczysc()
        if not self.panel._projekt_istnieje():
            return
        try:
            self.pole = pole or pole_druku()
            self.dane = gab.pomiar(self.panel.projekt)
            self.srednica = gab.srednica_qfh(self.panel.projekt)
            self.odswiez()
        except Exception as blad:
            App.Console.PrintWarning(''+NAZWA+T(', pomiar gabarytów: ')+str(blad)+'\n')
            self.tekst.setText(T('Nie udało się zmierzyć modelu.'))
            self.show()

    def odswiez(self):
        calosc, czesci = self.dane
        wyniki = [gab.ocena(w,self.pole) for _,w in czesci]
        poza = sum(x == gab.POZA_POLEM for x in wyniki)
        if not czesci:
            stan = T('Brak wydruków')
        elif poza:
            stan = T("Poza polem w tym ułożeniu • {0} z {1}").format(poza, len(czesci))
        elif any(x!='OK' for x in wyniki):
            stan = T('Potrzebny obrót na stole o 90°')
        else:
            stan = T('Każda część mieści się osobno')
        self.wiersze = [T('Model XYZ   ')+gab.rozmiar(calosc),stan]
        if self.srednica:
            self.wiersze.append(T("QFH z drutem   Ø ≈ {0:.1f} mm").format(self.srednica).replace(".", znak()))
        self.tekst.setText('\n'.join(self.wiersze))
        # Bez ostrzeżenia zostaje kolor zwykłego opisu, czytelny w każdym motywie.
        self.tekst.setStyleSheet(f"color: {wyglad.barwy()['uwaga']};" if poza else '')
        self.tekst.setToolTip(T('Ostatni zbudowany model. Pole drukarki ')+gab.rozmiar(self.pole))
        self.show()
        self.pokaz_nakladke()

    def usun_nakladke(self):
        if self.nakladka is not None:
            try:
                self.nakladka.hide()
                self.nakladka.deleteLater()
            except RuntimeError:
                pass
            self.nakladka = None

    def hideEvent(self,e):
        self.usun_nakladke()
        super().hideEvent(e)

    def showEvent(self,e):
        super().showEvent(e)
        if self.dane:
            self.pokaz_nakladke()

    def pokaz_nakladke(self):
        self.usun_nakladke()
        if not self.isVisible() or not preferencje().GetBool('Widok',True):
            return
        if not self.panel._projekt_istnieje() or self.panel.projekt.Document!=App.ActiveDocument:
            return
        mdi = self.panel.window().findChild(W.QMdiArea)
        if not mdi or not mdi.activeSubWindow():
            return
        widok = mdi.activeSubWindow().widget()
        if not widok or widok.width()<420:
            return
        tekst = '\n'.join(self.wiersze)+T('\nPole   ')+gab.rozmiar(self.pole)
        self.nakladka = W.QLabel(tekst,widok)
        self.nakladka.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents)
        self.nakladka.setStyleSheet('background:rgba(22,28,37,220); color:#f3f6fa; padding:9px; border-radius:5px; font-size:13px;')
        self.nakladka.adjustSize()
        self.nakladka.move(12,12)
        self.nakladka.show()
        self.nakladka.raise_()

    def szczegoly(self):
        if not self.dane:
            self.zmierz()
            if not self.dane:
                return
        okno = W.QDialog(self)
        okno.setWindowTitle(T('Gabaryty modelu i pole drukarki'))
        okno.resize(650,390)
        pion = W.QVBoxLayout(okno)
        pion.addWidget(W.QLabel(T('Model X × Y × Z   ')+gab.rozmiar(self.dane[0])))
        pion.addWidget(W.QLabel(T('Dostępne pole druku po odjęciu marginesów')))
        rzad = W.QHBoxLayout()
        pion.addLayout(rzad)
        pola = []
        for os, wartosc in zip('XYZ',self.pole):
            w = PoleLiczby()
            w.setDecimals(0)
            w.setRange(1,5000)
            w.setValue(wartosc)
            w.setPrefix(os+'  ')
            w.setSuffix(' '+T('mm'))
            rzad.addWidget(w)
            pola.append(w)
        tabela = W.QTableWidget(len(self.dane[1]),3)
        tabela.setHorizontalHeaderLabels([T('Część'),'X × Y × Z [mm]',T('Ocena')])
        tabela.setEditTriggers(W.QAbstractItemView.NoEditTriggers)
        pion.addWidget(tabela)
        def odczytaj():
            return tuple(int(w.value()) for w in pola)
        def przelicz(*_):
            for i,(nazwa,w) in enumerate(self.dane[1]):
                for j,v in enumerate((nazwa,gab.rozmiar(w),gab.ocena(w,odczytaj()))):
                    tabela.setItem(i,j,W.QTableWidgetItem(v))
            tabela.resizeColumnsToContents()
        for w in pola:
            w.valueChanged.connect(przelicz)
        przelicz()
        pion.addWidget(etykieta(T('Każda część osobno. Sprawdzamy bieżące ułożenie wydruku i obrót na stole o 90°. Uwzględnij podpory, obrys i strefy wyłączone w slicerze.'),'opis'))
        widok = W.QCheckBox(T('Pokaż wymiary na widoku 3D'))
        widok.setChecked(preferencje().GetBool('Widok',True))
        pion.addWidget(widok)
        pion.addWidget(guzik(T('Zastosuj'),okno.accept,'glowny'))
        wykonaj = okno.exec if hasattr(okno,'exec') else okno.exec_
        if wykonaj():
            self.pole = odczytaj()
            for os,x in zip('XYZ',self.pole):
                preferencje().SetInt(os,x)
            preferencje().SetBool('Widok',widok.isChecked())
            self.odswiez()
        okno.deleteLater()
