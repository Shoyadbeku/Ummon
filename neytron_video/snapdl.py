import sys,re,html,subprocess,os,http.cookiejar,urllib.request,urllib.parse,json
vid=sys.argv[-1]; out=f"clips/{vid}"
if os.path.exists(out+".mp4"): sys.exit()
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders=[("User-Agent","Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/130 Safari/537.36"),("Referer","https://www.snapyt.app/")]
A="https://www.snapyt.app/wp-admin/admin-ajax.php"
op.open("https://www.snapyt.app/").read()
n=json.load(op.open(A,b"action=vd_fresh_nonce"))["data"]["nonce"]
r=json.load(op.open(A,urllib.parse.urlencode({"action":"process_video_url","security":n,"video_url":f"https://www.youtube.com/watch?v={vid}"}).encode()))
if not isinstance(r.get("data"),dict): print(vid,"ERR",r); sys.exit(1)
page=op.open(r["data"]["redirect"]).read().decode()
links={}
for m in re.finditer(r'(https://www\.snapyt\.app/wp-admin/admin-ajax\.php\?action=snapyt_force_download[^"]*)',page):
    u=html.unescape(m.group(1)); tg=re.search(r"tg=(\d+)",u).group(1)
    if "mp3=" not in u: links.setdefault(tg,u)
def get(tg,fn):
    with op.open(links[tg],timeout=300) as resp, open(fn,"wb") as f:
        while (b:=resp.read(1<<20)): f.write(b)
    return os.path.getsize(fn)>10000
v=next((t for t in ["137","136","22","18"] if t in links),None)
if v is None: print(vid,"NO LINKS",list(links)); sys.exit(1)
get(v,out+".v.mp4")
if v in("137","136") and "140" in links:
    get("140",out+".a.m4a")
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",out+".v.mp4","-i",out+".a.m4a","-c","copy",out+".mp4"],check=True)
    os.remove(out+".v.mp4"); os.remove(out+".a.m4a")
else: os.rename(out+".v.mp4",out+".mp4")
print(vid,"OK itag",v,os.path.getsize(out+".mp4")//1e6,"MB",flush=True)
