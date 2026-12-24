# Yotiq (1920x1080, 25 fps) multfilm uslubi
- Muhit va buyumlar: mint.gg (CC0), ro'yxati `models.txt`, yuklash: `bash modellar.sh`.
- Personajlar o'zimizniki: `web/char.js` (CAST: hero, girl, teacher, kidA-C). Joylar va kadrlar: `web/main.js`.
- Render: `ln -s $(npm root -g) node_modules`, keyin `node render.mjs fr 0-199 1 0.95` (3 ta parallel jarayonda umumiy ~0,35 s/kadr).
- Namuna: `uslub_namunasi.mp4`.
- 2-uslub (yangi, kattaroq personajlar): `web/char2.js`, rasm `personaj.png` (`node sheet.mjs`), ko'chadagi kadr `web/main2.js` (`web/i2.html`).
