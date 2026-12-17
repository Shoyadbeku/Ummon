"""Speech to text with word timestamps (faster-whisper, CPU int8).

If the user also pastes the script they read, its exact words replace Whisper's
(often misspelled) words and inherit Whisper's timings through sequence alignment.
"""

import difflib
import os
import re
import subprocess

import numpy as np

_models = {}


def audio_duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", path], capture_output=True, text=True).stdout
    return float(out.strip())


def load_audio_16k(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000",
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def get_model(name):
    from faster_whisper import WhisperModel
    if name not in _models:
        threads = int(os.environ.get("WHISPER_THREADS", os.cpu_count() or 2))
        _models[name] = WhisperModel(name, device="cpu", compute_type="int8", cpu_threads=threads)
    return _models[name]


def transcribe(path, model="large-v3", language="uz", progress=None):
    """Returns a list of words: {"w": text, "s": start, "e": end}."""
    audio = load_audio_16k(path)
    total = len(audio) / 16000.0
    segments, _ = get_model(model).transcribe(
        audio, language=language or None, word_timestamps=True, vad_filter=True, beam_size=5,
        condition_on_previous_text=False)
    words = []
    for seg in segments:
        for w in seg.words:
            text = w.word.strip()
            if text:
                words.append({"w": text, "s": round(w.start, 3), "e": round(w.end, 3)})
        if progress:
            progress(min(1.0, seg.end / max(total, 1e-6)))
    return words


def _norm(t):
    return re.sub(r"[^\w]", "", t.lower().replace("‘", "'").replace("ʻ", "'"))


def align_script(words, script):
    """Puts the words of the user's script onto Whisper's timeline.

    Fuzzy word alignment (Needleman-Wunsch with spelling similarity), so misheard words
    such as "maqsuatlarini" still line up with "mahsulotlarini".
    """
    from rapidfuzz import fuzz
    target = script.split()
    if not target or not words:
        return words
    a = [_norm(w["w"]) for w in words]
    b = [_norm(t) for t in target]
    n, m = len(a), len(b)
    gap = -0.4
    score = np.zeros((n + 1, m + 1), np.float32)
    back = np.zeros((n + 1, m + 1), np.int8)  # 0 diag, 1 up (skip whisper), 2 left (skip script)
    score[:, 0] = np.arange(n + 1) * gap
    score[0, :] = np.arange(m + 1) * gap
    back[1:, 0] = 1
    back[0, 1:] = 2
    for i in range(1, n + 1):
        ai = a[i - 1]
        for j in range(max(1, int(i * m / n) - 60), min(m, int(i * m / n) + 60) + 1):
            sim = fuzz.ratio(ai, b[j - 1]) / 100.0 * 2 - 1  # -1..1
            d = score[i - 1, j - 1] + sim
            u = score[i - 1, j] + gap
            l = score[i, j - 1] + gap
            if d >= u and d >= l:
                score[i, j], back[i, j] = d, 0
            elif u >= l:
                score[i, j], back[i, j] = u, 1
            else:
                score[i, j], back[i, j] = l, 2
        lo = max(1, int(i * m / n) - 60)
        if lo > 1:
            score[i, 1:lo] = -1e9
        hi = min(m, int(i * m / n) + 60)
        if hi < m:
            score[i, hi + 1:] = -1e9
    times = [None] * m
    i, j = n, m
    while i > 0 or j > 0:
        if i > 0 and j > 0 and back[i, j] == 0:
            times[j - 1] = (words[i - 1]["s"], words[i - 1]["e"])
            i, j = i - 1, j - 1
        elif i > 0 and (j == 0 or back[i, j] == 1):
            i -= 1  # Whisper word with no script word (noise, filler)
        else:
            j -= 1
    # Script words with no Whisper partner share the gap between their neighbours.
    k = 0
    while k < m:
        if times[k] is not None:
            k += 1
            continue
        e = k
        while e < m and times[e] is None:
            e += 1
        t0 = times[k - 1][1] if k > 0 else words[0]["s"]
        t1 = times[e][0] if e < m else words[-1]["e"]
        t1 = max(t1, t0 + 0.12 * (e - k))
        for q in range(k, e):
            times[q] = (t0 + (t1 - t0) * (q - k) / (e - k), t0 + (t1 - t0) * (q - k + 1) / (e - k))
        k = e
    # Merge words where one Whisper word was split over several script words.
    out = []
    for t, (s0, e0) in zip(target, times):
        if out and s0 < out[-1]["s"] + 0.01:
            s0 = out[-1]["s"]
        out.append({"w": t, "s": round(s0, 3), "e": round(max(e0, s0 + 0.05), 3)})
    # Duplicate times (two script words on one Whisper word): split that span.
    i = 0
    while i < len(out):
        j = i
        while j + 1 < len(out) and out[j + 1]["s"] == out[i]["s"]:
            j += 1
        if j > i:
            s0, e0 = out[i]["s"], max(o["e"] for o in out[i:j + 1])
            for q in range(i, j + 1):
                out[q]["s"] = round(s0 + (e0 - s0) * (q - i) / (j - i + 1), 3)
                out[q]["e"] = round(s0 + (e0 - s0) * (q - i + 1) / (j - i + 1), 3)
        i = j + 1
    return out


def sentences(words, max_len=14.0):
    """Groups words into sentences using punctuation and pauses."""
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        end_punct = re.search(r"[.!?…]$", w["w"]) is not None
        pause = nxt is not None and nxt["s"] - w["e"] > 0.7
        too_long = cur[-1]["e"] - cur[0]["s"] > max_len and re.search(r"[,;:]$", w["w"])
        if nxt is None or end_punct or pause or too_long:
            out.append({"start": cur[0]["s"], "end": cur[-1]["e"],
                        "text": " ".join(x["w"] for x in cur), "words": cur})
            cur = []
    return out
