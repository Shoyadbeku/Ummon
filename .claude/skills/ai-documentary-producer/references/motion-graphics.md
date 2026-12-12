# Motion graphics qo'llanmasi

Qoida: **harakat mazmunga xizmat qiladi.** Har animatsiya bitta savolga javob beradi: "tomoshabin bu yerda nimani tushunishi
kerak?" Javob bo'lmasa — animatsiya kerak emas.

Barcha komponentlar `remotion/src/` da. Vaqtlar sahna boshidan soniyada, easing: `silliq` (0.45,0,0.2,1) — kamera uchun,
`chiqish` (0.16,1,0.3,1, ≈ easeOutExpo) — elementlar kirishi uchun.

## 1. Komponentlar katalogi

| Element | Komponent | Sahna/maydon | Mazmundagi vazifasi |
|---|---|---|---|
| Animatsiyali xarita, parvoz | `XaritaSahna` | `turi: "xarita"` | joy va masofa, "biz qayerdamiz" |
| Chegaralarning paydo bo'lishi | `XaritaSahna` (stroke-dashoffset) | `davlatlar` | davlatni tanishtirish |
| Tarixiy marshrut | `XaritaSahna` (yo'nalish + bosh nuqta) | `yonalish` | harakat, savdo, yurish yo'li |
| Shahar belgisi | `XaritaSahna` (puls + pill) | `shaharlar` | aniq nuqta |
| Vaqt chizig'i | `VaqtChizigiSahna` | `turi: "vaqt_chizigi"` | xronologiya, "qachon" |
| Raqam hisoblagich + halqa | `StatistikaSahna` | `turi: "statistika"` | bitta muhim raqam |
| Ustunli diagramma | `DiagrammaSahna` | `turi: "diagramma"` | solishtirish |
| Kinetik tipografiya | `SarlavhaSahna` | `turi: "sarlavha"` | bob/mavzu, yakun |
| Iqtibos | `IqtibosSahna` | `turi: "iqtibos"` | manbali so'z (faqat haqiqiy) |
| Kartochkalar | `Kartochkalar` | `kartochkalar: [...]` | ro'yxat, misollar (namuna uslubi) |
| Joy/sana yorlig'i | `Yorliq` | `yorliq: "Samarqand, 1404"` | kontekst |
| Manba belgisi | `ManbaBelgisi` | `manba` | halollik: AI / arxiv / xarita |
| Subtitr | `Subtitr` | `subtitr` | eshitmasdan ko'rganlar uchun |
| Ken Burns / panorama | `RasmSahna` | `kamera.harakat` | statik rasmga hayot |
| 2.5D parallax | `RasmSahna` | `kamera: "parallax"`, `qatlamlar` | chuqurlik hissi |
| Plyonka donadorligi, vinyetka | `Donadorlik` | `uslub.donadorlik` | kinematografik birlik |

## 2. Kamera harakatlari (`kamera`)

| Qiymat | Effekt | Mazmun |
|---|---|---|
| `zoom_in` | 1.04 → 1.20 | e'tiborni jamlash, muhim detal, keskinlik |
| `zoom_out` | 1.20 → 1.04 | kontekstni ochish, ko'lam, xulosa |
| `chapga` / `ongga` | ±4.5% kadr eni | sayohat, vaqt o'tishi, yo'nalish (G'arb — chapga, Sharq — o'ngga) |
| `tepaga` / `pastga` | ±4.5% kadr bo'yi | baland obyekt (minora), tushish |
| `parallax` | rotateY ±2.5° + siljish + qatlamlar | 2.5D chuqurlik, landshaft, muhit |
| `statik` | 1.05 → 1.08 (deyarli) | faqat matn/infografika foni uchun |

Harakat tezligi sahna uzunligiga bog'liq emas va chiziqli — o'tish chetlarida ham kamera "tirik" ko'rinadi.

**2.5D parallax** uchun haqiqiy qatlamlar: `"qatlamlar": [{"rasm": "rasmlar/s05_old.png", "chuqurlik": 1}]` — shaffof PNG
(oldingi plan: odam, daraxt) asosiy rasmdan tezroq siljiydi. Qatlam yo'q bo'lsa perspektiv burilish ishlatiladi.

## 3. O'tish effektlari (`otish`)

| Qiymat | Davomiylik | Qachon ishlatiladi |
|---|---|---|
| `kesim` | 0 | xarita → xarita (parvoz o'zi o'tish), keskin ritm |
| `xira` | 0.6 s | standart, sokin o'tish, vaqt o'tishi |
| `zoom` | 0.5 s | yangi bobga sho'ng'ish, sarlavha, xaritadan rasmga |
| `whip` | 0.4 s | tez solishtirish, energiya, ro'yxat |
| `chaqnash` | 0.3 s | raqam/fakt "zarbasi", kutilmagan burilish |
| `surish` | 0.5 s | infografika, vaqt chizig'i kirishi |

Bir xil o'tishni 3 martadan ko'p ketma-ket ishlatma. Bitta videoda 3–4 xil o'tish yetarli.

## 4. Kinetik tipografiya qoidalari

- So'zlar pastdan "niqob" ichidan ko'tariladi (har so'z 0.09 s kechikish), aksent chiziq 0.35–1.0 s da cho'ziladi.
- Sarlavha ≤ 5 so'z. Kichik matn ≤ 8 so'z. Hamma matn ekranda kamida 1.5 s qolsin.
- Raqamlar `tabular-nums` bilan — hisoblashda "sakramaydi". Minglik ajratgich — bo'sh joy (2 750).

## 5. Statistika va diagrammalarda halollik

- Har raqam ssenariydagi manbali faktga mos bo'lsin; `manba` maydoni ekranda kichik yozuv bo'lib chiqadi.
- Diagramma o'qi har doim 0 dan boshlanadi (komponent shunday qurilgan) — farqni bo'rttirmaydi.
- Taxminiy raqam → izohda "taxminan", "≈".

## 6. Yangi komponent qo'shish

1. `remotion/src/sahnalar/` da `({sahna, t, davom, asos, uslub}) => JSX` komponent yoz. `t` — sahna boshidan soniya
   (o'tish paytida manfiy bo'lishi mumkin), o'lchamlar uchun `olcham(eni, boyi)` dan foydalan.
2. `types.ts` dagi `SahnaTuri` va `Sahna` ga maydon qo'sh, `Hujjatli.tsx` dagi `SahnaKontent` ga `case` qo'sh.
3. `storyboard-yaratish.py` da maydonni o'tkazish ro'yxatiga (`for k in ("sarlavha", ...)`) qo'sh.
4. `npx tsc --noEmit`, so'ng `npx remotion still ... --frame=N` bilan kadrni ko'rib tekshir.
