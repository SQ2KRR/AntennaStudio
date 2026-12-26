"""Instalator: poprawna paczka, kopia, powrót, uszkodzone i wrogie archiwa. Bez FreeCAD-a."""

import os
import runpy
import tempfile
import unittest
import zipfile
from pathlib import Path

INSTALATOR = Path(__file__).resolve().parent.parent / "Instaluj.FCMacro"


class Instalator(unittest.TestCase):
    def setUp(self):
        self.m = runpy.run_path(str(INSTALATOR), run_name="proba")
        katalog = tempfile.TemporaryDirectory()
        self.addCleanup(katalog.cleanup)
        self.dom = Path(katalog.name)
        self.mod = self.dom / "v1-1" / "Mod"

    def paczka(self, dodatkowe=(), bez=(), kod="x = 1\n"):
        pliki = {"QFHStudio/InitGui.py": kod, "QFHStudio/package.xml": "<package/>", "QFHStudio/qfh_studio/panel.py": "", **dict(dodatkowe)}
        plik = self.dom / "paczka.zip"
        with zipfile.ZipFile(plik, "w") as z:
            for nazwa, tekst in pliki.items():
                if nazwa not in bez:
                    z.writestr(nazwa, tekst)
        return plik

    def test_pierwsza_instalacja(self):
        self.assertIsNone(self.m["zainstaluj"](self.paczka(), self.mod))
        self.assertTrue((self.mod / "QFHStudio" / "InitGui.py").is_file())
        self.assertEqual(sorted(p.name for p in self.mod.parent.iterdir()), ["Mod"])

    def test_aktualizacja_robi_kopie_i_nie_rusza_innych(self):
        inny = self.mod / "EnclosureStudio" / "plik.py"
        inny.parent.mkdir(parents=True)
        inny.write_text("cudze")
        self.m["zainstaluj"](self.paczka(), self.mod)
        (self.mod / "QFHStudio" / "stary.py").write_text("stary")
        kopia = self.m["zainstaluj"](self.paczka(), self.mod)
        self.assertTrue((kopia / "stary.py").is_file())
        self.assertFalse((self.mod / "QFHStudio" / "stary.py").exists())
        self.assertEqual(inny.read_text(), "cudze")
        self.m["przywroc"](self.mod)
        self.assertTrue((self.mod / "QFHStudio" / "stary.py").is_file())

    def test_zle_paczki_niczego_nie_zmieniaja(self):
        self.m["zainstaluj"](self.paczka(), self.mod)
        (self.mod / "QFHStudio" / "znak").write_text("obecna")
        for opis, plik in (("ucieczka", dict(dodatkowe=[("QFHStudio/../../zly.py", "")])), ("bezwzględna", dict(dodatkowe=[("/tmp/zly.py", "")])),
                           ("dysk", dict(dodatkowe=[("C:/zly.py", "")])), ("obcy folder", dict(dodatkowe=[("Inny/zly.py", "")])),
                           ("niepełna", dict(bez=("QFHStudio/InitGui.py",))), ("zły kod", dict(kod="def (:\n"))):
            with self.assertRaises((ValueError, SyntaxError), msg=opis):
                self.m["zainstaluj"](self.paczka(**plik), self.mod)
            self.assertTrue((self.mod / "QFHStudio" / "znak").is_file(), opis)
            self.assertEqual(sorted(p.name for p in self.mod.parent.iterdir()), ["Mod"], opis)

    def test_dowiazanie_jest_odrzucane(self):
        plik = self.paczka()
        with zipfile.ZipFile(plik, "a") as z:
            wpis = zipfile.ZipInfo("QFHStudio/link")
            wpis.external_attr = 0o120777 << 16
            z.writestr(wpis, "/etc/passwd")
        with self.assertRaises(ValueError):
            self.m["sprawdz_zip"](plik)

    def test_blad_podstawienia_przywraca_stara_wersje(self):
        self.m["zainstaluj"](self.paczka(), self.mod)
        (self.mod / "QFHStudio" / "znak").write_text("obecna")
        with self.assertRaises(OSError):
            self.m["_podstaw"](self.dom / "nie_ma", self.mod)
        self.assertTrue((self.mod / "QFHStudio" / "znak").is_file())

    def test_uszkodzony_zip(self):
        plik = self.dom / "zly.zip"
        plik.write_bytes(os.urandom(500))
        with self.assertRaises(zipfile.BadZipFile):
            self.m["zainstaluj"](plik, self.mod)

    def test_powrot_bez_kopii(self):
        with self.assertRaises(ValueError):
            self.m["przywroc"](self.mod)


if __name__ == "__main__":
    unittest.main()
