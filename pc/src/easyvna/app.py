"""SimpleVNA PC - Antenne, Kabel, Filter messen, ohne VNA-Vorwissen."""

import ctypes
import json
import sys
import threading
import time

import numpy as np
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import Qt

from . import advice, chrome, core, logo, meta, texts, update
from .baupage import BauPage
from .expert import ExpertPage
from .guidepage import GuidePage
from .pages import AboutPage, DevicePage, HelpPage, LookPage
from . import feedback, tone
from .updatepage import UpdatePage
from .widgets import button, label, text_window
from .charts import Chart
from .theme import T
from .core import fmt_freq, num

class Wiring(QtWidgets.QWidget):
    """Bild: was wird wo angeschlossen."""

    def __init__(self, port1, port2=""):
        super().__init__()
        self.port1, self.port2 = port1, port2
        self.setFixedHeight(96 if port2 else 64)

    def set(self, port1, port2=""):
        self.port1, self.port2 = port1, port2
        self.setFixedHeight(96 if port2 else 64)
        self.update()

    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        h = self.height() - 4

        def box(rect, text, color):
            p.setPen(QtGui.QPen(QtGui.QColor(color), 2))
            p.setBrush(QtGui.QColor(T.panel))
            p.drawRoundedRect(rect, 8, 8)
            p.setPen(QtGui.QColor(T.text))
            p.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)

        box(QtCore.QRectF(2, 2, 110, h), "LiteVNA", T.accent)
        for n, (name, what) in enumerate((("PORT 1", self.port1), ("PORT 2", self.port2))):
            if not what:
                continue
            y = 26 if n == 0 else 70
            p.setPen(QtGui.QPen(QtGui.QColor(T.accent if n == 0 else T.blue), 3))
            p.drawLine(112, y, 300, y)
            p.setPen(QtGui.QColor(T.dim))
            p.drawText(122, y - 6, name)
            w = p.fontMetrics().horizontalAdvance(what) + 30
            box(QtCore.QRectF(300, y - 17, w, 34), what, T.accent if n == 0 else T.blue)


class Result(QtWidgets.QScrollArea):
    """Urteil in gross, darunter Erklaerung, Schritte und Werte."""

    def __init__(self, intro):
        super().__init__()
        self.setObjectName("card")
        self.setFixedWidth(430)
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.intro = intro
        inner = QtWidgets.QWidget()
        self.setWidget(inner)
        box = QtWidgets.QVBoxLayout(inner)
        box.setContentsMargins(18, 16, 18, 16)
        box.setSpacing(10)
        self.verdict = label(wrap=True)
        self.grid = QtWidgets.QVBoxLayout()
        self.grid.setSpacing(2)
        self.hint = label(wrap=True)
        self.steps = QtWidgets.QVBoxLayout()
        self.steps.setSpacing(8)
        box.addWidget(self.verdict)
        box.addWidget(self.hint)
        box.addLayout(self.steps)
        box.addLayout(self.grid)
        box.addStretch()
        self.reset()

    @staticmethod
    def empty_layout(layout):
        while layout.count():
            w = layout.takeAt(0).widget()
            w.hide()
            w.deleteLater()

    def show_result(self, verdict, level, rows, hint, steps=()):
        self.verdict.setText(verdict)
        self.level = level
        self.verdict.setStyleSheet(f"font-size:{T.size + 7}pt; font-weight:700; color:{T.level(level)};")
        self.empty_layout(self.grid)
        self.empty_layout(self.steps)
        if steps:
            title = label("Das kannst du tun", "section")
            self.steps.addWidget(title)
            for n, text in enumerate(steps, 1):
                self.steps.addWidget(label(f"{n}.  {text}", wrap=True))
        for name, value in rows:
            head = label(name, "dim")
            val = label(value, "lead", wrap=True)
            self.grid.addWidget(head)
            self.grid.addWidget(val)
        self.hint.setText(hint)

    def reset(self):
        self.show_result("So gehts", 0, [], self.intro)


class Page(QtWidgets.QWidget):
    """Gemeinsamer Aufbau: Titel, Anleitung, Auswahl, Diagramm, Ergebnis, Knoepfe."""

    title = ""
    steps = ""
    intro = ""
    ports = ("",)

    def __init__(self, app):
        super().__init__()
        self.app = app
        self.data = None
        outer = QtWidgets.QVBoxLayout(self)
        outer.setContentsMargins(24, 18, 24, 18)
        outer.setSpacing(12)
        head = QtWidgets.QHBoxLayout()
        head.addWidget(label(self.title, "title"))
        head.addStretch()
        head.addWidget(button("Was passiert hier?", lambda: app.explain(self.key)))
        outer.addLayout(head)
        outer.addWidget(label(self.steps, "dim", wrap=True))
        self.wiring = Wiring(*self.ports)
        outer.addWidget(self.wiring)
        self.options = QtWidgets.QVBoxLayout()
        outer.addLayout(self.options)
        self.note = label(wrap=True)
        outer.addWidget(self.note)
        mid = QtWidgets.QHBoxLayout()
        self.chart = Chart()
        self.result = Result(self.intro)
        card = QtWidgets.QFrame()
        card.setObjectName("card")
        cl = QtWidgets.QVBoxLayout(card)
        self.views = QtWidgets.QHBoxLayout()
        cl.addLayout(self.views)
        cl.addWidget(self.chart, 1)
        mid.addWidget(card, 1)
        mid.addWidget(self.result)
        outer.addLayout(mid, 1)
        self.bar = QtWidgets.QProgressBar()
        self.bar.setTextVisible(False)
        self.bar.setRange(0, 1000)
        outer.addWidget(self.bar)
        row = QtWidgets.QHBoxLayout()
        self.go = button("Messen", self.toggle_once, "go")
        self.live = button("Dauerhaft messen", self.toggle_live, checkable=True)
        self.btn_image = button("Bild speichern", self.save_image)
        self.btn_file = button("Messdaten speichern", self.save_data)
        row.addWidget(self.go)
        row.addWidget(self.live)
        row.addStretch()
        row.addWidget(self.btn_image)
        row.addWidget(self.btn_file)
        outer.addLayout(row)
        self.btn_image.setEnabled(False)
        self.btn_file.setEnabled(False)

    def chips(self, names, slot, layout=None, current=0):
        row = QtWidgets.QHBoxLayout()
        row.setSpacing(6)
        group = QtWidgets.QButtonGroup(self)
        for i, name in enumerate(names):
            b = button(name, lambda i=i: slot(i), checkable=True)
            b.setChecked(i == current)
            group.addButton(b)
            row.addWidget(b)
        row.addStretch()
        (layout if layout is not None else self.options).addLayout(row)
        return group

    def range_row(self, lo, hi):
        w = QtWidgets.QWidget()
        row = QtWidgets.QHBoxLayout(w)
        row.setContentsMargins(0, 0, 0, 0)
        boxes = []
        for text, value in (("Von", lo), ("bis", hi)):
            sp = QtWidgets.QDoubleSpinBox()
            sp.setRange(0.5, 6300)
            sp.setButtonSymbols(QtWidgets.QAbstractSpinBox.ButtonSymbols.NoButtons)
            sp.setDecimals(3)
            sp.setSuffix(" MHz")
            sp.setValue(value)
            row.addWidget(label(text))
            row.addWidget(sp)
            boxes.append(sp)
        row.addStretch()
        self.options.addWidget(w)
        return w, boxes

    # --- Ablauf ---------------------------------------------------------
    def plan(self):
        """(Start Hz, Stopp Hz, Punkte)"""
        raise NotImplementedError

    def toggle_once(self):
        if self.app.busy():
            self.app.cancel()
        else:
            self.measure()

    def toggle_live(self):
        if self.live.isChecked():
            if not self.app.busy():
                self.measure()
        else:
            self.app.cancel()

    def measure(self):
        start, stop, points = self.plan()
        if stop <= start:
            self.note.setText("Die obere Frequenz muss über der unteren liegen.")
            self.live.setChecked(False)
            return
        cal = self.app.cal
        if not cal.covers(start, stop):
            self.note.setText("⚠ Für diesen Bereich ist nicht kalibriert – die Werte sind nur grobe Anhaltspunkte. "
                              "Links auf „Kalibrieren“ gehen.")
        else:
            self.note.setText("")
        self.note.setStyleSheet(f"color:{T.warn};")
        self.go.setText("Abbrechen")
        self.app.device.doubt = 0

        def work(job):
            def partial(f, a, b):
                k = len(a)
                if cal.covers(start, stop):
                    a, b = cal.apply(f[:k], a, b)
                job.part.emit((f, a, b))

            got = core.sweep(self.app.device, start, stop, points, job.progress, job.cancelled, partial)
            if got is None:
                return None
            f, s11, s21 = got
            if cal.covers(start, stop):
                s11, s21 = cal.apply(f, s11, s21)
            return f, s11, s21

        self.app.run(work, self.finished, self.bar, self.failed, self.preview)

    def preview(self, f, a, b):
        """Kurve waehrend der Messung mitzeichnen; noch offene Punkte kommen von der letzten Messung."""
        full_a, full_b = np.full(len(f), np.nan + 0j), np.full(len(f), np.nan + 0j)
        if self.data is not None and np.array_equal(self.data[0], f):
            full_a, full_b = self.data[1].copy(), self.data[2].copy()
        full_a[:len(a)], full_b[:len(b)] = a, b
        self.live_chart(f, full_a, full_b)
        self.chart.cursor = float(f[len(a) - 1]) if len(a) < len(f) else None
        self.chart.update()

    def live_chart(self, f, s11, s21):
        """Nur das Diagramm; Seiten ohne laufende Kurve lassen das leer."""

    def finished(self, data):
        self.go.setText("Messen")
        self.chart.cursor = None
        if data is None and self.data is not None:
            self.redraw()
        if data is not None:
            self.data = data
            self.redraw()
            if self.app.device.doubt:
                self.note.setText(core.doubt_text(self.app.device.doubt, self.app.device.doubt_freqs))
            self.btn_image.setEnabled(True)
            self.btn_file.setEnabled(True)
            if self.live.isChecked() and self.isVisible():
                QtCore.QTimer.singleShot(10, lambda: self.live.isChecked() and not self.app.busy() and self.measure())
                return
        self.live.setChecked(False)

    def failed(self):
        self.go.setText("Messen")
        self.live.setChecked(False)

    def redraw(self):
        raise NotImplementedError

    def reset(self):
        self.data = None
        self.chart.clear()
        self.result.reset()
        self.note.setText("")
        self.btn_image.setEnabled(False)
        self.btn_file.setEnabled(False)

    # --- Speichern ------------------------------------------------------
    def save_image(self):
        name = f"Messung_{time.strftime('%Y-%m-%d_%H-%M-%S')}.png"
        path, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Bild speichern", name, "PNG-Bild (*.png);;JPG-Bild (*.jpg *.jpeg)")
        if path:
            self.grab().save(path)

    def save_data(self):
        two = isinstance(self, FilterPage)
        ext = "s2p" if two else "s1p"
        name = f"Messung_{time.strftime('%Y-%m-%d_%H-%M-%S')}.{ext}"
        path, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Messdaten speichern", name, f"Touchstone (*.{ext})")
        if path:
            f, s11, s21 = self.data
            core.touchstone(path, f, s11, s21 if two else None)


class AntennaPage(Page):
    key = "antenne"
    title = "Antenne abgleichen"
    steps = (
             "1.  Funkgerät vom Antennenkabel abziehen. Niemals senden, solange das Messgerät dran ist.\n"
             "2.  Das Antennenkabel an PORT 1 des Messgeräts schrauben (das ist der Anschluss, der auch beim Kalibrieren benutzt wurde).\n"
             "3.  Dein Band anklicken, deine Antennenart wählen und unten auf „Messen“ drücken.\n"
             )
    ports = ("Antennenkabel → Antenne",)
    intro = ("Wähle dein Band und drücke „Messen“. Danach steht hier in ganzen Sätzen, ob du senden kannst, "
             "auf welcher Frequenz die Antenne am besten arbeitet und ob du sie länger oder kürzer machen "
             "musst.\n\nDas Stehwellenverhältnis (SWR) sagt, wie gut die Antenne passt: 1 ist ideal, bis 2 "
             "ist gut, ab 3 solltest du nicht mit voller Leistung senden.")

    def __init__(self, app):
        super().__init__(app)
        self.band = 0
        self.view = 0
        self.memory = None
        names = [b[0] for b in core.BANDS] + ["Frei"]
        self.chips(names[:9], self.set_band)
        self.group2 = self.chips(names[9:], lambda i: self.set_band(i + 9), current=-1)
        self.group1 = self.options.itemAt(0).layout().itemAt(0).widget().group()
        self.group1.setExclusive(True)
        self.free, self.boxes = self.range_row(1.0, 60.0)
        self.free.hide()
        row = QtWidgets.QHBoxLayout()
        self.kind = QtWidgets.QComboBox()
        self.kind.addItems(list(advice.ANTENNAS))
        self.goal = QtWidgets.QDoubleSpinBox()
        self.goal.setRange(0, 6300)
        self.goal.setDecimals(3)
        self.goal.setSuffix(" MHz")
        self.goal.setSpecialValueText("Bandmitte")
        self.length = QtWidgets.QDoubleSpinBox()
        self.goal.setButtonSymbols(QtWidgets.QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.length.setButtonSymbols(QtWidgets.QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.length.setRange(0, 200)
        self.length.setDecimals(2)
        self.length.setSuffix(" m")
        self.length.setSpecialValueText("unbekannt")
        for text, widget in (("Antennenart", self.kind), ("Wunschfrequenz", self.goal),
                             ("Heutige Länge (gesamt)", self.length)):
            if widget is self.length:
                row.addStretch()
                self.options.addLayout(row)
                row = QtWidgets.QHBoxLayout()
            row.addWidget(label(text))
            row.addWidget(widget)
            row.addSpacing(16)
        row.addStretch()
        self.options.addLayout(row)
        for changed in (self.kind.currentIndexChanged, self.goal.valueChanged, self.length.valueChanged):
            changed.connect(lambda _=0: self.data and not self.tone_on and self.redraw())
        self.keep = button("Kurve merken", self.remember, checkable=True)
        self.views.addWidget(self.keep)
        self.chips(["SWR", "Rückflussdämpfung", "Impedanz"], self.set_view, self.views)
        self.tone_on = False
        self.tone = button("♪ Abstimmen mit Piepton", self.toggle_tone, checkable=True)
        self.tone.setToolTip("Der PC piept: je höher der Ton, desto besser das SWR auf deiner Wunschfrequenz.")
        self.tone.setVisible(tone.available())
        row.insertWidget(row.count() - 1, self.tone)  # oben, damit man ihn ohne Scrollen sieht
        self.all = button("Alle Bänder prüfen", self.all_bands)
        self.layout().itemAt(self.layout().count() - 1).layout().insertWidget(2, self.all)

    # --- Abstimmen nach Gehoer ------------------------------------------
    def target(self):
        """Frequenz in Hz, auf der abgestimmt wird: Wunschfrequenz, sonst Mitte."""
        if self.goal.value():
            return self.goal.value() * 1e6
        lo, hi = self.limits() or (self.boxes[0].value() * 1e6, self.boxes[1].value() * 1e6)
        return (lo + hi) / 2

    def toggle_tone(self):
        if not self.tone.isChecked():
            self.stop_tone()
            return
        if self.app.busy():
            self.tone.setChecked(False)
            self.note.setText("Es läuft noch eine Messung. Bitte erst beenden.")
            return
        self.tone_on = True
        target = self.target()
        calibrated = self.app.cal.covers(target * 0.999, target * 1.001)
        self.note.setText("" if calibrated else "⚠ Hier ist nicht kalibriert – der Ton zeigt nur grob die Richtung.")
        self.note.setStyleSheet(f"color:{T.warn};")
        self.tone.setText("■ Ton beenden")
        self.result.show_result("Ton läuft …", 0, [], f"Gemessen wird nur auf {num(target / 1e6, 3)} MHz. "
                                "Je höher der Ton, desto besser.\n\nSo kannst du an der Antenne schrauben, ohne auf "
                                "den Bildschirm zu schauen. Eine andere Frequenz stellst du oben unter "
                                "„Wunschfrequenz“ ein.")
        self.tone_step()

    def tone_step(self):
        if not self.tone_on:
            return
        target = self.target()  # neu lesen: die Wunschfrequenz darf sich aendern

        def work(job):
            got = core.sweep(self.app.device, target * 0.999, target * 1.001, 5, None, job.cancelled)
            if got is None:
                return None
            f, s11, s21 = got
            if self.app.cal.covers(f[0], f[-1]):
                s11, s21 = self.app.cal.apply(f, s11, s21)
            return float(core.swr(s11[2]))

        def done(s):
            if s is None or not self.tone_on:
                self.stop_tone()
                return
            self.result.verdict.setText(f"SWR {core.swr_text(s)}")
            self.result.verdict.setStyleSheet(f"font-size:{T.size + 24}pt; font-weight:800; "
                                              f"color:{T.level(0 if s <= 2 else 1 if s <= 3 else 2)};")
            tone.beep(s)
            QtCore.QTimer.singleShot(250, self.tone_step)

        self.app.run(work, done, None, self.stop_tone)

    def stop_tone(self):
        if self.tone_on:
            self.tone_on = False
            self.app.cancel()
            self.result.reset()
            self.note.setText("")
            if self.data is not None:
                self.redraw()
        self.tone.setChecked(False)
        self.tone.setText("♪ Abstimmen mit Piepton")

    def after_tone(self, action):
        """Ton beenden und danach weitermachen, sobald das Geraet frei ist."""
        self.stop_tone()

        def wait():
            if self.app.busy():
                QtCore.QTimer.singleShot(50, wait)
            else:
                action()

        wait()

    def toggle_once(self):
        if self.tone_on:
            self.after_tone(self.measure)
        else:
            super().toggle_once()

    def toggle_live(self):
        if self.tone_on:
            self.after_tone(super().toggle_live)
        else:
            super().toggle_live()

    def hideEvent(self, e):
        self.stop_tone()
        super().hideEvent(e)

    def all_bands(self):
        if self.tone_on:
            self.after_tone(self.all_bands)
            return
        if self.app.busy():
            return
        cal = self.app.cal
        self.all.setEnabled(False)

        def work(job):
            out = []
            bands = [b for b in core.BANDS if b[0] != "CB 1–80"]
            for n, (name, lo, hi, _w) in enumerate(bands):
                got = core.sweep(self.app.device, lo * 1e6, hi * 1e6, 51, None, job.cancelled)
                if got is None:
                    return None
                f, a, b = got
                ok = cal.covers(f[0], f[-1])
                if ok:
                    a, b = cal.apply(f, a, b)
                s = core.swr(a)
                out.append((name, float(s.min()), float(s.max()), ok))
                job.progress((n + 1) / len(bands))
            return out

        def done(rows):
            self.all.setEnabled(True)
            if not rows:
                return
            good = [r[0] for r in rows if r[2] <= 2]
            part = [r[0] for r in rows if r[1] <= 2 < r[2]]
            tuner = [r[0] for r in rows if 2 < r[1] <= 3]
            text = ("Im ganzen Band gut: " + (", ".join(good) or "keines") + "\nIn einem Teil gut: "
                    + (", ".join(part) or "keines") + "\nNur mit Antennentuner: " + (", ".join(tuner) or "keines"))
            table = [(name + ("" if ok else " (nicht kalibriert)"),
                      f"SWR {core.swr_text(lo)} bis {core.swr_text(hi)}") for name, lo, hi, ok in rows]
            self.result.show_result("Alle Bänder geprüft", 0, table, text,
                                    ["Für den Abgleich das gewünschte Band anklicken und messen."])

        self.app.run(work, done, self.bar, lambda: self.all.setEnabled(True))

    def remember(self):
        self.memory = self.data if self.keep.isChecked() else None
        self.keep.setText("Gemerkte Kurve löschen" if self.memory else "Kurve merken")
        self.keep.setChecked(self.memory is not None)
        if self.data:
            self.redraw()

    def set_band(self, i):
        # zwei Knopfreihen, aber nur eine Auswahl
        for group, offset in ((self.group1, 0), (self.group2, 9)):
            group.setExclusive(False)
            for k, b in enumerate(group.buttons()):
                b.setChecked(k + offset == i)
            group.setExclusive(True)
        self.band = i
        self.free.setVisible(i == len(core.BANDS))
        self.memory = None
        self.keep.setChecked(False)
        self.keep.setText("Kurve merken")
        self.stop_tone()
        self.goal.setValue(0)
        self.app.cancel()
        self.reset()

    def set_view(self, i):
        self.view = i
        if self.data:
            self.redraw()

    def limits(self):
        if self.band < len(core.BANDS):
            _n, lo, hi, _w = core.BANDS[self.band]
            return lo * 1e6, hi * 1e6
        return None

    def plan(self):
        band = self.limits()
        if band is None:
            return self.boxes[0].value() * 1e6, self.boxes[1].value() * 1e6, 401
        lo, hi = band
        margin = max((hi - lo) * 1.0, lo * 0.08)
        return lo - margin, hi + margin, 201

    def live_chart(self, f, s11, _s21):
        band = self.limits()
        if self.view == 0:
            s = core.swr(s11)
            top = 3.5 if np.nanmin(s) < 2 and np.nanmax(s) < 3.5 else min(10.0, max(4.0, float(np.ceil(np.nanpercentile(s, 90)))))
            curves = [("SWR", s, "accent")]
            if self.memory is not None and len(self.memory[0]) == len(f) and self.memory[0][0] == f[0]:
                curves.insert(0, ("vorher", core.swr(self.memory[1]), "ref"))
            self.chart.set(f, curves, (1, top), "SWR (tiefer ist besser)", band, 2.0)
        elif self.view == 1:
            rl = -20 * np.log10(np.maximum(np.abs(s11), 1e-4))
            top = float(np.ceil((np.nanmax(rl) + 2) / 10) * 10)
            self.chart.set(f, [("Rückflussdämpfung", rl, "accent")], (0, top), "dB (mehr ist besser)", band, 9.54)
        else:
            z = core.impedance(s11)
            lim = float(min(500, max(100, np.nanpercentile(np.abs(z), 95))))
            self.chart.set(f, [("R (Wirkanteil)", z.real, "accent"), ("X (Blindanteil)", z.imag, "blue")],
                           (-lim, lim), "Ω", band)

    def redraw(self):
        f, s11, _ = self.data
        band = self.limits()
        self.live_chart(f, s11, None)
        verdict, level, rows, _hint = core.antenna_report(f, s11, band)
        watts = core.BANDS[self.band][3] if band else 100
        goal = self.goal.value() * 1e6 or None
        meaning, steps = advice.antenna_advice(f, s11, band, self.kind.currentText(), watts, goal,
                                               self.length.value() or None)
        if self.memory is not None and self.memory is not self.data and len(self.memory[0]) == len(f):
            old, new = core.swr(self.memory[1]).min(), core.swr(s11).min()
            shift = (f[int(np.argmin(core.swr(s11)))] - self.memory[0][int(np.argmin(core.swr(self.memory[1])))]) / 1e6
            meaning += (f"\n\nVergleich mit vorher: bestes SWR {num(float(old), 2)} → {num(float(new), 2)}, "
                        f"Resonanz um {num(float(shift), 3)} MHz verschoben.")
        self.result.show_result(verdict, level, rows, meaning, steps)


class CablePage(Page):
    key = "kabel"
    title = "Kabel prüfen"
    steps = (
             "1.  Ein Ende des Kabels an PORT 1 schrauben. Am anderen Ende darf nichts angeschlossen sein.\n"
             "2.  Den Kabeltyp wählen (steht oft auf dem Kabelmantel).\n"
             "3.  Unten auf „Messen“ drücken. Die Messung dauert etwa 25 Sekunden.\n"
             )
    ports = ("Kabel → fernes Ende offen",)
    intro = ("Hier misst du, wie lang ein Kabel ist, oder findest heraus, in welcher Entfernung es "
             "unterbrochen oder kurzgeschlossen ist. Das funktioniert bis etwa 180 Meter.\n\nDas Messgerät "
             "schickt ein Signal hinein und misst, wie lange das Echo vom Ende braucht.")

    def __init__(self, app):
        super().__init__(app)
        row = QtWidgets.QHBoxLayout()
        row.addWidget(label("Kabeltyp"))
        self.combo = QtWidgets.QComboBox()
        for name, vf in core.CABLES:
            self.combo.addItem(f"{name}  (VF {num(vf, 2)})", vf)
        self.combo.currentIndexChanged.connect(lambda _=0: self.data and self.redraw())
        row.addWidget(self.combo)
        row.addStretch()
        self.options.addLayout(row)
        self.live.hide()

    def plan(self):
        return 500_000, 900_000_000, 1801

    def redraw(self):
        f, s11, _ = self.data
        dist, h, verdict, level, rows, hint = core.cable_report(f, s11, self.combo.currentData())
        found = dist[int(np.argmax(h))]
        show = max(5.0, min(float(found) * 1.6, float(dist[-1])))
        n = int(np.searchsorted(dist, show))
        self.chart.set(dist[:n], [("Reflexion", h[:n] * 100, "accent")],
                       (0, max(20.0, float(h[:n].max()) * 115)), "Reflexion in %",
                       xfmt=lambda v: f"{num(v)} m")
        todo = ["Stimmt die Länge mit dem echten Kabel überein? Wenn die Stelle viel näher liegt, ist das Kabel "
                "dort geknickt, gequetscht oder gebrochen.",
                "Stecker am nahen und fernen Ende prüfen – das sind die häufigsten Fehlerstellen.",
                "Ist die Dämpfung deutlich höher als im Datenblatt, ist oft Wasser im Kabel: austauschen."]
        self.result.show_result(verdict, level, rows, hint, todo)


class FilterPage(Page):
    key = "filter"
    title = "Filter und Durchgang messen"
    steps = (
             "1.  Den Eingang des Teils, das du prüfen willst, an PORT 1 anschließen und den Ausgang an PORT 2.\n"
             "2.  Den Frequenzbereich wählen, in dem du etwas wissen willst.\n"
             "3.  Unten auf „Messen“ drücken.\n"
             )
    ports = ("Eingang Prüfling", "Ausgang Prüfling")
    intro = ("Hier siehst du, wie viel Signal durch ein Filter, ein Kabel oder ein Dämpfungsglied "
             "hindurchkommt.\n\n0 Dezibel (dB) heißt: alles kommt an. −3 dB heißt: die Hälfte der "
             "Leistung kommt an. −20 dB heißt: nur noch ein Hundertstel.")

    def __init__(self, app):
        super().__init__(app)
        self.presets = [("Kurzwelle", 1, 60), ("2-Meter-Band", 100, 200), ("70-Zentimeter-Band", 380, 500),
                        ("Alles bis 900 MHz", 1, 900)]
        self.chips([p[0] for p in self.presets], self.preset)
        _w, self.boxes = self.range_row(1, 60)

    def preset(self, i):
        self.boxes[0].setValue(self.presets[i][1])
        self.boxes[1].setValue(self.presets[i][2])
        self.app.cancel()
        self.reset()

    def plan(self):
        return self.boxes[0].value() * 1e6, self.boxes[1].value() * 1e6, 401

    def measure(self):
        super().measure()
        if self.app.cal.valid and not self.app.cal.two_port:
            self.note.setText("⚠ Der Durchgang ist nicht kalibriert. Unter „Kalibrieren“ die Variante "
                              "mit PORT 2 wählen.")

    def live_chart(self, f, _s11, s21):
        db = 20 * np.log10(np.maximum(np.abs(s21), 1e-6))
        low = float(max(-90, np.floor((np.nanmin(db) - 5) / 10) * 10))
        top = float(max(5, np.ceil((np.nanmax(db) + 3) / 5) * 5))
        self.chart.set(f, [("Durchgang", db, "accent")], (low, top), "dB")

    def redraw(self):
        f, _s11, s21 = self.data
        _db, verdict, level, rows = core.filter_report(f, s21)
        self.live_chart(f, None, s21)
        self.result.show_result(verdict, level, rows, "Mit der Maus über die Kurve fahren, um Werte abzulesen.")


STEPS = [
    ("open", "OFFEN anschließen", "Schraube das Teil mit der Aufschrift „OPEN“ an PORT 1. Innen ist der Anschluss "
     "offen, es zeigt dem Gerät: hier kommt alles zurück."),
    ("short", "KURZSCHLUSS anschließen", "Schraube das Teil „SHORT“ an PORT 1. Es verbindet den Innenleiter "
     "mit dem Schirm."),
    ("load", "DUMMYLOAD anschließen", "Schraube den Dummyload („LOAD“, ein Abschluss mit 50 Ohm) an PORT 1. "
     "Er schluckt das Signal vollständig."),
    ("isolation", "Dummyload bleibt dran",
     "Der Dummyload bleibt an PORT 1. An PORT 2 nichts anschließen (oder einen zweiten Dummyload)."),
    ("through", "DURCHGANG anschließen", "PORT 1 und PORT 2 mit dem Kabel oder Verbinder verbinden."),
]


class CalPage(QtWidgets.QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self.step = -1
        self.new = None
        outer = QtWidgets.QVBoxLayout(self)
        outer.setContentsMargins(24, 18, 24, 18)
        outer.setSpacing(14)
        outer.addWidget(label("Kalibrieren", "title"))
        outer.addWidget(label("Einmal kalibrieren, dann merkt sich das Programm das Ergebnis. Neu kalibrieren, "
                              "wenn du Kabel oder Adapter an den Ports wechselst.", "dim", wrap=True))
        card = QtWidgets.QFrame()
        card.setObjectName("card")
        box = QtWidgets.QVBoxLayout(card)
        box.setContentsMargins(34, 30, 34, 30)
        box.setSpacing(16)
        self.head = label(wrap=True)
        self.head.setObjectName("big")
        self.text = label(wrap=True)
        self.text.setObjectName("lead")
        box.addWidget(self.head)
        box.addWidget(self.text)
        self.wiring = Wiring("")
        box.addWidget(self.wiring)
        self.setup = QtWidgets.QWidget()
        sl = QtWidgets.QVBoxLayout(self.setup)
        sl.setContentsMargins(0, 0, 0, 0)
        self.one = QtWidgets.QRadioButton("Nur PORT 1 – für Antennen und Kabel")
        self.two = QtWidgets.QRadioButton("PORT 1 und PORT 2 – zusätzlich für Filter und Durchgang")
        self.two.setChecked(True)
        sl.addWidget(self.one)
        sl.addWidget(self.two)
        sl.addSpacing(10)
        self.plan = QtWidgets.QComboBox()
        for key, (name, _s) in core.CAL_PLANS.items():
            self.plan.addItem(name, key)
        sl.addWidget(self.plan, 0, Qt.AlignmentFlag.AlignLeft)
        box.addWidget(self.setup)
        self.bar = QtWidgets.QProgressBar()
        self.bar.setTextVisible(False)
        self.bar.setRange(0, 1000)
        box.addWidget(self.bar)
        box.addStretch()
        row = QtWidgets.QHBoxLayout()
        self.go = button("Kalibrieren starten", self.next, "go")
        self.stop = button("Abbrechen", self.abort)
        row.addWidget(self.go)
        row.addWidget(self.stop)
        row.addStretch()
        box.addLayout(row)
        outer.addWidget(card, 1)
        adv = QtWidgets.QHBoxLayout()
        adv.addWidget(label("Für Fortgeschrittene:", "dim"))
        for text, slot in (("Werte der Normale", self.standards), ("In Datei speichern", self.save_file),
                           ("Aus Datei laden", self.load_file), ("Kalibrierung löschen", self.delete)):
            adv.addWidget(button(text, slot))
        adv.addStretch()
        adv.addWidget(button("Was passiert hier?", lambda: app.explain("kalibrieren")))
        outer.addLayout(adv)
        self.overview()

    NAMES = {"load_r": "Dummyload: Widerstand (Ω)", "load_l_nh": "Dummyload: Induktivität (nH)",
             "load_c_pf": "Dummyload: Kapazität (pF)", "open_c_ff": "Offen: Streukapazität (fF)",
             "open_ps": "Offen: Laufzeit (ps)", "short_l_ph": "Kurzschluss: Induktivität (pH)",
             "short_ps": "Kurzschluss: Laufzeit (ps)"}

    def standards(self):
        d = QtWidgets.QDialog(self)
        d.setWindowTitle("Werte der Kalibriernormale")
        form = QtWidgets.QFormLayout(d)
        form.addRow(label("Nur ändern, wenn für deine Teile genaue Werte bekannt sind. Die Vorgaben bedeuten "
                          "„ideale Teile“ und passen für den Amateurfunk auf Kurzwelle.", wrap=True))
        boxes = {}
        for key, name in self.NAMES.items():
            boxes[key] = QtWidgets.QDoubleSpinBox()
            boxes[key].setRange(-10000, 10000)
            boxes[key].setDecimals(3)
            boxes[key].setValue(self.app.cal.std[key])
            form.addRow(name, boxes[key])
        ok = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.StandardButton.Ok
                                        | QtWidgets.QDialogButtonBox.StandardButton.Cancel)
        ok.accepted.connect(d.accept)
        ok.rejected.connect(d.reject)
        form.addRow(ok)
        if d.exec():
            self.app.cal.std = {k: b.value() for k, b in boxes.items()}
            if self.app.cal.valid:
                self.app.cal.save()
            self.overview("Werte übernommen.")

    def save_file(self):
        if not self.app.cal.valid:
            self.overview("Es gibt noch nichts zu speichern.")
            return
        path, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Kalibrierung speichern", "kalibrierung.npz",
                                                        "Kalibrierung (*.npz)")
        if path:
            self.app.cal.save(path)

    def load_file(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(
            self, "Kalibrierung laden", "", "Kalibrierung (*.npz *.cal);;Alle Dateien (*)")
        if not path:
            return
        try:
            cal = core.Calibration.load_file(path)
            if not cal.valid:
                raise ValueError("Die Datei enthält keine vollständige Kalibrierung.")
        except Exception as exc:  # fremde Dateien koennen beliebig kaputt sein
            self.overview(f"⚠ Laden fehlgeschlagen: {exc}")
            return
        here = self.app.device.serial if self.app.connected else ""
        if here and cal.device and cal.device != here:
            answer = QtWidgets.QMessageBox.question(
                self, "Kalibrierung laden",
                "Diese Kalibrierung stammt von einem anderen VNA. Die Messwerte können dadurch falsch werden.\n\n"
                "Trotzdem für das angeschlossene Gerät verwenden?")
            if answer != QtWidgets.QMessageBox.StandardButton.Yes:
                return
        if here:
            cal.device = here
        self.app.cal = cal
        cal.save()
        self.app.update_status()
        self.overview("Kalibrierung aus Datei geladen.")

    def delete(self):
        answer = QtWidgets.QMessageBox.question(self, "Kalibrierung löschen",
                                                "Die gespeicherte Kalibrierung wirklich löschen?")
        if answer == QtWidgets.QMessageBox.StandardButton.Yes:
            if self.app.cal.device:
                core.cal_path(self.app.cal.device).unlink(missing_ok=True)
            core.cal_path().unlink(missing_ok=True)
            self.app.cal = core.Calibration()
            self.app.update_status()
            self.overview()

    def overview(self, message=""):
        self.step = -1
        cal = self.app.cal
        if cal.valid:
            self.head.setText("Kalibrierung ist vorhanden")
            what = "PORT 1 und PORT 2" if cal.two_port else "nur PORT 1"
            self.text.setText(message or f"Gültig für {what}, {fmt_freq(cal.freq[0])} bis {fmt_freq(cal.freq[-1])}.")
        else:
            self.head.setText("Noch nicht kalibriert")
            self.text.setText(message or "Du brauchst die Teile OFFEN, KURZSCHLUSS und DUMMYLOAD, "
                                         "für PORT 2 noch den Durchgang.")
        self.setup.show()
        self.wiring.hide()
        self.stop.hide()
        self.bar.setValue(0)
        self.go.setText("Neu kalibrieren" if cal.valid else "Kalibrieren starten")
        self.go.setEnabled(True)

    def count(self):
        return 5 if self.two.isChecked() else 3

    def show_step(self):
        _key, head, text = STEPS[self.step]
        self.head.setText(f"Schritt {self.step + 1} von {self.count()}: {head}")
        self.text.setText(text + "\n\nDann auf „Messen“ drücken.")
        self.setup.hide()
        self.wiring.set(*{"open": ("OFFEN",), "short": ("KURZSCHLUSS",), "load": ("DUMMYLOAD",),
                          "isolation": ("DUMMYLOAD", "frei lassen"),
                          "through": ("Kabel zu PORT 2", "Kabel zu PORT 1")}[_key])
        self.wiring.show()
        self.stop.show()
        self.bar.setValue(0)
        self.go.setText("Messen")
        self.go.setEnabled(True)

    def next(self):
        if self.step < 0:
            self.app.cancel()
            self.new = core.Calibration()
            self.app.device.doubt = 0
            self.step = 0
            self.show_step()
            return
        key = STEPS[self.step][0]
        segments = core.CAL_PLANS[self.plan.currentData()][1]
        self.go.setEnabled(False)
        self.go.setText("Misst …")

        def work(job):
            freqs, values, extra = [], [], []
            for n, (a, b, points) in enumerate(segments):
                got = core.sweep(self.app.device, a, b, points,
                                 lambda p, n=n: job.progress((n + p) / len(segments)), job.cancelled)
                if got is None:
                    return None
                freqs.append(got[0])
                values.append(got[2] if key in ("isolation", "through") else got[1])
                if key == "through":
                    extra.append(got[1])
            return (np.concatenate(freqs), np.concatenate(values),
                    np.concatenate(extra) if extra else None)

        self.app.run(work, self.measured, self.bar, self.show_step)

    def measured(self, data):
        if data is None or self.step < 0:
            return
        if self.step == 0:
            self.new.device = self.app.device.serial
        elif self.new.device != self.app.device.serial:
            self.new = None
            self.overview("⚠ Während des Kalibrierens wurde der VNA gewechselt.")
            self.head.setText("Bitte noch einmal")
            return
        self.new.freq = data[0]
        setattr(self.new, STEPS[self.step][0], data[1])
        if data[2] is not None:
            self.new.thrurefl = data[2]
        if self.step == 2:
            problem = self.new.check()
            if problem:
                self.new = None
                self.overview("⚠ " + problem)
                self.head.setText("Bitte noch einmal")
                return
        self.step += 1
        if self.step < self.count():
            self.show_step()
            return
        self.new.std = dict(self.app.cal.std)
        self.app.cal = self.new
        self.new.save()
        self.app.update_status()
        self.overview("⚠ " + core.doubt_text(self.app.device.doubt, self.app.device.doubt_freqs) if self.app.device.doubt else "")
        self.head.setText("✔ Fertig kalibriert")

    def abort(self):
        self.app.cancel()
        self.new = None
        self.overview()


class Job(QtCore.QObject):
    """Messung im Hintergrund, damit das Fenster bedienbar bleibt."""

    step = QtCore.Signal(float)
    part = QtCore.Signal(object)
    done = QtCore.Signal(object, object)

    def __init__(self, work):
        super().__init__()
        self.work = work
        self.stop = False
        self.thread = threading.Thread(target=self.main, daemon=True)

    def progress(self, p):
        self.step.emit(p)

    def cancelled(self):
        return self.stop

    def main(self):
        try:
            self.done.emit(self.work(self), None)
        except Exception as exc:  # Meldung in der Oberflaeche zeigen
            self.done.emit(None, exc)


class Main(QtWidgets.QMainWindow):
    def __init__(self, device=None, cal=None):
        super().__init__()
        self.setWindowTitle("SimpleVNA PC")
        self.setWindowIcon(logo.icon())
        self.setStyleSheet(T.stylesheet())
        self.device = device or core.Device()
        self.cal = cal if cal is not None else core.Calibration.load_safe()
        self.job = None
        self.connected = False
        self.flashing = False

        root = QtWidgets.QWidget()
        self.setCentralWidget(root)
        row = QtWidgets.QHBoxLayout(root)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(0)
        side = QtWidgets.QFrame()
        side.setObjectName("side")
        side.setFixedWidth(270)
        sl = QtWidgets.QVBoxLayout(side)
        sl.setContentsMargins(14, 18, 14, 16)
        head = QtWidgets.QHBoxLayout()
        head.setSpacing(12)
        mark = label()
        mark.setPixmap(logo.pixmap(46))
        names = QtWidgets.QVBoxLayout()
        names.setSpacing(0)
        names.addWidget(label(meta.NAME, "brand"))
        names.addWidget(label(f"Version {meta.VERSION} · {meta.CALL}", "sub"))
        head.addWidget(mark)
        head.addLayout(names, 1)
        sl.addLayout(head)
        sl.addSpacing(8)
        self.stack = QtWidgets.QStackedWidget()
        self.pages = [AntennaPage(self), CablePage(self), FilterPage(self), GuidePage(self), CalPage(self), BauPage(self), ExpertPage(self),
                      DevicePage(self), LookPage(self), HelpPage(), AboutPage(), UpdatePage(self)]
        self.updates = self.pages[-1]
        self.nav = QtWidgets.QButtonGroup(self)
        for i, (name, page) in enumerate(zip(
                ("Antenne abgleichen", "Kabel prüfen", "Filter / Durchgang", "Assistenten", "Kalibrieren", "Bauen", "Experte", "Gerät",
                 "Aussehen", "Verstehen", "Über SimpleVNA", "Firmware && Updates"), self.pages)):
            if isinstance(page, QtWidgets.QScrollArea):
                self.stack.addWidget(page)
            else:  # auf kleinen Bildschirmen rollen statt abschneiden
                area = QtWidgets.QScrollArea()
                area.setWidgetResizable(True)
                area.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
                area.setWidget(page)
                self.stack.addWidget(area)
            group = {0: "MESSEN", 5: "GERÄT UND WERKZEUGE", 9: "HILFE"}.get(i)
            if group:
                head = QtWidgets.QHBoxLayout()
                head.setContentsMargins(0, 12, 0, 0)
                head.addWidget(label(group, "navgroup"))
                line = QtWidgets.QFrame()
                line.setObjectName("navline")
                line.setFixedHeight(1)
                head.addWidget(line, 1)
                sl.addLayout(head)
            b = button(name, lambda i=i: self.show_page(i), "nav", True)
            b.setIcon(chrome.icon(i))
            b.setIconSize(QtCore.QSize(20, 20))
            self.nav.addButton(b)
            sl.addWidget(b)
        self.nav.buttons()[0].setChecked(True)
        sl.addStretch()
        self.hint = button("⬆ Neue Fassung verfügbar", lambda: self.nav.buttons()[len(self.pages) - 1].click())
        self.hint.hide()
        sl.addWidget(self.hint)
        sl.addWidget(button("✉ Feedback senden", self.open_feedback))
        sl.addSpacing(6)
        self.updates.found.connect(self.hint.setVisible)
        self.cal_state = label(name="state", wrap=True)
        self.dev_state = label(name="state", wrap=True)
        self.bestaetigt = False
        self.retry = button("Neu verbinden", lambda: self.connect_device())
        self.other = button("Anderes Gerät verbinden …", self.connect_other)
        sl.addWidget(self.cal_state)
        sl.addSpacing(6)
        sl.addWidget(self.dev_state)
        sl.addWidget(self.retry)
        sl.addWidget(self.other)
        row.addWidget(side)
        row.addWidget(self.stack, 1)
        self.update_status()
        self.seen = True  # beim Start verbindet main() selbst
        self.ticks = 0
        self.watcher = QtCore.QTimer(self)
        self.watcher.timeout.connect(self.watch)
        self.watcher.start(2000)

    def open_feedback(self):
        self.feedback = feedback.Dialog(self)
        self.feedback.show()

    def explain(self, key):
        title = {"antenne": "Antenne abgleichen", "kabel": "Kabel prüfen", "filter": "Filter und Durchgang",
                 "experte": "Experte", "kalibrieren": "Kalibrieren"}[key]
        self.dialog = text_window(self, title, texts.PAGE[key])

    def apply_theme(self):
        self.setStyleSheet(T.stylesheet())
        self.update_status()
        for i, b in enumerate(self.nav.buttons()):
            b.setIcon(chrome.icon(i))
        for window in QtWidgets.QApplication.topLevelWidgets():
            if window.isVisible():
                chrome.title_bar(window)
        for page in self.pages[:3]:
            r = page.result
            if hasattr(r, "level"):
                r.verdict.setStyleSheet(f"font-size:{T.size + 7}pt; font-weight:700; color:{T.level(r.level)};")
            page.wiring.update()
        for w in self.findChildren(QtWidgets.QWidget):
            w.update()

    def show_page(self, i):
        if self.flashing:
            return
        self.cancel()
        if self.stack.currentIndex() == 4:
            self.pages[4].abort()
        self.stack.setCurrentIndex(i)

    def update_status(self):
        ports = "PORT 1 + 2" if self.cal.two_port else "PORT 1"
        if self.cal.phase_alt:
            self.cal_state.setText("● Bitte neu kalibrieren (neue Firmware)")
            self.cal_state.setStyleSheet(f"color:{T.warn};")
        elif self.cal.valid and not self.connected:
            self.cal_state.setText("● Kalibrierung gespeichert")
            self.cal_state.setStyleSheet(f"color:{T.dim};")
        elif self.cal.valid and self.cal.device and self.cal.device == self.device.serial:
            self.cal_state.setText(f"● Kalibriert ({ports})")
            self.cal_state.setStyleSheet(f"color:{T.accent};")
        elif self.cal.valid:
            self.cal_state.setText(f"● Kalibriert, Gerät unbekannt")
            self.cal_state.setStyleSheet(f"color:{T.warn};")
        else:
            self.cal_state.setText("● Nicht kalibriert")
            self.cal_state.setStyleSheet(f"color:{T.warn};")
        if self.connected:
            self.dev_state.setText(f"● {self.device_label()} ({self.device.port})")
            self.dev_state.setStyleSheet(f"color:{T.accent};")
        else:
            self.dev_state.setText("● Kein Gerät")
            self.dev_state.setStyleSheet(f"color:{T.bad};")
        self.retry.setVisible(not self.connected)
        try:
            anderes = bool(core.present_andere())
        except Exception:  # Anschlussliste nicht lesbar
            anderes = False
        self.other.setVisible(not self.connected and anderes)

    def device_label(self):
        """Wie das Gerät in der Seitenleiste heißt: Name, Sicherheit der Erkennung, Prüfstatus."""
        e = self.device.erkennung
        if e is None or not e.kandidaten:
            return "Gerät verbunden"
        if len(e.kandidaten) > 1:
            return "LiteVNA verbunden (Modell nicht sicher)"
        p = e.kandidaten[0]
        text = f"{p.name} verbunden"
        if not p.geprueft:
            text += " · Beta, noch nicht geprüft"
        return text

    # --- Hintergrundarbeit ----------------------------------------------
    def busy(self):
        return self.job is not None

    def cancel(self):
        if self.job:
            self.job.stop = True

    def run(self, work, done, bar=None, failed=None, preview=None, quiet=False):
        if self.updates.locked:  # der Anschluss gehoert gerade dem Flasher
            if failed:
                failed()
            return
        if self.job:  # das laufende Haeppchen zuerst beenden lassen
            self.job.stop = True
            QtCore.QTimer.singleShot(150, lambda: self.run(work, done, bar, failed, preview, quiet))
            return

        def task(job):
            if not self.connected:
                self.device.connect()
                self.connected = True
                if core.cal_for(self.cal, self.device.serial) is not None:
                    raise core.OtherDevice()  # erst die richtige Kalibrierung laden
            return work(job)

        job = Job(task)
        self.job = job
        if bar:
            bar.setValue(0)
            job.step.connect(lambda p: bar.setValue(int(p * 1000)), Qt.ConnectionType.QueuedConnection)

        def finished(result, error):
            self.job = None
            if bar:
                bar.setValue(0)
            if isinstance(error, core.OtherDevice):
                self.switch_calibration()
                if failed:
                    failed()
                else:  # nur verbinden: jetzt noch einmal, mit der passenden Kalibrierung
                    self.run(work, done, bar, failed, preview, quiet)
                return
            if error is not None:
                self.connected = False
                self.device.close()
                self.update_status()
                if failed:
                    failed()
                if not quiet:
                    self.problem(error)
                return
            self.update_status()
            done(None if job.stop else result)

        if preview:
            job.part.connect(lambda d: None if job.stop or self.job is not job else preview(*d),
                             Qt.ConnectionType.QueuedConnection)
        job.done.connect(finished, Qt.ConnectionType.QueuedConnection)
        job.thread.start()

    def switch_calibration(self):
        new = core.cal_for(self.cal, self.device.serial)
        if new is None:
            return
        self.cal = new
        self.update_status()
        self.pages[4].overview()
        self.hinweis = ("Anderer VNA erkannt.\n\nFür dieses Gerät ist schon eine Kalibrierung gespeichert. Sie wurde "
                        "geladen." if new.valid else
                        "Anderer VNA erkannt.\n\nFür dieses Gerät gibt es noch keine Kalibrierung. Bitte unter "
                        "„Kalibrieren“ neu messen. Die Werte des anderen Geräts bleiben gespeichert.")
        QtWidgets.QMessageBox.information(self, "SimpleVNA PC", self.hinweis)

    def watch(self):
        """Merkt, wenn ein VNA abgezogen oder angesteckt wird."""
        if self.updates.locked or self.job:
            return
        found = core.present()
        self.ticks += 1
        if self.connected and self.device.text_family:  # Gerät der NanoVNA-Familie: nur das Abziehen merken
            if self.device.port not in core.present_andere():
                self.connected = False
                self.device.close()
                self.update_status()
            return
        if self.connected and self.device.port not in found:
            self.connected = False
            self.device.close()
            self.update_status()
        elif self.connected and found[self.device.port] != self.device.serial:
            self.connected = False
            self.device.close()
            self.connect_device(quiet=True)
        elif not self.connected and found and (not self.seen or self.ticks % 3 == 0):
            self.connect_device(quiet=True)  # auch spaeter noch einmal versuchen
        self.seen = bool(found)

    def connect_device(self, quiet=False):
        if self.updates.locked or (quiet and self.job):
            return
        self.dev_state.setText("Verbinde …")

        def read(_job):
            return self.device.firmware_text()

        def got(text):
            if text is not None:
                self.updates.set_device(text)

        self.run(read, got, quiet=quiet)

    def connect_other(self):
        """Gerät der NanoVNA-Familie verbinden. Nur nach sicherer Erkennung oder nach Bestätigung durch den Nutzer."""
        if self.updates.locked or self.job:
            return
        if not core.present_andere():
            return
        self.dev_state.setText("Verbinde …")

        def task(job):
            self.device.connect(bestaetigt=self.bestaetigt)
            self.connected = True
            return ""

        # eigener Lauf, damit NeedsConfirm nicht als Fehlermeldung erscheint
        job = Job(task)
        self.job = job

        def finished(result, error):
            self.job = None
            if isinstance(error, core.NeedsConfirm):
                self.update_status()
                self.ask_confirm(error.erkennung)
                return
            if error is not None:
                self.connected = False
                self.device.close()
                self.update_status()
                self.problem(error)
                return
            self.bestaetigt = False
            self.update_status()
            self.hinweis = (f"{self.device_label()}.\n\nDas Gerät rechnet die Kalibrierung selbst. "
                            "Bitte am Gerät kalibrieren. Die Kalibrierung von SimpleVNA wird hier nicht verwendet.")
            QtWidgets.QMessageBox.information(self, "SimpleVNA PC", self.hinweis)

        job.done.connect(finished, Qt.ConnectionType.QueuedConnection)
        job.thread.start()

    def ask_confirm(self, erkennung):
        """Gerät nicht sicher erkannt: Nutzer muss es ausdrücklich bestätigen."""
        names = ", ".join(p.name for p in erkennung.kandidaten) or "unbekannt"
        box = QtWidgets.QMessageBox(self)
        box.setWindowTitle("SimpleVNA PC")
        box.setIcon(QtWidgets.QMessageBox.Icon.Warning)
        box.setText(f"Dieses Gerät konnte nicht sicher erkannt werden.\n\nMöglich: {names}.\n{erkennung.grund}\n\n"
                    "Diese Geräte sind noch nicht von uns geprüft (Beta). Verbinden ist nur lesend und ändert nichts "
                    "am Gerät. Trotzdem nur verbinden, wenn du sicher bist, welches Gerät es ist.")
        check = QtWidgets.QCheckBox("Ich bin sicher, dass es eines dieser Geräte ist")
        box.setCheckBox(check)
        ok = box.addButton("Verbinden", QtWidgets.QMessageBox.ButtonRole.AcceptRole)
        box.addButton("Abbrechen", QtWidgets.QMessageBox.ButtonRole.RejectRole)
        ok.setEnabled(False)
        check.toggled.connect(ok.setEnabled)
        box.exec()
        if box.clickedButton() is ok and check.isChecked():
            self.bestaetigt = True
            self.connect_other()

    def problem(self, error):
        text = str(error)
        if "PermissionError" in text or "Zugriff" in text or "could not open" in text:
            text = ("Der Anschluss ist belegt.\n\nIst NanoVNA-Saver noch geöffnet? "
                    "Bitte dort schließen und dann „Neu verbinden“ drücken.")
        self.last_error = text
        QtWidgets.QMessageBox.warning(self, "SimpleVNA PC", text)

    def closeEvent(self, event):
        if self.flashing:
            QtWidgets.QMessageBox.information(self, "SimpleVNA PC", "Die Firmware wird gerade geschrieben. Bitte warten.")
            event.ignore()
            return
        self.cancel()
        if self.job:
            self.job.thread.join(5)
        self.device.close()
        self.save_window()
        event.accept()

    def save_window(self):
        """Position, Groesse, Monitor und Vollbild-Zustand merken (gleich auf Windows, Linux und Mac)."""
        try:
            data = bytes(self.saveGeometry().toBase64()).decode("ascii")
            (core.data_dir() / "fenster.json").write_text(json.dumps({"geometry": data}), encoding="utf-8")
        except (OSError, ValueError):
            pass

    def restore_window(self):
        """Fenster wie beim letzten Schliessen oeffnen. Gibt False zurueck, wenn nichts gespeichert ist."""
        try:
            data = json.loads((core.data_dir() / "fenster.json").read_text(encoding="utf-8"))["geometry"]
            return bool(self.restoreGeometry(QtCore.QByteArray.fromBase64(data.encode("ascii"))))
        except (OSError, ValueError, KeyError, AttributeError):
            return False


def main():
    T.load()
    core.load_bands()
    app = QtWidgets.QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setWindowIcon(logo.icon())
    if sys.platform == "win32":  # eigenes Symbol in der Taskleiste
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("DO1ANB.EasyVNA")
    translator = QtCore.QTranslator(app)
    if translator.load("qtbase_de", QtCore.QLibraryInfo.path(QtCore.QLibraryInfo.LibraryPath.TranslationsPath)):
        app.installTranslator(translator)
    bars = chrome.TitleBars(app)
    app.installEventFilter(bars)
    window = Main()
    if window.restore_window():
        window.show()          # restoreGeometry stellt auch "maximiert" und den Monitor wieder her
    else:
        window.resize(1400, 860)
        window.showMaximized()
    QtCore.QTimer.singleShot(200, window.connect_device)
    def start_check():
        if update.auto_enabled():
            window.updates.check(True)

    def first_hint():  # einmaliger Hinweis, bevor die erste Update-Pruefung losgeht
        from . import datenschutz
        box = QtWidgets.QMessageBox(window)
        box.setWindowTitle("Hinweis zum Start")
        box.setText("SimpleVNA schaut beim Start bei GitHub nach, ob es eine neue Fassung gibt. "
                    "Dabei sieht GitHub deine IP-Adresse. Es werden keine Messungen und keine "
                    "persönlichen Daten gesendet.\n\nDu kannst das jederzeit auf der Seite "
                    "\"Firmware && Updates\" abschalten.".replace("&&", "&"))
        ok = box.addButton("Verstanden", QtWidgets.QMessageBox.ButtonRole.AcceptRole)
        off = box.addButton("Abschalten", QtWidgets.QMessageBox.ButtonRole.DestructiveRole)
        more = box.addButton("Datenschutz lesen", QtWidgets.QMessageBox.ButtonRole.HelpRole)
        box.exec()
        if box.clickedButton() is more:
            text_window(window, "Datenschutz", datenschutz.TEXT)
            box.exec()
        if box.clickedButton() is off:
            update.set_auto(False)
        update.set_hint_seen()
        start_check()

    if update.hint_seen():
        QtCore.QTimer.singleShot(1500, start_check)
    else:
        QtCore.QTimer.singleShot(1200, first_hint)
    app.exec()
