# zack_test — Zack D. Films uslubidagi 3D videolar (Blender 5.2 `bpy`, Cycles)

## Tuzilma
- `common.py` — render sozlamalari (Cycles CPU, OIDN, AgX Punchy), materiallar, kamera yo'llari.
- `mixchar.py` — Mixamo qahramon + harakat (NLA strip) yordamchisi.
- `tools/get_mixamo.sh`, `tools/get_polyhaven.py` — bepul assetlarni yuklash (login kerak emas).
- `piyoz/` — "Piyoz va ko'z yoshi" videosi (32 s, 12 kadr): `STORYBOARD.md`, `kitchen.py` (oshxona,
  muzlatkich, piyoz/pichoq, IK qo'llar), `shots.py` (oshxona kadrlari), `macro.py` (hujayralar, ko'z,
  nervlar, miya), `render_shot.py`, `run_all.sh`, `sfx.py`, `montaj.sh`, tayyor `piyoz_koz_yoshi.mp4`.

## Ishga tushirish
```bash
pip install bpy==5.2.3
npm i -g @gltf-transform/cli
A=/tmp/claude-0/assets
zack_test/tools/get_piyoz.sh $A
ZACK_ASSETS=$A python3 zack_test/piyoz/render_shot.py --shot 1 --out frames/s01            # to'liq shot
ZACK_ASSETS=$A python3 zack_test/piyoz/render_shot.py --shot 1 --out test --only 24 30     # sinov kadrlari
ZACK_ASSETS=$A zack_test/piyoz/run_all.sh frames 8                                           # hammasi, 2 ishchi
zack_test/piyoz/montaj.sh frames ovoz.wav out.mp4
```

## Tuzoqlar (topilgan va hal qilingan)
- **Workbench/EEVEE ishlamaydi**: headless `bpy` `libEGL.so.1` so'raydi. Faqat Cycles; tez
  sinov uchun Cycles `samples=4`.
- **Enum ro'yxatlari bo'sh ko'rinadi**: `bl_rna...enum_items` kontekstsiz `[]` qaytaradi.
  Qiymatni to'g'ridan-to'g'ri o'rnating: `view_transform="AgX"`, `look="AgX - Punchy"`
  (`"Punchy"` emas), `denoiser="OPENIMAGEDENOISE"`.
- **Blender 5 action slotlari**: action ni NLA strip orqali ulang va `strip.action_slot = act.slots[0]`
  ni o'rnating, aks holda armatura qimirlamaydi.
- **Animatsiya FBX o'z armaturasini olib keladi**: import qilib action ni oling va
  yangi ob'ektlarni o'chiring (`mixchar.load_action`).
- **Mixamo root motion**: Hips X/Z siljishini kamaytiring (`_flatten_root`), aks holda qahramon
  kadrdan chiqib ketadi. Bir action ni ikki marta "flatten" qilmang (`act["_flat"]`).
- **NLA tartibi**: ro'yxatdagi keyingi strip ustun turadi. Qisqa harakat (yo'tal) uchun
  `extrapolation="NOTHING"` + `blend_in/out`, aks holda `HOLD_FORWARD` keyingi hammasini bosadi.
- **Og'iz nuqtasi**: suyak offseti noaniq, `Body` meshidan lab vertexini oling
  (`shots_room.mouth`). Bosh suyagi: lokal Y = yuqori, lokal Z = oldinga; FBX masshtabi 0.01 (sm).
- **`Object.cast_shadow` Blender 5 da yo'q** (`visible_shadow` ishlating yoki tegmang).
- **CPU render sekin** (4 yadro, GPU yo'q): 576×1024 da render qiling va ffmpeg bilan
  1080×1920 ga kattalashtiring. `samples=10–12` + OIDN, `subsurface_method="BURLEY"`
  (random walk dan ~2 baravar tez), `use_persistent_data=True`. Ikkita render jarayonini
  parallel ishlatish umumiy tezlikni oshiradi (har kadr sahnani yangilash bitta yadroda).
- **Ochiq makro sahnalarda ufq** qora ko'rinadi: atrofni gumbaz (dome) bilan yoping.
- **revolve() normallari**: tunnel/tomir ichidan ko'riladi, `flip=True` (SSS to'g'ri ishlashi uchun).
- **Ovoz fayl nomi aldashi mumkin**: matnni oldin Whisper bilan o'qing (faster-whisper ga
  `av` versiyasi mos kelmasa, ffmpeg bilan 16 kHz float32 PCM ga o'girib, numpy massiv bering).
- **Mix node (`ShaderNodeMix`) soketlari**: "A"/"B" nomli soketlar uchta (float/vector/color) —
  `inputs["A"]` float ni qaytaradi. RGBA uchun `inputs[6]`, `inputs[7]`, chiqish `outputs[2]`.
- **Area light orqa tomoni kamerada qora** ko'rinadi (deraza o'rnidagi chiroq): `light.visible_camera = False`.
- **Mixamo'da kesish/ushlash harakati yo'q**: qo'llarni IK (`kitchen.hand_ik`, chain 2, pole) bilan
  Empty nishonga yo'naltiring; pichoqni nishonga bola qilib biriktiring. Additiv NLA bilan suyakni
  `rotation_mode="XYZ"` ga o'tkazmang — Mixamo quaternion kanallari ishlamay qoladi.
- **Ko'z nuqtasi**: `*_Eyelashes` meshining vertexlar markazi (o'ng/chap ko'z x bo'yicha) — bosh suyagi
  offsetidan ancha aniq (`shots.face_point`).
- **Ko'z yoshi tomchisi** transmission bilan teri ichini sindirib kulrang dog' bo'ladi: Transparent +
  Glossy (Layer Weight) aralashmasi + yaqin yumshoq chiroq (`shots.tear_mat`).
- **Volume gaz** yupqa domen (0.2 m) uchun zichlik ~50–60 kerak; `volume_step_rate=3`, `volume_bounces=0`.
- **Makro ko'z**: iris diskini oq qism (sfera) ichiga qo'ymang — sferada boolean teshik oching; bir necha
  shisha qatlam (shox parda + ko'z yoshi sferasi) `transmission_bounces=4` da qora bo'ladi (8 qiling).
- **Mahalliy fayl nomi stdlib bilan to'qnashadi**: ish papkasida `inspect.py` bo'lsa `import bpy`
  "InitGoogleLogging twice" bilan yiqiladi.
- **Kamera muzlatkich/shkaf ichiga kirib qoladi** (qora kadr): oshxona modeli o'ng tomonida qora
  muzlatkich bloki bor (x 0.86–1.66) — kamera yo'llarini shu hajmdan tashqarida tuting. Kosa, nerv
  tolasi kabi mayda ob'ektlar ham yo'lda bo'lishi mumkin: to'liq renderdan oldin
  `piyoz/check_cam.py SHOT` bilan har kadrni tekshiring (kamera ichida bo'lsa ichki normalga urilish).
