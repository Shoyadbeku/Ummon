# Ummon — Ricks Clips uslubidagi YouTube Shorts tizimi

Bu repoda ikki narsa bor:
1. **Statik sayt** (`index.html`, `ovoz.html`, `matn.html`, `css/`, `js/`, `space/`) — GitHub Pages. Unga tegmang, agar so'ralmasa.
2. **Video tizimi** (Remotion + React Three Fiber) — quyidagi qoidalar shu tizim uchun.

Foydalanuvchi bilan **o'zbek tilida** gaplashing. Har bir bosqichni qisqa tushuntirib boring.

## Format
- YouTube Shorts: **1080x1920, 30 fps**, H.264 MP4.
- Sahnadagi barcha vaqtlar **soniyada** yoziladi (kadrga avtomatik o'giriladi).

## Papka tuzilmasi
```
assets/                  ← Remotion public papkasi (staticFile('characters/..') shu yerdan)
  characters/            ← 10 ta shaffof PNG personaj (900x1200). KODDA PERSONAJ CHIZILMAYDI.
  models/                ← .glb 3D modellar va .hdr HDRI yorug'lik + CREDITS.md (mualliflar)
  audio/                 ← ovoz va SFX (har video uchun: audio/<sahna-id>/...)
scenes/
  index.ts               ← barcha sahnalar ro'yxati (yangi sahnani shu yerga qo'shing)
  <sahna-id>/scene.ts    ← har bir video loyihasi = bitta SceneConfig
src/
  index.ts, Root.tsx     ← Remotion kirish nuqtasi, har sahna = kompozitsiya
  ShortVideo.tsx         ← SceneConfig → 3D sahna + subtitr + audio
  components/
    Character3D.tsx      ← PNG personaj 3D tekislikda (planeGeometry, alphaTest 0.5, castShadow)
    Stage.tsx            ← pol, devor, yorug'lik, soya, HDRI, GLB modellar (GlbProp)
    CameraRig.tsx        ← kamera holatini qo'llaydi
    Effects.tsx          ← depth of field + vignette + ACES tone mapping
    Subtitles.tsx        ← so'zma-so'z subtitr
  lib/
    types.ts             ← SceneConfig va boshqa turlar (sahna yozishdan oldin o'qing)
    characters.ts        ← personaj nomlari → PNG yo'li
    camera.ts            ← shot turlari (zoom/pan/orbit), cameraPoseAt, autoCamera
    timeline.ts          ← personaj harakat jadvalini kadr holatiga aylantiradi
scripts/
  preview.mjs            ← asosiy kadrlarni out/preview/ ga PNG qiladi
  render.mjs             ← to'liq MP4 → out/<sahna-id>.mp4
  fetch_model.mjs        ← Sketchfab / Poly Haven dan .glb va .hdr yuklash
out/preview/             ← test kadr PNG lar (gitda yo'q)
out/                     ← tayyor MP4 (gitda yo'q)
```
`.gitignore`: `.env`, `node_modules/`, `out/`. `.env` faylini HECH QACHON commit qilmang, ichidagi tokenni chatga, logga yoki kodga yozmang.

## Buyruqlar
```bash
npm install
npm run studio                              # Remotion Studio (brauzerda jonli ko'rish)
npm run preview -- <sahna-id> [soniyalar]   # out/preview/<id>_<s>s.png
npm run render  -- <sahna-id>               # out/<id>.mp4 (faqat tasdiqdan keyin!)
npm run fetch-model -- "wooden chair" --name stul [--count 2] [--source polyhaven]
npm run fetch-model -- --hdri "sunset" [--res 2k]
npm run typecheck
```
GPU bo'lmagan serverda/konteynerda: `REMOTION_GL=swangle npm run preview -- demo`.
Remotion'ning o'z brauzeri yuklanmasa: `REMOTION_BROWSER=/yo'l/chrome` bering.

## Personajlar (`Character3D`)
Mavjud nomlar (`src/lib/characters.ts`): `erkak`, `ayol`, `biznesmen`, `ogri`, `qirol`, `askar`,
`politsiya`, `olim`, `shifokor`, `ishchi`. Yangi personaj = yangi shaffof PNG + ro'yxatga qo'shish.

- Personaj **hech qachon kodda chizilmaydi** — faqat `assets/characters/` dagi PNG tekislik sifatida.
- Tekislik: `planeGeometry`, `alphaTest: 0.5`, `castShadow`, pivot oyoq ostida (y = 0 pol).
- Standart bo'y `height: 2.2`, kameraga Y o'qi bo'yicha yuzlanadi (billboard).
- `facing: "left" | "right"` — "right" asl PNG, "left" gorizontal ko'zgu. `walk` da berilmasa — yurish yo'nalishiga avtomatik qaraydi.
- Harakatlar (`action`):
  - `idle` — yengil nafas (sekin scale Y)
  - `talk` — gapirganda ritmik sakrash (squash & stretch)
  - `walk` — `to: [x, z]` nuqtaga o'ng-chapga og'ib sakrab yurish (`duration` soniya)
  - `shock` — keskin kattalashib qisqa titrash, keyin asl holatga qaytadi
  - `popIn` — pastdan elastik sakrab chiqish (birinchi harakat bo'lsa, undan oldin ko'rinmaydi)

## Vizual uslub (doimiy qoida)
- Realistik yorug'lik (HDRI + directional "quyosh"), **polga tushadigan aniq soya**
  (`castShadow` / `receiveShadow`) va **yengil fon xiraligi** (depth of field, standart 2.5).
- 3D muhit ichida `Character3D` PNG personajlar. Muhitni boyitish uchun `props` (GLB) va `environment.hdri` ishlating.
- Model o'lchamini `height` (metr) bilan bering — personaj bo'yi ~2.2 ekanini hisobga oling
  (stol ~1.1, stul ~1.3, eshik ~2.6, mashina ~1.9).
- Har yangi model/HDRI `assets/models/CREDITS.md` ga avtomatik yoziladi — video tavsifida mualliflarni ko'rsating.
  Sketchfab'da NonCommercial litsenziyalar standart bo'yicha olinmaydi (YouTube monetizatsiya uchun).

## Dinamika (doimiy qoida)
- Kamera **doim silliq harakatda**: har bir shot `zoom`, `pan` yoki `orbit` (statik kadr yo'q).
- **Har 1.5–2.5 soniyada yangi kadr/rakurs** — har shotning `duration` qiymati 1.5 ≤ d ≤ 2.5.
  Shotlar yig'indisi `durationSec` ga teng bo'lsin.
- Ketma-ket shotlarda tur va burchakni almashtiring (zoom → pan → orbit), target ni gapirayotgan personajga qarating
  (ko'krak balandligi ≈ y 1.3–1.6).
- Tez yozish kerak bo'lsa: `autoCamera(totalSec, [fokus nuqtalar])` (`src/lib/camera.ts`).

## Subtitr (doimiy qoida)
- Ekran **markazidan sal pastda** (top 60%), **qalin oq** (Montserrat 900), **qora konturli**.
- Bir vaqtda **1–2 so'z** (word-by-word); uzun so'z (9+ harf) yolg'iz chiqadi. Har bo'lak kichik "pop" bilan chiqadi.
- Matn o'zbekcha lotin yozuvida; `o‘`, `g‘` uchun `‘` (U+2018) yoki `ʻ` (U+02BB) ishlating.
- `subtitles: [{text, start, end}]` — vaqt cue ichida so'zlarga harf soniga qarab taqsimlanadi.
  Ovoz bo'lsa, cue larni ovoz bilan aniq moslang (iloji bo'lsa har jumla alohida cue).

## Ish tartibi (MAJBURIY)
1. Yangi video uchun `scenes/<sahna-id>/scene.ts` yarating va `scenes/index.ts` ga qo'shing.
   Kerakli model/HDRI larni `npm run fetch-model` bilan yuklang, audio ni `assets/audio/<sahna-id>/` ga qo'ying.
2. `npm run typecheck` dan o'tkazing.
3. **Avval to'liq MP4 render QILMANG.** `previewAt` da 3–4 ta asosiy kadrni belgilang va
   `npm run preview -- <sahna-id>` bilan `out/preview/` ga PNG chiqaring. Kadrlarni o'zingiz ko'rib chiqing
   (personajlar ko'rinadimi, soya bormi, subtitr o'qiladimi), keyin foydalanuvchiga ko'rsating.
4. **Faqat foydalanuvchi tasdiqlagandan keyin** `npm run render -- <sahna-id>` → `out/<sahna-id>.mp4`.

## Texnik eslatmalar
- `ThreeCanvas` Suspense'ni `delayRender` bilan kutadi: `useTexture`, `useGLTF`, `Environment` xavfsiz.
- `EffectComposer` birinchi kadrdan keyin yaratiladi — `Effects.tsx` dagi `RenderWhenReady` qayta chizdiradi.
  Uni olib tashlamang, aks holda kadrlar qora chiqadi. Kompozer bor paytda tone mapping `ToneMapping` effekti orqali.
- three r187 da `PCFSoftShadowMap` yo'q — `PCFShadowMap` ishlatiladi.
- Animatsiyalar faqat `useCurrentFrame()` dan hisoblanadi (deterministik); `Math.random()` yoki vaqtga bog'liq
  holat ishlatmang.
- Namuna sahna: `scenes/demo/scene.ts` (8 s) — yangi sahna uchun shablon sifatida nusxa oling.
