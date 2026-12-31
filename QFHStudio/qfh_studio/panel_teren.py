"""Edycja geometrii bez automatycznego przestrajania."""
from pathlib import Path
from dataclasses import replace
from .widzety import QtWidgets as Q, Lista
from . import projekt_json as plik, mechanika as m, obiekty


class Wymiary(Q.QGroupBox):
    def __init__(self,panel):
        super().__init__("Projekt JSON i wymiary QFH")
        self.panel=panel
        u=Q.QFormLayout(self)
        self.wzor=Lista([(k,f"RTK {k}% · gwint") for k in (95,100,105)] + [(-k,f"RTK {k}% · nakrętka") for k in (95,100,105)] + [
            ("L1","QFH L1 · do strojenia"),("L5","QFH L5 · do strojenia"),
            ("Helisa","Helisa 2,4 GHz · do strojenia"),("Pogodowa","QFH 137 MHz · do strojenia")])
        self.wzor.ustaw(100)
        def przycisk(nazwa,akcja):
            b=Q.QPushButton(nazwa)
            b.clicked.connect(lambda: self.proba(akcja))
            return b
        u.addRow(self.wzor,przycisk("Użyj wzorca",self.wczytaj_wzor))
        u.addRow(przycisk("Wczytaj projekt JSON…",self.otworz),przycisk("Zapisz projekt JSON…",self.zapisz))
        u.addRow(przycisk("Edytuj / wklej JSON…",self.edytuj),przycisk("Zapisz serię 95–105%…",self.seria))
        self.recznie=Q.QCheckBox("Z suwmiarki · bez dostrajania")
        self.zewn=Q.QCheckBox("Wysokości po zewnętrznej stronie drutu")
        u.addRow(self.recznie)
        self.pomiary=Q.QWidget()
        pola=Q.QFormLayout(self.pomiary)
        pola.setContentsMargins(0,0,0,0)
        pola.addRow(self.zewn)
        self.liczby=[]
        for nazwa,x in zip(("Ø z drutem","Duża ramka","Mała ramka"),(50,72,52)):
            pole=Q.QDoubleSpinBox()
            pole.setDecimals(4)
            pole.setRange(0.1,5000)
            pole.setSuffix(" mm")
            pole.setValue(x)
            pola.addRow(nazwa,pole)
            self.liczby.append(pole)
        u.addRow(self.pomiary)
        self.recznie.toggled.connect(self.pomiary.setVisible)
        self.pomiary.hide()
        self.obrotowa=Q.QCheckBox("Nakrętka od spodu · przewód bez skręcania")
        self.szczelna=Q.QCheckBox("Komora SMA z uszczelką TPU")
        self.obrotowa.toggled.connect(lambda tak:self.szczelna.setChecked(True) if tak else None)
        u.addRow(self.obrotowa)
        u.addRow(self.szczelna)
        self.gwint=Lista([(0,"Wsuwana (9.1)")]+[(d,f"M{d} × {s:g}") for d,s in m.detale.ROZMIARY.items()])
        self.luz=Q.QDoubleSpinBox()
        self.luz.setRange(0.05,0.45)
        self.luz.setSingleStep(0.05)
        self.luz.setValue(0.15)
        self.luz.setSuffix(" mm")
        u.addRow(self.gwint,przycisk("Dobierz gwint",self.dobierz))
        self.gwint.setToolTip("Gwint stopki szkieletu. Dolne przyłącze pozostaje niezależne.")
        u.addRow("Luz promieniowy",self.luz)
        self.profil=Lista([(0,"Zwykła"),(1,"Wzmocniona"),(2,"Pancerna")])
        u.addRow("Konstrukcja",self.profil)
        self.profil.activated.connect(panel.mechanika.wzmocnij)
        panel.mechanika.wzmocniono.connect(self.wzmocnij)
        self.klosz=Q.QCheckBox("Molet osłony")
        self.baza=Q.QCheckBox("Molet podstawy")
        self.rodzaj_klosza=Lista([(0,"Prosty"),(1,"Diamentowy")])
        self.rodzaj_bazy=Lista([(0,"Prosty"),(1,"Diamentowy")])
        u.addRow(self.klosz,self.rodzaj_klosza)
        u.addRow(self.baza,self.rodzaj_bazy)
        self.podzialka=Q.QDoubleSpinBox()
        self.wypuklosc=Q.QDoubleSpinBox()
        for pole,nazwa,dol,gora,x in [(self.podzialka,"Podziałka rombów",3,12,6),(self.wypuklosc,"Wypukłość",0.3,1.2,0.65)]:
            pole.setRange(dol,gora)
            pole.setValue(x)
            pole.setSingleStep(0.1)
            pole.setSuffix(" mm")
            u.addRow(nazwa,pole)
        self.zewn.toggled.connect(self.zmien_pomiar)
        self.recznie.toggled.connect(self.tryb)

    def tryb(self,tak):
        if tak:
            self.panel.auto_skret.setChecked(False)
            self.panel.auto_smuklosc.setChecked(False)
            self.panel.kalkulator.setChecked(True)
        self.panel.pokaz_zalezne()

    def zmien_pomiar(self,tak):
        if self.recznie.isChecked():
            for pole in self.liczby[1:]:
                pole.setValue(pole.value()+(1 if tak else -1)*self.panel.drut.wartosc())

    def dobierz(self):
        p=self.panel.odczytaj()
        a=self.panel.odczytaj_mechanike()
        r=m.obrys_anteny(p).przylacze
        for d in sorted(m.detale.ROZMIARY,key=lambda d: (0 if d==20 and 9<=r<=12 else 1,abs(d-2*r))):
            try:
                obiekty.przygotuj(p,replace(a,stopka_m=d))
            except ValueError:
                continue
            self.gwint.ustaw(d)
            return
        raise ValueError("Brak pasującego gwintu. Sprawdź średnicę rury, typ szkieletu i osłonę.")

    def tekst(self):
        p=self.panel.odczytaj()
        a=self.panel.odczytaj_mechanike()
        obiekty.przygotuj(p,a)
        return plik.zapisz(p,a,self.panel.odczytaj_swobode())

    def edytuj(self):
        dialog=Q.QDialog(self)
        dialog.setWindowTitle("Definicja całego projektu JSON")
        dialog.resize(640,610)
        u=Q.QVBoxLayout(dialog)
        pole=Q.QPlainTextEdit(dialog)
        try:
            pole.setPlainText(self.tekst())
        except ValueError:
            pass
        u.addWidget(pole)
        zastosuj=Q.QPushButton("Sprawdź i wczytaj jako nowy projekt")
        u.addWidget(zastosuj)
        def przyjmij():
            self.zastosuj(plik.wczytaj(pole.toPlainText()),"JSON")
            dialog.accept()
        zastosuj.clicked.connect(lambda:self.proba(przyjmij))
        dialog.exec_()

    def seria(self):
        p,a,s=plik.wczytaj(self.tekst())
        if not a.suwmiarka:
            raise ValueError("Najpierw włącz wymiary z suwmiarki.")
        folder=Q.QFileDialog.getExistingDirectory(self,"Katalog na trzy definicje")
        if not folder:
            return
        d,h,l=plik.pomiar(p)
        zestaw={}
        for k in (95,100,105):
            q=replace(p,pasma=(replace(p.pasma[0],skala=1.),))
            q=plik.odwroc(q,[p.drut+(d-p.drut)*k/100,h*k/100,l*k/100])
            obiekty.przygotuj(q,a)
            cel=Path(folder)/f"QFH_{k}.json"
            if cel.exists():
                raise ValueError(f"Plik {cel.name} istnieje. Wybierz inny katalog.")
            zestaw[cel]=plik.zapisz(q,a,s)
        for cel,tekst in zestaw.items():
            cel.write_text(tekst,encoding="utf-8")
        self.panel._komunikat(f"Zapisano 3 projekty w {folder}","ok")

    def wzmocnij(self,i):
        self.profil.ustaw(i)
        self.klosz.setChecked(i>0)
        self.baza.setChecked(i>0)
        if i:
            self.panel.mechanika.wyposazenie["uszczelka"].setChecked(True)

    def proba(self,akcja):
        try:
            akcja()
        except Exception as blad:
            Q.QMessageBox.warning(self,"Projekt anteny",str(blad))

    def ustaw(self,p,a):
        self.recznie.setChecked(a.suwmiarka)
        self.zewn.setChecked(a.po_zewnatrz)
        if a.suwmiarka:
            for pole,x in zip(self.liczby,plik.pomiar(p,a.po_zewnatrz)):
                pole.setValue(x)
        self.obrotowa.setChecked(a.obrotowa)
        self.szczelna.setChecked(a.uszczelniona_komora)
        self.rodzaj_klosza.ustaw(int(a.romby_klosza))
        self.rodzaj_bazy.ustaw(int(a.romby_bazy))
        self.podzialka.setValue(a.podzialka)
        self.wypuklosc.setValue(a.wypuklosc)
        self.gwint.ustaw(a.stopka_m)
        self.luz.setValue(a.luz_stopki)
        self.profil.ustaw(a.teren)
        self.klosz.setChecked(a.molet_klosza)
        self.baza.setChecked(a.molet_podstawy)

    def mechanika(self,a):
        return replace(a,stopka_m=self.gwint.wartosc(),luz_stopki=self.luz.value(),
                       obrotowa=self.obrotowa.isChecked(),uszczelniona_komora=self.szczelna.isChecked(),
                       romby_klosza=bool(self.rodzaj_klosza.wartosc()),romby_bazy=bool(self.rodzaj_bazy.wartosc()),
                       podzialka=self.podzialka.value(),wypuklosc=self.wypuklosc.value(),
                       teren=self.profil.wartosc(),molet_klosza=self.klosz.isChecked(),
                       molet_podstawy=self.baza.isChecked(),suwmiarka=self.recznie.isChecked(),
                       po_zewnatrz=self.zewn.isChecked())

    def odczytaj(self,p):
        if not self.recznie.isChecked():
            return p
        return plik.odwroc(p,[x.value() for x in self.liczby],self.zewn.isChecked())

    def wczytaj_wzor(self):
        k=self.wzor.wartosc()
        if isinstance(k,str):
            self.wczytaj(Path(__file__).parent/"wzorce"/f"{k}.json")
            return
        typ="Teren" if k<0 else "RTK"
        self.wczytaj(Path(__file__).parent/"wzorce"/f"{typ}_{abs(k)}.json")

    def wczytaj(self,sciezka):
        dane=plik.wczytaj(sciezka.read_text(encoding="utf-8-sig"))
        self.zastosuj(dane,sciezka.name)

    def zastosuj(self,dane,nazwa):
        obiekty.przygotuj(*dane[:2])
        self.panel._nowy()
        self.panel.ustaw(*dane)
        self.panel.kalkulator.setChecked(dane[1].suwmiarka)
        self.panel._komunikat("Wczytano "+nazwa+". Wybierz „Zbuduj antenę”.","ok")

    def otworz(self):
        nazwa=Q.QFileDialog.getOpenFileName(self,"Projekt anteny","","JSON (*.json)")[0]
        if nazwa:
            self.wczytaj(Path(nazwa))

    def zapisz(self):
        p=self.panel.odczytaj()
        a=self.panel.odczytaj_mechanike()
        obiekty.przygotuj(p,a)
        tekst=self.tekst()
        nazwa=Q.QFileDialog.getSaveFileName(self,"Projekt anteny","Antena.json","JSON (*.json)")[0]
        if nazwa:
            Path(nazwa).write_text(tekst,encoding="utf-8")
