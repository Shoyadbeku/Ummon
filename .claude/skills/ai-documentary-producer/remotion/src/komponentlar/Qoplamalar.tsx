import React from 'react';
import { Img, interpolate, random, useVideoConfig } from 'remotion';
import type { Jumla, Kartochka, Manba, Uslub } from '../types';
import { aktiv, chiqish, clamp, MANBA_MATNI, progress, olcham } from '../util';

// ------------------------------------------------------------------ Kartochkalar (namunadagi poster kartalari)

/**
 * Namunadagi uslub: qalin qorong'i bo'rtiq ramka, yumaloq burchak, o'ng-pastga tushgan soya.
 * Yangi karta pastdan "sakrab" markazga chiqadi, eskilari kichrayib yuqori burchaklarga suriladi.
 */
export const Kartochkalar: React.FC<{ kartalar: Kartochka[]; t: number; davom: number; asos: string }> = ({ kartalar, t, davom, asos }) => {
  const { width: eni, height: boyi } = useVideoConfig();
  const m = olcham(eni, boyi);
  const tik = boyi > eni;
  const n = kartalar.length;
  const vaqtlar = kartalar.map((k, i) => k.vaqt ?? 0.6 + (i * Math.max(0.6, davom - 1.2)) / Math.max(1, n));
  const kh = boyi * (tik ? 0.34 : 0.58);
  const kw = kh * 0.68;
  // pozitsiyalar: [x, y, masshtab, shaffoflik] — daraja (0 = eng yangi)
  const poz = tik
    ? [[0.5, 0.42, 1, 1], [0.2, 0.16, 0.6, 0.95], [0.82, 0.12, 0.5, 0.85], [0.95, -0.15, 0.4, 0]]
    : [[0.5, 0.44, 1, 1], [0.22, 0.3, 0.62, 0.95], [0.8, 0.26, 0.52, 0.85], [0.95, -0.2, 0.4, 0]];
  return (
    <div style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}>
      {kartalar.map((k, i) => {
        const kirish = progress(t, 1, vaqtlar[i], vaqtlar[i] + 0.5, chiqish);
        if (kirish <= 0) return null;
        let daraja = 0;
        for (let j = i + 1; j < n; j++) daraja += progress(t, 1, vaqtlar[j], vaqtlar[j] + 0.55, chiqish);
        const ip = (ix: number) => interpolate(daraja, [0, 1, 2, 3], poz.map((p) => p[ix]), { extrapolateRight: 'clamp' });
        const x = ip(0) * eni;
        const y = ip(1) * boyi + (1 - kirish) * boyi * 0.35;
        const sc = ip(2) * (0.75 + 0.25 * kirish);
        const op = ip(3) * clamp(kirish * 2);
        const aylanish = (1 - kirish) * -8 + (random(`k${i}`) - 0.5) * 3 * Math.min(1, daraja);
        const src = aktiv(asos, k.rasm);
        return (
          <div key={i} style={{
            position: 'absolute', left: x - kw / 2, top: y - kh / 2, width: kw, height: kh, opacity: op,
            transform: `scale(${sc}) rotate(${aylanish}deg)`, zIndex: 100 - Math.round(daraja * 10),
          }}>
            <div style={{
              position: 'absolute', inset: 0, borderRadius: kw * 0.07, overflow: 'hidden',
              border: `${7 * m}px solid #1b1b1d`,
              boxShadow: `${18 * m}px ${26 * m}px ${28 * m}px rgba(0,0,0,0.65), inset 0 0 0 ${2 * m}px rgba(255,255,255,0.35)`,
              background: '#222',
            }}>
              {src ? <Img src={src} style={{ width: '100%', height: '100%', objectFit: 'cover' }} /> : null}
              {/* bo'rtiq (bevel) yaltirash */}
              <div style={{
                position: 'absolute', inset: 0, borderRadius: kw * 0.06,
                boxShadow: `inset ${4 * m}px ${4 * m}px ${10 * m}px rgba(255,255,255,0.28), inset -${6 * m}px -${6 * m}px ${12 * m}px rgba(0,0,0,0.55)`,
              }} />
              {k.manba ? <ManbaBelgisi manba={k.manba} kichik /> : null}
            </div>
            {k.sarlavha ? (
              <div style={{
                position: 'absolute', left: '50%', bottom: -54 * m, transform: 'translateX(-50%)', whiteSpace: 'nowrap',
                fontFamily: 'Inter', fontWeight: 800, fontSize: 30 * m, color: '#fff', padding: `${6 * m}px ${16 * m}px`,
                background: 'rgba(0,0,0,0.6)', borderRadius: 8 * m,
              }}>{k.sarlavha}</div>
            ) : null}
          </div>
        );
      })}
    </div>
  );
};

// ------------------------------------------------------------------ Manba belgisi

/** Tasvir turini ochiq ko'rsatadi: AI TASVIR, ARXIV FOTO, XARITA ... (shaffoflik va halollik uchun). */
export const ManbaBelgisi: React.FC<{ manba: Manba; izoh?: string; kichik?: boolean }> = ({ manba, izoh, kichik }) => {
  const { width: eni, height: boyi } = useVideoConfig();
  const m = olcham(eni, boyi) * (kichik ? 0.75 : 1);
  const ai = manba === 'ai' || manba === 'rekonstruksiya';
  return (
    <div style={{
      position: 'absolute', top: (kichik ? 14 : 36) * m, right: (kichik ? 14 : 40) * m, display: 'flex', alignItems: 'center', gap: 8 * m,
      padding: `${5 * m}px ${12 * m}px`, borderRadius: 6 * m, background: 'rgba(0,0,0,0.5)', backdropFilter: 'blur(4px)',
      fontFamily: 'Inter', fontWeight: 700, fontSize: 18 * m, letterSpacing: 1.5 * m, color: 'rgba(255,255,255,0.9)', zIndex: 200,
    }}>
      <span style={{ width: 9 * m, height: 9 * m, borderRadius: '50%', background: ai ? '#FF6B6B' : '#5BE37D' }} />
      {MANBA_MATNI[manba] ?? manba.toUpperCase()}
      {izoh ? <span style={{ fontWeight: 500, opacity: 0.8 }}>· {izoh}</span> : null}
    </div>
  );
};

// ------------------------------------------------------------------ Joy/sana yorlig'i (lower third)

export const Yorliq: React.FC<{ matn: string; t: number; davom: number; uslub: Uslub }> = ({ matn, t, davom, uslub }) => {
  const { width: eni, height: boyi } = useVideoConfig();
  const m = olcham(eni, boyi);
  const kir = progress(t, 1, 0.3, 0.8, chiqish);
  const chiq = 1 - progress(t, 1, davom - 0.4, davom, chiqish);
  const p = Math.min(kir, chiq);
  return (
    <div style={{ position: 'absolute', left: 70 * m, top: boyi * 0.08, display: 'flex', alignItems: 'stretch', opacity: p, transform: `translateX(${(1 - p) * -40}px)` }}>
      <div style={{ width: 8 * m, background: uslub.aksent, borderRadius: 4 * m }} />
      <div style={{
        marginLeft: 14 * m, padding: `${10 * m}px ${22 * m}px`, background: 'rgba(5,20,30,0.75)', borderRadius: 6 * m,
        fontFamily: 'Inter', fontWeight: 800, fontSize: 34 * m, color: '#fff', letterSpacing: 1 * m,
      }}>{matn}</div>
    </div>
  );
};

// ------------------------------------------------------------------ Subtitrlar

/**
 * Ikki uslub:
 *  - 'soz'  : namunadagidek — bitta so'z, katta, oq, qora konturli, pastki markazda, "pop" bilan
 *  - 'qator': 16:9 hujjatli film uchun — 1 qator (≤ 7 so'z) va hozir aytilayotgan so'z aksent rangda
 */
export const Subtitr: React.FC<{ jumlalar: Jumla[]; vaqt: number; uslub: Uslub }> = ({ jumlalar, vaqt, uslub }) => {
  const { width: eni, height: boyi } = useVideoConfig();
  const m = Math.min(eni, boyi * 16 / 9) / 1920;
  const tik = boyi > eni;
  const j = jumlalar.find((x) => vaqt >= x.boshi - 0.05 && vaqt <= x.oxiri + 0.25);
  if (!j || !j.sozlar.length) return null;
  const kontur = `-3px -3px 0 #000, 3px -3px 0 #000, -3px 3px 0 #000, 3px 3px 0 #000, 0 6px 14px rgba(0,0,0,0.7)`;

  if (uslub.subtitrUslubi === 'soz') {
    let idx = j.sozlar.findIndex((s) => vaqt >= s.boshi && vaqt < s.oxiri);
    if (idx < 0) idx = vaqt < j.sozlar[0].boshi ? 0 : j.sozlar.length - 1;
    const s = j.sozlar[idx];
    const p = progress(vaqt, 1, s.boshi, s.boshi + 0.12, chiqish);
    return (
      <div style={{ position: 'absolute', left: 0, right: 0, top: boyi * (tik ? 0.72 : 0.78), textAlign: 'center' }}>
        <span style={{
          display: 'inline-block', fontFamily: 'Inter', fontWeight: 800, fontSize: tik ? 76 * (eni / 1080) : 84 * m,
          color: '#fff', textShadow: kontur, transform: `scale(${0.82 + 0.18 * p})`,
        }}>{s.s}</span>
      </div>
    );
  }

  // 'qator' — jumlani ≤7 so'zli bo'laklarga bo'lamiz
  const bolaklar: (typeof j.sozlar)[] = [];
  let joriy: typeof j.sozlar = [];
  for (const s of j.sozlar) {
    joriy.push(s);
    const tugadi = /[,.;:!?…—]$/.test(s.s) && joriy.length >= 3;
    if (joriy.length >= 7 || tugadi) {
      bolaklar.push(joriy);
      joriy = [];
    }
  }
  if (joriy.length) {
    if (joriy.length <= 2 && bolaklar.length) bolaklar[bolaklar.length - 1].push(...joriy);
    else bolaklar.push(joriy);
  }
  const bolak = bolaklar.find((b) => vaqt <= b[b.length - 1].oxiri + 0.05) ?? bolaklar[bolaklar.length - 1];
  const kir = progress(vaqt, 1, bolak[0].boshi - 0.05, bolak[0].boshi + 0.12, chiqish);
  return (
    <div style={{ position: 'absolute', left: 0, right: 0, bottom: boyi * (tik ? 0.2 : 0.075), display: 'flex', justifyContent: 'center' }}>
      <div style={{
        maxWidth: eni * 0.82, textAlign: 'center', fontFamily: 'Inter', fontWeight: 800, fontSize: tik ? 60 * (eni / 1080) : 54 * m, lineHeight: 1.25,
        color: '#fff', textShadow: kontur, transform: `translateY(${(1 - kir) * 14}px)`, opacity: clamp(kir * 1.5),
      }}>
        {bolak.map((s, i) => {
          const aytilgan = vaqt >= s.boshi;
          const hozir = vaqt >= s.boshi && vaqt < s.oxiri;
          return (
            <React.Fragment key={i}>
              <span style={{ color: hozir ? uslub.aksent : aytilgan ? '#fff' : 'rgba(255,255,255,0.88)', display: 'inline-block' }}>
                {s.s}
              </span>
              {i < bolak.length - 1 ? ' ' : null}
            </React.Fragment>
          );
        })}
      </div>
    </div>
  );
};

// ------------------------------------------------------------------ Effektlar

/** Kinematografik plyonka donadorligi (har kadrda o'zgaradi) va vinyetka. */
export const Donadorlik: React.FC<{ kadr: number }> = ({ kadr }) => {
  const { width: eni, height: boyi } = useVideoConfig();
  return (
    <>
      <svg width={eni} height={boyi} style={{ position: 'absolute', inset: 0, opacity: 0.07, mixBlendMode: 'overlay', pointerEvents: 'none' }}>
        <filter id="don">
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={kadr % 97} />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter="url(#don)" />
      </svg>
      <div style={{ position: 'absolute', inset: 0, pointerEvents: 'none', background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.42) 100%)' }} />
    </>
  );
};
