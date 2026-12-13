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
# (Ko'zga super yelim misoli: zack_test/tools/get_yelim.sh, sahna zack_test/yelim/yelim.py — makro ko'z eye.py, ko'z kesimi (cutaway), timelapse)
# (Ko'z qovog'i uchishi misoli: zack_test/tools/get_qovoq.sh, sahna zack_test/qovoq/qovoq.py — qovoq shape key twitch.py, rentgen nerv + halqa mushak)
# (Uyqu falaji misoli: zack_test/tools/get_falaj.sh, sahna zack_test/falaj/falaj.py — rentgen tana + asab tolalari + qora sharpa)
# (Magnit yutish misoli: zack_test/tools/get_magnit.sh, sahna zack_test/magnit/magnit.py, subtitr zack_test/magnit/subtitr.py)
# (Illyuminator misoli: zack_test/tools/get_samolyot.sh + get_illyuminator.sh, sahna zack_test/illyuminator/illyuminator.py)
# (Phineas Gage misoli: zack_test/tools/get_mixamo_gage.sh, sahna zack_test/gage/gage.py, montaj zack_test/gage/montaj.sh)
# (Ebbi/ko'z chuvalchangi misoli: zack_test/tools/get_ebbi.sh, sahna zack_test/ebbi/ebbi.py, makro ko'z/pashsha/barmoq: zack_test/ebbi/eye.py)
# (Og'iz ochib uxlash -> tishlar misoli: zack_test/tools/get_tishlar.sh, sahna zack_test/tishlar/tishlar.py — Megan og'zi ochiq (jaw shape key), makro og'iz x10, bakteriyalar)
# (Bosh urilganda uchqunlar misoli: zack_test/tools/get_uchqun.sh, sahna zack_test/uchqun/uchqun.py — shkaf eshigiga urilish, rentgen miya + ensadagi ko'rish markazi, neyronlar, yulduzchalar, ZUCK FILMS logosi montaj.sh da)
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
- Whisper o'zbekcha ovozni qozoqcha deb aniqlashi mumkin: `language="uz"` ni doim aniq ber.
- `pip install faster-whisper` osilib qolsa (CPU 0%), to'xtatib `--timeout 30` bilan qayta ishga tushir.
- `Drinking` harakatida idish **chap** qo'lda (`LeftHand`). Narsani tik ushlatish uchun: kaftga `CHILD_OF` bo'sh ob'ekt,
  narsaning o'ziga esa faqat `COPY_LOCATION` (`use_offset=True`), burilishini o'zing qo'y (`muzlash.py: coneR`).
- `Agony` da qahramon qattiq egilib, yuzi yerga qaraydi: yaqin plan uchun `Focus` ning birinchi 2.5 s i (tik turib boshini ushlaydi).
- Rentgen bosh ichiga organ qo'yish (tanglay, til, tishlar): qismlarni mahalliy koordinatada yasab, `Head` ga bog'langan
  bo'sh ob'ekt ichiga `scale=0.1`, `rotation=(-90°,0,0)` bilan joylash (sahna o'qlari: -Y old, +Z tepa) — `muzlash.py: build_mouth`.
  Kamerani boshga `COPY_LOCATION` qilingan rig'ga bog'la, shunda u bosh bilan birga yuradi.
- 45% (486x864), 8 sample: ko'cha ~15 s, rentgen bosh ichidagi og'iz ~30 s/kadr (shaffof qatlamlar sekin).
- Hiqichoq (hiccup) uchun Mixamo'da tayyor harakat bor: `Drunk_Idle_Variation` ("Drunk Idle Variation Hiccup"), silkinish
  strip boshidan ~13 kadrdan keyin. Yetarlicha sezilmaydi: `root` ga 1–2 kadrlik qo'shimcha tepaga/orqaga silkinish kalitini qo'sh (`hiqichoq.py: JOLTS`).
- `Drinking` da bankani `LeftHand` ga `CHILD_OF` qilib, banka o'qini qo'lning X o'qiga burish kifoya (`rotation=(0, 90°, 0)`), `speed=0.6` bilan
  og'izda ~45 kadr turadi.
- Shaffof bo'lmagan quvur (traxeya) ichidagi zarralar ko'rinmaydi: quvur materialiga `Alpha` 0.4 qo'y.
- `bpy.data.objects.new` bilan yasalgan ob'ektga `matrix_parent_inverse = parent.matrix_world.inverted()` ni `view_layer.update()` siz
  qo'yma (matritsa hali birlik bo'ladi, ob'ekt ikki marta siljiydi) — oddiy `o.parent = p` va mahalliy koordinata yetarli.
- 45% (486x864), 8 sample: mehmonxona/studiya/rentgen ~12 s/kadr (960 kadr ≈ 3 soat).
- Mixamo FBX importi sahnani **30 fps** ga o'zgartiradi: har `load_character`/`load_action` dan keyin `sc.render.fps = 24` qil,
  aks holda NLA strip masshtabi 1.0 bo'lib qoladi va GN `Scene Time` (yomg'ir/qor) noto'g'ri vaqtni beradi (`qulf.py: A_`).
- Yomg'ir/qor uchun GN zarralarini aylantirma (modulo): aylangan tomchi motion blur'da butun kadr bo'ylab chiziq beradi.
  Har tomchi kadr davomida bir marta tushsin (ustun balandligi = H + tezlik × davomiylik) — `qulf.py: precip`.
- Kesim (cutaway) uchun boolean kesuvchilarni ob'ektni ota-onaga (`parent`) bog'lashdan **oldin** qo'lla: kesuvchilar dunyo
  koordinatasida bo'ladi.
- 45% (486x864), 8 sample: hovli/makro/kesim studiyasi ~7.5 s/kadr (963 kadr ≈ 2 soat).
- BlenderKit illyuminator (7250f009) ichki oq qopqog'ini **material nomi** (`Circle.002_Baked`) bo'yicha o'chir: har importda ob'ekt
  qayta nomlanadi (Circle.008...), `name.startswith("Circle.002")` faqat birinchisini topadi va derazalar oq bo'lib qoladi.
  Paketda 2 m lik `Cube` ham bor: `max(o.dimensions) > 1` ni ham o'chir (`illyuminator.py: is_cover`).
- `Falling_Into_Pool_2`, `Edge_Slip` kabi "chetdan" harakatlarda Hips 0.5–1.3 m baland yozilgan: root z ni pasaytir yoki boshqa harakat tanla.
- Salonda o'rindiq qadami 0.82 m: kamera oldingi qator suyanchig'i (x = qator − 0.5) ortida qolsa, kadrni to'sadi.
  Yaqin plan uchun kamerani x ∈ [qator − 0.45, qator − 0.3] yoki z ≥ 1.4 ga qo'y.
- Deraza yonidagi to'ldiruvchi AREA chiroq kameraga oq to'rtburchak bo'lib ko'rinadi: `visible_camera = False`.
- `P.crack_strip` zigzagi 1.2 sm qat'iy: kichik oyna uchun yoriqni 3x yasab `scale = 1/3` qil.
- Matnni kadrga qarab o'zgartirish (harorat ekrani): `frame_change_pre` handler ichida qiymatni animatsiyadan emas, kadr raqamidan hisobla.
- Bu sahnada 30%, 6 sample: ~10 s/kadr (hajmli tuman bilan ham).

- `Sitting_Drinking` ("having a seat") da qahramon o'tirishdan oldin 180° buriladi: o'tirgan qismida root'ni 180° bur.
  O'ng qo'l og'izga asl ~260–340-kadrda yetadi.
- `Laying_Moaning` da Hips 1.08 m (karavot balandligi), `Laying_3` da 0.07 m; ikkalasida bosh +Y tomonda.
- Harakatlanuvchi bo'sh ob'ektga (zambil) `_par` (matrix_parent_inverse) bilan bola qo'shishdan **oldin** location keyframe qo'yma:
  bo'sh ob'ektni (0,0,0) da yasab, qismlarni qo'shib, keyin harakatni kalitla.
- Rentgen organlar ichidagi magnit ko'rinishi uchun organ materialini 50% Transparent bilan aralashtir, magnitga emissiya ber.
- Subtitr (so'ralsa): Whisper tokenlari ba'zan ikki so'zni birlashtiradi ("ikkhil", "shuyirda") yoki bitta so'zni bo'ladi
  ("kiçki inna", "nersi lar"): `magnit/subtitr.py` dagi FIX ro'yxatini tokenlarga 1:1 mosla ("+" = oldingiga qo'shish, "_" = bo'shliq).
  Shrift: Inter ExtraBold (`fontsdir=/usr/share/fonts/opentype/inter`).
- 40% (432x768), 8 sample: mehmonxona ~9 s/kadr.
- `use_persistent_data = True` bilan uzun renderda rentgen nusxalar (`slot.link="OBJECT"`) dan keyingi kadrlarda Megan tanasi
  qop-qora chiqdi (kasalxona kadri), alohida render qilinganda to'g'ri. Montajdan oldin har kadrdan namuna ol; buzilgan oraliqni
  o'chirib `RANGE=a,b` bilan yangi jarayonda qayta render qil.
- Mixamo'da aksirish harakati yo'q: `aksirish.py: sneeze()` — Spine1/Spine2/Neck/Head ga qo'shimcha burilish kalitlari, alohida harakatga
  yozib NLA track'ga `blend_type="COMBINE"` bilan qo'yiladi. Aktiv harakatni COMBINE qilma: constraint `influence` kalitlari ham o'sha
  harakatga tushadi va qo'shilib ketadi.
- Brian (Mixamo) Head fazosida (X chap, Y tepa, Z old; boshlanishi ~1.57 m): burun uchi (0, 0.052, 0.15), tepa y=0.19.
  Yuz nuqtalarini taxmin qilma, mesh'dan o'lcha (`aksirish.py: HY/HZ`).
- Qo'lni yuzga olib borish: IK nishoni bo'sh ob'ekt, uning bir nechta `COPY_LOCATION` (yuz/tomoq/tirsak) ta'siri kalitlanadi; qo'l
  ko'tarilishidan oldin nishon allaqachon joyida bo'lsin, aks holda bilak (0,0,0) dan uchib keladi (`aksirish.py: drive`).
- Tirsakka aksirish: o'ng bilak boshning chap-old tomonida (Head (0.16, 0.03, 0.12)), alohida IK + pole (Head (-0.25,-0.25,0.5)), `pole_angle=90°`.
- `P.pulse_material` impulsdan keyin butun quvur bo'ylab "iz" (trail) qoldiradi: o'chirish uchun `glow` ni -1.5 ga kalitla va
  materialni emissiyaga qarab Transparent bilan aralashtir (`aksirish.py: pulse_tube`).
- `Laying_Idle` strip'ini `repeat` bilan kadrdan oshirib yuborma: keyingi kadrda qahramon tik turish o'rnida yotib qoladi.
- Ko'chada trotuar 0.14 m baland: qahramon root z ni ham 0.14 qil.
- 40% (432x768), 8 sample: mehmonxona/ko'cha/rentgen ~10 s/kadr (1340 kadr ≈ 3.7 soat).
- `_par` (matrix_parent_inverse) bilan bog'langan qismlar dunyo koordinatasida qoladi: bo'sh ob'ekt (BED) ga mahalliy (0,0,z) berilsa,
  ular (0,0,0) ga — boshqa xonaga — tushadi. Bo'sh ob'ektni (0,0,0) da yasab, joylashuvni `BED + (x,y,z)` qilib ber (`aksirish.py: bl`).
- `Laying_Idle` da Hips root'dan ~1.07 m baland: karavotga yotqizish uchun root z = matras usti − 0.95.
- Batut misoli: `zack_test/tools/get_trampolin.sh`, sahna `zack_test/trampolin/trampolin.py` (choyshab egilishi shape key "dip" = metr,
  prujinalar kadrma-kadr `aim_spring`, sakrash fizikasi `hop_track`, tovush uchun tegish kadrlari `EVENTS=...json`).
- Remy (Mixamo) 2.1x katta yozilgan: root `scale=0.47`; mocap Hips siljishi esa yarmiga qisqaradi (o'tirishda root'ni ~0.2 m qo'shimcha tushir).
- `primitive_cube_add(location=...)` + `transform_apply(scale=True)` dan keyin mesh mahalliy z si joylashuvga siljigan chiqdi: "origin pastda"
  qilish uchun `v.co.z -= min(z)` ishlat, `+= h/2` emas.
- Devor ichiga yashiringan o'sadigan bo'lak (devorni "ko'tarish") devor bilan bir xil qalinlikda bo'lsa, yuzlar ustma-ust tushib devor qop-qora chiqadi:
  bo'lakni 1–2 sm yupqaroq qil. Ob'ektni `scale` bilan o'stirma (BOX tekstura cho'ziladi / qora) — joylashuvini kalitla.
- Basseyn: katta yer tekisligi suv sathidan baland bo'lsa suvni yopib qo'yadi — Boolean bilan teshik och. Kaustika o'chiq bo'lgani uchun
  suv osti qop-qora: suv materialida `Is Shadow Ray` -> Transparent BSDF aralashmasi.
- To'r (batut, futbol darvozasi): Wireframe modifikatori qop-qora devor bo'lib chiqdi; silindr koordinatasidan (atan2, z) PINGPONG chiziqlar bilan Alpha ber.
- 40% (432x768), 8 sample: hovli (HDRI, shaffof suv) ~7 s/kadr (1332 kadr ≈ 2.6 soat).
- Uyqusizlik misoli: `zack_test/tools/get_uyqusizlik.sh`, sahna `zack_test/uyqusizlik/uyqusizlik.py` (yotoqxona + rentgen bosh +
  mikro dunyo: neyronlar, mikroglia, astrotsit, sinapslar; miya "yeyilishi" materiali `brain_mat` — "eat" qiymati).
- Whisper o'zbekchani kirill/qozoq yozuvida chiqarishi mumkin: `initial_prompt` ga lotin yozuvidagi birinchi gapni ber; noaniq
  bo'laklarni `-ss/-to` bilan alohida qayta o'gir.
- `box()` (8 burchakli kub) cho'qqilarini egish butun ob'ektni siljitadi: avval `bmesh.ops.subdivide_edges(cuts=10, use_grid_fill=True)`.
- `Laying_Sleeping`: root z = matras usti − 0.95 (bosh yostiqda). Megan'ning shimi ko'rpadan chiqsa, karavot kadrlarida shim/krossovkani yashir.
- `P.pulse_material` ni takrorlanuvchi impuls bilan ishlatganda "iz" (trail ×4) doimiy yorug'lik beradi va tola oqarib ketadi: o'sha MULTIPLY ni 0 qil.
- `Typing`: Hips 0.56, qo'llar root'dan y −0.5, z 0.78 (stol usti ~0.72). `WoodenTable_01` 0.55 m: z bo'yicha 1.3x.
- 40% (432x768), 8 sample: yotoqxona/mikro dunyo ~9 s/kadr (1044 kadr ≈ 2.6 soat).
- Ovoz fayli yana mos kelmadi (so'rov "mashina" haqida, ElevenLabs mp3 esa uyqu falaji haqida): sahnani **ovoz matniga** qarab qur.
- Blender 5'da POINT chiroqlar kameraga oq shar bo'lib ko'rinadi (qora fonda ayniqsa): `l.visible_camera = False` (`falaj.py: point`).
- AgX Punchy'da to'yingan qizil emissiya (kuch ≳ 3) oq bo'lib chiqadi: qizil ko'z/nuqta uchun 1–2.5 yetarli.
- `Laying_Sleeping`: qahramon yonboshlab yotadi, yuzi +X tomonda (Head Z = +X), qo'llar Hips'dan ~0.19 m baland; `Laying_Breathless` da bosh ~0.25 m ko'tariladi
  (shu kadrlar uchun yuz nuqtasini alohida o'lcha: `falaj.py: FACE2`).
- Parasite (Mixamo) ~2 m, `LeftEye`/`RightEye` va `JawDowm` suyaklari bor (jag'ni mahalliy X bo'yicha ochish). Qop-qora sharpa: base 0.002,
  roughness 1.0, Specular IOR Level 0.05 + Fresnel binafsha chet emissiyasi; aks holda kulrang ko'rinadi.
- Mavjudotni ko'krakka o'tqazish: `Crouching_Idle`, root 180°, `scale=0.92`, z = matras − 0.22. Yondan kamera mavjudot tanasiga to'sib qoladi:
  tepa-yondan (+X +Y, ~1 m) yoki bosh tomondan (karavot suyanchig'i oldidan) yuzga qarat.
- 40% (432x768), 8 sample: yotoqxona/rentgen/tush ~11 s/kadr (1176 kadr ≈ 3.6 soat).
- Megan'da ko'z suyagi yo'q, ko'z va qovoqlar `Body` mesh'ida: qovoq uchishi uchun dam holatida (root (0,0,0)) shape key yasa
  (`qovoq/twitch.py`): chap ko'z markazi dunyoda (0.033, -0.133, 1.624), Head fazosida (0.033, 0.088, 0.135); ko'z soqqasi alohida
  orol — faqat eng katta orol vertekslarini sur. Body va Eyelashes ga bir xil maydon, qiymat 1 ≈ 1.6 mm (makroda yaxshi ko'rinadi).
- Ghost (rentgen) nusxalar `o.copy()` mesh'ni ulashadi: shape key animatsiyasi rentgenda ham ko'rinadi.
- O'tirgan qahramonga tik turgan harakatni (Crying, Drinking, Yawn) berish: action nusxasidan Hips va oyoq kanallarini o'chir
  (`qovoq.py: upper`), NLA da pastdagi Typing oyoqlarni ushlab turadi.
- Nerv bo'ylab "soniyasiga o'nlab" impuls: `fract(u*count - phase)` poyezd materiali, `phase` ni chiziqli kalitla (`qovoq.py: train_mat`).
- 40% (432x768), 8 sample: mehmonxona/rentgen bosh ~10 s/kadr (1186 kadr ≈ 3.3 soat).
- Ovoz fayli yana so'rovdagi misolga mos kelmadi (so'rov: ona/mashina misollari, mp3: ko'zga super yelim): Whisper bilan tekshirib, sahnani ovoz matniga qur.
- `vis(ota, ...)` (recursive) bolalarning `hide_render` kalitlarini o'chirib qayta yozadi: bolaga alohida `vis` ni otadan **keyin** chaqir
  (yelim.py: barmoqlar `eroot` ichida hamma makro kadrda ko'rinib qolgan edi).
- Megan'ning yopiq (yopishgan) ko'zi: ko'z soqqasi orolini (`twitch._islands`, EYE_W ga eng yaqin kichik orol) nusxalab,
  (0.0324, -0.1185, 1.6211) atrofida 1.14x kattalashtirib teri materiali ber; ustiga Head fazosida kiprik/yelim chizig'i (`yelim.py: lidcap, lline`).
- Shisha/naycha yorlig'i: naycha uchi tepada turganda matn to'g'ri o'qilishi uchun matn burilishi (90°, 180°, 0) (mahalliy -Y yuz).
- Makro kadrda kadr kengligi = masofa × 13.5 mm / lens (vertikal sensor 24 mm, 9:16): 10 sm, 42 mm da atigi 3 sm —
  barmoq (1.6 sm) "oq tosh" bo'lib ko'rinadi. Narsalarni kadr kengligiga qarab joylashtir.
- `bpy==5.2.3` o'rnatish yana osilib qoldi: `--timeout 30` bilan qayta ishga tushirish yordam berdi.
- 40% (432x768), 8 sample: mehmonxona/makro ko'z/kesim (yuzlab hujayra sferalari) ~5 s/kadr.

- Ko'zni ishqalash misoli: `zack_test/tools/get_ishqalash.sh`, sahna `zack_test/ishqalash/ishqalash.py` (xona + rentgen bosh: BlenderKit
  ayol bosh suyagi `49c13194`, ko'z olmalari, ko'rish nervlari, miya; makro ko'z; 10x kesim: shox parda yupqalashishi = Solidify `thickness`,
  keratokonus = "cone" shape key, yoriq = Voronoi `DISTANCE_TO_EDGE`; POV fosfenlar shader'i; operatsiya xonasi).
- Ovoz fayli nomi yana mos kelmadi ("koinotdagi ovoz, quyosh..." -> ko'zni ishqalash): Whisper bilan tekshir, sahnani matnga qur.
- `o.copy()` (rentgen nusxa) asl ob'ektning **harakatini ulashadi**: `vis(nusxa, XR)` asl tananing `hide_render` kalitlarini ham qayta yozadi
  (xonada Megan yo'qolib, faqat kipriklari qoldi). Nusxadan keyin `g.animation_data_clear()` qil, keyin ikkalasiga alohida `vis`.
- Bu bpy'da `primitive_plane_add(location=L, rotation=R)` + `transform_apply(scale=True)` joylashuvni ham mesh'ga yozadi (ob'ekt (0,0,0) da qoladi),
  keyin burilish mesh'ni dunyo boshi atrofida aylantirib uzoqqa olib ketadi: plane'ni (0,0,0) da yasab, apply'dan keyin `location`/`rotation` ber.
- BlenderKit bosh suyagi `49c13194` (Draco, 386k vertex): mahalliy -Y old, +Z tepa; Megan `Head` fazosiga `rotation=(-90°,0,0)`,
  `scale=0.8`, joylashuv (0, -0.012, 0.034) — ko'z kosalari Megan ko'zlariga tushadi. Paketdagi `Text.*` ob'ektni o'chir.
- `Crying`: qo'llar ko'zda ~31–75-kadr (30 fps); uzoq ishqalash uchun shu bo'lakni `use_reverse` bilan oldinga/orqaga zanjir qil (sakrash yo'q).
- `Laying_Idle` (inplace=False): Hips 1.08, bosh +Y da 0.55; operatsiya stoli 0.88 da root z = -0.1.
- Shaffof (transmission ≥ 0.7) yupqa shox parda qora fonda ko'rinmay qoladi: 0.4 + emissiya.
- 40% (432x768), 8 sample: xona/rentgen/kesim ~10 s/kadr (1056 kadr ≈ 3 soat).

- G'oz terisi 2 misoli (`zack_test/goz2/goz2.py`): eski sahnani (`goz/goz.py`) **yangi ovozga qayta vaqtlash** — sahna eski vaqt
  chizig'ida quriladi, render `NEWMAP` (yangi a..b -> eski c..d) bo'yicha `sc.frame_set(int, subframe=...)` bilan. Yangi kadrlar
  (xona) eski NF dan keyingi bo'sh oraliqqa (1101..) qo'yiladi. Mavzu oldin qilingan bo'lsa, shu usul bilan tez yangi video chiqadi.
- Ovoz fayli nomi yana mos kelmadi ("koinotdagi ovoz... studio_12" -> g'oz terisi): har doim Whisper bilan tekshir.
- `goz.py` kabi eski skriptlarda FBX importidan keyin fps 24 ga qaytarilmagan: `mc.load_character/load_action` ni o'rab, har chaqiruvdan
  keyin `sc.render.fps = 24` qil (`goz2.py` boshida).
- `Sitting_Disbelief` da qo'llar boshga boradi (quloqchinni yopadi, "qayg'u" ko'rinadi). Musiqadan ta'sirlanish uchun `Sitting_Idle_4` +
  Neck/Head ga `rotation_quaternion` kalitlari (X o'qi atrofida −10..−20° = bosh orqaga) alohida harakatda, NLA `blend_type="COMBINE"`.
- `Sofa_01` o'rindig'i ~0.38 m, chuqurligi y −0.3..0.36 (old −Y): `Sitting_Idle_4` (Hips 0.6) uchun root z = −0.12, y = +0.12 (divan y=0.2 da).
- Megan quloqchini (Head fazosi, X chap/Y tepa/Z old): kosachalar (±0.093, 0.072, 0.02) r=0.042, kamar yoyi markazi y=0.085, radius 0.1/0.125.
- 9:16 kadrda keng teri kesimi (16 birlik eni) ingichka chiziq bo'lib, tepa-past qora qoladi: kamerani 6–7 birlikka yaqinlashtirib 1–2 follikulani ol.
- 50% (540x960), 10 sample: ko'cha/makro/kesim/o'rmon/xona ~7–12 s/kadr.

- Aylanish/bosh aylanishi misoli (`zack_test/aylanish/aylanish.py`, assetlar `zack_test/tools/get_aylanish.sh`): xona + rentgen bosh
  (ichki quloq labirinti `build_labyrinth`: 3 yarim doira kanal + ampula + chig'anoq), kattalashtirilgan kanal (halqa, suyuqlik
  zarralari, krista, tukchalar, kupula — devor/suyuqlik burchagi va kupula egilishi kadrma-kadr), patnisdagi istakan choy (inersiya).
- Ovoz fayli nomi yana mos kelmadi ("koinotdagi ovoz... studio_17" -> aylangandan keyin bosh aylanishi): Whisper bilan tekshir.
- `Spin_In_Place`: bitta to'liq aylanish harakat kadrlari 7–31 (boshida/oxirida yaw deyarli bir xil) — `src=(7,31)`, `speed=1.6` bilan
  halqa = 12 kadrda bir aylanish; 31–92 da to'xtab, qo'llari boshida. `Falling_Down` (`inplace=False`) orqaga ~1.2 m, chapga ~0.9 m siljiydi.
- Megan chap qulog'i Head fazosida (0.087, 0.076, 0.028) m (mesh'dan o'lchangan); ichki quloq ~(±0.055, 0.072, 0.005).
- Bezak halqasi uchun `primitive_cylinder_add` qopqoqlari (n-gon) istakan tepasini yopib qo'ydi ("yulduz" naqsh): qopqoqlarni o'chir.
  `bmesh.from_mesh` dan keyin `face.normal` ga ishonma (yuzni o'chirish uchun koordinata bo'yicha tanla).
- Ichida suyuqlik bor shisha: Solidify + IOR 1.45 + transmission choy -> devor qop-qora. Yupqa shisha (Solidify'siz, IOR ≈ 1.06) tiniq chiqadi;
  choy yuzasi alohida noshaffof to'q disk bo'lsin (limon/barglar ko'rinadi).
- Boshqa "dunyo"lar (x = ±30) dan xonaning katta tashqi tekisliklari (maysa 60 m) ko'rinib qoladi: xona ob'ektlariga `vis(o, ROOM + XR)` ber.
- 38% (410x730), 8 sample: xona/rentgen/kanal/choy ~15–20 s/kadr (shaffof qatlamlar ko'p).

- So'lak oqishi (ho'l yostiq) misoli (`zack_test/solak/solak.py`, assetlar `zack_test/tools/get_solak.sh`): yotoqxona tong/tun,
  stolda Typing, rentgen bosh (tishlar, til, jag' suyagi + bo'g'im atrofida aylanuvchi jag' guruhi, chaynov mushaklari "tense",
  so'lak bezlari + yo'llari, tomoq, yutish halqasi, ko'k so'lak tomchilari Head fazosidagi yo'llar bo'ylab), ho'l dog' — yostiq
  shader'ida "wet" radiusi, og'iz ochilishi — Body'ga "jaw" shape key.
- Ovoz fayli nomi yana mos kelmadi ("koinotdagi ovoz... studio_21" -> uyquda so'lak oqishi): Whisper bilan tekshir.
- Overlay (COMBINE) uchun o'lchashni **aktiv harakatga kalit qo'yib** qilma (`action_blend_type="COMBINE"` + keyin `keyframe_points.clear()`):
  overlay buzilib, Megan karavotda chalqancha yotib qoldi. Yo'nalishni alohida .blend da sinab, qiymatni qattiq yoz.
- `Laying_Sleeping` (MEG_BED): Megan **chap** yonboshda, yuzi +X va ~33° tepaga; gravitatsiya Head fazosida (0.83, 0.12, -0.55),
  pastki og'iz burchagi chap (+X). Boshni yostiqdan ko'tarish: overlay'da `Neck` mahalliy X +25° (~3.5 sm), `Head` X +12°.
- Megan og'zi (Head fazosi, mesh'dan): yoriq y ≈ 0.026, lab oldi z ≈ 0.157, burchaklar x ≈ ±0.023, burun uchi (0, 0.06, 0.173).
  Og'iz ochish: y < yoriq bo'lgan vertekslarni (0, 0.05, 0.035) atrofida X o'qi bo'yicha +6° burish (9° da lab teksturasi cho'zilib ketadi);
  ichiga qorong'i sfera qo'y.
- Yon yotgan boshda og'iz burchagi yostiqdan ~10 sm baland: yostiqni yuz oldida 4–5 sm bo'rttir (realistik, tomchi qisqaradi).
- Rentgen bosh (karavotda): oq choyshab/yostiq fonni yuvib yuboradi — rentgen kadrlarda xonani butunlay yashir, fon to'q ko'k.
  Bosh ichi kadrlarida kamera ≥ 0.5 m, lens ~30 (0.3 m da faqat mushak/jag' bo'lagi ko'rinadi).
- 40% (432x768), 8 sample: yotoqxona/rentgen bosh ~7 s/kadr (667 kadr ≈ 80 daqiqa).

- Achchiq qalampir misoli (`zack_test/qalampir/`, assetlar `zack_test/tools/get_qalampir.sh`): piyoz/ asosida oshxona
  (BlenderKit 984fd8f8 + "red hot chilli peppers on plate" 78949041), Megan og'zidan hajmli olov (`kitchen.mouth_fire`,
  `fire_material`), termometr + "36.6°C", ter/ko'z yoshi Head fazosida, stakan qo'lda (`glass_follow`), makro: qalampir ichi +
  kapsaitsin molekulasi (`macro.molecule`), til so'rg'ichlari + TRPV1 retseptorlar, nervlar, miya trevogasi, sut kaseini.
- Ovoz fayli nomi yana mos kelmadi ("koinotdagi ovoz... studio_24" -> achchiq qalampir): Whisper bilan tekshir.
- `mixchar.py` endi ikkala API'ni beradi: `load_character/load_action(file, inplace)/add_strip` va piyoz uslubidagi
  `import_character/load_action_path(path)/apply_action/bone_world`. piyoz/qalampir kodi `load_action_path` ishlatadi.
- Oshxona 984fd8f8: yuqori shkaflar tagi **yog'och**, z = 1.7, old cheti y = -0.34; muzlatkich x 0.91–1.61. Qahramon stol yonida
  (y -0.53) tursa, yuzga qaragan har kamera shu yog'och tagini kadrga oladi: Meganni y = -0.95 ga qo'y, kameralar uning oldida.
- Hajmli olov yorug' xonada xira/oq tutun bo'lib chiqadi: Principled Volume `Color` = qora, `Absorption Color` to'q sariq,
  zichlik past (heat×6), emissiya heat×60, kuch ×1.8 va o'sha kadrlarda `exposure -0.6`. Olovni kameraga to'g'ri yo'naltirma
  (DOF'da ulkan xira dog'): kamera yon-olddan (3/4).
- `Standing_Yell_2` 1- va 100+ kadrlarda cho'kkalab turadi, qo'llar yuz oldida (og'izni to'sadi): faqat 26–66 oralig'i.
- `Drinking` (chap qo'l): og'iz qo'l fazosida ~(0, 0.166, 0.0) — 90–130-kadrlar. Qalampir/narsani og'izga: `loc=(0, 0.095, 0.002)`,
  uchi +Y. Stakanni qo'lga qattiq bog'lash ichishda teskari egildi: har kadr kalitla (`kitchen.glass_follow`).
- Shaffof (transmission) ter/ko'z yoshi teri ustida kulrang halqa yoki metall munchoq bo'lib chiqdi: teri rangli, coat=1, juda silliq
  bo'rtiq qil (`shots.tear_mat`). Peshona (qoshdan yuqori) Head y 0.112–0.135; ko'z yoshi yo'li Head fazosida yuz yuzasidan.
- Makro sahnalar (emissiyali molekulalar, kuchli area chiroqlar) oqarib ketdi: `exposure` -1.0..-1.3.
- Shiftdan/devordan ko'rinmagan narsani topish: kameradan `scene.ray_cast` (view_frame burchaklari bo'yicha) — qaysi ob'ekt ekanini aytadi.
- 576x1024, 10 sample: oshxona ~20–35 s/kadr, til makro (olov tillari + molekulalar) ~80 s/kadr.

- Ko'z qatig'i misoli (`zack_test/qatiq/qatiq.py`, assetlar `zack_test/tools/get_solak.sh`): solak.py yotoqxonasi (tong/kunduz/tun,
  Megan yopiq ko'z qopqoqlari) + `yelim/eye.py` makro ko'z (`states={"blink": (0,1), "shut": (0,0.32)}`), shox parda ustida
  chang/o'lik hujayra/bakteriya zarralari (`EY.on_eye`), yopiq qovoq chizig'i `lidline()`, yosh + yog' tomchilari ichki burchakka
  oqadi, qobiq materiali "dry" (0 ho'l yaltiroq -> 1 quruq yorilgan sariq: Voronoi DISTANCE_TO_EDGE, koordinata shovqin bilan buzilgan).
- Ovoz fayli nomi yana mos kelmadi ("koinotdagi ovoz... studio_27" -> ko'z qatig'i): Whisper bilan tekshir.
- `zack_test/` va CLAUDE.md asosiy (main) branchda yo'q bo'lishi mumkin: oxirgi `claude/*` branchdan `git checkout origin/<br> -- CLAUDE.md zack_test/...`
  bilan ol (solak/yelim/qovoq kabi papkalar turli branchlarda; `gh api repos/.../contents/<yo'l>?ref=<br>` bilan qidir).
- `eye.py` qovog'ida "shut" holatda ichki burchak (x ≈ -W) tepasida vertikal qirra ko'rinadi: ekstremal makroda kamerani pastroqdan
  (burchakdan z −4..−5 mm) qo'y, qirra qobiq orqasida qoladi.
- Makro ko'z yorug'ligi (M_key 5, fill 2, top 2.5) AgX Punchy'da terini och-pushti qilib yuboradi: ~0.6x (3.2 / 1.1 / 1.4) yetarli.
  Tungi makro: ko'k (0.3, 0.48, 1.0) kalit 2.6 + orqadan ko'k rim.
- 40% (432x768), 8 sample: yotoqxona/makro ko'z ~11 s/kadr (669 kadr ≈ 2 soat).
- Yotoqxona (solak/qatiq) shifti ~2.6 m: `orbit(..., z0)` balandligi markaz z (~0.64) ga qo'shiladi — z0 ≤ 1.85, aks holda kran kadri
  shift ustidan boshlanib qop-qora chiqadi (sinov kadrlarida ko'rinmagan). To'liq renderdan keyin har kadr yorqinligini tekshir (PIL, o'rtacha < 8).

- Baliq qiltanog'i misoli (`zack_test/qiltanoq/`, assetlar `zack_test/tools/get_qiltanoq.sh`): qalampir oshxonasi (`kitchen.py` nusxasi) +
  `props.py` (protsedural qovurilgan baliq — yeyilgan joyida umurtqa/qovurg'alar, o'zbek noni — chekich naqshi + kunjut/sedana,
  oq likopcha, Megan ortidagi xona mebellari, IK `throat_grab`, `overlay_bends` yutish/yo'tal), `xray.py` (rentgen bo'yin: qizilo'ngach,
  traxeya, umurtqalar, qizil qiltanoq), `throat.py` (qizilo'ngach makro: qavatli devor shader'i — radius bo'yicha shilliq/shilliq osti/mushak,
  luqma bo'rtmasi = Displace + BLEND SPHERICAL tekstura luqma koordinatasida, tirnalish/yallig'lanish/qon izlari = kesmagacha masofa niqobi,
  endoskop qisqichi).
- Ovoz fayli nomi yana mos kelmadi ("koinotdagi ovoz... studio_29" -> tomoqqa qadalgan baliq qiltanog'i): Whisper bilan tekshir.
- Oshxona 984fd8f8 stol usti aslida z = 0.9404 (`kitchen.TOP = 0.935` eski): to'g'ridan-to'g'ri stolga qo'yilgan likopcha markazi
  stolga botib, marmar ko'rinib qoladi. Poly Haven `wooden_cutting_board` ~0.5 m — yonidagi likopchani yopadi.
- Rekvizit masshtabini kalitlashda (yo'qolishi uchun) asl masshtabga **ko'paytir**: `scale = 1.0` kaliti 4 sm lik bo'lakni 1 m qilib,
  kamerani to'sib qo'ydi (`qiltanoq/shots.py: scale_keys`).
- Kesimda (cutaway) narsa devor qavatlarini teshib o'tishini ko'rsatish: narsani kesim chetidan 2–4° ichkariga qo'y (`throat.THB = -31°`,
  kesim cheti -35°) — kesim yuzida yarmi ko'rinadi. Kesim tekisligining o'zini narsa orqali o'tkazish chalkash chiqdi.
- Tunnel ichi (endoskop) kadrida o'q bo'ylab uzoqdagi nuqta chiroq nam burmalarda yulduzsimon oq chiziqlar beradi: o'chir, yorug'lik
  kamera yonidan (radius ≥ 0.3).
- Megan `Neck` fazosi (yuzi +Y ga qaragan): X chap, Y tepa, Z old; bo'yin yuzasi markazi z ≈ 0.03, r ≈ 0.05; Head boshlanishi y ≈ 0.085.
  Qizilo'ngach z ≈ 0.02, traxeya z ≈ 0.047, umurtqalar z ≈ -0.006. Rentgenda qizilo'ngach `alpha` 0.5 — aks holda ichidagi qiltanoq ko'rinmaydi.
- Tik turgan yo'tal harakati yo'q: `Drinking` (src 88–126, speed 0.5) — musht og'izda + `cough_keys` (Spine/Neck/Head silkinishi, COMBINE).
- Og'izga solish kadri bilan chaynash oralig'ini tekshir: `chew(start > end)` hech narsa qilmaydi (4-kadr qayta render qilindi).
- 432x768 (576x1024 ning 75%), 8 sample, 2 ishchi: oshxona ~28 s/kadr, makro/rentgen ~10 s/kadr (har ishchida).
- Og'iz ochib uxlash misoli: `zack_test/tools/get_tishlar.sh`, sahna `zack_test/tishlar/tishlar.py` (yotoqxona falaj.py dan; Megan og'zi ochiq;
  rentgen tishlar; makro og'iz x10: tishlar `tooth_mesh` (kesuvchi/qoziq/do'mboqli), milk, til, so'lak ko'li, so'lak iplari, havo oqimi
  `streak_mat`; makro oziq tish + bakteriyalar (eksponensial ko'payish) + kislota; parametrlar wet/decay/plaque/inflame `akey`).
- Ovoz fayli nomi yana mos kelmadi ("koinotdagi ovoz, quyosh... studio_28" -> og'iz ochib uxlash va tishlar): har doim Whisper bilan tekshir.
- Megan'da jag' suyagi va tishlar yo'q, lekin `Body` da og'iz ichki xaltasi bor. Og'izni ochish: dam holatida "jaw" shape key — lab chizig'i
  z = 1.5584 (dunyo), bo'g'im (0, -0.045, 1.592), X o'qi atrofida +10° (13° da burchaklar cho'ziladi). Lablar faqat burchaklarda (|x| ≈ 0.023)
  tutashadi: pastki labni `|x|<0.021, |z-1.5584|<0.012, y<-0.128` qutisida iyakdan **topologik to'ldirish** bilan ajrat (z yoki qo'shni
  bo'yicha ajratish burchaklarda "qoziq tish"ga o'xshash cho'zilgan pushti qatlam beradi), keyin burchaklarda og'irlikni 40 marta silliqla.
- Boshdagi tishlar: Head fazosida bo'sh ob'ekt (0, 0.031, 0.112), `rotation=(-90°,0,0)`, `scale=0.1` (x10 modelning -Y old, +Z tepa);
  pastki jag' bo'sh ob'ekti shape key qiymatiga driver bilan bog'lanadi (`radians(JAW)*j`, ishorasi musbat).
- Ikkala ko'z yopiq: yelim.py dagi `lidcap` ni ikkala ko'z oroli uchun (EC x = ±0.0324) qil; ertalab (ko'z ochiq) uni yashir.
- Yotgan qahramon yuzi kadrda tik turishi uchun TRACK_TO emas, kamera aylanishini bosh "tepa" vektoridan (`Head` matritsasi 2-ustuni) hisobla
  (`tishlar.py: look_cam`).
- Bir xil mahalliy koordinatali ko'p ob'ektda (tishlar) `Object` koordinatali Voronoi hamma tishga bir xil naqsh beradi (ko'pincha hech narsa):
  `Object Info -> Random` ni koordinataga qo'sh. Kariyes dog'lari uchun yuqori chastotali Noise + `Map Range` chegara (decay bilan pasayadi) ishonchliroq.
- Tish ustidagi shaffof (transmission) suv tomchilari qorong'i og'izda qora "chuqurcha" bo'lib ko'rinadi: ho'llikni Coat bilan ber.
- Makro og'izda lab torusi milkni to'sadi: yuqori labni z=0.12, pastkisini -0.3 ga sur.
- 40% (432x768), 8 sample: yotoqxona/rentgen/makro og'iz/mikro dunyo ~9.5 s/kadr (720 kadr ≈ 1.9 soat).
- Kinoteatr misoli (foydalanuvchi videosiga moslab): `zack_test/tools/get_kino.sh`, sahna `zack_test/kino/kino.py` (kinoteatr + ko'cha/mashina +
  uy fasadi + yotoqxona bitta sahnada, har joy alohida koordinatada; qahramonlar root kalitlari CONSTANT bilan joydan joyga "sakraydi"),
  so'zma-so'z subtitr `kino/subtitr.py` (ASS, `ass=` filtri), oq-qora qism ffmpeg `hue=s=0:enable=...` bilan.
- Foydalanuvchi namunaviy video yuklasa: kadrlarini `fps=2,tile` bilan ko'rib, kadr rejasini shunga mosla (subtitr namunada bo'lsa, qo'sh).
- Ovoz fayli nomi yana mos kelmadi ("koinotdagi ovoz, quyosh... studio_31" -> kinoda o'rindiqni tepgan bola).
- O'tirish/yotish/osilish harakatlarini `load_action(..., inplace=False)` bilan yukla: inplace Hips gorizontal siljishini o'chirib, qahramonni o'rindiqdan siljitadi.
- Salonda kamerani o'rindiq suyanchig'i ortiga qo'yma (yaqin suyanchiq kadrni qop-qora qiladi): `scene.ray_cast` bilan kamera oldini tekshir.
- Tepadan pastga qaragan kamerada `to_track_quat("-Z","Y")` + kadrma-kadr Euler sakraydi va motion blur aylanma dog' beradi: yo'nalish deyarli vertikal bo'lsa burilishni qo'lda ber (`kino.py: look`).
- Bola qahramon: kattalar modelini `root.scale=0.68`, `Head` pose bone scale 1.22 (harakat nusxasidan Head scale kanallarini o'chir: `drop_scale`).
- Bosh/bo'yinni harakat ustidan burish: alohida action, NLA strip `blend_type="COMBINE"` (`kino.py: additive`).
- 40% (432x768), 8 sample: kinoteatr/ko'cha/yotoqxona ~11 s/kadr (750 kadr ≈ 2.3 soat).

- Bosh urilganda uchqunlar misoli (`zack_test/uchqun/`, assetlar `zack_test/tools/get_uchqun.sh`): ishqalash.py xonasi + ochiq devor shkafi
  (eshik `cab_hinge` atrofida 90°), Megan `Female_Walk` (inplace, root 0.0493 m/kadr) -> peshona eshikka tegadigan kadrda root y ni
  `browT` (Head (0, 0.115, 0.148)) bo'yicha hisoblash, bosh orqaga silkinishi `jolt()` (COMBINE), `Focus`/`Dizzy_Idle`; rentgen miya
  `cortex_mat` (ensa niqobi: miya yarim sharlari Object Y > 0.25..0.72 = orqa; "vc" ko'rish markazi, "spk" 4D Voronoi elektr chaqnashlari,
  "red" zarba), bosh suyagi ensa qopqog'i `cap_mat`, sekin takror (0.3x) bitta armaturada root kalitlari bilan; neyronlar + chaqmoqlar;
  yulduzchalar `star_cloud` (kameraga TRACK_TO), uchqunlar `spark_burst`.
- Ovoz fayli nomi yana mos kelmadi ("koinotdagi ovoz, quyosh... studio_34" -> bosh urilganda ko'z oldida uchqunlar): Whisper bilan tekshir.
- Bosh suyagi `49c13194` Head fazosida (scale 0.8): x ±0.066, y -0.022..0.221, z -0.052..0.203. Miya `P.build_brain(size=0.09)` joylashuvi
  (0, 0.15, 0.045) — ishqalash'dagi (0.074, (0, 0.11, 0.03)) kichik va pastda edi; orqada ~1.5 sm bo'shliq qoladi (miya urilishi uchun).
- Ochiq shkaf eshigi kamera bilan qahramon boshi orasida qolsa, boshni to'sadi: eshik qirrasi yonidan (eshik tekisligiga yaqin y, chetroq x)
  past burchakdan ol.
- Megan -Y ga qaraydi: uning ko'zidan POV kamera `rotation_euler = (≈80°, 0, 180°)`.
- Bo'sh guruhni (`neu_g`) uzoq nuqtaga (NEP) qo'yib, bolalarni dunyo koordinatasida (`NEP + p`) yaratsang, `o.parent = g` ularni ikki marta
  siljitadi: guruhni (0,0,0) da yarat. `vis(guruh)` bolalarning `frames_vis` (chaqmoq miltillashi) kalitlarini o'chiradi: frames_vis ni keyin chaqir.
- Logo PNG shaffof fonli (straight alpha) bo'lsa, `format=rgb24` porlash joylarini to'liq qizil qilib yuboradi: avval PIL bilan qora fonga
  `alpha_composite` qil. Qora fonli logoni videoga `blend=all_mode=screen` bilan qo'y (1080x1920 ga `pad` qilingan). Kattalashuvchi logo uchun
  `scale=...:eval=frame` + `pad` buziladi (o'lcham birinchi kadrda qotadi): `zoompan` ishlat; nur o'tishi `geq` (T bo'yicha diagonal chiziq).
- Logoni `blend=all_mode=screen` bilan qo'yishda ikkala kirishni `format=gbrp` qil, keyin `format=yuv420p`: YUV da aralashsa,
  qora fonning U/V (128) qiymatlari ham qo'shilib, butun video pushti-binafsha bo'lib ketadi.
- POV kamera ochiq shkaf eshigiga juda yaqin (ichida) qolib, qora/kulrang kadrlar berdi: POV kadrlarida shkafni yashir.
- 40% (432x768), 8 sample, 2 ishchi (THREADS=2): xona/rentgen/neyronlar birgalikda ~9 s/kadr (751 kadr ≈ 1 soat 55 daqiqa).
