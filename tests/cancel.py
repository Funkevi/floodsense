"""Stop a pilot run part way and confirm the saved runs are untouched. Only this test's own folder is removed."""
import hashlib, shutil, subprocess, sys, time
from pathlib import Path
from geoai.paths import safe
def state():
    return {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(safe('runs').rglob('*')) if p.is_file()}
before, earlier = state(), {p.name for p in safe('runs').iterdir()}
work = subprocess.Popen([sys.executable, '-B', '-m', 'geoai', 'pilot'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
limit = time.monotonic() + 60
while not (left := {p.name for p in safe('runs').iterdir()} - earlier):
    assert work.poll() is None and time.monotonic() < limit, 'pilot ended before it could be stopped'
    time.sleep(.01)
work.kill(); work.wait()
left = {p.name for p in safe('runs').iterdir()} - earlier
try: assert left and all(name.endswith('.partial') for name in left), left
finally:
    for name in left: shutil.rmtree(safe('runs/' + name))
assert state() == before
print('PASS stopped pilot left only an unfinished folder and', len(before), 'saved files unchanged')
