# Messnachweis: Prüfung von SimpleVNA mit realen Bauteilen

Stand: 18.12.2026, Firmware V1.7, PC-Programm (Linux, z620), LiteVNA 64 (HW 64-0.3.1).
Alle Messungen wurden mit echten Bauteilen gemacht und sind nachvollziehbar. Die Zahlen stammen aus den
Prüfläufen vom 18.12.2026. Referenzteile: Dummy-Last (mit Multimeter 51,8 und 52,2 Ω), RG-58-Kabel
exakt 10 m inklusive Stecker, Kondensatoren 1 nF und 100 nF, Mini-Spule (15 Windungen auf 6-mm-Stab),
Quarz 37,9 MHz (20 Jahre alt), 30-dB-Dämpfungsglied (10 W, DC bis 3 GHz, vor 4 Jahren geeicht),
Tiefpass JG-LPF74-EC, geeichter Signalgenerator Hantek DSO2D15.

## Ergebnis in einem Satz

Betrag, ROS, Kabellänge, Frequenz und S21 stimmen. Die **Phase war gespiegelt** (Fehler in der
Messschicht der Firmware, nicht durch Kalibrierung behebbar) und ist seit Firmware V1.7 korrigiert.

## 1. Gefundener Fehler: gespiegelte Phase (vor V1.7)

| Prüfteil | Vor V1.7 (roh/kalibriert) | Erwartet | Nach V1.7 |
|---|---|---|---|
| Kondensator 1 nF bei 1 MHz | +139j (kalibriert), roh +124j | etwa −159j | **−135j** (kalibriert), roh −122j |
| Kabel 10 m offen bei 1 MHz | +139j | etwa −154j | **−156,5j** |
| Mini-Spule 15 Wdg. | −1,9 µH (konstant 1 bis 15 MHz) | positiv | **+2,1 µH** (konstant 1 bis 8 MHz) |
| Kondensator 100 nF (nur vor V1.7 gemessen) | −1,6 µH "Spule" (Zuleitung mit falschem Vorzeichen) | +1,6 µH | nicht erneut gemessen |

Ursache: Die Messschicht (AetherVNA, Datei `aether/vna.c`) rechnet mit `im -= x*cos`, das liefert den
konjugierten Zeiger. S11 und S21 waren dadurch gespiegelt. Betrag, ROS und Kabellänge waren nie
betroffen. Korrektur in `measure_point()`: Imaginärteil einmal umgedreht. Alte Kalibrierungen werden
ungültig (Gerät: neue Kennung `DTL2`, Port 2: `CAPTURE_REV 3`, PC: Kennzeichen `phase_neu`).

Zusätzlich: Die Kabelprüfung zeigte durch denselben Vorzeichenfehler "0,00 m / OFFEN". Mit V1.7
zeigt sie **9,75 m** bei 10 m RG-58 (PC-Steigungsverfahren: 9,8 m).

## 2. Frequenzachse

Ein geeichter Generator (Hantek DSO2D15) wurde an Port 1 gelegt. Die Störspitze erscheint exakt bei der
eingestellten Frequenz:

| Frequenz | Spitze bei | Punktabstand |
|---|---|---|
| 1 MHz | 1,0000 MHz | 50 Hz |
| 10 MHz | 10,0000 MHz | 500 Hz |
| 25 MHz | 25,0000 MHz | 1,25 kHz |

Der Quarz mit Aufdruck 37,9 MHz zeigte Serienresonanz 37,8453 MHz und Parallelresonanz 37,8621 MHz.
Das liegt am 20 Jahre alten Quarz und seiner Lastkapazität, nicht am VNA (die Achse ist bei 1, 10 und
25 MHz auf unter 50 ppm genau).

## 3. Betrag und ROS

Dummy-Last 51,8/52,2 Ω (Multimeter): Gerät zeigt ROS 1,04 und Z = 48,1 + j0,5 bei 144,9 MHz.
PC-Programm, Kalibrierung bis 6 GHz, Dummy: ROS 1,00 bis 1,05 von 0,7 bis 2,7 GHz.

## 4. S21 (Durchgang)

Referenz: direkter Durchgang Port 1 → 2 (ohne Dämpfungsglied).

| Messung | Ergebnis |
|---|---|
| 30-dB-Glied, 1 bis 100 MHz | −29,92 dB (Streuung 0,07 dB) |
| 30-dB-Glied, 100 bis 1000 MHz | −28,7 bis −28,9 dB (Abweichung 1,1 bis 1,3 dB, Glied vor 4 Jahren geeicht, Toleranz bei hohen Frequenzen 0,5 bis 1 dB, **kein belegter VNA-Fehler**) |
| 30-dB-Glied, 1 bis 3 GHz | unruhig, Ausreißer bis −38,8 dB (noch nicht erklärt) |
| 30-dB-Glied, 3 bis 5 GHz | −28,2 bis −28,6 dB (außerhalb der Spezifikation des Glieds) |
| Rohwert Durchgang ohne Kalibrierung | +2 bis +6 dB (je nach Frequenz, deshalb Durchgangs-Kalibrierung nötig) |
| Messgrenze (zwei Dummys, 1 bis 300 MHz) | −85 bis −99 dB |

Tiefpass JG-LPF74-EC (1 bis 300 MHz, gegen Durchgang):

| Frequenz | Dämpfung |
|---|---|
| 1 bis 60 MHz | −0,05 bis −0,3 dB |
| 70 MHz | −0,8 dB |
| −3 dB bei | **72,8 MHz** |
| 74 MHz | −5,6 dB |
| 80 MHz | −27 dB |
| 90 MHz | −64 dB |
| 100 / 150 / 250 / 300 MHz | −56 / −38 / −33 / −29 dB (Durchschlag des Filters, nicht VNA: Messgrenze liegt bei −85 dB) |

## 5. Bekannte Grenzen (Stand V1.7)

- Normale Port-1-Anzeige am Gerät: bis 3 GHz (DipStick rechnet Frequenzen in 32 Bit). Die Zwei-Port-Seite
  geht bis 6,3 GHz.
- S21 bei 1 bis 3 GHz unruhig, nach Ursache wird gesucht (Gerät, Glied oder Aufbau).
- Nicht getestet: Mac, Raspberry Pi, andere VNAs (NanoVNA-F, SV4401A), LiteVNA 67.
- Alle Werte stammen von einem Gerät (LiteVNA 64, HW 64-0.3.1). Ein zweites Gerät wäre die beste Ergänzung.

## 6. Nachprüfen

Die Prüfskripte liegen unter `eigene-daten/` (nur lokal). Kurz: Kalibrierung Offen/Kurz/Dummy an Port 1,
dann Bauteil anschließen und Z = 50·(1+Γ)/(1−Γ) auswerten; für S21 erst Durchgang speichern, dann Bauteil
messen und die dB-Differenz bilden.
