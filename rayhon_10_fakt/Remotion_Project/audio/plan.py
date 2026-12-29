"""Music moods + sound-effect cues, derived from the edit (tl.json)."""
import json,sys,re
tl=json.load(open(sys.argv[1])); S=tl['sent']
def w(i,x=None,o=0):
    if x is None: return S[i]['t']+o
    return next(b for a,b in S[i]['w'] if x in a)+o
sec=[(0,7,'dark',.75),(7,14,'warm',.5),(14,19,'hope',.5),(19,23,'warm',.45),(23,28,'hope',.7),(28,33,'tension',.45),(33,38,'hope',.65),(38,41,'warm',.35),(41,43,'dark',.3),(43,45,'warm',.45),(45,50,'hope',.75),(50,53,'warm',.55),(53,55,'tension',.65),(55,60,'hope',.55),(60,67,'hope',.75)]
music=[dict(start=w(a),end=w(b) if b<67 else 446.36,mood=m,intensity=i) for a,b,m,i in sec]; music[0]['start']=0
src=open(sys.argv[2]).read(); tr={}
for m in re.finditer(r"'([^']+)': \{([^{}]*)\}",src):
    q=re.search(r"tr: '(\w+)'",m[2]); tr[m[1]]=q[1] if q else 'cut'
fx=[]; add=lambda t,k,g: fx.append(dict(t=round(max(0,t),3),type=k,gain=g))
for s in tl['shots']:
    k=tr.get(s['spec'],'cut')
    if k in('whip','slide'): add(s['t']-.38,'whoosh',.42)
    if k=='zoom': add(s['t']-.4,'whoosh',.26)
    if k=='flash': add(s['t'],'impact',.2)
for i in (7,14,19,23,28,33,38,45,50): add(w(i),'riser',.2); add(w(i),'impact',.55)
o=w(55,'o‘ninchi')-.45; add(o,'riser',.2); add(o,'impact',.55)
for t,k,g in [(0,'boom',.6),(w(0,'darhol'),'riser',.35),(w(0,'darhol'),'impact',.8),(w(1,'25'),'boom',.4),(w(5,'10'),'whoosh',.5),(w(6),'impact',.6),(w(10,'16-sentabr'),'boom',.4),(w(10,'Toshkent'),'shimmer',.3),(w(13,'sulolaning'),'shimmer',.35),(w(15,'emas'),'whoosh',.5),(w(15,'2'),'impact',.0),(w(15,'2',1.2),'boom',.0),(w(17,'aynan',.5),'shimmer',.3),(w(20,'olmagan'),'boom',.35),(w(26,'larzaga'),'boom',.6),(w(26,'portlash'),'riser',.4),(w(26,'portlash'),'impact',.9),(w(27,'ilk'),'shimmer',.3),(w(28,'«Kechir»'),'boom',.4),(w(34,'15'),'boom',.4),(w(37,'34',.4),'impact',.45),(w(37,'14',.5),'impact',.4),(w(41,'2012'),'boom',.5),(w(42,'sahnaga'),'swell',.35),(w(44,'pediatr'),'shimmer',.3),(w(47,'«Yilning'),'impact',.4),(w(49,'27'),'impact',.45),(w(49,'xizmat'),'shimmer',.4),(w(52,'Islom'),'shimmer',.25),(w(53,'darz'),'impact',.75),(w(53,'ajrashishdi'),'boom',.55),(w(54),'whoosh',.4),(w(54,o=1.2),'whoosh',.4),(w(54,o=2.35),'whoosh',.4),(w(58,'besh'),'impact',.4),(w(59,'48'),'boom',.3),(w(60),'swell',.3),(w(65,o=.4),'shimmer',.3),(w(66),'swell',.35)]:
    if g: add(t,k,g)
t2=[b for a,b in S[15]['w'] if a=='2'][0]; add(t2,'impact',.6)
for x in ['Sensiz','Baxtli','Sevgilim','Faqat','Sog‘indim','Doimo','Izlama','Javob','Tomchi','Mayli']: add(w(35,x)-.4,'whoosh',.2)
json.dump(dict(duration=446.352,music=music,sfx=sorted(fx,key=lambda e:e['t'])),open(sys.argv[3],'w'),ensure_ascii=False,indent=0); print(len(fx))
