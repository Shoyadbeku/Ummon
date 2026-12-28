"""Montaj rejasi — yagona manba. Remotion (shots.json) va cut_clips.py shundan foydalanadi.
(boshlanish s, id, manba, manba vaqti, fx, fy, zoom, o'tish, kamera, rang)"""
import json,os
END=78.9
S=[
# HOOK
(0.00,'h1','mPBOG0D4lEo',82.6,0.55,0.5,1.0,'none','punch','stage'),
(0.90,'h2','mPBOG0D4lEo',143.05,0.4,0.5,1.0,'whipL','pan','stage'),
(1.80,'h3','mPBOG0D4lEo',71.6,0.4,0.5,1.0,'zoom','in','stage'),
(3.35,'h4','dWs0SeUp1T0',64.4,0.48,0.5,1.0,'flash','in','retro'),
(4.90,'h5','DfwomaViD6k',203.3,0.5,0.5,1.0,'whipR','in','dark'),
(5.85,'G_mahalla','',0,0,0,0,'zoom','',''),
# KIM U
(8.05,'k1','W5CZw-345Pg',119.8,0.63,0.5,1.0,'flash','in','cine'),
(9.55,'k2','fvyP1o2sKDo',121.0,0.5,0.5,1.0,'whipL','in','stage'),
(11.00,'k3','7Kamt60JObQ',146.4,0.5,0.08,1.35,'whipR','out','stage'),
(12.20,'k4','dWs0SeUp1T0',205.0,0.42,0.1,1.4,'leak','in','retro'),
# 1987
(14.10,'d1','0Hi8IWVNk28',27.6,0.6,0.25,1.25,'zoom','pan','vhs'),
(16.95,'d2','CwkAau-PVBA',2.2,.42,.5,1.0,'leak','in','warm'),
(17.75,'n1','dWs0SeUp1T0',73.4,0.55,0.5,1.0,'zoom','in','retro'),
# 8 YOSH
(21.00,'e1','dWs0SeUp1T0',151.6,.58,.5,1.0,'flash','in','retro'),
(23.20,'e2','dWs0SeUp1T0',215.6,0.5,0.5,1.0,'whipL','in','dark'),
(25.70,'e3','dWs0SeUp1T0',166.6,.55,.5,1.0,'zoom','in','retro'),
(27.10,'G_kaset','dWs0SeUp1T0',113.4,0.45,0.5,1.0,'whipR','','retro'),
# OSON EMASDI
(30.10,'o1','iCBehBDD8AA',24.0,.5,.5,1.0,'flash','pan','stage'),
(31.20,'o2','W5CZw-345Pg',163.4,0.46,0.5,1.0,'whipL','in','dark'),
(33.05,'G_tv','odMdoUcacJM',177.7,0.62,0.5,1.0,'zoom','','stage'),
(35.45,'t2','dWs0SeUp1T0',69.6,0.48,0.5,1.0,'glitch','in','retro'),
(37.10,'t3','DfwomaViD6k',205.3,0.46,0.5,1.0,'whipL','in','dark'),
(38.55,'t4','jeSIorP9yug',64.95,0.33,0.5,1.0,'leak','in','cine'),
# BRITANIYA
(39.75,'b1','dWs0SeUp1T0',192.9,0.6,0.5,1.0,'flash','in','retro'),
(41.05,'G_map','',0,0,0,0,'zoom','',''),
(43.75,'b2','vHhNULeTvVg',5.4,.52,.5,1.0,'flash','in','fresh'),
(44.75,'b3','vHhNULeTvVg',47.4,0.42,0.5,1.0,'whipL','in','fresh'),
(45.70,'b4','y5_xWIjJWUU',58.4,.50,.5,1.0,'whipR','pan','fresh'),
(46.75,'b5','OL4NMxevabU',57.2,.50,.5,1.0,'zoom','out','fresh'),
(47.72,'b6','OL4NMxevabU',6.9,0.36,0.5,1.0,'whipL','in','fresh'),
(49.10,'b7','uDdWh9WSB9c',120.0,0.5,0.5,1.0,'leak','in','cine'),
# QATTIQQO'L
(50.35,'q1','W5CZw-345Pg',90.6,0.58,0.5,1.0,'flash','in','cine'),
(51.70,'q2','iCBehBDD8AA',130.6,.5,.4,1.0,'zoom','in','cold'),
(53.85,'q3','jeSIorP9yug',222.5,0.6,0.5,1.0,'whipL','in','cine'),
(54.90,'q4','DfwomaViD6k',199.9,0.36,0.5,1.0,'glitch','in','cold'),
(56.00,'q5','7Kamt60JObQ',168.4,0.42,0.5,1.0,'leak','in','lift'),
# HUQUQSHUNOS
(57.60,'l1','W5CZw-345Pg',93.0,0.55,0.5,1.0,'flash','in','cine'),
(59.15,'l2','xBEdYcnHikc',0.0,.62,.55,1.15,'zoom','in','cine'),
(60.25,'G_split','',0,0,0,0,'flash','',''),
(62.55,'l3','60mzJgNhCvU',91.3,0.55,0.5,1.0,'whipL','in','stage'),
# BUGUN
(64.20,'f1','V9rIWpT8ZVA',297.5,0.5,0.4,1.0,'flash','in','warm'),
(67.10,'G_phone','HzWsAp7mvgg',40.0,0.5,0.35,1.0,'whipR','','warm'),
(69.95,'g1','iCBehBDD8AA',64.0,0.5,0.5,1.0,'whipL','in','stage'),
(71.85,'g2','zI_sjJY5aro',7.0,.42,.5,1.0,'whipR','pan','warm'),
(72.90,'g3','vnxH-bh0640',4.0,.42,.5,1.0,'zoom','in','warm'),
# SAVOL
(73.95,'G_vs','',0,0,0,0,'flash','',''),
(77.50,'z1','iCBehBDD8AA',143.4,.5,.5,1.0,'leak','in','stage'),
]
# Grafika ichida ishlatiladigan qo'shimcha lavhalar: id,manba,t,dur,fx,fy,zoom,rang
X=[('x_kas2','dWs0SeUp1T0',171.2,3.2,.55,.5,1.0,'retro'),
('x_sp_mom','mPBOG0D4lEo',62.3,2.8,0.34,0.5,1.0,'stage'),
('x_sp_nil','odMdoUcacJM',168.2,2.8,0.54,0.5,1.0,'lift'),
('x_vs_mom','iCBehBDD8AA',86.0,4.0,0.5,0.45,1.25,'stage'),
('x_vs_nil','odMdoUcacJM',143.6,4.0,0.46,0.5,1.0,'lift')]
if __name__=='__main__':
    o=[]
    for i,s in enumerate(S):
        e=S[i+1][0] if i+1<len(S) else END
        o.append(dict(id=s[1],src=s[2],at=s[3],fx=s[4],fy=s[5],z=s[6],tr=s[7],mv=s[8],g=s[9],s=round(s[0]*30),e=round(e*30)))
    json.dump(o,open(os.path.join(os.path.dirname(__file__),'../src/data/shots.json'),'w'),indent=0)
    print(len(o),'kadr',o[-1]['e'],'frame')
