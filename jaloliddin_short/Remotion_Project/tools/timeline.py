"""Montaj rejasi — yagona manba. Remotion (shots.json) va cut_clips.py shundan foydalanadi.
(boshlanish s, id, manba, manba vaqti, fx, fy, zoom, o'tish, kamera, rang)"""
import json,os
END=93.73
Y19,DAD22,DAD23,BOL24,K26='fIR4YF0_B6M','fKKgTpLZHSg','lHM_tNhhN6o','B58M0Z-yMho','ECRWAw4fWQc'
JOR,NAVO,KUN,ARX,DA22,DA25='DxpNWbO90jc','wG1bjpYyu9E','gDRZxP8UsN4','c0qKTD9AUJU','1xz6a0naiMk','KYzLarnDttA'
S=[
# HOOK: maktab
(0.00,'V_board','',0,0,0,0,'none','',''),
(1.36,'a2','mRYlSrIbw0s',2.6,.5,.55,1.0,'whipL','in','cold'),
(2.60,'a3','ddFKJob3J74',9.3,.52,.5,1.0,'flash','in','cine'),
(4.42,'V_diary','',0,0,0,0,'whipR','',''),
# BUGUN
(6.34,'b1',DAD23,216.8,.5,.5,1.0,'flash','out','stage'),
(7.52,'b2',DAD22,31.55,.5,.5,1.0,'zoom','in','stage'),
(8.22,'V_count','',0,0,0,0,'zoom','',''),
# XUSH KELIBSIZ
(10.45,'c1',NAVO,2322.5,.47,.5,1.0,'flash','in','stage'),
(11.50,'V_tv','',0,0,0,0,'zoom','',''),
(13.10,'c2',NAVO,2300.3,.47,.5,1.0,'whipL','in','stage'),
(15.60,'V_journal','',0,0,0,0,'whipR','',''),
(18.45,'V_planes','',0,0,0,0,'whipL','',''),
(19.90,'V_receipt','',0,0,0,0,'flash','',''),
(22.25,'d1',NAVO,2737.7,.53,.5,1.0,'zoom','in','stage'),
# YO'L
(24.30,'e1',DA22,186.6,.72,.5,1.0,'whipL','in','lift'),
(25.72,'V_road','',0,0,0,0,'zoom','',''),
(27.25,'V_split','',0,0,0,0,'flash','',''),
(30.50,'f1','JxSCa6Mvpn4',2.0,.4,.5,1.0,'whipL','in','cine'),
(30.95,'f2','kbDM5oTUNPY',33.0,.75,.5,1.0,'none','in','cold'),
(31.35,'f3','LFrT_J52Muk',1.0,.3,.5,1.0,'none','in','cine'),
(31.75,'f4',DAD23,19.4,.45,.5,1.0,'flash','in','stage'),
(33.60,'V_neck','',0,0,0,0,'whipR','',''),
# TAN OLMADI
(35.72,'V_backs','',0,0,0,0,'none','',''),
(38.50,'V_diploma','',0,0,0,0,'whipL','',''),
(40.85,'V_talk','',0,0,0,0,'zoom','',''),
(43.15,'V_notes','',0,0,0,0,'whipR','',''),
(44.90,'V_haha','',0,0,0,0,'glitch','',''),
(46.72,'V_weight','',0,0,0,0,'none','',''),
# JAVOB
(48.70,'h1','ytZmp0ARQ_Y',2.3,.5,.5,1.0,'leak','in','warm'),
(51.10,'h2','y2QYG7R6_r0',17.0,.74,.55,1.0,'leak','in','warm'),
(53.22,'V_poem','',0,0,0,0,'whipL','',''),
(56.90,'h3','mWnaYWr0R_0',9.0,.62,.6,1.0,'leak','in','warm'),
(58.45,'i1',KUN,92.1,.42,.5,1.0,'flash','in','cine'),
(60.38,'V_deep','',0,0,0,0,'zoom','',''),
# MASHHUR
(62.70,'V_songs','',0,0,0,0,'flash','',''),
(67.10,'j1',BOL24,174.3,.45,.5,1.0,'zoom','in','stage'),
(68.25,'V_marquee','',0,0,0,0,'flash','',''),
(69.30,'V_years','',0,0,0,0,'whipL','',''),
(71.60,'k1','pN55L-5C9-E',94.05,.5,.5,1.0,'leak','pan','fresh'),
(73.15,'k2',DA22,4046.5,.63,.5,1.0,'zoom','in','stage'),
# CHO'QQI
(75.10,'V_peak','',0,0,0,0,'flash','',''),
(77.02,'l1',BOL24,193.2,.85,.5,1.0,'leak','out','cold'),
(78.50,'l2',KUN,43.0,.45,.5,1.0,'flash','in','cine'),
(79.95,'V_string','',0,0,0,0,'zoom','',''),
(82.90,'V_fire','',0,0,0,0,'flash','',''),
(84.70,'V_studio','',0,0,0,0,'whipL','',''),
(86.70,'n2','vcLgHhBIA',52.5,.49,.4,1.0,'zoom','in',''),
# SAVOL
(88.85,'V_vote','',0,0,0,0,'flash','',''),
(92.05,'z1',DA25,540.8,.48,.5,1.0,'whipR','in','warm'),
]
# Grafika ichidagi lavhalar: id,manba,t,dur,fx,fy,zoom,rang,(w,h)
V=(1080,1920)
X=[('sing',Y19,149.95,.45,.6,.5,1.0,'',V),('sad',Y19,58.25,1.0,.35,.5,1.0,'',V),('duel',JOR,211.7,3.0,.5,.5,1.0,'',(1480,800)),('lift',Y19,223.25,1.1,.6,.5,1.0,'',V),
('cnt',DAD23,59.3,2.6,.5,.5,1.0,'stage',V),('tv',NAVO,2126.1,1.8,.5,.5,1.0,'stage',(1280,720)),
('pln','ddFKJob3J74',6.6,2.0,.52,.5,1.0,'cine',V),
('arx',ARX,60.0,3.9,.5,.3,1.0,'warm',(720,960)),('mex','kbDM5oTUNPY',45.5,3.9,.45,.5,1.0,'cine',(1080,960)),
('haha',Y19,105.8,1.0,.62,.5,1.0,'',V),
('s1',JOR,23.15,1.4,.5,.5,1.0,'',(900,900)),('s2',DAD22,136.25,1.8,.38,.5,1.0,'stage',(900,900)),('s3',Y19,144.85,.75,.57,.5,1.0,'',(900,900)),
('y22',DAD22,201.2,2.8,.5,.6,1.3,'stage',(1080,500)),('y23',DAD23,208.1,2.8,.5,.5,1.1,'stage',(1080,500)),('y24',BOL24,155.3,2.8,.42,.7,1.4,'lift',(1080,500)),('y25',DA25,37.0,2.8,.5,.5,1.6,'lift',(1080,500)),('y26',K26,55.0,2.8,.5,.27,1.0,'lift',(1080,500)),
('mar',DA25,1306.0,1.1,.37,.42,1.0,'lift',(1080,1160)),('fire',ARX,100.0,2.3,.5,.5,1.0,'warm',(810,1140)),
('t1','mjowJDvNLM',45.9,2.5,.5,.5,1.0,'warm',(960,520)),('t2','mjowJDvNLM',48.95,2.5,.5,.5,1.0,'',(960,520)),('t3','jj9FpBBHs9c',19.6,2.5,.5,.5,1.0,'',(960,520)),
]
if __name__=='__main__':
    o=[]
    for i,s in enumerate(S):
        e=S[i+1][0] if i+1<len(S) else END
        o.append(dict(id=s[1],src=s[2],at=s[3],fx=s[4],fy=s[5],z=s[6],tr=s[7],mv=s[8],g=s[9],s=round(s[0]*30),e=round(e*30)))
    json.dump(o,open(os.path.join(os.path.dirname(__file__),'../src/data/shots.json'),'w'),indent=0)
    print(len(o),'kadr',o[-1]['e'],'frame')
