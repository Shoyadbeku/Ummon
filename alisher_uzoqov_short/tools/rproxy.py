# Local proxy: http://127.0.0.1:8765/<ID>/<label> -> snapyt force URL, streamed in explicit byte ranges.
import http.server, socketserver, json, urllib.request, urllib.parse, re, os, ssl
BASE=os.path.join(os.path.dirname(__file__),'..','media','formats')
CHUNK=4*1024*1024
ctx=ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
opener=urllib.request.build_opener(urllib.request.ProxyHandler(),urllib.request.HTTPSHandler(context=ctx))
class NoRedir(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**k): return None
opener.add_handler(NoRedir())
def pick(id,label):
    j=json.load(open(os.path.join(BASE,id+'.json')))
    for o in j['opts']:
        if o.get('label')==label and o.get('force'): return o['force'],int(o['bytes'])
    raise KeyError(label)
import threading, subprocess
LOCK=threading.Lock()
def refresh(id,label,old):
    with LOCK:
        cur,_=pick(id,label)
        if cur!=old: return pick(id,label)
        os.remove(os.path.join(BASE,id+'.json'))
        subprocess.run(['node',os.path.join(os.path.dirname(os.path.abspath(__file__)),'snap_formats.js'),id],cwd=os.path.dirname(os.path.abspath(__file__)),timeout=300)
        return pick(id,label)
class H(http.server.BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(self,*a): pass
    def do_HEAD(self): self.go(head=True)
    def do_GET(self): self.go()
    def go(self,head=False):
        _,id,label=self.path.split('/',2); label=urllib.parse.unquote(label)
        url,clen=pick(id,label)
        start,end=0,clen-1
        m=re.match(r'bytes=(\d+)-(\d*)',self.headers.get('Range',''))
        if m:
            start=int(m.group(1)); end=int(m.group(2)) if m.group(2) else clen-1
            self.send_response(206); self.send_header('Content-Range',f'bytes {start}-{end}/{clen}')
        else: self.send_response(200)
        self.send_header('Content-Type','video/mp4'); self.send_header('Accept-Ranges','bytes')
        self.send_header('Content-Length',str(end-start+1)); self.end_headers()
        if head: return
        pos=start
        try:
            while pos<=end:
                e=min(pos+CHUNK-1,end)
                for t in range(6):
                    try:
                        r=opener.open(urllib.request.Request(url,headers={'Range':f'bytes={pos}-{e}','User-Agent':'Mozilla/5.0'}),timeout=90)
                        if r.status!=206: raise IOError('status %s'%r.status)
                        data=r.read(); break
                    except Exception as ex:
                        if t==5: raise
                        url,clen=refresh(id,label,url)
                self.wfile.write(data); pos+=len(data)
        except (BrokenPipeError,ConnectionResetError): pass
class S(socketserver.ThreadingMixIn,http.server.HTTPServer): daemon_threads=True
S(('127.0.0.1',8765),H).serve_forever()
