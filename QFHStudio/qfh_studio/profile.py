"""Profile konstrukcji: jedna tabela grubości dla wszystkich edytorów.

Profil to zestaw wymiarów, a nie klasa wytrzymałości. Części nikt nie obciążał ani nie badał, więc nazwa mówi tylko, ile jest plastiku.
Każdy wymiar można po wyborze profilu zmienić ręcznie; panel pokazuje wtedy, co odbiega od profilu.
"""
from qfh_studio.jezyk import T

ZWYKLA, WZMOCNIONA, PANCERNA = 0, 1, 2
NAZWY = (T("Zwykła"), T("Wzmocniona"), T("Pancerna"))

# Wartości kolejno dla profilu zwykłego, wzmocnionego i pancernego, w mm (śruba: rozmiar M).
# Ścianka rury 0 znaczy „dobierz jak dotąd”: tyle co ścianka szkieletu, ale najwyżej 2 mm.
QFH = {"scianka": (2.0, 2.5, 3.0), "rura_scianka": (0.0, 2.5, 3.0), "grubosc": (5.0, 7.0, 10.0), "oslona_scianka": (1.6, 2.4, 3.2), "sruba": (5, 6, 6)}
DLUGOSC_OBEJMY = (16, 26, 36)       # tylko obejma i króciec; długość gwintu musi pasować do obudowy
UCHWYT = {"scianka": (3.0, 4.5, 6.0), "podstawa": (3.0, 4.5, 6.0), "pokrywa": (3.0, 4.0, 5.0), "wokol_pilota": (1.6, 2.4, 3.2)}
KANAL = {"scianka": (1.6, 2.4, 3.2)}
RURA = {"scianka": (3.2, 4.4, 6.0), "plyta_sanek": (2.0, 2.5, 3.0)}


def ustaw(pola, tabela, stopien):
    """Wpisuje wartości profilu do kontrolek o tych samych nazwach."""
    for nazwa, wartosci in tabela.items():
        if nazwa in pola:
            pola[nazwa].ustaw(wartosci[stopien])
