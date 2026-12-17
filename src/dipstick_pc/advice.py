"""Klartext fuer Einsteiger: Was bedeutet das Ergebnis und was kann man tun?"""

import numpy as np

from . import core
from .core import fmt_freq, num

# Name -> (Faustwert Strahlerlaenge in m * MHz oder None, was veraendert wird)
ANTENNAS = {
    "Weiß ich nicht / andere": (None, ""),
    "Dipol (zwei gleich lange Drähte)": (142.5, "an BEIDEN Enden"),
    "Senkrechtstrahler / Groundplane (λ/4)": (71.3, "am senkrechten Strahler"),
    "CB- oder Mobil-Stabantenne": (None, "am Stab (Madenschraube oder Abgleichstift)"),
    "Endgespeister Draht": (142.5, "am Drahtende"),
    "Handfunk-Wendelantenne": (None, ""),
}


def power_text(gamma_abs, watts):
    lost = min(gamma_abs, 1.0) ** 2
    return (f"{num(lost * 100)} % kommen zurück. Von {watts} W gehen etwa "
            f"{num(watts * (1 - lost))} W in die Antenne.")


def tuning(antenna, f_res, f_goal, length_m=None):
    """Konkreter Abgleich. length_m: vom Benutzer gemessene heutige Gesamtlaenge."""
    factor, where = ANTENNAS[antenna]
    short = f_res > f_goal  # Resonanz zu hoch: Antenne zu kurz
    pct = abs(f_res / f_goal - 1) * 100
    if antenna == "Handfunk-Wendelantenne":
        return ["Diese Antenne lässt sich nicht abgleichen. Probiere eine Antenne, die für das Band gebaut ist."]
    if pct < 0.4:
        return ["Die Resonanz sitzt praktisch richtig. Nichts abschneiden."]
    verb = "verlängern" if short else "kürzen"
    steps = [f"Die Antenne ist zu {'kurz' if short else 'lang'}: Die Resonanz liegt bei {fmt_freq(f_res)}, "
             f"gewünscht ist {fmt_freq(f_goal)}."]
    length = length_m or (factor / (f_res / 1e6) if factor else None)
    if length:
        delta = abs(length * f_res / f_goal - length) * 100
        basis = "deiner Länge" if length_m else "einer geschätzten Länge"
        if antenna.startswith("Dipol"):
            steps.append(f"Rechnerisch auf jeder Seite um {num(delta / 2)} cm {verb} (nach {basis}).")
        else:
            steps.append(f"Rechnerisch {where} um {num(delta)} cm {verb} (nach {basis}).")
        if short:
            steps.append("Zum Verlängern ein Stück gleichen Draht oder ein Rohrstück ansetzen. "
                         "Beim nächsten Neubau 5 % länger zuschneiden.")
        else:
            steps.append("Erst nur die HÄLFTE davon wegnehmen oder umklappen, dann neu messen. "
                         "Abgeschnitten ist schnell, anstückeln ist mühsam.")
    elif antenna.startswith("CB"):
        steps.append(f"Den Stab {'weiter herausziehen' if short else 'weiter hineinschieben'} – immer nur "
                     "2 bis 5 mm, dann neu messen.")
    else:
        steps.append(f"Die Antenne um etwa {num(pct)} % {verb}. Immer in kleinen Schritten, dann neu messen.")
    steps.append("Vor dem Ändern „Kurve merken“ drücken – dann siehst du, ob es besser geworden ist.")
    return steps


def antenna_advice(freqs, gamma, band, antenna, watts, goal=None, length_m=None):
    """Liefert (Erklaerung, Liste der Schritte)."""
    s = core.swr(gamma)
    i = int(np.argmin(s))
    lo, hi = band if band else (freqs[0], freqs[-1])
    goal = goal or ((lo + hi) / 2 if band else None)
    at = int(np.argmin(np.abs(freqs - goal))) if goal else i
    z = core.impedance(gamma[i])
    meaning = (f"Bei {fmt_freq(freqs[at])} beträgt das SWR {core.swr_text(float(s[at]))}. "
               + power_text(float(abs(gamma[at])), watts))

    if np.median(np.abs(gamma)) > 0.9 and s[i] > 8:
        return (meaning + " Praktisch alles wird zurückgeschickt – so darfst du nicht senden.",
                ["Sind alle Stecker fest und richtig herum? Hängt die Antenne wirklich an PORT 1?",
                 "Kabel auf Knicke, Quetschungen und lose Schirmung an den Steckern prüfen.",
                 "Links „Kabel prüfen“ wählen: Das zeigt, in welcher Entfernung der Bruch oder Kurzschluss liegt."])
    if s.max() - s.min() < 0.3 and s.max() < 2.0 and (freqs[-1] - freqs[0]) / freqs[i] > 0.1:
        return (meaning + " Verdächtig: Das SWR ist überall fast gleich. Eine echte Antenne hat eine Delle.",
                ["Hängt vielleicht noch der Dummyload dran?",
                 "Ein nasses oder defektes Kabel schluckt das Signal und täuscht ein gutes SWR vor. "
                 "Mit „Kabel prüfen“ die Dämpfung ansehen."])

    steps = []
    edge = i < 2 or i > len(s) - 3
    if edge or s[i] > 6:
        steps += ["Im gemessenen Bereich ist keine Resonanz zu sehen. Unter „Frei“ viel breiter messen, "
                  "z. B. von der halben bis zur doppelten Frequenz, und schauen, wo die Delle liegt.",
                  "Passt die Antenne überhaupt zum gewählten Band?"]
    elif goal:
        steps += tuning(antenna, float(freqs[i]), float(goal), length_m)

    if not edge and s[i] > 1.6 and s[i] <= 6:
        r = float(z.real)
        if r < 35:
            steps.append(f"Auch in der Resonanz bleibt das SWR bei {num(float(s[i]), 2)}, weil der Widerstand mit "
                         f"{num(r)} Ω zu niedrig ist (Ziel 50 Ω). Bei Stab- und Vertikalantennen: Masse und "
                         "Radials prüfen. Bei Dipolen: höher hängen.")
        elif r > 70:
            steps.append(f"Auch in der Resonanz bleibt das SWR bei {num(float(s[i]), 2)}, weil der Widerstand mit "
                         f"{num(r)} Ω zu hoch ist (Ziel 50 Ω). Groundplane: Radials schräg nach unten biegen. "
                         "Dipol: Höhe ändern oder Enden nach unten neigen.")
    in_band = (freqs >= lo - 1) & (freqs <= hi + 1)
    if band and float(s[in_band].max()) <= 2.0:
        steps.insert(0, "Du kannst im ganzen Band senden. Alles Weitere ist nur Feinschliff.")
    elif float(s[at]) <= 2.0:
        steps.insert(0, f"Bei {fmt_freq(freqs[at])} kannst du senden. Nicht überall im Band ist das SWR so gut.")
    elif float(s[at]) > 3.0:
        steps.append("So lange das SWR über 3 liegt, nicht mit voller Leistung senden.")
    steps.append("Ändern sich die Werte, wenn du das Kabel anfasst oder verlegst? Dann läuft Strom außen am "
                 "Kabel: eine Mantelwellensperre am Speisepunkt hilft.")
    return meaning, steps


HELP = [
    ("Was ist das SWR?",
     "Dein Funkgerät schickt Leistung über das Kabel zur Antenne. Passt die Antenne nicht, kommt ein Teil "
     "zurück. Das SWR (Stehwellenverhältnis) sagt, wie viel.\n\n"
     "SWR 1,0: nichts kommt zurück (ideal)\nSWR 1,5: 4 % zurück – sehr gut\n"
     "SWR 2,0: 11 % zurück – in Ordnung\nSWR 3,0: 25 % zurück – nur mit Tuner\n"
     "SWR über 5: etwas ist kaputt oder völlig falsch"),
    ("Was ist Resonanz?",
     "Jede Antenne hat eine Frequenz, auf der sie am liebsten arbeitet – im Diagramm die tiefste Stelle der "
     "Kurve. Liegt diese Delle zu tief (niedrigere Frequenz), ist die Antenne zu lang. Liegt sie zu hoch, ist "
     "sie zu kurz. Merksatz: länger = tiefer."),
    ("Warum muss ich kalibrieren?",
     "Stecker und Kabel verfälschen die Messung. Beim Kalibrieren zeigst du dem Gerät drei bekannte Fälle "
     "(offen, Kurzschluss, 50 Ω). Daraus rechnet es alles davor heraus.\n\nKalibriere immer dort, wo du "
     "danach misst: Benutzt du ein Messkabel, dann am Ende dieses Kabels."),
    ("Messen an der Antenne – so geht es richtig",
     "• Funkgerät abstecken. NIE senden, während das Messgerät angeschlossen ist.\n"
     "• Antennen können sich statisch aufladen: vor dem Anstecken den Innenleiter kurz gegen den Schirm "
     "überbrücken.\n• Nie in der Nähe von Stromleitungen arbeiten, nie bei Gewitter.\n"
     "• Antenne so messen, wie sie später hängt: gleiche Höhe, gleicher Ort. Am Boden misst man etwas anderes.\n"
     "• Menschen und Metall in der Nähe verändern das Ergebnis."),
    ("Kabel und Dämpfung",
     "Jedes Kabel schluckt Leistung, umso mehr, je länger es ist und je höher die Frequenz. Ein langes dünnes "
     "Kabel lässt das SWR am Funkgerät besser aussehen, als die Antenne wirklich ist. Ab 2 m und 70 cm lohnt "
     "ein dickes, verlustarmes Kabel."),
    ("Was bedeuten Ω, R und X?",
     "Die Impedanz besteht aus dem Wirkanteil R (hier soll die Leistung hin, Ziel 50 Ω) und dem Blindanteil X "
     "(pendelt nur hin und her, Ziel 0 Ω). X positiv: Antenne wirkt zu lang. X negativ: sie wirkt zu kurz. "
     "Das gilt direkt am Speisepunkt; ein langes Kabel dazwischen verdreht die Werte."),
]
