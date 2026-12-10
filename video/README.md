# Hikoya video (Remotion)

Ovoz yozuvi + ZIP dagi rasmlar → hook bilan boshlanadigan, animatsiyali, subtitrli, fon musiqali video.
Tayyor video saytdagi **Videolar** sahifasida (`video.html`) ko‘rinadi va yuklab olinadi.

## Nima qiladi

- **Hook (0–3 s)**: rasmlardan tez kesimli montaj, zarba-zoom, oq chaqnash, so‘zma-so‘z chiqadigan katta matn, whoosh + zarba ovozi.
- **Hikoya**: har bir rasm Ken Burns harakatida; rasmlar ovoz bo‘ylab taqsimlanadi va kesishlar gap oxiri/pauzaga to‘g‘rilanadi; fade/slide/wipe/iris o‘tishlari.
- **Subtitr**: whisper.cpp bilan so‘zma-so‘z vaqtlar; aytilayotgan so‘z sariq bo‘lib yonadi. `matn.txt` berilsa, imlo shu matndan olinadi.
- **Ovoz**: nutq −16 LUFS ga keltiriladi; fon musiqasi hookda balandroq, nutq ostida pasayadi, oxirida so‘nadi. Musiqa berilmasa, mualliflik huquqisiz ambient musiqa sintez qilinadi.
- **Yakun**: qorayish va “Obuna bo‘ling!”.

## Ishlatish

```bash
cd video
npm install
mkdir -p kirish
# kirish/ ga qo'ying:
#   ovoz.mp3 (yoki .wav/.m4a/.ogg)   — hikoya ovozi
#   rasmlar.zip                       — rasmlar (nom tartibida ketadi)
#   musiqa.mp3   (ixtiyoriy)          — fon musiqasi (nomida "musiqa" bo'lsin)
#   matn.txt     (ixtiyoriy)          — ovozdagi aniq matn, subtitr imlosi uchun
npm run tayyorla                      # ~1.6 GB Whisper modeli birinchi marta yuklanadi
npm run render                        # out/hikoya.mp4
npm run nashr -- "Video nomi"         # ../videolar/ ga qo'shadi, video.html da chiqadi
```

Sozlamalar (muhit o‘zgaruvchilari, `npm run tayyorla` dan oldin):

| O‘zgaruvchi | Standart | Ma’nosi |
|---|---|---|
| `FORMAT` | `16:9` | `9:16` (Shorts/Reels), `1:1`, `4:5` |
| `HOOK` | birinchi gap | Hook matni, masalan `HOOK="Bu sirni hech kim bilmasdi"` |
| `WHISPER_MODEL` | `large-v3-turbo` | Tezroq: `medium`, `small` |
| `TIL` | `uz` | Nutq tili |

Ko‘rib tahrirlash: `npm run studio`.
Professional prompt: [PROMPT.md](PROMPT.md).
