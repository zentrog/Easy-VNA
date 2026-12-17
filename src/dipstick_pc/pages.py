"""Seiten Geraet, Aussehen und Erklaerungen."""

import time

from PySide6 import QtGui, QtWidgets

from . import texts
from .theme import PRESETS, ROLES, T
from .widgets import Para, button, card, label, spin


def _scroll(page):
    page.setWidgetResizable(True)
    page.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
    inner = QtWidgets.QWidget()
    page.setWidget(inner)
    box = QtWidgets.QVBoxLayout(inner)
    box.setContentsMargins(24, 18, 24, 18)
    box.setSpacing(14)
    box.setSizeConstraint(QtWidgets.QLayout.SizeConstraint.SetMinimumSize)
    return box


class HelpPage(QtWidgets.QScrollArea):
    def __init__(self):
        super().__init__()
        box = _scroll(self)
        box.addWidget(label("Verstehen", "title"))
        for head, text in texts.BASICS:
            frame, cl = card(head)
            for line in text.split("\n"):  # je Zeile ein Feld, sonst schneidet Qt lange Bloecke ab
                if line:
                    cl.addWidget(Para(line))
                else:
                    cl.addSpacing(10)
            box.addWidget(frame)
        box.addStretch()


class LookPage(QtWidgets.QScrollArea):
    def __init__(self, app):
        super().__init__()
        self.app = app
        box = _scroll(self)
        box.addWidget(label("Aussehen", "title"))
        frame, cl = card("Farbvorlagen")
        row = QtWidgets.QHBoxLayout()
        for name in PRESETS:
            row.addWidget(button(name, lambda name=name: self.preset(name)))
        row.addStretch()
        cl.addLayout(row)
        box.addWidget(frame)
        frame, cl = card("Eigene Farben")
        cl.addWidget(label("Auf ein Farbfeld klicken und eine Farbe aussuchen. Sie gilt sofort und bleibt "
                           "gespeichert.", "dim", wrap=True))
        grid = QtWidgets.QGridLayout()
        self.swatches = {}
        for i, (role, name) in enumerate(ROLES):
            b = button("", lambda role=role: self.pick(role))
            b.setFixedSize(60, 30)
            self.swatches[role] = b
            grid.addWidget(b, i // 2, (i % 2) * 2)
            grid.addWidget(label(name), i // 2, (i % 2) * 2 + 1)
        grid.setColumnStretch(4, 1)
        cl.addLayout(grid)
        box.addWidget(frame)
        frame, cl = card("Schriftgröße")
        row = QtWidgets.QHBoxLayout()
        self.size = spin(9, 18, T.size, " pt", 0, "Größe der Schrift im ganzen Programm")
        self.size.valueChanged.connect(self.resize_font)
        row.addWidget(self.size)
        row.addStretch()
        cl.addLayout(row)
        box.addWidget(frame)
        box.addStretch()
        self.paint_swatches()

    def paint_swatches(self):
        for role, b in self.swatches.items():
            b.setStyleSheet(f"background:{getattr(T, role)}; border:2px solid {T.text}; border-radius:6px;")

    def preset(self, name):
        T.use(name)
        self.changed()

    def pick(self, role):
        c = QtWidgets.QColorDialog.getColor(QtGui.QColor(getattr(T, role)), self, "Farbe wählen")
        if c.isValid():
            setattr(T, role, c.name())
            self.changed()

    def resize_font(self, v):
        T.size = int(v)
        self.changed()

    def changed(self):
        T.save()
        self.paint_swatches()
        self.app.apply_theme()


class DevicePage(QtWidgets.QScrollArea):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self.image = None
        box = _scroll(self)
        box.addWidget(label("Gerät", "title"))
        frame, cl = card("Zustand")
        self.info = label("Noch nicht abgefragt.", "lead", wrap=True)
        cl.addWidget(self.info)
        row = QtWidgets.QHBoxLayout()
        row.addWidget(button("Gerät abfragen", self.query))
        row.addWidget(button("Neu verbinden", app.connect_device))
        row.addStretch()
        cl.addLayout(row)
        box.addWidget(frame)
        frame, cl = card("Sendeleistung des Messsignals")
        cl.addWidget(Para("Wirkt nur oberhalb von 140 MHz. Höhere Leistung gibt ruhigere Kurven bei Filtern mit "
                          "starker Sperrung. Für empfindliche Prüflinge eine niedrige Stufe wählen. Gilt, bis "
                          "das Gerät ausgeschaltet wird."))
        row = QtWidgets.QHBoxLayout()
        self.power = QtWidgets.QComboBox()
        self.power.addItems(["Stufe 1 (schwach)", "Stufe 2", "Stufe 3", "Stufe 4 (stark)"])
        self.power.setCurrentIndex(3)
        row.addWidget(self.power)
        row.addWidget(button("Einstellen", self.set_power))
        row.addStretch()
        cl.addLayout(row)
        box.addWidget(frame)
        frame, cl = card("Bildschirm des Geräts")
        row = QtWidgets.QHBoxLayout()
        row.addWidget(button("Bildschirm abholen", self.screenshot))
        row.addWidget(button("Bild speichern", self.save))
        row.addStretch()
        cl.addLayout(row)
        self.screen = QtWidgets.QLabel()
        cl.addWidget(self.screen)
        box.addWidget(frame)
        box.addStretch()

    def query(self):
        def work(job):
            v = self.app.device.vna
            return f"{v.read_vbat()}", f"{v.version}"

        def done(r):
            if r:
                self.info.setText(f"LiteVNA 64 an {self.app.device.port}\nAkkuspannung: {r[0].replace('.', ',')} Volt "
                                  f"(voll etwa 4,2 Volt, leer etwa 3,3 Volt)\nFirmware-Kennung: {r[1]}")

        self.app.run(work, done)

    def set_power(self):
        value = self.power.currentIndex()
        self.app.run(lambda job: self.app.device.vna._set_register(0x42, value, 1), lambda _r: None)

    def screenshot(self):
        def work(job):
            v = self.app.device.vna
            old = v.serial.timeout
            v.serial.timeout = 8
            try:
                return v._get_screenshot()
            finally:
                v.serial.timeout = old

        def done(shot):
            if shot is None:
                return
            raw = shot.get_rgb888_data()
            img = QtGui.QImage(raw, shot.width, shot.height, shot.width * 3, QtGui.QImage.Format.Format_RGB888)
            self.image = img.copy()
            self.screen.setPixmap(QtGui.QPixmap.fromImage(self.image))

        self.app.run(work, done)

    def save(self):
        if self.image is None:
            return
        name = f"Geraetebild_{time.strftime('%Y-%m-%d_%H-%M-%S')}.png"
        path, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Bild speichern", name, "Bild (*.png)")
        if path:
            self.image.save(path)
