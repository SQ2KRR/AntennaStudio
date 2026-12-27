"""Okno „Teoria i wzory”: jedno dla wszystkich anten, obok panelu, z otwieranymi źródłami i zapisem do PDF."""

import os

from . import dokument
from .program import NAZWA
from .widzety import QtCore, QtWidgets, guzik

JASNE = "QTextBrowser { background: #ffffff; color: #1d2228; border: none; }"


class OknoTeorii(QtWidgets.QDialog):
    def __init__(self, rodzic):
        super().__init__(rodzic)
        self.setWindowTitle(f"{NAZWA}: teoria i wzory")
        self.setModal(False)    # wzory czyta się obok ustawień, a nie zamiast nich
        self.resize(900, 760)
        self.tresc = QtWidgets.QTextBrowser()
        self.tresc.setOpenExternalLinks(True)
        self.tresc.setStyleSheet(JASNE)
        zapis = guzik("Zapisz PDF…", self.zapisz)
        zapis.setToolTip("Ta sama treść z klikalnymi źródłami, do wydruku.")
        uklad = QtWidgets.QVBoxLayout(self)
        uklad.addWidget(self.tresc)
        uklad.addWidget(zapis, 0, QtCore.Qt.AlignRight)

    def pokaz(self, html):
        self.tresc.setHtml(html)
        self.show()
        self.raise_()

    def odswiez(self, html):
        """Nowe obliczenia uaktualniają otwarte okno, ale same go nie otwierają."""
        if self.isVisible():
            self.tresc.setHtml(html)

    def zapisz(self):
        plik, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Zapisz teorię", os.path.expanduser("~/Teoria anteny.pdf"), "PDF (*.pdf)")
        if plik:
            dokument.zapisz_html_pdf(plik, self.tresc.toHtml(), "Teoria i wzory")
