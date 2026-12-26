import FreeCADGui as Gui


# Nazwy klas, poleceń i pakietu zostają po QFH Studio, bo odwołują się do nich zapisane projekty i paski narzędzi.
class PolecenieQFH:
    MODUL, IKONA, NAZWA = "panel", "qfh", "Antenna Studio"
    OPIS = "Projektuje anteny QFH, helisy i spirale na drukowanych szkieletach"

    def GetResources(self):
        from qfh_studio import obiekty
        return {"Pixmap": obiekty.IKONA.replace("qfh.svg", f"{self.IKONA}.svg"), "MenuText": self.NAZWA, "ToolTip": self.OPIS}

    def Activated(self):
        from importlib import import_module
        import_module(f"qfh_studio.{self.MODUL}").pokaz()

    def IsActive(self):
        return True


class PolecenieWifi(PolecenieQFH):
    MODUL, IKONA, NAZWA = "panel_wifi", "wifi", "Anteny Wi-Fi 2,4 GHz"
    OPIS = "Monopol, dipol tulejowy, biquad i antena kolinearna"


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
    MenuText = "Antenna Studio"
    ToolTip = "Anteny QFH, helisy, spirale i Wi-Fi na drukowanych szkieletach"

    def __init__(self):
        # FreeCAD wykonuje ten plik bez __file__, więc ścieżkę bierzemy z pakietu.
        from qfh_studio import obiekty
        self.__class__.Icon = obiekty.IKONA

    def Initialize(self):
        polecenia = ["QFH_Studio", "QFH_WiFi", "QFH_Uchwyty", "QFH_Stacja", "QFH_Rura"]
        self.appendToolbar("Antenna Studio", polecenia)
        self.appendMenu("Antenna Studio", polecenia)

    def Activated(self):
        from qfh_studio import panel
        panel.pokaz()

    def GetClassName(self):
        return "Gui::PythonWorkbench"


Gui.addCommand("QFH_Studio", PolecenieQFH())
Gui.addCommand("QFH_WiFi", PolecenieWifi())
Gui.addCommand("QFH_Uchwyty", PolecenieUchwytow())
Gui.addCommand("QFH_Stacja", PolecenieStacji())
Gui.addCommand("QFH_Rura", PolecenieRury())
Gui.addWorkbench(SrodowiskoQFH())
