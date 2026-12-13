// `assets/characters/` ichidagi tayyor shaffof PNG personajlar.
// Yangi personaj qo'shsangiz: PNG ni papkaga tashlang va shu ro'yxatga qo'shing.
export const CHARACTERS = {
  erkak: 'characters/01_oddiy_erkak.png',
  ayol: 'characters/02_oddiy_ayol.png',
  biznesmen: 'characters/03_boy_biznesmen.png',
  ogri: 'characters/04_firibgar_ogri.png',
  qirol: 'characters/05_qirol_hukmdor.png',
  askar: 'characters/06_askar.png',
  politsiya: 'characters/07_politsiyachi.png',
  olim: 'characters/08_olim_ixtirochi.png',
  shifokor: 'characters/09_shifokor.png',
  ishchi: 'characters/10_ishchi_haydovchi.png',
} as const;

export type CharacterId = keyof typeof CHARACTERS;

/** PNG lar 900x1200 (en:bo'y = 0.75). */
export const CHARACTER_ASPECT = 900 / 1200;

/** Personaj nomi (`erkak`) yoki `assets/` ga nisbatan yo'l (`characters/x.png`). */
export const characterPath = (c: CharacterId | string): string =>
  c in CHARACTERS ? CHARACTERS[c as CharacterId] : c;
