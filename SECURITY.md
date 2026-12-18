# Sicherheit

SimpleVNA ist ein Hobbyprojekt von DO1ANB, ohne Gewährleistung. Trotzdem ist mir wichtig, Fehler mit
Sicherheitsbezug ernst zu nehmen, vor allem beim **Aufspielen der Firmware** (kann ein Gerät unbrauchbar machen)
und beim **Öffnen fremder Dateien** (Messdaten, Kalibrierungen).

## Fehler melden

Bitte **nicht öffentlich** als Issue, sondern per Mail an den Betreiber (Adresse siehe
[HERKUNFT.md](HERKUNFT.md) bzw. das Feedback-Fenster im Programm). Beschreibe, was passiert, mit welcher Version
von Programm und Firmware und auf welchem System. Ich antworte, sobald ich kann, und nenne dich auf Wunsch
in den Änderungen.

## Unterstützt wird

Nur die jeweils **neueste Version** auf der [Release-Seite](../../releases/latest), für alle Systeme
(Windows, Linux, Mac Beta, Raspberry Pi Beta). Ältere Versionen bekommen keine Korrekturen.

## Was bekannt ist

- Das Windows-Programm ist **nicht digital signiert**, das Mac-Programm nicht beglaubigt. Prüfsummen stehen in
  `SHA256SUMS.txt` jedes Releases. Siehe [Installation](docs/INSTALLATION.md#virenwarnung).
- Die Firmware ist **nur für den Zeenko LiteVNA 64**. Das Programm prüft Gerätekennung und Prüfsumme vor dem
  Schreiben, kann aber nicht jedes fremde Gerät sicher erkennen.
- Nicht jede Original-Firmware startet auf jedem Gerät ([Befund](docs/FIRMWARE-BEFUND.md)).
