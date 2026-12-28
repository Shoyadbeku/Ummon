"""Montaj rejasi — yagona manba. Remotion (shots.json) va cut_clips.py shundan foydalanadi.
(boshlanish s, id, manba, manba vaqti, fx, fy, zoom, o'tish, kamera, rang)"""
import json,os
END=78.9
S=[
# HOOK
(0.00,'h1','mPBOG0D4lEo',82.6,0.55,0.5,1.0,'none','punch','stage'),
(0.90,'V_asia','',0,0,0,0,'whipL','',''),
(1.80,'h3','mPBOG0D4lEo',71.6,0.4,0.5,1.0,'zoom','in','stage'),
(3.35,'V_alone','',0,0,0,0,'none','',''),
(4.90,'V_plate','',0,0,0,0,'zoom','',''),
(5.85,'G_mahalla','',0,0,0,0,'zoom','',''),
# KIM U
(8.05,'k1','W5CZw-345Pg',119.8,0.63,0.5,1.0,'flash','in','cine'),
(9.55,'V_medal','',0,0,0,0,'star','',''),
(11.00,'k3','7Kamt60JObQ',146.4,0.5,0.08,1.35,'whipR','out','stage'),
(12.20,'V_tree1','',0,0,0,0,'whipL','',''),
# 1987
(14.10,'d1','0Hi8IWVNk28',27.6,0.6,0.25,1.25,'zoom','pan','vhs'),
(16.95,'d2','CwkAau-PVBA',2.2,.42,.5,1.0,'leak','in','warm'),
(17.75,'n1','dWs0SeUp1T0',73.4,0.55,0.5,1.0,'zoom','in','retro'),
# 8 YOSH
(21.00,'V_cake','',0,0,0,0,'flash','',''),
(23.20,'e2','dWs0SeUp1T0',215.6,0.5,0.5,1.0,'whipL','in','dark'),
(25.70,'e3','dWs0SeUp1T0',166.6,.55,.5,1.0,'zoom','in','retro'),
(27.10,'G_kaset','dWs0SeUp1T0',113.4,0.45,0.5,1.0,'whipR','','retro'),
# OSON EMASDI
(30.10,'V_weight','',0,0,0,0,'zoom','',''),
(33.05,'G_tv','odMdoUcacJM',177.7,0.62,0.5,1.0,'zoom','','stage'),
(35.45,'t2','dWs0SeUp1T0',69.6,0.48,0.5,1.0,'glitch','in','retro'),
(37.10,'t3','DfwomaViD6k',205.3,0.46,0.5,1.0,'door','in','dark'),
(38.55,'t4','jeSIorP9yug',64.95,0.33,0.5,1.0,'leak','in','cine'),
# BRITANIYA
(39.75,'V_ticket','',0,0,0,0,'flash','',''),
(41.05,'G_map','',0,0,0,0,'zoom','',''),
(43.75,'b2','vHhNULeTvVg',5.4,.52,.5,1.0,'flash','in','fresh'),
(44.75,'b3','vHhNULeTvVg',47.4,0.42,0.5,1.0,'whipL','in','fresh'),
(45.70,'b4','y5_xWIjJWUU',58.4,.50,.5,1.0,'whipR','pan','fresh'),
(46.75,'b5','OL4NMxevabU',57.2,.50,.5,1.0,'zoom','out','fresh'),
(47.72,'b6','OL4NMxevabU',6.56,0.36,0.5,1.0,'whipL','in','fresh'),
(49.10,'b7','uDdWh9WSB9c',120.0,0.5,0.5,1.0,'leak','in','cine'),
# QATTIQQO'L
(50.35,'q1','W5CZw-345Pg',90.6,0.58,0.5,1.0,'flash','in','cine'),
(51.70,'q2','iCBehBDD8AA',130.6,.5,.4,1.0,'zoom','in','cold'),
(53.85,'V_loop','',0,0,0,0,'whipL','',''),
(56.00,'q5','7Kamt60JObQ',168.4,0.42,0.5,1.0,'leak','in','lift'),
# HUQUQSHUNOS
(57.60,'l1','W5CZw-345Pg',93.0,0.55,0.5,1.0,'flash','in','cine'),
(58.70,'l2','xBEdYcnHikc',0.0,.62,.55,1.15,'zoom','in','cine'),
(60.25,'V_scales','',0,0,0,0,'whipR','',''),
(61.35,'V_steps','',0,0,0,0,'star','',''),
(62.55,'l3','60mzJgNhCvU',91.3,0.55,0.5,1.0,'whipL','in','stage'),
# BUGUN
(64.20,'V_tree5','',0,0,0,0,'flash','',''),
(67.10,'G_phone','HzWsAp7mvgg',40.0,0.5,0.35,1.0,'whipR','','warm'),
(69.95,'g1','iCBehBDD8AA',64.0,0.5,0.5,1.0,'whipL','in','stage'),
(71.85,'V_dresses','',0,0,0,0,'whipR','',''),
# SAVOL
(73.95,'V_duel','',0,0,0,0,'flash','',''),
(77.50,'z1','iCBehBDD8AA',143.4,.5,.5,1.0,'star','in','stage'),
]
# Grafika ichida ishlatiladigan qo'shimcha lavhalar: id,manba,t,dur,fx,fy,zoom,rang
X=[('x_kas2','dWs0SeUp1T0',171.2,3.2,.55,.5,1.0,'retro'),
('e1','dWs0SeUp1T0',151.6,2.2,.58,.5,1.0,'retro'),('o1','iCBehBDD8AA',24.0,3.0,.5,.5,1.0,'stage'),
('b1','dWs0SeUp1T0',192.9,1.3,.6,.5,1.0,'retro'),('f1','V9rIWpT8ZVA',297.5,2.9,.5,.4,1.0,'warm')]
if __name__=='__main__':
    o=[]
    for i,s in enumerate(S):
        e=S[i+1][0] if i+1<len(S) else END
        o.append(dict(id=s[1],src=s[2],at=s[3],fx=s[4],fy=s[5],z=s[6],tr=s[7],mv=s[8],g=s[9],s=round(s[0]*30),e=round(e*30)))
    json.dump(o,open(os.path.join(os.path.dirname(__file__),'../src/data/shots.json'),'w'),indent=0)
    print(len(o),'kadr',o[-1]['e'],'frame')
