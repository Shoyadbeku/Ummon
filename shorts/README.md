# Shorts pipeline (Blender, 2D characters in a 3D scene)

Vertical (1080×1920) story Shorts: flat 2D characters standing in a toon-ish 3D set,
with a moving camera, narration, word-by-word captions and sound effects.
Everything is open source: Blender (`bpy`), Piper TTS, ffmpeg.

## Steps

```bash
pip install bpy==5.3.1 piper-tts scipy pillow numpy
python3 -m piper.download_voices en_US-ryan-high      # put the .onnx/.json in assets/voice/

python3 cutout.py      # assets/src/*.jpg (white background) -> assets/chars/*.png (transparent, aligned)
python3 voice.py       # script.json -> build/line*.wav, build/narration.wav, build/timings.json
python3 scene.py --preview --res 360 --samples 16   # one still per shot -> build/preview/
python3 scene.py --res 576 --samples 20              # all frames -> build/frames/ (resumable)
python3 assemble.py    # -> output/test_short.mp4 (sound effects only; add --voice / --subs, or --silent)
```

## Files

| File | What it does |
|---|---|
| `script.json` | Narration lines; each line names the shot shown while it is spoken |
| `cutout.py` | Removes the white background, keeps the head white, aligns all expressions of a character, makes a blink frame |
| `voice.py` | Piper TTS per line, joins them, writes timings |
| `scene.py` | Builds the museum hall, lights (day/night), lasers, diamond; characters are camera-facing cards; one `shot_*` function per shot sets camera, character, expression |
| `assemble.py` | Captions (ASS), synthesized whooshes/dings, mux to MP4 |

## New character / new expression

Generate it on a plain white background, same pose and framing as the others, name it
`<character>_<expression>.jpg`, drop it in `assets/src/`, run `cutout.py`.
If a raised arm leaves a white pocket between arm and head, add a seed point in `POCKETS`.
