"""DipStick PC - Antenne, Kabel, Filter messen, ohne VNA-Vorwissen."""

import sys
import threading
import time

import numpy as np
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import Qt

from . import advice, core
from .core import fmt_freq, num

BG, PANEL, LINE = "#0d1410", "#141f18", "#27382d"
TEXT, DIM, ACCENT = "#e6f4ea", "#8fae9a", "#3ddc84"
WARN, BAD, BLUE = "#ffc857", "#ff6b6b", "#5ab0ff"
LEVEL = (ACCENT, WARN, BAD)

STYLE = f"""
QWidget {{ background:{BG}; color:{TEXT}; font-size:11pt; }}
QLabel {{ background:transparent; }}
#side, #card, #card > QWidget, #card QScrollArea QWidget {{ background:{PANEL}; }}
#card {{ border:1px solid {LINE}; border-radius:10px; }}
#title {{ font-size:20pt; font-weight:600; }}
#dim {{ color:{DIM}; }}
QPushButton {{ background:{PANEL}; border:1px solid {LINE}; border-radius:8px; padding:8px 16px; }}
QPushButton:hover {{ border-color:{ACCENT}; }}
QPushButton:checked {{ background:{ACCENT}; color:{BG}; border-color:{ACCENT}; font-weight:600; }}
#card QPushButton:checked {{ background:{ACCENT}; color:{BG}; }}
QPushButton:disabled {{ color:#56685c; border-color:{LINE}; }}
QPushButton#go {{ background:{ACCENT}; color:{BG}; font-size:14pt; font-weight:700; padding:12px 34px; }}
QPushButton#go:disabled {{ background:{LINE}; color:{DIM}; }}
QPushButton#nav {{ text-align:left; padding:14px 16px; font-size:13pt; border:none; }}
QPushButton#nav:checked {{ background:{ACCENT}; color:{BG}; }}
QComboBox, QDoubleSpinBox {{ background:{PANEL}; border:1px solid {LINE}; border-radius:6px; padding:6px 10px; min-width:110px; }}
QRadioButton {{ background:transparent; spacing:10px; font-size:12pt; padding:4px; }}
QRadioButton::indicator {{ width:14px; height:14px; border-radius:8px; border:2px solid {DIM}; }}
QRadioButton::indicator:checked {{ background:{ACCENT}; border-color:{ACCENT}; }}
QProgressBar {{ background:{PANEL}; border:none; border-radius:4px; max-height:8px; min-height:8px; }}
QProgressBar::chunk {{ background:{ACCENT}; border-radius:4px; }}
"""


def label(text="", name="", wrap=False):
    w = QtWidgets.QLabel(text)
    if name:
        w.setObjectName(name)
    w.setWordWrap(wrap)
    return w


def button(text, slot=None, name="", checkable=False):
    b = QtWidgets.QPushButton(text)
    if name:
        b.setObjectName(name)
    b.setCheckable(checkable)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    if slot:
        b.clicked.connect(lambda _=False: slot())
    return b


def nice_step(span, count):
    raw = span / max(count, 1)
    mag = 10 ** np.floor(np.log10(raw))
    for m in (1, 2, 5, 10):
        if raw <= m * mag:
            return m * mag
    return 10 * mag


class Chart(QtWidgets.QWidget):
    """Ein Diagramm mit Fadenkreuz. Kurven: (Name, Werte, Farbe)."""

    def __init__(self):
        super().__init__()
        self.setMouseTracking(True)
        self.setMinimumHeight(300)
        self.x = None
        self.curves = []
        self.ylim = (1, 5)
        self.band = None
        self.limit = None
        self.unit = ""
        self.xfmt = fmt_freq
        self.hover = None
        self.empty = "Noch keine Messung"

    def set(self, x, curves, ylim, unit="", band=None, limit=None, xfmt=fmt_freq):
        self.x, self.curves, self.ylim = x, curves, ylim
        self.unit, self.band, self.limit, self.xfmt = unit, band, limit, xfmt
        self.update()

    def clear(self):
        self.x, self.curves = None, []
        self.update()

    def plot_rect(self):
        return QtCore.QRectF(70, 30, self.width() - 90, self.height() - 70)

    def mouseMoveEvent(self, e):
        self.hover = e.position()
        self.update()

    def leaveEvent(self, _):
        self.hover = None
        self.update()

    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QtGui.QColor(PANEL))
        r = self.plot_rect()
        if self.x is None:
            p.setPen(QtGui.QColor(DIM))
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self.empty)
            return
        x0, x1 = float(self.x[0]), float(self.x[-1])
        y0, y1 = self.ylim

        def px(v):
            return r.left() + (v - x0) / (x1 - x0) * r.width()

        def py(v):
            return r.bottom() - (v - y0) / (y1 - y0) * r.height()

        if self.band:
            a, b = max(self.band[0], x0), min(self.band[1], x1)
            if b > a:
                p.fillRect(QtCore.QRectF(px(a), r.top(), px(b) - px(a), r.height()), QtGui.QColor(61, 220, 132, 30))
        step = nice_step(y1 - y0, 6)
        v = np.ceil(y0 / step) * step
        while v <= y1 + step / 100:
            p.setPen(QtGui.QColor(LINE))
            p.drawLine(QtCore.QPointF(r.left(), py(v)), QtCore.QPointF(r.right(), py(v)))
            p.setPen(QtGui.QColor(DIM))
            text = f"{v:g}".replace(".", ",")
            p.drawText(QtCore.QRectF(0, py(v) - 10, r.left() - 8, 20),
                       Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, text)
            v += step
        for k in range(5):
            v = x0 + (x1 - x0) * k / 4
            p.setPen(QtGui.QColor(LINE))
            p.drawLine(QtCore.QPointF(px(v), r.top()), QtCore.QPointF(px(v), r.bottom()))
            p.setPen(QtGui.QColor(DIM))
            left = min(max(px(v) - 70, 0), self.width() - 140)
            p.drawText(QtCore.QRectF(left, r.bottom() + 8, 140, 20), Qt.AlignmentFlag.AlignCenter, self.xfmt(v))
        p.drawText(QtCore.QPointF(8, 18), self.unit)
        if self.limit is not None and y0 <= self.limit <= y1:
            pen = QtGui.QPen(QtGui.QColor(WARN), 1.5, Qt.PenStyle.DashLine)
            p.setPen(pen)
            p.drawLine(QtCore.QPointF(r.left(), py(self.limit)), QtCore.QPointF(r.right(), py(self.limit)))
        p.save()
        p.setClipRect(r)
        xs = px(self.x)
        for _name, ys, color in self.curves:
            yy = py(np.clip(ys, y0 - (y1 - y0), y1 + (y1 - y0)))
            p.setPen(QtGui.QPen(QtGui.QColor(color), 2.2))
            p.drawPolyline(QtGui.QPolygonF([QtCore.QPointF(a, b) for a, b in zip(xs, yy)]))
        p.restore()
        lx = r.right()
        for name, _ys, color in reversed(self.curves):
            w = p.fontMetrics().horizontalAdvance(name)
            lx -= w
            p.setPen(QtGui.QColor(color))
            p.drawText(QtCore.QPointF(lx, 18), name)
            lx -= 24
        if self.hover is not None and r.contains(self.hover):
            xv = x0 + (self.hover.x() - r.left()) / r.width() * (x1 - x0)
            i = int(np.argmin(np.abs(self.x - xv)))
            p.setPen(QtGui.QPen(QtGui.QColor(DIM), 1))
            p.drawLine(QtCore.QPointF(px(self.x[i]), r.top()), QtCore.QPointF(px(self.x[i]), r.bottom()))
            lines = [self.xfmt(self.x[i])] + [f"{n}: {num(float(ys[i]), 2)}" for n, ys, _ in self.curves]
            fm = p.fontMetrics()
            w = max(fm.horizontalAdvance(t) for t in lines) + 20
            h = fm.height() * len(lines) + 12
            bx = px(self.x[i]) + 12
            if bx + w > r.right():
                bx -= w + 24
            box = QtCore.QRectF(bx, r.top() + 8, w, h)
            p.setBrush(QtGui.QColor(BG))
            p.drawRoundedRect(box, 6, 6)
            p.setPen(QtGui.QColor(TEXT))
            for k, t in enumerate(lines):
                p.drawText(QtCore.QPointF(bx + 10, box.top() + 6 + fm.ascent() + k * fm.height()), t)
            for _n, ys, color in self.curves:
                if y0 <= ys[i] <= y1:
                    p.setBrush(QtGui.QColor(color))
                    p.setPen(Qt.PenStyle.NoPen)
                    p.drawEllipse(QtCore.QPointF(px(self.x[i]), py(ys[i])), 4, 4)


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
            p.setBrush(QtGui.QColor(PANEL))
            p.drawRoundedRect(rect, 8, 8)
            p.setPen(QtGui.QColor(TEXT))
            p.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)

        box(QtCore.QRectF(2, 2, 110, h), "LiteVNA", ACCENT)
        for n, (name, what) in enumerate((("PORT 1", self.port1), ("PORT 2", self.port2))):
            if not what:
                continue
            y = 26 if n == 0 else 70
            p.setPen(QtGui.QPen(QtGui.QColor(ACCENT if n == 0 else BLUE), 3))
            p.drawLine(112, y, 300, y)
            p.setPen(QtGui.QColor(DIM))
            p.drawText(122, y - 6, name)
            w = p.fontMetrics().horizontalAdvance(what) + 30
            box(QtCore.QRectF(300, y - 17, w, 34), what, ACCENT if n == 0 else BLUE)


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
        self.verdict.setStyleSheet(f"font-size:18pt; font-weight:700; color:{LEVEL[level]};")
        self.empty_layout(self.grid)
        self.empty_layout(self.steps)
        if steps:
            title = label("Das kannst du tun")
            title.setStyleSheet(f"font-size:13pt; font-weight:700; color:{ACCENT}; margin-top:6px;")
            self.steps.addWidget(title)
            for n, text in enumerate(steps, 1):
                self.steps.addWidget(label(f"{n}.  {text}", wrap=True))
        for name, value in rows:
            head = label(name, "dim")
            head.setStyleSheet(f"color:{DIM}; margin-top:8px;")
            val = label(value, wrap=True)
            val.setStyleSheet("font-size:13pt;")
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
        outer.addWidget(label(self.title, "title"))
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
        self.note.setStyleSheet(f"color:{WARN};")
        self.go.setText("Abbrechen")

        def work(job):
            got = core.sweep(self.app.device, start, stop, points, job.progress, job.cancelled)
            if got is None:
                return None
            f, s11, s21 = got
            if cal.covers(start, stop):
                s11, s21 = cal.apply(f, s11, s21)
            return f, s11, s21

        self.app.run(work, self.finished, self.bar, self.failed)

    def finished(self, data):
        self.go.setText("Messen")
        if data is not None:
            self.data = data
            self.redraw()
            self.btn_image.setEnabled(True)
            self.btn_file.setEnabled(True)
            if self.live.isChecked() and self.isVisible():
                QtCore.QTimer.singleShot(100, lambda: self.live.isChecked() and not self.app.busy() and self.measure())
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
        path, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Bild speichern", name, "Bild (*.png)")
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
    title = "Antenne abgleichen"
    steps = ("1.  Funkgerät abstecken, Antenne (mit Kabel) an PORT 1.     2.  Band und Antennenart wählen.     "
             "3.  „Messen“ drücken.")
    ports = ("Antennenkabel → Antenne",)
    intro = ("Band wählen und messen. Du bekommst ein Urteil, die Resonanzfrequenz und den Hinweis, "
             "ob die Antenne zu lang oder zu kurz ist.\n\nSWR 1 ist ideal, bis 2 ist gut.")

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
            row.addWidget(label(text))
            row.addWidget(widget)
            row.addSpacing(16)
        row.addStretch()
        self.options.addLayout(row)
        self.kind.currentIndexChanged.connect(lambda _=0: self.data and self.redraw())
        self.goal.valueChanged.connect(lambda _=0: self.data and self.redraw())
        self.length.valueChanged.connect(lambda _=0: self.data and self.redraw())
        self.keep = button("Kurve merken", self.remember, checkable=True)
        self.views.addWidget(self.keep)
        self.chips(["SWR", "Rückflussdämpfung", "Impedanz"], self.set_view, self.views)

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

    def redraw(self):
        f, s11, _ = self.data
        band = self.limits()
        if self.view == 0:
            s = core.swr(s11)
            top = 3.5 if s.min() < 2 and s.max() < 3.5 else min(10.0, max(4.0, float(np.ceil(np.percentile(s, 90)))))
            curves = [("SWR", s, ACCENT)]
            if self.memory is not None and len(self.memory[0]) == len(f) and self.memory[0][0] == f[0]:
                curves.insert(0, ("vorher", core.swr(self.memory[1]), DIM))
            self.chart.set(f, curves, (1, top), "SWR (tiefer ist besser)", band, 2.0)
        elif self.view == 1:
            rl = -20 * np.log10(np.maximum(np.abs(s11), 1e-4))
            top = float(np.ceil((rl.max() + 2) / 10) * 10)
            self.chart.set(f, [("Rückflussdämpfung", rl, ACCENT)], (0, top), "dB (mehr ist besser)", band, 9.54)
        else:
            z = core.impedance(s11)
            lim = float(min(500, max(100, np.percentile(np.abs(z), 95))))
            self.chart.set(f, [("R (Wirkanteil)", z.real, ACCENT), ("X (Blindanteil)", z.imag, BLUE)],
                           (-lim, lim), "Ω", band)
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
    title = "Kabel prüfen"
    steps = ("1.  Kabel an PORT 1 anschließen, das ferne Ende offen lassen.     2.  Kabeltyp wählen.     "
             "3.  „Messen“ drücken (dauert etwa 25 Sekunden).")
    ports = ("Kabel → fernes Ende offen",)
    intro = ("Misst die Länge eines Kabels oder findet, in welcher Entfernung ein Kurzschluss oder "
             "Bruch liegt. Messbar bis etwa 180 m.")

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
        self.chart.set(dist[:n], [("Reflexion", h[:n] * 100, ACCENT)],
                       (0, max(20.0, float(h[:n].max()) * 115)), "Reflexion in %",
                       xfmt=lambda v: f"{num(v)} m")
        todo = ["Stimmt die Länge mit dem echten Kabel überein? Wenn die Stelle viel näher liegt, ist das Kabel "
                "dort geknickt, gequetscht oder gebrochen.",
                "Stecker am nahen und fernen Ende prüfen – das sind die häufigsten Fehlerstellen.",
                "Ist die Dämpfung deutlich höher als im Datenblatt, ist oft Wasser im Kabel: austauschen."]
        self.result.show_result(verdict, level, rows, hint, todo)


class FilterPage(Page):
    title = "Filter und Durchgang messen"
    steps = ("1.  Eingang des Prüflings an PORT 1, Ausgang an PORT 2.     2.  Bereich einstellen.     "
             "3.  „Messen“ drücken.")
    ports = ("Eingang Prüfling", "Ausgang Prüfling")
    intro = ("Zeigt, wie viel Signal durch ein Filter, Kabel oder Dämpfungsglied kommt. "
             "0 dB heißt: alles kommt an. −20 dB heißt: nur noch ein Hundertstel der Leistung.")

    def __init__(self, app):
        super().__init__(app)
        self.presets = [("Kurzwelle", 1, 60), ("2 m", 100, 200), ("70 cm", 380, 500), ("Alles bis 900", 1, 900)]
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

    def redraw(self):
        f, _s11, s21 = self.data
        db, verdict, level, rows = core.filter_report(f, s21)
        low = float(max(-90, np.floor((db.min() - 5) / 10) * 10))
        top = float(max(5, np.ceil((db.max() + 3) / 5) * 5))
        self.chart.set(f, [("Durchgang", db, ACCENT)], (low, top), "dB")
        self.result.show_result(verdict, level, rows, "Mit der Maus über die Kurve fahren, um Werte abzulesen.")


STEPS = [
    ("open", "OFFEN anschließen", "Das Normal „OFFEN“ an PORT 1 schrauben."),
    ("short", "KURZSCHLUSS anschließen", "Das Normal „KURZSCHLUSS“ an PORT 1 schrauben."),
    ("load", "DUMMYLOAD anschließen", "Den 50-Ω-Dummyload an PORT 1 schrauben."),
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
        self.head.setStyleSheet("font-size:22pt; font-weight:700;")
        self.text = label(wrap=True)
        self.text.setStyleSheet("font-size:14pt;")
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
            self.step = 0
            self.show_step()
            return
        key = STEPS[self.step][0]
        segments = core.CAL_PLANS[self.plan.currentData()][1]
        self.go.setEnabled(False)
        self.go.setText("Misst …")

        def work(job):
            freqs, values = [], []
            for n, (a, b, points) in enumerate(segments):
                got = core.sweep(self.app.device, a, b, points,
                                 lambda p, n=n: job.progress((n + p) / len(segments)), job.cancelled)
                if got is None:
                    return None
                freqs.append(got[0])
                values.append(got[2] if key in ("isolation", "through") else got[1])
            return np.concatenate(freqs), np.concatenate(values)

        self.app.run(work, self.measured, self.bar, self.show_step)

    def measured(self, data):
        if data is None or self.step < 0:
            return
        self.new.freq = data[0]
        setattr(self.new, STEPS[self.step][0], data[1])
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
        self.app.cal = self.new
        self.new.save()
        self.app.update_status()
        self.overview()
        self.head.setText("✔ Fertig kalibriert")

    def abort(self):
        self.app.cancel()
        self.new = None
        self.overview()


class Para(QtWidgets.QLabel):
    """Umbrochener Absatz, der immer seine volle Hoehe bekommt."""

    def __init__(self, text):
        super().__init__(text)
        self.setWordWrap(True)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.setMinimumHeight(self.heightForWidth(self.width()))


class HelpPage(QtWidgets.QScrollArea):
    def __init__(self):
        super().__init__()
        self.setWidgetResizable(True)
        self.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        inner = QtWidgets.QWidget()
        self.setWidget(inner)
        box = QtWidgets.QVBoxLayout(inner)
        box.setContentsMargins(24, 18, 24, 18)
        box.setSpacing(14)
        box.setSizeConstraint(QtWidgets.QLayout.SizeConstraint.SetMinimumSize)
        box.addWidget(label("Verstehen", "title"))
        for head, text in advice.HELP:
            card = QtWidgets.QFrame()
            card.setObjectName("card")
            card.setMaximumWidth(950)
            cl = QtWidgets.QVBoxLayout(card)
            cl.setContentsMargins(20, 14, 20, 16)
            h = label(head)
            h.setStyleSheet(f"font-size:15pt; font-weight:700; color:{ACCENT};")
            cl.addWidget(h)
            for line in text.split("\n"):  # je Zeile ein Feld: Qt schneidet lange Bloecke sonst ab
                if line:
                    cl.addWidget(Para(line))
                else:
                    cl.addSpacing(10)
            box.addWidget(card)
        box.addStretch()


class Job(QtCore.QObject):
    """Messung im Hintergrund, damit das Fenster bedienbar bleibt."""

    step = QtCore.Signal(float)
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
        self.setWindowTitle("DipStick PC")
        self.setStyleSheet(STYLE)
        self.device = device or core.Device()
        self.cal = cal if cal is not None else core.Calibration.load_file()
        self.job = None
        self.connected = False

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
        head = label("DipStick PC")
        head.setStyleSheet(f"font-size:19pt; font-weight:800; color:{ACCENT}; background:transparent;")
        sl.addWidget(head)
        sl.addSpacing(14)
        self.stack = QtWidgets.QStackedWidget()
        self.pages = [AntennaPage(self), CablePage(self), FilterPage(self), CalPage(self), HelpPage()]
        self.nav = QtWidgets.QButtonGroup(self)
        for i, (name, page) in enumerate(zip(
                ("Antenne abgleichen", "Kabel prüfen", "Filter / Durchgang", "Kalibrieren", "Verstehen"), self.pages)):
            self.stack.addWidget(page)
            b = button(name, lambda i=i: self.show_page(i), "nav", True)
            self.nav.addButton(b)
            sl.addWidget(b)
        self.nav.buttons()[0].setChecked(True)
        sl.addStretch()
        self.cal_state = label(wrap=True)
        self.dev_state = label(wrap=True)
        self.retry = button("Neu verbinden", self.connect_device)
        sl.addWidget(self.cal_state)
        sl.addSpacing(10)
        sl.addWidget(self.dev_state)
        sl.addWidget(self.retry)
        row.addWidget(side)
        row.addWidget(self.stack, 1)
        self.update_status()

    def show_page(self, i):
        self.cancel()
        if self.stack.currentIndex() == 3:
            self.pages[3].abort()
        self.stack.setCurrentIndex(i)

    def update_status(self):
        if self.cal.valid:
            ports = "PORT 1 + 2" if self.cal.two_port else "PORT 1"
            self.cal_state.setText(f"● Kalibriert ({ports})")
            self.cal_state.setStyleSheet(f"color:{ACCENT}; background:transparent;")
        else:
            self.cal_state.setText("● Nicht kalibriert")
            self.cal_state.setStyleSheet(f"color:{WARN}; background:transparent;")
        if self.connected:
            self.dev_state.setText(f"● LiteVNA verbunden ({self.device.port})")
            self.dev_state.setStyleSheet(f"color:{ACCENT}; background:transparent;")
        else:
            self.dev_state.setText("● Kein Gerät")
            self.dev_state.setStyleSheet(f"color:{BAD}; background:transparent;")
        self.retry.setVisible(not self.connected)

    # --- Hintergrundarbeit ----------------------------------------------
    def busy(self):
        return self.job is not None

    def cancel(self):
        if self.job:
            self.job.stop = True

    def run(self, work, done, bar=None, failed=None):
        if self.job:  # das laufende Haeppchen zuerst beenden lassen
            self.job.stop = True
            QtCore.QTimer.singleShot(150, lambda: self.run(work, done, bar, failed))
            return

        def task(job):
            if not self.connected:
                self.device.connect()
                self.connected = True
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
            if error is not None:
                self.connected = False
                self.device.close()
                self.update_status()
                if failed:
                    failed()
                self.problem(error)
                return
            self.update_status()
            done(None if job.stop else result)

        job.done.connect(finished, Qt.ConnectionType.QueuedConnection)
        job.thread.start()

    def connect_device(self):
        self.dev_state.setText("Verbinde …")
        self.run(lambda job: True, lambda _r: None)

    def problem(self, error):
        text = str(error)
        if "PermissionError" in text or "Zugriff" in text or "could not open" in text:
            text = ("Der Anschluss ist belegt.\n\nIst NanoVNA-Saver noch geöffnet? "
                    "Bitte dort schließen und dann „Neu verbinden“ drücken.")
        self.last_error = text
        QtWidgets.QMessageBox.warning(self, "DipStick PC", text)

    def closeEvent(self, event):
        self.cancel()
        if self.job:
            self.job.thread.join(5)
        self.device.close()
        event.accept()


def main():
    app = QtWidgets.QApplication(sys.argv)
    app.setStyle("Fusion")
    translator = QtCore.QTranslator(app)
    if translator.load("qtbase_de", QtCore.QLibraryInfo.path(QtCore.QLibraryInfo.LibraryPath.TranslationsPath)):
        app.installTranslator(translator)
    window = Main()
    window.resize(1400, 860)
    window.showMaximized()
    QtCore.QTimer.singleShot(200, window.connect_device)
    app.exec()
