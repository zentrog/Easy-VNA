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

Für `bauen.py` ohne Zusatz muss `bibliotheksquellen/Easy-VNA-Bibliotheksquellen.zip` vorhanden sein
(Quelltext zu Qt und PySide, liegt jedem Release bei).

## Veröffentlichen

Versionsnummer in `pc/src/easyvna/meta.py`, `pc/easy-vna-build/easyvna.iss` und `version.txt` setzen, bauen,
dann ein Release mit dem Tag `vX.Y` anlegen und alle Dateien aus `ausgabe/` anhängen.
