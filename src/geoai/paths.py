import os,sys,re,hashlib
from pathlib import Path
ROOT=Path(r'D:\Chatgpt projects\GeoRescue-AI')
def safe(name):
    p=ROOT
    if p.resolve()!=p or Path.cwd()!=p: raise ValueError('Wrong project')
    for s in re.split(r'[/\\]',str(name)):
        if not re.fullmatch(r'[\w.-]+',s) or s.endswith('.') or Path(s).is_reserved(): raise ValueError('Unsafe component')
        p=p/s
        if os.path.lexists(p):
            a=p.lstat()
            if a.st_file_attributes & 1024 or (p.is_file() and a.st_nlink!=1): raise ValueError('Linked path')
        if p.resolve()!=p: raise ValueError('Redirect')
    return p
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
if Path(os.environ.get('TEMP',''))!=safe('.local/temp'): raise RuntimeError('Use bootstrap')

