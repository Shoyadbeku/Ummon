// Storyboard sxemasi — Python skriptlari (storyboard-yaratish.py) shu formatda JSON yozadi.
// Barcha vaqtlar SONIYADA. Fayl yo'llari loyiha papkasiga nisbatan (public/<loyiha>/...).

export type LonLat = [number, number];

/** Tasvir manbasi — tomoshabinga ochiq ko'rsatiladi (AI tasvirni arxiv foto deb ko'rsatmaslik uchun). */
export type Manba = 'ai' | 'arxiv' | 'foto' | 'xarita' | 'video' | 'grafika' | 'rekonstruksiya';

export type KameraHarakati =
  | 'zoom_in'
  | 'zoom_out'
  | 'chapga'
  | 'ongga'
  | 'tepaga'
  | 'pastga'
  | 'parallax'
  | 'statik';

export type Otish = 'kesim' | 'xira' | 'zoom' | 'whip' | 'chaqnash' | 'surish';

export interface Soz {
  s: string;
  boshi: number;
  oxiri: number;
}

export interface Jumla {
  id?: number;
  matn: string;
  boshi: number;
  oxiri: number;
  sozlar: Soz[];
}

export interface Kartochka {
  rasm: string;
  sarlavha?: string;
  manba?: Manba;
  /** sahna boshidan necha soniyadan keyin chiqadi */
  vaqt?: number;
}

export interface XaritaDavlat {
  /** world-atlas nomi (inglizcha, masalan "Uzbekistan") yoki o'zbekcha nom (davlatlar.ts dagi lug'at) */
  nom: string;
  rang?: string;
  yorliq?: string | boolean;
  /** sahna boshidan necha soniyada bo'yaladi (storyboard-yaratish.py "soz" orqali hisoblaydi) */
  vaqt?: number;
}

export interface XaritaShahar {
  nom: string;
  lon: number;
  lat: number;
  /** sahna boshidan necha soniyada paydo bo'ladi */
  vaqt?: number;
}

export interface XaritaKamera {
  markaz: LonLat;
  /** Web Mercator zoom (2 ≈ butun dunyo, 4 ≈ mintaqa, 6 ≈ davlat, 8 ≈ shahar) */
  zoom: number;
}

export interface XaritaSozlama {
  kamera?: XaritaKamera; // berilmasa, davlatlar chegarasiga avtomatik moslanadi
  oldingi?: XaritaKamera; // uchish shu nuqtadan boshlanadi (oldingi sahna kamerasi)
  davlatlar?: XaritaDavlat[];
  /** oldingi sahnalarda belgilangan, xira holda qoladigan davlatlar */
  saqlanganDavlatlar?: XaritaDavlat[];
  shaharlar?: XaritaShahar[];
  yonalish?: LonLat[];
  yonalishRang?: string;
  /** uchish davomiyligi, soniya (standart: 1.1) */
  uchish?: number;
}

export interface SarlavhaSozlama {
  asosiy: string;
  kichik?: string;
  ustki?: string; // masalan "1-QISM"
}

export interface VaqtNuqta {
  yil: string;
  matn: string;
}

export interface StatistikaSozlama {
  qiymat: number;
  prefiks?: string;
  suffiks?: string;
  izoh: string;
  onlik?: number;
  manba?: string;
}

export interface DiagrammaElement {
  nom: string;
  qiymat: number;
  rang?: string;
}

export interface IqtibosSozlama {
  matn: string;
  muallif: string;
  manba: string; // iqtibos manbasi MAJBURIY — to'qib chiqarilgan iqtibos taqiqlanadi
}

export interface Qatlam {
  rasm: string;
  chuqurlik: number; // 0 = eng orqa, 1 = eng old
}

export interface SfxSozlama {
  fayl: string; // sfx/whoosh.wav kabi (public/ ga nisbatan) yoki loyiha ichida
  vaqt: number; // sahna boshidan, soniya
  balandlik?: number;
}

export type SahnaTuri =
  | 'rasm'
  | 'xarita'
  | 'sarlavha'
  | 'vaqt_chizigi'
  | 'statistika'
  | 'diagramma'
  | 'iqtibos'
  | 'video';

export interface Sahna {
  id: string;
  turi: SahnaTuri;
  boshi: number;
  oxiri: number;
  matn?: string;
  rasm?: string;
  video?: string;
  manba?: Manba;
  manbaIzoh?: string;
  kamera?: { harakat: KameraHarakati; kuch?: number };
  qatlamlar?: Qatlam[];
  otish?: Otish;
  xarita?: XaritaSozlama;
  kartochkalar?: Kartochka[];
  sarlavha?: SarlavhaSozlama;
  vaqtChizigi?: { nuqtalar: VaqtNuqta[]; faol?: number; oldingiFaol?: number };
  statistika?: StatistikaSozlama;
  diagramma?: { elementlar: DiagrammaElement[]; birlik?: string; sarlavha?: string; manba?: string };
  iqtibos?: IqtibosSozlama;
  /** pastki chap burchakdagi joy/sana yorlig'i, masalan "Samarqand, 1404" */
  yorliq?: string;
  sfx?: SfxSozlama[];
}

export interface Uslub {
  aksent: string;
  ikkinchi: string;
  qorongi: string;
  shrift: string;
  subtitrUslubi: 'soz' | 'qator';
  donadorlik: boolean;
}

export interface Storyboard {
  meta: {
    sarlavha: string;
    eni: number;
    boyi: number;
    fps: number;
    davomiylik: number;
  };
  audio: {
    diktor?: string;
    musiqa?: string;
    musiqaBalandligi?: number;
    musiqaNutqdaBalandligi?: number;
  };
  subtitr: {
    yoqilgan: boolean;
    jumlalar: Jumla[];
  };
  sahnalar: Sahna[];
  uslub?: Partial<Uslub>;
}

export interface PlitkaManifest {
  maksDaraja: number;
  mavjud: string[];
}

export interface HujjatliProps extends Record<string, unknown> {
  storyboardYoli: string;
  storyboard?: Storyboard | null;
  plitkalar?: PlitkaManifest | null;
}
