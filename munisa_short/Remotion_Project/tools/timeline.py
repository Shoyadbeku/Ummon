"""Montaj rejasi — yagona manba. Remotion (shots.json), cut_clips.py va score.py shundan foydalanadi.
(boshlanish s, id, manba, manba vaqti, fx, fy, zoom, o'tish, kamera, rang). V_* = original sahna."""
import json,os
END=102.4
N=('',0,0,0,0)
V=lambda t,i,tr:(t,i,*N,tr,'','')
Y='UUYJRCBMB7E';W='eG9FwQXCLS0'
S=[
V(0.00,'V_hook','none'),
(1.30,'j1','5lzGAix7szY',330.75,.36,.5,1.0,'whipL','pan','warm'),
V(2.02,'V_jig','flash'),V(3.34,'V_age','zoom'),V(5.10,'V_mil','whipL'),
(7.30,'m1',Y,1040.6,.50,.5,1.0,'flash','in','warm'),
(8.50,'k1','aR07an7Pl1c',92.95,.50,.5,1.0,'flash','in','cine'),
V(9.84,'V_birth','zoom'),
(13.00,'t1','pjmolZkBcVk',2.0,.35,.5,1.08,'zoom','out','cine'),
(14.40,'s1','xoNQccKXG4o',119.0,.47,.5,1.0,'dial','in','warm'),
(16.12,'s2','JIQBTRjSY3E',109.0,.58,.5,1.0,'dial','in','lift'),
(17.15,'s3','4whXArgQAU8',116.55,.50,.5,1.0,'dial','in','cine'),
(18.15,'s4','ulxmo6lmVxU',49.65,.5,.5,1.0,'dial','in','warm'),
(19.40,'s5','b0uRYNFdLaQ',121.7,.50,.5,1.0,'dial','in','cine'),
V(20.30,'V_radio','zoom'),V(21.90,'V_lang','whipL'),V(23.60,'V_law','flash'),
(25.06,'l1','JIQBTRjSY3E',62.8,.50,.5,1.0,'whipR','in','lift'),
(26.60,'l2','JIQBTRjSY3E',506.4,.42,.5,1.0,'zoom','in','lift'),
V(28.00,'V_fly','none'),
(30.00,'u1','G5V4wBjR880',347.0,.45,.5,1.08,'zoom','in','warm'),
V(31.00,'V_dip','flash'),
(33.00,'ho1','cdKx1Zv3YKs',3.0,.52,.5,1.0,'whipL','in','warm'),
(34.20,'tu1','cdKx1Zv3YKs',21.4,.50,.5,1.0,'zoom','out','fresh'),
(35.90,'t2','pjmolZkBcVk',34.0,.62,.5,1.08,'flash','in','cine'),
V(37.30,'V_hotel','zoom'),V(39.80,'V_rew','glitch'),
(42.20,'w1','g_ITNKED5KE',131.7,.34,.5,1.0,'flash','in','lift'),
V(43.00,'V_600','whipL'),V(44.70,'V_150','none'),V(48.00,'V_team','zoom'),
(50.55,'y1','4whXArgQAU8',124.95,.42,.5,1.0,'zoom','in','cine'),
V(51.95,'V_split','whipR'),V(54.30,'V_ask','zoom'),
(56.30,'i2',Y,5056.0,.56,.40,1.2,'flash','in','warm'),
V(59.25,'V_art','zoom'),
(62.40,'g1','aR07an7Pl1c',105.0,.42,.5,1.0,'leak','in','cine'),
V(64.00,'V_yes','flash'),
(66.20,'wd1','kFnZtKb5Bso',88.0,.5,.0,1.13,'leak','in','stage'),
(67.85,'wd2',W,691.6,.52,.5,1.0,'leak','in','lift'),
(69.60,'wd3',W,759.8,.68,.5,1.0,'leak','in','stage'),
(71.35,'wd4',W,731.0,.60,.5,1.0,'whipL','in','stage'),
V(72.70,'V_bill','zoom'),
(74.30,'b1',W,677.2,.48,.5,1.0,'flash','in','lift'),
(76.20,'b2',W,740.35,.66,.5,1.0,'leak','in','stage'),
V(77.80,'V_wallet','zoom'),V(79.15,'V_cal','whipL'),
(82.75,'mb1','Tg28luiQ_7Q',236.6,.52,.5,1.0,'leak','in','warm'),
V(84.65,'V_boy','zoom'),
(86.10,'i3',Y,4944.0,.56,.5,1.0,'whipR','in','warm'),
V(88.05,'V_vs','flash'),V(92.45,'V_looks','glitch'),V(94.05,'V_queen','flash'),
(96.20,'f1','aR07an7Pl1c',158.0,.52,.5,1.0,'leak','in','cine'),
V(98.30,'V_rich','zoom'),
(101.00,'c1','4whXArgQAU8',121.5,.50,.5,1.0,'flash','in','cine'),
]
# sahna ichidagi qo'shimcha lavhalar: id,manba,t,dur,fx,fy,zoom,rang
X=[('x_int',Y,4830.0,3.2,0.67,.45,1.0,'warm'),('x_her',Y,4830.0,3.2,.22,.45,1.0,'warm'),
('x_closet',Y,1052.3,2.6,.5,.5,1.0,'warm'),
('x_l1','4whXArgQAU8',57.0,2,.35,.5,1.0,'cine'),('x_l2','aR07an7Pl1c',47.8,1.7,.5,.5,1.0,'cine'),
('x_l3','aR07an7Pl1c',124.0,1.7,.6,.5,1.0,'cine'),('x_l4','4whXArgQAU8',34.2,2,.45,.5,1.0,'cine')]
if __name__=='__main__':
    o=[]
    for i,s in enumerate(S):
        e=S[i+1][0] if i+1<len(S) else END
        o.append(dict(id=s[1],src=s[2],at=s[3],tr=s[7],mv=s[8],s=round(s[0]*30),e=round(e*30)))
    json.dump(o,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../src/data/shots.json'),'w'),indent=0)
    print(len(o),'kadr',o[-1]['e'],'frame',[a['id'] for a in o if a['e']<=a['s']])
