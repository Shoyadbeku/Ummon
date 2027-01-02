"""Ishlatilgan har bir YouTube videoni rasmiy oEmbed orqali tekshiradi -> sources.json. python3 sources.py <dl>"""
import json,os,subprocess as P,sys,urllib.request as U,urllib.parse as Q
H=os.path.dirname(os.path.abspath(__file__));S=json.load(open(H+'/../src/data/shots.json'));R={}
for k in dict.fromkeys([s['src'] for s in S if s['k']=='clip']+[c[1] for s in S for c in s.get('cut') or []]):
    u='https://www.youtube.com/watch?v='+k
    try:j=json.loads(U.urlopen('https://www.youtube.com/oembed?format=json&url='+Q.quote(u),timeout=20).read())
    except Exception as e:print('XATO',k,e);j=dict(title='?',author_name='?')
    f=f'{sys.argv[1]}/{k}.mp4';res='muqova surati'
    if os.path.exists(f):res='x'.join(P.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',f],capture_output=True,text=True).stdout.split('\n')[0].strip(',').split(','))
    R[k]=dict(id=k,title=j['title'],channel=j['author_name'],res=res);print(k,R[k]['res'],'|',j['author_name'],'|',j['title'][:90])
json.dump(R,open(H+'/../src/data/sources.json','w'),ensure_ascii=False,indent=1)
