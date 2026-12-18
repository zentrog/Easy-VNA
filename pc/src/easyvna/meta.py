"""Name, Fassung und Herkunft des Programms."""

NAME = "SimpleVNA"
APP = "SimpleVNA PC"
VERSION = "1.11"
REPO = "zentrog/SimpleVNA"
DATE = "18.12.2026"
AUTHOR = "Andreas Bodyn"
CALL = "DO1ANB"
MAIL = "andreas.bodyn@gmx.de"

ABOUT = f"""<h3>{APP} {VERSION} ({DATE})</h3>
<p>Deutsche Bearbeitung und Weiterentwicklung: <b>{AUTHOR}, {CALL}</b><br>{MAIL}</p>
<p><b>Eigene Version von DO1ANB.</b> SimpleVNA baut auf DipStick auf, kommt aber nicht vom DipStick-Team. Fragen und Fehler
bitte an mich (Knopf „Feedback senden“), nicht an die Originale.</p>
<p><b>Grundlage dieses Programms</b></p>
<ul>
<li>NanoVNA-Saver, Copyright &copy; 2019, 2020 Rune B. Broberg, Copyright &copy; 2020 ff. NanoVNA-Saver Authors.
SimpleVNA PC verwendet dessen Geräteansteuerung.<br>https://github.com/NanoVNA-Saver/nanovna-saver</li>
</ul>
<p><b>Grundlage der zugehörigen Geräte-Firmware {NAME}</b></p>
<ul>
<li>DipStick for the LiteVNA 64, „Erik's Guided Edition“, Erik Salo<br>https://github.com/eriksalo/LiteVNA64-DipStick</li>
<li>NanoVNA-DipStick, HamRadioDude<br>https://github.com/HamRadioDude/NanoVNA-DipStick</li>
<li>NanoVNA-D, DiSlord; NanoVNA, edy555</li>
<li>AetherVNA, Copyright &copy; 2026 the AetherSDR project</li>
</ul>
<p><b>Verwendete Bibliotheken</b></p>
<p>Qt und PySide6 6.12.1, The Qt Company und weitere Mitwirkende, unter LGPLv3.
NumPy, SciPy und pyserial stehen unter BSD-Lizenzen, Python unter der PSF-Lizenz.
Einzelheiten und Quelltextverweise stehen in HERKUNFT-UND-LIZENZEN.md und im Ordner lizenzen.</p>
<p><b>Lizenz:</b> GNU General Public License Version 3 oder neuer. Du darfst das Programm nutzen, ändern und
weitergeben, wenn der Quelltext mitgegeben wird und die Vermerke erhalten bleiben. Es gibt
<b>keine Gewährleistung</b>. Die Lizenztexte liegen im Ordner „lizenzen“ beim Programm.</p>
<p>Die ursprünglichen Autoren haben diese Fassung weder geprüft noch unterstützen sie sie. Bitte Fehler an
{AUTHOR} melden, nicht an die Originale.</p>"""
