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
    """Puts the words of the user's script onto Whisper's timeline."""
    target = script.split()
    if not target or not words:
        return words
    a = [_norm(w["w"]) for w in words]
    b = [_norm(t) for t in target]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    times = [None] * len(target)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                times[j1 + k] = (words[i1 + k]["s"], words[i1 + k]["e"])
        elif i2 > i1:
            # Spread the replaced span's time evenly over the script words.
            s, e = words[i1]["s"], words[i2 - 1]["e"]
            n = j2 - j1
            for k in range(n):
                times[j1 + k] = (s + (e - s) * k / n, s + (e - s) * (k + 1) / n)
    # Script words that matched nothing get times between their neighbours.
    for j in range(len(target)):
        if times[j] is None:
            prev = next((times[k][1] for k in range(j - 1, -1, -1) if times[k]), words[0]["s"])
            nxt = next((times[k][0] for k in range(j + 1, len(target)) if times[k]), prev + 0.3)
            times[j] = (prev, max(prev + 0.05, min(nxt, prev + 0.4)))
    return [{"w": t, "s": round(s, 3), "e": round(e, 3)} for t, (s, e) in zip(target, times)]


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
