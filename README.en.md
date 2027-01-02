<!-- Ten plik tworzy SQ2KRR/standard/zbuduj.py. Zmieniaj dane w SQ2KRR/standard/projekty/GeneratorAnten.json. -->
<p align="center"><img src="grafiki/naglowek.webp" width="100%" alt="Generator Anten"></p>

# Generator Anten (Antenna Generator) 13.0

[Polski](README.md) · **English** · [Deutsch](README.de.md) · [Français](README.fr.md) · [Русский](README.ru.md)

**Antenna design: dimensions, simulation and 3D-printable parts.**

Enter a frequency and antenna type. The add-on works out the dimensions and performance, then builds a model with its mounts. It works offline. Formerly Antenna Studio and QFH Studio.

| Version | Status | Requires | Licence |
|:---:|:---:|:---:|:---:|
| 13.0 | for testing | FreeCAD 1.0+ | [MIT](LICENSE) |

### [⬇ Download version 13.0](https://github.com/SQ2KRR/GeneratorAnten/raw/main/wydania/GeneratorAnten-13.0.zip)

<table>
<tr>
<td width="33%" align="center"><img src="grafiki/prototyp/qfh-rtk-fix.webp" alt="Printed QFH antenna with an RTK receiver"><br><sub>Printed QFH antenna with an RTK receiver</sub></td>
<td width="33%" align="center"><img src="grafiki/prototyp/qfh-oslona-statyw-marmur.webp" alt="QFH antenna in its radome on a tripod, background replaced"><br><sub>QFH antenna in its radome on a tripod, background replaced</sub></td>
<td width="33%" align="center"><img src="QFHStudio/docs/obrazy/n5_zlozenie.png" alt="Assembly drawing"><br><sub>Assembly drawing</sub></td>
</tr>
</table>

## Features

- Dipole, folded dipole, loop, GP, 5/8 λ, J-pole, QFH, Delta Loop, quad, Yagi, Moxon, LPDA, biquad, helical and Wi-Fi
- Formulas with sources, sizing and performance simulation
- Boom and mast mounts, connectors, junction boxes and covers
- Three strength levels and three reinforcement styles for the parts, strong insulators for wire antennas
- Rugged feed box with a TPU gasket for wire dipoles and Delta Loops
- RTK QFH from caliper dimensions: four frame-to-plate joints, a chamber with a TPU gasket, the design saved as a JSON file
- Assembly drawings and a “Print and buy” sheet
- STL, 3MF, STEP, PDF, SVG and CSV export
- Simple and advanced mode, a description of every setting, and model documentation: an assembly drawing with numbered parts, an exploded view and a section, saved as PDF or HTML

## Installation

**From the FreeCAD Addon Manager.** Remove any copy you installed by hand from the `Mod` folder. In the manager settings, under **Custom repositories**, add `https://github.com/SQ2KRR/GeneratorAnten` with the branch `main`. Then find the add-on in the list and install it.

**By hand from the package:**

1. Download the package and extract `QFHStudio/Instaluj.FCMacro` from it.
2. Run the macro in FreeCAD and select the downloaded ZIP file.
3. Restart FreeCAD and select the **Generator Anten (Antenna Generator)** workbench.

## First steps

1. On the **Design** tab, choose an antenna type such as **Classic QFH, one cable** and enter the band and wire diameter.
2. Press **Build antenna**. Check the results and the **Theory and formulas** window.
3. Save the parts as STL or 3MF, and the assembly drawing and parts list as PDF.
4. Build the antenna from the parts list and measure it. An example with wire lengths: [QFH antenna step by step (Polish)](dokumentacja/ANTENA_QFH_KROK_PO_KROKU.md).

## Before you use it

- RF results come from a computational model. A finished antenna must be measured.
- The strength of the parts and insulators is calculated. Load them on the ground before hanging the antenna.
- The QFH prototype reached RTK FIX, but its gain and radiation pattern have not been measured.
- The RTK and Teren QFH models of release 12.0 have been checked in CAD only. Nobody has printed or measured them yet.
- The `QFHStudio` folder keeps its old name so that earlier projects still open.

## Documentation

- [QFH antenna step by step (Polish)](dokumentacja/ANTENA_QFH_KROK_PO_KROKU.md)
- [How to build the RTK base station (Polish)](QFHStudio/docs/STACJA_BS.md)
- [RTK and Teren QFH: assembly (Polish)](QFHStudio/docs/RTK_TEREN.md)
- [User guide, PDF (Polish)](QFHStudio/docs/INSTRUKCJA.pdf)
- [Antenna list (Polish)](QFHStudio/README.md)
- [Test report (Polish)](QFHStudio/RAPORT_TESTOW.md)
- [Base station gallery (Polish)](https://github.com/SQ2KRR/GeneratorPudelek/blob/main/grafiki/prototyp/bs/README.md)
- [Changelog (Polish)](QFHStudio/CHANGELOG.md)
- [Detailed description (Polish)](dokumentacja/OPIS_SZCZEGOLOWY.md)
- [Report a problem](https://github.com/SQ2KRR/GeneratorAnten/issues)

## Licence

Project code and documentation: [MIT](LICENSE). Third-party libraries and materials keep their own licences.

---

<p align="center"><a href="https://github.com/SQ2KRR">All projects</a> · <a href="https://github.com/SQ2KRR/SQ2KRR/blob/main/KONSTYTUCJA.md">Project standard (Polish)</a></p>
