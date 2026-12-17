"""Rueckmeldung an den Bearbeiter, ohne Mailprogramm und ohne Passwort im Programm. GPL v3 oder neuer.

Gesendet wird nur nach Klick, an ein Skript auf dem Webspace von DO1ANB (server/feedback.php).
"""
import json
import platform
import threading
import urllib.error
import urllib.request

from PySide6 import QtCore, QtWidgets

from . import meta
from .widgets import button, label

ADDRESS = "easyvna@do1anb.de"
URL = "https://do1anb.de/easyvna/feedback.php"


def technical(app):
    """Was auf Wunsch mitgeht. Der Anwender sieht genau diesen Text."""
    return (f"Easy-VNA {meta.VERSION}\nFirmware: {app.updates.device_fw or 'nicht gelesen'}\n"
            f"System: {platform.system()} {platform.release()} ({platform.version()})")


def send(data, url=URL):
    """Abschicken. Fehler kommen als IOError mit verstaendlichem Text."""
    req = urllib.request.Request(url, json.dumps(data).encode("utf-8"),
                                 {"Content-Type": "application/json", "User-Agent": "desktop-app"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            answer = json.load(r)
    except urllib.error.HTTPError as exc:
        try:
            text = json.load(exc)["fehler"]
        except (ValueError, KeyError, TypeError):
            text = f"Der Server meldet Fehler {exc.code}."
        raise IOError(text) from None
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        raise IOError("Keine Verbindung zum Feedback-Server.") from exc
    if not isinstance(answer, dict) or not answer.get("ok"):
        raise IOError("Der Server hat die Meldung nicht angenommen.")


class Dialog(QtWidgets.QDialog):
    sent = QtCore.Signal(str)  # leer = angekommen

    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self.setWindowTitle("Feedback senden")
        self.resize(640, 640)
        box = QtWidgets.QVBoxLayout(self)
        box.addWidget(label(f"Deine Nachricht geht an {meta.AUTHOR}, {meta.CALL}. Du brauchst kein Mailprogramm.",
                            wrap=True))
        form = QtWidgets.QFormLayout()
        self.kind = QtWidgets.QComboBox()
        self.kind.addItems(["Fehler", "Idee", "Frage", "Lob"])
        self.name = QtWidgets.QLineEdit()
        self.name.setPlaceholderText("freiwillig")
        self.name.setMaxLength(80)
        self.mail = QtWidgets.QLineEdit()
        self.mail.setPlaceholderText("freiwillig, nur wenn du eine Antwort möchtest")
        self.mail.setMaxLength(120)
        form.addRow("Worum geht es?", self.kind)
        form.addRow("Name oder Rufzeichen", self.name)
        form.addRow("Deine E-Mail", self.mail)
        box.addLayout(form)
        self.text = QtWidgets.QPlainTextEdit()
        self.text.setPlaceholderText("Was ist passiert? Was hast du vorher geklickt?")
        box.addWidget(self.text, 1)
        self.tech = QtWidgets.QCheckBox("Diese technischen Angaben mitschicken:")
        self.tech.setChecked(True)
        box.addWidget(self.tech)
        box.addWidget(label(technical(app), "sub", wrap=True))
        box.addWidget(label("Übertragen wird verschlüsselt und nur, was du hier siehst. Gegen Missbrauch merkt sich "
                            "der Server höchstens einen Tag eine Prüfsumme deiner Internetadresse.", "sub", wrap=True))
        self.status = label(wrap=True)
        box.addWidget(self.status)
        row = QtWidgets.QHBoxLayout()
        self.btn_send = button("Senden", self.submit)
        row.addWidget(self.btn_send)
        row.addWidget(button("Text kopieren", self.copy))
        row.addStretch()
        row.addWidget(button("Schließen", self.reject))
        box.addLayout(row)
        self.sent.connect(self.finished_sending, QtCore.Qt.ConnectionType.QueuedConnection)

    def data(self):
        return {"programm": "Easy-VNA", "art": self.kind.currentText(), "name": self.name.text().strip(),
                "mail": self.mail.text().strip(), "text": self.text.toPlainText().strip()[:5000],
                "technik": technical(self.app) if self.tech.isChecked() else ""}

    def copy(self):
        d = self.data()
        QtWidgets.QApplication.clipboard().setText(f"{d['art']}: {d['text']}\n\n{d['technik']}")
        self.status.setText(f"Kopiert. Du kannst den Text in eine Mail an {ADDRESS} einfügen.")

    def submit(self):
        data = self.data()
        if len(data["text"]) < 5:
            self.status.setText("Bitte schreib zuerst deine Nachricht.")
            return
        self.btn_send.setEnabled(False)
        self.status.setText("Wird gesendet …")

        def work():
            try:
                send(data)
                self.sent.emit("")
            except Exception as exc:  # Meldung im Fenster zeigen
                self.sent.emit(str(exc))

        threading.Thread(target=work, daemon=True).start()

    def finished_sending(self, error):
        if error:
            self.btn_send.setEnabled(True)
            self.status.setText(f"⚠ {error} Dein Text bleibt erhalten. Du kannst ihn kopieren und an "
                                f"{ADDRESS} schicken.")
        else:
            self.text.clear()
            self.status.setText("✔ Angekommen. Danke! 73")
