# SimpleVNA

## Messen. Verstehen. Fertig.

*SimpleVNA hieß bis Version 1.10 „Easy-VNA“. Der Name wurde geändert, um Verwechslungen mit einem anderen Projekt zu vermeiden.*

Da liegt so ein VNA auf dem Tisch, kann unglaublich viel, und am Ende schaut man doch nur aufs SWR. Kennst du?

SimpleVNA dreht den Spieß um. Du klickst, was du wissen willst, und bekommst eine Antwort statt nur einer Kurve:

- **Passt meine Antenne?** Und wenn nicht: länger oder kürzer?
- **Ist das Kabel noch heil?** Und wenn nicht: wo sitzt der Fehler ungefähr?
- **Abstimmen, ohne hinzuschauen:** Je höher der Piepton, desto besser.
- **Selber bauen:** Assistenten führen dich durch Dipol, Balun, Mantelwellensperre und mehr.

Ob Funkamateur, CB-Funker, Bastler oder einfach neugierig: Vorwissen brauchst du nicht. Und wer welches hat, findet den Expertenmodus.

**Läuft heute mit dem LiteVNA 64.** Weitere VNAs sollen folgen, soweit es technisch geht.

![Antenne abgleichen](docs/bilder/antenne.png)
*Die Bilder zeigen Beispieldaten.*

> **Eigene Version von DO1ANB.** SimpleVNA baut auf DipStick auf, kommt aber nicht vom DipStick-Team. Fragen und Fehler bitte an
> DO1ANB, nicht an die Originale.
> *SimpleVNA is an unofficial port. Support goes through DO1ANB, not through the DipStick project.*

## Herunterladen

➡ **[Neueste Version](../../releases/latest)**: nur die Datei **`SimpleVNA-Setup-….exe`** herunterladen und starten.

**Linux (Beta):** die Datei **`SimpleVNA-…-Linux-x86_64.tar.gz`**, [so geht's](docs/INSTALLATION.md#programm-linux-64-bit--beta).
Eine Mac-Version gibt es noch nicht.

Die anderen Dateien dort sind für die Aktualisierung und für die Lizenzpflichten. Zum Benutzen brauchst du sie nicht.

**Virenwarnung möglich:** Das Programm ist noch nicht signiert. [Was dann zu tun ist](docs/INSTALLATION.md#virenwarnung).

## Am Gerät

<img src="docs/bilder/geraet.png" width="240" alt="Hauptmenü auf dem LiteVNA 64">

Die deutsche Firmware läuft auch ohne Computer: Antennenprüfung, Multiband-Scan, Abstimmhilfe, SWR-Diagramm,
Kabelprüfung, Messwertspeicher und Kalibrierung.

## Was das Windows-Programm kann

- **Antenne abgleichen:** Band anklicken, messen, Urteil in Klartext mit Hinweis, was zu tun ist
- **Kabel prüfen:** Länge und Fehlerstelle
- **Filter und Durchgang:** Dämpfung und Grenzfrequenzen
- **Geführte Kalibrierung** mit Prüfung auf verwechselte Kalibrierteile, **bis 6 GHz** in jedem beliebigen Bereich (am Gerät selbst feste Bereiche bis 3 GHz)
- **Experte:** viele Messgrößen, Marker, Touchstone-Dateien
- **Firmware aufspielen** direkt aus dem Programm
- **Hinweis auf neue Versionen** von Programm und Firmware, abschaltbar
- **Feedback senden** direkt aus dem Programm, ohne Mailprogramm ([was dabei übertragen wird](server/README.md))

**Assistenten** führen Schritt für Schritt durch Antennen, Mantelwellensperren, Balun und Unun, Kabel und Bauteile – mit Anschlussbild und Urteil in Klartext. Dazu Moxon-Rechner, Antennen-Tagebuch, PDF-Bericht und Abstimmen mit Piepton (auch direkt auf „Antenne abgleichen“).

**T2LT-Konfigurator:** Maße, Luftspule, Kabelbedarf und Verlust für den Koax-Dipol.

**Stand der Erprobung:** Die Assistenten und der T2LT-Konfigurator sind noch nicht mit echten Antennen getestet. Alle Maße sind Startwerte zum Abgleichen.

## Anleitungen

| | |
|---|---|
| [Installieren](docs/INSTALLATION.md) | Programm und Firmware |
| [Benutzen](docs/ANLEITUNG.md) | Kalibrieren und messen |
| [Wenn etwas nicht geht](docs/PROBLEME.md) | häufige Fälle |
| [Selbst bauen](docs/BAUEN.md) | für Entwickler |
| [Änderungen](CHANGELOG.md) | was sich je Version getan hat |

## Bitte vorher lesen

- Die Firmware ist **nur für den Zeenko LiteVNA 64**. Auf anderen Geräten kann sie Schaden anrichten.
- Zurück zur **Werksfirmware** geht über den Bootloader, aber **nicht jede Original-Version startet auf
  jedem Gerät**: 1.4.10 bleibt auf unserem 64-0.3.1 dunkel, eine ältere läuft
  ([Befund](docs/FIRMWARE-BEFUND.md)).
- Experimentelle Software **ohne Gewährleistung**. Die Messwerte wurden nicht mit einem unabhängigen
  Messgerät verglichen. Getestet an einem Gerät (Hardware 64-0.3.1) und einem Windows-PC.
- Vor jeder Antennenmessung das Funkgerät abklemmen. **Niemals in den VNA senden.**

## Woher das kommt

SimpleVNA ist eine bearbeitete und erweiterte Fassung freier Software. Ohne diese Arbeiten gäbe es sie nicht:

- Firmware: [LiteVNA64-DipStick](https://github.com/eriksalo/LiteVNA64-DipStick) von Erik Salo, darunter
  [NanoVNA-DipStick](https://github.com/HamRadioDude/NanoVNA-DipStick) von HamRadioDude (Dude Tested),
  NanoVNA-D von DiSlord und NanoVNA von edy555; Hardware-Schicht AetherVNA
- PC-Programm: Geräteansteuerung aus [NanoVNA-Saver](https://github.com/NanoVNA-Saver/nanovna-saver)

Die ursprünglichen Autoren haben diese Fassung weder geprüft noch unterstützen sie sie.
**Fehler bitte über „Feedback senden“ im Programm oder [hier](../../issues) melden, nicht bei den Originalen.**
Einzelheiten: [HERKUNFT.md](HERKUNFT.md) und [LIZENZEN.md](LIZENZEN.md). Lizenz: [GPL v3 oder neuer](LICENSE).

Bearbeitung: Andreas Bodyn, DO1ANB, andreas.bodyn@gmx.de
