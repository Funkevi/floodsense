"""Interface matrix for FloodSense with isolated settings and an isolated review database."""
import json, os, shutil, subprocess, sys, uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def run_matrix(url, ready, steps, **extra):
    profile = ROOT / '.local/temp' / ('m' + uuid.uuid4().hex[:8])
    profile.mkdir(parents=True)
    config = profile / 'config.json'
    env = os.environ.copy()
    # Chrome refuses remote debugging unless the user folder contains AppData/Local.
    folders = dict(USERPROFILE='u', LOCALAPPDATA='u/AppData/Local', APPDATA='u/AppData/Roaming', TEMP='t', TMP='t')
    for key, name in folders.items():
        (profile / name).mkdir(parents=True, exist_ok=True)
        env[key] = str(profile / name)
    config.write_text(json.dumps(dict(url=url, ready=ready, steps=steps, profile=str(profile / 'c'), **extra)), encoding='utf8')
    try:
        return subprocess.run([r'D:\nodejs\node.exe', str(Path(__file__).with_name('matrix.mjs')), str(config)], cwd=ROOT, env=env, timeout=150).returncode
    finally:
        shutil.rmtree(profile, ignore_errors=True)

from geoai import service
from geoai.paths import safe

token = uuid.uuid4().hex
settings = '.local/state/settings-' + token
safe(settings).mkdir(parents=True)
real_review = service.review
notes = 'matrix-' + token + '.db'
# The app keeps using its own code. Only the database file name changes for this run.
service.review = lambda run, change=None: real_review(run, change, notes)
http, url = service.server(theme_directory=settings)
LONG = 'Inspect the deck and both approaches. ' * 13
steps = [
    dict(do="document.getElementById('split').focus();document.getElementById('compare').click();document.getElementById('split').focus()", keys=['ArrowRight', 'ArrowRight'],
         expect="document.getElementById('percent').textContent==='52%'", label='arrow keys move the comparison'),
    dict(do="document.getElementById('help').focus()", keys=['Enter'], expect="document.getElementById('panel').open", label='Enter opens Help'),
    dict(keys=['Escape'], expect="!document.getElementById('panel').open", label='Escape closes Help'),
    dict(do="document.getElementById('filter').value='bridge';document.getElementById('filter').onchange();document.getElementById('note').focus()", type=LONG,
         expect="document.getElementById('note').value.length>450&&document.getElementById('note').value.length<=500", label='long note accepted up to its limit'),
    dict(do="document.getElementById('save').click()", expect="document.getElementById('history').textContent.includes('both approaches')&&document.documentElement.scrollWidth<=innerWidth", label='long note saved without layout overflow'),
    dict(reload=True, do="document.getElementById('filter').value='bridge';document.getElementById('filter').onchange()", expect="document.getElementById('history').textContent.includes('both approaches')", label='note survives reopening'),
    dict(do="document.getElementById('undo').click()", expect="document.getElementById('history').textContent.includes('[withdrawn]')&&document.getElementById('undo').hidden", label='undo keeps both revisions'),
    dict(do="document.getElementById('note').value='Draft kept while moving';document.getElementById('next').click()", expect="document.getElementById('note').value===''", label='draft leaves with its own feature'),
    dict(do="document.getElementById('filter').value='bridge';document.getElementById('filter').onchange()", expect="document.getElementById('note').value==='Draft kept while moving'", label='draft restored on return'),
    dict(offline=True, do="document.getElementById('save').click()", expect="document.getElementById('notice').textContent.startsWith('Cannot save')&&document.getElementById('note').value==='Draft kept while moving'", label='failed save keeps the draft'),
    dict(do="const s=document.getElementById('theme');s.value='dark';s.dispatchEvent(new Event('change'))", expect="document.documentElement.dataset.theme==='dark'&&document.getElementById('note').value==='Draft kept while moving'", label='theme change during a failed save keeps the draft'),
    dict(offline=False, do="document.getElementById('save').click()", expect="document.getElementById('notice').textContent==='Saved locally'", label='save recovers after reconnecting'),
]
try:
    code = run_matrix(url, "document.body.dataset.ready==='yes'", steps, themes=['system', 'light', 'dark'])
finally:
    http.shutdown()
    http.server_close()
    safe('runtime/' + notes).unlink(missing_ok=True)
    shutil.rmtree(safe(settings), ignore_errors=True)
sys.exit(code)
