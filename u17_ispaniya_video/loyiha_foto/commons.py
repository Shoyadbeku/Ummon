import re, sys, json, time, html, urllib.parse, subprocess
UA="Mozilla/5.0 (X11; Linux x86_64) research-bot"
def get(u):
    for i in range(4):
        r=subprocess.run(["curl","-s","-L","-A",UA,"-m","30",u],capture_output=True,text=True)
        if r.stdout and "too many requests" not in r.stdout.lower()[:3000]: return r.stdout
        time.sleep(3+i*3)
    return ""
def cat_files(cat):
    u=cat if cat.startswith("http") else "https://commons.wikimedia.org/wiki/Category:"+cat
    h=get(u)
    files=sorted(set(re.findall(r'href="/wiki/(File:[^"#?]+)"',h)))
    subs=sorted(set(re.findall(r'href="/wiki/(Category:[^"#?]+)"',h)))
    return files,subs
def info(f):
    h=html.unescape(get("https://commons.wikimedia.org/wiki/"+f))
    m=re.search(r'class="fullMedia".*?href="([^"]+)"',h,re.S) or re.search(r'href="(https://upload\.wikimedia\.org/wikipedia/commons/[0-9a-f]/[0-9a-f]{2}/[^"]+)"',h)
    url=html.unescape(m.group(1)).split("?")[0] if m else None
    if url and url.startswith("//"): url="https:"+url
    dim=re.search(r'fileInfo">\(([\d,]+) × ([\d,]+)',h) or re.search(r'([\d,]+)\s*×\s*([\d,]+)\s*pixels',h)
    lic=sorted(set(re.findall(r'class="licensetpl_short"[^>]*>([^<]+)<',h)))
    aut=re.search(r'id="fileinfotpl_aut"[^>]*>.*?</td>\s*<td[^>]*>(.*?)</td>',h,re.S)
    desc=re.search(r'class="description[^"]*"[^>]*>(.*?)</div>',h,re.S)
    nofop="NoFoP" in h or "freedom of panorama" in h.lower()
    clean=lambda s: re.sub(r"\s+"," ",re.sub("<[^>]+>","",html.unescape(s))).strip()[:160] if s else ""
    return dict(file=f,url=url,w=int(dim.group(1).replace(",","")) if dim else 0,h=int(dim.group(2).replace(",","")) if dim else 0,
                lic=lic,author=clean(aut.group(1)) if aut else "",desc=clean(desc.group(1)) if desc else "",nofop=nofop)
if __name__=="__main__":
    out=[]
    seen=set()
    for c in sys.argv[1:]:
        fs,subs=cat_files(c)
        print("CAT",c,len(fs),"files; subs:",[s for s in subs if "national" in s.lower() or "under" in s.lower() or "supporter" in s.lower() or "fifa" in s.lower()][:12],file=sys.stderr)
        for f in fs:
            if f in seen or re.search(r'\.(svg|png|gif|pdf|webm|ogv)$',f,re.I): continue
            seen.add(f); i=info(f); i["cat"]=c; out.append(i); time.sleep(0.4)
    json.dump(out,sys.stdout,ensure_ascii=False,indent=1)
