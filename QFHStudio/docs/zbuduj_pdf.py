"""Składa INSTRUKCJA.pdf i STACJA_BS.pdf z Markdownu i zrzutów: python docs/zbuduj_pdf.py (wymaga PySide6 i FreeCAD-a w ścieżce)."""

import os
import re
import sys

KATALOG = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(KATALOG))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from qfh_studio import dokument
from qfh_studio.program import PODPIS

aplikacja = dokument.QtGui.QGuiApplication([])
for nazwa_pliku, tytul in (("INSTRUKCJA", PODPIS), ("STACJA_BS", f"{PODPIS}: stacja BS")):
    with open(os.path.join(KATALOG, f"{nazwa_pliku}.md"), encoding="utf-8") as f:
        tekst = f.read()
    obrazy = {nazwa: dokument.QtGui.QImage(os.path.join(KATALOG, "obrazy", nazwa)) for nazwa in re.findall(r"\]\((\w+\.png)\)", tekst)}
    dokument.zapisz_pdf(os.path.join(KATALOG, f"{nazwa_pliku}.pdf"), tekst, obrazy, tytul)
