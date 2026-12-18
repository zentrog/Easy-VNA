# SimpleVNA – Lizenzen und Quelltext

Stand 17.12.2026. Bearbeitet von Andreas Bodyn, DO1ANB, andreas.bodyn@gmx.de.
Die Rechte an übernommenen Teilen bleiben bei ihren Urhebern. Woher was stammt, steht in
`HERKUNFT.md` (im Programmordner `HERKUNFT-UND-LIZENZEN.md`).

Die Programme stehen unter der GPL Version 3 oder neuer. Keine Gewährleistung, soweit das Gesetz das zulässt.
Der Quelltext von Firmware und PC-Programm steht unter https://github.com/zentrog/SimpleVNA (Ordner `firmware` und `pc`).

## Bibliotheken im Windows-Programm

| Teil | Version | Lizenz | Quelltext |
|---|---|---|---|
| Qt (Core, Gui, Widgets, Network, OpenGL, SVG) | 6.12.1 | LGPLv3 | `SimpleVNA-<Version>-Bibliotheksquellen.zip` |
| Qt-Übersetzung `qtbase_de.qm` | 6.12.1 | LGPLv3 / GPL | https://download.qt.io/official_releases/qt/6.12/6.12.1/submodules/ (qttranslations) |
| PySide6 und shiboken6 | 6.12.1 | LGPLv3 | `SimpleVNA-<Version>-Bibliotheksquellen.zip` |
| NumPy | 2.5.5 | BSD und weitere | https://github.com/numpy/numpy/tree/v2.5.5 |
| SciPy | 1.18.1 | BSD und weitere | https://github.com/scipy/scipy/tree/v1.18.1 |
| pyserial | 3.5 | BSD | https://pypi.org/project/pyserial/3.5/ |
| Python | 3.12.10 | PSF und weitere | https://www.python.org/downloads/release/python-31210/ |
| PyInstaller (Startprogramm) | 6.22.3 | GPL mit Ausnahme für erzeugte Programme | https://pyinstaller.org/en/stable/license.html |
| Microsoft-Laufzeitdateien | 14.x | Microsoft-Bedingungen | siehe unten |

Die Qt- und PySide-Dateien liegen als einzelne DLL-Dateien vor. Du darfst sie durch eigene, geänderte
Fassungen ersetzen und das Programm dafür untersuchen (LGPLv3).

Die Bibliotheksquellen sind ein zweiter Download. Wer SimpleVNA weitergibt oder hochlädt, bietet ihn an
derselben Stelle mit an.

Nicht enthalten, weil nicht gebraucht: Qt Virtual Keyboard, Qt PDF, Qt Quick und QML.

## Microsoft-Laufzeitdateien

`VCRUNTIME140*.dll` und `MSVCP140*.dll` kommen unverändert aus den Paketen von Python, PySide6 und NumPy.
Die Bedingungen für die Windows-Fassung von Python stehen am Ende von `lizenzen/bibliotheken/Python-LICENSE.txt`.
Diese Dateien gehören Microsoft, fallen nicht unter die GPL und dürfen nicht verändert werden.

## Firmware und Schriften

Die Firmware enthält Laufzeitcode aus der ARM-GCC-Toolchain 14.2 rel1 (`libgcc`, newlib 4.4.0). Die Texte
liegen unter `lizenzen/Laufzeitbibliotheken`. Die Schriftbilder beruhen auf Atkinson Hyperlegible
(SIL OFL 1.1) und DejaVu/Bitstream Vera, siehe `lizenzen/Schriften.md`.

## Hinweis

Dies ist eine sorgfältig zusammengestellte Übersicht, keine Rechtsberatung. Nicht von einem Anwalt geprüft.
