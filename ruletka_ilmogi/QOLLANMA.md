# Ruletka ilmog'i (41 s, 4K vertikal multfilm-short)

Uslub va umumiy bosqichlar: `sut_hiylasi/QOLLANMA.md` (`claude/festive-bell-koj11u` branchida). Bu papkadagi farqlar:

- `web/asbob.js`: zavod, ulkan ruletka makrosi, asboblar do'koni, garaj, chizma xonasi, hovli (qulaydigan uy), ta'mirdagi xona. `tape()` istalgan uzunlikdagi tasma va siljiydigan ilmoqli ruletka chizadi: `set(uzunlik, siljish 0..1, qiyshayish)`.
- `web/story.js`: 22 sahna. So'zlar vaqti `words.json` da (soniya).
- Tez ko'rik: `ln -s $(npm root -g) node_modules`, keyin `bash sheet.sh st/a 0,30,60 0.14 8` (4 jarayon, 60 kadr yarim daqiqacha).
- Ovoz: `bash ovoz_yigish.sh ovoz.wav mix.wav`. Diktor ovozi faqat balandlashtiriladi, fon nutq paytida 14 dB pastroq.
- To'liq render: `RESUME=1 node render.mjs frames 0-307 1 0.96` va yana 3 ta bo'lak parallel (taxminan 40 daqiqa).
- Yig'ish: `bash yakunla.sh frames mix.wav ../ruletka_ilmogi`. Telefon galereyasi uchun `_4k` va `_telefon` fayllari chiqadi.
