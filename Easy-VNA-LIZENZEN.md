# Easy-VNA – Lizenzen und Quelltext

Stand 17.12.2026 · Easy-VNA 1.0, ergänzte Lizenzdokumentation

Easy-VNA ist eine bearbeitete Fassung freier Software. Bearbeitung und Weiterentwicklung von Andreas Bodyn, DO1ANB, andreas.bodyn@gmx.de. Die Rechte an übernommenen Bestandteilen verbleiben bei den jeweiligen Urhebern. Die Software wird ohne Gewährleistung im Umfang der jeweiligen Lizenz bereitgestellt.

## Eigene Bearbeitung und Grundlagen

Die Firmware beruht auf LiteVNA64-DipStick von Erik Salo, NanoVNA-DipStick von HamRadioDude, NanoVNA-D von DiSlord und NanoVNA von edy555. Die Hardware-Schicht enthält AetherVNA, Copyright © 2026 the AetherSDR project. Die PC-Geräteansteuerung beruht auf NanoVNA-Saver, Copyright © 2019, 2020 Rune B. Broberg und © 2020 ff. NanoVNA-Saver Authors.

- https://github.com/eriksalo/LiteVNA64-DipStick
- https://github.com/HamRadioDude/NanoVNA-DipStick
- https://github.com/NanoVNA-Saver/nanovna-saver

Eigene Änderungen umfassen die deutsche Oberfläche, Anpassungen der Geräteoberfläche und Schnittstelle sowie die Easy-VNA-PC-Oberfläche und deren Auswertungen. Die Historie der Entwicklung liegt in den Quelltextprojekten. Die Quelltextarchive im Ordner `quelltext` enthalten die jeweiligen Projektstände.

Die bearbeiteten Programme stehen unter GPLv3 oder neuer, soweit die jeweiligen Ausgangslizenzen dies erlauben. Vermerke und Lizenzbedingungen der einzelnen Komponenten bleiben maßgeblich. Bei Weitergabe sind die Bedingungen der jeweiligen Lizenz einzuhalten. Bei GPLv3-Binärdateien ist der zugehörige Quelltext nach einer zulässigen Methode bereitzustellen. Bei Online-Downloads erlaubt GPLv3 §6(d) unter Bedingungen gleichwertigen Zugang über einen anderen Server mit klaren Hinweisen. Für Änderungen sind Datum und Bearbeitung zu kennzeichnen.

## Windows-Bibliotheken

| Bestandteil | Version im Build-Umfeld | Lizenz / Quelle |
|---|---|---|
| Qt, etwa Core, Gui, Widgets, Network, OpenGL, SVG, QML und Quick | 6.12.1 | Je Modul LGPLv3/GPLv3; Drittanbieterbedingungen beachten. https://download.qt.io/official_releases/qt/6.12/6.12.1/submodules/ |
| Qt Virtual Keyboard | 6.12.1 | GPLv3 bei Open-Source-Nutzung. https://download.qt.io/official_releases/qt/6.12/6.12.1/submodules/qtvirtualkeyboard-everywhere-src-6.12.1.tar.xz |
| PySide6 und shiboken6 | 6.12.1 | LGPLv3/GPLv3, weitere Komponenten gesondert. https://code.qt.io/cgit/pyside/pyside-setup.git/tree/?h=v6.12.1 |
| NumPy | 2.5.5 | BSD-3-Clause und Drittanbieter. https://github.com/numpy/numpy/tree/v2.5.5 |
| SciPy | 1.18.1 | BSD-3-Clause und Drittanbieter. https://github.com/scipy/scipy/tree/v1.18.1 |
| pyserial | 3.5 | BSD-3-Clause. https://pypi.org/project/pyserial/3.5/ |
| Python | 3.12.10 | PSF und enthaltene Drittanbieter. https://www.python.org/downloads/release/python-31210/ |
| PyInstaller | 6.22.3 | GPL mit Ausnahme für erzeugte Programme. https://pyinstaller.org/en/stable/license.html |
| Microsoft Visual C++ v14 x64 Runtime | Zielrechner | Separat von Microsoft beziehen. https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist |

Die Qt-Quellarchive für Qt Base, Qt Declarative, Qt SVG, Qt Shader Tools und Qt Virtual Keyboard liegen unter `quelltext/Drittanbieter/Qt-6.12.1` mit SHA256-Prüfsummen. Das PySide6-Quellarchiv liegt unter `quelltext/Drittanbieter/PySide6-6.12.1`. Qt PDF und das PDF-Bildformat-Plugin werden in diesem Windows-Paket nicht ausgeliefert. Die Microsoft-Laufzeitdateien werden ebenfalls nicht ausgeliefert. Vor dem Start ist die aktuelle Microsoft Visual C++ v14 Redistributable x64 zu installieren. Das Paketierungsskript passt zwei NumPy-Importnamen an den Systemnamen MSVCP140.dll an. Änderungen und Prüfsummen stehen in windows/Easy-VNA/Paket-Abhaengigkeiten.txt.

Die mitgelieferten SBOM-Dateien aus der Build-Umgebung stehen unter `lizenzen/Qt-SBOM`. Weitere Qt-Drittanbieterhinweise stehen unter https://doc.qt.io/qt-6/licenses-used-in-qt.html

Die Bibliotheken liegen im Windows-Paket als einzelne Dateien vor. Die Bedingungen der LGPL zur Änderung und Neukombination sowie zum Reverse Engineering für die Fehlersuche an Änderungen bleiben unberührt. Die tatsächliche Austauschbarkeit ist bei Änderungen des Pakets zu prüfen.

## Firmware und Schriften

Die Firmware verwendet laut Linker-Map `libc_nano`, `libm` und `libgcc` aus der ARM-GCC-Toolchain 14.2 rel1. Die installierten newlib-Header melden 4.4.0. newlib enthält dateispezifische Lizenzen. Für GCC-Laufzeitcode gelten gegebenenfalls die Bedingungen der GCC Runtime Library Exception. Lizenztexte liegen unter `lizenzen/Laufzeitbibliotheken`. Der offizielle Quelltext-Snapshot der Toolchain 14.2.rel1 liegt unter `quelltext/Drittanbieter/Arm-GNU-14.2-rel1`. Ein bitidentischer Nachbau ist nicht nachgewiesen. https://sourceware.org/newlib/ und https://gcc.gnu.org/onlinedocs/libstdc++/manual/license.html

Die Schrift-Bitmaps beruhen auf Atkinson Hyperlegible (Copyright 2020 Braille Institute of America, SIL OFL 1.1) und DejaVu Sans / Bitstream Vera für das Ohm-Zeichen. Die Hinweise stehen in `lizenzen/Schriften.md`. Reservierte Schriftbezeichnungen und Copyright-Vermerke sind zu beachten. ChibiOS liegt im Firmware-Quellbaum mit eigenen Lizenzvermerken und wird für den LiteVNA-64-Build nicht eingebunden.

## Lizenztexte und Quellen

GPLv3 und LGPLv3 sowie vorhandene Hinweise zu Bibliotheken und Schriften liegen im Ordner `lizenzen`. Die vollständigen Lizenztexte der Originalprojekte bleiben maßgeblich. Qt-Quellen für die konkrete Ausgabe stehen im oben verlinkten Versionsverzeichnis. Für Drittanbieterkomponenten sind auch die Qt-SBOM und die Lizenzdateien der jeweiligen Quellpakete heranzuziehen.

- https://www.gnu.org/licenses/gpl-3.0.html
- https://www.gnu.org/licenses/lgpl-3.0.html
- https://doc.qt.io/qt-6.12/licensing.html
- https://openfontlicense.org/

## Austausch der Qt-Bibliotheken

Die Qt-DLLs liegen unter windows/Easy-VNA/_internal/PySide6. Kompatible geänderte Qt-DLLs können bei geschlossenem Programm ausgetauscht werden. Die einschlägigen Lizenzbedingungen erlauben Reverse Engineering zur Fehlersuche an Änderungen. Qt6Core wurde in einer separaten Testkopie durch eine Änderung am Dateiende ersetzt. Der Pakettest lief damit erfolgreich. Das prüft das Laden einer geänderten Datei, keine beliebige inkompatible Qt-Version.
