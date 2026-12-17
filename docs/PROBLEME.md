# Wenn etwas nicht geht

## Verbinden

| Was du siehst | Was du tun kannst |
|---|---|
| „Kein Gerät“ oder „Kein LiteVNA gefunden“ | Gerät einschalten. Ein **Datenkabel** verwenden, viele Kabel laden nur. Anderen USB-Anschluss probieren, dann **Neu verbinden**. |
| „Der Anschluss ist belegt“ | NanoVNA-Saver oder andere VNA-Programme schließen, dann **Neu verbinden**. |

## Kalibrierung

| Was du siehst | Was es bedeutet |
|---|---|
| „Kalibrierung gespeichert“ | Es ist kein Gerät angeschlossen. Beim Anschließen prüft das Programm, ob sie zu diesem Gerät gehört. |
| „Kalibriert, Gerät unbekannt“ | Die Kalibrierung stammt aus einer Version vor 1.4 oder aus einer Datei ohne Gerätenummer. Einmal neu kalibrieren. |
| „Anderer VNA erkannt“ | Jeder VNA braucht seine eigene Kalibrierung. Gibt es schon eine für dieses Gerät, wird sie geladen. |
| „Für diesen Bereich ist nicht kalibriert“ | Der gewählte Bereich liegt außerhalb der Kalibrierung. Passenden Bereich neu kalibrieren. |
| „Der Durchgang ist nicht kalibriert“ | Mit der Variante für PORT 2 neu kalibrieren. |

## Messen

| Was du siehst | Was du tun kannst |
|---|---|
| „Messfehler am Gerät bei …“ | Noch einmal messen und Stecker prüfen. Kommt es immer an derselben Frequenz, bitte melden. |
| „Signal schwach oder gestört“ | Stecker und Kabel prüfen, die Kurve dort vorsichtig lesen. |
| Werte unplausibel | Neu kalibrieren, Reihenfolge OFFEN, KURZSCHLUSS, DUMMYLOAD beachten. |

## Firmware aufspielen

Normalerweise macht das Programm alles selbst. Erst wenn es dich dazu auffordert:

1. Gerät ausschalten.
2. Multifunktionstaster gedrückt halten und einschalten. Der Bildschirm bleibt schwarz.
3. Findet das Programm das Gerät trotzdem nicht: Datenkabel und USB-Anschluss wechseln und noch einmal versuchen.

Hilft nichts: im Programm **✉ Feedback senden** (oder [Fehler melden](../../../issues)) mit Programmversion, Firmwareversion (Seite **Firmware &
Updates**), Hardwarestand des Geräts und dem genauen Wortlaut der Meldung.
