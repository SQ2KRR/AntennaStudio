"""Nazwa i numer wersji programu. Jedyne źródło obu to package.xml, więc zmiana nazwy to zmiana jednej linii."""

from pathlib import Path
from xml.etree import ElementTree

KATALOG = Path(__file__).resolve().parents[1]
_opis = ElementTree.parse(KATALOG / "package.xml")
NAZWA = _opis.findtext("{*}name")
# Menedżer dodatków wymaga trzech liczb (7.2.0), a użytkownik widzi dwie.
WERSJA = _opis.findtext("{*}version").removesuffix(".0")
PODPIS = f"{NAZWA} {WERSJA}"
