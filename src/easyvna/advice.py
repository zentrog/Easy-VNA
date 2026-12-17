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
    return (f"Von deiner Sendeleistung kommen {num(lost * 100)} Prozent wieder zurück. Sendest du mit "
            f"{watts} Watt, gehen etwa {num(watts * (1 - lost))} Watt in die Antenne.")


def tuning(antenna, f_res, f_goal, length_m=None):
    """Konkreter Abgleich. length_m: vom Benutzer gemessene heutige Gesamtlaenge."""
    factor, where = ANTENNAS[antenna]
    short = f_res > f_goal  # Resonanz zu hoch: Antenne zu kurz
    pct = abs(f_res / f_goal - 1) * 100
    if antenna == "Handfunk-Wendelantenne":
        return ["Diese Antenne lässt sich nicht abgleichen. Probiere eine Antenne, die für das Band gebaut ist."]
    if pct < 0.4:
        return ["Die Resonanz (die tiefste Stelle der Kurve) sitzt praktisch genau dort, wo du sie haben willst. "
                "An der Länge musst du nichts ändern, also bitte nichts abschneiden."]
    verb = "verlängern" if short else "kürzen"
    steps = [f"Die Antenne ist zu {'kurz' if short else 'lang'}. Am besten arbeitet sie zurzeit bei "
             f"{fmt_freq(f_res)}, du möchtest aber {fmt_freq(f_goal)}. "
             + ("Eine zu kurze Antenne schwingt auf einer zu hohen Frequenz." if short
                else "Eine zu lange Antenne schwingt auf einer zu tiefen Frequenz.")]
    length = length_m or (factor / (f_res / 1e6) if factor else None)
    if length:
        delta = abs(length * f_res / f_goal - length) * 100
        basis = ("der Länge, die du eingetragen hast" if length_m
                 else "einer geschätzten Länge; genauer wird es, wenn du oben die heutige Länge einträgst")
        if antenna.startswith("Dipol"):
            steps.append(f"Rechnerisch auf jeder Seite um {num(delta / 2)} Zentimeter {verb} (berechnet mit {basis}).")
        else:
            steps.append(f"Rechnerisch {where} um {num(delta)} Zentimeter {verb} (berechnet mit {basis}).")
        if short:
            steps.append("Zum Verlängern ein Stück gleichen Draht oder ein Rohrstück ansetzen. "
                         "Wenn du die Antenne neu baust, schneide sie 5 Prozent länger zu, als die Rechnung sagt.")
        else:
            steps.append("Erst nur die HÄLFTE davon wegnehmen oder umklappen, dann neu messen. "
                         "Abgeschnitten ist schnell, anstückeln ist mühsam.")
    elif antenna.startswith("CB"):
        steps.append(f"Den Stab {'weiter herausziehen' if short else 'weiter hineinschieben'} – immer nur "
                     "2 bis 5 Millimeter, dann neu messen.")
    else:
        steps.append(f"Die Antenne um etwa {num(pct)} Prozent {verb}. Immer in kleinen Schritten, dann neu messen.")
    steps.append("Bevor du etwas änderst, drücke „Kurve merken“. Nach der nächsten Messung siehst du dann die "
                 "alte und die neue Kurve zusammen und erkennst, ob es besser geworden ist.")
    return steps


def antenna_advice(freqs, gamma, band, antenna, watts, goal=None, length_m=None):
    """Liefert (Erklaerung, Liste der Schritte)."""
    s = core.swr(gamma)
    i = int(np.argmin(s))
    lo, hi = band if band else (freqs[0], freqs[-1])
    goal = goal or ((lo + hi) / 2 if band else None)
    at = int(np.argmin(np.abs(freqs - goal))) if goal else i
    z = core.impedance(gamma[i])
    meaning = (f"Bei {fmt_freq(freqs[at])} beträgt das Stehwellenverhältnis (SWR) {core.swr_text(float(s[at]))}. "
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
        steps += ["Im gemessenen Bereich gibt es keine Stelle, an der die Antenne richtig schwingt. Klicke oben auf "
                  "„Frei“ und miss viel breiter, zum Beispiel von der halben bis zur doppelten Frequenz. Dann "
                  "siehst du, wo die Delle der Kurve wirklich liegt.",
                  "Passt die Antenne überhaupt zum gewählten Band?"]
    elif goal:
        steps += tuning(antenna, float(freqs[i]), float(goal), length_m)

    if not edge and s[i] > 1.6 and s[i] <= 6:
        r = float(z.real)
        if r < 35:
            steps.append(f"Auch in der Resonanz bleibt das SWR bei {num(float(s[i]), 2)}, weil die Antenne mit "
                         f"{num(r)} Ohm zu niederohmig ist (ideal sind 50 Ohm). An der Länge liegt das nicht. Bei "
                         "Stab- und Vertikalantennen die Masse prüfen: guter Kontakt zum Blech oder genügend Radials "
                         "(das sind die Gegengewichtsdrähte am Fuß). Einen Dipol höher hängen.")
        elif r > 70:
            steps.append(f"Auch in der Resonanz bleibt das SWR bei {num(float(s[i]), 2)}, weil die Antenne mit "
                         f"{num(r)} Ohm zu hochohmig ist (ideal sind 50 Ohm). Bei einer Groundplane die Radials (die "
                         "Drähte am Fuß) schräg nach unten biegen. Bei einem Dipol die Höhe ändern oder die Enden nach "
                         "unten neigen.")
    in_band = (freqs >= lo - 1) & (freqs <= hi + 1)
    if band and float(s[in_band].max()) <= 2.0:
        steps.insert(0, "Gute Nachricht: Du kannst im ganzen Band senden. Alles Weitere ist nur Feinschliff.")
    elif float(s[at]) <= 2.0:
        steps.insert(0, f"Bei {fmt_freq(freqs[at])} kannst du senden. Nicht überall im Band ist das SWR so gut.")
    elif float(s[at]) > 3.0:
        steps.append("Solange das SWR über 3 liegt, nicht mit voller Leistung senden. Zu viel zurückkommende "
                     "Leistung kann die Endstufe des Funkgeräts beschädigen.")
    steps.append("Ändern sich die Werte, wenn du das Kabel anfasst oder verlegst? Dann läuft Strom außen am "
                 "Kabelschirm. Abhilfe schafft eine Mantelwellensperre am Speisepunkt, also dort, wo das Kabel an der "
                 "Antenne ankommt: einige Windungen des Kabels durch einen Ferritring.")
    return meaning, steps
