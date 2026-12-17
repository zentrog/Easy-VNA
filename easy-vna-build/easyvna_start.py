"""Startdatei fuer die Windows-Fassung von Easy-VNA PC.

Easy-VNA.exe --selbsttest ordner   prueft ohne Fenster: Oberflaeche, Geraet, Messung
"""
import multiprocessing
import sys
import traceback
from pathlib import Path


def selftest(out):
    from PySide6 import QtWidgets
    from easyvna import app, core

    lines = []
    try:
        qt = QtWidgets.QApplication(sys.argv[:1] + ["-platform", "offscreen"])
        core.load_bands()
        window = app.Main()
        window.resize(1400, 860)
        window.show()
        window.show_page(len(window.pages) - 1)
        qt.processEvents()
        window.grab().save(str(out / "selbsttest.png"))
        lines.append(f"Seiten {len(window.pages)}, Kalibrierung {window.cal.valid}")
        d = core.Device()
        d.connect()
        f, s11, _s21 = core.sweep(d, 3.5e6, 3.8e6, 101)
        lines.append(f"Geraet {d.port}, Akku {d.battery():.2f} V, {len(f)} Punkte")
        d.close()
        lines.append("OK")
    except Exception:
        lines.append(traceback.format_exc())
    (out / "selbsttest.txt").write_text("\n".join(lines), encoding="utf-8")


multiprocessing.freeze_support()
if len(sys.argv) == 3 and sys.argv[1] == "--selbsttest":
    selftest(Path(sys.argv[2]))
else:
    from easyvna.app import main

    main()
