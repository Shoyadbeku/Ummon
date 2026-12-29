"""Montaj rejasi — yagona manba. Remotion (shots.json) va cut_clips.py shundan foydalanadi.
(boshlanish s, id, manba, manba vaqti, fx, fy, zoom, o'tish, kamera, rang)"""
import json,os
END=73.4
XZ='nzTcRUSF1L8';BE='BE9ASRaQCmY';BN='0_th4HgUugM';TB='MfrrODkhGfA';QS='Wj9sdhxRmak';YY='aSxQDSPv2lM';TG='slcKbs03VOg';IN='JFC9a8AGPZo';I8='eB92MrEhyO8';ML='6PwF-ObWiXc';OM='C8uREKy2Ke0';KV='RZY30EypQJc'
S=[
# HOOK — «U kinoga endigina 14 yoshida kirib keldi»
(0.00,'h1',XZ,4252.2,.42,.5,1.0,'none','punch','lift'),
(1.38,'V_leader','',0,0,0,0,'flash','',''),
(2.34,'h3',XZ,2563.4,.50,.5,1.0,'zoom','in','lift'),
# «Bugun esa uni butun O‘zbekiston taniydi»
(3.24,'k1',BN,131.4,.47,.5,1.0,'glitch','in','stage'),
(4.36,'V_uz','',0,0,0,0,'zoom','',''),
# «Luiza Rasulova, 1995-yil 24-aprelda Toshkentda tug‘ilgan»
(6.30,'n1',BE,922.4,.54,.5,1.0,'flash','in','cine'),
(7.52,'V_born',YY,510.2,.65,.5,1.0,'whipL','','cine'),
(10.82,'t1','jqqoPoFKwco',4.0,.62,.5,1.0,'zoom','in','fresh'),
# «U 14 yoshida debyut qilgan»
(12.10,'V_clap','',0,0,0,0,'whipR','',''),
# «...va o‘shandan beri shou-biznesning ko‘zga ko‘ringan yulduzlaridan biri»
(14.44,'V_strip','',0,0,0,0,'zoom','',''),
(16.34,'s1',ML,4.6,.5,.5,1.0,'whipL','in','cine'),
(17.24,'V_star',BE,917.0,.50,.45,1.0,'star','','cine'),
# «Uni 2012-yilgi “O, Maryam, Maryam” dramasi butun O‘zbekistonga tanitdi»
(19.24,'m1',OM,2655.9,.46,.5,1.0,'leak','in','warm'),
(21.24,'m2',OM,2142.5,.65,.5,1.0,'whipL','in','lift'),
(22.08,'m3',OM,2676.3,.50,.5,1.0,'zoom','in','lift'),
(23.28,'V_wall','',0,0,0,0,'zoom','',''),
# «Shundan keyin u ko‘plab komediya filmlarida suratga tushdi»
(25.16,'q1',QS,127.6,.58,.5,1.0,'whipR','in','fresh'),
(26.42,'q2',QS,22.95,.50,.5,1.0,'zoom','in','fresh'),
(27.80,'q3',QS,190.0,.27,.5,1.0,'none','in','lift'),
# «...va qo‘shiqlar ham ijro etdi»
(28.70,'p1',BN,160.6,.40,.5,1.0,'flash','in','stage'),
(29.62,'p2',TB,75.98,.45,.5,1.0,'whipL','out','cine'),
# «Ko‘pchilik bilmaydigan yana bir narsa bor»
(30.52,'V_key',TG,946.95,.62,.45,1.0,'none','','cine'),
# «Luiza 2013-yildan 2017-yilgacha Kiyevdagi T. Shevchenko nomidagi Milliy universitetda»
(33.14,'l1',TG,971.9,.43,.45,1.0,'door','in','cine'),
(34.00,'V_route','',0,0,0,0,'zoom','',''),
(37.00,'c1',KV,79.0,.40,.5,1.0,'whipL','in','fresh'),
(38.14,'c2',KV,57.2,.78,.62,1.1,'zoom','in','fresh'),
(39.26,'V_dip',KV,29.6,.5,.5,1.0,'whipR','','fresh'),
# «2017-yilda esa u Zo‘r TV’dagi “Indigo” ko‘rsatuvining boshlovchisi bo‘ldi»
(41.20,'i1',I8,268.45,.60,.5,1.0,'zoom','in','cine'),
(43.24,'V_tv',IN,122.4,.68,.5,1.0,'whipL','','cine'),
(45.52,'i3',IN,471.0,.80,.5,1.0,'zoom','in','cine'),
# «Uning javoblari ham ko‘pchilikni hayratga soladi»
(46.90,'a1',YY,729.6,.82,.5,1.0,'whipR','in','cine'),
(48.16,'a2',BN,241.0,.55,.5,1.0,'zoom','punch','stage'),
# «Jurnalistlar undan, kinoda qaysi aktyor bilan birga o‘ynashni xohlardingiz deb so‘rashganda»
(50.02,'j1',YY,91.3,.72,.5,1.0,'whipL','in','cine'),
(51.42,'V_slot','',0,0,0,0,'zoom','',''),
# «u kulib: “Indamay Gollivudga ketib qolardim”»
(54.92,'u1',YY,717.4,.70,.5,1.0,'flash','in','cine'),
(56.24,'V_holly','pjOZvNELQUk',1.0,.52,.5,1.0,'whipR','','warm'),
(58.12,'u2',YY,750.6,.36,.5,1.0,'zoom','in','cine'),
# «Shaxsiy hayoti haqida so‘rashganda esa»
(59.32,'V_heart',QS,50.05,.60,.5,1.0,'whipL','','fresh'),
# «u oddiy qishloq yigitiga ham turmushga chiqishi mumkinligini»
(61.72,'V_village','',0,0,0,0,'zoom','',''),
(63.56,'r1','9TxwjrrSSqE',2.5,.50,.5,1.0,'leak','in','warm'),
# «gap faqat pulda emasligini aytgan»
(65.12,'V_scales','PhpHA-7Tt4A',2.2,.4,.5,1.0,'whipR','','cold'),
# «Sizningcha, Luiza Rasulova Gollivudda ham o‘z o‘rnini topa oladimi?»
(67.62,'f1',BE,930.0,.52,.45,1.0,'flash','in','cine'),
(68.84,'V_walk','',0,0,0,0,'zoom','',''),
(72.08,'e1',TB,150.45,.45,.45,1.0,'star','in','cine'),
]
# grafika ichida ishlatiladigan qo'shimcha kliplar: (id, manba, vaqt, uzunlik, fx, fy, zoom, rang)
X=[('x1',XZ,4226.6,2.2,.48,.5,1.0,'lift'),('x2',OM,1241.6,2.2,.42,.5,1.0,'lift'),('x3',IN,25.6,2.2,.68,.5,1.0,'cine'),('x4',BN,124.5,2.2,.50,.5,1.0,'stage'),
('w1',OM,2121.6,2.2,.67,.5,1.0,'lift')]
if __name__=='__main__':
    o=[]
    for i,s in enumerate(S):
        e=S[i+1][0] if i+1<len(S) else END
        o.append(dict(id=s[1],src=s[2],at=s[3],tr=s[7],mv=s[8],s=round(s[0]*30),e=round(e*30)))
    p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../src/data/shots.json')
    json.dump(o,open(p,'w'),indent=0);print(len(o),'kadr, o\'rtacha',round(END/len(o),2),'s')
