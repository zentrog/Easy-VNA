"""Name, Fassung und Herkunft des Programms."""

NAME = "Easy-VNA"
APP = "Easy-VNA PC"
VERSION = "1.0"
DATE = "17.12.2026"
AUTHOR = "Andreas Bodyn"
CALL = "DO1ANB"
MAIL = "andreas.bodyn@gmx.de"

ABOUT = f"""<h3>{APP} {VERSION} ({DATE})</h3>
<p>Deutsche Bearbeitung und Weiterentwicklung: <b>{AUTHOR}, {CALL}</b><br>{MAIL}</p>
<p><b>Grundlage dieses Programms</b></p>
<ul>
<li>NanoVNA-Saver, Copyright &copy; 2019, 2020 Rune B. Broberg, Copyright &copy; 2020 ff. NanoVNA-Saver Authors.
Easy-VNA PC verwendet dessen Geräteansteuerung.<br>https://github.com/NanoVNA-Saver/nanovna-saver</li>
</ul>
<p><b>Grundlage der zugehörigen Geräte-Firmware {NAME}</b></p>
<ul>
<li>DipStick for the LiteVNA 64, „Erik's Guided Edition“, Erik Salo<br>https://github.com/eriksalo/LiteVNA64-DipStick</li>
<li>NanoVNA-DipStick, HamRadioDude<br>https://github.com/HamRadioDude/NanoVNA-DipStick</li>
<li>NanoVNA-D, DiSlord; NanoVNA, edy555</li>
<li>AetherVNA, Copyright &copy; 2026 the AetherSDR project; ChibiOS; FatFs</li>
</ul>
<p><b>Verwendete Bibliotheken:</b> Qt und PySide6 (LGPL v3), NumPy, SciPy, pyserial, Python.</p>
<p><b>Lizenz:</b> GNU General Public License Version 3 oder neuer. Du darfst das Programm nutzen, ändern und
weitergeben, wenn der Quelltext mitgegeben wird und die Vermerke erhalten bleiben. Es gibt
<b>keine Gewährleistung</b>. Die Lizenztexte liegen im Ordner „lizenzen“ beim Programm.</p>
<p>Die ursprünglichen Autoren haben diese Fassung weder geprüft noch unterstützen sie sie. Bitte Fehler an
{AUTHOR} melden, nicht an die Originale.</p>"""
