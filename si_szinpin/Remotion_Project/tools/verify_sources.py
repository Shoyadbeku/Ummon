"""Har bir YouTube manbasining nomi va kanalini rasmiy oEmbed orqali tekshiradi."""
import json,urllib.request,urllib.parse,concurrent.futures as F,os
P=os.path.dirname(os.path.abspath(__file__))+'/../src/data/sources.json';S=json.load(open(P))
def g(k):
    try:return k,json.load(urllib.request.urlopen('https://www.youtube.com/oembed?format=json&url='+urllib.parse.quote(S[k]['url'],safe=''),timeout=20))
    except Exception as e:return k,str(e)
FIX={'U8WZWhNwej8':'Reuters','t_UdqZdFr-w':'Tim Maughan'}
with F.ThreadPoolExecutor(4) as x:
    for k,r in x.map(g,S):
        s=S[k]
        if isinstance(r,str):print('XATO',k,r);continue
        s['title'],s['channel']=r['title'],r['author_name'];s['verified']=True
        if k in FIX:s['short']=FIX[k]
        if k=='t_UdqZdFr-w':s['date']='2015'
        if k=='t_UdqZdFr-w':s['date']=''
        s['label']=f"Manba: {s['short']} / YouTube"+(f" · {s['date']}" if s['date'] else '')
        print(k,'|',s['channel'],'|',s['short'])
json.dump(S,open(P,'w'),ensure_ascii=False,indent=0)
