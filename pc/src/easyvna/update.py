"""Neue Fassungen auf GitHub suchen und gepruefte Downloads holen. GPL v3 oder neuer.

Es wird nur die Liste der Veroeffentlichungen abgefragt. Nichts wird ohne Klick geladen.
"""
import hashlib
import json
import re
import urllib.error
import urllib.request

from . import core, meta

API = f"https://api.github.com/repos/{meta.REPO}/releases/latest"
PREFIX = f"https://github.com/{meta.REPO}/releases/download/"
SETUP = re.compile(r"(?:SimpleVNA|Easy-VNA)-Setup-(\d+(?:\.\d+)+)\.exe")  # alter Name fuer Fassungen bis 1.10
FIRMWARE = re.compile(r"(?:SimpleVNA|EasyVNA)_LiteVNA64-V(\d+(?:\.\d+)+)-DE\.bin")


def number(text):
    return tuple(int(x) for x in text.split(".")) if text else ()


def newer(a, b):
    """Ist Fassung a neuer als b? Ohne Angabe nie."""
    return bool(a and b) and number(a) > number(b)


def _open(url):
    req = urllib.request.Request(url, headers={"User-Agent": f"SimpleVNA/{meta.VERSION}",
                                               "Accept": "application/vnd.github+json"})
    return urllib.request.urlopen(req, timeout=15)


def parse(release):
    """Antwort von GitHub -> dict(assets, setup=(version, name), firmware=(version, name), notes)."""
    assets = {a["name"]: a["browser_download_url"] for a in release.get("assets", [])
              if a.get("browser_download_url", "").startswith(PREFIX)}
    out = {"assets": assets, "setup": None, "firmware": None, "notes": str(release.get("body") or "")[:2000]}
    for name in assets:
        for key, pattern in (("setup", SETUP), ("firmware", FIRMWARE)):
            m = pattern.fullmatch(name)
            # bei gleicher Version den neuen Namen (SimpleVNA...) dem alten (Easy-VNA...) vorziehen
            if m and (out[key] is None or newer(m.group(1), out[key][0])
                      or (m.group(1) == out[key][0] and name.startswith("SimpleVNA"))):
                out[key] = (m.group(1), name)
    return out


def check():
    """Neueste Veroeffentlichung; None, wenn es noch keine gibt. Netzfehler werden weitergereicht."""
    try:
        with _open(API) as r:
            return parse(json.load(r))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise


def download(release, name, progress=lambda p: None):
    """Datei in den Datenordner laden und mit SHA256SUMS.txt der Veroeffentlichung vergleichen."""
    assets = release["assets"]
    if name not in assets or "SHA256SUMS.txt" not in assets:
        raise IOError("Die Veröffentlichung ist unvollständig (Datei oder Prüfsumme fehlt).")
    with _open(assets["SHA256SUMS.txt"]) as r:
        sums = r.read(100_000).decode("utf-8")
    want = next((p[0].lower() for p in (line.split() for line in sums.splitlines())
                 if len(p) == 2 and p[1].lstrip("*") == name), None)
    folder = core.data_dir() / "updates"
    folder.mkdir(exist_ok=True)
    target = folder / name
    digest, done = hashlib.sha256(), 0
    with _open(assets[name]) as r, open(target, "wb") as f:
        total = int(r.headers.get("Content-Length") or 0)
        while block := r.read(65536):
            f.write(block)
            digest.update(block)
            done += len(block)
            if total:
                progress(done / total)
    if want is None or digest.hexdigest() != want:
        target.unlink(missing_ok=True)
        raise IOError("Die Prüfsumme des Downloads stimmt nicht. Die Datei wurde verworfen.")
    (folder / "SHA256SUMS.txt").write_text(sums, encoding="utf-8")
    return target


def auto_enabled():
    try:
        return json.loads((core.data_dir() / "update.json").read_text(encoding="utf-8"))["auto"]
    except (OSError, ValueError, KeyError, TypeError):
        return True


def hint_seen():
    return (core.data_dir() / "datenschutz_hinweis.json").exists()


def set_hint_seen():
    try:
        (core.data_dir() / "datenschutz_hinweis.json").write_text("{}", encoding="utf-8")
    except OSError:
        pass


def set_auto(on):
    (core.data_dir() / "update.json").write_text(json.dumps({"auto": bool(on)}), encoding="utf-8")
