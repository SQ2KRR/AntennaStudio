from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile
from qfh_studio import katalog
from qfh_studio.program import WERSJA

DOM = Path(__file__).resolve().parents[1]

class Biblioteka(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dom = Path(tmp.name)
        self.zip = self.dom / 'test.zip'

    def spakuj(self, nazwa):
        with ZipFile(self.zip, 'w') as z:
            for plik in (DOM / 'SDK' / nazwa).glob('*.*'):
                z.write(plik, plik.name)

    def test_wersja(self):
        self.assertRegex(WERSJA, r'^[0-9]+\.[0-9]$')
        for plik in ('README.md','STAN_PROJEKTU.md','docs/INSTRUKCJA.md','RAPORT_TESTOW.md'):
            self.assertIn(WERSJA,(DOM/plik).read_text(encoding='utf8').splitlines()[0])

    def test_biblioteka(self):
        moduly,bledy = katalog.katalog(self.dom)
        self.assertFalse(bledy)
        self.assertEqual(sorted(moduly),['izolator','krzyzak','obejma','puszka_wibratora','uchwyt_elementu'])
        self.assertEqual(katalog.PASMA['Wi-Fi']['2,4 GHz'],(2400,2483.5))

    def test_izolacja(self):
        folder=self.dom/'lokalne'/'zly'
        folder.mkdir(parents=True)
        (folder/'manifest.json').write_text('{}')
        moduly,bledy=katalog.katalog(self.dom)
        self.assertEqual(len(bledy),1)
        self.assertIn('obejma',moduly)

    def test_dawna_antena_ma_wyjasnienie(self):
        folder=self.dom/'lokalne'/'moja_yagi'
        folder.mkdir(parents=True)
        (folder/'manifest.json').write_text('{"silnik": "yagi"}')
        self.assertIn('od wersji 2.0', katalog.katalog(self.dom)[1][0])

    def test_instalacja_i_aktualizacja(self):
        self.spakuj('SZABLON_WSPORNIKA')
        for _ in range(2):
            katalog.instaluj(self.zip,self.dom,True)
            self.assertIn('tuleja_dystansowa',katalog.katalog(self.dom)[0])

    def test_zgoda(self):
        self.spakuj('SZABLON_WSPORNIKA')
        with self.assertRaises(PermissionError):
            katalog.instaluj(self.zip,self.dom)
        katalog.instaluj(self.zip,self.dom,True)
        self.assertIn('tuleja_dystansowa',katalog.katalog(self.dom)[0])

    def test_sciezka(self):
        with ZipFile(self.zip,'w') as z:
            z.writestr('../model.py','')
        with self.assertRaises(ValueError):
            katalog.instaluj(self.zip,self.dom)
