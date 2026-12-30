"""Montaj rejasi — yagona manba. Remotion (shots.json), cut_clips.py va score.py shundan foydalanadi.
(boshlanish s, id, manba, manba vaqti, fx, fy, zoom, o'tish, kamera, rang). V_* = original sahna."""
import json,os
END=87.07
N=('',0,0,0,0)
V=lambda t,i,tr:(t,i,*N,tr,'','')
S=[
(0.00,'h1','fzPS-suftDM',194.5,.52,.5,1.0,'none','punch','warm'),
(1.20,'r1','LrSpVNwKNlo',27.45,.45,.5,1.0,'whipL','in','warm'),
(2.10,'r2','uf8HO5iD60w',268.35,.42,.45,1.12,'whipR','in','lift'),
V(3.21,'V_loom','flash'),V(4.86,'V_asia','zoom'),V(6.55,'V_crown','cloth'),
(8.97,'k1','fzPS-suftDM',33.6,.52,.5,1.0,'flash','in','warm'),
V(9.85,'V_birth','zoom'),V(12.95,'V_map','whipL'),
(14.08,'m1','IXMeCyezwEY',23.0,.55,.5,1.0,'zoom','out','warm'),
(15.93,'c1','LrSpVNwKNlo',30.0,.35,.5,1.0,'cloth','in','warm'),
(17.20,'c2','LrSpVNwKNlo',55.0,.45,.5,1.0,'whipL','pan','warm'),
(18.05,'c3','uf8HO5iD60w',279.9,.62,.5,1.0,'whipR','in','fresh'),
V(18.89,'V_id','cloth'),V(21.90,'V_notes','zoom'),
(23.66,'a1','nGTTRBZtCVU',331.4,.55,.45,1.1,'flash','in','warm'),
V(25.90,'V_album','zoom'),
(28.40,'al1','29CbMjglzMA',51.5,.68,.5,1.0,'flash','pan','sepia'),
V(30.00,'V_route','zoom'),
(31.24,'v1','YFcPmuSKANI',204.4,.70,.5,1.0,'star','in','dark'),
(32.30,'v2','YFcPmuSKANI',213.1,.62,.5,1.0,'zoom','in','stage'),
V(33.71,'V_podium','flash'),
(35.57,'v3','YFcPmuSKANI',154.2,.55,.5,1.0,'whipL','in','warm'),
V(36.39,'V_shock','none'),V(38.64,'V_lang','glitch'),V(40.50,'V_tv','zoom'),
(43.20,'e1','BofEzGBM0FU',260.9,.5,.4,1.0,'flash','in','lift'),
V(44.26,'V_europe','zoom'),V(45.46,'V_chart','whipL'),V(47.57,'V_time','whipL'),
(49.15,'q1','CftvzHXzIq8',191.2,.35,.6,1.0,'leak','in','stage'),
V(50.40,'V_queen','cloth'),V(52.88,'V_price','none'),
(55.41,'i1','fzPS-suftDM',418.3,.5,.5,1.0,'leak','in','cold'),
V(56.90,'V_candle','zoom'),V(58.10,'V_empty','zoom'),
(60.87,'t1','nGTTRBZtCVU',87.6,.70,.5,1.05,'flash','in','warm'),
V(61.84,'V_toy','whipL'),V(63.66,'V_money','zoom'),
(67.16,'i2','fzPS-suftDM',585.8,.72,.5,1.0,'whipR','in','warm'),
(68.46,'i3','fzPS-suftDM',493.4,.62,.5,1.0,'leak','in','cine'),
V(70.51,'V_clock','zoom'),V(72.00,'V_book','zoom'),
(74.97,'n1','9-oiGJ5G2Ic',185.4,.5,.4,1.05,'flash','in','stage'),
V(76.23,'V_mirror','zoom'),
(78.90,'z1','if4JvMjGXgI',235.5,.5,.5,1.0,'leak','out','cine'),
(80.19,'z2','if4JvMjGXgI',208.4,.5,.5,1.0,'leak','in','cine'),
(82.30,'s1','IZwrbsEemyc',143.0,.5,.4,1.0,'cloth','in','cine'),
V(83.07,'V_songs','zoom'),
(86.05,'s2','IZwrbsEemyc',47.3,.62,.5,1.0,'star','in','cine'),
]
# sahna ichidagi qo'shimcha lavhalar: id,manba,t,dur,fx,fy,zoom,rang
X=[('x_piano','iSjF3GTBKEA',399.0,2.4,.5,.5,1.0,'dark'),
('x_wish','b-EDwHKOohc',37.6,3.4,.5,.5,1.0,'fresh'),('x_wish2','b-EDwHKOohc',22.0,3.4,.62,.5,1.0,'fresh'),
('x_toy','nGTTRBZtCVU',160.0,2.5,.5,.5,1.0,'warm'),
('x_hamroz','CftvzHXzIq8',185.0,3.4,.45,.5,1.0,'stage'),('x_sevgi','IZwrbsEemyc',139.95,3.4,.5,.5,1.0,'cine'),('x_layli','if4JvMjGXgI',181.6,3.4,.5,.5,1.0,'fresh')]
if __name__=='__main__':
    o=[]
    for i,s in enumerate(S):
        e=S[i+1][0] if i+1<len(S) else END
        o.append(dict(id=s[1],src=s[2],at=s[3],tr=s[7],mv=s[8],s=round(s[0]*30),e=round(e*30)))
    json.dump(o,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../src/data/shots.json'),'w'),indent=0)
    print(len(o),'kadr',o[-1]['e'],'frame')
