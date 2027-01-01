"""Montaj rejasi — yagona manba. Remotion (shots.json) va cut_clips.py shundan foydalanadi.
(boshlanish s, id, manba, manba vaqti, fx, fy, zoom, o'tish, kamera, rang)"""
import json,os
END=92.53
OT='HlcL-I9LfE8';QK='x89SveJ8QfQ';YO='1B1hpKQMo3o';IS='Gu9mO-s5jns';IV='DENd1qHSpx8';LB='Bx-1a2vSNwI';T5='Z_VDCqMiMGc';NI='mJ0YORGY_Do';JH='m7InMebxxyc';K4='xNMS9v0J11Q';K19='5Ts9_GPR36M';FS='DG3hbCXVsJ8';RH='EsYnQdmRa5A';KZ='W-dvmufde-g';MU='ZcxvfVgYS38';SH='ieBNwAbrVSM';RD='FAbCYZIMgYo';TS='rcDmXdsXF6c';MS='_J8YhhNTbf0'
S=[
# HOOK — «Bir kuni u radioni yoqib»
(0.00,'V_dial',RD,48.2,.56,.5,1.0,'none','',''),
# «o‘zi haqidagi xabarni eshitib qoldi»
(1.58,'h2',OT,145.1,.43,.5,1.0,'flash','punch','lift'),
# «U guruhni tark etgan emish!»
(3.60,'V_tear','',0,0,0,0,'glitch','',''),
# «Vaholanki, uning o‘zi bundan bexabar edi»
(5.92,'b1',OT,216.9,.24,.5,1.0,'whipL','in','lift'),
(7.20,'V_mute',NI,1555.0,.66,.5,1.0,'none','','cine'),
# «Shahzodaning asl ismi Zilola Musayeva»
(9.52,'V_flap',MU,30.6,.62,.5,1.0,'flash','','cine'),
# «U 1979-yil 28-iyulda Farg‘onada tug‘ilgan»
(12.34,'V_born','',0,0,0,0,'whipR','',''),
(15.94,'V_ferg','',0,0,0,0,'zoom','',''),
# «Zilola bir yoshga to‘lar-to‘lmas»
(17.36,'V_cake','',0,0,0,0,'whipL','',''),
# «otasining ishi sababli oilasi Moskvaga ko‘chib ketgan»
(19.68,'V_suit','',0,0,0,0,'zoom','',''),
(21.02,'V_route','',0,0,0,0,'zoom','',''),
# «va u yerda yetti yil yashashgan»
(22.88,'V_seven',MS,1.0,.5,.5,1.0,'flash','','cold'),
# «1987-yilda ular Toshkentga qaytishgan»
(25.44,'V_train',SH,29.94,.50,.5,1.0,'whipR','','warm'),
(27.14,'t1',TS,0.6,.64,.5,1.0,'zoom','in','warm'),
# «Shuning uchun ham u asosan rus tilida gaplashadi»
(28.60,'l1',K19,3919.7,.52,.5,1.0,'whipL','in','cine'),
(29.90,'V_lang',JH,57.5,.5,.5,1.0,'zoom','','cine'),
# «Uning aytishicha, bunga oilasi ham, maktabdagi ta’lim ham sabab bo‘lgan»
(32.14,'V_says',JH,1130.5,.5,.5,1.0,'whipR','','cine'),
(33.10,'fa','hQyTdCJrIOM',522.0,.62,.5,1.0,'zoom','in','warm'),
(34.30,'V_board','',0,0,0,0,'whipL','',''),
# «Ota-onasi uni ilmga qiziqtirish uchun ko‘p urinishgan»
(36.68,'bk','kNKWZBlK378',21.0,.52,.5,1.0,'zoom','in','warm'),
(37.74,'V_pile','',0,0,0,0,'whipR','',''),
# «Ammo maktabning yuqori sinfida u Natella ismli dugonasi bilan san’atga qiziqib qolgan»
(39.94,'V_mic','',0,0,0,0,'flash','',''),
(42.06,'V_polar','',0,0,0,0,'whipL','',''),
(44.18,'d1',LB,173.62,.43,.5,1.0,'leak','in','lift'),
# «Keyin esa o‘sha g‘alati voqea yuz berdi»
(45.76,'V_tape','',0,0,0,0,'glitch','',''),
(46.98,'V_static',IV,33.2,.40,.5,1.0,'none','','cold'),
# «U guruhdoshlari radioga uning guruhni tark etib»
(48.88,'on','rO3LJGZhJO8',1.0,.55,.43,1.0,'zoom','punch',''),
(50.00,'V_air','',0,0,0,0,'whipL','',''),
(51.20,'V_leave','',0,0,0,0,'zoom','',''),
# «yakkaxon xonanda bo‘lgani haqida intervyu berishganini eshitib»
(52.34,'sp',IS,86.0,.44,.5,1.0,'flash','in','stage'),
(53.94,'V_gossip','',0,0,0,0,'whipR','',''),
# «shok holatiga tushgan»
(55.74,'V_shock',QK,26.35,.30,.5,1.0,'flash','',''),
# «Sababini so‘raganda esa»
(57.36,'V_phone',QK,110.25,.45,.5,1.0,'whipL','','cold'),
# «ular kulib: “Bu hayot” deb javob berishgan»
(59.04,'V_laugh','',0,0,0,0,'whipR','',''),
(59.88,'V_neon','',0,0,0,0,'none','',''),
# «Ammo aynan shu voqea uni katta sahnaga olib chiqdi»
(62.42,'V_curtain',K19,3922.7,.55,.5,1.0,'none','','stage'),
(64.62,'st2',K4,21.2,.47,.5,1.0,'flash','in','cine'),
# «2005-yilda uning “Keragimsan” qo‘shig‘i “Yil qo‘shig‘i” deb topildi»
(66.20,'V_2005',T5,40.0,.56,.5,1.0,'zoom','','stage'),
(68.08,'V_vinyl','',0,0,0,0,'whipR','',''),
(69.34,'V_award',T5,184.6,.47,.5,1.0,'flash','','cine'),
# «Va shundan keyin Shahzodaning haqiqiy yulduzlik davri boshlandi»
(70.88,'y1',K19,2656.1,.5,.5,1.0,'whipL','in','stage'),
(72.02,'V_star',K19,696.6,.46,.45,1.0,'star','','cine'),
(73.66,'y2',RH,138.2,.52,.5,1.0,'whipR','in',''),
# «U nafaqat O‘zbekistonda, balki butun Markaziy Osiyoda mashhur bo‘ldi»
(74.82,'V_asia','',0,0,0,0,'zoom','',''),
(78.86,'ma',KZ,149.55,.40,.5,1.0,'flash','in','stage'),
# «Eng qizig‘i, uning oxirgi rasmiy qo‘shig‘i 2020-yilda chiqqan»
(79.94,'e1',KZ,113.0,.46,.5,1.0,'whipL','in','cine'),
(81.28,'V_player','',0,0,0,0,'zoom','',''),
(82.72,'V_2020',NI,1565.2,.67,.5,1.0,'whipR','','cine'),
# «Va shundan beri xonanda katta sahnalarda ko‘rinmayapti»
(84.56,'V_veil',FS,83.0,.55,.5,1.0,'leak','','stage'),
(86.20,'V_empty','qQky2lfDrd8',2.0,.5,.5,1.0,'none','',''),
# «Sizningcha, Shahzoda yana sahnaga qaytadimi?»
(88.52,'q1',MU,34.6,.66,.5,1.0,'flash','in','cine'),
(89.74,'V_yesno','',0,0,0,0,'whipL','',''),
(91.16,'c1',T5,201.9,.48,.5,1.0,'whipR','in','cine'),
]
# grafika ichida ishlatiladigan qo'shimcha kliplar: (id, manba, vaqt, uzunlik, fx, fy, zoom, rang)
X=[('w_duo',YO,18.15,3.2,.56,.5,1.0,''),
('zil',OT,219.6,2.2,.22,.5,1.0,''),('zi3',LB,174.1,.6,.42,.5,1.0,'lift'),('hp','2MSC5tc7O2w',4.0,.3,.80,.5,1.0,''),('w_air',IV,12.6,1.9,.49,.5,1.0,'lift'),('ot2',LB,174.0,.6,.80,.5,1.0,'lift'),
('kl1',OT,118.7,.9,.45,.5,1.0,''),('kl2',LB,172.35,.9,.76,.5,1.0,'lift'),
('eye2',RD,14.0,2.2,.62,.5,1.0,''),('k05',T5,202.0,1.5,.38,.5,1.0,'cine'),('k20',NI,1016.0,1.0,.66,.5,1.0,'cine'),
('a1',K19,3918.3,2.4,.50,.5,1.0,'cine')]
if __name__=='__main__':
    o=[]
    for i,s in enumerate(S):
        e=S[i+1][0] if i+1<len(S) else END
        o.append(dict(id=s[1],src=s[2],at=s[3],tr=s[7],mv=s[8],s=round(s[0]*30),e=round(e*30)))
    p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../src/data/shots.json')
    json.dump(o,open(p,'w'),indent=0);print(len(o),'kadr, o\'rtacha',round(END/len(o),2),'s')
