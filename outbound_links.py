"""Check every outbound link found by crawl.py.

Usage: python3 outbound_links.py [pages.json]
Tries HEAD first, falls back to GET for servers that reject HEAD.
"""
import sys
import json,requests,collections,concurrent.futures as cf
P=[p for p in json.load(open(sys.argv[1] if len(sys.argv)>1 else 'pages.json')) if p.get('status')==200]
src=collections.defaultdict(list)
for p in P:
    for l in p['outbound']: src[l].append(p['url'])
UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Safari/537.36'}
def chk(u):
    try:
        r=requests.head(u,headers=UA,timeout=20,allow_redirects=True)
        if r.status_code in (403,405,400,404,429) or r.status_code>=500:
            r=requests.get(u,headers=UA,timeout=25,allow_redirects=True,stream=True)
        return u,r.status_code
    except Exception as e: return u,'ERR '+type(e).__name__
with cf.ThreadPoolExecutor(10) as ex: res=dict(ex.map(chk,list(src)))
json.dump({'status':res,'src':src},open('outbound.json','w'))
bad={u:s for u,s in res.items() if not(isinstance(s,int) and s<400)}
for u,s in bad.items(): print(s,u,len(src[u]),src[u][0])
print(len(res),len(bad))
