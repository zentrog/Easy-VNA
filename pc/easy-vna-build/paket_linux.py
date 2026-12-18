"""Baut das Linux-Paket von SimpleVNA PC (x86_64), auf einem Linux-Rechner auszufuehren.

Aufruf:  python paket_linux.py <Firmware.bin>
Neben der Firmware muss ihre SHA256SUMS.txt liegen. Ergebnis: ausgabe/SimpleVNA-<Version>-Linux-x86_64.tar.gz
Wie unter Windows werden nur Qt Base, Qt SVG und PySide6 mitgeliefert, ohne GTK-Anbindung.
"""
import hashlib
import os
import platform
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

BUILD = Path(__file__).resolve().parent
ROOT = BUILD.parents[1]
DROP = ("libQt6Pdf", "libQt6VirtualKeyboard", "libQt6Qml", "libQt6Quick", "libqpdf", "libqwebp", "libqtiff",
        "libqicns", "libqtga", "libqwbmp",
        "libqgtk3", "libgtk-3", "libgdk-3", "libatk-")  # GTK-Thema: SimpleVNA nutzt Fusion


def run(*args, **kw):
    subprocess.run([str(a) for a in args], check=True, cwd=BUILD, **kw)


def main(binfile):
    binfile = Path(binfile).resolve()
    sums = binfile.with_name("SHA256SUMS.txt").read_text("utf-8")
    want = next(p[0] for p in (line.split() for line in sums.splitlines()) if len(p) == 2 and p[1].lstrip("*") == binfile.name)
    if hashlib.sha256(binfile.read_bytes()).hexdigest() != want:
        raise SystemExit("Pruefsumme der Firmware stimmt nicht.")
    version = next(line.split('"')[1] for line in (ROOT / "pc/src/easyvna/meta.py").read_text("utf-8").splitlines()
                   if line.startswith("VERSION"))
    for d in ("dist", "build", "firmware", "art", f"stage-linux-{version}"):
        shutil.rmtree(BUILD / d, ignore_errors=True)
    (BUILD / "firmware").mkdir()
    shutil.copy2(binfile, BUILD / "firmware")
    (BUILD / "firmware" / "SHA256SUMS.txt").write_text(f"{want}  {binfile.name}\n", "ascii")
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen")
    run(sys.executable, "grafik.py", env=env)
    run(sys.executable, "-c", "import sys; sys.path.insert(0, '../src'); from PySide6 import QtWidgets; "
        "app = QtWidgets.QApplication([]); from easyvna import logo; "
        "logo.icon().pixmap(256, 256).save('art/easyvna.png')", env=env)
    run(sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--windowed", "--name", "SimpleVNA",
        "--paths", "../src", "--add-data", "firmware:firmware", "easyvna_start.py")
    app = BUILD / "dist" / "SimpleVNA"
    removed = [p for p in app.rglob("*") if p.is_file() and p.name.startswith(DROP)]
    removed += [p for p in app.rglob("*.qm") if p.name != "qtbase_de.qm"]
    for p in removed:
        p.unlink()
    print(f"{len(removed)} Dateien weggelassen", flush=True)
    test = BUILD / "build" / "pakettest"
    test.mkdir(parents=True, exist_ok=True)
    run(app / "SimpleVNA", "--pakettest", test, env=env)
    print((test / "pakettest.txt").read_text("utf-8"), flush=True)

    stage = BUILD / f"stage-linux-{version}"
    shutil.copytree(app, stage / "SimpleVNA")
    for f in ("installieren.sh", "60-easyvna.rules"):
        shutil.copy2(BUILD / "linux" / f, stage / "SimpleVNA" / f)
    (stage / "SimpleVNA" / "installieren.sh").chmod(0o755)  # Git unter Windows merkt sich das nicht
    shutil.copy2(BUILD / "art" / "easyvna.png", stage / "SimpleVNA" / "easyvna.png")
    shutil.copytree(ROOT / "lizenzen", stage / "SimpleVNA" / "lizenzen")
    shutil.copy2(ROOT / "LIZENZEN.md", stage / "SimpleVNA" / "SimpleVNA-LIZENZEN.md")
    shutil.copy2(ROOT / "HERKUNFT.md", stage / "SimpleVNA" / "HERKUNFT-UND-LIZENZEN.md")
    out = BUILD / "ausgabe"
    out.mkdir(exist_ok=True)
    target = out / f"SimpleVNA-{version}-Linux-{platform.machine()}.tar.gz"
    with tarfile.open(target, "w:gz") as tar:
        tar.add(stage / "SimpleVNA", arcname="SimpleVNA")
    print(target.name, target.stat().st_size)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
