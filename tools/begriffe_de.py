# Kalibriersatz heisst wie auf den Teilen: OPEN / SHORT / DUMMYLOAD (nur deutsche Texte)
import io

def patch(path, pairs):
    raw = io.open(path, encoding='utf-8', newline='').read()
    crlf = '\r\n' in raw
    s = raw.replace('\r\n', '\n')
    for old, new, n in pairs:
        assert s.count(old) == n, (path, old, s.count(old))
        s = s.replace(old, new)
    io.open(path, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)

patch('vna_modules/dt_screens.c', [
    (r'"LEERLAUF"), TR("SHORT", "KURZSCHLUSS")', r'"OPEN"), TR("SHORT", "SHORT")', 1),
    (r'"LAST")', r'"DUMMYLOAD")', 2),
    (r'"Teil: "', r'"Jetzt: "', 1),
    (r'TR("Swap in the ", "Jetzt ")', r'TR("Swap in the ", "")', 1),
    (r'" an PORT 1 stecken, dann MESSEN."', r'" an PORT 1 schrauben, dann MESSEN."', 1),
    (r'"OPEN und LOAD gleich"', r'"OPEN = DUMMYLOAD?"', 1),
    (r'"OPEN wirkt wie LOAD"', r'"OPEN wie DUMMYLOAD"', 1),
    (r'"Ein Teil war falsch. LEERLAUF an', r'"Ein Teil war falsch. OPEN an', 1),
    (r'"LEERLAUF wieder an PORT 1 stecken', r'"OPEN wieder an PORT 1 schrauben', 1),
    (r'stecken, dann NOCHMAL dr\207cken."', r'schrauben, dann NOCHMAL dr\207cken."', 1),
    (r'TR("an OPEN", "LEERLAUF")', r'TR("an OPEN", "OPEN")', 1),
    (r'TR("a SHORT", "KURZSCHL.")', r'TR("a SHORT", "SHORT")', 1),
    (r'" Leerlauf, Kurzschl., Last"', r'" open, short, dummyload"', 1),
])
patch('vna_modules/dt_ui.c', [
    (r'"Schritt f\207r Schritt: Leerlauf, Kurzschluss und Last an PORT 1."', r'"Schritt f\207r Schritt: OPEN, SHORT und DUMMYLOAD an PORT 1."', 1),
    (r'"#ERSTER START\nJeden Bereich einmal mit OPEN, SHORT und LOAD', r'"#ERSTER START\nJeden Bereich einmal mit OPEN, SHORT und DUMMYLOAD', 1),
    (r'"Du brauchst OPEN, SHORT und LOAD.', r'"Du brauchst OPEN, SHORT, DUMMYLOAD.', 1),
    (r'"-LOAD kalibrieren.\n"', r'"-Dummyload kalibrieren.\n"', 1),
    (r'"-LOAD kalibrieren."', r'"-Dummyload kalibrieren."', 1),
])
patch('LITEVNA64/dt_port_arrow.h', [
    (r'"LEERLAUF (OPEN) auf PORT 1 schrauben.', r'"OPEN auf PORT 1 schrauben.', 1),
])
print('ok')
