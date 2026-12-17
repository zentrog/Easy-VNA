"""Bereitet einen frischen PyInstaller-onedir-Build für Windows vor.

Aufruf: python paket_windows.py <Pfad zum frisch gebauten Easy-VNA-Ordner>
Der Microsoft-v14-x64-Runtime wird auf dem Zielrechner installiert benötigt.
"""
import hashlib
import re
import sys
from pathlib import Path

import pefile

root = Path(sys.argv[1]).resolve()
if root.name != "Easy-VNA" or not (root / "Easy-VNA.exe").is_file() or not (root / "_internal").is_dir():
    raise SystemExit("Kein gültiger Easy-VNA-onedir-Build.")

files = [p for p in root.rglob("*") if p.is_file()]
pdf = {p for p in files if p.name.lower() in {"qt6pdf.dll", "qpdf.dll"}}
if len(pdf) != 2:
    raise SystemExit("Erwartete Qt-PDF-Dateien fehlen oder sind mehrfach vorhanden.")
runtime = {p for p in files if re.fullmatch(
    r"(?:vcruntime\d+(?:_\d+)?|msvcp\d+(?:_\d+)?|ucrtbase|msvcp\d+-[0-9a-f]+)\.dll",
    p.name.lower())}
removed = pdf | runtime
changes = []
hashed = {p.name.lower() for p in runtime if re.fullmatch(r"msvcp\d+-[0-9a-f]+\.dll", p.name.lower())}
for p in files:
    if p in removed or p.suffix.lower() not in {".dll", ".pyd", ".exe"}:
        continue
    pe = pefile.PE(str(p), fast_load=True)
    pe.parse_data_directories(directories=[1, 13])
    patches = []
    for attr in ("DIRECTORY_ENTRY_IMPORT", "DIRECTORY_ENTRY_DELAY_IMPORT"):
        for item in getattr(pe, attr, []):
            name = item.dll.decode("ascii").lower()
            if name in {"qt6pdf.dll"}:
                raise SystemExit(f"Qt PDF wird noch benötigt: {p}")
            if name in hashed:
                if attr != "DIRECTORY_ENTRY_IMPORT":
                    raise SystemExit(f"Nicht unterstützter Delay-Import: {p}")
                security = pe.OPTIONAL_HEADER.DATA_DIRECTORY[4]
                if security.Size:
                    raise SystemExit(f"Signierte Datei wird nicht verändert: {p}")
                patches.append((pe.get_offset_from_rva(item.struct.Name), item.dll))
    pe.close()
    if patches:
        data = bytearray(p.read_bytes())
        before = hashlib.sha256(data).hexdigest()
        for offset, old in patches:
            new = b"MSVCP140.dll"
            if data[offset:offset + len(old)] != old or len(new) > len(old):
                raise SystemExit("Unerwarteter Importname.")
            data[offset:offset + len(old)] = new.ljust(len(old), b"\0")
        changes.append(f"{p.relative_to(root)} SHA256 vorher {before} nach {hashlib.sha256(data).hexdigest()}")
        p.write_bytes(data)

for p in sorted(removed):
    changes.append("Entfernt: " + str(p.relative_to(root)))
    p.unlink()
(root / "Paket-Abhaengigkeiten.txt").write_text(
    "Voraussetzung: aktuelle Microsoft Visual C++ v14 Redistributable x64.\n"
    "Bezugsquelle: https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist\n"
    "Microsoft-Laufzeitdateien werden nicht mitgeliefert.\n"
    "Qt-PDF-Plugin und Qt6Pdf wurden aus dem Paket entfernt.\n"
    "NumPy-Importnamen der gebündelten MSVCP140-Datei wurden auf den Systemnamen geändert.\n\n"
    + "\n".join(changes) + "\n", encoding="utf-8")
