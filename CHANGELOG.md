# Änderungen

## 1.13 (18.12.2026)
- **Wichtig: Phase der Messung korrigiert (Firmware 1.7).** Bei der Firmware 1.6 und Ã¤lter war bei S11 und S21 die Phase gespiegelt: Blindanteile hatten das falsche Vorzeichen (ein Kondensator sah wie eine Spule aus, Smith-Diagramm gespiegelt, â€žwirkt wie Spule/Kondensatorâ€œ vertauscht, InduktivitÃ¤t im Bau-Assistenten negativ). **Betrag, ROS, Frequenz und KabellÃ¤nge waren davon nicht betroffen.** Mit Firmware 1.7 stimmt das Vorzeichen, belegt mit Kondensator, Spule und 10-m-Kabel (siehe `docs/MESSNACHWEIS.md`).
- **Bitte neu kalibrieren:** Nach dem Firmware-Update sind die im GerÃ¤t gespeicherten Kalibrierungen (auch die der Zwei-Port-Seite) absichtlich ungÃ¼ltig; das GerÃ¤t sagt â€žErst kalibrierenâ€œ. Auch am PC werden Ã¤ltere Kalibrierungen fÃ¼r GerÃ¤te mit Firmware ab 1.7 nicht mehr benutzt, die Statuszeile zeigt â€žBitte neu kalibrieren (neue Firmware)â€œ. Kalibrierungen mit anderer Firmware oder anderen VNAs bleiben unberÃ¼hrt.
- **KabelprÃ¼fung am GerÃ¤t:** zeigte bei einem offenen Kabel â€ž0,00 m / offenâ€œ (gleiche Ursache). Jetzt 9,75 m bei einem 10-m-RG-58. Findet sie kein Kabelende (zum Beispiel Ende an Port 2 statt offen), steht jetzt „Kein Kabelende gefunden“ und der Hinweis, das ferne Ende offen zu lassen, nicht an Port 2.
- **Kabelliste am Gerät:** Die Kabelprüfung kennt jetzt 16 statt 9 Kabeltypen (neu: RG-142, RG-179, RG-402, LMR-195, LMR-600, Ecoflex 10, Ecoflex 15). Die Liste passt sich dem Bildschirm an, scrollt mit der Auswahl mit (Tasten und Antippen) und zeigt oben die Stelle („3 / 16“). Mit EIGEN gibt es weiter einen frei eingebbaren Verkürzungsfaktor. Mehr als 16 Typen sind nicht möglich, weil das Gerät die Auswahl in 4 Bit speichert.
- **Messnachweis:** neues Dokument `docs/MESSNACHWEIS.md` mit den Messungen, die zur Korrektur gefÃ¼hrt haben (Kondensator, Spule, Kabel, Frequenzachse mit geeichtem Generator, S21 mit 30-dB-Glied, Tiefpass 74 MHz, Messgrenze), und mit den bekannten Grenzen (u. a. 3 GHz auf der normalen GerÃ¤tanzeige, AusreiÃŸer bei S21 zwischen 1 und 3 GHz).
- **„Nicht erkannt“-Diagnose:** Findet das Programm kein Gerät, zeigt die Meldung jetzt die gefundenen seriellen USB-Geräte mit Kennung (VID:PID). Das macht Meldungen aus der Gruppe sofort auswertbar. Der NanoVNA-F V2 mit der DipStick-Firmware bietet noch kein USB und lässt sich nicht verbinden (README und Downloadseite sagen das jetzt).
- **Linux: .deb-Paket** fÃ¼r x86_64 (amd64) und Raspberry Pi/ARM64: Doppelklick installiert (MenÃ¼eintrag, USB-Regel, nÃ¶tige Bibliotheken). Aktualisieren geht dann im Programm selbst (Passwortabfrage des Systems).
- **Selbst-Aktualisierung** auch unter Linux (tar.gz und .deb) und Mac.
- **Downloadseite:** https://zentrog.github.io/SimpleVNA/ erkennt das System und bietet die passende Datei an.
- **Plattformen:** Windows, Linux x86_64 (Beta), Raspberry Pi ab Pi 4/64 Bit (Beta) und Mac (Beta), alle mit derselben Versionsnummer. Echte GerÃ¤te auÃŸer dem LiteVNA 64 sind weiter nicht erprobt (NanoVNA-F V2 mit DipStick-Firmware hat noch kein USB und lÃ¤sst sich nicht verbinden).

## 1.12 (18.12.2026)
- **Geräteerkennung:** Das Programm prüft beim Verbinden nur lesend, welches Gerät dranhängt, und zeigt es in der Seitenleiste an (Name, bei noch nicht erprobten Geräten „Beta, noch nicht geprüft“). Der LiteVNA 64 verbindet sich wie bisher von selbst.
- **Weitere VNA (Beta):** Über „Anderes Gerät verbinden …“ lassen sich Geräte der NanoVNA-Familie verbinden (NanoVNA-F V2, Sysjoint SV4401A und ähnliche). Ist das Gerät nicht sicher erkannt, verbindet das Programm erst nach dem Haken „Ich bin sicher, dass es eines dieser Geräte ist“. Diese Geräte rechnen die Kalibrierung selbst; SimpleVNA rechnet dann **nicht** noch einmal darüber. **Noch nicht an echten Geräten geprüft** (SV4401A nur gegen eine Nachbildung nach dem Handbuch). Bildschirmfoto, Akkuanzeige und Aufspielen von Firmware gibt es für diese Geräte nicht.
- **Firmware aufspielen:** Der Warntext sagt jetzt ausdrücklich „nicht für den LiteVNA 67“ (er meldet sich am USB wie der 64 und ist nicht zu unterscheiden), und der Haken heißt „… LiteVNA 64 (kein 67) …“. Die Firmware ist weiter nur für den LiteVNA 64.
- **Bild speichern:** zusätzlich als JPG (neben PNG), auf allen Seiten, die ein Bild speichern. Unter Linux, Raspberry Pi und Mac noch nicht auf dem Gerät geprüft.
- **Installer:** Beim Aktualisieren von einer Fassung bis 1.11 wechselt der Programmordner von „Easy-VNA“ auf „SimpleVNA“ (Programme\SimpleVNA) und die Startmenü-Gruppe heißt SimpleVNA. Der alte Ordner „Easy-VNA“ wird entfernt. Ein selbst gewählter Ordner bleibt, wie er war. Kalibrierung und Einstellungen liegen in `%APPDATA%\EasyVNA` und bleiben erhalten.
- **Firmware 1.6:** Kürzel oben links im Menü und im Startbild „SV“ statt „EV“/„DT“, Info-Seite mit der Adresse `simplevna@do1anb.de`. Sonst unverändert gegenüber 1.5.
- README: Download-Tabelle je System (Windows, Linux, Raspberry Pi, Mac).
- **Plattformen:** wie bei 1.11 für Windows, Linux x86_64 (Beta), Raspberry Pi ab Pi 4/64 Bit (Beta) und Mac (Beta) gebaut. Was nur unter Windows gesehen wurde, ist im Abschnitt zu den Geräten oben vermerkt.

## 1.11 (18.12.2026)
**Neuer Name: aus Easy-VNA wird SimpleVNA.** Es gibt schon eine andere Firmware namens „EasyVNA“ (OE4JHW); damit es keine Verwechslung gibt, heißt dieses Projekt jetzt SimpleVNA. Der Inhalt ist derselbe.
- **Firmware 1.5** (vorher 1.4): nur der Name ändert sich (Startbild, Konsole, USB-Name), sonst ist sie gleich. Wer 1.4 hat, muss nicht wechseln.
- Programm, Installer, Firmware (Startbild, Konsole, USB-Name), Anleitungen und Dateinamen heißen jetzt SimpleVNA. Das GitHub-Projekt ist umgezogen nach github.com/zentrog/SimpleVNA; alte Links werden von GitHub weitergeleitet.
- **Umstieg von 1.10:** Die Update-Suche in 1.10 findet diese Fassung nicht mehr, weil sich die Download-Adresse geändert hat. Bitte einmal `SimpleVNA-Setup-1.11.exe` von Hand laden und installieren; es ersetzt die alte Installation, Kalibrierung und Einstellungen bleiben erhalten. Ab 1.11 geht Aktualisieren wieder im Programm.
- Der Datenordner (`%APPDATA%\EasyVNA`, unter Linux `~/.config/EasyVNA`) heißt bewusst weiter so, damit nichts verloren geht.
- Feedback geht an `simplevna@do1anb.de`; das Programm nutzt die neue Serveradresse.
- Datenschutz: Der Text im Programm und `docs/DATENSCHUTZ.md` nennen jetzt Verantwortlichen, Hoster und Speicherdauer. Die Update-Suche bleibt standardmäßig an, beim ersten Start gibt es einen einmaligen Hinweis mit „Abschalten“.
- Feedback: Die technischen Angaben sind ausführlicher (Version, Firmware, System, Gerät, Akku, Kalibrierstand; die Seriennummer nur als Kurzprüfsumme). Das Textfeld nennt, welche Angaben bei Messabweichungen helfen.
- Messhinweis „Signal schwach“ nennt jetzt den betroffenen Frequenzbereich und erklärt, dass das bei sehr hohen Frequenzen normal sein kann und kein Defekt sein muss.
- Bau-Assistent: Einsteiger-Einführung und Begriffe (Wirkanteil, Curie-Punkt, Sättigung, Selbstresonanz, C0G/NP0 u. a.), Warnungen zu hohen Spannungen bei Unun und endgespeistem Übertrager, Hinweis auf vorheriges Kalibrieren, neue Wickel- und Schaltbilder, Platzangabe im Ring. Rechnet und zeigt auf allen Systemen gleich.
- Fenstergröße, -position und Bildschirm werden gemerkt (noch nicht mit zwei Monitoren getestet).
- Vorbereitung für weitere Geräte (NanoVNA-F V2, Sysjoint SV4401A): Grundlage für deren Textprotokoll ist eingebaut, aber **noch nicht mit echten Geräten getestet und nicht freigegeben**. Unterstützt wird weiter nur der LiteVNA 64.
- Neue Screenshots in der Anleitung.
- **Plattformen:** Windows (Installer), Linux x86_64 (Beta), Raspberry Pi ab Pi 4 mit 64-Bit-System (Beta) und Mac (Beta). Linux, Raspberry Pi und Mac sind gebaut, aber noch nicht auf echter Hardware getestet (Mac: ohne Tester, Pi: Test steht aus). Der Wechsel auf zwei Monitore, der Hinweisdialog und die Hardware-Zeile im Feedback sind nur unter Windows bzw. mit Simulation gesehen worden.

### Davor (Entwicklungsstand nach 1.10)
Bau-Assistent: alle sieben Bauanleitungen auf Verständlichkeit, Logik und Plausibilität geprüft.
- Doppelte Bilder entfernt: Das Schaltbild beim 4:1- und 9:1-Unun und das Filterbild erschienen zweimal. Jedes Bild wird jetzt nur einmal gezeigt.
- Filter: Erwartungswerte beim Nachmessen aus den echten Bauteilwerten gerechnet (vorher falsch: „bei f0 etwa 3 dB“); bei Tschebyscheff wird die 3-dB-Frequenz genannt.
- Filter: Luftspulen werden als Luftspulen beschrieben (Dorn, Länge), nicht als Ringspulen; Ferrit-Warnung nur bei Ringspulen; Teile durchnummeriert („Kondensator 1 von links“).
- Filter: Nur ungerade Stufenzahlen (3, 5, 7, 9); gerade Eingaben werden auf die nächste ungerade Zahl korrigiert.
- Endgespeister Übertrager: Drahtlängen beider Wicklungen, Beschriftung der Enden, Kondensator-Spannungsfestigkeit aus der Leistung, Abstand der heißen Klemme.
- Texte: „Warum nicht besser bewertet“ bei „Geht mit Abstrichen“, Widerstandsvorschlag (E12) zum Nachmessen, richtiger Assistentenname „Balun oder Unun prüfen“, „Geht: Geht:“ im gespeicherten Text behoben, Zahlenformat („93,95 MHz“ statt „93.9536 MHz“), Isolierband nur bei leitendem Kern.
- Einführung: Für außermittig gespeiste Dipole wird kein Unun mehr empfohlen (sie brauchen einen 4:1-Balun, den der Assistent nicht baut).
- Geprüft: 5526 Varianten ohne Fehler und ohne doppelte Bilder; Verschaltung 4:1 und 9:1 sowie Filterwerte von Hand nachgerechnet.
- Geändert: baurezepte.py, baupage.py, baueinfuehrung.py.

## 1.10 (17.12.2026)
- Verständlichere Herkunftsangabe: „Eigene Version von DO1ANB auf Basis von DipStick“.
- Firmware 1.4: Der Hinweis steht nicht mehr auf dem Startbild, nur noch auf der Info-Seite.

## 1.9 (17.12.2026)
- Fehler aus 1.7 behoben: Beim Aufspielen der Firmware schaltet das Programm das Gerät wieder selbst um.
  Die Anleitung mit dem Multifunktionstaster erscheint nur noch, wenn das wirklich nicht klappt.
- „♪ Abstimmen mit Piepton“ jetzt direkt auf „Antenne abgleichen“ (vorher nur in den Assistenten versteckt).
  Gemessen wird auf der Wunschfrequenz, ohne Angabe in der Bandmitte; je höher der Ton, desto besser.

## 1.8 (17.12.2026)
- Feedback direkt aus dem Programm, ohne Mailprogramm
- Firmware 1.3: Startbild und Info-Seite nennen die inoffizielle Portierung; Hinweis, dass der Rückweg zur
  Werksfirmware nicht bei jedem Gerät klappt
- Dieselben Hinweise im Programm und in den Anleitungen

## 1.7 (17.12.2026)
- Neue Fassungen werden beim Programmstart gemeldet
- Update ohne erneutes Durchklicken; das Programm startet danach von selbst
- Gerät verbindet sich von selbst, auch nach dem Aufspielen der Firmware
- Programmsymbol für Desktop und Startmenü überarbeitet

## 1.6 (17.12.2026)
- T2LT-Konfigurator: Strahlerlängen, Luftspule (Windungen und Rohr), Zuleitung, Kabelbedarf und Verlust, dazu Bau- und Abgleichanleitung sowie ein Messassistent
- Deutlich mehr Koaxkabel (Werte nach Kabel-Kusch, FUNKAMATEUR und SSB-Datenblättern), auch für „Kabel prüfen“ und die Dämpfungsmessung
- Menüsymbole im Stil des Programmzeichens, Fensterleiste und Rollbalken in den Programmfarben

Die T2LT-Maße sind Startwerte zum Abgleichen; die Spulenformel ist zwischen 24 und 160 MHz an veröffentlichte Werte angepasst. Enthält Firmware 1.2.

## 1.5 (17.12.2026)
- Neue Seite „Assistenten“: geführte Messungen mit Erklärung, Anschlussbild, Schritten und Urteil in Klartext
- Antennen (Dipol, Inverted V, Endfed, Vertikal, Moxon, CB/Mobil, LoRa, andere), Mantelwellensperre, Balun/Unun, Übertragerverlust, Kabeldämpfung, λ/4- und λ/2-Stücke, Spulen und Kondensatoren, Sperrkreis, Anpassglied
- Moxon-Maße berechnen, Antennen-Tagebuch mit Vergleichskurve, Messbericht als PDF, Abstimmen nach Gehör

- Sicherheitshinweise in den Assistenten; wurde durch das Antennenkabel gemessen, wird nur das SWR bewertet

Die Assistenten laufen am PC, nicht auf dem Gerät. Enthält Firmware 1.2.

## 1.4 (17.12.2026)
- Startbild auf dem Gerät mit demselben Zeichen wie am PC
- Kalibrierungen gehören jetzt zu einem bestimmten VNA: ohne Gerät wird nicht mehr „Kalibriert“ angezeigt, bei einem anderen Gerät wird dessen eigene Kalibrierung geladen oder neu verlangt
- An- und Abstecken wird selbst erkannt
- Überschriften im Menü deutlich von den Einträgen abgesetzt
- Schreibfehler in der Meldung „Kein LiteVNA gefunden“ berichtigt

Enthält Firmware 1.2.

## 1.3 (17.12.2026)
- Installationsprogramm mit wählbarem Zielordner, eigenem Zeichen und Hinweisseite
- Neues Programmsymbol, überarbeitete Seitenleiste
- Anleitung zum Handgriff am Gerät erscheint nur noch, wenn es vom PC aus nicht klappt

Enthält Firmware 1.1.

## 1.2 (17.12.2026)
- Windows-Installationsprogramm
- Firmware aus dem Programm aufspielen, Gerät wird selbst gesucht
- Hinweis auf neue Versionen von Programm und Firmware

Enthält Firmware 1.1.

## 1.1 (17.12.2026)
- Messfehler werden nicht mehr als gute Werte angezeigt
- Kalibrierungen werden vollständig geprüft
- Kabelende, Zeitbereich und logarithmisches Raster korrigiert

## 1.0 (17.12.2026)
- Erste Fassung unter dem Namen Easy-VNA
