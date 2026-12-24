import json,sqlite3,secrets,threading,sys,re
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from .paths import safe,digest,ROOT
from pathlib import Path

def bundled(p):
    # The program folder may contain spaces, so it is checked here instead of through safe().
    path=Path(__file__).resolve().parents[2]/p
    if '..' in Path(p).parts or path.resolve()!=path or not path.is_relative_to(ROOT) or path.stat().st_nlink!=1:raise ValueError('Linked path')
    return path

def latest():
    runs=safe('runs')
    if not runs.exists(): return None
    candidates=[safe('runs/'+p.name) for p in runs.iterdir() if re.fullmatch('[0-9a-f]{32}',p.name)]
    if not candidates:return None
    run=max(candidates,key=lambda x:x.stat().st_mtime_ns).name
    def asset(n):return safe('runs/'+run+'/'+n)
    d=json.loads(asset('event_manifest.json').read_bytes())
    if d['run']!=run or d['schema']!=1:raise ValueError('Incompatible evidence')
    for n in ('before.png','after.png','exposure.gpkg','valid.png','overlay.png'):
        if digest(asset(n))!=d['checksums'][n]: raise ValueError('Damaged export')
    return d,asset

def review(run,change=None,filename='review.db'):
    for suffix in ('-journal','-wal','-shm'):safe('runtime/'+filename+suffix)
    db=sqlite3.connect(safe('runtime/'+filename))
    try:
        db.execute('PRAGMA foreign_keys=ON')
        db.execute('PRAGMA temp_store=MEMORY')
        db.execute('CREATE TABLE IF NOT EXISTS notes(run TEXT,id TEXT,v INTEGER,note TEXT,created TEXT DEFAULT CURRENT_TIMESTAMP,PRIMARY KEY(run,id,v))')
        if change:
            db.execute('BEGIN IMMEDIATE')
            i=change['id']
            v=db.execute('select coalesce(max(v),0) from notes where run=? and id=?',(run,i)).fetchone()[0]
            if v!=change['v']:raise ValueError('Stale review')
            db.execute('insert into notes(run,id,v,note) values(?,?,?,?)',(run,i,v+1,change['note']))
            db.commit()
        return [dict(id=i,v=v,note=n,time=t) for i,v,n,t in db.execute('select id,v,note,created from notes where run=? order by rowid desc limit 500',(run,))]
    finally:db.close()

def theme(directory='runtime'):
    p=safe(directory+'/theme.txt')
    value=p.read_text() if p.exists() else 'system'
    return value if value in ('light','dark','system') else 'system'

def server(*, theme_directory='runtime'):
    state=latest()
    token='/'+secrets.token_urlsafe(32)+'/'
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def send(self,data,mime='application/json',status=200):
            if not isinstance(data,bytes):data=json.dumps(data).encode()
            self.send_response(status)
            self.send_header('Content-Type',mime)
            self.send_header('Content-Length',str(len(data)))
            self.send_header('Cache-Control','no-store')
            self.send_header('Referrer-Policy','no-referrer')
            self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
            self.end_headers()
            self.wfile.write(data)
        def allowed(self):
            return self.path.startswith(token) and self.headers.get('Host')==host and self.headers.get('Origin',origin)==origin
        def do_GET(self):
            if not self.allowed():return self.send_error(403)
            n=self.path[len(token):]
            if n=='':return self.send(bundled('web/index.html').read_bytes().replace(b'__THEME__',theme(theme_directory).encode()),'text/html; charset=utf-8')
            if n in ('theme.js','style.css'):return self.send(bundled('web/'+n).read_bytes(),'text/css' if n.endswith('css') else 'text/javascript')
            if n in ('app.js','HOW_TO_USE.md'):
                p,m={'':('web/index.html','text/html; charset=utf-8'),'app.js':('web/app.js','text/javascript'),'HOW_TO_USE.md':('docs/HOW_TO_USE.md','text/plain; charset=utf-8')}[n]
                return self.send(bundled(p).read_bytes(),m)
            if n=='event':return self.send(state[0] if state else None)
            if state:
                d,asset=state
                if n=='reviews':return self.send(review(d['run']))
                if n in ('before.png','after.png'):return self.send(asset(n).read_bytes(),'image/png')
                if n in ('exposure.gpkg','event_manifest.json'):return self.send({'file':'runs/'+d['run']+'/'+n,'verified':True})
            self.send_error(404)
        def do_POST(self):
            if self.allowed() and self.headers.get('Origin')==origin and self.path==token+'theme':
                if self.headers.get('Content-Length') not in ('4','5','6'):return self.send_error(400)
                val=self.rfile.read(int(self.headers['Content-Length']))
                if val not in (b'light',b'dark',b'system'):return self.send_error(400)
                tmp=safe(theme_directory+'/'+secrets.token_hex(12)+'.tmp')
                tmp.write_bytes(val)
                tmp.replace(safe(theme_directory+'/theme.txt'))
                return self.send(True)
            if not state or not self.allowed() or self.headers.get('Origin')!=origin or self.path!=token+'reviews':return self.send_error(403)
            try:
                size=int(self.headers['Content-Length'])
                if not 0<size<=4096:raise ValueError()
                change=json.loads(self.rfile.read(size))
                if set(change)!=set(('id','note','v')) or change['id'] not in [r['id'] for r in state[0]['features']] or not isinstance(change['note'],str) or not 0<len(change['note'].strip())<=500 or type(change['v'])!=int:raise ValueError()
                self.send(review(state[0]['run'],change))
            except (ValueError,TypeError,KeyError):self.send({},status=409)
    http=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    host='127.0.0.1:'+str(http.server_port)
    origin='http://'+host
    threading.Thread(target=http.serve_forever,daemon=True).start()
    return http,origin+token




