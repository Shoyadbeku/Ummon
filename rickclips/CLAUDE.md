# RicksClips-style 4K Shorts from the user's voice

The user (writes in Uzbek Latin; reply in Uzbek Latin) uploads a .wav voiceover telling a short true
story. Turn it into a vertical 2160x3840, 30 fps animated Short: flat 2D bean-head cartoon characters
(hand-drawn cards, `web/toon.js`) acting inside an inked low-poly 3D world (three.js toon shading + ink
edges), with music and SFX under the voice. Finished examples in the repo root: `zavod_4k.mp4`,
`puflama_armiya_4k.mp4`, `eshkak_4k.mp4`.

## Hard rules from the user
- No subtitles and no on-screen text. A strong visual hook from frame 0.
- 3D objects only from github.com/mintdotgg/free-3d-models (CC0). `engine/web/models/` already has 63
  of them (`list.txt`). Download more with curl from the mint CDN (`cdn.mint.gg`; Python urllib gets 403).
  Build something from primitives only if mint has nothing like it (e.g. loudspeaker horns).
- Mixamo (HF dataset `Linzhan/Mixamo-Animations-Characters`, `animation_motion/`): take only MOTIONS
  (walk, talk, fall, laugh, cheer...), never its characters. `web/mocap.json` already holds 25 sampled
  clips. Add more with `node tools/mocap_extract.mjs <fbx-dir> Name1,Name2`.
- Quality first: 4K, crisp. Send the final mp4 to the user, then commit and push it (<100 MB).

## Layout
- `engine/` is a working project (the "puflama armiya" video). Copy it to a new work dir per video:
  `cp -r rickclips/engine ~/shorts/<name> && ln -s /opt/node22/lib/node_modules ~/shorts/<name>/node_modules`
- `web/index.html` loads `main.js`, which holds the renderer, world building and `worldState`. The
  passes are: colour → normal/depth → ink edges → DOF. `mint(name, fit, opts)` loads a GLB as toon.
- `web/story.js` holds the per-video script: `SHOTS`, cameras (`camAt`), lights, `actorsAt`
  (characters, poses, `mo()` Mixamo motions, props), `fxAt` (2D bursts, rings, masks) and `worldAt`.
- `web/toon.js` holds the character drawing: hats, outfits, props, expressions and the `over` head props.
- `examples/zavod/`, `examples/puflama_armiya/` and `examples/eshkak/` (the oar duel: island beach, sea, held 3D weapons) hold the main.js, story.js, toon.js and audio.py
  of both finished videos. Use them as patterns.

## Sharpness rules (the user complained once that a video looked blurry and plain)
- Keep DOF weak: main.js uses `cinf * 0.4` and near 0.12, so characters and the foreground stay sharp.
- No black, backlit objects: put the sun behind the camera (`az`) in key shots and keep `hemi` >= 1.2.
- Fill the ground with detail: the instanced grass tufts and flowers in main.js, plus props near the actors.
- Check a full-size crop of a 4K frame before the full render, not only half-size stills.
- Post effects in the ink pass of main.js: screen-space ambient occlusion, silhouette rim light (sun colour),
  a small bloom on very bright pixels, and a gentle filmic grade. Per-light overrides in story.js LIGHTS:
  `ao` (default 0.4), `rim` (0.22), `bloom` (0.15). Grass tufts are tagged in the normal buffer and skip AO.
- Supersampling (off by default, only on request): `SS=1.5 node render.mjs ...` renders at 1.5x and downsizes to 4K in the page (cleaner
  edges; about 2x slower). Character card textures scale up with the render size automatically.

## Workflow
1. Copy the voice to `work/voice_raw.wav`. Transcribe it with word timestamps:
   `pip install faster-whisper` if missing, then
   `python3 tools/transcribe.py work/voice_raw.wav large-v3 work/words.json`.
   Fix the Uzbek words by ear and context. Convert word starts to frames (×30). TOTAL = ceil(dur×30).
2. Plan shots on the sentence/word beats, about 2–5 s each, with a camera move in every shot. Pick
   mint models for the story and characters (outfits, expressions, Mixamo motions per beat).
3. Rewrite `web/main.js` (world) and `web/story.js` (shots/actors/fx). Keep the engine parts.
4. Make half-size preview stills and look at them, fixing framing, actors cut at edges and dark objects:
   `HASH="#s0.5" node render.mjs stills/a "0,100,200,..." 1 0.9`, then a contact sheet with PIL.
5. Audio: adapt `audio.py`. It holds numpy-synthesized music per mood section and SFX at story frames
   (whooshes on cuts, pops, laughs, engines, explosions), with ducking under the voice. Set DUR=TOTAL/30.
   `python3 audio.py && ffmpeg -i work/mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -ac 2 work/mix.wav`
   Check loudness per second so the voice stays on top.
6. Full 4K render in 3 parallel background jobs (about 6 s/frame each, about 50 min for 43 s):
   `RESUME=1 nohup node render.mjs out/frames "0-429" 1 0.96 &` (and the other two ranges).
   Default is NO supersampling (the user chose this: on a phone the difference is not visible and it saves
   ~1.5–2 h). Use `SS=1.5` only if the user asks for it in that request.
7. Encode:
   `ffmpeg -framerate 30 -i out/frames/f%04d.jpg -i work/mix.wav -c:v libx264 -preset slow -crf 18 -tune animation -profile:v high -level 5.1 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart out/<name>_4k.mp4`
8. Copy the mp4 to the repo root, commit, push and send it to the user.

Chromium/Playwright are preinstalled (headless, swiftshader). Don't run `playwright install`.

## Notes from the "eshkak" video
- Mint's catalog (8.5k models, slugs, CDN urls) is `catalog.json` in the repo: `git clone --depth 1 --filter=blob:none --no-checkout https://github.com/mintdotgg/free-3d-models && git checkout HEAD -- catalog.json`.
  `examples/eshkak/list.txt` is that video's model list (the extra GLBs are in `engine/web/models/`).
- Held 3D props: `toon.js` exports `handAt(o, opts, side)`. In `examples/eshkak/story.js` an actor's `held: [{ p, side, ang, grip, tilt }]`
  puts a mint model (paddle, katana, hourglass) into the card's hand; `main.js` re-orients the model along its long axis (`makeProp`).
- Sea: give the water plane an nd material that writes vec4(0) (like the sky), or the grazing plane inks a black band at the horizon.
- The ink pass clamps colour to 1 before the grade; without it a bright sun disc turns cyan.
- `mocap.json` now also has Running, Great_Sword_Slash/Idle, Falling_Back_Death, Fall_Flat, Angry, Angry_Gesture, Annoyed_Head_Shake, Bored, Charge, Draw_Sword_1, Nervously_Look_Around, Sitting_Laughing.
- Debug camera: add `cam=x,y,z,lx,ly,lz,fov` to HASH (eshkak story.js) to look at the set from anywhere. `python3 tools/sheet.py stills/a sheet.jpg 10` makes a contact sheet.
- Walking across the screen: never use front-view Mixamo legs while the card slides sideways (the user called it poor). In
  `examples/eshkak/story.js`, `mo(clip, t, { side })` draws the legs from the side (z -> screen x), and `walker()` moves the card
  exactly as far as the clip's feet push (root motion or stance-foot speed), so feet stay planted. Use Standard_Walk to walk and Run to run.
- Boats must visibly travel: speed >= 2 m/s toward or past a near-fixed camera, a V wake and bow foam (`wake`/`bowFoam` in main.js),
  pitch/heave with speed, and show the arrival (ease out, bow lifts as it grounds, then the jump down with Forward_Jump).
