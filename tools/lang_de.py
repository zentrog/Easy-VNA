#!/usr/bin/env python3
# Deutsche Sprachvariante (DT_LANG_DE) fuer DipStick / LiteVNA 64.
# Einmalig auf dem Ausgangsstand 7a38da5 ausfuehren: python tools/lang_de.py
# Jeder sichtbare Text wird zu TR("englisch", "deutsch"); ohne DT_LANG_DE bleibt alles englisch.
import re, math, sys, io

UML = {'ä': '\\205', 'ö': '\\206', 'ü': '\\207', 'Ä': '\\210', 'Ö': '\\211', 'Ü': '\\212', 'ß': '\\213'}
TOK = re.compile(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'', re.S)
_ = None

def enc(s):
    s = s.replace('\n', '\\n')
    for k, v in UML.items(): s = s.replace(k, v)
    assert all(ord(c) < 128 for c in s), s
    return s

def load(p):
    raw = io.open(p, encoding='utf-8', newline='').read()
    return raw.replace('\r\n', '\n'), '\r\n' in raw

def save(p, s, crlf=False):
    io.open(p, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)

def translate(path, table):
    src, crlf = load(path)
    per = {}
    for m in TOK.finditer(src):
        t = m.group()
        if t[0] == '"' and re.search('[A-Za-z]{2}', t[1:-1]):
            per.setdefault(src.count('\n', 0, m.start()) + 1, []).append(m)
    edits = []
    for line, de in table.items():
        de = de if isinstance(de, list) else [de]
        ms = per.get(line, [])
        assert len(de) <= len(ms), (path, line, len(de), [m.group() for m in ms])
        for m, d in zip(ms, de):
            if d is not None:
                edits.append((m.start(), m.end(), 'TR(%s, "%s")' % (m.group(), enc(d))))
    for a, b, new in sorted(edits, reverse=True):
        src = src[:a] + new + src[b:]
    save(path, src, crlf)
    return len(edits)

def sub(path, old, new, count=1):
    src, crlf = load(path)
    n = src.count(old)
    assert n == count, (path, old, n)
    save(path, src.replace(old, new), crlf)

SCREENS = {
 20: 'NACHT', 25: 'TAG', 35: 'FARBSICHER',
 116: ['STARTER', 'KAL OK', 'OHNE KAL'],
 375: 'SWR AM ZIEL', 377: 'Messe...', 379: 'Keine Last', 380: 'Kabel und Stecker prüfen',
 386: 'FLACH', 387: 'GUT', 389: 'HOCH', 392: ['unter 1.5 : 1', 'unter 2 : 1', 'über 2 : 1'],
 403: ' unterer Rand', 404: ' oberer Rand', 405: ' bei ', 407: 'BESTES SWR', 414: 'Z AM ZIEL',
 419: 'keine', 420: '2:1-BREITE', 425: 'BANDKANTEN', 426: 'BANDKANTEN',
 433: 'ZIEL (ANTIPPEN)', 436: 'BETRIEBSART (TIPPEN)', 440: 'NICHT KALIBRIERT',
 441: 'Werte sind grob. KAL drücken.',
 446: 'KÜRZEN', 447: 'VERLÄNGERN', 448: 'PASST', 449: ['KÜRZEN ', 'VERLÄNGERN '],
 458: 'Dip liegt außerhalb', 459: 'des Messbereichs', 462: 'Dip ', 464: ['unter dem Ziel', 'über dem Ziel'],
 467: 'KEIN DIP', 468: 'Breitbandantenne, Dummyload, Kabelverlust.',
 525: 'Messung...', 527: 'Keine Last', 528: 'Kabel und Stecker prüfen', 532: ['GUT', _, 'HOCH'], 535: 'min. ',
 544: 'FREQUENZ', 546: 'SCHRITT', 553: 'IMPEDANZ', 554: 'SERIEN-L / C', 557: 'resonant',
 559: 'SERIEN-L', 562: 'SERIEN-C', 571: 'RÜCKFLUSSDÄMPFUNG', 580: '|Z|  PHASE  Q', 584: 'SWR-ANZEIGE',
 601: 'HIER NICHT KALIBRIERT', 602: 'Keine Kalibrierung für diese Frequenz.',
 604: ['FREQ oder Frequenz antippen zum Eingeben. Taster oder ', ' / + ändert sie, SCHRITT die Schrittweite. Weiße Linie: bestes SWR.'],
 607: ['LEERLAUF', 'KURZSCHLUSS', 'LAST'],
 636: 'KALIBRIEREN ', 646: ['SCHRITT ', ' VON 3'], 648: 'Teil: ',
 654: ['Jetzt ', ' an PORT 1 stecken, dann MESSEN.'],
 666: 'misst...', 668: 'Teil prüfen', 670: 'jetzt', 673: 'fertig',
 690: ['OPEN und LOAD gleich', 'OPEN wirkt wie LOAD'],
 691: 'Ein Teil war falsch. LEERLAUF an PORT 1 stecken, dann NOCHMAL drücken.',
 692: 'LEERLAUF wieder an PORT 1 stecken, dann NOCHMAL drücken.',
 694: 'Erkannt: ', 695: ['LEERLAUF', 'KURZSCHL.', 'LAST'],
 697: ['Schritt ', ' braucht '], 698: '. Teil an PORT 1 prüfen, neu messen.',
 706: 'Die Teile sind meist mit O, S und L markiert. Ein falsches Teil fällt beim nächsten Schritt auf.',
 718: 'Nicht gesichert', 719: 'Gemessen, aber nicht gespeichert',
 721: 'Die Kalibrierung gilt bis zum Ausschalten, wurde aber nicht gespeichert. Bei H4 mit 128 KB laut Chip ',
 722: 'ist der obere Flash nicht garantiert. Nochmal versuchen; sonst bitte ein Issue auf GitHub öffnen.',
 728: 'Kalibriert', 729: [_, ' Leerlauf, Kurzschl., Last'], 733: 'BEREICH', 735: 'PUNKTE', 737: 'GESPEICHERT ALS',
 740: 'BEREITE BÄNDER',
 754: 'Alle Bänder in diesem Bereich nutzen nun diese Kalibrierung. Nur bei anderem Kabel oder Adapter wiederholen.',
 772: 'von Dude Tested',
 785: 'Freie, quelloffene Software (GPL). Basiert auf NanoVNA-D von DiSlord, nach dem Original-NanoVNA von edy555.',
 783: 'Freie Software (GPL). Portierung auf die NanoVNA-V2-Firmware; DipStick basiert auf NanoVNA-D von DiSlord, nach dem NanoVNA von edy555.',
 788: 'Schrift: Atkinson Hyperlegible, Braille Institute (SIL OFL). Voreinstellungen: Ideen aus NanoAnalyzer von pcpackrat.',
 789: 'Gefällt dir DipStick? Sag Danke:',
 792: 'Spendier Kaffee', 799: 'DUDE-GEPRÜFT',
 852: 'kurz', 853: 'offen',
 1003: 'Messe...',
 1047: 'KOAXTYP',
 1104: ['ab 0.30: Kabeldaten prüfen', 'Beide Ziffern eingeben', '0. bleibt. Zwei Ziffern, dann OK.'],
 1132: ['ABSTAND ZUM KURZSCHLUSS', 'LÄNGE'], 1133: 'Messung...',
 1142: ['KURZSCHL.', 'OFFEN'], 1144: ['Zu lang', 'Ende belastet'],
 1149: 'KOAX', 1150: ['FERNES ENDE', 'Kurzschluss: Fehler?', 'offen'],
 1156: 'DÄMPFUNG ', 1163: 'DÄMPF. BEI 28 MHz', 1167: 'DÄMPF. BEI 146 MHz',
 1171: 'Erst kalibrieren: Kalibrieren > HF alle Bänder (und VHF/UHF für kurze Kabel und 146-MHz-Dämpfung).',
 1172: 'Fernes Ende schluckt fast das ganze Signal: Antenne oder Last hängt noch dran. Abziehen und neu messen.',
 1173: 'Länger als messbar. Nochmal versuchen; sehr lange Kabel eventuell abschnittsweise prüfen.',
 1174: 'Kabel an PORT 1, fernes Ende offen. KOAX drücken, Typ wählen oder EIGEN, dann MESSEN.',
 1175: 'Fernes Ende wirkt kurzgeschlossen. Sollte es offen sein, liegt in diesem Abstand ein Kurzschluss (oder Quetschung).',
 1176: 'Länge nutzt den Verkürzungsfaktor des Koaxtyps. Dämpfung: einfach, ganzes Kabel. LISTE: alle Bänder.',
 1230: 'Eingeben, dann kHz oder MHz',
 1254: 'ECHTE LÄNGE (OPTIONAL)', 1259: 'Keine Angabe', 1261: 'SCHRITT',
 1263: 'Der Koax-Test misst ein Kabel erst offen, dann kurzgeschlossen, und bestimmt die Impedanz Z0. Länge oder VF sind nicht nötig.',
 1266: 'Echte Länge bekannt? Mit Taster oder - und + eingeben, dann wird auch der VF berechnet. 0 = überspringen. Dann WEITER.',
 1272: ['SCHRITT 1 VON 2', 'SCHRITT 2 VON 2'], 1273: 'Messung...',
 1275: ['Fernes Kabelende:', 'Jetzt ans ferne Ende:'], 1276: ['OFFEN', 'KURZSCHL.'],
 1280: 'Kabel an PORT 1 (CH0), fernes Ende offen, nichts angeschlossen. Dann MESSEN.',
 1281: 'Fernes Ende kurzschließen: Kurzschlussstecker oder Seele mit Schirm verbinden. Dann MESSEN.',
 1288: 'IMPEDANZ (Z0)', 1295: 'Nicht bestimmbar', 1296: 'Längeres Kabel oder Enden prüfen.',
 1302: ['VERKÜRZUNGSFAKTOR', 'Länge fehlt'], 1304: 'LÄNGE (DEINE)', 1306: 'LAUFZEIT (EINFACH)',
 1308: 'Dieser Verkürzungsfaktor ist unwahrscheinlich (echtes Koax: ca. 0.60 bis 0.95): Länge prüfen.',
 1309: 'Z0 folgt aus Leerlauf und Kurzschluss, ohne VF. VF NUTZEN speichert den Faktor für die Kabelprüfung.',
 1310: ['Z0 folgt aus Leerlauf und Kurzschluss, ohne VF. Koax hat meist 50 oder 75 ', '; Zweidrahtleitung mehr.'],
}

UI = {
 141: 'HF GESAMT',
 157: 'LoRa / ISM', 158: ['Andere Dienste', 'Flug \\x80 See \\x80 GMRS \\x80 CB'],
 253: 'IMPORT', 254: 'VON SD', 255: 'PLATZ ',
 401: 'HOCH',
 411: 'SWR am Ziel, bestes SWR, 2:1-Breite und Trimmhinweis für das gewählte Band.',
 412: 'Bestes SWR jedes Bandes einer Gruppe. Gut für Mehrbandantennen.',
 413: 'Eine Frequenz live: SWR, Impedanz und L oder C. Zum Abgleichen von Tuner, Stab oder Anpassung.',
 414: 'SWR über das Band mit Marker. Taster verschiebt ihn, Antippen springt.',
 415: 'Länge, Dämpfung und offenes oder kurzes Ende eines Koaxkabels. Fernes Ende offen lassen.',
 416: 'Gespeicherte Messungen der Antennenprüfung. Über eine Live-Messung legen und vergleichen.',
 417: 'Schritt für Schritt: Leerlauf, Kurzschluss und Last an PORT 1.',
 418: 'Smith, R + jX und Koax-Test, wenn SWR allein nicht reicht.',
 419: 'Farben, Anzeigerichtung, Tasterrichtung und Touch-Kalibrierung.',
 423: 'Impedanz im Smith-Diagramm, mit 2:1-Kreis und Marker.',
 424: 'Wirk- und Blindwiderstand über das Band, mit Marker.',
 425: 'Impedanz Z0 eines Kabels aus Leerlauf und Kurzschluss, mit Länge auch der VF.',
 432: '#ERWEITERT\nDiese Seiten gehen über SWR hinaus: Smith-Diagramm und R + jX über das Band mit Marker sowie der Koax-Test für die Kabelimpedanz.\n',
 433: 'Zum Prüfen einer Antenne nicht nötig, das macht die Antennenprüfung. Taster halten oder MENÜ führt zum Hauptmenü.',
 439: '#BEDIENUNG\nTaster kippen bewegt (halten läuft weiter), drücken öffnet, lange drücken geht zurück. Zeilen und Tasten sind antippbar. Titel mit ? öffnet die Hilfe.\n',
 442: '#ERSTER START\nJeden Bereich einmal mit OPEN, SHORT und LOAD aus dem Zubehör kalibrieren. Vorher ist kein Wert verlässlich.',
 447: '#ANTENNENPRÜFUNG\nDie große Zahl ist das SWR am ZIEL: GUT / OK / HOCH, bis zu fünf Quadrate. BESTES SWR ist der tiefste Punkt der Messung.\n',
 448: '#ZIEL UND BETRIEBSART\nBETRIEBSART: CW, DIGITAL, SSB, AM, FM. Das ZIEL springt in die Mitte dieses Bandplan-Teils (ITU-Region).\n',
 449: 'Taster drücken: nächste Art. Kippen verschiebt das ZIEL, Antippen: Eingabe.\n',
 450: '#ABGLEICH\nKÜRZEN: Dip unter dem Ziel, Antenne zu lang. VERLÄNGERN: zu kurz.\n',
 451: '#TASTEN\nPfeile wechseln das Band, BAND öffnet die Liste, SPEICHERN sichert.',
 452: '#MULTIBAND-SCAN\nMisst jedes Band einer Gruppe nacheinander und zeigt bestes SWR und Frequenz. Gut für Fächerdipole, EFHW und Vertikals.\nGRUPPE wählt HF, VHF/UHF, LoRa oder andere. Ein Band antippen öffnet die Prüfung.',
 453: '#KOAX-TEST\nMisst die Impedanz Z0 eines Kabels und bei bekannter Länge den Verkürzungsfaktor VF. Für unbeschriftetes Koax und Eigenbau.\n',
 454: 'Erst offen, dann kurzgeschlossen messen: Z0 = Wurzel aus (Z offen x Z kurz). Braucht die HF-Kalibrierung (kurze Kabel: VHF/UHF).\n',
 455: 'VF NUTZEN speichert den VF für die Kabelprüfung.',
 456: '#ABSTIMMEN\nEine Frequenz live gemessen: zum Abgleichen von Tuner, Anpassnetz oder Stabantenne.\n',
 457: ['FREQ oder Frequenz antippen zum Eingeben. Taster und ', ' / + ändern sie um SCHRITT. Die weiße Linie zeigt das beste SWR seit Beginn.'],
 458: '#KABELPRÜFUNG\nKoax an PORT 1, fernes Ende offen. KOAX drücken, Typ wählen oder EIGEN, dann MESSEN.\n',
 459: 'Die Länge folgt aus dem VF, daher den richtigen Typ wählen.\n',
 460: 'Dämpfung gilt einfach für das ganze Kabel: letztes Band und unter LISTE alle. LoRa braucht die LoRa / 33cm-Kalibrierung.\n',
 461: 'Bei KURZSCHL. zeigt die Länge den Abstand dorthin.',
 462: '#DIAGRAMME\nSWR, Smith und R + jX über das Band. Taster kippen verschiebt den Marker, oder antippen. Werte oben.\nDrücken oder DIAGRAMM wechselt. Pfeile wechseln das Band.\n',
 463: 'Im Smith-Diagramm ist der grüne Kreis SWR 2:1, innen unter 2.',
 464: '#MESSWERTSPEICHER\nMessungen aus der Antennenprüfung. Eine wählen, um ihre Kurve unter die Live-Messung zu legen und die Änderung zu sehen.',
 465: ['#EINSTELLUNGEN\nReferenz 75 ', ' für TV-Koax und 75-', '-Antennen: SWR und Smith beziehen sich auf 75 ', '. Wie gewohnt mit 50-', '-LOAD kalibrieren.\n'],
 466: '#ITU-REGION\nBandplan für die Zielfrequenzen und regionale Bandkanten (40m, 80m, 160m, 2m, 70cm). Deutschland ist Region 1.\n',
 467: '#TOUCH-KALIBRIERUNG\nStift oder Fingernagel benutzen, nicht die Fingerkuppe, sonst sitzen Tipper daneben.\n',
 486: 'HILFE', 489: 'ZURÜCK',
 492: ['Antennenprüfung', 'Multiband-Scan', 'Abstimmhilfe', 'SWR-Diagramm', 'Kabelprüfung'],
 493: ['Messwertspeicher', 'Kalibrieren', 'Erweitert', 'Einstellungen'],
 495: 'HAUPTMENÜ', 500: '1 Freq.', 501: 'Eigen', 503: ' gespeich.', 504: 'leer', 506: 'Kurven, Koax',
 507: ['HIER STARTEN', 'OK', 'NÖTIG'],
 515: 'Starter-Kalibrierung: grobe Messung sofort möglich. Für echte Genauigkeit selbst kalibrieren.',
 516: 'Noch keine Kalibrierung. Mit Kalibrieren beginnen: etwa eine Minute, nur einmal nötig.',
 518: ['ZURÜCK', 'AUF', 'AB', 'ÖFFNEN'],
 522: ['Smith-Diagramm', 'R + jX Diagramm', 'Koax-Test'], 523: 'ERWEITERT',
 530: ['MENÜ', 'AUF', 'AB', 'ÖFFNEN'],
 534: 'ANTENNENPRÜFUNG', 540: ['MENÜ', 'LEEREN', 'BAND'], 541: ['KAL', 'SPEICH.'],
 544: 'VERGLEICH #', 546: 'war ',
 568: 'MULTIBAND-SCAN', 575: 'HOCH', 587: 'OHNE KAL', 588: 'misst...',
 593: 'Messe ein Band nach dem anderen...',
 594: 'Bestes SWR und Frequenz in MHz. Band antippen zum Abgleichen. GRUPPE wählt HF, VHF/UHF, LoRa, andere.',
 595: ['MENÜ', 'GRUPPE', 'SCAN', 'ÖFFNEN'],
 599: 'BÄNDER', 602: 'Gruppe wählen, dann Band. Unkalibrierte Bänder führen direkt zur Kalibrierung.',
 603: ['ZURÜCK', 'MENÜ', 'AUF', 'AB', 'WÄHLEN'], 611: 'OHNE KAL', 615: ['ZURÜCK', 'AUF', 'AB', 'WÄHLEN'],
 619: 'KALIBRIEREN', 621: ['HF alle Bänder', 'VHF / UHF', 'LoRa / 33cm'], 623: '1 bis 3 GHz', 626: 'Nur dieses Band',
 627: 'Du brauchst OPEN, SHORT und LOAD. Dauert etwa eine Minute, danach sind alle Bänder des Bereichs bereit.',
 628: ['MENÜ', 'AUF', 'AB', 'START'],
 634: ['ZURÜCK', 'MISST...'], 635: ['ZURÜCK', 'TROTZDEM', 'NOCHMAL'], 636: ['ZURÜCK', 'TROTZDEM', 'NEU MESSEN'],
 637: ['ZURÜCK', 'MESSEN'], 640: 'KALIBRIEREN', 658: ['MENÜ', 'NEU', 'ANT.-PRÜFUNG'],
 664: 'EINSTELLUNGEN', 665: 'Farbschema', 666: 'Helligkeit',
 670: ['Anzeige', 'Normal', 'Gedreht'], 672: ['Anzeige', 'Gedreht', 'Anschl. oben'],
 674: ['Tasterrichtung', 'Umgekehrt', 'Normal'], 676: ['Touch-Kalibrierung', '3 Kreuze'],
 678: ['Touch-Kalibrierung', 'Querformat'],
 684: 'Referenz', 685: 'ITU-Region', 687: 'Generatorchip',
 688: ['Firmware-Update', 'nochmal', 'DFU-Modus'], 690: 'Info',
 695: 'Zweimal drücken: Bildschirm wird dunkel, bereit für neue Firmware per USB. Aus/ein bricht ab.',
 696: [' für TV-Koax und 75-', '-Antennen. Wie gewohnt mit 50-', '-LOAD kalibrieren.'],
 697: 'IARU Region 1 Europa/Afrika, 2 Amerika, 3 Asien-Pazifik. Bestimmt Zielfrequenzen und Bandkanten.',
 698: 'Stift oder Fingernagel benutzen, keine Fingerkuppe. Sonst wird die Kalibrierung ungenau.',
 702: 'ÄNDERN schaltet weiter. Anzeige: ändern, falls das Bild auf dem Kopf steht.',
 706: ['MENÜ', 'AUF', 'AB', 'ÄNDERN'], 710: 'INFO', 715: ' \\x80 LiteVNA 64 DE ', 721: 'ZURÜCK',
 724: 'ABSTIMMEN', 736: ['MENÜ', 'SCHRITT'],
 740: ['SWR-DIAGRAMM', 'SMITH-DIAGRAMM', 'R + jX DIAGRAMM'],
 770: ['OHNE KAL: Werte nur grob', 'Kippen: Marker. Drücken: nächstes Diagramm'],
 771: ['ZURÜCK', 'MENÜ', 'DIAGR.'],
 781: 'Eigen', 782: ['EIGENER VF', 'KABELPRÜFUNG'],
 800: 'ABBRUCH', 801: ['ABBRUCH', 'EIGEN', 'WÄHLEN'], 802: ['MENÜ', 'KOAX', 'FT', 'LISTE'], 803: 'MESSEN',
 810: 'KOAX-TEST',
 816: 'Keine Messung: erst HF alle Bänder kalibrieren (kurze Kabel: auch VHF/UHF).',
 817: 'Fernes Ende schluckt fast alles: Antenne oder Last abziehen.',
 818: 'Zu lang für diese Messung.',
 819: 'Fernes Ende ist kein Kurzschluss. Prüfen und erneut MESSEN.',
 820: 'Fernes Ende ist kurzgeschlossen. Öffnen (ist es offen, hat das Kabel einen Fehler) und erneut MESSEN.',
 825: ['ZURÜCK', 'SCHRITT', 'WEITER'], 826: ['ZURÜCK', 'MESSEN'],
 827: ['ZURÜCK', 'FT', 'NEU', 'VF NUTZEN'], 828: ['ZURÜCK', 'FT', 'NEU'],
 837: 'KABELDÄMPFUNG', 851: 'ZURÜCK',
 855: ['ZIELFREQUENZ', 'FREQUENZEINGABE'], 858: ['ZURÜCK', 'RESET'], 859: 'ZURÜCK',
 864: 'MESSWERTSPEICHER',
 877: 'VERGLEICH legt die Kurve unter die Live-Messung desselben Bandes. Die neuesten 10 bleiben.',
 878: 'Noch nichts gespeichert. In der Antennenprüfung mit SPEICH. eine Messung sichern.',
 880: ['MENÜ', 'SICHER?', 'LÖSCHEN', 'VERGLEICH'], 881: 'MENÜ',
 1576: 'keine SD', 1659: 'Außerhalb des Messbereichs',
 1667: ['Zu niedrig: ab 10 kHz', 'Zu hoch für dieses Gerät'], 1669: ['Zu niedrig: ab 10 kHz', 'Zu hoch für den H4'],
 1767: ' gesichert', 1770: ' geladen',
}

LV = {
 517: 'Touch-Kalibrierung', 518: 'Jedes gelbe Kreuz in der Mitte antippen,', 519: 'mit Fingernagel oder Stift.',
 520: 'Taster links/rechts: unverändert lassen', 574: 'Firmware-Update',
 575: 'Taster loslassen. Das Gerät startet', 576: 'den Bootloader für die Firmwaredatei.', 577: 'Aus- und einschalten bricht ab.',
 608: 'Zurück zur Original-Firmware: mit gedrücktem', 609: 'Taster einschalten, dann die Originaldatei',
 610: 'mit dem üblichen Update-Programm senden.',
 616: ['Kein Referenztakt', 'DipStick kann ohne ihn nicht messen.'],
 625: 'Geräteinfo 2 (nichts wird geschrieben)', 638: ['oberes RAM OK', 'oberes RAM FEHLER'],
 673: 'Lösche Daten...', 676: ['Daten gelöscht', 'LÖSCHEN FEHLER'],
 677: ['Jetzt die Original-Firmware senden.', 'Nichts weiter geändert.'],
 678: 'Ausschalten, mit gedrücktem Taster einschalten', 679: 'und die Datei mit lv_flash.py senden.',
 686: 'Signalquelle antwortet nicht',
}

PORT = {8: 'PORT 1', 9: ' PORT 2 unbenutzt', 11: 'LEERLAUF (OPEN) auf PORT 1 schrauben. Handfest genügt.'}

#----------------------------------------------------------------------------
# Umlaute: aus den vorhandenen Glyphen zusammengesetzt, ß gezeichnet
def parse(src, name):
    g = re.search(r'static const dt_glyph_t %s_g\[\] = \{\n(.*?)\n\};' % name, src, re.S)
    b = re.search(r'static const uint8_t %s_b\[\d+\] = \{\n(.*?)\n?\};' % name, src, re.S)
    glyphs = [[int(x) for x in m.split(',')] for m in re.findall(r'\{([^{}]*)\}', g.group(1))]
    data = [int(x, 16) for x in re.findall(r'0x[0-9a-f]{2}', b.group(1))]
    f = re.search(r'const dt_font_t %s = \{%s_g, %s_b, 0x(\w+), 0x(\w+), (\d+), (\d+), (\d)\};' % (name, name, name), src)
    return dict(g=glyphs, d=data, first=int(f[1], 16), height=int(f[3]), ascent=int(f[4]), rle=int(f[5]))

def bitmap(f, ch):
    off, w, h, xo, yo, adv = f['g'][ord(ch) - f['first']]
    n, px, i = w * h, [], off
    while len(px) < n:
        v = f['d'][i]; i += 1
        if f['rle']: px += [v >> 4] * ((v & 15) + 1)
        else: px += [v >> 4, v & 15]
    return [px[r * w:(r + 1) * w] for r in range(h)], w, h, xo, yo, adv

def raster(w, h, dist, rad):
    S = 6
    return [[int(15 * sum(dist(x + (i + .5) / S, y + (j + .5) / S) <= rad for i in range(S) for j in range(S)) / S / S + .5)
             for x in range(w)] for y in range(h)]

def seg(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy or 1)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)

def umlaut(f, base, bold):
    rows, w, h, xo, yo, adv = bitmap(f, base)
    cap = bitmap(f, 'H')[2]
    d = max(2, round(cap * (0.24 if bold else 0.20)))
    gap = 1 if cap < 18 else 2
    ytop = yo - d - gap
    if ytop < 0:                       # Grossbuchstabe: Buchstabe stauchen, damit die Punkte in die Zeile passen
        cut = -ytop
        drop = {int((k + 1) * h / (cut + 1)) for k in range(cut)}
        rows = [r for i, r in enumerate(rows) if i not in drop]
        yo, ytop = yo + cut, 0
    cx = (w / 2.0)
    off = max(d * 0.5 + 0.6, w * 0.22)
    dots = raster(w, d, lambda x, y: min(math.hypot(x - cx + off, y - d / 2), math.hypot(x - cx - off, y - d / 2)), d / 2)
    pad = [[0] * w for _i in range(yo - ytop - d)]
    return dots + pad + rows, w, xo, ytop, adv

def eszett(f, bold):
    _r, _w, ch, _x, cy, _a = bitmap(f, 'H')
    lw, lh = bitmap(f, 'l')[1:3]
    s = max(1.0, ch * (0.19 if bold else 0.12))
    w, h = max(5, round(ch * 0.66)), ch
    l, r, t, b = s / 2, w - s / 2, s / 2, h - s / 2
    mid, q = h * 0.43, w * 0.70
    pts = [(l, b), (l, h * 0.26), (l + w * 0.08, h * 0.10), (w * 0.42, t), (q - w * 0.05, h * 0.09), (q + w * 0.04, h * 0.22),
           (q - w * 0.08, h * 0.34), (w * 0.47, mid), (w * 0.72, h * 0.52), (r, h * 0.70), (r - w * 0.07, h * 0.87),
           (w * 0.66, b), (w * 0.42, b)]
    rows = raster(w, h, lambda x, y: min(seg((x, y), pts[i], pts[i + 1]) for i in range(len(pts) - 1)), s / 2)
    return rows, w, 0, cy, w + 1

def encode(rows, rle):
    nib = [v for r in rows for v in r]
    out, i = [], 0
    if rle:
        while i < len(nib):
            v, n = nib[i], 1
            while i + n < len(nib) and nib[i + n] == v and n < 16: n += 1
            out.append(v << 4 | (n - 1)); i += n
    else:
        nib += [0] * (len(nib) & 1)
        out = [nib[i] << 4 | nib[i + 1] for i in range(0, len(nib), 2)]
    return out

FONTS = {'dt_font_title': True, 'dt_font_big': True, 'dt_font_body': False, 'dt_font_bodyb': True,
         'dt_font_small': False, 'dt_font_smallb': True}

def fonts():
    src, crlf = load('vna_modules/dt_fonts.c')
    out = ['// Von tools/lang_de.py aus dt_fonts.c erzeugt: zusaetzlich 0x85-0x8B = ae oe ue Ae Oe Ue ss.',
           '// Lizenz wie dt_fonts.h (SIL OFL 1.1, veraenderte Bitmaps).', '#ifdef DT_LANG_DE', '#include "dt_fonts.h"', '']
    body = parse(src, 'dt_font_body')
    for name in ['dt_font_huge', 'dt_font_title', 'dt_font_big', 'dt_font_body', 'dt_font_bodyb', 'dt_font_small',
                 'dt_font_smallb', 'dt_font_star16', 'dt_font_star24']:
        f = parse(src, name)
        if name in FONTS:
            bold = FONTS[name]
            # bodyb/title fehlen Zeichen (z.B. Kleinbuchstaben): aus big bzw. body gleicher Groesse uebernehmen
            donor = {'dt_font_bodyb': body}.get(name)
            last = f['first'] + len(f['g']) - 1
            while f['first'] + len(f['g']) <= 0x8B: f['g'].append([0, 0, 0, 0, 0, 0])
            if donor:
                for c in range(0x20, 0x7F):
                    g, e = f['g'][c - 0x20], donor['g'][c - 0x20]
                    if g[5] == 0 and e[5]:
                        rows = bitmap(donor, chr(c))[0]
                        f['g'][c - 0x20] = [len(f['d'])] + e[1:]
                        f['d'] += encode(rows, f['rle'])
            for code, base in zip(range(0x85, 0x8C), 'aouAOU?'):
                rows, w, xo, yo, adv = eszett(f, bold) if base == '?' else umlaut(f, base, bold)
                f['g'][code - f['first']] = [len(f['d']), w, len(rows), xo, yo, adv]
                f['d'] += encode(rows, f['rle'])
        assert len(f['d']) < 65536
        out.append('static const dt_glyph_t %s_g[] = {' % name)
        out += ['  {%5d,%3d,%3d,%3d,%3d,%3d},' % tuple(g) for g in f['g']]
        out.append('};')
        out.append('static const uint8_t %s_b[%d] = {' % (name, len(f['d'])))
        out += ['  ' + ','.join('0x%02x' % v for v in f['d'][i:i + 24]) + ',' for i in range(0, len(f['d']), 24)]
        out.append('};')
        out.append('const dt_font_t %s = {%s_g, %s_b, 0x%02x, 0x%02x, %d, %d, %d};\n' %
                   (name, name, name, f['first'], f['first'] + len(f['g']) - 1, f['height'], f['ascent'], f['rle']))
    out.append('#endif')
    save('vna_modules/dt_fonts_de.c', '\n'.join(out) + '\n', crlf)
    sub('vna_modules/dt_fonts.c', '#include "dt_fonts.h"\n', '#include "dt_fonts.h"\n#ifndef DT_LANG_DE   // deutsche Fassung: dt_fonts_de.c\n')
    src, crlf = load('vna_modules/dt_fonts.c')
    save('vna_modules/dt_fonts.c', src + '#endif\n', crlf)

def main():
    V, L = 'vna_modules/', 'LITEVNA64/'
    fonts()
    save(V + 'dt_lang.h', '// Sprachwahl: mit -DDT_LANG_DE deutsch, sonst englisch.\n'
         '// Umlaute im Text als Oktal: \\205 ae, \\206 oe, \\207 ue, \\210 Ae, \\211 Oe, \\212 Ue, \\213 ss\n'
         '#pragma once\n#ifdef DT_LANG_DE\n#define TR(en, de) de\n#else\n#define TR(en, de) en\n#endif\n')
    n = 0
    for p, t in [(V + 'dt_screens.c', SCREENS), (V + 'dt_ui.c', UI), (L + 'dipstick.c', LV), (L + 'dt_port_arrow.h', PORT),
                 (V + 'dt_analyzer.c', {44: 'Flugfunk', 46: 'Seefunk'})]:
        n += translate(p, t)
    print('uebersetzte Texte:', n)

    s, u = V + 'dt_screens.c', V + 'dt_ui.c'
    sub(V + 'dt_analyzer.c', '#ifdef __DT_ANALYZER__\n', '#ifdef __DT_ANALYZER__\n#include "dt_lang.h"\n')
    sub(L + 'dipstick.c', '#include "dt_gfx.h"\n', '#include "dt_gfx.h"\n#include "dt_lang.h"\n')
    sub(V + 'dt_screens.h', '#pragma once\n', '#pragma once\n#include "dt_lang.h"\n')
    sub(s, 'char b[80], step[16];', 'char b[128], step[24];')
    # Sterne nur, wenn sie nicht in eine lange Zeilenbeschriftung laufen
    sub(s, 'if (it->stars) rating(r - dt_text_width(&dt_font_small, it->value) - 10, y + (row_h - 9) / 2, 9, it->stars);',
           'int se = r - dt_text_width(&dt_font_small, it->value) - 10;           // stars end here\n'
           '      if (it->stars && x + dt_text_width(&dt_font_big, it->label) + 4 <= se - 57) rating(se, y + (row_h - 9) / 2, 9, it->stars);')
    # Puffer fuer laengere Texte
    sub(u, 'static char buf[8];\n  if (slot < 0)', 'static char buf[12];\n  if (slot < 0)')
    sub(u, 'memcpy(buf, TR("SLOT ", "PLATZ "), 5);\n  dt_fmt_uint(buf + 5, slot);',
           'memcpy(buf, TR("SLOT ", "PLATZ "), sizeof TR("SLOT ", "PLATZ ") - 1);\n  dt_fmt_uint(buf + sizeof TR("SLOT ", "PLATZ ") - 1, slot);')
    sub(u, 'static char title[12], lbl[24];', 'static char title[24], lbl[32];')
    sub(u, 'dt_fmt_uint(title + 9, ref->seq);', 'dt_fmt_uint(title + strlen(title), ref->seq);')
    sub(u, 'static char lbl[DT_SAVED_MAX][12];', 'static char lbl[DT_SAVED_MAX][20];')   # auch im Original zu klein
    sub(u, 'static char cnt[10];', 'static char cnt[24];')

    # 5x7-Schrift der Systemseiten (Touch-Kalibrierung, Update, Fehler): Umlaute aus Grundbuchstabe + Punkten
    lcd = L + 'aether/lcd.c'
    sub(lcd, '/* ---------- text: 5x7 font, any scale, rendered into adc_buf ---------- */\n',
        '/* ---------- text: 5x7 font, any scale, rendered into adc_buf ---------- */\n'
        '#ifdef DT_LANG_DE\n'
        '/* 0x85..0x8B = ae oe ue Ae Oe Ue ss (8 rows per glyph, MSB left, 5 px wide) */\n'
        'static const uint8_t de_bits[7][8] = {\n'
        '    {0x50,0x00,0x60,0x10,0x70,0x90,0x70,0}, {0x50,0x00,0x60,0x90,0x90,0x90,0x60,0},\n'
        '    {0x50,0x00,0x90,0x90,0x90,0x90,0x70,0}, {0x90,0x00,0x60,0x90,0xF0,0x90,0x90,0},\n'
        '    {0x90,0x00,0x60,0x90,0x90,0x90,0x60,0}, {0x90,0x00,0x90,0x90,0x90,0x90,0x60,0},\n'
        '    {0x60,0x90,0x90,0xA0,0x90,0x90,0xA0,0x80} };\n'
        '#define IS_DE(c) ((uint8_t)(c) >= 0x85 && (uint8_t)(c) <= 0x8B)\n'
        '#else\n#define IS_DE(c) 0\n#endif\n')
    sub(lcd, "static int glyph_w(char c) { if", "static int glyph_w(char c) { if (IS_DE(c)) return 4; if")
    sub(lcd, "            char c = s[k]; if (c < FONT_FIRST || c > FONT_LAST) c = '?';\n"
             "            const uint8_t *g = &x5x7_bits[(c - FONT_FIRST) * 7];\n"
             "            int gw = glyph_w(c);\n"
             "            for (int r = 0; r < 7; r++) {\n"
             "                uint8_t bits = r ? g[r] : (gw == 8 ? g[0] : (g[0] & ~7));\n",
             "            char c = s[k]; if (!IS_DE(c) && (c < FONT_FIRST || c > FONT_LAST)) c = '?';\n"
             "            const uint8_t *g = IS_DE(c) ? 0 : &x5x7_bits[(c - FONT_FIRST) * 7];\n"
             "            int gw = glyph_w(c);\n"
             "            for (int r = 0; r < (IS_DE(c) ? 8 : 7); r++) {\n"
             "                uint8_t bits;\n"
             "#ifdef DT_LANG_DE\n"
             "                if (!g) bits = de_bits[(uint8_t)c - 0x85][r]; else\n"
             "#endif\n"
             "                bits = r ? g[r] : (gw == 8 ? g[0] : (g[0] & ~7));\n")

    c = L + 'compile.sh'
    sub(c, 'OUT=build/LiteVNA64_DipStick-$VERSION\n',
        'OUT=build/LiteVNA64_DipStick-$VERSION\n'
        '# Sprache: deutsch ist Vorgabe, "DT_LANG=en sh compile.sh" baut die englische Fassung\n'
        'LANGDEF=\n'
        'if [ "${DT_LANG:-de}" = de ]; then LANGDEF=-DDT_LANG_DE; OUT=$OUT-DE; fi\n')
    sub(c, 'COMMON="$CPU ', 'COMMON="$CPU $LANGDEF ')
    src, crlf = load(c)
    src = src.replace('LANGDEF=\nif [ "${DT_LANG:-de}" = de ]; then LANGDEF=-DDT_LANG_DE; OUT=$OUT-DE; fi\n', 'LANGDEF=\nif [ "${DT_LANG:-de}" = de ]; then LANGDEF=-DDT_LANG_DE; SUF=-DE; else SUF=; fi\nOUT=$OUT$SUF\n')
    src = src.replace('OUT=build/LiteVNA64_Eraser;', 'OUT=build/LiteVNA64_Eraser$SUF;').replace('OUT=build/LiteVNA64_Info;', 'OUT=build/LiteVNA64_Info$SUF;')
    src = src.replace('for f in dt_screens dt_gfx dt_fonts; do', 'for f in dt_screens dt_gfx dt_fonts dt_fonts_de; do')
    save(c, src, crlf)

if __name__ == '__main__':
    main()
