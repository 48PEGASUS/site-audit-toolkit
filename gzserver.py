"""Tiny local preview server with gzip, for testing a static build.

Usage: python3 gzserver.py path/to/site 8080  ->  http://127.0.0.1:8080/
"""
import http.server,sys,os,gzip,mimetypes,functools
root=sys.argv[1]; port=int(sys.argv[2])
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=root,**k)
    def log_message(s,*a): pass
    def do_GET(s):
        path=s.translate_path(s.path.split('?')[0])
        if os.path.isdir(path): path=os.path.join(path,'index.html')
        if not os.path.exists(path): return s.send_error(404)
        ct=mimetypes.guess_type(path)[0] or 'application/octet-stream'
        if path.endswith('.woff2'): ct='font/woff2'
        data=open(path,'rb').read()
        gz=('gzip' in s.headers.get('Accept-Encoding','')) and ct.startswith(('text/','application/javascript','application/json','image/svg'))
        if gz: data=gzip.compress(data,6)
        s.send_response(200); s.send_header('Content-Type',ct); s.send_header('Content-Length',str(len(data)))
        if gz: s.send_header('Content-Encoding','gzip')
        s.send_header('Cache-Control','public, max-age=300'); s.end_headers(); s.wfile.write(data)
http.server.ThreadingHTTPServer(('127.0.0.1',port),H).serve_forever()
