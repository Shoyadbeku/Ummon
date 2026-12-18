"""Ovozni so'zma-so'z transkripsiya qilish, matn bilan moslashtirish va voqealar vaqtini topish."""
import hashlib
import json
import os
import re
import subprocess

import numpy as np
from rapidfuzz import fuzz

APOS = "'ʻʼ’‘`´"


CYR = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюяўқғҳәөүұңіһ",
               ["a", "b", "v", "g", "d", "e", "yo", "j", "z", "i", "y", "k", "l", "m", "n", "o", "p", "r", "s", "t",
                "u", "f", "x", "ts", "ch", "sh", "sh", "", "i", "", "e", "yu", "ya", "o", "q", "g", "h", "a", "o",
                "u", "u", "ng", "i", "h"]))
LAT = str.maketrans({"ı": "i", "ş": "sh", "ç": "ch", "ğ": "g", "ə": "a", "ö": "o", "ü": "u", "ā": "a"})


def translit(w):
    return "".join(CYR.get(ch, ch) for ch in w.lower()).translate(LAT)


def norm(w):
    w = translit(w)
    for a in APOS:
        w = w.replace(a, "")
    return re.sub(r"[^\w]", "", w)


def load_audio_16k(path):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
        capture_output=True, check=True,
    ).stdout
    return np.frombuffer(raw, np.float32)


def audio_duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path],
        capture_output=True, text=True, check=True,
    ).stdout
    return float(out.strip())


def latin_ratio(text):
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    return sum(1 for c in letters if c.isascii() or c in "ʻʼ’ğışçöüə") / len(letters)


def split_on_silence(audio, sr=16000, max_len=9.0, min_gap=0.25):
    """Audio'ni pauzalar o'rtasidan <= max_len soniyalik bo'laklarga ajratish."""
    hop = sr // 50  # 20 ms
    n = len(audio) // hop
    if n == 0:
        return [(0, len(audio))]
    rms = np.sqrt((audio[: n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)
    db = 20 * np.log10(rms / (rms.max() + 1e-9))
    quiet = db < -35
    cuts = []
    i = 0
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            if (j - i) * 0.02 >= min_gap and i > 0 and j < n:
                cuts.append((i + j) // 2)
            i = j
        else:
            i += 1
    bounds, start, last = [], 0, None
    for c in cuts:
        if (c - start) * 0.02 > max_len and last is not None and last > start:
            bounds.append((start, last))
            start = last
        last = c
    bounds.append((start, n))
    return [(a * hop, min(len(audio), b * hop)) for a, b in bounds]


def _score(got, ref):
    if not got:
        return 0.0
    if not ref:
        return latin_ratio(" ".join(w["text"] for w in got))
    hits = 0
    for w in got:
        n = norm(w["text"])
        if n and max((fuzz.ratio(n, r) for r in ref), default=0) >= 60:
            hits += 1
    return hits / len(got)


def transcribe(path, cache_dir, model="small", language=None, prompt=None, reference=None):
    h = hashlib.md5(open(path, "rb").read()).hexdigest()[:12]
    cpath = os.path.join(cache_dir, f"words_{h}_{model}_{language or 'auto'}{'_ref' if reference else ''}.json")
    if os.path.exists(cpath):
        return json.load(open(cpath, encoding="utf-8"))
    from faster_whisper import WhisperModel

    print(f"[speech] Whisper ({model}) ovozni matnga aylantirmoqda...")
    m = WhisperModel(model, device="cpu", compute_type="int8")
    audio = load_audio_16k(path)
    words = []
    lang_seen = language
    ref = sorted({norm(w) for w in reference if norm(w)}) if reference else None
    # Gaplar orasidagi pauzalarda bo'lib, har bo'lakni alohida tanitamiz:
    # uzun audioda Whisper gaplarni tushirib qoldirishi yoki takrorlashi kamayadi.
    for c0, c1 in split_on_silence(audio):
        off = c0 / 16000
        best = None
        # Whisper o'zbekchada ba'zan boshqa alifbo yoki tilga "sakrab" ketadi: bir necha usulda tanib,
        # siz yozgan matnga (bo'lmasa lotin harflariga) eng yaqin natijani olamiz
        for lng, temp in ((language, 0.0), ("tr", 0.0), (None, 0.0), (language, 0.4)):
            segs, info = m.transcribe(
                audio[c0:c1], word_timestamps=True, language=lng, initial_prompt=prompt, temperature=temp,
                vad_filter=False, condition_on_previous_text=False,
            )
            lang_seen = lang_seen or info.language
            got = []
            for sg in segs:
                if sg.compression_ratio > 2.4 or (sg.no_speech_prob > 0.6 and sg.avg_logprob < -1.0):
                    continue
                for w in sg.words or []:
                    t = w.word.strip()
                    if t:
                        got.append({"text": t, "start": round(off + w.start, 3), "end": round(off + w.end, 3)})
            score = _score(got, ref)
            if best is None or score > best[0]:
                best = (score, got)
            if got and score >= 0.8:
                break
        words.extend(best[1])
    info = type("I", (), {"language": lang_seen})
    print(f"[speech] til: {info.language}, {len(words)} so'z")
    os.makedirs(cache_dir, exist_ok=True)
    json.dump(words, open(cpath, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    return words


def align_text(script_words, asr, duration=None):
    """Siz yozgan matn so'zlariga Whisper vaqtlarini ko'chirish (Needleman-Wunsch)."""
    n, m = len(script_words), len(asr)
    a = [norm(w) for w in script_words]
    b = [norm(w["text"]) for w in asr]
    GAP = -0.45
    S = np.zeros((n + 1, m + 1), np.float32)
    P = np.zeros((n + 1, m + 1), np.int8)  # 0 diag, 1 up(script skip), 2 left(asr skip)
    S[1:, 0] = GAP * np.arange(1, n + 1)
    S[0, 1:] = GAP * np.arange(1, m + 1)
    P[1:, 0] = 1
    P[0, 1:] = 2
    sim = np.zeros((n, m), np.float32)
    for i in range(n):
        for j in range(m):
            sim[i, j] = fuzz.ratio(a[i], b[j]) / 100.0 if a[i] and b[j] else 0.0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d = S[i - 1, j - 1] + (2 * sim[i - 1, j - 1] - 1)
            u = S[i - 1, j] + GAP
            l = S[i, j - 1] + GAP
            if d >= u and d >= l:
                S[i, j], P[i, j] = d, 0
            elif u >= l:
                S[i, j], P[i, j] = u, 1
            else:
                S[i, j], P[i, j] = l, 2
    i, j = n, m
    match = [None] * n
    while i > 0 and j > 0:
        if P[i, j] == 0:
            if sim[i - 1, j - 1] >= 0.4:
                match[i - 1] = j - 1
            i, j = i - 1, j - 1
        elif P[i, j] == 1:
            i -= 1
        else:
            j -= 1
    out = [{"text": w, "start": None, "end": None} for w in script_words]
    for i, j in enumerate(match):
        if j is not None:
            out[i]["start"], out[i]["end"] = asr[j]["start"], asr[j]["end"]
    # bo'sh joylarni harf uzunligi bo'yicha to'ldirish
    total_end = duration or (asr[-1]["end"] if asr else 1.0)
    i = 0
    while i < n:
        if out[i]["start"] is not None:
            i += 1
            continue
        k = i
        while k < n and out[k]["start"] is None:
            k += 1
        t0 = out[i - 1]["end"] if i > 0 else 0.0
        t1 = out[k]["start"] if k < n else total_end
        lens = [max(1, len(norm(out[q]["text"]))) for q in range(i, k)]
        tot = sum(lens)
        t = t0
        for q, L in zip(range(i, k), lens):
            d = (t1 - t0) * L / tot
            out[q]["start"], out[q]["end"] = round(t, 3), round(t + d, 3)
            t += d
        i = k
    return out


def _word_matches(word, alias):
    nw, na = norm(word), norm(alias)
    if not nw or not na:
        return False
    if len(na) >= 3 and nw.startswith(na):  # qo'shimchalar: Amerikada, Italiyada...
        return True
    if fuzz.ratio(nw, na) >= 78:
        return True
    return len(nw) > len(na) and len(na) >= 4 and fuzz.ratio(nw[: len(na)], na) >= 80


def _find(words, start, stop, aliases):
    for i in range(start, stop):
        for al in aliases:
            parts = al.split()
            if i + len(parts) > len(words):
                continue
            if all(_word_matches(words[i + q]["text"], parts[q]) for q in range(len(parts))):
                return i
    return None


def build_timeline(script, words, duration):
    scenes_cfg = script["scenes"]
    warns = []
    idx = []
    p = 0
    for sc in scenes_cfg:
        aliases = [sc["country"]] + sc.get("aliases", [])
        i = _find(words, p, len(words), aliases)
        if i is None:
            warns.append(f"'{sc['country']}' davlati ovozda topilmadi — vaqt taxminan qo'yildi")
        else:
            p = i + 1
        idx.append(i)
    # topilmaganlarni oraliqqa joylash
    for k, i in enumerate(idx):
        if i is None:
            prev = next((idx[q] for q in range(k - 1, -1, -1) if idx[q] is not None), 0)
            nxt = next((idx[q] for q in range(k + 1, len(idx)) if idx[q] is not None), len(words))
            idx[k] = min(len(words) - 1, (prev + nxt) // 2) if words else 0

    scenes = []
    for k, sc in enumerate(scenes_cfg):
        ci = idx[k]
        end_i = idx[k + 1] if k + 1 < len(idx) else len(words)
        # gap boshidan boshlaymiz ("Lekin Hindistonda kim bor?" kabi savollar uchun)
        si = ci
        prev_ci = idx[k - 1] if k > 0 else -1
        while si - 1 > prev_ci and not re.search(r"[.!?]$", words[si - 1]["text"]) and \
                words[ci]["start"] - words[si - 1]["start"] < 2.5:
            si -= 1
        if si != ci and (si - 1 <= prev_ci or not re.search(r"[.!?]$", words[si - 1]["text"])):
            si = ci  # gap chegarasi topilmadi
        t_country = words[si]["start"] if words else duration * k / len(scenes_cfg)
        t_end = words[end_i]["start"] if end_i < len(words) else duration
        people = []
        q = ci + 1
        for person in sc.get("people", []):
            names = person.get("say") or person["name"].split()
            if isinstance(names, str):
                names = [names]
            j = _find(words, q, end_i, names)
            if j is None:
                warns.append(f"'{person['name']}' ovozda topilmadi — vaqt taxminan qo'yildi")
                t = None
            else:
                q = j + 1
                t = words[j]["start"]
            people.append({**person, "t": t})
        # topilmagan odamlarni teng taqsimlash
        r = 0
        while r < len(people):
            if people[r]["t"] is not None:
                r += 1
                continue
            s_ = r
            while r < len(people) and people[r]["t"] is None:
                r += 1
            lo = people[s_ - 1]["t"] if s_ > 0 else t_country + 0.6
            hi = people[r]["t"] if r < len(people) else t_end
            cnt = r - s_
            for z_ in range(cnt):
                people[s_ + z_]["t"] = round(lo + (hi - lo) * (z_ + 1) / (cnt + 1), 3)
        scenes.append({
            "country": sc["country"], "iso": sc.get("iso", sc["country"]),
            "color": sc.get("color"), "label": sc.get("label", sc["country"]),
            "question": bool(sc.get("question", False)),
            "zoom": sc.get("zoom"), "bbox": sc.get("bbox"),
            "t": round(t_country, 3), "people": people,
        })
    outro = None
    if script.get("outro"):
        o = script["outro"]
        j = _find(words, idx[-1] + 1 if idx else 0, len(words), o.get("say", []))
        if j is None:
            warns.append("yakun (outro) so'zi ovozda topilmadi")
        else:
            outro = {"t": round(words[j]["start"], 3), "zoom": o.get("zoom", 0.3)}
    for w in warns:
        print("[ogohlantirish]", w)
    hook = None
    if script.get("hook"):
        hook = _build_hook(script["hook"], words, duration, warns)
    return {"duration": duration, "words": words, "scenes": scenes, "outro": outro, "hook": hook,
            "warnings": warns}


def _hook_time(item, words, warns, what):
    if "start" in item:
        return float(item["start"])
    say = item.get("say")
    if not say:
        return 0.0
    j = _find(words, 0, len(words), say)
    if j is None:
        warns.append(f"hook: '{what}' uchun {say} so'zi topilmadi")
        return None
    return round(words[j]["start"], 3)


def _build_hook(h, words, duration, warns):
    until = _hook_time({"say": h["until"]}, words, warns, "until") if h.get("until") else None
    titles = []
    for it in h.get("titles", []):
        t = _hook_time(it, words, warns, it.get("text", ""))
        if t is not None:
            titles.append({"text": it.get("text", ""), "count": it.get("count"), "suffix": it.get("suffix", ""),
                           "color": it.get("color"), "t": t})
    titles.sort(key=lambda x: x["t"])
    end_all = until if until is not None else (titles[-1]["t"] + 3 if titles else 0)
    for k, ti in enumerate(titles):
        ti["end"] = titles[k + 1]["t"] if k + 1 < len(titles) else end_all
    collages = []
    for c in h.get("collages", []) + ([h["collage"]] if h.get("collage") else []):
        t = _hook_time(c, words, warns, "collage")
        end = _hook_time({"say": c["until"]}, words, warns, "collage until") if c.get("until") else end_all
        if t is not None and end is not None:
            collages.append({"t": t, "end": end, "into": c.get("into", False), "count": c.get("count")})
    return {"titles": titles, "collages": collages, "crash_zoom": h.get("crash_zoom", True)}
