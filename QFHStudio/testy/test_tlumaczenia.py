"""Audyt tłumaczeń: komplet kluczy, zgodne pola formatowania i właściwy alfabet w każdym katalogu.

Działa bez FreeCAD-a i bez Qt: czyta źródła i pliki językowe.
"""
import ast
import json
import re
import unittest
from pathlib import Path

DODATEK = Path(__file__).resolve().parent.parent
JEZYKI = DODATEK / "qfh_studio" / "jezyki"
POLA = re.compile(r"\{[^{}]*\}")
POLSKIE = set("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ")
CYRYLICA = re.compile("[а-яА-ЯёЁ]")
LITERY = re.compile("[A-Za-zÀ-ž]{4,}")
# Nazwy pól projektu JSON i identyfikatory zostają po polsku w każdym języku, bo tak brzmią w pliku.
POLA_JSON = re.compile(r"[«„“\"](?:antena|mechanika|strojenie|wymiary_mm|format)[\w.\[\]{}]*[»”\"]")
# Autorzy i wydawca cytowanej książki. Nazwisk się nie tłumaczy.
NAZWY_WLASNE = re.compile("Bieńkowski|Lipiński|WKŁ")


def do_oceny(tekst):
    return NAZWY_WLASNE.sub("", POLA_JSON.sub("", tekst))


def katalog(kod):
    return json.loads((JEZYKI / f"{kod}.json").read_text(encoding="utf-8"))


def teksty_w_kodzie():
    """(plik, wiersz, tekst) każdego stałego napisu przekazanego do T() albo Tn()."""
    for plik in sorted(DODATEK.rglob("*.py")):
        if "testy" in plik.parts:
            continue
        for wezel in ast.walk(ast.parse(plik.read_text(encoding="utf-8"))):
            if isinstance(wezel, ast.Call) and getattr(wezel.func, "id", "") in ("T", "Tn") and wezel.args:
                argument = wezel.args[0]
                if isinstance(argument, ast.Constant) and isinstance(argument.value, str):
                    yield plik.relative_to(DODATEK), wezel.lineno, argument.value


class Tlumaczenia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.en, cls.ru = katalog("en"), katalog("ru")

    def test_kazdy_napis_z_kodu_ma_oba_tlumaczenia(self):
        brak = [f"{plik}:{wiersz} {tekst[:60]!r}" for plik, wiersz, tekst in teksty_w_kodzie() if tekst not in self.en or tekst not in self.ru]
        self.assertEqual(brak, [])

    def test_oba_katalogi_maja_te_same_klucze(self):
        self.assertEqual(sorted(set(self.en) ^ set(self.ru)), [])

    def test_pola_formatowania_sa_takie_same_jak_w_polskim_wzorze(self):
        zle = [(kod, klucz[:60]) for kod, dane in (("en", self.en), ("ru", self.ru)) for klucz, tekst in dane.items()
               if sorted(POLA.findall(klucz)) != sorted(POLA.findall(tekst))]
        self.assertEqual(zle, [])

    def test_zadne_tlumaczenie_nie_jest_puste(self):
        puste = [(kod, klucz[:60]) for kod, dane in (("en", self.en), ("ru", self.ru)) for klucz, tekst in dane.items() if klucz.strip() and not tekst.strip()]
        self.assertEqual(puste, [])

    def test_angielski_nie_ma_polskich_liter(self):
        zle = [tekst[:70] for tekst in self.en.values() if POLSKIE & set(do_oceny(tekst))]
        self.assertEqual(zle, [])

    def test_rosyjski_jest_po_rosyjsku(self):
        """Napis z polskim słowem musi mieć w tłumaczeniu cyrylicę. Same symbole, jednostki i nazwy własne są zwolnione."""
        zle = []
        for klucz, tekst in self.ru.items():
            if POLSKIE & set(do_oceny(tekst)):
                zle.append(tekst[:70])
            elif POLSKIE & set(klucz) and LITERY.search(klucz) and not CYRYLICA.search(tekst):
                zle.append(tekst[:70])
        self.assertEqual(zle, [])

    def test_pliki_sa_posortowane_i_zapisane_jednolicie(self):
        for kod in ("en", "ru"):
            surowy = (JEZYKI / f"{kod}.json").read_text(encoding="utf-8")
            self.assertEqual(surowy, json.dumps(json.loads(surowy), ensure_ascii=False, indent=1, sort_keys=True) + "\n", kod)


class NapisyPanelu(unittest.TestCase):
    """Sekcje dodane w 11.0 i przepisane w 12.0 nie mogą mieć napisów poza tłumaczeniem."""

    PLIKI = ("panel_teren.py", "teren.py", "projekt_json.py", "profile.py")

    def test_polskie_napisy_przechodza_przez_t(self):
        zle = []
        for nazwa in self.PLIKI:
            drzewo = ast.parse((DODATEK / "qfh_studio" / nazwa).read_text(encoding="utf-8"))
            przetlumaczone, opisy = set(), set()
            for wezel in ast.walk(drzewo):
                if isinstance(wezel, ast.Call) and getattr(wezel.func, "id", "") == "T":
                    przetlumaczone.update(id(x) for x in ast.walk(wezel))
                if isinstance(wezel, (ast.Module, ast.ClassDef, ast.FunctionDef)) and ast.get_docstring(wezel, clean=False) is not None:
                    opisy.add(id(wezel.body[0].value))
            for wezel in ast.walk(drzewo):
                if (isinstance(wezel, ast.Constant) and isinstance(wezel.value, str) and POLSKIE & set(wezel.value)
                        and id(wezel) not in przetlumaczone and id(wezel) not in opisy):
                    zle.append(f"{nazwa}:{wezel.lineno} {wezel.value[:50]!r}")
        self.assertEqual(zle, [])


if __name__ == "__main__":
    unittest.main()
