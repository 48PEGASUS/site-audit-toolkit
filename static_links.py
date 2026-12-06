"""Check links in a static site build against the live site.

Usage: python3 static_links.py https://example.com path/to/site
Scans every .html file under the folder, checks internal paths against the base URL
and external links with HEAD requests, and writes links.json.
"""
import re,glob,sys,json,urllib.request,urllib.parse,os,concurrent.futures as cf
base=sys.argv[1].rstrip('/'); root=sys.argv[2] if len(sys.argv)>2 else 'site'
host=urllib.parse.urlparse(base).netloc.removeprefix('www.')
internal=set(); external={}
for f in glob.glob(root+'/**/*.html',recursive=True):
    t=open(f).read()
    for m in re.findall(r'(?:href|src|data-src|poster)="([^"#]+)',t):
        if m.startswith(('mailto:','tel:','data:','javascript:')): continue
        if m.startswith('//'): m='https:'+m
        if m.startswith('http'):
            if host and host in m: internal.add(urllib.parse.urlparse(m).path or '/')
            else: external.setdefault(m,f)
        else:
            internal.add(urllib.parse.urljoin('/'+os.path.relpath(f,root),m).split('?')[0])
def get(u,method='HEAD'):
    try:
        r=urllib.request.Request(u,method=method,headers={'User-Agent':'Mozilla/5.0'})
        return urllib.request.urlopen(r,timeout=20).status
    except urllib.error.HTTPError as e: return e.code
    except Exception as e: return str(e)[:40]
with cf.ThreadPoolExecutor(16) as ex:
    ir=dict(zip(internal,ex.map(lambda p:get(base+p,'GET'),internal)))
    er=dict(zip(external,ex.map(get,external)))
bad=[(p,s) for p,s in ir.items() if s!=200]
print(len(ir),'internal;',len(bad),'not 200',bad[:20])
print(len(er),'external')
for u,s in er.items():
    if s!=200: print(' ',s,u)
json.dump({'internal':ir,'external':er},open('links.json','w'),indent=1)
