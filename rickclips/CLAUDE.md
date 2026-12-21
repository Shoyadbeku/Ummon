# RicksClips-style 4K Shorts from the user's voice

The user (writes in Uzbek Latin; reply in Uzbek Latin) uploads a .wav voiceover telling a short true
story. Turn it into a vertical 2160x3840, 30 fps animated Short: flat 2D bean-head cartoon characters
(hand-drawn cards, `web/toon.js`) acting inside an inked low-poly 3D world (three.js toon shading + ink
edges), with music and SFX under the voice. Finished examples in the repo root: `zavod_4k.mp4`,
`puflama_armiya_4k.mp4`, `restoran_4k.mp4`.

## Hard rules from the user
- No subtitles and no on-screen text. A strong visual hook from frame 0.
- The WORLD must look REAL (user's rule, 2026-12-21): objects, cars, roads, buildings, ground should look
  like real life, not toy/low-poly. Prefer realistic CC0 assets (Poly Haven models, photo textures and HDRI
  skies) and render them with PBR (MeshStandardMaterial, HDRI environment light, ACES tone mapping, soft
  shadows), without ink outlines on the world. The 2D cartoon characters stay as they are (cards) and keep
  their own outlines. Cartoon/low-poly models are only a fallback when no realistic asset exists, and then get PBR materials too. The engine is in this REAL mode by default:
  PBR materials, `web/real/sky.hdr` environment light, photo skies `web/real/sky_{day,golden,dawn,night}.jpg`
  (picked from the light's elevation), photo grass/road textures, ACES tone mapping (`expo` per light),
  no ink/rim on the world, no cartoon clouds, cone mountains or grass tufts. Add `#toon` to the hash
  for the old cartoon look. All objects (vehicles, trees, buildings, props) come
  from mint.gg's realistic style (see below); `world` in main.js still builds the old cartoon trees, so swap
  them for realistic mint trees in the next video.
- 3D assets: take EVERYTHING from **mint.gg's realistic style** (user's rule, 2026-12-21; it replaces the
  earlier "use all four libraries" rule). github.com/mintdotgg/free-3d-models, CC0, no attribution needed.
  Its catalog has 7,103 realistic models in every category: buildings (853), cars and military vehicles
  (543: tanks, APCs, trucks, police, taxis), trees (128), plants (209), rocks-nature, street-props,
  construction, furniture, tools, farm and wild animals, aircraft, boats, trains, food, electronics...
  About 19k triangles and ~2 MB each, PBR textures included: load them with their own materials.
  - Search and download with `engine/tools/mint_find.py`:
    `python3 tools/mint_find.py tank` (realistic only), `python3 tools/mint_find.py oak --cat trees`,
    `python3 tools/mint_find.py --get alder-tree military-cargo-truck` (saves web/models/<slug>.glb and
    updates list.txt). It caches catalog.json; downloads use curl (cdn.mint.gg gives Python urllib 403).
  - Browse with previews: `https://mint.gg/free-3d-models/style/realistic/<category>`.
  - Never use mint's `stylized`/`low-poly` models or the older `low-poly-*`/`cartoon-*` files in
    `engine/web/models/` when a realistic one exists.
  - Only the things mint does not have come from elsewhere: ground/road photo textures and HDRI skies from
    **Poly Haven** (polyhaven.com, CC0; already in `web/real/`; API
    `https://api.polyhaven.com/assets?type=textures&categories=ground`, then `https://api.polyhaven.com/files/<id>`).
    If mint has no realistic version of an object, try Poly Haven models, then Quaternius/Kenney (CC0, with PBR
    materials), and build from primitives last.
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
- `examples/zavod/` and `examples/puflama_armiya/` hold the main.js, story.js, toon.js and audio.py
  of both finished videos. Use them as patterns.

- `examples/restoran/` (2026-12-21) is the first video in the REAL look: an interior hall, a street and an
  abstract set, all furnished from mint's realistic models. Use it as the pattern for new videos. To run it, copy its
  js files over `web/` and `audio.py` over the work dir, empty `web/models/`, then
  `python3 tools/mint_find.py --get $(cat ../models.txt)` and fetch the 2k Poly Haven textures (`Diffuse`, `nor_gl`)
  `clean_asphalt pavement_02 floor_tiles_06 white_plaster_02` as `web/real/<id>.<map>.jpg`. What it adds:
  models keep their own PBR materials, `pose: 'sit'` cards (feet on the ground line, seat at 0.48 m), a paint-wipe
  wall material, a wall clock with moving hands, dust puffs, `burger`/`swatch`/`tired` props.
- Mixamo clips that turn on the spot (`Running`) look wrong on flat cards; use `Fast_Run` or `Goofy_Running`.
  Hair style `long` reads as a beard from the front; use `bun` or `pigtails`.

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
