import subprocess, os, sys, json
FPS=25; END=299.6
C={"AP_vote":"_Q139cZLXy0","FORBES":"85he9z7-bP4","ITV":"jpBNp_ESP04","AFP":"crdjlFCUPF4","EURO":"wn2X5qES5jM","AP_elec":"kY12_9JSacM",
"APA_fun":"UMFHr15eDTM","APA_rally":"7mLTkmNR9eM","IDF":"K7UbqR_7pHM","AP_drone":"Pl1jiFgot5o","GUA_drone":"bU-_wIkRbR4","CBS_icc":"csPJsqdT0wc",
"WSJ":"FjNuvl2g8IE","BBC":"VOqfcEzednc","CNBC":"t5fdYxxuDT4","QN":"atJUK2C2us8","APA_gaza":"aNH3Ms0el_s","GUA_react":"Z_0bBTjCcTk"}
CR={"AP_vote":"VIDEO: Associated Press / YouTube","FORBES":"VIDEO: Forbes Breaking News / YouTube","ITV":"VIDEO: ITV News / YouTube","AFP":"VIDEO: AFP News Agency / YouTube",
"EURO":"VIDEO: euronews / YouTube","AP_elec":"VIDEO: Associated Press / YouTube","APA_fun":"ARCHIVE: AP Archive / YouTube","APA_rally":"VIDEO: AP Archive / YouTube",
"IDF":"ARCHIVE: Israel Defense Forces / YouTube","AP_drone":"VIDEO: Associated Press / YouTube","GUA_drone":"VIDEO: The Guardian / YouTube","CBS_icc":"VIDEO: CBS News / YouTube",
"WSJ":"VIDEO: WSJ News / YouTube","BBC":"VIDEO: BBC News / YouTube","CNBC":"VIDEO: CNBC-TV18 / YouTube","QN":"VIDEO: Qnews / YouTube","APA_gaza":"ARCHIVE: AP Archive / YouTube","GUA_react":"VIDEO: The Guardian / YouTube"}
# (start, src, ss, flags, overlays[(file, delay, kind)], nat)
S=[
(0.0,"AP_elec",81.0,"",[("k_18.png",0.15,"pop")],0.06),
(3.4,"WSJ",140.0,"",[],0.0),
(5.6,"ITV",50.0,"",[],0.0),
(7.5,"FORBES",72.0,"top",[("k_left.png",0.2,"pop")],0.08),
(12.7,"AP_vote",54.0,"",[("k_new.png",0.3,"pop")],0.08),
(17.7,"AP_drone",6.0,"",[("h_question.png",2.4,"fade")],0.0),
(23.2,"AFP",9.0,"",[],0.0),
(27.0,"GUA_drone",21.0,"",[],0.0),
(31.4,"ITV",8.0,"top",[("h_stay.png",0.2,"fade")],0.1),
(35.1,"ITV",16.8,"blur",[("h_how.png",0.0,"fade")],0.0),
(37.9,"AP_elec",10.0,"",[("tag_oct27.png",0.1,"lt")],0.05),
(41.0,"APA_rally",20.0,"",[],0.05),
(43.5,"AP_elec",120.0,"",[],0.0),
(46.0,"AFP",0.5,"",[("lt_herzog.png",0.4,"lt")],0.0),
(51.0,"APA_rally",146.0,"",[("tag_dec6.png",0.2,"lt")],0.06),
(57.0,"G:date_dec9.png",0,"",[],0.0),
(59.6,"ITV",76.0,"",[("lt_utj.png",0.3,"lt")],0.0),
(63.3,"EURO",6.0,"",[],0.0),
(66.9,"AP_vote",0.0,"",[("lt_kahana.png",0.3,"lt")],0.08),
(71.6,"AP_vote",12.0,"blur",[("vote",0.0,"seq")],0.0),
(74.1,"FORBES",0.0,"top",[],0.38),
(79.3,"AP_vote",24.0,"",[],0.15),
(81.0,"AP_vote",27.0,"",[("lt_eisenkot_pm.png",0.8,"lt")],0.12),
(86.1,"ITV",203.0,"top",[("tag_gov38.png",0.1,"lt")],0.0),
(88.3,"ITV",33.6,"blur",[("hemi_all",0.0,"seq")],0.0),
(94.7,"ITV",36.0,"blur",[("hemi_arab",0.0,"seq")],0.0),
(98.6,"ITV",37.0,"",[("q_fragile.png",0.3,"fade")],0.0),
(102.4,"IDF",24.0,"blur",[("h_who.png",0.0,"fade")],0.0),
(104.1,"IDF",0.0,"",[("lt_eisenkot_idf.png",0.3,"lt")],0.0),
(106.9,"APA_rally",64.0,"",[("lt_yashar.png",0.2,"lt")],0.0),
(108.5,"BBC",289.0,"top",[],0.0),
(112.3,"APA_fun",0.0,"",[("lt_gal.png",0.4,"lt")],0.05),
(117.5,"APA_fun",112.0,"",[],0.0),
(122.0,"CBS_icc",57.6,"top2",[("lt_warcab.png",0.4,"lt")],0.0),
(128.2,"IDF",33.0,"top",[],0.0),
(131.6,"BBC",136.0,"top",[("q_dahiya.png",0.3,"fade")],0.0),
(136.0,"AP_drone",15.0,"",[],0.0),
(140.0,"IDF",40.0,"top",[],0.0),
(144.3,"CNBC",51.0,"blur",[("h_netanyahu.png",0.0,"fade")],0.0),
(146.4,"CNBC",102.0,"top2",[("q_77.png",0.3,"fade")],0.0),
(151.4,"CNBC",300.0,"blur",[("timeline",0.0,"seq")],0.0),
(163.2,"CNBC",1840.0,"top2",[],0.0),
(166.0,"CNBC",1600.0,"top2",[],0.0),
(170.0,"CNBC",1280.0,"top2",[("q_netanyahu.png",0.4,"fade")],0.0),
(176.3,"EURO",48.0,"",[],0.0),
(180.5,"CBS_icc",51.0,"top2",[("lt_icc.png",0.3,"lt")],0.0),
(183.8,"CBS_icc",67.0,"top2",[],0.0),
(187.2,"AP_drone",40.0,"blur",[("h_main.png",0.0,"fade")],0.0),
(189.3,"AP_drone",45.0,"",[("bw_gaza.png",0.0,"fade")],0.0),
(190.6,"APA_gaza",0.0,"top",[("tag_oct2025.png",0.2,"lt")],0.12),
(196.2,"WSJ",10.0,"",[("lt_trump.png",0.3,"lt")],0.0),
(200.1,"GUA_drone",60.0,"",[("tag_gaza.png",0.2,"lt")],0.0),
(206.1,"AP_drone",24.0,"blur",[("stat1",0.0,"seq")],0.0),
(213.1,"GUA_drone",69.0,"blur",[("stat2",0.0,"seq")],0.0),
(218.6,"BBC",59.5,"blur",[("h_promise.png",0.0,"fade")],0.0),
(220.1,"BBC",59.5,"top",[("q_usplan.png",0.3,"fade")],0.0),
(224.1,"GUA_react",60.0,"top",[("q_commission.png",0.3,"fade")],0.0),
(230.2,"QN",221.0,"top2",[],0.0),
(233.6,"ITV",67.5,"blur",[("q_settle.png",0.2,"fade")],0.0),
(238.4,"GUA_react",0.0,"top",[("tag_telaviv.png",0.1,"lt"),("h_split.png",1.5,"fade")],0.1),
(245.5,"AP_drone",30.0,"",[],0.0),
(254.0,"QN",185.0,"top2",[("lt_bennett.png",0.3,"lt")],0.0),
(262.5,"GUA_react",81.0,"top",[("lt_khanyounis.png",0.3,"lt")],0.0),
(269.3,"GUA_react",102.0,"top",[],0.0),
(273.5,"ITV",33.6,"",[],0.0),
(279.6,"ITV",16.8,"blur",[("points",0.0,"seq")],0.0),
(286.3,"AP_vote",54.0,"blur",[("h_final.png",0.0,"fade")],0.0),
(293.0,"AP_drone",0.0,"blur",[("h_end.png",0.0,"fade")],0.0),
]
FONT="/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
def frames(t): return round(t*FPS)
def esc(s): return s.replace(":","\\:").replace("'","\\'")
def build(i):
    t0,src,ss,fl,ov,nat=S[i]; t1=S[i+1][0] if i+1<len(S) else END
    N=frames(t1)-frames(t0); D=N/FPS; out=f"seg/{i:03d}.mp4"
    if os.path.exists(out) and "--force" not in sys.argv: return out
    args=["ffmpeg","-loglevel","error","-y"]
    if src.startswith("G:"):
        args+=["-loop","1","-framerate",str(FPS),"-i","gfx/"+src[2:]]
        base="[0:v]scale=2016:1134,crop=1920:1080:x='(iw-ow)/2*(1-t/%f)':y='(ih-oh)/2*(1-t/%f)',format=yuv420p[b0]"%(D*1.2,D*1.2)
    else:
        args+=["-ss",str(ss),"-i",f"clips/{C[src]}.mp4"]
        z={"top":1.22,"top2":1.38}.get(fl,1.08)
        W2,H2=int(1920*z)//2*2,int(1080*z)//2*2
        y="(ih-oh)*0.12" if fl=="top" else "(ih-oh)*0.02" if fl=="top2" else "(ih-oh)*(0.5+0.4*(t/%f-0.5))"%D
        base=f"[0:v]fps={FPS},scale={W2}:{H2}:flags=lanczos,setsar=1,crop=1920:1080:x='(iw-ow)*(0.5+0.35*(t/{D}-0.5))':y='{y}',eq=contrast=1.06:saturation=1.06:brightness=-0.01"
        if fl=="blur": base+=",gblur=sigma=22,eq=brightness=-0.12:saturation=0.7"
        base+=",vignette=PI/5"
        base+=f",drawtext=fontfile={FONT}:text='{esc(CR[src])}':fontsize=24:fontcolor=white@0.92:box=1:boxcolor=black@0.55:boxborderw=10:x=w-tw-50:y=h-th-46"
        base+=",format=yuv420p[b0]"
    fc=[base]; cur="b0"; idx=1
    for (f,dl,kind) in ov:
        if kind=="seq":
            args+=["-framerate",str(FPS),"-i",f"gfx/{f}/%04d.png"]
            fc.append(f"[{idx}:v]setpts=PTS+{dl}/TB[o{idx}]")
            fc.append(f"[{cur}][o{idx}]overlay=0:0:eof_action=repeat:format=auto[c{idx}]")
        else:
            args+=["-loop","1","-framerate",str(FPS),"-i",f"gfx/{f}"]
            if kind=="lt":
                fc.append(f"[{idx}:v]format=rgba,fade=t=in:st={dl}:d=0.25:alpha=1,fade=t=out:st={max(dl+0.5,D-0.35)}:d=0.3:alpha=1[o{idx}]")
                fc.append(f"[{cur}][o{idx}]overlay=x='if(lt(t,{dl}),-400,if(lt(t,{dl+0.45}),-400+400*(1-pow(1-(t-{dl})/0.45,3)),0))':y=0:format=auto[c{idx}]")
            elif kind=="pop":
                fc.append(f"[{idx}:v]format=rgba,fade=t=in:st={dl}:d=0.15:alpha=1,fade=t=out:st={max(dl+0.5,D-0.3)}:d=0.25:alpha=1[o{idx}]")
                fc.append(f"[{cur}][o{idx}]overlay=x='if(lt(t,{dl}),-900,if(lt(t,{dl+0.3}),-900+900*(1-pow(1-(t-{dl})/0.3,3)),0))':y=0:format=auto[c{idx}]")
            else:
                fc.append(f"[{idx}:v]format=rgba,fade=t=in:st={dl}:d=0.35:alpha=1[o{idx}]")
                fc.append(f"[{cur}][o{idx}]overlay=0:0:format=auto[c{idx}]")
        cur=f"c{idx}"; idx+=1
    fc.append(f"[{cur}]format=yuv420p,setsar=1[v]")
    args+=["-filter_complex",";".join(fc),"-map","[v]","-frames:v",str(N),"-r",str(FPS),"-c:v","libx264","-preset","medium","-crf","16","-pix_fmt","yuv420p","-g","50","-an",out]
    r=subprocess.run(args,capture_output=True,text=True)
    if r.returncode: print("FAIL",i,r.stderr[-1500:]); return None
    return out
if __name__=="__main__":
    from concurrent.futures import ThreadPoolExecutor
    only=[int(a) for a in sys.argv[1:] if a.isdigit()]
    ids=only or range(len(S))
    with ThreadPoolExecutor(4) as ex: res=list(ex.map(build,ids))
    print("built",sum(1 for r in res if r),"of",len(res))
    json.dump([[s[0],(S[i+1][0] if i+1<len(S) else END),s[1],s[2],s[5]] for i,s in enumerate(S)],open("shots.json","w"))
