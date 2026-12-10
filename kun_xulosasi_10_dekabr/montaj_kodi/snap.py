import sys,re,json,subprocess,os,html,time,urllib.parse
D="/tmp/claude-0/s/833341996307/scratchpad/clips"
AJ="https://www.snapyt.app/wp-admin/admin-ajax.php"
def dl(vid):
    out=f"{D}/{vid}.mp4"
    if os.path.exists(out) and os.path.getsize(out)>100000: return "exists"
    jar=f"{D}/{vid}.cj"; C=["curl","-s","-c",jar,"-b",jar,"-A","Mozilla/5.0","-H","Referer: https://www.snapyt.app/"]
    n=json.loads(subprocess.check_output(C+[AJ,"-d","action=vd_fresh_nonce"]))["data"]["nonce"]
    r=json.loads(subprocess.check_output(C+[AJ,"--data-urlencode","action=process_video_url","--data-urlencode",f"video_url=https://www.youtube.com/watch?v={vid}","--data-urlencode",f"security={n}"]))
    if not r.get("success"): return f"fail {r}"
    p=subprocess.check_output(C+[r["data"]["redirect"]]).decode()
    links={m.group(2):html.unescape(m.group(1)) for m in re.finditer(r'data-force="([^"]+tg=(\d+))"',p)}
    for tg in ["137","136","22","135","18"]:
        if tg in links:
            subprocess.run(C+["-L","--max-time","900","-o",out,links[tg]])
            if os.path.getsize(out)>100000: return f"ok tg{tg}"
    return f"nolink {list(links)}"
for v in sys.argv[1:]:
    try: print(v,dl(v),flush=True)
    except Exception as e: print(v,"ERR",e,flush=True)
