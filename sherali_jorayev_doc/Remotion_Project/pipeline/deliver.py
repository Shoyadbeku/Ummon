import json, csv
sb=json.load(open('storyboard.json')); S=sb['shots']; SRC=sb['sources']; IMG=sb['images']
meta=json.load(open('img/meta.json'))
out='/home/user/Ummon/sherali_jorayev_doc/'
rows=[l.rstrip('\n').split('\t') for l in open('script.tsv',encoding='utf-8') if l.strip()]
def said(t0,t1):
    return ' '.join(r[2] for r in rows if float(r[0])<t1-0.2 and float(r[1])>t0+0.2)
def tc(x): return f"{int(x//60):02d}:{x%60:05.2f}"
# Storyboard.csv
with open(out+'Storyboard.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['shot','start','end','duration_s','type','source','source_timestamp','camera_move','why_this_visual','on_screen_label','narration'])
    for s in S:
        w.writerow([s['id'],tc(s['t0']),tc(s['t1']),round(s['t1']-s['t0'],2),s['kind'],
            (f"YouTube {s['src']}" if s['kind']=='video' else s['src']),
            (tc(s['ss']) if s['kind']=='video' else ''), s.get('fx',''), s['why'], s['label'], said(s['t0'],s['t1'])])
# YouTube_Footage_Sources.csv
with open(out+'YouTube_Footage_Sources.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['youtube_url','channel','video_title','original_timestamp','final_video_timestamp','duration_s','authenticity','license_fair_use','download_method','on_screen_label'])
    for s in S:
        vid = s['src'] if s['kind']=='video' else (s.get('props',{}).get('bg') if s['kind']=='graphic' else None)
        if not vid: continue
        ss = s['ss'] if s['kind']=='video' else s['props'].get('bgss',30.0)
        ch,title=SRC[vid]
        auth = "Kadr ko'zdan kechirildi: hofizning o'zi yoki uning konserti/davrasi (sahna, tinglovchilar)" if s['kind']=='video' else "Grafika foni sifatida xiralashtirilgan"
        w.writerow([f"https://www.youtube.com/watch?v={vid}",ch,title,tc(ss),f"{tc(s['t0'])}-{tc(s['t1'])}",round(s['t1']-s['t0'],2),auth,
            "Huquq egasidan litsenziya yo'q; Fair Use da'vosi — qisqa, sharhlovchi/hujjatli foydalanish, kafolat emas (Fair_Use_Assessment.md)",
            "snapyt.app (YouTube havolasi joylanib, video-only MP4 yuklab olindi)", s['label'] or "(fon, yorliqsiz)"])
# Authentic_Media_Sources.csv
with open(out+'Authentic_Media_Sources.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['person_or_event','source_url','media_type','authenticity_evidence','license_or_right','used_at'])
    used={}
    for s in S:
        if s['kind'] in('video','image'): used.setdefault((s['kind'],s['src']),[]).append(f"{tc(s['t0'])}-{tc(s['t1'])}")
    for (k,src),ts in used.items():
        if k=='video':
            ch,title=SRC[src]
            w.writerow([title,f"https://www.youtube.com/watch?v={src}",'video (YouTube)',f"Kanal: {ch}; kadrlar ko'rib chiqildi, sarlavha va mazmun mos",'Litsenziyasiz; Fair Use bahosi','; '.join(ts)])
        else:
            m=meta[src]
            w.writerow([src,m['page'],'rasm (Wikimedia Commons)',m['file'],m['license'],'; '.join(ts)])
    w.writerow(['Xarita (Markaziy Osiyo chegaralari)','https://www.naturalearthdata.com/','vektor xarita','Natural Earth ne_50m_admin_0_countries','Public domain','01:09.90-01:14.40'])
# YouTube description
with open(out+'YouTube_Description_Sources.txt','w',encoding='utf-8') as f:
    f.write("VIDEO MANBALARI / FOOTAGE SOURCES\n\n")
    for vid,(ch,title) in SRC.items():
        f.write(f"• {title} — {ch}\n  https://www.youtube.com/watch?v={vid}\n")
    f.write("\nRASMLAR (Wikimedia Commons)\n")
    for k,(p,lab) in IMG.items():
        if k in meta and k not in ('navoiy','nizomiy','elyurt'):
            f.write(f"• {meta[k]['file'][5:]} — {meta[k]['license']}\n  {meta[k]['page']}\n")
    f.write("\nXarita: Natural Earth (public domain). Fon musiqasi va tovush effektlari: original sintez.\n")
    f.write("\nUshbu video hujjatli-sharhlovchi maqsadda tayyorlangan; barcha video parchalarning mualliflik huquqi o'z egalariga tegishli.\n")
print('ok')
