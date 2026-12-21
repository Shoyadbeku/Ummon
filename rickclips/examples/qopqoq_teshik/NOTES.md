# "Qopqoqdagi teshik" (the hole in the pen cap), 42.45 s, 1274 frames

Copy engine/, replace web/main.js, web/story.js, web/toon.js and audio.py with these files, then:
- download the models in `models_list.txt` with `python3 tools/mint_find.py --get <slugs...>` (mint.gg realistic, CC0)
  and use that file as web/models/list.txt;
- download Poly Haven 2k textures into web/real/ as `<name>_diff.jpg` / `<name>_nor.jpg`:
  conc = concrete_floor_02, wood = laminate_floor_02, plaster = painted_plaster_wall, brick = brick_wall_001.
The pen, pen cap (with/without the hole) and air particles are built from primitives in main.js (no mint model fits).
Areas: factory hall (0,0,0), office (80,0,0), classroom (-80,0,0), giant tabletop ×15/×30 (200,0,0), playground (0,0,110).
