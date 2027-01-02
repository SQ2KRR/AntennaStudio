<!-- Ten plik tworzy SQ2KRR/standard/zbuduj.py. Zmieniaj dane w SQ2KRR/standard/projekty/GeneratorAnten.json. -->
<p align="center"><img src="grafiki/naglowek.webp" width="100%" alt="Generator Anten"></p>

# Generator Anten (Antennengenerator) 13.0

[Polski](README.md) · [English](README.en.md) · **Deutsch** · [Français](README.fr.md) · [Русский](README.ru.md)

**Antennenentwurf: Maße, Simulation und 3D-druckbare Teile.**

Gib Frequenz und Antennentyp ein. Das Add-on berechnet Maße und Eigenschaften und baut danach das Modell samt Halterungen. Es arbeitet offline. Früher hieß es Antenna Studio und QFH Studio.

| Version | Stand | Voraussetzungen | Lizenz |
|:---:|:---:|:---:|:---:|
| 13.0 | zum Testen | FreeCAD 1.0+ | [MIT](LICENSE) |

### [⬇ Herunterladen: Version 13.0](https://github.com/SQ2KRR/GeneratorAnten/raw/main/wydania/GeneratorAnten-13.0.zip)

<table>
<tr>
<td width="33%" align="center"><img src="grafiki/prototyp/qfh-rtk-fix.webp" alt="Gedruckte QFH-Antenne mit RTK-Empfänger"><br><sub>Gedruckte QFH-Antenne mit RTK-Empfänger</sub></td>
<td width="33%" align="center"><img src="grafiki/prototyp/qfh-oslona-statyw-marmur.webp" alt="QFH-Antenne mit Haube auf einem Stativ, Hintergrund ersetzt"><br><sub>QFH-Antenne mit Haube auf einem Stativ, Hintergrund ersetzt</sub></td>
<td width="33%" align="center"><img src="QFHStudio/docs/obrazy/n5_zlozenie.png" alt="Baugruppenzeichnung"><br><sub>Baugruppenzeichnung</sub></td>
</tr>
</table>

## Funktionen

- Dipol, Faltdipol, Loop, GP, 5/8 λ, J-Pole, QFH, Delta Loop, Quad, Yagi, Moxon, LPDA, Biquad, Helix und WLAN
- Formeln mit Quellen, Bemessung und Simulation der Eigenschaften
- Boom- und Masthalter, Steckverbinder, Anschlussdosen und Abdeckungen
- Drei Festigkeitsstufen und drei Arten der Verstärkung, kräftige Isolatoren für Drahtantennen
- Robuste Speisedose mit TPU-Dichtung für Drahtdipole und Delta Loops
- RTK-QFH nach Messschiebermaßen: vier Verbindungen zwischen Rahmen und Platte, Kammer mit TPU-Dichtung, Entwurf als JSON-Datei
- Baugruppenzeichnungen und das Blatt „Drucken und kaufen“
- Export als STL, 3MF, STEP, PDF, SVG und CSV
- Einfacher und erweiterter Modus, eine Beschreibung zu jeder Einstellung und Modelldokumentation: Baugruppenzeichnung mit Teilenummern, Explosionsansicht und Schnitt, gespeichert als PDF oder HTML

## Installation

**Über den Addon-Manager von FreeCAD.** Entferne eine von Hand installierte Kopie aus dem Ordner `Mod`. Trage in den Einstellungen des Managers unter **Custom repositories** die Adresse `https://github.com/SQ2KRR/GeneratorAnten` und den Branch `main` ein. Suche dann das Add-on in der Liste und installiere es.

**Von Hand aus dem Paket:**

1. Lade das Paket herunter und entpacke daraus `QFHStudio/Instaluj.FCMacro`.
2. Führe das Makro in FreeCAD aus und wähle die heruntergeladene ZIP-Datei.
3. Starte FreeCAD neu und wähle den Arbeitsbereich **Generator Anten (Antenna Generator)**.

## Erste Schritte

1. Wähle im Reiter **Design** einen Antennentyp, zum Beispiel **Classic QFH, one cable**, und gib Band und Drahtdurchmesser ein.
2. Klicke auf **Build antenna**. Prüfe die Ergebnisse und das Fenster **Theory and formulas**.
3. Speichere die Teile als STL oder 3MF, Baugruppenzeichnung und Stückliste als PDF.
4. Baue die Antenne nach der Stückliste und miss sie. Ein Beispiel mit Drahtlängen: [QFH-Antenne Schritt für Schritt (Polnisch)](dokumentacja/ANTENA_QFH_KROK_PO_KROKU.md).

## Vor der Verwendung

- Die HF-Ergebnisse stammen aus einem Rechenmodell. Die fertige Antenne muss gemessen werden.
- Die Festigkeit der Teile und Isolatoren ist berechnet. Belaste sie am Boden, bevor du die Antenne aufhängst.
- Der QFH-Prototyp erreichte RTK FIX, Gewinn und Strahlungsdiagramm wurden aber nicht gemessen.
- Die Modelle RTK und Teren QFH aus Version 12.0 wurden nur im CAD geprüft. Bisher hat sie niemand gedruckt oder gemessen.
- Der Ordner `QFHStudio` behält seinen alten Namen, damit sich frühere Projekte öffnen lassen.
- Die Oberfläche dieser Version gibt es auf Englisch, Polnisch und Russisch. Eine deutsche Oberfläche ist geplant; bis dahin stehen hier die englischen Bezeichnungen der Schaltflächen.

## Dokumentation

- [QFH-Antenne Schritt für Schritt (Polnisch)](dokumentacja/ANTENA_QFH_KROK_PO_KROKU.md)
- [So baust du die RTK-Basisstation (Polnisch)](QFHStudio/docs/STACJA_BS.md)
- [RTK und Teren QFH: Zusammenbau (Polnisch)](QFHStudio/docs/RTK_TEREN.md)
- [Benutzerhandbuch, PDF (Polnisch)](QFHStudio/docs/INSTRUKCJA.pdf)
- [Antennenliste (Polnisch)](QFHStudio/README.md)
- [Prüfbericht (Polnisch)](QFHStudio/RAPORT_TESTOW.md)
- [Galerie der Basisstation (Polnisch)](https://github.com/SQ2KRR/GeneratorPudelek/blob/main/grafiki/prototyp/bs/README.md)
- [Änderungsverlauf (Polnisch)](QFHStudio/CHANGELOG.md)
- [Ausführliche Beschreibung (Polnisch)](dokumentacja/OPIS_SZCZEGOLOWY.md)
- [Fehler melden](https://github.com/SQ2KRR/GeneratorAnten/issues)

## Lizenz

Code und Dokumentation des Projekts: [MIT](LICENSE). Bibliotheken und Materialien anderer Urheber behalten ihre eigenen Lizenzen.

---

<p align="center"><a href="https://github.com/SQ2KRR">Alle Projekte</a> · <a href="https://github.com/SQ2KRR/SQ2KRR/blob/main/KONSTYTUCJA.md">Projektstandard (Polnisch)</a></p>
