import json,sys
SRC={ # alias:(id,channel,title,label,archive)
"AP":("PrkJ7zd2E0c","AP Archive","Puma and Adidas bury differences in football match","Arxiv: AP Archive / YouTube · 2009"),
"GBS":("Nl0iGMkxwcc","Great Big Story","The Sibling Rivalry Behind Adidas Versus Puma","Animatsiya: Great Big Story / YouTube"),
"OLY":("N0ouprKFnl4","Olympics","Jesse Owens' Historic Wins at Berlin 1936","Arxiv: Olympics / YouTube · Berlin 1936"),
"MOV":("reaQY6_jHQ4","British Movietone","Jesse Owens Wins Olympic Gold – 1936","Arxiv: British Movietone / YouTube · 1936"),
"F54":("7KQc2W8DNog","FIFA","1954 WORLD CUP FINAL","Arxiv: FIFA / YouTube · Bern, 1954"),
"MIR":("LxZPEL1_JAk","FIFA","'Miracle' of a Final changed football","Arxiv: FIFA / YouTube · Bern, 1954"),
"PEL":("ZpYlGhsAXLE","sz9","World Cup 1970 Brasil Peru. Pelé Puma.","Arxiv: sz9 / YouTube · Braziliya–Peru, 1970"),
"TX":("96Y-MZcMr1w","Terra X History (ZDF)","Adidas gegen Puma – 3 streitsüchtige Geschwister der Geschichte","Manba: Terra X History (ZDF) / YouTube"),
"H1":("IH8LtSqNGmA","HerzoTV","Sonderausstellung 100 Jahre Schuhfabrik Gebrüder Dassler – Teil 1","Manba: HerzoTV / YouTube · muzey ko'rgazmasi"),
"H3":("xYCC5zCfLYs","HerzoTV","Sports Shoe Industry in Herzo","Manba: HerzoTV / YouTube"),
"WALK":("vfo3Acv1kg8","couch travel","Herzogenaurach 4K Walking Tour","Manba: couch travel / YouTube · Hersogenaurax bugun"),
"PW":("xTECGTdelW0","pumaaroundtheworld","PUMA around the world, Herzogenaurach","Manba: pumaaroundtheworld / YouTube"),
"CBS":("dxWJTo-0eyk","CBS Sunday Morning","How Phil Knight's \"crazy idea\" conquers the sporting world","Manba: CBS Sunday Morning / YouTube"),
"PGO":("VyPenDvFRbU","PUMA Group","PUMA office, Herzogenaurach","Manba: PUMA Group / YouTube"),
"RW":("o6Tz0jWA2ok","Running Warehouse","adidas HQ and archive tour","Manba: Running Warehouse / YouTube"),
"ZDF":("fHgRj3sK-oM","Wissen-Doku-Info (asl muallif: ZDF, 2018)","Deutschlands große Clans – Die Adidas Story","Manba: ZDF, «Die Adidas-Story» (2018) / YouTube"),
"INF":("vxDJdUm2_Lw","Kinolibrary","Hyperinflation, 1920s Germany","Arxiv: Kinolibrary / YouTube · Germaniya"),
"G70":("kCwYo9nL_Dk","FIFA","Brazil 1970 – all goals","Arxiv: FIFA / YouTube · Meksika, 1970"),
"OLY36":("ia:oly36","archive.org","Highlights of the 1936 Olympics","Arxiv: archive.org · Berlin 1936"),
"POST":("ia:postwar","archive.org","Postwar Germany (1947)","Arxiv: archive.org · Germaniya, 1947"),
"RAF":("ia:raf43","archive.org","United News, 1943 – RAF night raid","Arxiv: United News 1943 / archive.org · Essen (illyustrativ)"),
}
CROP={"AP":"476:354:82:3","MOV":"1436:1050:242:15","F54":"976:712:152:4","MIR":"1230:692:32:14","G70":"926:676:28:22","OLY36":"626:470:12:2","RAF":"630:476:6:2"}
BLUR={"AP","MOV","F54","G70","OLY36","RAF","POST","INF","PEL"}
A="../../img/ag/"; AD="../../img/ad/"; C="../../img/cm/"
IMG={
"tandem":("st/tandem.jpg","Surat: Adolf va Rudolf Dassler · HerzoTV / YouTube"),
"family":("st/family.jpg","Surat: adi & käthe dassler memorial foundation · HerzoTV"),
"rudolf":("st/rudolf.jpg",""),"adi":("st/adi.jpg",""),"poster":("st/poster.jpg","Afisha: HerzoTV / YouTube"),
"rudolf_poster":("st/rudolf_poster.jpg",""),"adi_poster":("st/adi_poster.jpg",""),
"aerial":(C+"Herzogenaurach_Luftaufnahme_(2020).jpg","Surat: HaSe / Wikimedia Commons, CC BY-SA 4.0"),
"aurach":(C+"Herzogenaurach_Aurach.jpg","Surat: Tilman AB / Wikimedia Commons (PD) · Aurax daryosi"),
"grave":(C+"Rudolf-Dassler.jpg","Surat: Jdassler / Wikimedia Commons, CC BY-SA 4.0 · Rudolf qabri"),
"inflation":(C+"Bundesarchiv_Bild_102-00104,_Inflation,_Tapezieren_mit_Geldscheinen.jpg","Bundesarchiv, Bild 102-00104 / G. Pahl / CC BY-SA 3.0 de · 1923"),
"runners":(C+"Track_runners_1958_-_Phil_Knight_second_from_right.jpg","Surat: University of Oregon, 1958 / Wikimedia (PD)"),
"nikehq":(C+"Nikeworldheadquarters.jpg","Surat: Coolcaesar / Wikimedia Commons, CC BY-SA 4.0"),
"pele":(C+"Pele_celebrating_1970.jpg","Surat: AP, 1970 / Wikimedia Commons (PD)"),
"panini":(C+"Pelé_México_70.jpg","Panini, 1970 / Wikimedia Commons (PD)"),
"villa":(A+"Dassler-family-home-driveway-1440x9999_tczwqo.jpg","Surat: adidas arxivi · Dasslerlar uyi"),
"kathe":(AD+"2013-12-03T083741-0002.jpg","Surat: adi & käthe dassler memorial foundation"),
"wm54":(AD+"AKDMS-Slide-WM-1954.jpg","Surat: adi & käthe dassler memorial foundation · 1954"),
"spikes":(A+"adidas-vintage-running-spikes-shoes-competition-1440x9999_zpbwdm.jpg","Surat: adidas arxivi · Dassler yugurish butsasi"),
"whatad":(A+"what-a-dassler_cjttac_ooqtb5.jpg","Hujjat: Daily Sketch, 1954 · adidas arxivi"),
"card":(A+"Adolf-Dassler-business-card-addas-adidas-Adi-shoe-company-1440x9999_ak.jpg","Hujjat: adidas arxivi · Adi Dassler tashrif qog'ozi"),
"adiboot":(A+"Adolf-Dassler-Adi-adidas-shoemaker-shoes-sports-company-1440x9999_zrfi.jpg","Surat: adidas arxivi · Adi Dassler"),
"owensad":(A+"Jesse-Owens-athlete-adidas-shoes-testing-runner-sport-Adolf-Dassler-14.jpg","Surat: adidas arxivi · arxiv izohi: Jessi Ouens"),
"regform":(A+"adidas-registration-form-name-addas-history-sports-shoe-company-1440x9.jpg","Hujjat: adidas arxivi · 1949"),
}
S=[]
def v(t0,t1,a,ss,fx,why,**k):
    s=dict(t0=t0,t1=t1,kind="video",src=a,ss=ss,fx=fx,why=why,label=SRC[a][3],crop=k.get("crop") or CROP.get(a),fit=k.get("fit") or ("blur" if a in BLUR else "cover"),tr=k.get("tr","cut"))
    if k.get("bw"): s["bw"]=1
    if k.get("label"): s["label"]=k["label"]
    S.append(s)
def im(t0,t1,n,fx,why,fit="contain",tr="cut"): S.append(dict(t0=t0,t1=t1,kind="image",src=n,fx=fx,why=why,label=IMG[n][1],fit=fit,tr=tr))
def g(t0,t1,n,why,tr="cut",bg=None,bgss=0,label="",**p):
    s=dict(t0=t0,t1=t1,kind="graphic",src=n,fx="",why=why,label=label,props=p,tr=tr)
    if bg: s.update(bg=bg,ss=bgss,crop=CROP.get(bg),fit="cover"); s["label"]=label or SRC[bg][3]
    S.append(s)
GH="fabrika"
# ---------------- HOOK
v(0,1.9,"TX",695.2,"in","'oyog'ingizga qarang' — ip bog'lash, Puma krossovkasi")
v(1.9,3.8,"RW",9.4,"in","'sport kiyimlari' — adidas arxividagi krossovka")
v(3.8,5.9,"ZDF",1043.85,"in","'uchta chiziq' — uch chiziqli poyabzal tikilishi")
v(5.9,8.3,"PW",178.6,"in","'sakrayotgan puma' — PUMA binosi")
v(8.3,9.6,"RW",99.9,"left","'butun dunyo taniydi' — adidas bosh ofisi")
v(9.6,10.9,"H3",753.2,"right","Puma bosh ofisi (footage courtesy Puma)")
v(10.9,13.5,"H3",262.3,"in","'ikki aka-uka yaratgan' — Adi va Rudolfning asl surati")
v(13.5,15.9,"H1",294.0,"in","'bir onadan tug'ilgan' — Dasslerlar oilaviy surati, taxm. 1905")
v(15.9,17.9,"ZDF",356.6,"in","'bir hovlida o'sgan' — ota-ona uyi")
v(17.9,20.1,"ZDF",371.6,"in","'bir korxonada ishlagan' — Gebrüder Dassler fabrikasi")
g(20.1,22.7,"Rip","'yomon ko'rib qolgan' — asl surat ikkiga yirtiladi",label=IMG["tandem"][1])
v(22.7,25.6,"GBS",83.4,"in","'yonma-yon yotishni istamagan' — qabriston animatsiyasi")
g(25.6,28.3,"SplitTown","'shaharni ikkiga bo'lib yuborgan' — asl aerosurat",tr="whip",label=IMG["aerial"][1])
g(28.3,30.6,"Title","Film nomi",bg="H3",bgss=348.0)
# ---------------- 1
g(30.6,35.2,"MapGer","Hersogenaurax qayerda",tr="whip")
v(35.2,37.4,"TX",542.7,"in","'azaldan poyabzal tikishgan' — eski poyabzal dastgohlari")
v(37.4,39.4,"H3",221.2,"in","'Dasslerlar oilasida ham' — Dasslerlar uyi, XX asr boshi")
v(39.4,41.2,"INF",7,"in","Urushdan keyingi Germaniya — olomon")
v(41.2,42.8,"INF",142.2,"in","'ish yo'q' — ishsizlar")
im(42.8,44.5,"inflation","in","'pul qadrsiz' — devorga pul yopishtirish, 1923")
v(44.5,47.1,"ZDF",360.6,"in","'kenja uka Adolf' — yosh Adi portreti")
v(47.1,50.7,"H1",455.6,"in","'kir yuvadigan xona' — Waschküche asl surati")
v(50.7,53.3,"ZDF",365.9,"in","'akasi Rudolf qo'shildi' — ikkalasi ajratib ko'rsatilgan")
v(53.3,55.9,"H1",843.0,"in","'o'xshamasdi' — Rudolf (chapda), Adi (o'ngda), o'rtada J. Vaytser")
v(55.9,57.6,"ZDF",375.4,"in","'ustaxonadan chiqmaydigan' — Adi ustaxonada")
v(57.6,59.3,"ZDF",378.2,"in","Adi ustaxonada (2-surat)")
v(59.3,61.2,"H3",432.6,"in","'alohida poyabzal' — eski Dassler poyabzallari")
im(61.2,63.1,"spikes","in","Dassler yugurish butsasi")
g(63.1,66.3,"Portrait","'Rudolf gapga chechan savdogar'",who="rudolf",name="RUDOLF DASSLER",year="1898–1974",tags=["gapga chechan","kirishimli","savdogar"])
v(66.3,69.5,"H3",515.6,"in","'har narsani sota oladigan' — Dassler reklamasi")
g(69.5,72.1,"Roles","'Biri yasardi, ikkinchisi sotardi'")
v(72.1,75.0,"H1",537.2,"in","'yaxshi sheriklik' — Rudolf va Adolf, 1926 (muzey izohi)")
g(75.0,77.5,"YearCard","1924 — fabrika ochildi",tr="whip",year="1924",sub="GEBRÜDER DASSLER · Aka-uka Dasslerlar fabrikasi",bg="ZDF",bgss=371.8)
v(77.5,78.8,"H3",82.2,"in","Gebr. Dassler «Geda» logotipi")
v(78.8,80.3,"H3",334.2,"in","Fabrika")
# ---------------- 2
g(80.3,82.6,"YearCard","1936 — yulduzli onlar",tr="whip",year="1936",sub="BERLIN",bg="OLY36",bgss=43.0)
v(82.6,84.2,"OLY36",40.4,"in","Olimpiya bayrog'i")
v(84.2,86.1,"OLY36",102.2,"left","'Berlinda Olimpiada' — stadion")
v(86.1,88.0,"OLY36",87.2,"in","'Hitler' — kortej, 1936")
v(88.0,90.1,"TX",590.0,"in","Hitler stadion minbarida")
v(90.1,92.4,"H3",557.6,"in","'Dasslerlar ham' — fabrika, 1938")
g(92.4,94.8,"Fact","NSDAP a'zoligi — ochiq fakt",big="1933",text="Uch aka-uka Dassler NSDAP safiga kirgan",bg="ZDF",bgss=505.0)
im(94.8,97.5,"spikes","in","'poyabzalini kimga berishdi' — yugurish butsasi",)
v(97.5,100.7,"OLY",3.1,"in","'Jessi Ouensga' — Ouensning o'zi")
g(100.7,103.0,"Medals","'to'rtta oltin medal'",bg="OLY",bgss=9.4)
v(103.0,105.1,"MOV",73.0,"in","100 metrga yugurish — Ouens oldinda")
v(105.1,106.4,"MOV",102.3,"in","'minglab tomoshabin'")
v(106.4,108.0,"MOV",143.0,"in","Shohsupa")
im(108.0,110.5,"owensad","in","'poyabzali dunyoga tanildi' — Ouens, adidas arxivi")
v(110.5,113.0,"H3",347.0,"right","'Pul keldi' — kengaygan fabrika")
g(113.0,116.0,"Crack","'oilaga darz keta boshladi'",label=IMG["villa"][1])
v(116.0,118.2,"ZDF",403.4,"in","'aka-uka xotinlari bilan' — oilaviy surat")
v(118.2,120.0,"ZDF",236.4,"in","'bolalari bilan' — Dasslerlar uy kinosi")
v(120.0,121.2,"ZDF",396.4,"in","'Kelinlar' — Käthe va Adi")
v(121.2,124.4,"ZDF",242.2,"in","'manzara tanish' — oila hovlida, uy kinosi")
g(124.4,130.5,"House","'Bir qozon, bir hovli, ikki oila, mayda ginalar'")
im(130.5,132.4,"kathe","in","'ukasining xotini' — Käthe va Adi Dassler")
g(132.4,137.9,"Thoughts","Ikki tomonning ginasi")
# ---------------- 3
g(137.9,140.9,"YearCard","Ikkinchi jahon urushi",tr="whip",year="1939–1945",sub="IKKINCHI JAHON URUSHI",bg="RAF",bgss=83.0)
v(140.9,144.2,"WALK",112.0,"in","'shaharda ko'p gapiriladigan' — Hersogenaurax minorasi (bugun)",bw=1)
g(144.2,147.1,"YearCard","1943, tun",tr="whip",year="1943",sub="TUN",bg="RAF",bgss=74.0)
v(147.1,149.0,"RAF",79.0,"in","Tungi bombardimon — Essen, 1943 (illyustrativ, yorliqda aytilgan)")
g(149.0,155.4,"Shelter","Yerto'la sahnasi — original illyustratsiya (kadr mavjud emas)")
g(155.4,158.0,"Quote","'Iflos ablahlar yana kelishdi'",text="«Iflos ablahlar yana kelishdi!»",by="Adi Dassler — naql qilinishicha",img="")
v(158.0,160.7,"RAF",60.4,"in","'osmondagi samolyotlar' — United News 1943")
g(160.7,164.1,"Misread","'bu gap menga va oilamga aytildi'")
v(164.1,167.0,"ZDF",388.6,"in","'akasi ishonmadi' — ikkalasining asl surati")
g(167.0,171.3,"Stopwatch","'uch soniyalik gap'")
g(171.3,177.3,"Spark","'gina ustiga tushgan uchqun'")
v(177.3,179.7,"GBS",37.6,"in","'battar bo'ldi' — arqon tortish animatsiyasi")
g(179.7,183.3,"Paths","'Rudolf front, Adi fabrika'")
v(183.3,184.9,"ZDF",622.4,"in","Rudolf portreti — ZDF")
g(184.9,187.1,"Quote","'ukamning ishi'",text="«Bu — ukamning ishi…»",by="Rudolfning gumoni",img="rudolf")
v(187.1,189.4,"POST",552,"in","'Urush oxirida' — vayron Germaniya, 1947 tasviri")
g(189.4,194.3,"Arrest","Ikki marta hibs")
g(194.3,196.5,"Quote","'meni ukam sotgan'",text="«Meni ukam sotgan»",by="Rudolf Dassler — naqlga ko'ra",img="rudolf")
v(196.5,198.7,"ZDF",391.2,"in","Adining asl surati ajratib ko'rsatilgan")
g(198.7,201.9,"NoProof","'Isboti yo'q edi'")
v(201.9,204.5,"POST",349,"in","'amerikalik askarlar' — Germaniya, 1947")
v(204.5,206.7,"ZDF",511.2,"in","'poyabzal' — Adi o'g'li bilan poyabzal ustida")
v(206.7,208.7,"ZDF",522.4,"in","'ishni oyoqqa turg'azayotgan' — fabrika")
v(208.7,212.2,"GBS",45.2,"in","'bir xonada o'tira olmasdi' — yopilgan fabrika animatsiyasi")
# ---------------- 4
g(212.2,214.5,"YearCard","1948 — bo'linish",tr="whip",year="1948",sub="BO'LINISH",bg="H3",bgss=348.5)
g(214.5,219.0,"Divide","Bino, dastgoh, ishchilar bo'linadi")
g(219.0,222.5,"Choose","'sen kim bilansan?'")
im(222.5,224.3,"aurach","left","'daryo' — Aurax daryosi",fit="cover")
v(224.3,226.0,"ZDF",636.6,"in","Puma — Rudolf Dassler fabrikasi")
g(226.0,232.1,"WordPuma","RUdolf DAssler → RUDA → PUMA")
g(232.1,235.7,"WordAdidas","ADI + DASsler → ADIDAS")
im(235.7,237.3,"adiboot","in","Adi Dassler butsa bilan")
v(237.3,238.4,"ZDF",924.45,"in","Hersogenaurax ko'chasi, eski suratga olish")
v(238.4,240.7,"ZDF",925.65,"in","'butun shaharga yoyildi' — adidas va Puma ko'rsatkichi")
v(240.7,241.9,"ZDF",928.75,"in","Shahar ko'chasi")
v(241.9,243.9,"ZDF",930.1,"in","Adolf Dassler fabrikasi")
v(243.9,246.0,"ZDF",938.6,"in","Puma fabrikasi")
g(246.0,250.0,"TownMap","Daryo shaharni ikkiga bo'ladi")
v(250.0,253.1,"WALK",322.0,"in","'do'konlar' — shahar do'konlari (bugun)")
g(253.1,257.2,"Forbidden","'do'stlashish, turmush qurish'")
v(257.2,259.4,"WALK",100.0,"in","'ko'chada uchrashganda' — shahar ko'chasi")
v(259.4,260.7,"TX",701.4,"in","'qaysi poyabzal' — Puma")
v(260.7,262.0,"TX",556.7,"in","'qaysi poyabzal' — adidas")
g(262.0,265.8,"Nickname","'egik bo'yinlar shahri'",bg="WALK",bgss=258.0)
# ---------------- 5
v(265.8,268.6,"F54",8.6,"in","'dunyo maydonlari' — 1954 final")
g(268.6,270.7,"YearCard","1954",tr="whip",year="1954",sub="JAHON CHEMPIONATI FINALI · BERN",bg="MIR",bgss=88.0)
v(270.7,272.9,"F54",48.2,"in","'jahon chempioni' — nemislar quvonchi")
v(272.9,275.3,"MIR",94.6,"in","'yomg'ir' — soyabonlar ostidagi maydon")
v(275.3,277.6,"ZDF",901.0,"in","'tishlari almashtiriladigan butsa'")
v(277.6,279.2,"MIR",102.0,"in","Finaldagi butsalar va maydon")
v(279.2,281.8,"F54",25.4,"in","'loyda mustahkamroq turdi' — o'yin")
v(281.8,283.2,"ZDF",649.0,"in","'Adini qahramon' — Adi final kuni")
im(283.2,284.6,"wm54","in","Adi va 1954-yil jamoasi",fit="cover")
im(284.6,287.0,"rudolf_poster","in","'Rudolfning ahvoli' — Rudolf portreti (tarixiy afisha)")
v(287.0,289.4,"ZDF",941.0,"in","Puma furgoni")
v(289.4,291.4,"PGO",5.65,"in","'Pumaning javobi' — Puma")
im(291.4,293.1,"panini","in","Pele, Mexico 70")
# ---------------- 6
g(293.1,295.0,"YearCard","1970",tr="whip",year="1970",sub="MEKSIKA · JAHON CHEMPIONATI",bg="G70",bgss=52.6)
v(295.0,296.8,"G70",28.2,"in","Pele, 1970")
im(296.8,298.3,"pele","in","'eng mashhur futbolchi' — Pele",fit="cover")
g(298.3,301.6,"Pact","'yashirincha kelishgan'",stage=1)
g(301.6,305.8,"PriceWar","'narx oshib, xonavayron bo'lamiz'")
g(305.8,308.1,"Pact","'va'dani buzdi'",stage=2)
v(308.1,309.6,"G70",179.4,"in","Braziliya–Peru, chorak final")
v(309.6,311.0,"G70",190.6,"in","Braziliya–Peru")
v(311.0,313.3,"G70",184.4,"in","Braziliya–Peru, tribuna")
v(313.3,315.6,"PEL",10.6,"in","'hakam tayyor' — markaziy doira")
v(315.6,318.4,"PEL",16.0,"in","'engashib ipini bog'ladi' — Pelening o'zi")
v(318.4,321.0,"PEL",21.0,"in","Pele ip bog'lamoqda",crop="300:200:130:125")
v(321.0,324.6,"PEL",26.5,"in","'Kamera yaqinlashdi'",crop="190:130:210:190")
g(324.6,329.4,"Money","'120 000 dollar'",bg="PEL",bgss=30.0)
v(329.4,332.1,"ZDF",1004.2,"in","'Adidasdagilar' — Adi Dassler davrasi")
# ---------------- 7
v(332.1,334.2,"GBS",41.2,"in","'payqamay qolgan edi'")
im(334.2,336.0,"poster","in","Ikki aka-uka, ikki brend — tarixiy afisha")
g(336.0,339.3,"Fifty","'ellik yil davomida'")
g(339.3,342.4,"Versus","'Aka ukasini, uka akasini'")
v(342.4,344.8,"CBS",98.0,"in","'yosh amerikalik' — Fil Nayt, yuguruvchi")
im(344.8,346.8,"runners","left","Fil Nayt (o'ngdan ikkinchi), 1958",fit="cover")
g(346.8,350.0,"Trunk","'mashinasining yukxonasida' — original illyustratsiya")
v(350.0,352.0,"CBS",240.4,"in","Nike logotipining ilk eskizi")
v(352.0,354.0,"CBS",271.6,"in","Nike, 1972")
im(354.0,355.6,"nikehq","left","'Bugun u katta' — Nike bosh ofisi",fit="cover")
v(355.6,357.0,"CBS",22.37,"in","Nike krossovkasi")
g(357.0,362.1,"Ranking","'bozorning toji'")
# ---------------- 8
g(362.1,364.4,"Ask","'yarashdimi?'",text="AKA-UKALAR YARASHDIMI?",sub="",tr="whip")
g(364.4,369.3,"Dates","Vafot sanalari")
im(369.3,371.4,"grave","in","Rudolf Dassler qabri")
v(371.4,373.0,"WALK",488.0,"left","'kichkina shahar' — Hersogenaurax cherkovi")
g(373.0,379.6,"GraveMap","'qabristonning ikki chetida'")
v(379.6,381.8,"H1",456.4,"out","'bir xonada' — o'sha kir yuvish xonasi")
v(381.8,384.2,"H3",262.4,"out","'bir dastgoh yonida'",bw=1)
g(384.2,386.5,"YearCard","2009",tr="whip",year="2009",sub="60 YILDAN KEYIN",bg="AP",bgss=39.0)
v(386.5,388.6,"AP",0.6,"in","Jamoalar maydonga chiqmoqda — asl o'yin")
v(388.6,390.6,"AP",98.4,"in","adidas–Puma o'yini")
v(390.6,393.0,"AP",38.0,"left","'aralash jamoalar'")
v(393.0,395.8,"AP",47.8,"in","adidas va Puma rahbarlari")
v(395.8,398.4,"AP",107.6,"in","'Shahar ahli' — tomoshabinlar")
im(398.4,401.7,"tandem","out","'ikki odam buni ko'rmadi'")
v(401.7,403.7,"RW",110.6,"in","adidas arxivi")
v(403.7,405.7,"PW",11.0,"in","Puma, Hersogenaurax")
v(405.7,407.9,"RW",130.4,"in","adidas to'plari")
im(407.9,410.1,"whatad","in","'yangilik o'ylab topish' — 1954-yilgi gazeta")
v(410.1,412.4,"ZDF",1042.0,"in","Poyabzal ishlab chiqarish")
g(412.4,414.1,"Ask","'narxi nima bo'ldi?'",text="NARXI NIMA BO'LDI?",sub="")
v(414.1,417.0,"RW",392.6,"in","'millionlab odam' — ommaviy yugurish, adidas")
v(417.0,420.0,"H1",297.0,"in","'iliq gap topolmadi' — oilaviy surat")
v(420.0,423.4,"ZDF",304.0,"in","'sizning ham oilangizda' — uy kinosi")
g(423.4,427.4,"Ask","Tomoshabinga savol",text="BITTA GAP UCHUN GAPLASHMAY YURGANLAR BORMI?",sub="",bg="ZDF",bgss=300.2)
g(427.4,431.5,"Ask","'eslaydimi?'",text="O'SHA GAP NIMA EDI?",sub="ular hozir ham eslaydimi?")
g(431.5,435.0,"Share","'unga yuboring'")
g(435.0,438.0,"Rip","'birinchi qadam' — surat qayta birlashadi",rev=1,label=IMG["tandem"][1])
g(438.0,450.0,"Credits","VIDEO MANBALARI")
S.sort(key=lambda s:s["t0"])
for a,b in zip(S,S[1:]): assert abs(a["t1"]-b["t0"])<.01,(a["t0"],a["t1"],b["t0"])
for i,s in enumerate(S): s["id"]=f"s{i:03d}"
used={s["src"] for s in S if s["kind"]=="video"}|{s["bg"] for s in S if s.get("bg")}
json.dump(dict(shots=S,sources={k:x for k,x in SRC.items() if k in used},images=IMG),open("storyboard.json","w"),ensure_ascii=False,indent=1)
vs=[s for s in S if s["kind"]=="video"]
print(len(S),"shots",len(vs),"video",sum(s["t1"]-s["t0"] for s in vs),"s video; unused",set(SRC)-used)
from collections import Counter
print(Counter(s["src"] for s in vs)); print("max",max((s["t1"]-s["t0"],s["src"]) for s in S))
