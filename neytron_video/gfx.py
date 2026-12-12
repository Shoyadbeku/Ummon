# Graphics generator (PIL). All text Uzbek Latin.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, os
W,H=1920,1080
F="/usr/share/fonts/opentype/inter/"
def font(w,s): return ImageFont.truetype(F+{"b":"Inter-Bold.otf","x":"Inter-ExtraBold.otf","s":"Inter-SemiBold.otf","r":"Inter-Regular.otf","m":"Inter-Medium.otf","k":"Inter-Black.otf"}[w],s)
NAVY=(10,22,48); AMBER=(245,166,35); WHITE=(255,255,255); RED=(214,40,40); GREEN=(40,170,90)
def blank(): return Image.new("RGBA",(W,H),(0,0,0,0))

def lower_third(name,title,fn,tag=None):
    im=blank(); d=ImageDraw.Draw(im)
    fn1,fn2=font("x",46),font("m",30)
    w=max(d.textlength(name,font=fn1),d.textlength(title,font=fn2))+80
    x,y=90,800
    d.rectangle([x,y,x+12,y+130],fill=AMBER)
    d.rectangle([x+12,y,x+12+w,y+74],fill=(255,255,255,245))
    d.rectangle([x+12,y+74,x+12+w,y+130],fill=NAVY+(235,))
    d.text((x+40,y+10),name,font=fn1,fill=NAVY)
    d.text((x+40,y+84),title,font=fn2,fill=WHITE)
    if tag:
        tf=font("b",24); tw=d.textlength(tag,font=tf)+30
        d.rectangle([x+12,y-44,x+12+tw,y-6],fill=AMBER); d.text((x+27,y-40),tag,font=tf,fill=NAVY)
    im.save(fn)

def tag(text,fn,color=AMBER):
    im=blank(); d=ImageDraw.Draw(im); tf=font("x",34)
    tw=d.textlength(text,font=tf)+50
    d.rectangle([90,80,90+tw,140],fill=color+(255,)); d.text((115,88),text,font=tf,fill=NAVY if color==AMBER else WHITE)
    im.save(fn)

def wrap(d,text,f,maxw):
    words=text.split(); lines=[]; cur=""
    for w_ in words:
        t=(cur+" "+w_).strip()
        if d.textlength(t,font=f)>maxw and cur: lines.append(cur); cur=w_
        else: cur=t
    lines.append(cur); return lines

def headline(text,fn,sub=None,size=78,box=True):
    im=blank(); d=ImageDraw.Draw(im); f=font("k",size)
    lines=wrap(d,text,f,1500); lh=size*1.18
    th=len(lines)*lh+(70 if sub else 0)
    y0=(H-th)/2
    if box:
        d.rectangle([0,y0-60,W,y0+th+50],fill=(6,14,32,190))
        d.rectangle([W/2-60,y0-40,W/2+60,y0-32],fill=AMBER)
    for i,l in enumerate(lines):
        tw=d.textlength(l,font=f); d.text(((W-tw)/2,y0+i*lh),l,font=f,fill=WHITE)
    if sub:
        sf=font("s",36); tw=d.textlength(sub,font=sf); d.text(((W-tw)/2,y0+len(lines)*lh+14),sub,font=sf,fill=AMBER)
    im.save(fn)

def big_word(text,fn,size=230):
    im=blank(); d=ImageDraw.Draw(im); f=font("k",size)
    tw=d.textlength(text,font=f); 
    d.text(((W-tw)/2,(H-size)/2-30),text,font=f,fill=WHITE,stroke_width=0)
    d.rectangle([(W-tw)/2,(H+size)/2+10,(W+tw)/2,(H+size)/2+24],fill=AMBER)
    im.save(fn)

def kicker(text,fn,sub=None):
    # big top-left kinetic text for hook
    im=blank(); d=ImageDraw.Draw(im); f=font("k",96)
    d.rectangle([90,700,90+d.textlength(text,font=f)+60,830],fill=AMBER+(255,))
    d.text((120,708),text,font=f,fill=NAVY)
    if sub:
        sf=font("b",44); d.rectangle([90,830,90+d.textlength(sub,font=sf)+60,900],fill=NAVY+(240,)); d.text((120,840),sub,font=sf,fill=WHITE)
    im.save(fn)

def date_card(day,month,fn,sub=""):
    im=Image.new("RGBA",(W,H),(6,14,32,255)); d=ImageDraw.Draw(im)
    for i in range(0,W,60): d.line([(i,0),(i,H)],fill=(20,36,70),width=1)
    for j in range(0,H,60): d.line([(0,j),(W,j)],fill=(20,36,70),width=1)
    cx,cy=W/2,H/2-40
    d.rounded_rectangle([cx-230,cy-260,cx+230,cy+230],30,fill=WHITE)
    d.rounded_rectangle([cx-230,cy-260,cx+230,cy-140],30,fill=RED); d.rectangle([cx-230,cy-170,cx+230,cy-140],fill=RED)
    mf=font("x",64); tw=d.textlength(month,font=mf); d.text((cx-tw/2,cy-243),month,font=mf,fill=WHITE)
    df=font("k",250); tw=d.textlength(day,font=df); d.text((cx-tw/2,cy-150),day,font=df,fill=NAVY)
    sf=font("b",48); tw=d.textlength(sub,font=sf); d.text((cx-tw/2,cy+270),sub,font=sf,fill=AMBER)
    im.save(fn)

def quote(text,who,fn):
    im=blank(); d=ImageDraw.Draw(im)
    d.rectangle([0,620,W,960],fill=(6,14,32,215)); d.rectangle([90,650,100,930],fill=AMBER)
    qf=font("x",64); lines=wrap(d,text,qf,1600)
    for i,l in enumerate(lines): d.text((130,660+i*78),l,font=qf,fill=WHITE)
    for j,l in enumerate(wrap(d,who,font("s",34),1650)): d.text((130,660+len(lines)*78+10+j*44),l,font=font("s",34),fill=AMBER)
    im.save(fn)

def credit_png(text,fn):
    im=blank(); d=ImageDraw.Draw(im); f=font("s",24)
    tw=d.textlength(text,font=f)
    d.rectangle([W-tw-70,H-78,W-40,H-40],fill=(0,0,0,150)); d.text((W-tw-55,H-75),text,font=f,fill=(235,235,235))
    im.save(fn)

# ---------- animated sequences (frame dirs) ----------
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3

def vote_counter(fn_dir,n=88):
    os.makedirs(fn_dir,exist_ok=True)
    for k in range(n):
        p=ease(k/35)
        im=blank(); d=ImageDraw.Draw(im)
        d.rectangle([0,0,W,H],fill=(6,14,32,200))
        d.text((W/2-d.textlength("KNESSET · ISHONCH OVOZI",font=font("b",42))/2,170),"KNESSET · ISHONCH OVOZI",font=font("b",42),fill=AMBER)
        for i,(lab,val,col,x) in enumerate([("YOQLAB",58,GREEN,W/2-420),("QARSHI",50,RED,W/2+420)]):
            v=round(val*p)
            f=font("k",260); s=str(v); tw=d.textlength(s,font=f)
            d.text((x-tw/2,300),s,font=f,fill=WHITE)
            lf=font("x",56); tw=d.textlength(lab,font=lf)
            d.rounded_rectangle([x-tw/2-30,620,x+tw/2+30,700],12,fill=col); d.text((x-tw/2,628),lab,font=lf,fill=WHITE)
            bw=int(600*v/120); d.rectangle([x-300,740,x-300+600,760],fill=(40,55,90)); d.rectangle([x-300,740,x-300+bw,760],fill=col)
        if k>45:
            a=int(255*ease((k-45)/12)); t="ISHONCH BILDIRILDI"; f=font("x",50); tw=d.textlength(t,font=f)
            d.text(((W-tw)/2,820),t,font=f,fill=(255,255,255,a))
        im.save(f"{fn_dir}/{k:04d}.png")

def hemicycle(fn_dir,n,mode):
    # 120 seats; mode 'all' -> show 61 majority line; 'arab' highlight external support
    os.makedirs(fn_dir,exist_ok=True)
    seats=[]; rows=[16,20,24,28,32]
    for r,cnt in enumerate(rows):
        R=260+r*62
        for i in range(cnt):
            a=math.pi*(1-i/(cnt-1)); seats.append((a,R))
    seats.sort(key=lambda s:-s[0])
    cx,cy=W/2,820
    # Order: coalition (approx 51 incl. UTJ, illustrative), external Arab support (approx 10), opposition rest
    COAL,ARAB=None,None
    for k in range(n):
        p=ease(k/30)
        im=blank(); d=ImageDraw.Draw(im); d.rectangle([0,0,W,H],fill=(6,14,32,215))
        title="KNESSET: 120 O‘RIN" if mode=="all" else "TASHQI QO‘LLAB-QUVVATLASH"
        tf=font("x",54); d.text((W/2-d.textlength(title,font=tf)/2,110),title,font=tf,fill=WHITE)
        shown=int(120*p)
        for idx,(a,R) in enumerate(seats[:shown]):
            x=cx+R*math.cos(a); y=cy-R*math.sin(a)
            col=(70,85,120)
            if mode=="arab": col=(70,85,120)
            d.ellipse([x-16,y-16,x+16,y+16],fill=col)
        # majority line
        d.line([(cx,cy-620),(cx,cy+10)],fill=AMBER,width=5)
        lf=font("b",36); d.text((cx+16,cy-640),"61 = KO‘PCHILIK",font=lf,fill=AMBER)
        if mode=="all":
            if k>35:
                a_=int(255*ease((k-35)/12)); t="Yangi hukumat 61 o‘ringa ega emas"
                f=font("s",44); d.text(((W-d.textlength(t,font=f))/2,900),t,font=f,fill=(255,255,255,a_))
        else:
            t="Koalitsiyadan tashqaridagi arab deputatlari tayanchi"; f=font("s",44)
            d.text(((W-d.textlength(t,font=f))/2,900),t,font=f,fill=WHITE)
            pulse=0.5+0.5*math.sin(k/4)
            for (a,R) in seats[:shown]:
                if a<math.pi*0.18 and R<450:  # illustrative highlight block
                    x=cx+R*math.cos(a); y=cy-R*math.sin(a)
                    d.ellipse([x-16,y-16,x+16,y+16],fill=(int(245*pulse+60*(1-pulse)),int(166*pulse+80*(1-pulse)),35))
        d.text((90,1000),"Sxematik tasvir",font=font("r",26),fill=(180,190,210))
        im.save(f"{fn_dir}/{k:04d}.png")

def stat(fn_dir,n,num,label,src):
    os.makedirs(fn_dir,exist_ok=True)
    for k in range(n):
        p=ease(k/40); im=blank(); d=ImageDraw.Draw(im); d.rectangle([0,0,W,H],fill=(6,14,32,190))
        v=int(num*p); s=f"{v:,}".replace(","," ")+"+"
        f=font("k",250); tw=d.textlength(s,font=f); d.text(((W-tw)/2,280),s,font=f,fill=WHITE)
        d.rectangle([W/2-80,590,W/2+80,600],fill=AMBER)
        lf=font("x",60); 
        for i,l in enumerate(wrap(d,label,lf,1500)): d.text(((W-d.textlength(l,font=lf))/2,630+i*74),l,font=lf,fill=WHITE)
        sf=font("m",30); d.text(((W-d.textlength(src,font=sf))/2,900),src,font=sf,fill=(200,205,220))
        im.save(f"{fn_dir}/{k:04d}.png")

def timeline(fn_dir,n):
    os.makedirs(fn_dir,exist_ok=True)
    ev=[("1996–1999","1-muddat"),("2009–2021","12 yil uzluksiz"),("2021","Hokimiyatdan ketdi"),("2022","Qaytib keldi"),("2026","Yana ketdi")]
    for k in range(n):
        im=blank(); d=ImageDraw.Draw(im); d.rectangle([0,0,W,H],fill=(6,14,32,225))
        tf=font("x",56); t="NETANYAHU: HOKIMIYAT YO‘LI"; d.text(((W-d.textlength(t,font=tf))/2,150),t,font=tf,fill=WHITE)
        p=ease(k/60); x0,x1,y=200,W-200,560
        d.line([(x0,y),(x0+(x1-x0)*p,y)],fill=(90,105,140),width=8)
        for i,(yr,lab) in enumerate(ev):
            x=x0+(x1-x0)*i/(len(ev)-1)
            appear=k-(i*14)
            if appear<0: continue
            a=int(255*ease(appear/10)); col=AMBER if i in (2,4) else WHITE
            d.ellipse([x-22,y-22,x+22,y+22],fill=col)
            yf=font("x",46); d.text((x-d.textlength(yr,font=yf)/2,y-110),yr,font=yf,fill=col[:3]+(a,))
            lf=font("s",34)
            for j,l in enumerate(wrap(d,lab,lf,300)): d.text((x-d.textlength(l,font=lf)/2,y+50+j*42),l,font=lf,fill=(230,230,240,a))
        im.save(f"{fn_dir}/{k:04d}.png")

def three_points(fn_dir,n):
    os.makedirs(fn_dir,exist_ok=True)
    pts=[("1","Hukumat mo‘rt","61 o‘rin yo‘q"),("2","Va’dalar katta","G‘aza, 7-oktabr tergovi"),("3","Muxolifat kuchli","Netanyahu kurashni davom ettiradi")]
    for k in range(n):
        im=blank(); d=ImageDraw.Draw(im); d.rectangle([0,0,W,H],fill=(6,14,32,215))
        tf=font("x",56); t="XULOSA"; d.text(((W-d.textlength(t,font=tf))/2,140),t,font=tf,fill=AMBER)
        for i,(nm,h,s) in enumerate(pts):
            ap=k-i*20
            if ap<0: continue
            e=ease(ap/12); x=170+i*540; y=330+int(60*(1-e))
            d.rounded_rectangle([x,y,x+500,y+460],24,fill=(18,34,70,int(255*e)))
            d.text((x+40,y+30),nm,font=font("k",120),fill=AMBER[:3]+(int(255*e),))
            for j,l in enumerate(wrap(d,h,font("x",52),430)): d.text((x+40,y+200+j*62),l,font=font("x",52),fill=(255,255,255,int(255*e)))
            for j,l in enumerate(wrap(d,s,font("m",32),430)): d.text((x+40,y+340+j*40),l,font=font("m",32),fill=(200,210,230,int(255*e)))
        im.save(f"{fn_dir}/{k:04d}.png")

if __name__=="__main__":
    g="gfx/"
    lower_third("Gadi Ayzenkot","Isroilning yangi bosh vaziri",g+"lt_eisenkot_pm.png")
    lower_third("Benjamin Netanyahu","Isroil bosh vaziri (1996–1999, 2009–2021, 2022–2026)",g+"lt_netanyahu.png")
    lower_third("Isaak Gersog","Isroil Prezidenti",g+"lt_herzog.png",tag="8-NOYABR 2026")
    lower_third("Gadi Ayzenkot","Isroil armiyasi Bosh shtab boshlig‘i (2015–2019)",g+"lt_eisenkot_idf.png",tag="ARXIV · 2015")
    lower_third("“Yashar!” partiyasi","Rahbari — Gadi Ayzenkot",g+"lt_yashar.png")
    lower_third("Birlashgan Tavrot yahudiyligi","Ultra-ortodoks partiya Ayzenkot tomonga o‘tdi",g+"lt_utj.png",tag="9-DEKABR")
    lower_third("Gal Ayzenkot","Gadi Ayzenkotning o‘g‘li. G‘azada halok bo‘lgan",g+"lt_gal.png",tag="ARXIV · DEKABR 2023")
    lower_third("Matan Kaxana","Knesset spikeri",g+"lt_kahana.png",tag="10-DEKABR 2026")
    lower_third("Naftali Bennet","Isroilning sobiq bosh vaziri",g+"lt_bennett.png")
    lower_third("Xon Yunus, G‘aza sektori","Mahalliy aholi",g+"lt_khanyounis.png")
    lower_third("Donald Tramp","AQSh Prezidenti",g+"lt_trump.png",tag="ARXIV · SENTABR 2025")
    lower_third("Xalqaro jinoyat sudi","Gaaga, Niderlandiya",g+"lt_icc.png",tag="ORDER · NOYABR 2024")
    lower_third("Urush kabineti","Ayzenkot 2024-yil iyunida kabinetdan chiqdi",g+"lt_warcab.png",tag="ARXIV")
    tag("10-DEKABR 2026",g+"tag_dec10.png"); tag("27-OKTABR 2026 · SAYLOV",g+"tag_oct27.png")
    tag("6-DEKABR · KOALITSIYA E’LON QILINDI",g+"tag_dec6.png"); tag("ARXIV · OKTABR 2025 · SULH",g+"tag_oct2025.png")
    tag("ISROILNING 38-HUKUMATI",g+"tag_gov38.png"); tag("TEL-AVIV · SAYLOVDAN KEYIN",g+"tag_telaviv.png")
    tag("AHOLI PUNKTLARI",g+"tag_settle.png"); tag("G‘AZA SEKTORI",g+"tag_gaza.png")
    kicker("18+ YIL HOKIMIYATDA",g+"k_18.png","30 yil ichida")
    kicker("YANA KETDI",g+"k_left.png","10-dekabr 2026")
    kicker("YANGI BOSH VAZIR",g+"k_new.png","O‘g‘lini G‘azada yo‘qotgan sobiq general")
    headline("Netanyahusiz Isroil G‘azadagi urushni to‘xtatadimi?",g+"h_question.png")
    headline("Qanday sodir bo‘ldi?",g+"h_how.png",sub="Voqealar xronologiyasi")
    headline("Gadi Ayzenkot kim?",g+"h_who.png")
    headline("Netanyahu: taslim bo‘lmaydi",g+"h_netanyahu.png")
    headline("Asosiy savol",g+"h_main.png")
    headline("Ayzenkot nima va’da qilmoqda?",g+"h_promise.png")
    headline("Fikrlar ikkiga bo‘lingan",g+"h_split.png",size=70)
    headline("Sizningcha, Netanyahusiz Isroil G‘azaga tinchlik olib keladimi yoki o‘zgarish faqat nomdami?",g+"h_final.png",size=62)
    headline("Fikringizni izohlarda yozing",g+"h_end.png",sub="Dunyo voqealarining sodda va xolis tahlili — kanalga obuna bo‘ling",size=74)
    headline("Hammasi siz kutgandek oddiy emas",g+"h_stay.png",size=70,sub="Oxirigacha qoling")
    big_word("G‘AZA",g+"bw_gaza.png")
    date_card("9","DEKABR",g+"date_dec9.png","Hal qiluvchi lahza")
    quote("«Yovuz, so‘lchi va xavfli hukumat»","— Netanyahu yangi hukumat haqida, Knessetdagi nutqi",g+"q_netanyahu.png")
    quote("«Dahiya doktrinasi» (2008)","Dushman hududiga katta kuch bilan zarba berishni ko‘zda tutuvchi harbiy yondashuv. Ayzenkot uning mualliflaridan biri sanaladi",g+"q_dahiya.png")
    quote("7-oktabr xatolari bo‘yicha mustaqil davlat komissiyasi","— Ayzenkotning va’dasi",g+"q_commission.png")
    quote("AQShning G‘aza rejasi bilan hamkorlik","— Ayzenkotning va’dasi",g+"q_usplan.png")
    quote("77 yosh · Isroil tarixidagi eng uzoq hukmronlik qilgan bosh vazir","Benjamin Netanyahu",g+"q_77.png")
    quote("Trampning 20 bandlik rejasi","2025-yil oktabridan beri AQSh vositachiligidagi sulh",g+"q_20pt.png")
    quote("Mo‘rt hukumat","Tahlilchilar bahosi",g+"q_fragile.png")
    vote_counter(g+"vote",88)
    hemicycle(g+"hemi_all",160,"all"); hemicycle(g+"hemi_arab",100,"arab")
    stat(g+"stat1",170,70800,"kishi urush davomida halok bo‘lgan","Manba: G‘aza sog‘liqni saqlash idoralari")
    stat(g+"stat2",140,1700,"kishi sulh e’lon qilinganidan keyin halok bo‘lgan","Manba: G‘aza sog‘liqni saqlash idoralari")
    timeline(g+"timeline",296)
    three_points(g+"points",168)
    print("gfx done")
