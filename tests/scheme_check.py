"""The packaged helper keeps an open desktop page in step with the device theme, and the desktop code uses it."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SOURCE = 'src/geoai/desktop.py'
sys.path.insert(0, str((ROOT / SOURCE).parent))
assert 'follow_device_theme(app,page)' in (ROOT / SOURCE).read_text(encoding='utf8')
from scheme import follow_device_theme
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineProfile
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QApplication
app = QApplication([]); profile = QWebEngineProfile(app); view = QWebEngineView(); page = QWebEnginePage(profile, view)
view.setPage(page); follow_device_theme(app, page)
def js(code):
    out = []; page.runJavaScript(code, 0, out.append)
    for _ in range(200):
        if out: return out[0]
        QTest.qWait(20)
    raise TimeoutError(code)
view.setHtml("<script>let seen=[];const q=matchMedia('(prefers-color-scheme: dark)');q.onchange=()=>seen.push(q.matches)</script>")
view.show(); QTest.qWait(1200)
for scheme, dark in ((Qt.ColorScheme.Dark, True), (Qt.ColorScheme.Light, False), (Qt.ColorScheme.Dark, True)):
    app.styleHints().setColorScheme(scheme); QTest.qWait(400)
    assert js('q.matches') == dark, (scheme, js('q.matches'))
assert js('seen.join()').endswith('false,true')
print('PASS open desktop page followed three device theme changes')
sys.stdout.flush(); os._exit(0)
