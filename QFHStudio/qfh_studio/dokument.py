"""PDF i PNG z tego samego Markdownu i tych samych rysunków SVG, które trafiają do katalogu raportu. Tylko Qt."""
from qfh_studio.jezyk import T

try:
    from PySide import QtCore, QtGui, QtSvg
except ImportError:  # poza FreeCADem (testy, składanie PDF)
    from PySide6 import QtCore, QtGui, QtSvg

from .program import PODPIS

KONIEC_STRONY = 0.88         # nagłówek niżej niż tu przechodzi na następną stronę
CZCIONKA = "DejaVu Sans"


def obraz(svg, skala=2.0):
    """QImage z tekstu SVG."""
    rysunek = QtSvg.QSvgRenderer(QtCore.QByteArray(svg.encode("utf-8")))
    rozmiar = rysunek.defaultSize() * skala
    plotno = QtGui.QImage(rozmiar, QtGui.QImage.Format_RGB32)
    plotno.fill(QtGui.QColor("white"))
    malarz = QtGui.QPainter(plotno)
    rysunek.render(malarz)
    malarz.end()
    return plotno


def zapisz_png(plik, svg):
    if not obraz(svg).save(plik):
        raise OSError(T("Nie udało się zapisać {0}.").format(plik))


def _pisak(plik, tytul, pozioma=False):
    """QPdfWriter na A4 z marginesami i podpisem programu."""
    zapis = QtGui.QPdfWriter(plik)
    if QtCore.qVersion().startswith("5."):
        zapis.setPageSize(QtGui.QPagedPaintDevice.A4)
    else:
        zapis.setPageSize(QtGui.QPageSize(QtGui.QPageSize.A4))
    if pozioma:
        zapis.setPageOrientation(QtGui.QPageLayout.Landscape)
    margines = QtCore.QMarginsF(8, 8, 8, 8) if pozioma else QtCore.QMarginsF(16, 15, 16, 16)
    zapis.setPageMargins(margines, QtGui.QPageLayout.Millimeter)
    zapis.setResolution(300)
    zapis.setTitle(tytul)
    zapis.setCreator(PODPIS)
    return zapis


def zapisz_rysunki_pdf(plik, rysunki, tytul):
    """Każdy rysunek SVG na osobnej stronie A4 w poziomie. Linie i napisy zostają wektorowe."""
    zapis = _pisak(plik, tytul, pozioma=True)
    malarz = QtGui.QPainter(zapis)
    for n, svg in enumerate(rysunki):
        if n:
            zapis.newPage()
        rysunek = QtSvg.QSvgRenderer(QtCore.QByteArray(svg.encode("utf-8")))
        rozmiar = QtCore.QSizeF(rysunek.defaultSize()).scaled(QtCore.QSizeF(zapis.width(), zapis.height()), QtCore.Qt.KeepAspectRatio)
        rysunek.render(malarz, QtCore.QRectF((zapis.width() - rozmiar.width()) / 2, 0, rozmiar.width(), rozmiar.height()))
    malarz.end()


def zapisz_html_pdf(plik, html, tytul):
    dokument = QtGui.QTextDocument()
    czcionka = QtGui.QFont(CZCIONKA)
    czcionka.setPointSizeF(8.5)
    dokument.setDefaultFont(czcionka)
    dokument.setHtml(html)
    zapis = _pisak(plik, tytul)
    strona = QtCore.QSizeF(zapis.width(), zapis.height())
    dokument.documentLayout().setPaintDevice(zapis)
    dokument.setPageSize(strona)
    _drukuj(dokument, zapis, strona, tytul)


def zapisz_pdf(plik, markdown, rysunki, tytul):
    """`rysunki`: {nazwa pliku z Markdownu: QImage}."""
    dokument = QtGui.QTextDocument()
    czcionka = QtGui.QFont(CZCIONKA)
    czcionka.setPointSizeF(9.0)
    dokument.setDefaultFont(czcionka)
    dokument.setMarkdown(markdown)
    # Dopiero teraz: setMarkdown() czyści wcześniej dodane obrazy.
    for nazwa, plotno in rysunki.items():
        dokument.addResource(QtGui.QTextDocument.ImageResource, QtCore.QUrl(nazwa), plotno)
    zapis = _pisak(plik, tytul)
    strona = QtCore.QSizeF(zapis.width(), zapis.height())
    # Wygląd przed układem strony: poprawiany później gubi w Qt część punktów list.
    # Qt sam mnoży rozmiar obrazów i odstępów przez stosunek rozdzielczości wydruku do ekranu.
    _ustaw_wyglad(dokument, strona.width() * QtGui.QGuiApplication.primaryScreen().logicalDotsPerInchX() / zapis.resolution())
    dokument.documentLayout().setPaintDevice(zapis)
    dokument.setPageSize(strona)
    _przenies_naglowki(dokument, strona)
    _drukuj(dokument, zapis, strona, tytul)


def _ustaw_wyglad(dokument, szerokosc):
    """Tabele na całą szerokość z cienką ramką, rysunki dopasowane do strony, nagłówki mniejsze niż w przeglądarce."""
    for ramka in dokument.rootFrame().childFrames():
        if isinstance(ramka, QtGui.QTextTable):
            format_tabeli = ramka.format()
            format_tabeli.setWidth(QtGui.QTextLength(QtGui.QTextLength.PercentageLength, 100))
            format_tabeli.setBorder(2)
            format_tabeli.setBorderStyle(QtGui.QTextFrameFormat.BorderStyle_Solid)
            format_tabeli.setBorderBrush(QtGui.QColor("#B8BEC6"))
            format_tabeli.setBorderCollapse(True)
            format_tabeli.setCellPadding(12)
            format_tabeli.setCellSpacing(0)
            ramka.setFormat(format_tabeli)
    blok = dokument.begin()
    while blok.isValid():
        poziom = blok.blockFormat().headingLevel()
        if poziom:
            kursor = QtGui.QTextCursor(blok)
            kursor.movePosition(QtGui.QTextCursor.EndOfBlock, QtGui.QTextCursor.KeepAnchor)
            znaki = QtGui.QTextCharFormat()
            znaki.setFontPointSize({1: 17, 2: 13}.get(poziom, 10.5))
            znaki.setFontWeight(QtGui.QFont.Bold)
            kursor.setCharFormat(znaki)
            odstepy = blok.blockFormat()
            odstepy.setTopMargin(0 if poziom == 1 else 16)
            odstepy.setBottomMargin(6)
            QtGui.QTextCursor(blok).setBlockFormat(odstepy)
        _dopasuj_rysunki(blok, szerokosc)
        blok = blok.next()


def _przenies_naglowki(dokument, strona):
    """Nagłówek nie zostaje sam na dole strony. Qt nie ma takiej opcji, więc sprawdzamy gotowy układ."""
    blok = dokument.begin()
    while blok.isValid():
        if blok.blockFormat().headingLevel():
            y = dokument.documentLayout().blockBoundingRect(blok).y() / strona.height()
            if y % 1 > KONIEC_STRONY or _strona_nastepnego(dokument, blok.next(), strona) > int(y):
                odstepy = blok.blockFormat()
                odstepy.setPageBreakPolicy(QtGui.QTextFormat.PageBreak_AlwaysBefore)
                QtGui.QTextCursor(blok).setBlockFormat(odstepy)
                # Pełny układ od nowa: częściowy gubi punkty list.
                dokument.setPageSize(strona + QtCore.QSizeF(1, 0))
                dokument.setPageSize(strona)
        blok = blok.next()


def _strona_nastepnego(dokument, blok, strona):
    if not blok.isValid():
        return 0
    ramka = dokument.documentLayout().blockBoundingRect(blok)
    kawalek = blok.begin()
    # Rysunek, który się nie mieści, Qt przenosi w obrębie bloku; dopiero dół bloku zdradza stronę.
    rysunek = not kawalek.atEnd() and kawalek.fragment().charFormat().isImageFormat()
    return int((ramka.bottom() - 1 if rysunek else ramka.y()) / strona.height())


def _dopasuj_rysunki(blok, szerokosc):
    zmiany = []
    kawalek = blok.begin()
    while not kawalek.atEnd():
        fragment = kawalek.fragment()
        if fragment.isValid() and fragment.charFormat().isImageFormat():
            zmiany.append((fragment.position(), fragment.length(), fragment.charFormat().toImageFormat()))
        kawalek += 1
    for polozenie, dlugosc, format_obrazu in zmiany:
        plotno = blok.document().resource(QtGui.QTextDocument.ImageResource, QtCore.QUrl(format_obrazu.name()))
        if plotno is None:
            continue
        docelowa = min(szerokosc * 0.98, plotno.width())
        format_obrazu.setWidth(docelowa)
        format_obrazu.setHeight(docelowa * plotno.height() / plotno.width())
        kursor = QtGui.QTextCursor(blok)
        kursor.setPosition(polozenie)
        kursor.setPosition(polozenie + dlugosc, QtGui.QTextCursor.KeepAnchor)
        kursor.setCharFormat(format_obrazu)


def _drukuj(dokument, zapis, strona, tytul):
    malarz = QtGui.QPainter(zapis)
    stopka = QtGui.QFont(CZCIONKA)
    stopka.setPointSizeF(7.5)
    for n in range(dokument.pageCount()):
        if n:
            zapis.newPage()
        malarz.save()
        malarz.translate(0, -n * strona.height())
        dokument.drawContents(malarz, QtCore.QRectF(0, n * strona.height(), strona.width(), strona.height()))
        malarz.restore()
        malarz.setFont(stopka)
        malarz.setPen(QtGui.QColor("#69727D"))
        malarz.drawText(QtCore.QRectF(0, strona.height() + 40, strona.width(), 60), QtCore.Qt.AlignRight, f"{tytul}   {n + 1} / {dokument.pageCount()}")
    malarz.end()
