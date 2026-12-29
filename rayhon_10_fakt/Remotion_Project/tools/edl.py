import json,re
S=json.load(open('WORKDIR/a/sent.json'))
def T(spec):
    """'12' = sentence start; '12.word' = first word containing text; '12.word+0.3' offset"""
    m=re.match(r'^(\d+)(?:\.([^+]+?))?([+-][\d.]+)?$',spec); s=S[int(m[1])]; t=s['t']
    if m[2]:
        c=[w for w in s['w'] if m[2] in w[0]]; assert c,spec; t=c[0][1]
    return round(max(0,t+float(m[3] or 0)-0.08),2) if spec!='0' else 0
C={ # source label
'sNe':('sNeHM2Uv6n4','Uzbekkino / YouTube · «Ленинградцы, дети мои…», 1980'),
'yTz':('yTz7CxEKYYg','RizaNovaUZ / YouTube · «Baxtli bo‘laman», 2002'),
'JJL':('JJLZ2vviozw','Rayhon Ganieva / YouTube · konsert, 2005'),
'B_Z':('B_ZfTrXLURk','O‘zbekkino / YouTube · «Kechir», 2007'),
'b8Z':('b8Z0PnaA0Hk','RizaNovaUZ / YouTube · Rayhon SHOW 2024'),
'5Sc':('5ScZfRcjzmM','Rayhon Ganieva / YouTube · konsert, 2012'),
'O0V':('O0VYYdWrbuo','Rayhon Ganieva / YouTube · «Oyijon» klipi, 2013'),
'mIJ':('mIJrceXa7l0','Rayhon Ganieva / YouTube · «Мама» klipi, 2013'),
'M0D':('M0DKlqdMNao','Sayyodmedia / YouTube · 16.11.2012'),
'wlw':('wlw3Br2gHvU','SHou Biznes Olami / YouTube · 2021'),
'FZy':('FZyEmSl1yXk','UZBEK TV / YouTube · «Millat fidoyilari»'),
'KAM':('KAMhAqH0Jyk','RayhonVevo / YouTube · Tamara Shokirova xotirasiga'),
'pTV':('pTVQkmkeyhU','shureek / YouTube · «Tohir va Zuhra», N. G‘aniyev, 1945'),
'Zy9':('Zy9VQW5x_j8','Uzbekkino / YouTube · «Ждём тебя, парень», 1972'),
'fp8':('fp8Ew4UWGJE','O‘zbekiston davlat jahon tillari universiteti / YouTube, 2024'),
'X-i':('X-ijSYY7dYc','Rayhon Ganieva / YouTube · «Izlama», 2014'),
'kPc':('kPckCBW_zdM','Ербол Алимов / YouTube · «Tarona» arxivi, 2002–2006'),
'sIG':('sIGZgU5wqKw','Rayhon Ganieva / YouTube · «Azoblaysan», 2000'),
'fHp':('fHpIzX9nKFs','Miki Garcia / YouTube · Navoiy teatri'),
'aja':('aja2AmCqbr8','UZBEK TV / YouTube · «Toshkent tilsimlari»'),
'Exr':('Exr0811vDc4','Rayhon Ganieva / YouTube · konsert, 2007'),
'TWR':('TWRXFi7uQhY','Rayhon Ganieva / YouTube · «Javob ber», 2016'),
'WCZ':('WCZhVtBtsFI','RizaNovaUZ / YouTube · «Armondan so‘ra», 2019'),
'dHP':('dHPTpSuzN7o','SHOKUZ / YouTube · Nasiba bilan intervyu'),
'QXh':('QXhtljbH9ck','Shou-Biznes / YouTube · Nasiba haqida'),
'vYo':('vYo-xSgqQUc','SHOKUZ / YouTube · intervyu, 2013'),
'J-X':('J-XAfAefGf4','Sardorbek Karimov / YouTube · «Ikkalamiz»'),
'8v1':('8v1YdiNCV04','SBuzOfficial / YouTube'),
'Y0A':('Y0ADB9lyVyI','Sayyod / YouTube · 05.11.2016'),
'Gxy':('GxyIrZWyar8','Rayhon Ganieva / YouTube · Phuket, 2025'),
'doB':('doByjaNyygs','Bir FAKT / YouTube · Umra safari, 2026')}
# start, src, in  (tuple of lists = split screen)
E=[('0','sNe',1452),('0+2.0','yTz',90.5),('0+3.9','JJL',1709),('0+5.6','B_Z',1122.5),('0.darhol','b8Z',204.6),
('1',[('JJL',3150),('5Sc',3206.15),('b8Z',582.55)]),
('2','b8Z',1421.75),('2.ulg','b8Z',1298.62),
('3','yTz',13),('3.mashhur','sNe',1436),
('4','O0V',195),('4.butun','M0D',115.6),('4.egizak','wlw',66.3),('4.va 2' if 0 else '4.yoshida-0.35','sNe',1424),
('5','JJL',2428.7),('5.haqidagi','b8Z',213.85),('6','G',0),
('7','FZy',245.55),
('8','KAM',43),('8.Tamara','sNe',2177),('9','FZy',288.5),('9.asos','pTV',3300),
('10','G',0),('11','Zy9',2757),('11.sobiq','Zy9',1891.15),('11.afsonaviy','FZy',224.2),
('12','KAM',130.5),('12.filmlarda','O0V',90),('12.28','sNe',3345),('12.davlat','KAM',218),
('13','G',0),('14','sNe',368),('15','sNe',1409),
('16','sNe',476),('16.Rayhonning','sNe',3133),('17','sNe',1394),('17.aynan','sNe',1423),('18','sNe',1429.5),('18.o‘zining','sNe',1449.6),
('19','fp8',19),('20','yTz',32.5),('20.bo‘lsa-da','b8Z',410),('21','fp8',91),('21.tillari','fp8',5.6),('21.ingliz','fp8',50.5),
('22',[('X-i',138.5),('mIJ',194.4)]),('22.ikki','b8Z',636.6),
('23','kPc',4.6),('23.bir','kPc',8.36),('24','fp8',96),('25','sIG',67),('26','I',0),('26.2002','yTz',110),('26.chinakam','yTz',168.5),
('27','fHp',0.5),('27.katta','aja',425),('27.ilk','aja',1122.65),('27.o‘zbek','yTz',124),
('28','B_Z',4918),('28.hali','B_Z',1243),('29','B_Z',4376.3),('29.qo‘shiqchi','B_Z',1003.1),('30','B_Z',5537),('31','B_Z',5201.8),('32','B_Z',3614),('32.kutil','B_Z',5240.1),('32.e’tib-0.5','Exr',864.25),
('33','b8Z',1484),('34','G',0),('35','G',0),('36','G',0),('37','TWR',211.6),('37.kanalida','TWR',22),('37.«Izlama»',[('X-i',198.12),('WCZ',245.72)]),
('38','O0V',131.95),('39','KAM',57.5),('40','JJL',989.12),('40.har+1.1','KAM',53),('41','O0V',223),('41.xastalik','KAM',198.7),('42','O0V',203.8),('42.ammo','5Sc',3206.15),
('43','dHP',529),('43.singlisi','QXh',65.5),('44','QXh',139.5),('44.pediatr','QXh',162.5),
('45','kPc',24.4),('46','JJL',2382.9),('47','kPc',18.7),('47.2005','kPc',39.75),('48','JJL',2658.4),('49','JJL',3800.8),('49.xizmat','JJL',4259.35),
('50','M0D',120),('50.sevgi','vYo',329),('50.shov','vYo',476),('51','M0D',138.5),('51.yosh','vYo',1284),('52','wlw',11),('52.muxlis','wlw',76),('53','vYo',1062),('53.2016','vYo',402),('54','G',0),
('55','J-X',1540),('55.2026','doB',61),('56','8v1',43.6),('57','Y0A',82),('57.taniqli','J-X',1373.35),('57.Alimov','J-X',373),('58','G',0),('58.xonanda','J-X',1706.2),('58.«Endi','J-X',456.5),
('59','doB',49.5),('59.muxlis','doB',98),('59.muqaddas','doB',72.5),
('60','sNe',1456),('60.eng','O0V',176.5),('60.bugun','b8Z',1108.7),('60.oila','Gxy',13.1),('60.Rayhon','b8Z',1232),
('61','G',0),('62','X-i',162.15),('62.sevimli','yTz',208),('63','b8Z',600),('64','b8Z',392.7),('64.xohlasangiz','JJL',1151.6),('65','b8Z',907.9),('66','b8Z',853)]
END=446.35; CRED=11
