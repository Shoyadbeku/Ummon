# Ozodbek Nazarbekov — 10 ta fakt (Remotion hujjatli film)

1920×1080, 30 fps, 490 s (479,4 s ovoz + 10,6 s manbalar sahnasi).

- `src/` — Remotion sahnalari (`storyboard.json` dan boshqariladi)
- `pipeline/storyboard.py` — har bir kadr: vaqt, manba, sabab, yorliq → `src/storyboard.json`
- `pipeline/cut.py` — `../dl/<videoId>.mp4` dan parchalarni kesadi → `public/clips/`
- `pipeline/music.py`, `sfx.py`, `mix.py` — original musiqa, effektlar, ovoz tozalash va miks
- `pipeline/subs.py` — so'zma-so'z vaqtlangan SRT/ASS; `pipeline/deliver.py` — CSV/MD hisobotlar
- `tools/render_parts.sh` → `tools/enc.py subs|clean fayl.mp4`

Repoda yo'q (mualliflik huquqi va hajm): yuklangan videolar, kesilgan parchalar, ovoz fayli, tayyor MP4.
Skriptlar shu papka yonida `dl/`, `a.mp3`, `src.txt` turishini kutadi.
Ishga tushirish: `npm ci` → storyboard.py → cut.py → music.py → mix.py → `npx remotion studio`.
