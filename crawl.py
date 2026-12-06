"""Crawl a list of URLs and record SEO and accessibility basics per page.

Usage: python3 crawl.py urls.txt [pages.json]
One URL per line in urls.txt. Read-only GET requests, 12 workers.
"""
import requests,json,re,sys,concurrent.futures as cf
from bs4 import BeautifulSoup
from urllib.parse import urljoin,urlparse
UA={'User-Agent':'Mozilla/5.0 (compatible; site-audit-toolkit; read-only)'}
URLS_FILE=sys.argv[1] if len(sys.argv)>1 else 'urls.txt'
OUT=sys.argv[2] if len(sys.argv)>2 else 'pages.json'
urls=[u.strip() for u in open(URLS_FILE) if u.strip() and not u.startswith('#')]
WEAK=re.compile(r'^(img|image|photo|picture|untitled|screenshot|logo|\d+|[\w-]+\.(png|jpe?g|webp|gif|svg)|.{0,4})$',re.I)
def one(u):
    try:
        r=requests.get(u,headers=UA,timeout=40,allow_redirects=True)
    except Exception as e: return {'url':u,'error':str(e)}
    d={'url':u,'status':r.status_code,'final':r.url,'bytes':len(r.content)}
    s=BeautifulSoup(r.text,'lxml')
    t=s.find('title'); d['title']=t.get_text(strip=True) if t else ''
    def meta(n,attr='name'):
        m=s.find('meta',attrs={attr:n}); return m.get('content','') if m else ''
    d['desc']=meta('description'); d['robots']=meta('robots')
    d['og_image']=meta('og:image','property'); d['og_title']=meta('og:title','property')
    c=s.find('link',rel='canonical'); d['canonical']=c.get('href','') if c else ''
    lds=[]
    for sc in s.find_all('script',type='application/ld+json'):
        try:
            j=json.loads(sc.string or '')
        except Exception: lds.append('INVALID'); continue
        def walk(x):
            if isinstance(x,list): [walk(i) for i in x]
            elif isinstance(x,dict):
                if '@graph' in x: walk(x['@graph'])
                if '@type' in x: lds.append(x['@type'] if isinstance(x['@type'],str) else '/'.join(x['@type']))
        walk(j)
        d.setdefault('ld_raw',[]).append(sc.string)
    d['schema']=lds
    for x in s(['script','style','noscript','template']): x.decompose()
    d['h1']=[h.get_text(' ',strip=True) for h in s.find_all('h1')]
    d['h2']=[h.get_text(' ',strip=True) for h in s.find_all('h2')]
    body=s.body or s
    txt=body.get_text(' ',strip=True)
    d['words']=len(re.findall(r"[A-Za-z0-9][\w'’-]*",txt))
    d['text']=txt[:20000]
    imgs=body.find_all('img'); d['imgs']=len(imgs)
    miss=0;weak=0;alts=[]
    for i in imgs:
        a=i.get('alt')
        if a is None or not a.strip(): miss+=1
        elif WEAK.match(a.strip()): weak+=1
        alts.append(a)
    d['img_missing_alt']=miss; d['img_weak_alt']=weak; d['alts']=alts[:60]
    host=urlparse(u).netloc; il=set(); ol=set()
    for a in body.find_all('a',href=True):
        h=urljoin(r.url,a['href']).split('#')[0]
        p=urlparse(h)
        if p.scheme not in('http','https'): continue
        (il if p.netloc==host or p.netloc.endswith('.'+host.removeprefix('www.')) or p.netloc==host.removeprefix('www.') else ol).add(h)
    d['internal']=sorted(il); d['outbound']=sorted(ol)
    d['has_address']=bool(re.search(r'\d+\s+\w+.*(Rd|Road|St|Street|Hwy|Highway|Ave|Lane|Ln|Dr)\b',txt))
    return d
with cf.ThreadPoolExecutor(12) as ex:
    res=list(ex.map(one,urls))
json.dump(res,open(OUT,'w'),indent=1)
print(len(res),'pages;',sum(1 for x in res if x.get('status')!=200),'not 200; wrote',OUT)
