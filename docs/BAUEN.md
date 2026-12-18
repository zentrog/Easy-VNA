# Selbst bauen

| Ordner | Inhalt |
|---|---|
| `firmware/` | Gerätesoftware für den LiteVNA 64 |
| `pc/src/easyvna/` | Windows-Programm |
| `pc/src/NanoVNASaver/` | Geräteansteuerung aus NanoVNA-Saver |
| `pc/easy-vna-build/` | Verpacken und Installationsprogramm |

## Voraussetzungen (Windows, 64 Bit)

- ARM GNU Toolchain 14.2 rel1 und Git Bash
- Python 3.12 und Inno Setup 6

```
py -3.12 -m venv .venv
.venv\Scripts\pip install pyside6==6.12.1 numpy==2.5.5 scipy==1.18.1 pyserial==3.5 pyinstaller==6.22.3 pefile
```

## Bauen

```
.venv\Scripts\python bauen.py              alles, Ergebnis in ausgabe\
.venv\Scripts\python bauen.py firmware     nur die Firmware
.venv\Scripts\python bauen.py flash COM13  bauen, Trockenlauf, nach Rückfrage flashen
```

Für `bauen.py` ohne Zusatz muss `bibliotheksquellen/SimpleVNA-Bibliotheksquellen.zip` vorhanden sein
(Quelltext zu Qt und PySide, liegt jedem Release bei).

## Linux-Paket (Beta)

Auf einem Linux-Rechner (x86_64, getestet Ubuntu 26.04, Python 3.14) mit der Firmware aus `ausgabe/`
und ihrer `SHA256SUMS.txt` daneben:

```
python3 -m venv venv
venv/bin/pip install pyside6-essentials==6.12.1 numpy==2.5.5 scipy==1.18.1 pyserial==3.5 pyinstaller==6.22.3
cd pc/easy-vna-build
../../venv/bin/python paket_linux.py <Pfad>/SimpleVNA_LiteVNA64-V….bin
```

Ergebnis: `pc/easy-vna-build/ausgabe/SimpleVNA-<Version>-Linux-x86_64.tar.gz`. Der Pakettest läuft dabei
ohne Fenster mit. Die Datei kommt mit ins Release und in dessen `SHA256SUMS.txt`.

## Pakete für Linux (x86_64, ARM64) und macOS über GitHub

Der Ablauf `.github/workflows/pakete.yml` baut `paket_linux.py` auf einem x86_64- und einem ARM64-Rechner
(Raspberry Pi 4/5, 64 Bit) und `paket_mac.py` auf einem Mac. Starten: auf GitHub unter **Actions → Pakete
bauen → Run workflow**, dabei den Release-Tag angeben, aus dem die fertige Firmware geholt wird. Die Pakete
liegen danach am Lauf als Artifacts. Veröffentlicht wird nichts von selbst: zum Release hängst du sie von
Hand an und nimmst sie in `SHA256SUMS.txt` auf.

Die Linux-Pakete entstehen unter Ubuntu 24.04 und laufen deshalb ab dieser Version oder neuer.

## Regel: alle Systeme gemeinsam pflegen

Jede Änderung, jeder Fehlerfix und jedes Feature am PC-Programm wird für **Windows, Linux und Mac (Beta)**
und **Raspberry Pi (Beta, ab Pi 4, nur 64 Bit; Pi 3B und 32 Bit werden nicht unterstützt)**
umgesetzt, gebaut und gepflegt, nie nur für ein System. Geht etwas auf einem System nicht, steht das in
Anleitung und `CHANGELOG.md`. Ein Release enthält alle verfügbaren Pakete mit gleicher Versionsnummer und
gemeinsamer `SHA256SUMS.txt`. Vor dem Release wird das Linux-Paket am Linux-Rechner getestet.

## Veröffentlichen

Versionsnummer in `pc/src/easyvna/meta.py`, `pc/easy-vna-build/easyvna.iss` und `version.txt` setzen, bauen,
dann ein Release mit dem Tag `vX.Y` anlegen und alle Dateien aus `ausgabe/` anhängen.
