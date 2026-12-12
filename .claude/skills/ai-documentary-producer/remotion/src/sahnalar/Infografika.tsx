import React from 'react';
import { Img, useVideoConfig } from 'remotion';
import type { Sahna, Uslub } from '../types';
import { aktiv, chiqish, clamp, progress, silliq, olcham } from '../util';

interface Props {
  sahna: Sahna;
  t: number;
  davom: number;
  asos: string;
  uslub: Uslub;
}

/** Infografika sahnalari uchun umumiy fon: xira rasm yoki to'q gradient + sekin harakatlanuvchi to'r. */
const Fon: React.FC<{ sahna: Sahna; t: number; asos: string; uslub: Uslub }> = ({ sahna, t, asos, uslub }) => {
  const { width: eni, height: boyi } = useVideoConfig();
  const src = aktiv(asos, sahna.rasm);
  return (
    <div style={{ position: 'absolute', inset: 0, overflow: 'hidden', background: uslub.qorongi }}>
      {src ? (
        <Img
          src={src}
          style={{
            position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover',
            transform: `scale(${1.15 + t * 0.01})`, filter: 'blur(14px) brightness(0.35) saturate(0.8)',
          }}
        />
      ) : (
        <div
          style={{
            position: 'absolute', inset: 0,
            background: `radial-gradient(ellipse at 30% 20%, #12506b 0%, ${uslub.qorongi} 55%, #01141d 100%)`,
          }}
        />
      )}
      <svg width={eni} height={boyi} style={{ position: 'absolute', inset: 0, opacity: 0.12 }}>
        {Array.from({ length: 24 }).map((_, i) => (
          <line key={`v${i}`} x1={((i * 96 + t * 12) % (eni + 96)) - 48} y1={0} x2={((i * 96 + t * 12) % (eni + 96)) - 48} y2={boyi} stroke="#7fd3ff" strokeWidth={1} />
        ))}
        {Array.from({ length: 14 }).map((_, i) => (
          <line key={`h${i}`} x1={0} y1={i * 96} x2={eni} y2={i * 96} stroke="#7fd3ff" strokeWidth={1} />
        ))}
      </svg>
    </div>
  );
};

const harf = (s: number) => ({ fontFamily: 'Inter', color: '#fff', fontSize: s });

// ------------------------------------------------------------------ Sarlavha (kinetik tipografiya)

export const SarlavhaSahna: React.FC<Props> = ({ sahna, t, asos, uslub }) => {
  const { width: eni, height: boyi } = useVideoConfig();
  const m = olcham(eni, boyi);
  const s = sahna.sarlavha ?? { asosiy: sahna.matn ?? '' };
  const sozlar = s.asosiy.split(/\s+/);
  const chiziq = progress(t, 1, 0.35, 1.0, chiqish);
  return (
    <div style={{ position: 'absolute', inset: 0 }}>
      <Fon sahna={sahna} t={t} asos={asos} uslub={uslub} />
      <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', padding: 120 * m }}>
        {s.ustki ? (
          <div style={{ ...harf(30 * m), fontWeight: 800, letterSpacing: 10 * m, color: uslub.aksent, opacity: progress(t, 1, 0, 0.4), marginBottom: 24 * m }}>
            {s.ustki.toUpperCase()}
          </div>
        ) : null}
        <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: `${10 * m}px ${26 * m}px`, maxWidth: 1500 * m }}>
          {sozlar.map((w, i) => {
            const p = progress(t, 1, 0.08 + i * 0.09, 0.55 + i * 0.09, chiqish);
            return (
              <span key={i} style={{ display: 'inline-block', overflow: 'hidden', paddingBottom: 8 * m }}>
                <span style={{
                  display: 'inline-block', ...harf(118 * m), fontWeight: 900, lineHeight: 1.05, letterSpacing: -2 * m,
                  transform: `translateY(${(1 - p) * 110}%)`, textShadow: '0 10px 40px rgba(0,0,0,0.5)',
                }}>{w}</span>
              </span>
            );
          })}
        </div>
        <div style={{ width: 380 * m * chiziq, height: 8 * m, background: uslub.aksent, borderRadius: 4 * m, marginTop: 34 * m, boxShadow: `0 0 24px ${uslub.aksent}` }} />
        {s.kichik ? (
          <div style={{ ...harf(40 * m), fontWeight: 600, opacity: progress(t, 1, 0.7, 1.2), marginTop: 30 * m, color: 'rgba(255,255,255,0.85)', transform: `translateY(${(1 - progress(t, 1, 0.7, 1.2, chiqish)) * 20}px)` }}>
            {s.kichik}
          </div>
        ) : null}
      </div>
    </div>
  );
};

// ------------------------------------------------------------------ Vaqt chizig'i

export const VaqtChizigiSahna: React.FC<Props> = ({ sahna, t, davom, asos, uslub }) => {
  const { width: eni, height: boyi } = useVideoConfig();
  const m = olcham(eni, boyi);
  const vc = sahna.vaqtChizigi ?? { nuqtalar: [] };
  const n = vc.nuqtalar.length;
  const faol = vc.faol ?? n - 1;
  const oldingi = vc.oldingiFaol ?? Math.max(0, faol - 1);
  const tik = boyi > eni;
  const qadam = tik ? eni * 0.4 : 520 * m;
  const matnEni = tik ? eni * 0.37 : 440 * m;
  // Kamera faol nuqtaga suriladi
  const p = progress(t, 1, 0.1, Math.min(1.4, davom * 0.5), silliq);
  const fokus = oldingi + (faol - oldingi) * p;
  const siljish = eni / 2 - fokus * qadam;
  const y = boyi * 0.52;
  const chiziqP = progress(t, 1, 0, 0.9, chiqish);
  return (
    <div style={{ position: 'absolute', inset: 0 }}>
      <Fon sahna={sahna} t={t} asos={asos} uslub={uslub} />
      <div style={{ position: 'absolute', left: 0, top: 0, width: eni, height: boyi, transform: `translateX(${siljish}px)` }}>
        <div style={{ position: 'absolute', left: -eni, top: y - 3 * m, width: (n + 2) * qadam + 2 * eni, height: 6 * m, background: 'rgba(255,255,255,0.25)' }} />
        <div style={{ position: 'absolute', left: -eni, top: y - 3 * m, width: (eni + fokus * qadam) * chiziqP, height: 6 * m, background: uslub.aksent, boxShadow: `0 0 18px ${uslub.aksent}` }} />
        {vc.nuqtalar.map((q, i) => {
          const korinish = i <= faol ? 1 : 0.35;
          const aktivlik = i === faol ? progress(t, 1, 0.5, 1.1, chiqish) : 0;
          const tepada = i % 2 === 0;
          return (
            <div key={i} style={{ position: 'absolute', left: i * qadam, top: y, opacity: korinish }}>
              <div style={{
                position: 'absolute', width: (26 + 14 * aktivlik) * m, height: (26 + 14 * aktivlik) * m, borderRadius: '50%',
                left: -(13 + 7 * aktivlik) * m, top: -(13 + 7 * aktivlik) * m, background: i <= faol ? uslub.aksent : '#fff',
                border: `${5 * m}px solid #fff`, boxShadow: `0 0 ${20 + 30 * aktivlik}px ${uslub.aksent}`,
              }} />
              <div style={{
                position: 'absolute', left: -matnEni / 2, width: matnEni, textAlign: 'center',
                top: tepada ? -230 * m : 50 * m, transform: `scale(${1 + 0.12 * aktivlik})`,
              }}>
                <div style={{ ...harf(Math.min(84, 520 / Math.max(4, q.yil.length)) * m), fontWeight: 900, color: i === faol ? uslub.aksent : '#fff', textShadow: '0 6px 24px rgba(0,0,0,0.6)', whiteSpace: 'nowrap' }}>{q.yil}</div>
                <div style={{ ...harf((tik ? 28 : 32) * m), fontWeight: 600, lineHeight: 1.25, color: 'rgba(255,255,255,0.9)', marginTop: 6 * m }}>{q.matn}</div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

// ------------------------------------------------------------------ Statistika (raqam hisoblagich)

export const StatistikaSahna: React.FC<Props> = ({ sahna, t, davom, asos, uslub }) => {
  const { width: eni, height: boyi } = useVideoConfig();
  const m = olcham(eni, boyi);
  const s = sahna.statistika ?? { qiymat: 0, izoh: '' };
  const p = progress(t, 1, 0.2, Math.min(2.0, davom * 0.6), (x) => 1 - Math.pow(1 - x, 3));
  const qiymat = s.qiymat * p;
  const onlik = s.onlik ?? (Number.isInteger(s.qiymat) ? 0 : 1);
  const matn = qiymat.toLocaleString('en-US', { minimumFractionDigits: onlik, maximumFractionDigits: onlik }).replace(/,/g, ' ');
  const halqa = clamp(p);
  const R = Math.min(330 * m, eni * 0.4);
  const uzun = `${s.prefiks ?? ''}${s.qiymat.toLocaleString('en-US')}${s.suffiks ?? ''}`.length;
  const raqamOlcham = Math.min(150, 760 / Math.max(4, uzun)) * m;
  return (
    <div style={{ position: 'absolute', inset: 0 }}>
      <Fon sahna={sahna} t={t} asos={asos} uslub={uslub} />
      <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <svg width={R * 2 + 40} height={R * 2 + 40} style={{ position: 'absolute' }}>
          <circle cx={R + 20} cy={R + 20} r={R} fill="none" stroke="rgba(255,255,255,0.12)" strokeWidth={14 * m} />
          <circle cx={R + 20} cy={R + 20} r={R} fill="none" stroke={uslub.aksent} strokeWidth={14 * m} strokeLinecap="round"
            pathLength={1} strokeDasharray={1} strokeDashoffset={1 - halqa} transform={`rotate(-90 ${R + 20} ${R + 20})`}
            style={{ filter: `drop-shadow(0 0 16px ${uslub.aksent})` }} />
        </svg>
        <div style={{ textAlign: 'center', transform: `scale(${0.9 + 0.1 * progress(t, 1, 0, 0.5, chiqish)})` }}>
          <div style={{ ...harf(raqamOlcham), fontWeight: 900, letterSpacing: -3 * m, fontVariantNumeric: 'tabular-nums', textShadow: '0 10px 40px rgba(0,0,0,0.5)' }}>
            {s.prefiks ?? ''}{matn}<span style={{ color: uslub.aksent }}>{s.suffiks ?? ''}</span>
          </div>
          <div style={{ ...harf(40 * m), fontWeight: 700, maxWidth: 520 * m, margin: '0 auto', lineHeight: 1.2, opacity: progress(t, 1, 0.5, 1.0), color: 'rgba(255,255,255,0.9)' }}>{s.izoh}</div>
          {s.manba ? <div style={{ ...harf(22 * m), fontWeight: 500, opacity: 0.6 * progress(t, 1, 0.8, 1.3), marginTop: 14 * m }}>Manba: {s.manba}</div> : null}
        </div>
      </div>
    </div>
  );
};

// ------------------------------------------------------------------ Ustunli diagramma

export const DiagrammaSahna: React.FC<Props> = ({ sahna, t, davom, asos, uslub }) => {
  const { width: eni, height: boyi } = useVideoConfig();
  const m = olcham(eni, boyi);
  const d = sahna.diagramma ?? { elementlar: [] };
  const maks = Math.max(...d.elementlar.map((e) => e.qiymat), 1);
  const ustunEni = Math.min(220 * m, (eni * 0.7) / Math.max(1, d.elementlar.length) - 40 * m);
  const balandlik = boyi * 0.5;
  return (
    <div style={{ position: 'absolute', inset: 0 }}>
      <Fon sahna={sahna} t={t} asos={asos} uslub={uslub} />
      {d.sarlavha ? (
        <div style={{ position: 'absolute', top: 90 * m, width: '100%', textAlign: 'center', ...harf(60 * m), fontWeight: 900, opacity: progress(t, 1, 0, 0.4) }}>{d.sarlavha}</div>
      ) : null}
      <div style={{ position: 'absolute', left: 0, right: 0, bottom: boyi * 0.2, display: 'flex', justifyContent: 'center', alignItems: 'flex-end', gap: 40 * m }}>
        {d.elementlar.map((e, i) => {
          const p = progress(t, 1, 0.2 + i * 0.15, Math.min(0.2 + i * 0.15 + 1.2, davom * 0.8), chiqish);
          const h = (e.qiymat / maks) * balandlik * p;
          const rang = e.rang ?? (i === d.elementlar.length - 1 ? uslub.aksent : '#3FA9F5');
          return (
            <div key={i} style={{ width: ustunEni, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
              <div style={{ ...harf(44 * m), fontWeight: 900, marginBottom: 10 * m, opacity: p, fontVariantNumeric: 'tabular-nums' }}>
                {Math.round(e.qiymat * p).toLocaleString('en-US').replace(/,/g, ' ')}{d.birlik ? <span style={{ fontSize: 26 * m, opacity: 0.8 }}> {d.birlik}</span> : null}
              </div>
              <div style={{ width: '100%', height: h, background: `linear-gradient(180deg, ${rang}, ${rang}99)`, borderRadius: `${10 * m}px ${10 * m}px 0 0`, boxShadow: `0 0 30px ${rang}66` }} />
              <div style={{ ...harf(30 * m), fontWeight: 700, marginTop: 16 * m, textAlign: 'center', lineHeight: 1.15 }}>{e.nom}</div>
            </div>
          );
        })}
      </div>
      {d.manba ? <div style={{ position: 'absolute', bottom: 40 * m, right: 60 * m, ...harf(22 * m), opacity: 0.6 }}>Manba: {d.manba}</div> : null}
    </div>
  );
};

// ------------------------------------------------------------------ Iqtibos (faqat manbali, haqiqiy iqtiboslar)

export const IqtibosSahna: React.FC<Props> = ({ sahna, t, asos, uslub }) => {
  const { width: eni, height: boyi } = useVideoConfig();
  const m = olcham(eni, boyi);
  const q = sahna.iqtibos;
  if (!q) return null;
  const sozlar = q.matn.split(/\s+/);
  return (
    <div style={{ position: 'absolute', inset: 0 }}>
      <Fon sahna={sahna} t={t} asos={asos} uslub={uslub} />
      <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', justifyContent: 'center', padding: `0 ${220 * m}px` }}>
        <div style={{ ...harf(220 * m), fontWeight: 900, color: uslub.aksent, lineHeight: 0.6, opacity: progress(t, 1, 0, 0.4) }}>“</div>
        <div style={{ ...harf(62 * m), fontWeight: 700, lineHeight: 1.3 }}>
          {sozlar.map((w, i) => (
            <span key={i} style={{ opacity: 0.15 + 0.85 * progress(t, 1, 0.2 + i * 0.06, 0.5 + i * 0.06) }}>{w} </span>
          ))}
        </div>
        <div style={{ ...harf(34 * m), fontWeight: 800, marginTop: 40 * m, color: uslub.aksent, opacity: progress(t, 1, 0.8, 1.2) }}>— {q.muallif}</div>
        <div style={{ ...harf(24 * m), fontWeight: 500, marginTop: 8 * m, opacity: 0.65 * progress(t, 1, 1.0, 1.4) }}>{q.manba}</div>
      </div>
    </div>
  );
};
