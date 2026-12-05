# Ummon: Claude uchun ko'rsatma

Foydalanuvchi o'zbek tilida yozadi, javob ham o'zbekcha bo'lsin.

## Foydalanuvchi ovoz orqali yozadi (diktovka)

Xabarlar ovozdan matnga o'girilgan bo'ladi: imlo xatolari, tinish belgisiz gaplar va noto'g'ri yozilgan
nomlar bo'lishi tabiiy. "zack d", "zak di", "zakdi", "zack d filmsday", "zek di films" kabilarning
hammasi **Zack D. Films** degani. Qisqa buyruqni to'liq vazifa deb tushun va savol bermasdan boshla.

Masalan: "zak di video qil qiz onasi bilan urushib mashinada ketib qoldi o'n soniya ovozim bilan".

Sukut bo'yicha (foydalanuvchi boshqacha aytmasa):
- uzunlik 10 soniya, vertikal 9:16;
- subtitr yo'q;
- ovoz yo'q. Faqat "ovozim bilan", "mening ovozimda", "ovozlashtir" desa, klon ovoz qo'shiladi;
- `zack_test/PROMPT.md` dagi manbalar va kinematika qo'llaniladi;
- avval 3–5 ta sinov kadrini ko'rsatib, keyin to'liq render qilinadi.

## "Zack D. Films uslubida video" so'ralsa

Foydalanuvchi qisqa voqea aytadi (masalan "qiz onasi bilan urushib, mashinada ketib qoldi") va
uni o'z ovozida ovozlashtirishni so'raydi. Ish tartibi:

1. **Ssenariy.** Voqeani 3–6 ta kadrga bo'l (kadr ro'yxati + kamera burchagi). Ovozli izoh matni
   o'zbekcha, qisqa, Zack D. ohangida bo'lsin ("Agar ... bo'lsa, nima bo'ladi?"). Uzunlik foydalanuvchi
   aytganicha, aytilmasa 10–20 soniya.
2. **Ovoz (foydalanuvchining klon ovozi).** Hugging Face Space `Baxtbek97/ummon-ovoz`, API `/ovozlashtirish`:
   ```bash
   B=https://baxtbek97-ummon-ovoz.hf.space/gradio_api/call/ovozlashtirish
   ID=$(curl -sS -X POST $B -H 'Content-Type: application/json' \
        -d '{"data": ["MATN", "Sardor (erkak)", 0, 0, 0.33]}' | python3 -c "import json,sys;print(json.load(sys.stdin)['event_id'])")
   curl -sS -N $B/$ID   # oxirgi "data:" qatorida audio fayl URL'i bo'ladi -> curl bilan yuklab ol
   ```
   Parametrlar: matn, asosiy ovoz ("Sardor (erkak)" yoki "Madina (ayol)"), tezlik %, ohang (yarim ton), protect.
   Space uxlab yotgan bo'lsa, birinchi so'rov 1–2 daqiqa olishi mumkin. Ishlamasa, foydalanuvchiga ayt,
   o'rniga ovoz yasab qo'yma.
3. **Sahna (Blender, `zack_test/scene3.py` asosida).** Kadrlar sonini ovoz uzunligiga moslab qo'y (24 fps).
4. **Render va montaj.** `ffmpeg` bilan kadrlarni MP4 ga yig'ib, ovozni qo'sh.
   Subtitr faqat so'ralsa qo'shiladi.
5. Natijani `zack_test/` ga qo'y, commit qil, push qil va faylni foydalanuvchiga yubor.

## Muhitni tayyorlash (har yangi sessiyada)

```bash
python3 -m venv /tmp/claude-0/bvenv && /tmp/claude-0/bvenv/bin/pip install -q bpy==5.2.3
zack_test/tools/get_mixamo.sh                      # Megan (qiz), Kate (ona) + harakatlar, HF to'plami
# (Phineas Gage misoli: zack_test/tools/get_mixamo_gage.sh, sahna zack_test/gage/gage.py, montaj zack_test/gage/montaj.sh)
# (Ko'zdagi qizil dog' misoli: zack_test/tools/get_koz_qon.sh, sahna zack_test/koz_qon/koz_qon.py: makro ko'z + qon dog'i, tomir kesimi, rentgen, manometr)
# (Quyoshga tikilish misoli: zack_test/tools/get_quyosh.sh, sahna zack_test/quyosh/quyosh.py: lupa+qog'oz kuyishi, ko'z kesimi, Quyosh, to'r parda hujayralari, POV qora dog')
# (Singan yurak sindromi misoli: zack_test/tools/get_yurak.sh, sahna zack_test/yurak/yurak.py: BlenderKit yurak + shape key (urish/shishish), darz shaderi, qon tomiri, IK bilan ko'krak changallash)
# (Ebbi/ko'z chuvalchangi misoli: zack_test/tools/get_ebbi.sh, sahna zack_test/ebbi/ebbi.py, makro ko'z/pashsha/barmoq: zack_test/ebbi/eye.py)
python3 -I zack_test/tools/ph_get.py Sofa_01 modern_coffee_table_01 potted_plant_01 fancy_picture_frame_01 \
  kloofendal_48d_partly_cloudy_puresky laminate_floor_02 asphalt_02 concrete_pavement painted_plaster_wall
zack_test/tools/bk_get.sh "car" c3c28d91 /tmp/claude-0/assets/bk   # Audi (BlenderKit, bepul)
mkdir -p /tmp/claude-0/tools && (cd /tmp/claude-0/tools && npm i --silent @gltf-transform/cli@4.1.1)
/tmp/claude-0/tools/node_modules/.bin/gltf-transform copy /tmp/claude-0/assets/bk/c3c28d91.glb /tmp/claude-0/assets/bk/c3c28d91_u.glb
```
Render: `OUT=/tmp/claude-0/frames/ SAMPLES=14 /tmp/claude-0/bvenv/bin/python -I zack_test/scene3.py --render`
(sinov uchun: `FRAMES=30,120,200 PCT=35`). 50% (540x960) da bir kadr taxminan 15–25 soniya.

## Manbalar (login kerak emas)

- **Qahramonlar va harakat:** HF dataset `Linzhan/Mixamo-Animations-Characters` (114 qahramon, 2317 mocap).
  Ro'yxat: `characters.csv`, `metadata.csv`; ko'rish uchun `character_tpose/*.png`, `animation_motion_render/*/v000.mp4`.
- **Muhit:** Poly Haven (CC0): HDRI, teksturalar, mebel.
- **Mashina va boshqa modellar:** BlenderKit bepul assetlari (`is_free:true`, gltf).
- **Ishlamaydi:** Mixamo saytining o'zi va Sketchfab (login kerak), Daz va Character Creator (Windows dasturi).
  MPFB2 kodini ishga tushirishni xavfsizlik tizimi bloklaydi.

## Ma'lum tuzoqlar

- Skriptlarni `python -I` bilan ishga tushir (`inspect.py` kabi nomlar stdlib'ni to'sib qo'yadi).
- Mixamo FBX import qilingach, `arm.animation_data.action = None` qil, aks holda T-poza NLA'ni bosib qo'yadi.
  Blender 5'da NLA strip uchun `strip.action_slot = act.slots[0]` kerak (`mixchar.py` buni qiladi).
- Mixamo 30 fps, sahna 24 fps: strip scale = 0.8 / speed.
- `Entering_Car`: qahramon mashina yo'nalishiga qarab turadi, eshik uning **chap** tomonida bo'ladi.
- BlenderKit glb fayllari Draco bilan siqilgan, bpy g'ildiragi ularni ocha olmaydi: avval `gltf-transform copy` qil.
- Poly Haven API'da modellarda ham `Diffuse` kaliti bor, turini `/info/<id>` dagi `type` bilan aniqla.
- Ovoz fayli nomi mazmunini aks ettirmasligi mumkin: avval Whisper bilan matnga o'gir
  (`faster-whisper`, `medium`, `language="uz"`, `word_timestamps=True`) va kadrlarni so'z vaqtlariga bog'la.
  faster-whisper'ning PyAV'si bilan wav ochilmasa, audioni ffmpeg orqali numpy massiv qilib ber.
- Poly Haven API `User-Agent` sarlavhasisiz 403 qaytaradi (`ph_get.py` buni qo'yadi).
- `rock_moss_set_01` kabi `*_set_*` modellari bitta tosh emas, 10 m+ ga yoyilgan to'plam: kadrni to'sib qo'yadi.
- `primitive_*_add(rotation=...)` bilan yasalgan mesh'ni `join` qilgach `transform_apply` qil, aks holda
  ob'ektning o'z burilishi qoladi va mesh kutilgan o'q bo'ylab yo'nalmaydi.
- Mixamo `mixamorig:Head` suyagi o'qlari (dunyoda, masshtabsiz): X = qahramonning chapi, Y = tepa, Z = old.
  Boshga narsa yopishtirish uchun bo'sh ob'ektga `CHILD_OF` (subtarget Head, `use_scale_*=False`, inverse = identity).
- Baland qoyalar (≥ 10 m) o'yiqda quyoshni to'liq to'sadi: 5–6 m yetarli, quyosh balandligi ≥ 55°.
- 4 yadroli muhitda 540x960, 10 sample: ~15 s/kadr. Uzoq render uchun `nohup setsid ... &` va
  `use_overwrite=False` + `use_placeholder=True` (to'xtasa, qayta ishga tushirsa davom etadi).
- Makro kadrlarda (ko'z, hasharot) kamera `clip_start` ni 0.001 qil: sukut bo'yicha 0.1 m, undan yaqin hamma narsa kesilib ketadi.
- Blender 5'da `shape_key_add(from_mix=False)` yangi kalitning qiymatini 1.0 qiladi: darhol `kb.value = 0` qil.
- Principled `Subsurface Scale` sukut bo'yicha 0.05 m: kichik ob'ektlarda (ko'z, chuvalchang) 0.0005 atrofida qo'y, aks holda tekstura yuvilib ketadi.
- Mixamo qahramonlari root burilishi 0 da -Y tomonga qaraydi (+Y ga qaratish uchun 180°).
- Kesishlarda (kamera markerlari) motion blur qo'shni kadrni aralashtirmasligi uchun `motion_blur_position = "START"`.
- Petri idishidagi suyuqlik (transmission) ichiga botgan ob'ektlar qora chiqadi: suyuqliksiz qil yoki ob'ektni sirtdan chiqar.
- Mixamo `Crying` harakatida qo'llar yuzga ~25-kadrda yetadi: strip'ni kadr boshidan ~25 kadr oldin boshla.
- Blender 5.2'da Geometry Nodes modifier kirishlari `mod["Socket_1"]` emas: `getattr(mod.properties.inputs, "Socket_1").value`,
  keyframe: `x.keyframe_insert("value", frame=f)` (`burish/parts.py: key_mod`).
- Blender 5.2'da `Curve.use_uv_as_generated` yo'q: egri bo'ylab impuls uchun GN (Curve to Mesh + Spline Parameter -> "u" atributi),
  shaderda Attribute "u" (`parts.tube_group`).
- `o.parent = stansiya_empty` (masalan (20,0,0) da) qilinsa, bola dunyo koordinatasida ikki marta siljiydi: `matrix_parent_inverse` qo'y
  (`burish.py: _par`).
- Megan'ning `Body` meshi faqat bosh, qo'l, oyoq: kiyim ostida tana yo'q. Vannada futbolka materialini teri rangiga almashtir, shim/krossovkani yashir.
- Qo'l pozasi: `RightForeArm` ga IK (`use_tail=True`, chain 2), `RightHand` ga DAMPED_TRACK (Y = barmoqlar) + LOCKED_TRACK (TRACK_Z = kaft);
  barmoq bukish: TRANSFORM constraint, mahalliy X +65°.
- Makro (1–10 sm) kadrlarda f/4–11 da fokus juda yupqa: f/22 qo'y, lens ≤ 50 mm.
- Og'ir GN/Solidify modifikatorlarini `show_viewport=False` qil: skriptdagi `frame_set` sikllari 6 daqiqadan bir necha soniyaga tushadi.
- Ovoz fayl nomi yana mos kelmadi ("Neytron yulduzi..." -> barmoqlar burishishi): har doim Whisper bilan tekshir.
- Uchinchi marta ham ovoz fayl nomi mos kelmadi ("Quyosh qancha jarang" -> ko'zdagi qizil dog'). Whisper'siz kadr rejasi tuzma.
- `box(..., loc, parent=root)` da `loc` parent fazosida: `parent` berilganda dunyo koordinatasini (`LX + ...`) emas, mahalliy (0, 0, z) ber.
- Adam (Mixamo) materiallari: `Ch08_body` = teri, `Ch08_body1` = kiyim (hoodie/shim). Yuzni qizartirish uchun nom `_body` bilan tugashini tekshir.
- Mixamo harakati ustiga qo'shimcha egilish (aksirish, engashish): alohida action + NLA strip `blend_type="COMBINE"`, quaternion kalitlar
  (`koz_qon.py: pose_layer`). Suyak mahalliy +X atrofida musbat burchak = oldinga egilish; 60° dan oshsa kamera faqat sochni ko'radi.
- Shaffof tomir devori: Transmission ichidagi narsalarni kulrang qiladi; Transparent + Principled ni Layer Weight (Facing) bilan aralashtir.
- 540x960, 10 sample, makro ko'z kadrlari (kipriklar + DOF): ~20 s/kadr.
- To'rtinchi marta: "Quyosh qancha jarang" nomli boshqa wav (41.7 s) Quyoshga tikilish/to'r parda kuyishi haqida chiqdi. Har doim Whisper.
- Bitta `bmesh` ga minglab `create_cone`/`create_uvsphere` qo'shish juda sekin (10+ daqiqa): bitta prototip yasab,
  vertex/face'larni ro'yxatga yig'ib `me.from_pydata` qil (`quyosh.py: proto`), 3000 hujayra ~4 s.
- Sahnani qurish sekin bo'lsa: `TRACE=60` (faulthandler) qaysi qatorda turganini ko'rsatadi; py-spy bpy bilan ishlamaydi.
- `vis()` bir ob'ektga ikki marta chaqirilsa (avval ota-ona recursive, keyin bola), eski kalitlar qoladi: kalitlarni har doim barcha
  kadr chegaralarida qo'y (`quyosh.py: vis`), keyingi chaqiruv to'liq bosib yozadi.
- Emission 20+ kuchli rangli nurlar AgX'da oq bo'lib ketadi: binafsha uchun (0.35, 0.08, 1.0) va kuch 4–6.
- Mixamo boshi tepaga qaraganda (Head/Neck -X) `Head` suyagining Y o'qi oldinga og'adi: ko'zoynak (0, 0.1, 0.142), yon tomondan
  emas, old-yon tomondan suratga ol (yon tomondan linza ko'rinmaydi).
- POV "qora dog'": kameraga 0.02 m da yopishgan tekislik, o'lchami 0.02*6.75/lens; o'sha kamerada DOF o'chiq bo'lsin, aks holda dog' yo'qoladi.
- Lupa/qog'oz kadrlarida Quyosh lampasini tik tepaga bur va nuqtadagi point light'ni 0.3 W dan oshirma, aks holda kadr oqarib ketadi.
- 540x960, 10 sample, bu loyiha: ~18 s/kadr (1001 kadr ~5 soat).
- ffmpeg bloom: `blend=all_mode=screen` ni YUV da qilma (U/V kanallar ham "screen" bo'lib, butun video binafsha bo'ladi):
  avval `format=gbrp`, yorqin qismni `lutrgb` bilan ajrat, blenddan keyin `format=yuv420p` (`quyosh/montaj.sh`).
- Beshinchi marta: "Quyosh qancha jarang" nomli wav (31.5 s) singan yurak sindromi (Takotsubo) haqida chiqdi. Har doim Whisper.
- Mixamo `Dying_6` va `Hit_Reaction_6` boshida qo'llar yoyilib/boks holatida: "ko'krakni changallash" ko'rinmaydi. O'rniga `Sad_Idle` +
  `ForeArm` IK (nishon `Spine2` bo'sh ob'ektiga bola, chain 2, `use_tail`, influence kalitlari) + umurtqa egilishi (COMBINE qatlam), `yurak.py: CLUTCH`.
- Yurak: BlenderKit "Stylized Human Heart" (652dce3c, bepul, 0.08 m, cho'qqisi -Z da, old tomoni -Y). x10 qilib `transform_apply`, so'ng
  shape key'lar (asos/cho'qqi qisqarishi, cho'qqining sharsimon shishishi) va har kadrga "lub-dub" kalitlari.
- 9:16 (`sensor_fit=VERTICAL`, 24 mm) da gorizontal ko'rish burchagi tor: 45 mm da 2.6 m dan atigi ~0.78 m ko'rinadi. Ikki ob'ektni yonma-yon
  ko'rsatish uchun 26 mm dan kengroq ob'ektiv yoki uzoqroq masofa kerak.
- `Material.use_nodes = True` bilan qo'yilgan qutidagi WAVE + SUBSURF parda (kalta box) yorug'da oq "taxta" bo'lib chiqadi: oddiy to'q rangli box yetarli.
- 540x960, 10 sample, bu loyiha (xona + Kate, yurak, tomir): ~11 s/kadr (757 kadr ~2.3 soat).

