import json,re,sys,urllib.request,urllib.parse,time
def search(q,recent=True):
    sp="&sp=EgIIBBAB" if recent else "&sp=EgIQAQ%3D%3D"   # this month + videos / videos only
    url="https://www.youtube.com/results?search_query="+urllib.parse.quote(q)+sp
    h=urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0","Accept-Language":"en"}),timeout=30).read().decode()
    m=re.search(r"var ytInitialData = (\{.*?\});</script>",h)
    d=json.loads(m.group(1)); out=[]
    def walk(o):
        if isinstance(o,dict):
            if "videoRenderer" in o:
                v=o["videoRenderer"]
                t=lambda k:"".join(r.get("text","") for r in v.get(k,{}).get("runs",[])) or v.get(k,{}).get("simpleText","")
                out.append(dict(id=v["videoId"],title=t("title"),ch=t("ownerText"),len=v.get("lengthText",{}).get("simpleText",""),age=v.get("publishedTimeText",{}).get("simpleText","")))
            else:
                for x in o.values(): walk(x)
        elif isinstance(o,list):
            for x in o: walk(x)
    walk(d); return out
if __name__=="__main__":
    res={}
    for line in open(sys.argv[1]):
        line=line.strip()
        if not line: continue
        rec=not line.startswith("*"); q=line.lstrip("*")
        r=search(q,rec)[:7]; res[q]=r
        print("==",q)
        for v in r: print(f"  {v['id']} {v['len']:>6} {v['age']:<14} {v['ch'][:22]:<22} {v['title'][:80]}")
        time.sleep(1)
    json.dump(res,open("yt_"+sys.argv[1]+".json","w"),ensure_ascii=False)
