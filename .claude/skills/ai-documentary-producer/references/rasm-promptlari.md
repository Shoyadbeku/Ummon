# Rasm promptlari qo'llanmasi

Promptlar **ingliz tilida** yoziladi (rasm modellari uni yaxshiroq tushunadi); izohlar va qolgan hamma narsa o'zbekcha.
`storyboard-yaratish.py` har bir promptga avtomatik ravishda umumiy uslub (`vizual_uslub`), kadr formati (9:16 yoki 16:9)
va personaj tavsiflarini qo'shadi; salbiy prompt alohida saqlanadi.

## 1. Prompt tuzilmasi (13 element)

```
[1 asosiy obyekt + harakat], [2 voqea joyi], [3 davr: tarixiy/zamonaviy], [4 davrga mos kiyim],
[5 buyumlar], [6 kamera burchagi], [7 kompozitsiya], [8 yorug'lik], [9 ranglar], [10 atmosfera],
[11 realistik detallar], [12 kinematografik sifat], [13 format — avtomatik qo'shiladi]
```

**Misol (Samarqand bozori, VII asr):**

```
a Sogdian silk merchant in his 40s with a short dark beard, wearing a red-brown silk kaftan with a round brocade collar
and a tall pointed felt cap [1,4], examining a bolt of colorful silk with a Chinese trader [1], in a bustling early medieval
Silk Road bazaar in Samarkand [2,3], carpets with ceramics and spices, mud-brick arcades [5,11], medium shot at eye level [6],
merchant on the left third, bazaar depth behind [7], warm afternoon side light through dust [8,10], earthy ochre and deep red
palette [9], photorealistic, 35mm film look, shallow depth of field [12]
```

## 2. Asosiy qoidalar

| Qoida | Qanday bajariladi |
|---|---|
| Rasm diktor gapiga **to'liq mos** | promptni diktor jumlasidan yoz: jumladagi asosiy ot + fe'l = prompt obyekti va harakati |
| Takrorlamaslik | har prompt boshqa joy/burchak/masshtab; `sifat-tekshirish.py` o'xshash rasmlarni topadi |
| Vizual izchillik | bitta `vizual_uslub` (yorug'lik, palitra, plyonka) butun video uchun |
| Personaj izchilligi | `"personajlar": {"savdogar": "..."}` va promptda `{savdogar}` — har safar bir xil tavsif |
| Tarixiy aniqlik | davr, kiyim, me'morchilik, qurol, transportni aniq yoz; salbiy promptda `anachronism, modern buildings, cars` |
| Haqiqiy shaxslar | yuzni ko'rsatma: `seen from behind`, `silhouette`, `far away`, `faces not visible` |
| Matn yo'q | modellar harflarni buzadi — salbiy promptda `text, letters, watermark, logo` |

## 3. Kamera burchaklari lug'ati

| O'zbekcha | Inglizcha | Qachon |
|---|---|---|
| Juda umumiy plan | `extreme wide shot, epic landscape` | joy, ko'lam, sahna ochilishi |
| Havodan | `aerial view, bird's-eye view` | shahar, qal'a, karvon yo'li |
| Umumiy plan | `wide shot, full body` | odamlar muhitda |
| O'rta plan | `medium shot, waist up` | harakat, savdo, suhbat |
| Yirik plan | `close-up` | buyum, qo'l, mato, hujjat |
| Pastdan | `low angle, looking up` | qudrat, monumentallik |
| Orqadan | `seen from behind, over the shoulder` | sayohat, noma'lumlik, haqiqiy shaxslar |

## 4. Davr bo'yicha kalit so'zlar (misollar)

- **Antik Markaziy Osiyo (mil. av. VI – mil. IV asr):** `Achaemenid/Sogdian/Bactrian, mud-brick fortress, felt caps, bronze`
- **Ilk o'rta asrlar (V–VIII):** `Sogdian merchants, caravanserai, silk brocade kaftans, Bactrian camels`
- **Somoniylar (IX–X):** `Samanid era, fired-brick architecture with geometric brickwork, Bukhara`
- **Temuriylar (XIV–XV):** `Timurid architecture, turquoise tiled domes, majolica, Samarkand Registan era` (Registon maydonining
  hozirgi madrasalari XV–XVII asrlarga tegishli — ilk davr sahnalarida ishlatma)
- **XIX asr:** `19th century Central Asia, Russian Empire period, sepia tones` (lekin AI rasmni "eski foto" deb uslublama)

## 5. Manba turlari — ajratish shart

| `manba` | Ekranda | Qachon |
|---|---|---|
| `ai` | AI TASVIR | umumiy illyustratsiya |
| `rekonstruksiya` | AI REKONSTRUKSIYA | tarixiy voqea/joyning taxminiy tasviri |
| `arxiv` | ARXIV FOTO | haqiqiy tarixiy fotosurat (litsenziyasi bilan) |
| `foto` | FOTO | zamonaviy haqiqiy foto |
| `video` | ARXIV VIDEO | haqiqiy videokadr |
| `xarita` | XARITA | xarita sahnalari (avtomatik) |
| `grafika` | (belgisiz) | infografika (avtomatik) |

AI tasvirni **hech qachon** "arxiv", "eski foto", "haqiqiy surat" deb ko'rsatma va uni sepia/yirtiq qog'oz kabi
soxta "eski foto" uslubida yaratma.

## 6. Generatsiya

```bash
python3 scripts/rasm-yaratish.py <papka> --provayder pollinations   # bepul, kalitsiz (uchinchi tomon xizmati)
HF_TOKEN=hf_... python3 scripts/rasm-yaratish.py <papka> --provayder hf --hf-model black-forest-labs/FLUX.1-schnell
python3 scripts/rasm-yaratish.py <papka> --provayder orinbosar      # oflayn sinov uchun "RASM KERAK" kartalari
python3 scripts/rasm-yaratish.py <papka> --provayder pollinations --faqat s05a,s12_k2 --qayta   # alohida qayta yaratish
```

Foydalanuvchi o'z rasmini bersa: faylni `rasmlar/<id>.jpg` nomi bilan qo'yish yoki `sahna-rejasi.json` da `"rasm": "rasmlar/x.jpg"`
deb ko'rsatish kifoya — mavjud fayl qayta yaratilmaydi. Midjourney/DALL·E/SDXL kabi tashqi vositalarda ishlash uchun
`rasm-promptlari.md` dan nusxa olinadi (har biri fayl nomi bilan).

## 7. Generatsiyadan keyin tekshir

Kontakt varaq yasab (`ffmpeg ... hstack`) yoki fayllarni Read bilan ko'rib chiq: anatomiya (qo'llar, yuz), anaxronizm,
promptga moslik, rasm ichidagi harflar/belgilar. Yaroqsizini `--faqat <id> --qayta` bilan (kerak bo'lsa promptni o'zgartirib)
qayta yarat.
