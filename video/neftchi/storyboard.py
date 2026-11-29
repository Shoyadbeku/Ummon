"""edit.py timeline'idan har bir kadr uchun timecode, ovoz matni, material va manba jadvalini yaratadi."""
import os
import edit
from engine import VideoSource, PhotoSource, GraphicSource
from subtitles import SEG

URL = {"DinamoSamarqand": "https://t.me/DinamoSamarqand/", "championatasia": "https://t.me/championatasia/",
       "OZBEK_FUTBOLI": "https://t.me/OZBEK_FUTBOLI/", "neftchi_pfk": "https://t.me/Neftchi_PFK/"}


def mmss(x):
    return f"{int(x // 60):02d}:{x % 60:04.1f}"


def src_info(s):
    if isinstance(s.src, GraphicSource):
        name = getattr(s.src.fn, "__name__", "grafika")
        return f"Motion graphics ({name})", ""
    p = s.src.path if isinstance(s.src, VideoSource) else s.src.path
    base = os.path.basename(p).rsplit(".", 1)[0]
    ch, post = base.rsplit("_", 2)[0], base.split("_")[-2] if base.count("_") >= 2 else ""
    for k in URL:
        if base.startswith(k):
            ch = k
            post = base[len(k) + 1:].split("_")[0]
    kind = "Video" if isinstance(s.src, VideoSource) else "Surat (Ken Burns)"
    extra = ""
    if isinstance(s.src, VideoSource):
        extra = f", manba {s.src.src_in:.1f}s dan" + (f", tezlik {s.src.speed}x" if s.src.speed != 1 else "")
    return f"{kind}{extra}", URL.get(ch, "") + post


rows = ["| # | Vaqt | Ovoz (matn) | Kadr | Material havolasi | Ekrandagi manba |", "|---|---|---|---|---|---|"]
for i, s in enumerate(sorted(edit.S, key=lambda x: x.start), 1):
    txt = " ".join(t for a, b, t in SEG if a < s.end and b > s.start)
    kind, url = src_info(s)
    rows.append(f"| {i} | {mmss(s.start)}–{mmss(s.end)} | {txt} | {kind} | {url} | {s.credit or '—'} |")
open("storyboard.md", "w", encoding="utf-8").write(
    "# Storyboard va timecode'lar\n\n`edit.py` dan avtomatik yaratilgan. Vaqtlar videoda (mm:ss.s).\n\n" + "\n".join(rows) + "\n")
print(len(rows) - 2, "ta kadr")
