import { geoBounds, geoCentroid } from 'd3-geo';
import type { Feature, FeatureCollection, Geometry, MultiPolygon, Polygon } from 'geojson';
import { useEffect, useState } from 'react';
import { continueRender, delayRender, staticFile } from 'remotion';
import { feature } from 'topojson-client';
import type { Topology } from 'topojson-specification';
import type { XaritaDavlat, XaritaKamera } from '../types';
import { DAVLAT_NOMLARI } from './davlatlar';

export type Davlat = Feature<Geometry, { name: string }> & { id?: string | number };

let dunyo: FeatureCollection<Geometry, { name: string }> | null = null;
let yuklanmoqda: Promise<void> | null = null;

const yuklash = () => {
  if (!yuklanmoqda) {
    yuklanmoqda = fetch(staticFile('xarita/countries-50m.json'))
      .then((r) => r.json())
      .then((topo: Topology) => {
        dunyo = feature(topo, topo.objects.countries) as unknown as FeatureCollection<Geometry, { name: string }>;
      })
      .catch((e) => {
        console.error('Xarita yuklanmadi. Avval scripts/xarita-tayyorlash.py ni ishga tushiring.', e);
      });
  }
  return yuklanmoqda;
};

/** world-atlas TopoJSON ni yuklaydi va yuklangach komponentni qayta chizadi (delayRender bilan). */
export const useDunyo = (kerak: boolean) => {
  const [d, setD] = useState(dunyo);
  const [h] = useState(() => (kerak && !dunyo ? delayRender('Dunyo xaritasi yuklanmoqda') : null));
  useEffect(() => {
    if (d || !kerak) return;
    yuklash().then(() => {
      setD(dunyo);
      if (h !== null) continueRender(h);
    });
  }, [d, h, kerak]);
  return d;
};

export const dunyoTayyor = () => dunyo;

const norm = (s: string) =>
  s
    .toLowerCase()
    .replace(/[ʻ‘’ʼ`']/g, "'")
    .replace(/\s+/g, ' ')
    .trim();

/** O'zbekcha yoki inglizcha nom (yoki ISO raqamli kod) bo'yicha davlatni topadi. */
export const davlatniTop = (nom: string): Davlat | null => {
  if (!dunyo) return null;
  const n = norm(nom);
  const atlasNomi = DAVLAT_NOMLARI[n] ?? nom;
  const an = norm(atlasNomi);
  return (
    (dunyo.features.find((f) => norm(f.properties.name) === an) as Davlat | undefined) ??
    (dunyo.features.find((f) => String((f as Davlat).id) === nom) as Davlat | undefined) ??
    null
  );
};

// ------------------------------------------------------------------ Web Mercator

export const dunyoEni = (zoom: number, eni: number) => 512 * Math.pow(2, zoom) * (eni / 1920);

/** lon/lat -> normallashgan Mercator [0..1] */
export const mercator = (lon: number, lat: number): [number, number] => {
  const l = Math.max(-85.05, Math.min(85.05, lat));
  const r = (l * Math.PI) / 180;
  return [(lon + 180) / 360, (1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2];
};

export const zoomDanEni = (zoom: number, eni: number) => eni / dunyoEni(zoom, eni);
export const eniDanZoom = (w: number, eni: number) => Math.log2(eni / w / (512 * (eni / 1920)));

// ------------------------------------------------------------------ avtomatik kamera

const polygonlar = (g: Geometry): Polygon[] => {
  if (g.type === 'Polygon') return [g];
  if (g.type === 'MultiPolygon') return (g as MultiPolygon).coordinates.map((c) => ({ type: 'Polygon', coordinates: c }));
  return [];
};

/** Davlatlarning asosiy qismini (mayda orollarsiz) kadrga sig'diradigan kamera. */
export const davlatlargaKamera = (
  davlatlar: XaritaDavlat[],
  eni: number,
  boyi: number,
  toldirish = 0.6,
): XaritaKamera | null => {
  const ft = davlatlar.map((d) => davlatniTop(d.nom)).filter(Boolean) as Davlat[];
  if (!ft.length) return null;
  let x1 = Infinity,
    y1 = Infinity,
    x2 = -Infinity,
    y2 = -Infinity;
  for (const f of ft) {
    const pol = polygonlar(f.geometry).map((p) => {
      const b = geoBounds({ type: 'Feature', geometry: p, properties: {} });
      let [lo1, la1] = b[0];
      let [lo2, la2] = b[1];
      if (lo2 < lo1) lo2 += 360; // antimeridian
      return { lo1, la1, lo2, la2, s: (lo2 - lo1) * (la2 - la1) };
    });
    const eng = Math.max(...pol.map((p) => p.s));
    for (const p of pol.filter((q) => q.s >= eng * 0.15)) {
      const [ax, ay] = mercator(p.lo1, p.la2);
      const [bx, by] = mercator(p.lo2, p.la1);
      x1 = Math.min(x1, ax);
      y1 = Math.min(y1, ay);
      x2 = Math.max(x2, bx);
      y2 = Math.max(y2, by);
    }
  }
  if (!isFinite(x1)) {
    const c = geoCentroid(ft[0]);
    return { markaz: [c[0], c[1]], zoom: 5 };
  }
  const cx = (x1 + x2) / 2;
  const cy = (y1 + y2) / 2;
  // Ko'rinadigan dunyo ulushi: kenglik va balandlik bo'yicha
  const w = Math.max((x2 - x1) / toldirish, ((y2 - y1) / toldirish) * (eni / boyi), 1e-4);
  const zoom = Math.min(9, Math.max(1.2, eniDanZoom(w, eni)));
  const lon = cx * 360 - 180;
  const lat = (Math.atan(Math.sinh(Math.PI * (1 - 2 * cy))) * 180) / Math.PI;
  return { markaz: [lon > 180 ? lon - 360 : lon, lat], zoom };
};
