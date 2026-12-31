import FreeCADGui as Gui


# FreeCAD wykonuje ten plik z osobnym słownikiem nazw lokalnych, więc klasy nie widzą nazw z jego początku.
# Dlatego każda klasa importuje to, czego potrzebuje, we własnym ciele.
# Nazwy klas, poleceń i pakietu zostają po QFH Studio, bo odwołują się do nich zapisane projekty i paski narzędzi.
class PolecenieQFH:
    from qfh_studio.program import NAZWA
    MODUL, IKONA = "studio", "qfh"
    OPIS = "Wybierz zastosowanie, pasmo i antenę. Model, wyniki, rysunki i teoria są w jednym panelu"

    def GetResources(self):
        from qfh_studio import obiekty
        from qfh_studio.jezyk import T
        return {"Pixmap": obiekty.IKONA.replace("qfh.svg", f"{self.IKONA}.svg"), "MenuText": T(self.NAZWA), "ToolTip": T(self.OPIS)}

    def Activated(self):
        from importlib import import_module
        import_module(f"qfh_studio.{self.MODUL}").pokaz()

    def IsActive(self):
        return True


class PolecenieEdytora(PolecenieQFH):
    MODUL, NAZWA = "panel", "Edytor QFH i helis"
    OPIS = "Anteny o polaryzacji kołowej: GNSS, satelity i łącza kierunkowe"


class PolecenieWifi(PolecenieQFH):
    MODUL, IKONA, NAZWA = "panel_wifi", "wifi", "Anteny Wi-Fi 2,4 GHz"
    OPIS = "Monopol, dipol tulejowy i antena kolinearna z podstawą i osłoną"


class PolecenieUchwytow(PolecenieQFH):
    MODUL, IKONA, NAZWA = "panel_uchwytow", "uchwyt", "Uchwyty SMA i kanały na przewód"
    OPIS = "Tworzy oddzielne mocowania złączy i prowadzenie przewodu"


class PolecenieStacji(PolecenieQFH):
    MODUL, IKONA, NAZWA = "panel_stacji", "stacja", "Połącz antenę z obudową"
    OPIS = "Wykonuje gniazdo w ścianie obudowy i składa stację"


class PolecenieRury(PolecenieQFH):
    MODUL, IKONA, NAZWA = "panel_rury", "rura", "Stacja BS w obudowie rurowej"
    OPIS = "Rura z odbiornikiem i ESP32, antena GNSS na górze i Wi-Fi pod spodem"


class SrodowiskoQFH(Gui.Workbench):
    from qfh_studio.jezyk import nazwa_z_dopiskiem
    from qfh_studio.program import NAZWA
    MenuText = nazwa_z_dopiskiem(NAZWA)
    ToolTip = "Kompletne anteny do druku 3D: od wzoru do rysunku złożeniowego"

    def __init__(self):
        # FreeCAD wykonuje ten plik bez __file__, więc ścieżkę bierzemy z pakietu.
        from qfh_studio import obiekty
        from qfh_studio.jezyk import T
        self.__class__.Icon = obiekty.IKONA
        self.__class__.ToolTip = T(self.ToolTip)

    def Initialize(self):
        from qfh_studio.jezyk import T, dodaj_menu_jezyka
        polecenia = ["QFH_Studio", "QFH_WiFi", "QFH_Uchwyty", "QFH_Stacja", "QFH_Rura"]
        self.appendToolbar(self.NAZWA, polecenia[:1])
        self.appendToolbar(T("Montaż anten"), polecenia[2:])
        self.appendMenu(self.MenuText, polecenia)
        dodaj_menu_jezyka(self, self.MenuText)

    def Activated(self):
        from qfh_studio import studio as panel
        panel.pokaz()

    def Deactivated(self):
        from qfh_studio.panel_bazowy import schowaj_panele
        schowaj_panele()

    def GetClassName(self):
        return "Gui::PythonWorkbench"


Gui.addCommand("QFH_Studio", PolecenieQFH())
Gui.addCommand("QFH_Edytor", PolecenieEdytora())
Gui.addCommand("QFH_WiFi", PolecenieWifi())
Gui.addCommand("QFH_Uchwyty", PolecenieUchwytow())
Gui.addCommand("QFH_Stacja", PolecenieStacji())
Gui.addCommand("QFH_Rura", PolecenieRury())
Gui.addWorkbench(SrodowiskoQFH())
