import sys, json, re, urllib.request, urllib.parse
def search(q, n=20):
    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(q) + "&hl=en"
    html = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0","Accept-Language":"en"}), timeout=30).read().decode()
    data = json.loads(re.search(r"var ytInitialData = (\{.*?\});</script>", html).group(1))
    out=[]
    def walk(o):
        if isinstance(o, dict):
            if "videoRenderer" in o:
                v=o["videoRenderer"]
                out.append({"id":v["videoId"],"title":"".join(r["text"] for r in v["title"]["runs"]),
                  "channel":"".join(r["text"] for r in v.get("ownerText",{}).get("runs",[])),
                  "len":v.get("lengthText",{}).get("simpleText",""),"age":v.get("publishedTimeText",{}).get("simpleText",""),
                  "views":v.get("viewCountText",{}).get("simpleText","")})
            for x in o.values(): walk(x)
        elif isinstance(o, list):
            for x in o: walk(x)
    walk(data); return out[:n]
for q in sys.argv[1:]:
    print("##", q)
    for v in search(q): print(f'{v["id"]} | {v["channel"]} | {v["len"]} | {v["age"]} | {v["title"]}')
