"""Barcha skriptlar uchun umumiy yordamchi funksiyalar.

Faqat Python standart kutubxonasi, numpy, Pillow va tizimdagi ffmpeg/ffprobe ishlatiladi.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

SKILL_DIR = Path(__file__).resolve().parent.parent
REMOTION_DIR = SKILL_DIR / "remotion"


def xato(matn: str, kod: int = 1) -> None:
    print(f"XATO: {matn}", file=sys.stderr)
    sys.exit(kod)


def vosita_bormi(nom: str) -> bool:
    return shutil.which(nom) is not None


def tekshir_ffmpeg() -> None:
    for v in ("ffmpeg", "ffprobe"):
        if not vosita_bormi(v):
            xato(f"'{v}' topilmadi. O'rnating: sudo apt install ffmpeg")


def ishga_tushir(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, check=True, capture_output=True, **kw)


def probe(fayl: str | Path) -> dict:
    """ffprobe natijasini qulay lug'at ko'rinishida qaytaradi."""
    r = ishga_tushir([
        "ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(fayl)
    ])
    d = json.loads(r.stdout)
    natija: dict = {
        "fayl": str(fayl),
        "davomiylik": float(d["format"].get("duration", 0) or 0),
        "hajm_mb": round(int(d["format"].get("size", 0)) / 1e6, 2),
        "bitreyt_kbps": round(int(d["format"].get("bit_rate", 0) or 0) / 1000),
        "video": None,
        "audio": None,
    }
    for s in d["streams"]:
        if s["codec_type"] == "video" and natija["video"] is None:
            num, den = (s.get("r_frame_rate", "0/1").split("/") + ["1"])[:2]
            fps = float(num) / float(den) if float(den) else 0.0
            natija["video"] = {
                "kodek": s.get("codec_name"),
                "profil": s.get("profile"),
                "eni": s.get("width"),
                "boyi": s.get("height"),
                "fps": round(fps, 3),
                "pix_fmt": s.get("pix_fmt"),
                "bitreyt_kbps": round(int(s.get("bit_rate", 0) or 0) / 1000),
                "kadrlar": int(s.get("nb_frames", 0) or 0),
            }
        elif s["codec_type"] == "audio" and natija["audio"] is None:
            natija["audio"] = {
                "kodek": s.get("codec_name"),
                "profil": s.get("profile"),
                "chastota": int(s.get("sample_rate", 0) or 0),
                "kanallar": s.get("channels"),
                "bitreyt_kbps": round(int(s.get("bit_rate", 0) or 0) / 1000),
            }
    return natija


def kadrlarni_oqi(fayl: str | Path, fps: float, eni: int, kulrang: bool = True) -> tuple[np.ndarray, int, int]:
    """Videoni kichik o'lchamda numpy massivga o'qiydi.

    Qaytaradi: (kadrlar[N,H,W] yoki [N,H,W,3], H, W)
    """
    info = probe(fayl)
    v = info["video"]
    if not v:
        xato("Faylda video oqimi yo'q")
    boyi = int(round(v["boyi"] * eni / v["eni"] / 2) * 2)
    pix = "gray" if kulrang else "rgb24"
    r = subprocess.run([
        "ffmpeg", "-v", "error", "-i", str(fayl), "-vf",
        f"fps={fps},scale={eni}:{boyi}:flags=area", "-f", "rawvideo", "-pix_fmt", pix, "-"
    ], check=True, capture_output=True)
    kanal = 1 if kulrang else 3
    n = len(r.stdout) // (eni * boyi * kanal)
    arr = np.frombuffer(r.stdout[: n * eni * boyi * kanal], dtype=np.uint8)
    arr = arr.reshape((n, boyi, eni) if kulrang else (n, boyi, eni, 3))
    return arr, boyi, eni


def audioni_oqi(fayl: str | Path, chastota: int = 16000) -> np.ndarray:
    """Audio (yoki video ichidagi audio)ni mono float32 massiv sifatida qaytaradi."""
    r = subprocess.run([
        "ffmpeg", "-v", "error", "-i", str(fayl), "-vn", "-ac", "1", "-ar", str(chastota),
        "-f", "f32le", "-"
    ], check=True, capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


def vaqt(s: float) -> str:
    """Soniyani 00:00.0 ko'rinishiga keltiradi."""
    m, sek = divmod(max(0.0, s), 60)
    return f"{int(m):02d}:{sek:04.1f}"


def json_yoz(yol: str | Path, data) -> None:
    Path(yol).parent.mkdir(parents=True, exist_ok=True)
    Path(yol).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def json_oqi(yol: str | Path):
    return json.loads(Path(yol).read_text(encoding="utf-8"))


def kmeans_ranglar(piksellar: np.ndarray, k: int = 6, takror: int = 12, urug: int = 0) -> list[tuple[list[int], float]]:
    """Oddiy k-means: dominant ranglar va ularning ulushini qaytaradi."""
    rng = np.random.default_rng(urug)
    p = piksellar.reshape(-1, 3).astype(np.float32)
    if len(p) > 40000:
        p = p[rng.choice(len(p), 40000, replace=False)]
    markaz = p[rng.choice(len(p), k, replace=False)]
    for _ in range(takror):
        d = ((p[:, None, :] - markaz[None, :, :]) ** 2).sum(-1)
        yorliq = d.argmin(1)
        for i in range(k):
            m = p[yorliq == i]
            if len(m):
                markaz[i] = m.mean(0)
    d = ((p[:, None, :] - markaz[None, :, :]) ** 2).sum(-1)
    yorliq = d.argmin(1)
    ulush = np.bincount(yorliq, minlength=k) / len(p)
    tartib = np.argsort(-ulush)
    return [([int(x) for x in markaz[i]], float(ulush[i])) for i in tartib]


def hex_rang(rgb) -> str:
    return "#%02x%02x%02x" % tuple(int(x) for x in rgb)
