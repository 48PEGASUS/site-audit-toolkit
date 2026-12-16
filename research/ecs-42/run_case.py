"""Reproduce ECS-42 link status fixture test. Local HTTP only. Python stdlib."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
import json, subprocess, sys, tempfile, hashlib, platform, csv
from datetime import datetime,timezone
HERE=Path(__file__).resolve().parent
EXPECTED_BLOB='a8cb2a88d558faa685dd93cab57841d1fddf9da1'
script=HERE/'static_links.py'
b=script.read_bytes()
assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==EXPECTED_BLOB
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
def html(title,body): return f'<!doctype html><html lang="en"><head><title>{title}</title></head><body><h1>{title}</h1>{body}</body></html>'
def save(root,path,content):
    f=root/path;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(content)
svg='<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"><rect width="10" height="10" fill="orange"/></svg>'
with tempfile.TemporaryDirectory() as td:
    base=Path(td);root=base/'site';root.mkdir()
    save(root,'index.html',html('Home','<a href="/services.html">Services</a><a href="/contact.html">Contact</a><a href="/missing.html">About</a><img src="/assets/logo.svg" alt="Logo">'))
    save(root,'services.html',html('Services','<a href="/index.html">Home</a><a href="/contact.html">Contact</a><a href="/legacy.html">Details</a><a href="/soft404.html">Estimate</a><img src="/assets/missing.svg" alt="Illustration">'))
    save(root,'contact.html',html('Contact','<a href="/index.html">Home</a>'))
    save(root,'soft404.html',html('Page not found','<p>Intentionally incorrect content; HTTP 200.</p>'))
    save(root,'assets/logo.svg',svg)
    server=ThreadingHTTPServer(('127.0.0.1',0), partial(Quiet,directory=str(root)))
    t=Thread(target=server.serve_forever,daemon=True);t.start()
    url=f'http://127.0.0.1:{server.server_address[1]}'
    obs=[]
    try:
      for stage in ('baseline','remediated'):
        if stage=='remediated':
          save(root,'missing.html',html('About','<p>Expected About page.</p>'))
          save(root,'legacy.html',html('Details','<p>Expected Details page.</p>'))
          save(root,'assets/missing.svg',svg)
        for trial in range(1,4):
          r=subprocess.run([sys.executable,str(script),url,str(root)],cwd=base,check=True,capture_output=True,text=True)
          data=json.loads((base/'links.json').read_text())
          statuses=dict(sorted(data['internal'].items()))
          expected_bad={'/assets/missing.svg','/legacy.html','/missing.html'} if stage=='baseline' else set()
          assert len(statuses)==8 and not data['external']
          assert {p for p,v in statuses.items() if v!=200}==expected_bad
          assert all(v==404 for p,v in statuses.items() if p in expected_bad)
          assert statuses['/soft404.html']==200
          obs.append({'stage':stage,'trial':trial,'outputs':statuses,'external':data['external'],'stdout':r.stdout,'passed':True})
      import urllib.request
      with urllib.request.urlopen(url+'/soft404.html') as response:
          negative={'path':'/soft404.html','status':response.status,'body_contains_page_not_found':'Page not found' in response.read().decode(),'status_only_checker_detected':False}
      assert negative['body_contains_page_not_found'] and negative['status']==200
    finally: server.shutdown(); server.server_close()
    summary={'run_utc':datetime.now(timezone.utc).isoformat(),'python':sys.version,'platform':platform.platform(),'script_git_blob_sha1':EXPECTED_BLOB,'script_sha256':hashlib.sha256(b).hexdigest(),'source':'https://github.com/48PEGASUS/site-audit-toolkit/blob/main/static_links.py','design':'Synthetic local fixture only; three baseline and three remediated repetitions; same 8 unique internal paths; no live site or external links.','observations':obs,'negative_control':negative}
    (HERE/'case-results.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2))
