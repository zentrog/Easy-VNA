"""Geraet, Kalibrierung und Auswertung - ohne Oberflaeche."""

import json
import math
import os
import re
import shutil
import sys
import time
from pathlib import Path
from struct import pack, unpack_from

import numpy as np

from . import cables

C0 = 299_792_458.0

# Name, Anfang, Ende (MHz), uebliche Sendeleistung in Watt - Amateurfunk (Region 1) und CB
BANDS = [
    ("CB 1–40", 26.965, 27.405, 4), ("CB 1–80", 26.565, 27.405, 4),
    ("160 m", 1.81, 2.0, 100), ("80 m", 3.5, 3.8, 100), ("60 m", 5.3515, 5.3665, 15), ("40 m", 7.0, 7.2, 100),
    ("30 m", 10.1, 10.15, 100), ("20 m", 14.0, 14.35, 100), ("17 m", 18.068, 18.168, 100),
    ("15 m", 21.0, 21.45, 100), ("12 m", 24.89, 24.99, 100), ("10 m", 28.0, 29.7, 100),
    ("6 m", 50.0, 52.0, 100), ("4 m", 70.15, 70.21, 25), ("2 m", 144.0, 146.0, 50), ("70 cm", 430.0, 440.0, 50),
]

def load_bands():
    """Eigene Baender des Nutzers an die Liste anhaengen (Datei baender.json im Datenordner)."""
    try:
        for name, lo, hi, watt in json.loads((data_dir() / "baender.json").read_text(encoding="utf-8")):
            BANDS.append((str(name), float(lo), float(hi), float(watt)))
    except (OSError, ValueError, TypeError):
        pass


def add_band(name, lo, hi, watt=10):
    path = data_dir() / "baender.json"
    try:
        own = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        own = []
    own.append([name, lo, hi, watt])
    path.write_text(json.dumps(own, ensure_ascii=False), encoding="utf-8")
    BANDS.append((name, lo, hi, watt))


CABLES = [(name, c.vf) for name, c in cables.CABLES.items()] + list(cables.GENERIC)

# Kalibrierraster als Abschnitte (Start Hz, Stopp Hz, Punkte), je Abschnitt eine Messung
CAL_PLANS = {
    "funk": ("Bis 900 MHz (Kurzwelle bis 70 cm)", [(500_000, 900_000_000, 1801)]),
    "voll": ("Bis 6,3 GHz (dauert deutlich laenger)",
             [(500_000, 900_000_000, 1801), (903_000_000, 6_300_000_000, 1800)]),
}

CHUNK = 201
PHASE_FIX = False  # True: Firmware ab V1.7 (Phase richtig); aeltere SimpleVNA-Kalibrierungen sind dann ungueltig
IM_GERAET = False  # True: das Geraet kalibriert selbst (Textgeraete), SimpleVNA rechnet dann nicht noch einmal
MAX_DATEI = 50_000_000  # Byte; eine groessere Messdatei oeffnen wir nicht


def data_dir() -> Path:
    base = os.environ.get("APPDATA") or str(Path.home() / ".config")
    d = Path(base) / "EasyVNA"
    old = Path(base) / "DipStickPC"
    if not d.exists() and old.is_dir():  # Kalibrierung und Aussehen der Vorfassung uebernehmen
        shutil.copytree(old, d)
    d.mkdir(parents=True, exist_ok=True)
    return d


def present():
    """Angeschlossene VNA als {Anschluss: Seriennummer}. Die Nummer ist die Kennung des Chips."""
    from serial.tools import list_ports
    return {p.device: p.serial_number or "" for p in list_ports.comports()
            if (p.vid, p.pid) == (0x04B4, 0x0008)}


def usb_liste():
    """Serielle USB-Geraete mit Kennung als Text fuer Fehlermeldungen (hilft bei \"nicht erkannt\"-Meldungen)."""
    try:
        from serial.tools import list_ports
        zeilen = [f"  {p.device}: {p.vid:04X}:{p.pid:04X} {p.description}" for p in list_ports.comports()
                  if p.vid is not None and p.pid is not None]
    except Exception:  # Anzeige ist nur eine Zugabe
        return ""
    if not zeilen:
        return "\n\nAm Rechner ist kein serielles USB-Geraet zu sehen (anderes Kabel oder nur zum Laden?)."
    return "\n\nGefundene serielle USB-Geraete (VID:PID), bitte bei Meldungen mitschicken:\n" + "\n".join(zeilen)


def present_andere():
    """Angeschlossene Geraete, die wir vom USB-Namen her kennen, aber nicht von selbst verbinden (nicht LiteVNA).
    {Anschluss: (vid, pid)}"""
    from serial.tools import list_ports
    from . import geraete
    bekannt = {u for p in geraete.PROFILE if p.protokoll == "text" for u in p.usb}
    return {p.device: (p.vid, p.pid) for p in list_ports.comports() if (p.vid, p.pid) in bekannt}


class NeedsConfirm(Exception):
    """Das Geraet ist nicht sicher erkannt: erst nach Bestaetigung des Nutzers ("Ich bin sicher") verbinden."""

    def __init__(self, erkennung):
        super().__init__("Das Gerät ist nicht sicher erkannt.")
        self.erkennung = erkennung


class OtherDevice(Exception):
    """Es haengt ein anderes Geraet dran, als die geladene Kalibrierung erwartet."""


def cal_path(serial=""):
    """Ablage der Kalibrierung: allgemein oder fuer ein bestimmtes Geraet."""
    safe = "".join(c for c in serial if c.isalnum())
    return data_dir() / (f"kalibrierung_{safe}.npz" if safe else "kalibrierung.npz")


def cal_for(cal, serial):
    """Passende Kalibrierung zum Geraet; None, wenn die geladene bleiben kann."""
    if not serial or (cal.valid and cal.device == serial):
        return None
    stored = Calibration.load_safe(cal_path(serial))
    if stored.valid:
        return stored
    if cal.valid and cal.device:  # gehoert nachweislich zu einem anderen Geraet
        return Calibration()
    return None


class Device:
    """LiteVNA 64 ueber die Geraeteklassen von NanoVNA-Saver."""

    def __init__(self):
        self.vna = None
        self.port = ""
        self.serial = ""
        self.erkennung = None  # geraete.Erkennung nach connect()
        self._doubt = 0  # Punkte, vor denen das Geraet gewarnt hat
        self.doubt_freqs = []  # und bei welchen Frequenzen

    @property
    def doubt(self):
        return self._doubt

    @doubt.setter
    def doubt(self, n):
        self._doubt = n
        if not n:
            self.doubt_freqs = []

    def connect(self, bestaetigt=False):
        """Verbinden. Geraete der NanoVNA-Familie nur, wenn sicher erkannt oder vom Nutzer bestaetigt."""
        global IM_GERAET, PHASE_FIX
        from NanoVNASaver.Hardware.Hardware import get_interfaces, get_VNA

        self.close()
        found = get_interfaces()
        if not found:
            if present() and sys.platform.startswith("linux"):  # Geraet da, aber keine Rechte
                raise IOError("LiteVNA gefunden, aber kein Zugriff erlaubt.\nEinmal im Programmordner "
                              "„sudo ./installieren.sh“ ausführen und das Gerät neu einstecken.")
            raise IOError("Kein VNA gefunden.\nPer USB anschließen und einschalten." + usb_liste())
        iface = found[0]
        iface.open()
        iface.timeout = 0.05
        self.vna = get_VNA(iface)
        self.port = iface.port
        self.serial = present().get(iface.port, "")
        self.erkennung = self._erkenne(iface.port)
        if self.text_family and not bestaetigt and self.erkennung.profil is None:
            self.close()
            raise NeedsConfirm(self.erkennung)
        IM_GERAET = self.text_family
        if not self.text_family:
            try:
                m = re.search(r"SimpleVNA.*?\bV(\d+)\.(\d+)", self.firmware_text())
            except Exception:
                m = None
            PHASE_FIX = bool(m and (int(m.group(1)), int(m.group(2))) >= (1, 7))
        else:
            PHASE_FIX = False

    def _erkenne(self, port):
        """Geraeteerkennung (nur lesend), siehe geraete.py."""
        from serial.tools import list_ports
        from . import geraete
        vid = pid = 0
        for p in list_ports.comports():
            if p.device == port:
                vid, pid = p.vid or 0, p.pid or 0
        try:
            text = self.firmware_text()
        except Exception:  # Antwort nicht lesbar: dann zaehlt nur die USB-Kennung
            text = ""
        return geraete.erkenne(vid, pid, text, self.model() if self.text_family else "")

    def close(self):
        global IM_GERAET
        IM_GERAET = False
        if self.vna is not None:
            try:
                self.vna.disconnect()
            except Exception:  # Geraet schon abgezogen
                pass
        self.vna = None

    def _ask(self, request, count, timeout=1.0):
        """Befehl ans Geraet, genau count Bytes Antwort."""
        serial = self.vna.serial
        old = serial.timeout
        with serial.lock:
            serial.timeout = timeout
            try:
                serial.write(bytes(8))  # Protokoll in den Grundzustand
                time.sleep(0.05)
                serial.reset_input_buffer()
                serial.write(request)
                data = serial.read(count) if count else b""
            finally:
                serial.timeout = old
        if len(data) != count:
            raise IOError("Das Geraet hat nicht vollstaendig geantwortet.")
        return data

    def firmware_text(self):
        """Versionszeile der Firmware ('' bei anderer Firmware)."""
        if self.text_family:
            return ""
        serial = self.vna.serial
        old = serial.timeout
        with serial.lock:
            serial.timeout = 0.5
            try:
                serial.write(bytes(8))
                time.sleep(0.1)
                serial.reset_input_buffer()
                serial.write(b"\rversion\r")
                text = serial.read(300).decode("latin-1", "replace")
                serial.reset_input_buffer()
            finally:
                serial.timeout = old
        return next((line.strip() for line in text.splitlines() if "for LiteVNA" in line), "")

    def identity(self):
        """Hardware-Kennung aus den Registern 0xF0 bis 0xF4 des NanoVNA-V2-Protokolls.
        Gibt auch bei einem Fehler zurueck, was bis dahin gelesen wurde (Name -> Zahl)."""
        out = {}
        if self.text_family:
            return out
        for name, reg in (("Bauart", 0xF0), ("Protokoll", 0xF1), ("Hardware", 0xF2),
                          ("FW-Haupt", 0xF3), ("FW-Neben", 0xF4)):
            try:
                out[name] = self._ask(bytes((0x10, reg)), 1, 0.3)[0]
            except (IOError, OSError, AttributeError, ValueError):
                break
        return out

    def battery(self):
        """Akkuspannung in Volt (Register 0x5C der SimpleVNA-Firmware, Millivolt)."""
        if self.text_family:
            raise IOError(f"Das Gerät ({self.model()}) meldet die Akkuspannung nicht an das Programm.")
        return int.from_bytes(self._ask(bytes((0x11, 0x5C)), 2), "little") / 1000

    def screenshot(self):
        """Geraetebildschirm als (Breite, Hoehe, RGB565-Bytes, hohes Byte zuerst)."""
        if self.text_family:
            raise IOError(f"Das Bildschirmfoto ist für das Gerät ({self.model()}) noch nicht eingebaut.")
        serial = self.vna.serial
        with serial.lock:
            head = self._ask(bytes((0x20, 0xEE, 0)), 5, 3.0)
            width, height = int.from_bytes(head[:2], "little"), int.from_bytes(head[2:4], "little")
            if not (0 < width <= 1024 and 0 < height <= 1024 and head[4] == 16):
                raise IOError("Diese Firmware liefert kein Bildschirmfoto.")
            old = serial.timeout
            serial.timeout = 10
            try:
                data = serial.read(width * height * 2)
            finally:
                serial.timeout = old
        if len(data) != width * height * 2:
            raise IOError("Das Bildschirmfoto kam unvollstaendig an.")
        return width, height, data

    @property
    def text_family(self):
        """True bei Geraeten mit der Textsprache der NanoVNA-Familie (NanoVNA-F V2, SV4401A, H, H4 ...).
        Der LiteVNA 64 und die V2-Familie sprechen dagegen das Binaerprotokoll."""
        return self.vna is not None and hasattr(self.vna, "sweep_method")

    def model(self):
        return getattr(self.vna, "name", "") or "VNA"

    def chunk_size(self, points):
        """Punkte je Messabschnitt. LiteVNA: wie bisher. Textsprache: nur Anzahlen, die das Geraet kennt."""
        if not self.text_family:
            return min(CHUNK, points)
        valid = sorted(getattr(self.vna, "valid_datapoints", (101,)))
        fit = [n for n in valid if n <= points]
        if not fit:
            raise IOError(f"Dieses Gerät misst mindestens {valid[0]} Punkte.")
        return fit[-1]

    def _segment_text(self, start, stop, points, part=None, cancelled=lambda: False):
        """Messabschnitt ueber die Textsprache der NanoVNA-Familie (ueber die Geraeteklasse von NanoVNA-Saver).
        Das Geraet liefert die Werte mit seiner eigenen Kalibrierung."""
        if cancelled():
            return None
        vna = self.vna
        vna.datapoints = int(points)
        vna.setSweep(int(start), int(stop))
        time.sleep(0.1 + 0.004 * points)  # das Geraet braucht einen Moment fuer den Durchlauf
        if vna.sweep_method != "scan_mask":
            freqs = vna.read_frequencies()
            step = (stop - start) / max(points - 1, 1)
            if len(freqs) != points or abs(freqs[0] - start) > max(step, 1e3) or abs(freqs[-1] - stop) > max(step, 1e3):
                raise IOError("Das Gerät hat nicht den gewünschten Frequenzbereich gemessen.\nBitte noch einmal messen.")
        if cancelled():
            return None
        s11 = np.array(vna.readValues("data 0"), complex)
        s21 = np.array(vna.readValues("data 1"), complex)
        if len(s11) != points or len(s21) != points:
            raise IOError("Das Gerät hat unvollständige Daten geliefert.")
        if part:
            part(s11, s21)
        return s11, s21

    def segment(self, start, stop, points, part=None, cancelled=lambda: False):
        """Bis zu 255 Punkte messen. part(s11, s21) bekommt laufend die schon gemessenen Punkte.

        Die Befehle gehen ohne feste Wartezeiten ans Geraet; gemessen wird dort unveraendert.
        Liefert None, wenn abgebrochen wurde.
        """
        if self.text_family:
            return self._segment_text(start, stop, points, part, cancelled)
        serial = self.vna.serial
        step = (stop - start) / (points - 1)
        s11 = np.zeros(points, complex)
        s21 = np.zeros(points, complex)
        raw, done, shown = b"", 0, time.monotonic()
        with serial.lock:
            old = serial.timeout
            serial.timeout = 0.05
            try:
                serial.reset_input_buffer()
                serial.write(bytes(8) + pack("<BBQ", 0x23, 0x00, int(start)) + pack("<BBQ", 0x23, 0x10, int(step))
                             + pack("<BBH", 0x21, 0x20, points) + pack("<BBB", 0x20, 0x30, 0))
                serial.write(pack("<BBB", 0x18, 0x30, points))
                last = time.monotonic()
                while done < points:
                    if cancelled():
                        serial.write(pack("<BBB", 0x20, 0x30, 0))  # Geraet soll aufhoeren
                        time.sleep(0.1)
                        serial.reset_input_buffer()
                        return None
                    got = serial.read(max(32, min(serial.in_waiting, (points - done) * 32)))
                    if got:
                        last = time.monotonic()
                    elif time.monotonic() - last > 3:
                        raise IOError("Das Geraet hat unvollstaendige Daten geliefert.")
                    raw += got
                    while len(raw) >= 32 and done < points:
                        fr, fi, ar, ai, br, bi, index = unpack_from("<iiiiiih", raw)
                        point_flags = raw[26]
                        raw = raw[32:]
                        if index != done:
                            raise IOError("Das Geraet hat fehlerhafte Daten geliefert.")
                        if not (fr or fi):
                            raise IOError(f"Messfehler am Geraet bei {fmt_freq(start + step * done)}.\n"
                                          "Die Messung wurde abgebrochen, damit kein falscher Wert angezeigt wird. "
                                          "Bitte noch einmal messen.")
                        if point_flags:
                            self.doubt += 1
                            self.doubt_freqs.append(start + step * done)
                        s11[done] = complex(ar, ai) / complex(fr, fi)
                        s21[done] = complex(br, bi) / complex(fr, fi)
                        done += 1
                    if part and done and time.monotonic() - shown > 0.1:
                        shown = time.monotonic()
                        part(s11[:done], s21[:done])
            finally:
                serial.timeout = old
        return s11, s21


def sweep(device, start, stop, points, progress=None, cancelled=lambda: False, partial=None):
    """Messung in Haeppchen; liefert Frequenzen, S11, S21 (unkalibriert)."""
    freqs = np.linspace(start, stop, points).round()
    s11 = np.zeros(points, complex)
    s21 = np.zeros(points, complex)
    size = device.chunk_size(points)
    starts = list(range(0, points - size + 1, size))
    if starts[-1] + size < points:
        starts.append(points - size)
    for n, i in enumerate(starts):
        if cancelled():
            return None

        def part(a, b, i=i, n=n):
            k = i + len(a)
            s11[i:k], s21[i:k] = a, b
            if progress:
                progress((n + len(a) / size) / len(starts))
            if partial:
                partial(freqs, s11[:k].copy(), s21[:k].copy())

        got = device.segment(float(freqs[i]), float(freqs[i + size - 1]), size, part, cancelled)
        if got is None:
            return None
        s11[i:i + size], s21[i:i + size] = got
        if progress:
            progress((n + 1) / len(starts))
    return freqs, s11, s21


def sweep_advanced(device, start, stop, points, averages=1, discard=0, log=False, progress=None,
                   cancelled=lambda: False, partial=None):
    """Mehrfach messen, Ausreisser verwerfen, mitteln; wahlweise logarithmische Abschnitte."""
    if log:
        # Das Geraet misst je Abschnitt gleichmaessig; viele kurze Abschnitte naehern die Teilung an
        n = max(1, min(points // 11, 20))
        edges = np.geomspace(start, stop, n + 1)
        parts = []
        for k in range(n):
            per = points // n + (1 if k < points % n else 0)
            hi = edges[k + 1] - (edges[k + 1] - edges[k]) / per if k < n - 1 else stop
            parts.append((edges[k], hi, per))
    else:
        parts = [(start, stop, points)]
    runs = []
    for r in range(averages):
        fs, a, b = [], [], []
        for k, (lo, hi, pts) in enumerate(parts):
            got = sweep(device, lo, hi, pts,
                        (lambda p, r=r, k=k: progress((r + (k + p) / len(parts)) / averages)) if progress else None,
                        cancelled, partial if averages == 1 and not log else None)
            if got is None:
                return None
            fs.append(got[0])
            a.append(got[1])
            b.append(got[2])
        runs.append((np.concatenate(fs), np.concatenate(a), np.concatenate(b)))
    f = runs[0][0]
    out = []
    for n in (1, 2):
        stack = np.array([r[n] for r in runs])
        keep = max(1, len(runs) - discard)
        order = np.argsort(np.abs(stack - stack.mean(axis=0)), axis=0)[:keep]
        out.append(np.take_along_axis(stack, order, axis=0).mean(axis=0))
    return f, out[0], out[1]


def load_touchstone(path):
    """S1P oder S2P lesen -> (Frequenzen, S11, S21)."""
    scale, mode, ref, rows = 1e9, "MA", 50.0, []
    path = Path(path)
    if path.stat().st_size > MAX_DATEI:
        raise ValueError(f"Die Datei ist zu groß ({path.stat().st_size // 1_000_000} MB, "
                         f"erlaubt sind {MAX_DATEI // 1_000_000} MB).")
    for n, line in enumerate(path.read_text(encoding="latin-1").splitlines(), 1):
        line = line.split("!")[0].strip()
        if not line:
            continue
        if line.startswith("#"):
            t = line[1:].upper().split()
            scale = next((v for k, v in (("GHZ", 1e9), ("MHZ", 1e6), ("KHZ", 1e3), ("HZ", 1)) if k in t), 1e9)
            mode = next((m for m in ("RI", "MA", "DB") if m in t), "MA")
            if "R" in t[:-1]:
                ref = float(t[t.index("R") + 1])
            continue
        try:
            rows.append([float(x) for x in line.split()])
        except ValueError:
            raise ValueError(f"Zeile {n} ist keine Messzeile: {line[:40]!r}") from None
    if not rows or ref != 50.0:
        raise ValueError("Keine lesbaren 50-Ohm-Messdaten in der Datei.")
    if len({len(r) for r in rows}) != 1 or len(rows[0]) < 3:
        raise ValueError("Die Zeilen der Datei haben unterschiedlich viele Spalten oder zu wenige.")

    def cplx(x, y):
        if mode == "RI":
            return x + 1j * y
        mag = 10 ** (x / 20) if mode == "DB" else x
        return mag * np.exp(1j * np.radians(y))

    t = np.array(rows).T
    f = t[0] * scale
    if not np.all(np.isfinite(t)) or np.any(np.diff(f) <= 0):
        raise ValueError("Die Frequenzen müssen aufsteigend sein, und alle Werte müssen Zahlen sein.")
    s11 = cplx(t[1], t[2])
    s21 = cplx(t[3], t[4]) if len(t) >= 5 else np.zeros_like(s11)
    return f, s11, s21


def interp(x, xp, fp):
    return np.interp(x, xp, fp.real) + 1j * np.interp(x, xp, fp.imag)


class Calibration:
    """Offen/Kurzschluss/Dummyload an Port 1, wahlweise Isolation und Durchgang."""

    KEYS = ("freq", "open", "short", "load", "through", "isolation", "thrurefl")
    # Werte der Normale; 0 bedeutet ideal
    STD = {"load_r": 50.0, "load_l_nh": 0.0, "load_c_pf": 0.0, "open_c_ff": 0.0, "open_ps": 0.0,
           "short_l_ph": 0.0, "short_ps": 0.0}

    def __init__(self):
        self.freq = None
        self.open = self.short = self.load = None
        self.through = self.isolation = self.thrurefl = None
        self.std = dict(self.STD)
        self.note = ""
        self.device = ""  # Seriennummer des Geraets, mit dem gemessen wurde
        self.phase_neu = PHASE_FIX  # mit der korrigierten Phase (Firmware ab V1.7) gemessen

    @property
    def phase_alt(self):
        """Kalibrierung stammt aus der Zeit vor der Phasenkorrektur und passt nicht zur neuen Firmware."""
        return self.freq is not None and PHASE_FIX and not self.phase_neu

    @property
    def valid(self):
        if self.phase_alt:
            return False
        if self.freq is None or len(self.freq) < 2 or not np.all(np.diff(self.freq) > 0):
            return False
        need = [self.open, self.short, self.load]
        extra = [v for v in (self.through, self.isolation, self.thrurefl) if v is not None]
        return (all(v is not None for v in need)
                and all(np.shape(v) == np.shape(self.freq) and np.all(np.isfinite(v)) for v in need + extra))

    @property
    def two_port(self):
        return self.valid and self.through is not None and self.isolation is not None

    def covers(self, start, stop):
        return self.valid and start >= self.freq[0] - 1000 and stop <= self.freq[-1] + 1000

    def check(self):
        """Grobe Verwechslungen der Normale erkennen; gibt Text oder None zurueck."""
        ref = np.median(abs(self.open - self.short))
        if ref < 1e-3:
            return "OFFEN und KURZSCHLUSS sind gleich. Bitte neu kalibrieren."
        if np.median(abs(self.open - self.load)) < 0.3 * ref:
            return "OFFEN und DUMMYLOAD sehen fast gleich aus. War das richtige Teil dran?"
        if np.median(abs(self.short - self.load)) < 0.3 * ref:
            return "KURZSCHLUSS und DUMMYLOAD sehen fast gleich aus. War das richtige Teil dran?"
        return None

    def ideal(self, f):
        """Wahre Reflexion der drei Normale bei den Frequenzen f."""
        v = self.std
        w = 2 * np.pi * f
        zo = 1j * w * v["open_c_ff"] * 1e-15 * 50
        g_open = (1 - zo) / (1 + zo) * np.exp(-2j * w * v["open_ps"] * 1e-12)
        zs = 1j * w * v["short_l_ph"] * 1e-12 / 50
        g_short = (zs - 1) / (zs + 1) * np.exp(-2j * w * v["short_ps"] * 1e-12)
        zl = v["load_r"] / (1 + 1j * w * v["load_r"] * v["load_c_pf"] * 1e-12) + 1j * w * v["load_l_nh"] * 1e-9
        g_load = (zl - 50) / (zl + 50)
        return g_open, g_short, g_load

    def terms(self):
        """Fehlerterme an den Kalibrierpunkten: m = e00 + g*m*e11 - g*delta."""
        gs = self.ideal(self.freq)
        ms = (self.open, self.short, self.load)
        mat = np.stack([np.stack([np.ones_like(m), g * m, -g], axis=1) for g, m in zip(gs, ms)], axis=1)
        e00, e11, delta = np.linalg.solve(mat, np.stack(ms, axis=1)[..., None])[..., 0].T
        return e00, e11, delta

    def apply(self, freqs, s11, s21):
        if not self.valid or IM_GERAET:  # Textgeraete liefern schon kalibrierte Werte
            return s11, s21
        e00, e11, delta = (interp(freqs, self.freq, v) for v in self.terms())
        den = s11 * e11 - delta
        out11 = (s11 - e00) / den
        out21 = s21
        if self.two_port:
            thru = interp(freqs, self.freq, self.through)
            iso = interp(freqs, self.freq, self.isolation)
            if self.thrurefl is None:
                out21 = (s21 - iso) / (thru - iso)
            else:  # beruecksichtigt die Anpassung beider Anschluesse
                track = e00 * e11 - delta
                g7 = interp(freqs, self.freq, self.thrurefl) - e00
                e22 = g7 / (g7 * e11 + track)
                e10e32 = (thru - iso) * (1 - e11 * e22)
                out21 = (s21 - iso) / e10e32 * (track / den)
        return out11, out21

    def check(self):
        """Geladene Kalibrierdaten auf Brauchbarkeit prüfen, sonst ValueError in Klartext."""
        if self.freq is None:
            return self
        f = np.asarray(self.freq)
        if f.ndim != 1 or len(f) < 2 or not np.all(np.isfinite(f)) or np.any(np.diff(f) <= 0):
            raise ValueError("Die Frequenzen der Kalibrierung sind unbrauchbar (nicht aufsteigend oder keine Zahlen).")
        for k in self.KEYS[1:]:
            v = getattr(self, k)
            if v is None:
                continue
            if np.shape(v) != f.shape or not np.all(np.isfinite(v)):
                raise ValueError(f"Die Kalibrierdaten '{k}' sind unvollständig oder enthalten ungültige Werte.")
        return self

    def save(self, path=None):
        extra = {k: self.std[k] for k in self.std}
        data = dict(note=np.array(self.note), device=np.array(self.device),
                    phase_neu=np.array(bool(self.phase_neu)), **extra,
                    **{k: getattr(self, k) for k in self.KEYS if getattr(self, k) is not None})
        if path:
            np.savez(path, **data)
            return
        np.savez(cal_path(), **data)
        if self.device:
            np.savez(cal_path(self.device), **data)

    @classmethod
    def load_file(cls, path=None):
        path = Path(path or data_dir() / "kalibrierung.npz")
        c = cls()
        if not path.exists():
            return c
        if path.suffix.lower() == ".cal":
            return cls.load_saver(path)
        with np.load(path) as z:
            for k in cls.KEYS:
                if k in z:
                    setattr(c, k, z[k])
            for k in c.std:
                if k in z:
                    c.std[k] = float(z[k])
            if "note" in z:
                c.note = str(z["note"])
            if "device" in z:
                c.device = str(z["device"])
            c.phase_neu = bool(z["phase_neu"]) if "phase_neu" in z else False
        return c.check()

    @classmethod
    def load_safe(cls, path=None):
        """Wie load_file, aber eine kaputte Datei ergibt eine leere Kalibrierung statt eines Absturzes."""
        try:
            return cls.load_file(path)
        except Exception:  # beschädigte oder fremde Datei
            return cls()

    @classmethod
    def load_saver(cls, path):
        """Kalibrierdatei von NanoVNA-Saver (.cal) einlesen."""
        rows, names = [], []
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            if line.startswith("#") and "ShortR" in line:  # Spaltennamen, je nach Alter verschieden
                names = [w[:-1].lower() for w in line.split()[1:] if w.endswith("R") and w != "R"]
            if line.strip() and line.lstrip()[0].isdigit():
                rows.append([float(x) for x in line.split()])
        if not rows:
            raise ValueError("In der Datei stehen keine Kalibrierdaten.")
        if len({len(r) for r in rows}) != 1:
            raise ValueError("Die Zeilen der Datei haben unterschiedlich viele Spalten.")
        t = np.array(rows).T
        c = cls()
        c.freq = t[0]
        pairs = [t[i] + 1j * t[i + 1] for i in range(1, len(t) - 1, 2)]
        if len(names) != len(pairs):
            names = ["short", "open", "load", "through", "thrurefl", "isolation"][:len(pairs)]
        for name, values in zip(names, pairs):
            if name in cls.KEYS:
                setattr(c, name, values)
        if c.through is not None and c.isolation is None:
            c.isolation = np.zeros_like(c.through)
        return c.check()


def doubt_text(n, freqs=None):
    """Hinweis auf Punkte, bei denen das Geraet ein schwaches Signal gemeldet hat. Mit Frequenzbereich, damit man
    sieht, ob es nur ganz oben liegt (dort ist das Signal oft schwaecher) oder mitten im Bereich."""
    if freqs:
        lo, hi = min(freqs), max(freqs)
        wo = f" zwischen {fmt_freq(lo)} und {fmt_freq(hi)}" if hi > lo else f" bei {fmt_freq(lo)}"
        return (f"Bei {n} Messpunkten{wo} meldete das Gerät ein schwaches Signal. Das muss kein Defekt sein: "
                "bei sehr hohen Frequenzen ist das Signal oft schwächer. Die Kurve dort mit Vorsicht lesen. "
                "Liegt die Stelle mitten im Bereich, bitte die Stecker prüfen.")
    return (f"Bei {n} Messpunkten war das Signal schwach oder gestört. Die Kurve dort mit Vorsicht lesen und "
            "Stecker prüfen.")


def swr(gamma):
    m = np.minimum(np.abs(gamma), 0.999)
    return (1 + m) / (1 - m)


def impedance(gamma):
    d = 1 - gamma
    d = np.where(np.abs(d) < 1e-9, 1e-9, d)
    return 50 * (1 + gamma) / d


def fmt_freq(f):
    if f >= 1e9:
        return f"{f / 1e9:.3f} GHz".replace(".", ",")
    return f"{f / 1e6:.3f} MHz".replace(".", ",")


def num(v, digits=1):
    return f"{v:.{digits}f}".replace(".", ",")


def swr_text(v):
    return "über 50" if v > 50 else num(v, 2)


def antenna_report(freqs, gamma, band=None):
    """Urteil und Hinweise in Klartext. band = (Anfang, Ende) in Hz oder None."""
    s = swr(gamma)
    i = int(np.argmin(s))
    lo, hi = band if band else (freqs[0], freqs[-1])
    mask = (freqs >= lo - 1) & (freqs <= hi + 1)
    if not mask.any():
        mask[:] = True
    worst = float(s[mask].max())
    best_in = float(s[mask].min())
    limit = worst if band else float(s[i])
    if limit <= 1.5:
        verdict, level = "Sehr gut", 0
    elif limit <= 2.0:
        verdict, level = "Gut - so kannst du senden", 0
    elif limit <= 3.0:
        verdict, level = "Brauchbar mit Antennentuner", 1
    else:
        verdict, level = "Schlecht angepasst", 2
    if band and level == 2 and best_in <= 2.0:
        verdict, level = "Nur in einem Teil des Bandes nutzbar", 1

    z = impedance(gamma[i])
    rows = [("Bestes SWR", f"{swr_text(s[i])} bei {fmt_freq(freqs[i])}")]
    if band:
        rows.append(("Im Band", "SWR über 50" if best_in > 50 else f"SWR {swr_text(best_in)} bis {swr_text(worst)}"))
    ok = s <= 2.0
    if ok[i]:
        a = b = i
        while a > 0 and ok[a - 1]:
            a -= 1
        while b < len(s) - 1 and ok[b + 1]:
            b += 1
        rows.append(("SWR unter 2", f"{fmt_freq(freqs[a])} bis {fmt_freq(freqs[b])}"))
    rows.append(("Widerstand dort (ideal 50 Ohm)", f"{num(z.real)} Ohm"))
    rows.append(("Blindanteil dort (ideal 0 Ohm)", f"{num(abs(z.imag))} Ohm, "
                 + ("wirkt wie eine Spule" if z.imag >= 0 else "wirkt wie ein Kondensator")))

    hint = ""
    edge = i < 2 or i > len(s) - 3
    if np.max(np.abs(gamma)) > 1.05:
        hint = ("Es kommt scheinbar mehr zurück, als hineingeht. Das ist ein Messfehler: Bitte neu kalibrieren "
                "und die Stecker prüfen.")
    elif edge or s[i] > 4:
        hint = ("Im gemessenen Bereich gibt es keine deutliche Delle. Prüfe zuerst Stecker und Kabel. Sind die in "
                "Ordnung, klicke auf „Frei“ und miss einen viel breiteren Bereich.")
    elif band:
        mid = (lo + hi) / 2
        pct = abs(mid - freqs[i]) / mid * 100
        if freqs[i] < lo:
            hint = f"Resonanz liegt unter dem Band: Die Antenne ist zu lang. Um etwa {num(pct)} Prozent kürzen."
        elif freqs[i] > hi:
            hint = f"Resonanz liegt über dem Band: Die Antenne ist zu kurz. Um etwa {num(pct)} Prozent verlängern."
        else:
            hint = "Die Resonanz liegt im Band."
    return verdict, level, rows, hint


def tdr(freqs, gamma, vf, pad=16):
    """Impulsantwort ueber der Entfernung (m) aus gleichmaessig verteilten Punkten."""
    df = float(freqs[1] - freqs[0])
    n = len(freqs)
    win = np.kaiser(2 * n, 6)[n:]  # an der oberen Grenze sanft auslaufen
    nfft = 1
    while nfft < n * pad:
        nfft *= 2
    spec = np.zeros(nfft, complex)
    # Der Betrag der Impulsantwort haengt nicht davon ab, wo im Spektrum die Werte liegen
    spec[:n] = gamma * win
    h = np.abs(np.fft.ifft(spec)) * nfft / win.sum()
    dist = np.arange(nfft) / (nfft * df) * C0 * vf / 2
    keep = nfft // 2
    return dist[:keep], h[:keep]


def _peak(dist, h, i):
    """Lage des Maximums zwischen den Rasterpunkten (Parabel durch drei Werte)."""
    if not 0 < i < len(h) - 1:
        return float(dist[i])
    a, b, c = h[i - 1], h[i], h[i + 1]
    off = 0.0 if a - 2 * b + c == 0 else 0.5 * (a - c) / (a - 2 * b + c)
    return float(dist[i] + off * (dist[1] - dist[0]))


def cable_end(freqs, gamma, d, vf):
    """Offen oder kurz: an den tiefsten Frequenzen den Weg durch das Kabel herausrechnen."""
    low = slice(0, min(10, len(freqs)))
    if freqs[0] > 100e6:
        return "nicht sicher bestimmbar (tiefer messen)"
    z = np.mean(gamma[low] * np.exp(4j * np.pi * freqs[low] * d / (C0 * vf)))
    if abs(z) > 0.4:
        if z.real > 0.8 * abs(z):
            return "offen"
        if z.real < -0.8 * abs(z):
            return "kurzgeschlossen"
    return "mit Last oder unklar"


def cable_report(freqs, gamma, vf):
    dist, h = tdr(freqs, gamma, vf)
    res = C0 * vf / (2 * (freqs[-1] - freqs[0]))
    start = int(np.searchsorted(dist, 2.5 * res))
    i = start + int(np.argmax(h[start:]))
    rows = []
    if h[i] < 0.08:
        return (dist, h, "Kein deutliches Kabelende", 0,
                [("Größte Reflexion", f"{num(h[i] * 100)} %")],
                "Es kommt kaum ein Echo zurück. Entweder hängt am fernen Ende ein passender Abschluss mit 50 Ohm, "
                "oder das Kabel ist sehr kurz oder verschluckt sehr viel. Um die Länge zu messen, das ferne Ende "
                "offen lassen.")
    d = float(dist[i])
    end = cable_end(freqs, gamma, _peak(dist, h, i), vf)
    rows.append(("Länge / Störstelle", f"{num(d, 2)} m"))
    rows.append(("Ende wirkt", end))
    if end in ("offen", "kurzgeschlossen"):
        for f in (14e6, 145e6, 435e6):
            if freqs[0] <= f <= freqs[-1]:
                band = np.abs(freqs - f) <= max(f * 0.1, 8e6)
                loss = -20 * math.log10(max(float(np.mean(np.abs(gamma[band]))), 1e-4)) / 2
                rows.append((f"Dämpfung bei {int(f / 1e6)} MHz", f"{num(max(loss, 0.0))} dB"))
    hint = ("Die Länge stimmt nur, wenn oben der richtige Kabeltyp gewählt ist. Er bestimmt, wie schnell das "
            "Signal im Kabel läuft (Verkürzungsfaktor).")
    return dist, h, f"Ende bei {num(d, 2)} m", 0, rows, hint


def filter_report(freqs, s21):
    db = 20 * np.log10(np.maximum(np.abs(s21), 1e-6))
    i = int(np.argmax(db))
    peak = float(db[i])
    rows = [("Geringste Dämpfung", f"{num(-peak)} dB bei {fmt_freq(freqs[i])}"),
            ("Stärkste Dämpfung", f"{num(-float(db.min()))} dB bei {fmt_freq(freqs[int(np.argmin(db))])}")]
    above = db >= peak - 3
    a = b = i
    while a > 0 and above[a - 1]:
        a -= 1
    while b < len(db) - 1 and above[b + 1]:
        b += 1
    if a > 0:
        rows.append(("Untere −3-dB-Grenze", fmt_freq(freqs[a])))
    if b < len(db) - 1:
        rows.append(("Obere −3-dB-Grenze", fmt_freq(freqs[b])))
    if a > 0 and b < len(db) - 1:
        kind = "Durchlassbereich eines Bandpasses"
    elif b < len(db) - 1:
        kind = "Verhält sich wie ein Tiefpass"
    elif a > 0:
        kind = "Verhält sich wie ein Hochpass"
    elif peak < -20:
        kind = "Es kommt fast nichts durch"
    else:
        kind = "Durchgang ohne Grenze im Bereich"
    level = 2 if peak < -20 else 0
    return db, kind, level, rows


def touchstone(path, freqs, s11, s21=None):
    with open(path, "w", encoding="ascii") as f:
        f.write("! SimpleVNA PC\n")
        if s21 is not None:
            f.write("! ACHTUNG: S12 und S22 wurden NICHT gemessen und stehen nur als Platzhalter 0 in der Datei.\n")
        f.write("# Hz S RI R 50\n")
        for k, fr in enumerate(freqs):
            line = f"{int(fr)} {s11[k].real:.7f} {s11[k].imag:.7f}"
            if s21 is not None:
                line += f" {s21[k].real:.7f} {s21[k].imag:.7f} 0 0 0 0"
            f.write(line + "\n")
