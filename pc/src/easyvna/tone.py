"""Abstimmton: je besser das SWR, desto hoeher. Nur unter Windows. GPL v3 oder neuer."""
import sys
import threading

_busy = threading.Event()


def available():
    return sys.platform == "win32"


def pitch(swr):
    return int(250 + 1750 / max(1.0, swr) ** 1.5)


def beep(swr):
    if not available() or _busy.is_set():
        return
    import winsound

    def play():
        try:
            winsound.Beep(pitch(swr), 150)
        except RuntimeError:  # kein Tongeraet
            pass
        finally:
            _busy.clear()

    _busy.set()
    threading.Thread(target=play, daemon=True).start()
