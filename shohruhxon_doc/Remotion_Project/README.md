# Shohruhxon — 10 ta fakt (Remotion hujjatli film)

1920×1080, 30 fps, 490 s (480,1 s ovoz + 9,9 s manbalar sahnasi).

- `src/` — Remotion sahnalari (`storyboard.json` dan boshqariladi)
- `pipeline/align.py` — `script.txt` matnini nutq vaqtiga moslaydi → `words.json`
- `pipeline/crops.py` — manbalarning qora hoshiyasini topadi → `crop.json`
- `pipeline/storyboard.py` — har bir kadr: vaqt, manba, sabab, yorliq → `src/storyboard.json`
- `pipeline/cut.py` — `../dl/<videoId>.mp4` dan parchalarni kesadi → `public/clips/`
- `pipeline/music.py`, `sfx.py`, `mix.py` — original musiqa, effektlar, ovoz tozalash va miks
- `pipeline/subs.py` — SRT/ASS; `pipeline/deliver.py ../../reports` — CSV/MD hisobotlar
- `tools/render_parts.sh` → `tools/enc.py subs|clean fayl.mp4` → `tools/qc.sh`

Repoda yo'q (mualliflik huquqi va hajm): yuklangan videolar, kesilgan parchalar, veb-sahifa skrinshotlari (`public/img`), ovoz fayli, tayyor MP4.
Skriptlar shu papka yonida `dl/` va `a.mp3` turishini kutadi.
Ishga tushirish: `npm ci` → storyboard.py → cut.py → music.py → mix.py → `npx remotion studio`.
