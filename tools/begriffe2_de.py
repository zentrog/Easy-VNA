# Kalibriersatz deutsch: OFFEN / KURZSCHLUSS / DUMMYLOAD
import io, re

def patch(path, pairs):
    raw = io.open(path, encoding='utf-8', newline='').read()
    crlf = '\r\n' in raw
    s = raw.replace('\r\n', '\n')
    for old, new, n in pairs:
        assert s.count(old) == n, (path, old, s.count(old))
        s = s.replace(old, new)
    io.open(path, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)

patch('vna_modules/dt_screens.c', [
    (r'TR("OPEN", "OPEN"), TR("SHORT", "SHORT")', r'TR("OPEN", "OFFEN"), TR("SHORT", "KURZSCHLUSS")', 1),
    (r'"OPEN = DUMMYLOAD?"', r'"OFFEN = DUMMYLOAD?"', 1),
    (r'"OPEN wie DUMMYLOAD"', r'"OFFEN wie DUMMYLOAD"', 1),
    (r'"Ein Teil war falsch. OPEN an', r'"Ein Teil war falsch. OFFEN an', 1),
    (r'"OPEN wieder an PORT 1', r'"OFFEN wieder an PORT 1', 1),
    (r'TR("an OPEN", "OPEN")', r'TR("an OPEN", "OFFEN")', 1),
    (r'TR("a SHORT", "SHORT")', r'TR("a SHORT", "KURZSCHL.")', 1),
    (r'" open, short, dummyload"', r'" offen, kurz, dummyload"', 1),
])
patch('vna_modules/dt_ui.c', [
    (r'"Schritt f\207r Schritt: OPEN, SHORT und DUMMYLOAD an PORT 1."', r'"Schritt f\207r Schritt: OFFEN, KURZSCHLUSS und DUMMYLOAD an PORT 1."', 1),
    (r'"#ERSTER START\nJeden Bereich einmal mit OPEN, SHORT und DUMMYLOAD', r'"#ERSTER START\nJeden Bereich einmal mit OFFEN, KURZSCHLUSS und DUMMYLOAD', 1),
    (r'"Du brauchst OPEN, SHORT, DUMMYLOAD.', r'"Du brauchst OFFEN, KURZSCHLUSS, DUMMYLOAD.', 1),
])
patch('LITEVNA64/dt_port_arrow.h', [
    (r'"OPEN auf PORT 1 schrauben.', r'"OFFEN auf PORT 1 schrauben.', 1),
])
print('ok')
