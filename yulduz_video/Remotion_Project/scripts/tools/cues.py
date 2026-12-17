import json, re
W = "/tmp/yulduz_work/work/"
raw = json.load(open(W + "transcript.json"))
cor = [l.rstrip("\n").split("|", 1)[1] for l in open(W + "corrected.txt", encoding="utf-8")]
assert len(raw) == len(cor)
words_all = []
for seg, text in zip(raw, cor):
    ww = [w for w in seg["words"] if w["w"].strip()]
    toks = text.split()
    if not ww:
        ww = [{"w": text, "s": seg["start"], "e": seg["end"]}]
    # cumulative char fractions of whisper words -> time interpolation
    wl = [max(1, len(w["w"].strip())) for w in ww]; tot = sum(wl)
    edges = []; acc = 0
    for w, L in zip(ww, wl):
        edges.append((acc / tot, w["s"])); acc += L; edges.append((acc / tot, w["e"]))
    def t_at(fr):
        for (f0, t0), (f1, t1) in zip(edges, edges[1:]):
            if f0 <= fr <= f1: return t0 if f1 == f0 else t0 + (t1 - t0) * (fr - f0) / (f1 - f0)
        return edges[-1][1]
    if len(toks) == len(ww):
        times = [(w["s"], w["e"]) for w in ww]
    else:
        tl = [len(t) for t in toks]; T = sum(tl); a = 0; times = []
        for L in tl:
            times.append((t_at(a / T), t_at((a + L) / T))); a += L
    for tok, (s, e) in zip(toks, times):
        words_all.append({"w": tok, "s": round(s, 3), "e": round(e, 3), "seg_end": False})
    words_all[-1]["seg_end"] = True
    words_all[-1]["punct"] = bool(re.search(r"[.!?:»]$", toks[-1])) if toks else False
# build cues: break at sentence ends / long pauses / length
cues = []; cur = []
def flush():
    if cur: cues.append({"start": cur[0]["s"], "end": cur[-1]["e"], "words": [{"w": w["w"], "s": w["s"], "e": w["e"]} for w in cur]})
for i, w in enumerate(words_all):
    cur.append(w)
    chars = sum(len(x["w"]) + 1 for x in cur)
    nxt = words_all[i + 1] if i + 1 < len(words_all) else None
    gap = (nxt["s"] - w["e"]) if nxt else 9
    end_sent = bool(re.search(r"[.!?]$|:$", w["w"]))
    if nxt is None or gap > 0.6 or (end_sent and chars > 20) or chars > 62 or (w["seg_end"] and chars > 38 and re.search(r"[,;—]$", w["w"])):
        flush(); cur = []
# keep cue on screen until next cue (max +0.5s)
for a, b in zip(cues, cues[1:]):
    a["end"] = round(min(b["start"] - 0.02, a["end"] + 0.5), 3)
cues[-1]["end"] = round(cues[-1]["end"] + 0.8, 3)
json.dump(cues, open(W + "cues.json", "w"), ensure_ascii=False)
def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}".replace(",1000", ",999")
with open("/home/user/Ummon/yulduz_video/Subtitles.srt", "w", encoding="utf-8") as f:
    for i, c in enumerate(cues, 1):
        f.write(f"{i}\n{ts(c['start'])} --> {ts(c['end'])}\n{' '.join(w['w'] for w in c['words'])}\n\n")
print(len(cues), "cues; max chars", max(len(' '.join(w['w'] for w in c['words'])) for c in cues))
