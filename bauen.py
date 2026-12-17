"""Baut Easy-VNA: Firmware, Windows-Programm, Installationsprogramm und Pruefsummen.

    .venv\\Scripts\\python.exe bauen.py              alles bauen, Ergebnis in ausgabe\\
    .venv\\Scripts\\python.exe bauen.py firmware     nur die Firmware
    .venv\\Scripts\\python.exe bauen.py flash COM13  Firmware bauen, Trockenlauf, nach Rueckfrage flashen
"""
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FW = ROOT / "firmware" / "LITEVNA64"
BUILD = ROOT / "pc" / "easy-vna-build"
OUT = ROOT / "ausgabe"
TOOLCHAIN = r"C:\Program Files (x86)\Arm GNU Toolchain arm-none-eabi\14.2 rel1\bin"
BASH = r"C:\Program Files\Git\bin\bash.exe"
ISCC = Path(os.environ["LOCALAPPDATA"]) / "Programs" / "Inno Setup 6" / "ISCC.exe"


def run(*args, **kw):
    subprocess.run([str(a) for a in args], check=True, **kw)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def firmware():
    env = dict(os.environ, DT_LANG="de", PATH=TOOLCHAIN + os.pathsep + os.environ["PATH"])
    shutil.rmtree(FW / "build", ignore_errors=True)
    run(BASH, "compile.sh", cwd=FW, env=env)
    (binfile,) = (FW / "build").glob("EasyVNA_LiteVNA64-V*-DE.bin")
    OUT.mkdir(exist_ok=True)
    print("Firmware:", binfile.name, sha(binfile))
    return binfile


def program(binfile):
    version = next(line.split('"')[1] for line in (ROOT / "pc/src/easyvna/meta.py").read_text("utf-8").splitlines()
                   if line.startswith("VERSION"))
    for d in ("dist", "build", f"stage-{version}", "ausgabe", "firmware", "art"):
        shutil.rmtree(BUILD / d, ignore_errors=True)
    (BUILD / "firmware").mkdir()
    shutil.copy2(binfile, BUILD / "firmware")
    (BUILD / "firmware" / "SHA256SUMS.txt").write_text(f"{sha(binfile)}  {binfile.name}\n", "ascii")
    run(sys.executable, "grafik.py", cwd=BUILD)
    run(sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--windowed", "--name", "Easy-VNA",
        "--icon", "art/easyvna.ico",
        "--version-file", "version.txt", "--paths", "../src", "--add-data", "firmware;firmware",
        "easyvna_start.py", cwd=BUILD)
    run(sys.executable, "paket_windows.py", "dist/Easy-VNA", cwd=BUILD)
    stage = BUILD / f"stage-{version}"
    shutil.copytree(BUILD / "dist" / "Easy-VNA", stage)
    shutil.copytree(ROOT / "lizenzen", stage / "lizenzen")
    shutil.copy2(BUILD / "art" / "easyvna.ico", stage / "zeichen.ico")
    shutil.copy2(ROOT / "LIZENZEN.md", stage / "Easy-VNA-LIZENZEN.md")
    shutil.copy2(ROOT / "HERKUNFT.md", stage / "HERKUNFT-UND-LIZENZEN.md")
    run(ISCC, "/Qp", f"/DStage={stage.name}", "easyvna.iss", cwd=BUILD)

    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    files = [BUILD / "ausgabe" / f"Easy-VNA-Setup-{version}.exe", binfile]
    for f in files:
        shutil.copy2(f, OUT)
    (OUT / "SHA256SUMS.txt").write_text("".join(f"{sha(f)}  {f.name}\n" for f in files), "ascii")
    shutil.copy2(ROOT / "bibliotheksquellen" / "Easy-VNA-Bibliotheksquellen.zip",
                 OUT / f"Easy-VNA-{version}-Bibliotheksquellen.zip")
    for f in sorted(OUT.iterdir()):
        print(f.name, f.stat().st_size)


def flash(binfile, port):
    tool = FW / "lv_flash.py"
    run(sys.executable, tool, "flash", "--port", port, "--file", binfile, "--dry-run")
    if input(f"Auf {port} wirklich flashen? (ja/nein) ") == "ja":
        run(sys.executable, tool, "flash", "--port", port, "--file", binfile)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "alles"
    if what == "alles":
        program(firmware())
    elif what == "firmware":
        firmware()
    elif what == "flash" and len(sys.argv) == 3:
        flash(firmware(), sys.argv[2])
    else:
        sys.exit(__doc__)
