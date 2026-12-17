# Selbst bauen

| Ordner | Inhalt |
|---|---|
| `firmware/` | Gerätesoftware (Quelltext unter `firmware/LITEVNA64`) |
| `pc/` | Windows-Programm (`pc/src/easyvna`), baut auf NanoVNA-Saver auf |

## Firmware

ARM GNU Toolchain 14.2 rel1, in einer Bash (unter Windows Git Bash):

```
cd firmware/LITEVNA64
DT_LANG=de ./compile.sh
```

## Windows-Programm

Siehe [`pc/easy-vna-build/BAUEN.txt`](../pc/easy-vna-build/BAUEN.txt). Das Installationsprogramm entsteht mit
Inno Setup 6 aus `pc/easy-vna-build/easyvna.iss`.

## Veröffentlichen

Ein Release mit dem Tag `vX.Y` und diesen Anhängen, damit die Aktualisierung im Programm funktioniert:

- `Easy-VNA-Setup-X.Y.exe`
- `EasyVNA_LiteVNA64-Va.b-DE.bin`
- `SHA256SUMS.txt` mit den Prüfsummen beider Dateien
- `Easy-VNA-X.Y-Bibliotheksquellen.zip` (Quelltext zu Qt und PySide)
