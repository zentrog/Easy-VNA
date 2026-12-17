# Installieren

## Programm (Windows, 64 Bit)

1. Unter [Releases](../../../releases/latest) die Datei `Easy-VNA-Setup-….exe` herunterladen.
2. Starten. Das Programm ist nicht signiert, deshalb kann Windows warnen:
   **Weitere Informationen → Trotzdem ausführen**.
3. Lizenz bestätigen, Hinweis lesen, Zielordner wählen. Für die Installation nur für dich sind keine
   Administratorrechte nötig.

Entfernen geht über die Windows-Einstellungen unter „Apps“.

## Virenwarnung

Easy-VNA ist noch nicht digital signiert und neu. Windows kann deshalb „Der Computer wurde durch Windows
geschützt“ melden (dann **Weitere Informationen → Trotzdem ausführen**), und manche Virenscanner schlagen bei
so gebauten Programmen fälschlich an.

- Nur von der [Release-Seite](../../../releases/latest) laden.
- Prüfsumme vergleichen: `Get-FileHash .\Easy-VNA-Setup-1.8.exe` und mit `SHA256SUMS.txt` vergleichen.
- Den Virenschutz nicht abschalten. Bei einem Fund nicht installieren, sondern [melden](../../../issues).

## Firmware auf das Gerät

Nur für den **Zeenko LiteVNA 64**. Ob der Weg zurück zur Werksfirmware klappt, ist nicht sicher: Bei einem Gerät hat es
geklappt, bei einem anderen nicht ([Einzelheiten](https://github.com/HamRadioDude/NanoVNA-DipStick/issues/150)).

1. Akku laden. Gerät mit einem **Datenkabel** per USB anschließen und einschalten.
2. In Easy-VNA PC auf **Firmware & Updates** gehen, den Hinweis lesen und das Häkchen setzen.
3. **Firmware aufspielen** klicken und bestätigen.
4. Läuft schon Easy-VNA auf dem Gerät, geschieht alles von selbst. Sonst bittet das Programm dich:
   Gerät ausschalten, **Multifunktionstaster gedrückt halten** und einschalten. Der Bildschirm bleibt schwarz.
5. Während des Schreibens nichts abziehen und nicht ausschalten. Danach startet das Gerät neu.

![Firmware & Updates](bilder/firmware.png)

Bricht das Schreiben ab: Gerät im schwarzen Zustand lassen und noch einmal **Firmware aufspielen** klicken.

## Aktualisieren

Gibt es eine neue Version, erscheint links unten **„Neue Fassung verfügbar“**. Geladen und installiert wird
erst, wenn du darauf klickst. Die Downloads werden mit der Prüfsumme der Veröffentlichung verglichen.
Die Suche beim Start lässt sich auf derselben Seite abschalten.
