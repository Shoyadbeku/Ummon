import { interpolateZoom } from 'd3-interpolate';
import { geoMercator, geoPath } from 'd3-geo';
import React from 'react';
import { useVideoConfig } from 'remotion';
import type { PlitkaManifest, Sahna, XaritaDavlat, XaritaKamera } from '../types';
import { chiqish, clamp, DAVLAT_RANGLARI, progress, silliq, olcham } from '../util';
import { OZBEKCHA_YORLIQ } from '../xarita/davlatlar';
import { davlatniTop, dunyoEni, eniDanZoom, mercator, zoomDanEni } from '../xarita/geo';
import { Plitkalar } from '../xarita/Plitkalar';

interface Props {
  sahna: Sahna;
  t: number; // sahna boshidan soniya
  davom: number;
  kamera: XaritaKamera;
  oldingiKamera: XaritaKamera | null;
  plitkalar: PlitkaManifest | null | undefined;
}

/** Kamera holati: uchish (van Wijk egri chizig'i) + yetib kelgach sekin yaqinlashish. */
const kameraHolati = (t: number, davom: number, k: XaritaKamera, o: XaritaKamera | null, eni: number, uchish: number) => {
  const [bx, by] = mercator(k.markaz[0], k.markaz[1]);
  const bw = zoomDanEni(k.zoom, eni);
  const boshlang = o ?? { markaz: k.markaz, zoom: k.zoom - 1.3 };
  const [ax, ay] = mercator(boshlang.markaz[0], boshlang.markaz[1]);
  const aw = zoomDanEni(boshlang.zoom, eni);
  const u = Math.min(uchish, davom * 0.6);
  const p = progress(t, 1, 0, u, silliq);
  const iz = interpolateZoom([ax, ay, aw], [bx, by, bw]);
  const [cx, cy, w] = iz(p);
  // Yetib kelgandan keyin sekin "push-in" (namunadagi doimiy harakat)
  const qolgan = clamp((t - u) / Math.max(0.5, davom - u));
  const qoshimcha = 0.22 * qolgan;
  const zoom = eniDanZoom(w, eni) + qoshimcha;
  return { cx, cy, zoom, harakatda: p < 1 };
};

export const XaritaSahna: React.FC<Props> = ({ sahna, t, davom, kamera, oldingiKamera, plitkalar }) => {
  const { width: eni, height: boyi, fps } = useVideoConfig();
  const x = sahna.xarita ?? {};
  const uchish = x.uchish ?? (oldingiKamera ? 1.1 : 0.9);
  const { cx, cy, zoom } = kameraHolati(t, davom, kamera, oldingiKamera, eni, uchish);
  const W = dunyoEni(zoom, eni);

  const proj = geoMercator()
    .scale(W / (2 * Math.PI))
    .translate([eni / 2 - (cx - 0.5) * W, boyi / 2 - (cy - 0.5) * W]);
  const yol = geoPath(proj);
  const nuqta = (lon: number, lat: number) => proj([lon, lat]) ?? [0, 0];

  const kelish = Math.min(uchish, davom * 0.6);
  const masshtab = olcham(eni, boyi);

  const davlatChiz = (d: XaritaDavlat, i: number, saqlangan: boolean) => {
    const f = davlatniTop(d.nom);
    if (!f) return null;
    const p = yol(f) ?? '';
    const rang = d.rang ?? DAVLAT_RANGLARI[i % DAVLAT_RANGLARI.length];
    const bosh = saqlangan ? -10 : d.vaqt ?? kelish * 0.55 + i * 0.35;
    const chegara = saqlangan ? 1 : progress(t, 1, bosh, bosh + 0.7, chiqish);
    const toldir = saqlangan ? 0.42 : progress(t, 1, bosh + 0.25, bosh + 0.75, chiqish);
    const chaqnash = saqlangan ? 0 : Math.max(0, 1 - Math.abs(t - (bosh + 0.45)) / 0.25) * 0.5;
    return (
      <g key={`${saqlangan ? 's' : 'd'}-${d.nom}`}>
        {/* tekstura ko'rinib turadigan yorqin rang (hard-light) + bir tekis qatlam */}
        <path d={p} fill={rang} opacity={toldir} style={{ mixBlendMode: 'hard-light' }} />
        <path d={p} fill={rang} opacity={toldir * (saqlangan ? 0.25 : 0.5)} />
        <path d={p} fill="#ffffff" opacity={chaqnash} />
        <path
          d={p}
          fill="none"
          stroke="#ffffff"
          strokeWidth={(saqlangan ? 1.6 : 3) * masshtab}
          strokeLinejoin="round"
          pathLength={1}
          strokeDasharray={1}
          strokeDashoffset={1 - chegara}
          opacity={saqlangan ? 0.5 : 0.95}
          style={{ filter: `drop-shadow(0 0 ${6 * masshtab}px rgba(255,255,255,0.55))` }}
        />
      </g>
    );
  };

  const davlatYorliqlari = (x.davlatlar ?? []).map((d, i) => {
    if (!d.yorliq) return null;
    const f = davlatniTop(d.nom);
    if (!f) return null;
    const c = yol.centroid(f);
    const matn = typeof d.yorliq === 'string' ? d.yorliq : OZBEKCHA_YORLIQ[f.properties.name] ?? d.nom;
    const bosh = (d.vaqt ?? kelish * 0.55 + i * 0.35) + 0.4;
    const p = progress(t, 1, bosh, bosh + 0.5, chiqish);
    return (
      <div
        key={`y-${d.nom}`}
        style={{
          position: 'absolute',
          left: c[0],
          top: c[1],
          transform: `translate(-50%, -50%) scale(${0.85 + 0.15 * p})`,
          opacity: p,
          fontFamily: 'Inter',
          fontWeight: 900,
          fontSize: 54 * masshtab,
          letterSpacing: 4 * masshtab,
          color: '#fff',
          textTransform: 'uppercase',
          textShadow: '0 4px 18px rgba(0,0,0,0.75), 0 0 2px rgba(0,0,0,0.9)',
          whiteSpace: 'nowrap',
        }}
      >
        {matn}
      </div>
    );
  });

  // Yo'nalish (marshrut) chizig'i
  let yonalish: React.ReactNode = null;
  let yonalishBoshi: [number, number] | null = null;
  if (x.yonalish && x.yonalish.length > 1) {
    const chiziq = { type: 'LineString' as const, coordinates: x.yonalish };
    const d = yol(chiziq) ?? '';
    const p = progress(t, 1, kelish * 0.8, Math.max(kelish * 0.8 + 0.8, davom * 0.85), silliq);
    const rang = x.yonalishRang ?? '#FFD24A';
    // Bosh nuqta: chiziq bo'ylab p ulushdagi nuqta (segment uzunliklari bo'yicha)
    const pts = x.yonalish.map(([lo, la]) => nuqta(lo, la));
    const uz = pts.slice(1).map((q, i) => Math.hypot(q[0] - pts[i][0], q[1] - pts[i][1]));
    const jami = uz.reduce((a, b) => a + b, 0);
    let qoldiq = p * jami;
    for (let i = 0; i < uz.length; i++) {
      if (qoldiq <= uz[i] || i === uz.length - 1) {
        const k = uz[i] ? clamp(qoldiq / uz[i]) : 0;
        yonalishBoshi = [pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k];
        break;
      }
      qoldiq -= uz[i];
    }
    yonalish = (
      <g>
        <path d={d} fill="none" stroke="rgba(0,0,0,0.45)" strokeWidth={9 * masshtab} pathLength={1}
          strokeDasharray={1} strokeDashoffset={1 - p} strokeLinecap="round" strokeLinejoin="round" />
        <path d={d} fill="none" stroke={rang} strokeWidth={5 * masshtab} pathLength={1} strokeDasharray={1}
          strokeDashoffset={1 - p} strokeLinecap="round" strokeLinejoin="round"
          style={{ filter: `drop-shadow(0 0 ${8 * masshtab}px ${rang})` }} />
        {p > 0 && p < 1 && yonalishBoshi ? (
          <circle cx={yonalishBoshi[0]} cy={yonalishBoshi[1]} r={10 * masshtab} fill="#fff" stroke={rang} strokeWidth={4 * masshtab} />
        ) : null}
      </g>
    );
  }

  const shaharlar = (x.shaharlar ?? []).map((s, i) => {
    const [px, py] = nuqta(s.lon, s.lat);
    const bosh = s.vaqt ?? kelish * 0.7 + i * 0.45;
    const p = progress(t, 1, bosh, bosh + 0.45, chiqish);
    const puls = ((t - bosh) * fps) % (1.4 * fps) / (1.4 * fps);
    if (p <= 0) return null;
    return (
      <div key={`sh-${s.nom}`} style={{ position: 'absolute', left: px, top: py, opacity: p }}>
        <div style={{
          position: 'absolute', width: 70 * masshtab, height: 70 * masshtab, left: -35 * masshtab, top: -35 * masshtab,
          borderRadius: '50%', border: `${3 * masshtab}px solid rgba(255,255,255,${0.8 * (1 - puls)})`,
          transform: `scale(${0.3 + puls})`,
        }} />
        <div style={{
          position: 'absolute', width: 18 * masshtab, height: 18 * masshtab, left: -9 * masshtab, top: -9 * masshtab,
          borderRadius: '50%', background: '#fff', boxShadow: `0 0 ${14 * masshtab}px rgba(255,210,74,0.9)`,
          border: `${4 * masshtab}px solid #FFD24A`, transform: `scale(${p})`,
        }} />
        <div style={{
          position: 'absolute', left: 22 * masshtab, top: -24 * masshtab, padding: `${6 * masshtab}px ${16 * masshtab}px`,
          background: 'rgba(8,20,30,0.82)', borderRadius: 8 * masshtab, color: '#fff', fontFamily: 'Inter',
          fontWeight: 800, fontSize: 30 * masshtab, whiteSpace: 'nowrap', borderLeft: `${5 * masshtab}px solid #FFD24A`,
          transform: `translateX(${(1 - p) * -20 * masshtab}px)`, boxShadow: '0 6px 20px rgba(0,0,0,0.45)',
        }}>
          {s.nom}
        </div>
      </div>
    );
  });

  return (
    <div style={{ position: 'absolute', inset: 0, overflow: 'hidden', background: '#0b2a3d' }}>
      <Plitkalar cx={cx} cy={cy} W={W} eni={eni} boyi={boyi} manifest={plitkalar} />
      <svg width={eni} height={boyi} style={{ position: 'absolute', inset: 0 }}>
        {(x.saqlanganDavlatlar ?? []).map((d, i) => davlatChiz(d, i + 3, true))}
        {(x.davlatlar ?? []).map((d, i) => davlatChiz(d, i, false))}
        {yonalish}
      </svg>
      {davlatYorliqlari}
      {shaharlar}
    </div>
  );
};
