"""Run the local frontend in two independent headless Chrome sessions."""
import json
import subprocess
import time
import uuid
from urllib.parse import urlsplit

from geoai.paths import safe
from geoai.service import bundled, server, theme


CONTROLS = """
(async()=>{
 const get=id=>document.getElementById(id)
 const check=(ok,name)=>{if(!ok)throw Error(name)}
 const canvas=id=>get(id).getContext('2d').getImageData(0,0,1300,1300).data
 const same=(a,b)=>a.every((value,i)=>value===b[i])
 const split=value=>{
  get('split').value=value
  get('split').dispatchEvent(new Event('input'))
 }
 const select=async mode=>{
  get('theme').value=mode
  get('theme').dispatchEvent(new Event('change'))
  await writing
  check(!get('themeStatus').textContent,'preference write')
 }
 const bg=()=>getComputedStyle(document.body).backgroundColor
 try{
  for(let i=0;i<100&&document.body.dataset.ready!=='yes';i++){
   await new Promise(resolve=>setTimeout(resolve,50))
  }
  check(document.body.dataset.ready==='yes','evidence ready')
  check(document.documentElement.dataset.theme==='system','system default')
  get('plus').click()
  const details=get('details').textContent
  get('labels').click()
  const before=canvas('before'), after=canvas('after')
  check(!same(before,after),'distinct images')
  get('compare').click()
  check(!get('slider').hidden&&get('compare').getAttribute('aria-pressed')==='true','compare on')
  split(0)
  check(same(canvas('before'),after),'0% before equals after')
  split(100)
  check(same(canvas('before'),before),'100% before equals before')
  split(41)
  check(get('percent').textContent==='41%','slider value')
  check(get('split').getAttribute('aria-valuetext')==='41% before, 59% after','accessible slider value')
  const mixed=canvas('before')
  check(!same(mixed,before)&&!same(mixed,after),'split combines images')
  await select('dark')
  check(bg()==='rgb(7, 26, 51)','dark color')
  await select('light')
  check(bg()==='rgb(242, 247, 255)','light color')
  check(same(mixed,canvas('before')),'theme leaves image pixels alone')
  get('full').click()
  check(getComputedStyle(get('details').closest('aside')).display==='none','full image')
  get('full').click()
  get('compare').click()
  check(get('slider').hidden&&same(canvas('before'),before),'compare off')
  check(get('zoom').textContent.startsWith('2')&&get('details').textContent===details,
        'zoom and crossing kept')
  get('exports').click()
  check(get('body').textContent.includes('2759.2'),'export total')
  get('close').click()
  await select('dark')
  document.body.dataset.controls='passed'
 }catch(error){document.body.dataset.controls=error.message}
})()
"""


RESTORED = """
addEventListener('DOMContentLoaded',()=>{
 const preferences=document.getElementById('theme')
if(preferences.value==='dark' &&
   document.documentElement.dataset.theme==='dark' &&
   getComputedStyle(document.body).backgroundColor==='rgb(7, 26, 51)'){
    document.body.dataset.restored='dark'
 }
})
"""


def run_chrome(chrome, profile, settings, controls=False):
    profile.mkdir()
    http, url = server(theme_directory=settings)
    handler = http.RequestHandlerClass
    original_get = handler.do_GET
    prefix = urlsplit(url).path

    def probe_get(self):
        # Keep Chrome's load event open until the raster previews finish loading.
        if '?' not in self.path and self.allowed():
            endpoint = self.path[len(prefix):]
            if not endpoint:
                page = bundled('web/index.html').read_bytes()
                page = page.replace(b'__THEME__', theme(settings).encode())
                probes = b'<script async src="wait.js"></script>'
                probes += b'<script defer src="probe.js"></script>'
                return self.send(page.replace(b'</html>', probes + b'</html>'), 'text/html; charset=utf-8')
            if endpoint == 'wait.js':
                time.sleep(7)
                return self.send(b'', 'text/javascript')
            if endpoint == 'probe.js':
                return self.send((CONTROLS if controls else RESTORED).encode(), 'text/javascript')
        return original_get(self)

    handler.do_GET = probe_get
    try:
        arguments = [
            chrome, '--headless=new', '--user-data-dir=' + str(profile),
            '--disk-cache-dir=' + str(profile / 'cache'),
            '--crash-dumps-dir=' + str(profile / 'crash'),
            '--disable-background-networking', '--disable-sync', '--disable-component-update',
            '--disable-gpu', '--disable-breakpad', '--disable-extensions',
            '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1',
            '--no-first-run', '--no-default-browser-check', '--timeout=25000', '--dump-dom', url,
        ]
        result = subprocess.run(arguments, capture_output=True, timeout=50)
        if result.returncode:
            raise RuntimeError(f'Chrome exited with code {result.returncode}')
        return result.stdout.decode('utf-8', 'replace'), http.server_port
    finally:
        http.shutdown()
        http.server_close()


def main():
    test_id = 'browser-' + uuid.uuid4().hex
    root = '.local/state/' + test_id
    settings = root + '/settings'
    safe(settings).mkdir(parents=True)
    chrome = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
    original_theme = theme()
    first, first_port = run_chrome(chrome, safe(root + '/initial'), settings, controls=True)
    if 'data-controls="passed"' not in first:
        import re
        match = re.search(r'data-controls="([^"]+)"', first)
        raise RuntimeError('Browser controls: ' + (match.group(1) if match else 'no result'))
    if theme(settings) != 'dark':
        raise RuntimeError('Dark theme was not saved')
    second, second_port = run_chrome(chrome, safe(root + '/reopened'), settings)
    checks = {
        'comparison_and_theme_controls': True,
        'dark_saved_in_isolated_settings': theme(settings) == 'dark',
        'dark_restored_after_chrome_and_service_relaunch': all(
            fragment in second for fragment in (
                'data-theme="dark"', 'data-restored="dark"', 'data-ready="yes"',
                '847406344', '34.7 m', '2446.5 m', '312.7 m', '82 buildings', '20 roads',
            )
        ),
        'user_preference_preserved': theme() == original_theme,
        'fresh_service_origin': first_port != second_port,
    }
    if not all(checks.values()):
        raise RuntimeError(str(checks))
    report = safe('reports/' + test_id + '.json')
    report.write_text(json.dumps(checks, indent=2), encoding='utf-8')
    print(report.name, json.dumps(checks))


if __name__ == '__main__':
    main()



