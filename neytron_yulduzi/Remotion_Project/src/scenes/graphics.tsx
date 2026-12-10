import React from 'react';
import {AbsoluteFill, interpolate, random, useVideoConfig} from 'remotion';
import {C, Citation, FONT, GraphicBG, MONO, ease, pop, useT} from '../components/core';

/** helper: frames since an absolute audio timestamp, given the scene start `at` (seconds) */
const useRel = (at: number) => {
  const {f, fps} = useT();
  return {f, fps, r: (sec: number) => (sec - at) * fps};
};

const Big: React.FC<{children: React.ReactNode; size?: number; color?: string; style?: React.CSSProperties}> = ({
  children,
  size = 96,
  color = C.ink,
  style,
}) => (
  <div
    style={{
      fontFamily: FONT,
      fontWeight: 900,
      fontSize: size,
      color,
      lineHeight: 1.02,
      textTransform: 'uppercase',
      textShadow: '0 8px 40px rgba(0,0,0,0.6)',
      ...style,
    }}
  >
    {children}
  </div>
);

const fmt = (n: number) => Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ' ');

/* ================= PHONE ================= */
export const Phone: React.FC<{children: React.ReactNode; x?: number; y?: number; scale?: number; tilt?: number}> = ({
  children,
  x = 0,
  y = 0,
  scale = 1,
  tilt = 0,
}) => (
  <div
    style={{
      position: 'absolute',
      left: '50%',
      top: '50%',
      width: 380,
      height: 780,
      marginLeft: -190 + x,
      marginTop: -390 + y,
      transform: `scale(${scale}) rotate(${tilt}deg)`,
      borderRadius: 54,
      background: '#0b0d12',
      border: '10px solid #1d2029',
      boxShadow: '0 40px 120px rgba(0,0,0,0.7), 0 0 0 2px #2c303b, 0 0 80px rgba(226,53,63,0.25)',
      overflow: 'hidden',
    }}
  >
    <div style={{position: 'absolute', top: 12, left: '50%', marginLeft: -60, width: 120, height: 28, borderRadius: 14, background: '#000', zIndex: 5}} />
    <div style={{position: 'absolute', inset: 0, fontFamily: FONT, color: C.ink}}>{children}</div>
  </div>
);

const Reel: React.FC<{f: number; stopAt: number; sym: string; offset?: number}> = ({f, stopAt, sym, offset = 0}) => {
  const syms = ['7', '🍒', 'BAR', '🔔', '💎', '🍋'];
  const spinning = f < stopAt;
  const idx = Math.floor((f + offset) / 2) % syms.length;
  const shown = spinning ? syms[idx] : sym;
  return (
    <div
      style={{
        width: 98,
        height: 130,
        borderRadius: 14,
        background: 'linear-gradient(#fff, #d9d6cf)',
        color: shown === '7' ? C.red : '#1a1a1a',
        fontWeight: 900,
        fontSize: shown === 'BAR' ? 36 : 64,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        filter: spinning ? 'blur(1.6px)' : 'none',
        transform: spinning ? `translateY(${((f * 9) % 30) - 15}px)` : 'none',
        fontFamily: FONT,
      }}
    >
      {shown}
    </div>
  );
};

/* ---------- 0.0–6.4  HOOK ---------- */
export const HookPhone: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  const p = pop(f, fps, 0, 13);
  return (
    <AbsoluteFill>
      <GraphicBG tint="#3a0f16" />
      <Phone scale={0.75 + 0.25 * p} y={(1 - p) * 120}>
        <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(circle at 50% 30%, #4a0d18, #0b0d12 70%)'}} />
        <div style={{position: 'absolute', top: 80, width: '100%', textAlign: 'center', fontWeight: 800, fontSize: 26, letterSpacing: 4, color: C.gold}}>
          JACKPOT
        </div>
        <div style={{position: 'absolute', top: 150, width: '100%', display: 'flex', justifyContent: 'center', gap: 10}}>
          <Reel f={f} stopAt={r(1.0)} sym="7" />
          <Reel f={f} stopAt={r(1.4)} sym="7" offset={3} />
          <Reel f={f} stopAt={r(2.2)} sym="🍒" offset={5} />
        </div>
        <div style={{position: 'absolute', top: 320, width: '100%', textAlign: 'center', fontSize: 22, color: C.dim}}>BALANS</div>
        <div style={{position: 'absolute', top: 350, width: '100%', textAlign: 'center', fontSize: 44, fontWeight: 800, fontFamily: MONO}}>
          {fmt(interpolate(f, [0, r(6.4)], [250000, 40000], {extrapolateRight: 'clamp'}))}
        </div>
        <div
          style={{
            position: 'absolute',
            bottom: 70,
            left: 40,
            right: 40,
            height: 84,
            borderRadius: 42,
            background: C.red,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontWeight: 900,
            fontSize: 34,
            letterSpacing: 3,
            transform: `scale(${1 + 0.04 * Math.sin(f / 3)})`,
            boxShadow: `0 0 ${30 + 20 * Math.sin(f / 3)}px ${C.red}`,
          }}
        >
          SPIN
        </div>
      </Phone>
      <div style={{position: 'absolute', left: 120, top: 380, width: 560, opacity: ease(f, r(1.9), r(2.5))}}>
        <Big size={64}>Aldash uchun</Big>
        <Big size={64} color={C.red}>maxsus</Big>
        <Big size={64}>yaratilgan</Big>
      </div>
      <div style={{position: 'absolute', right: 120, top: 420, width: 520, textAlign: 'right', opacity: ease(f, r(3.6), r(4.2))}}>
        <div style={{fontFamily: FONT, fontSize: 30, color: C.dim, lineHeight: 1.3}}>
          dizayn · psixologiya · ma’lumotlar tahlili
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 6.6–16.7  FAMILY ---------- */
export const FamilyWords: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  const words: [string, number][] = [
    ['UKANGIZ', 9.94],
    ['DO‘STINGIZ', 10.84],
    ['QO‘SHNINGIZ', 12.12],
  ];
  const bal = interpolate(f, [r(14.0), r(16.4)], [85000, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill>
      <GraphicBG tint="#1a1d2c" />
      <div style={{position: 'absolute', left: 140, top: 190, opacity: ease(f, 0, 10)}}>
        <Big size={58} color={C.dim}>Siz buni bilmaysiz.</Big>
      </div>
      {words.map(([w, s], i) => {
        const p = pop(f, fps, r(s), 13);
        return (
          <div key={w} style={{position: 'absolute', left: 140, top: 320 + i * 130, opacity: p, transform: `translateX(${(1 - p) * -80}px)`}}>
            <Big size={108}>{w}</Big>
          </div>
        );
      })}
      <Phone x={520} y={10} scale={0.82}>
        <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(#101522, #0b0d12)'}} />
        <div style={{position: 'absolute', top: 110, width: '100%', textAlign: 'center', fontSize: 24, color: C.dim}}>Hisob</div>
        <div
          style={{
            position: 'absolute',
            top: 150,
            width: '100%',
            textAlign: 'center',
            fontSize: 60,
            fontWeight: 900,
            fontFamily: MONO,
            color: bal < 1 ? C.red : C.ink,
          }}
        >
          {fmt(bal)}
        </div>
        <div style={{position: 'absolute', top: 225, width: '100%', textAlign: 'center', fontSize: 24, color: C.dim}}>so‘m</div>
        <div
          style={{
            position: 'absolute',
            bottom: 90,
            left: 40,
            right: 40,
            height: 84,
            borderRadius: 18,
            background: C.green,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontWeight: 900,
            fontSize: 30,
            opacity: ease(f, r(13.8), r(14.4)),
            transform: `scale(${f > r(14.72) && f < r(15.1) ? 0.94 : 1})`,
          }}
        >
          HAMMASINI TIKISH
        </div>
      </Phone>
    </AbsoluteFill>
  );
};

/* ---------- 16.8–28.7  TITLE ---------- */
export const TitleOverlay: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  const items = ['Soatsiz devorlar', 'Labirint yo‘laklar', 'Fishkalar', 'Skinner qutisi', '«Deyarli yutdim»', 'Yolg‘on tabriklar', 'Ruletka matematikasi'];
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', left: 110, top: 170}}>
        <div style={{fontFamily: FONT, fontSize: 30, letterSpacing: 8, color: C.gold, opacity: ease(f, 0, 12)}}>HUJJATLI TERGOV</div>
        <Big size={112} style={{marginTop: 14, opacity: pop(f, fps, 4), transform: `translateY(${(1 - pop(f, fps, 4)) * 40}px)`}}>
          Kazino va
        </Big>
        <Big size={112} style={{opacity: pop(f, fps, 9), transform: `translateY(${(1 - pop(f, fps, 9)) * 40}px)`}}>
          stavka ilovalari
        </Big>
        <Big size={54} color={C.red} style={{marginTop: 18, opacity: pop(f, fps, 18)}}>
          miyani qanday egallaydi
        </Big>
      </div>
      <div style={{position: 'absolute', right: 110, top: 220, width: 470}}>
        {items.map((it, i) => {
          const p = pop(f, fps, r(23.2) + i * 6, 16);
          return (
            <div
              key={it}
              style={{
                fontFamily: FONT,
                fontSize: 31,
                color: C.ink,
                padding: '12px 0',
                borderBottom: '1px solid rgba(255,255,255,0.15)',
                opacity: p,
                transform: `translateX(${(1 - p) * 40}px)`,
                display: 'flex',
                gap: 18,
              }}
            >
              <span style={{color: C.gold, fontFamily: MONO, width: 40}}>{String(i + 1).padStart(2, '0')}</span>
              {it}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 36–45  NO CLOCK / NO WINDOW overlay ---------- */
const Icon: React.FC<{kind: 'clock' | 'window' | 'door'; size?: number}> = ({kind, size = 170}) => (
  <svg width={size} height={size} viewBox="0 0 100 100">
    {kind === 'clock' && (
      <>
        <circle cx="50" cy="50" r="38" fill="none" stroke={C.ink} strokeWidth="6" />
        <path d="M50 28 V50 L64 58" stroke={C.ink} strokeWidth="6" fill="none" strokeLinecap="round" />
      </>
    )}
    {kind === 'window' && (
      <>
        <rect x="18" y="16" width="64" height="68" fill="none" stroke={C.ink} strokeWidth="6" />
        <path d="M50 16 V84 M18 50 H82" stroke={C.ink} strokeWidth="5" />
      </>
    )}
    {kind === 'door' && (
      <>
        <rect x="26" y="10" width="48" height="80" fill="none" stroke={C.ink} strokeWidth="6" />
        <circle cx="64" cy="52" r="4" fill={C.ink} />
      </>
    )}
    <path d="M12 12 L88 88" stroke={C.red} strokeWidth="9" strokeLinecap="round" />
  </svg>
);

export const NoClockOverlay: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  const items: [any, string, number][] = [
    ['clock', 'SOAT YO‘Q', 39.4],
    ['window', 'DERAZA YO‘Q', 40.26],
  ];
  return (
    <AbsoluteFill>
      {items.map(([k, label, s], i) => {
        const p = pop(f, fps, r(s), 11);
        return (
          <div
            key={label}
            style={{
              position: 'absolute',
              left: 150 + i * 360,
              top: 250,
              width: 300,
              padding: 26,
              background: C.panel,
              borderRadius: 18,
              textAlign: 'center',
              opacity: p,
              transform: `scale(${0.7 + 0.3 * p})`,
              border: '1px solid rgba(255,255,255,0.12)',
            }}
          >
            <Icon kind={k} />
            <div style={{fontFamily: FONT, fontWeight: 900, fontSize: 36, color: C.ink, marginTop: 8}}>{label}</div>
          </div>
        );
      })}
      <div style={{position: 'absolute', left: 150, top: 620, opacity: ease(f, r(42.0), r(42.6))}}>
        <Big size={54}>
          Tong? <span style={{color: C.gold}}>Yarim tun?</span>
        </Big>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 50–57.2  TIME WARP ---------- */
export const TimeWarp: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, r} = useRel(at);
  const k = interpolate(f, [r(54.8), r(56.6)], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const minutes = 30 + k * (360 - 30);
  const ang = (minutes / 60) * 360;
  const h = Math.floor(minutes / 60);
  const m = Math.floor(minutes % 60);
  return (
    <AbsoluteFill>
      <GraphicBG tint="#2a1c0b" />
      <svg width="620" height="620" viewBox="0 0 200 200" style={{position: 'absolute', left: 170, top: 210}}>
        <circle cx="100" cy="100" r="92" fill="rgba(0,0,0,0.4)" stroke={C.gold} strokeWidth="3" />
        {Array.from({length: 12}).map((_, i) => (
          <line key={i} x1="100" y1="14" x2="100" y2="24" stroke={C.ink} strokeWidth="3" transform={`rotate(${i * 30} 100 100)`} />
        ))}
        <line x1="100" y1="100" x2="100" y2="26" stroke={C.ink} strokeWidth="3" strokeLinecap="round" transform={`rotate(${ang} 100 100)`} />
        <line x1="100" y1="100" x2="100" y2="52" stroke={C.red} strokeWidth="5" strokeLinecap="round" transform={`rotate(${ang / 12} 100 100)`} />
        <circle cx="100" cy="100" r="5" fill={C.ink} />
      </svg>
      <div style={{position: 'absolute', left: 900, top: 300}}>
        <div style={{fontFamily: FONT, fontSize: 34, color: C.dim, opacity: ease(f, r(52.7), r(53.2))}}>Rejadagi vaqt</div>
        <Big size={88} style={{opacity: ease(f, r(52.7), r(53.2))}}>30 daqiqa</Big>
        <div style={{fontFamily: FONT, fontSize: 34, color: C.dim, marginTop: 50, opacity: ease(f, r(54.8), r(55.2))}}>Haqiqatda</div>
        <div style={{fontFamily: MONO, fontWeight: 800, fontSize: 120, color: C.red, opacity: ease(f, r(54.8), r(55.2))}}>
          {h} soat {String(m).padStart(2, '0')}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 57.3–75  MAZE ---------- */
export const Maze: React.FC<{at: number; dur: number}> = ({at, dur}) => {
  const {f, r} = useRel(at);
  // hand-made maze polyline (path that loops back to the centre "gaming floor")
  const path = 'M 80 520 L 80 80 L 380 80 L 380 260 L 200 260 L 200 400 L 560 400 L 560 140 L 760 140 L 760 600 L 300 600 L 300 480 L 480 480';
  const total = 3300;
  const k = interpolate(f, [r(61.0), r(74.5)], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const walls = [
    'M 20 20 H 840 V 660 H 20 Z',
    'M 140 20 V 200 H 320',
    'M 20 330 H 140 V 460',
    'M 260 140 V 200',
    'M 440 20 V 330 H 260',
    'M 140 540 H 240 V 660',
    'M 620 80 V 330 H 500',
    'M 700 200 V 540 H 360',
    'M 360 540 V 420',
    'M 840 300 H 780',
  ];
  const machines = [
    [140, 130, 65.9],
    [470, 210, 66.98],
    [650, 470, 68.28],
    [380, 520, 69.66],
  ];
  return (
    <AbsoluteFill>
      <GraphicBG tint="#2a0f15" />
      <svg width="860" height="680" viewBox="0 0 860 680" style={{position: 'absolute', left: 120, top: 200}}>
        {walls.map((w, i) => (
          <path key={i} d={w} stroke="rgba(244,241,234,0.35)" strokeWidth="10" fill="none" strokeLinejoin="round" />
        ))}
        <path d={path} stroke={C.gold} strokeWidth="8" fill="none" strokeDasharray={total} strokeDashoffset={total * (1 - k)} strokeLinecap="round" />
        <text x="40" y="612" fill={C.green} fontFamily={FONT} fontSize="28" fontWeight="800">CHIQISH?</text>
        {machines.map(([x, y, s], i) => {
          const a = interpolate(f, [r(s), r(s) + 8], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
          return (
            <g key={i} opacity={a} transform={`translate(${x} ${y}) scale(${0.6 + 0.4 * a})`}>
              <rect x="-26" y="-34" width="52" height="68" rx="8" fill={C.red} />
              <rect x="-18" y="-18" width="36" height="22" rx="3" fill="#fff" />
              <circle cx="0" cy="22" r="5" fill={C.gold} />
              <circle cx="0" cy="0" r={40 + 8 * Math.sin(f / 4)} fill="none" stroke={C.gold} strokeOpacity={0.35} />
            </g>
          );
        })}
      </svg>
      <div style={{position: 'absolute', left: 1080, top: 260, width: 720}}>
        <div style={{fontFamily: FONT, color: C.red, fontWeight: 800, fontSize: 28, letterSpacing: 4, opacity: ease(f, 0, 10)}}>2-SIR</div>
        <Big size={84} style={{opacity: ease(f, 2, 14)}}>Labirint yo‘laklar</Big>
        <div style={{fontFamily: FONT, fontSize: 34, color: C.dim, marginTop: 30, lineHeight: 1.4, opacity: ease(f, r(70.3), r(71))}}>
          Siz chiqishga ketyapman deb o‘ylaysiz…
        </div>
        <div style={{fontFamily: FONT, fontSize: 40, color: C.ink, fontWeight: 800, marginTop: 10, opacity: ease(f, r(72.6), r(73.2))}}>
          …aslida yana o‘yin ichiga.
        </div>
      </div>
      <div style={{position: 'absolute', left: 130, bottom: 40, fontFamily: FONT, fontSize: 18, color: C.dim, opacity: ease(f, 0, 10) * ease(f, dur - 10, dur, 1, 0)}}>
        Sxematik illyustratsiya
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 82.5–95.3  CASH vs CHIP ---------- */
export const CashVsChip: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  const shake = f > r(89.5) && f < r(92.3) ? Math.sin(f * 2.2) * 4 : 0;
  const throwK = ease(f, r(93.2), r(94.4));
  return (
    <AbsoluteFill>
      <GraphicBG tint="#132a1f" />
      <div style={{position: 'absolute', left: 230, top: 250, textAlign: 'center', transform: `translateX(${shake}px)`}}>
        <div
          style={{
            width: 560,
            height: 250,
            borderRadius: 10,
            background: 'linear-gradient(135deg,#cfd8c6,#9fb093)',
            border: '6px solid #6e7f63',
            position: 'relative',
            boxShadow: '0 20px 60px rgba(0,0,0,0.6)',
            opacity: pop(f, fps, 0),
          }}
        >
          <div style={{position: 'absolute', left: 24, top: 16, fontFamily: FONT, fontWeight: 900, fontSize: 58, color: '#2f3d29'}}>100</div>
          <div style={{position: 'absolute', right: 24, bottom: 16, fontFamily: FONT, fontWeight: 900, fontSize: 58, color: '#2f3d29'}}>100</div>
          <div style={{position: 'absolute', left: 200, top: 40, width: 160, height: 170, borderRadius: '50%', border: '4px solid #6e7f63', background: 'rgba(110,127,99,0.25)'}} />
          <div style={{position: 'absolute', width: '100%', top: 104, fontFamily: FONT, fontWeight: 800, fontSize: 26, color: '#2f3d29', letterSpacing: 6}}>
            QOG‘OZ PUL
          </div>
        </div>
        <div style={{marginTop: 30, fontFamily: FONT, fontSize: 36, color: C.ink, fontWeight: 700}}>Berish qiyin</div>
        <div style={{fontFamily: FONT, fontSize: 26, color: C.dim, opacity: ease(f, r(89.5), r(90))}}>qo‘l titraydi</div>
      </div>
      <div
        style={{
          position: 'absolute',
          left: 1170,
          top: 200,
          textAlign: 'center',
          opacity: pop(f, fps, r(85.9)),
          transform: `translate(${throwK * 140}px, ${-Math.sin(throwK * Math.PI) * 120}px) rotate(${throwK * 540}deg)`,
        }}
      >
        <svg width="340" height="340" viewBox="0 0 100 100">
          <circle cx="50" cy="50" r="47" fill={C.red} />
          {Array.from({length: 8}).map((_, i) => (
            <rect key={i} x="45" y="3" width="10" height="14" fill="#fff" transform={`rotate(${i * 45} 50 50)`} />
          ))}
          <circle cx="50" cy="50" r="31" fill="#b0222b" stroke="#fff" strokeWidth="1.5" strokeDasharray="3 3" />
          <text x="50" y="58" textAnchor="middle" fontFamily={FONT} fontWeight="900" fontSize="22" fill="#fff">100</text>
        </svg>
      </div>
      <div style={{position: 'absolute', left: 1200, top: 580, width: 300, textAlign: 'center', opacity: pop(f, fps, r(86.5))}}>
        <div style={{fontFamily: FONT, fontSize: 36, color: C.ink, fontWeight: 700}}>Berish oson</div>
        <div style={{fontFamily: FONT, fontSize: 26, color: C.dim, opacity: ease(f, r(93.2), r(93.8))}}>o‘yinchoqdek</div>
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 90, textAlign: 'center'}}>
        <Big size={58}>
          Bir xil qiymat — <span style={{color: C.red}}>har xil og‘riq</span>
        </Big>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 99.5–113.4  ALWAYS WITH YOU ---------- */
export const AlwaysWithYou: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  const steps: [string, number][] = [
    ['Borish', 100.6],
    ['Kiyinish', 101.64],
    ['Yo‘lga chiqish', 102.6],
  ];
  const places: [string, number, string][] = [
    ['Hojatxona', 107.5, '07:42'],
    ['Ish', 108.58, '14:15'],
    ['Yotoq', 110.14, '02:37'],
  ];
  const phoneIn = pop(f, fps, r(103.72), 14);
  return (
    <AbsoluteFill>
      <GraphicBG tint="#1d1430" />
      <div style={{position: 'absolute', left: 120, top: 150, width: 640}}>
        <div style={{fontFamily: FONT, fontSize: 30, color: C.gold, letterSpacing: 5, fontWeight: 800}}>KAZINO</div>
        {steps.map(([s, t], i) => {
          const p = pop(f, fps, r(t), 15);
          return (
            <div key={s} style={{display: 'flex', alignItems: 'center', gap: 20, marginTop: 26, opacity: p, transform: `translateX(${(1 - p) * -30}px)`}}>
              <div style={{width: 54, height: 54, borderRadius: 27, border: `3px solid ${C.gold}`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: MONO, color: C.gold, fontSize: 26}}>
                {i + 1}
              </div>
              <div style={{fontFamily: FONT, fontSize: 48, fontWeight: 800, color: C.ink}}>{s}</div>
            </div>
          );
        })}
        <div style={{fontFamily: FONT, fontSize: 28, color: C.dim, marginTop: 30, opacity: ease(f, r(102.8), r(103.4))}}>— to‘siqlar bor</div>
      </div>
      <Phone x={240} y={20} scale={0.7 + 0.12 * phoneIn}>
        <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(circle at 50% 40%, #3a0d18, #0b0d12 70%)', opacity: phoneIn}} />
        <div style={{position: 'absolute', top: 260, width: '100%', textAlign: 'center', fontWeight: 900, fontSize: 52, color: C.red, opacity: phoneIn}}>24/7</div>
        <div style={{position: 'absolute', top: 330, width: '100%', textAlign: 'center', fontSize: 26, color: C.dim, opacity: phoneIn}}>cho‘ntagingizda</div>
        {f > r(110.82) && (
          <div style={{position: 'absolute', top: 430, left: 0, right: 0, textAlign: 'center', fontSize: 28, fontWeight: 800}}>
            <div style={{opacity: ease(f, r(110.82), r(111.3))}}>⏱ soat sezilmaydi</div>
            <div style={{opacity: ease(f, r(112.4), r(112.8)), marginTop: 12}}>🚪 eshik yo‘q</div>
          </div>
        )}
      </Phone>
      <div style={{position: 'absolute', right: 100, top: 200, width: 420}}>
        {places.map(([p, t, clock]) => {
          const a = pop(f, fps, r(t), 15);
          return (
            <div key={p} style={{marginBottom: 30, padding: '18px 24px', background: C.panel, borderRadius: 14, opacity: a, transform: `translateX(${(1 - a) * 40}px)`, display: 'flex', justifyContent: 'space-between', alignItems: 'center', border: '1px solid rgba(255,255,255,0.1)'}}>
              <span style={{fontFamily: FONT, fontSize: 40, fontWeight: 800, color: C.ink}}>{p}</span>
              <span style={{fontFamily: MONO, fontSize: 34, color: C.gold}}>{clock}</span>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 113.4–123.6  CARD → NUMBER ---------- */
export const CardToNumber: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  const morph = ease(f, r(118.2), r(120.2));
  const bal = interpolate(f, [r(120.8), r(123.6)], [1250000, 310000], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill>
      <GraphicBG tint="#0f2333" />
      <div style={{position: 'absolute', left: 0, right: 0, top: 110, textAlign: 'center', opacity: ease(f, 0, 10)}}>
        <Big size={56}>
          Pul — <span style={{color: C.gold}}>fishka ham emas</span>
        </Big>
      </div>
      <div
        style={{
          position: 'absolute',
          left: 260,
          top: 330,
          width: 620,
          height: 380,
          borderRadius: 30,
          background: 'linear-gradient(135deg,#2f6bd8,#173a7c)',
          boxShadow: '0 30px 90px rgba(0,0,0,0.6)',
          opacity: 1 - morph,
          transform: `scale(${1 - morph * 0.4}) translateX(${morph * 300}px)`,
          fontFamily: MONO,
          color: '#fff',
        }}
      >
        <div style={{position: 'absolute', left: 40, top: 50, width: 90, height: 66, borderRadius: 10, background: 'linear-gradient(#e8cf7a,#b48f30)'}} />
        <div style={{position: 'absolute', left: 40, top: 200, fontSize: 40, letterSpacing: 6}}>8600 •••• •••• 4271</div>
        <div style={{position: 'absolute', left: 40, top: 280, fontSize: 24, opacity: 0.8}}>BANK KARTASI</div>
      </div>
      <div style={{position: 'absolute', left: 980, top: 380, opacity: ease(f, r(119.5), r(120.4))}}>
        <div style={{fontFamily: FONT, fontSize: 30, color: C.dim}}>ekrandagi raqam</div>
        <div style={{fontFamily: MONO, fontSize: 120, fontWeight: 800, color: C.ink}}>{fmt(bal)}</div>
      </div>
      <div
        style={{
          position: 'absolute',
          left: 980,
          top: 620,
          padding: '18px 54px',
          borderRadius: 40,
          background: C.red,
          fontFamily: FONT,
          fontWeight: 900,
          fontSize: 36,
          color: '#fff',
          opacity: pop(f, fps, r(117.6)),
          transform: `scale(${f % 20 < 4 && f > r(120.8) ? 0.93 : 1})`,
        }}
      >
        TIKISH
      </div>
    </AbsoluteFill>
  );
};

/* ---------- generic big statement ---------- */
export const Statement: React.FC<{at: number; dur: number; kicker?: string; lines: [string, string?][]; sub?: string; subAt?: number; tint?: string; cite?: string; bg?: boolean}> = ({
  at,
  kicker,
  lines,
  sub,
  subAt,
  tint = '#1a1d2c',
  cite,
  bg = true,
}) => {
  const {f, fps, r} = useRel(at);
  return (
    <AbsoluteFill>
      {bg && <GraphicBG tint={tint} />}
      <div style={{position: 'absolute', left: 140, right: 140, top: 0, bottom: 120, display: 'flex', flexDirection: 'column', justifyContent: 'center'}}>
        {kicker && (
          <div style={{fontFamily: FONT, color: C.red, fontWeight: 800, fontSize: 30, letterSpacing: 6, opacity: ease(f, 0, 10), marginBottom: 16}}>{kicker}</div>
        )}
        {lines.map(([l, col], i) => {
          const p = pop(f, fps, 4 + i * 7, 15);
          return (
            <Big key={i} size={lines.length > 2 ? 84 : 100} color={col ?? C.ink} style={{opacity: p, transform: `translateY(${(1 - p) * 36}px)`}}>
              {l}
            </Big>
          );
        })}
        {sub && <div style={{fontFamily: FONT, fontSize: 36, color: C.dim, marginTop: 26, opacity: pop(f, fps, subAt !== undefined ? r(subAt) : 18, 18)}}>{sub}</div>}
      </div>
      {cite && <Citation text={cite} />}
    </AbsoluteFill>
  );
};

/* ---------- 148–155  VARIABLE SCHEDULE ---------- */
export const VariableSchedule: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  // 60 pecks over the scene; rewards at peck 5 and 50 (as narrated: "goh 5-, goh 50-marta")
  const pecks = Math.floor(interpolate(f, [r(149.2), r(154.6)], [0, 60], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
  const rewards = [5, 50];
  return (
    <AbsoluteFill>
      <GraphicBG tint="#1b2a17" />
      <div style={{position: 'absolute', left: 120, top: 120}}>
        <div style={{fontFamily: FONT, color: C.gold, fontWeight: 800, fontSize: 28, letterSpacing: 5}}>O‘ZGARUVCHAN RAG‘BATLANTIRISH</div>
        <div style={{fontFamily: FONT, color: C.dim, fontSize: 26, marginTop: 6}}>variable-ratio schedule · B. F. Skinner</div>
      </div>
      <div style={{position: 'absolute', left: 120, top: 260, width: 1680, display: 'flex', flexWrap: 'wrap', gap: 14}}>
        {Array.from({length: 60}).map((_, i) => {
          const n = i + 1;
          const on = n <= pecks;
          const rew = rewards.includes(n);
          return (
            <div
              key={i}
              style={{
                width: 100,
                height: 100,
                borderRadius: 14,
                background: on ? (rew ? C.gold : 'rgba(244,241,234,0.14)') : 'rgba(244,241,234,0.04)',
                border: `2px solid ${rew && on ? C.gold : 'rgba(244,241,234,0.15)'}`,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontFamily: MONO,
                fontSize: rew && on ? 22 : 26,
                fontWeight: 800,
                color: rew && on ? '#111' : C.dim,
                transform: rew && on ? `scale(${1 + 0.15 * Math.max(0, 1 - (pecks - n) / 3)})` : 'none',
                boxShadow: rew && on ? `0 0 30px ${C.gold}` : 'none',
              }}
            >
              {rew && on ? 'DON' : n}
            </div>
          );
        })}
      </div>
      <div style={{position: 'absolute', left: 120, bottom: 60, display: 'flex', gap: 60, opacity: ease(f, r(152.1), r(152.6))}}>
        <Big size={52} color={C.gold}>goh 5-</Big>
        <Big size={52} color={C.gold} style={{opacity: ease(f, r(153), r(153.5))}}>goh 50-marta</Big>
      </div>
      <div style={{position: 'absolute', right: 120, top: 120, fontFamily: MONO, fontSize: 64, fontWeight: 800, color: C.ink, opacity: pop(f, fps, 4)}}>
        {pecks}
        <span style={{fontSize: 26, color: C.dim}}> cho‘qish</span>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 166.9–168.6  YOU ARE THE PIGEON (phone side) ---------- */
export const TapPhone: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f} = useRel(at);
  const tap = f % 9 < 3;
  return (
    <AbsoluteFill>
      <GraphicBG tint="#3a0f16" />
      <Phone scale={0.9}>
        <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(circle at 50% 40%, #3a0d18, #0b0d12 70%)'}} />
        <div style={{position: 'absolute', top: 150, width: '100%', display: 'flex', justifyContent: 'center', gap: 10}}>
          <Reel f={f} stopAt={9999} sym="7" />
          <Reel f={f} stopAt={9999} sym="7" offset={2} />
          <Reel f={f} stopAt={9999} sym="7" offset={4} />
        </div>
        <div
          style={{
            position: 'absolute',
            bottom: 120,
            left: '50%',
            marginLeft: -110,
            width: 220,
            height: 220,
            borderRadius: 110,
            background: C.red,
            transform: `scale(${tap ? 0.9 : 1})`,
            boxShadow: `0 0 ${tap ? 60 : 20}px ${C.red}`,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontWeight: 900,
            fontSize: 40,
          }}
        >
          SPIN
        </div>
      </Phone>
    </AbsoluteFill>
  );
};

/* ---------- 169.2–183  DOPAMINE ---------- */
export const Dopamine: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  const molK = ease(f, r(169.6), r(171.4));
  const chartIn = ease(f, r(175.4), r(176.2));
  // bars: anticipation vs reward
  const bAnt = ease(f, r(178.2), r(179.4));
  const bWin = ease(f, r(176.6), r(177.8));
  return (
    <AbsoluteFill>
      <GraphicBG tint="#2b1236" />
      {/* dopamine skeletal formula: 4-(2-aminoethyl)benzene-1,2-diol */}
      <svg width="640" height="520" viewBox="0 0 320 260" style={{position: 'absolute', left: 120, top: 220, opacity: 1 - chartIn * 0.75, transform: `scale(${1 - chartIn * 0.35}) translate(${-chartIn * 140}px, ${-chartIn * 160}px)`}}>
        {(() => {
          const cx = 120;
          const cy = 140;
          const R = 50;
          const pts = Array.from({length: 6}).map((_, i) => {
            const a = (Math.PI / 3) * i - Math.PI / 2;
            return [cx + R * Math.cos(a), cy + R * Math.sin(a)];
          });
          const d = pts.map((p, i) => `${i ? 'L' : 'M'}${p[0]} ${p[1]}`).join(' ') + 'Z';
          const len = 6 * R;
          return (
            <g stroke={C.ink} strokeWidth="4" fill="none" strokeLinecap="round">
              <path d={d} strokeDasharray={len} strokeDashoffset={len * (1 - molK)} />
              {[0, 2, 4].map((i) => {
                const a = pts[i];
                const b = pts[(i + 1) % 6];
                const mx = (a[0] + b[0]) / 2;
                const my = (a[1] + b[1]) / 2;
                const k = 0.78;
                return (
                  <line key={i} x1={cx + (a[0] - cx) * k + (mx - cx) * 0} y1={cy + (a[1] - cy) * k} x2={cx + (b[0] - cx) * k} y2={cy + (b[1] - cy) * k} opacity={molK} />
                );
              })}
              {/* OH groups on positions 4 and 5 (left side) */}
              <line x1={pts[4][0]} y1={pts[4][1]} x2={pts[4][0] - 36} y2={pts[4][1] - 20} opacity={molK} />
              <line x1={pts[5][0]} y1={pts[5][1]} x2={pts[5][0] - 20} y2={pts[5][1] - 40} opacity={molK} />
              {/* ethylamine chain from position 2 (right-bottom) */}
              <path d={`M${pts[2][0]} ${pts[2][1]} l 38 22 l 38 -22 l 38 22`} opacity={molK} />
              <text x={pts[4][0] - 80} y={pts[4][1] - 22} fill={C.ink} stroke="none" fontFamily={FONT} fontSize="22" fontWeight="700" opacity={molK}>HO</text>
              <text x={pts[5][0] - 44} y={pts[5][1] - 48} fill={C.ink} stroke="none" fontFamily={FONT} fontSize="22" fontWeight="700" opacity={molK}>HO</text>
              <text x={pts[2][0] + 118} y={pts[2][1] + 30} fill={C.ink} stroke="none" fontFamily={FONT} fontSize="22" fontWeight="700" opacity={molK}>NH₂</text>
            </g>
          );
        })()}
      </svg>
      <div style={{position: 'absolute', left: 140, top: 130, opacity: ease(f, r(170.5), r(171.2))}}>
        <Big size={96} color={C.gold}>Dofamin</Big>
        <div style={{fontFamily: FONT, fontSize: 32, color: C.dim, marginTop: 6, opacity: ease(f, r(172.4), r(173))}}>zavq va kutish hissi bilan bog‘liq neyromediator</div>
      </div>
      <div style={{position: 'absolute', left: 900, top: 330, width: 860, height: 500, opacity: chartIn}}>
        <div style={{position: 'absolute', bottom: 80, left: 0, right: 0, height: 2, background: 'rgba(255,255,255,0.4)'}} />
        {[
          ['Yutuq\npaytida', bWin * 200, C.blue, 120],
          ['Yutuqni\nkutish', bAnt * 360, C.red, 480],
        ].map(([label, h, col, x]) => (
          <div key={String(label)}>
            <div style={{position: 'absolute', left: Number(x), bottom: 80, width: 200, height: Number(h), background: String(col), borderRadius: '10px 10px 0 0', boxShadow: `0 0 40px ${col}`}} />
            <div style={{position: 'absolute', left: Number(x) - 20, width: 240, bottom: 0, textAlign: 'center', fontFamily: FONT, fontSize: 28, color: C.ink, whiteSpace: 'pre', lineHeight: 1.1}}>
              {label}
            </div>
          </div>
        ))}
        <div style={{position: 'absolute', left: 0, top: -20, fontFamily: FONT, fontSize: 24, color: C.dim}}>dofamin faolligi (sxematik)</div>
      </div>
      <div style={{position: 'absolute', left: 900, top: 230, opacity: ease(f, r(179.8), r(180.4))}}>
        <Big size={46}>
          Bog‘lab oladi: <span style={{color: C.red}}>kutish</span>
        </Big>
      </div>
      <Citation text="Tadqiqot: Fiorillo, Tobler & Schultz, “Science”, 2003 — noaniq mukofotni kutishda dofamin faolligi" delay={r(175.4)} />
    </AbsoluteFill>
  );
};

/* ---------- 183–197.3  NEAR-MISS REELS ---------- */
export const NearMiss: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  const start = r(186.2);
  const third = interpolate(f, [r(189.4), r(191.2)], [-260, 150], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const cell = (s: string, hl = false) => (
    <div style={{width: 230, height: 230, borderRadius: 24, background: 'linear-gradient(#fff,#d9d6cf)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONT, fontWeight: 900, fontSize: 160, color: s === '7' ? C.red : '#222', boxShadow: hl ? `0 0 40px ${C.gold}` : 'none'}}>
      {s}
    </div>
  );
  return (
    <AbsoluteFill>
      <GraphicBG tint="#3a2a0b" />
      <div style={{position: 'absolute', left: 0, right: 0, top: 90, textAlign: 'center'}}>
        <Big size={64}>
          «Deyarli <span style={{color: C.gold}}>yutdim</span>»
        </Big>
      </div>
      <div style={{position: 'absolute', left: '50%', top: 330, marginLeft: -400, width: 800, display: 'flex', gap: 40, padding: 30, background: '#1a1a1f', borderRadius: 30, border: `6px solid ${C.gold}`}}>
        <div style={{opacity: f > start ? 1 : 0.3}}>{f > r(188.62) ? cell('7', true) : <Reel f={f} stopAt={0} sym="7" />}</div>
        <div style={{opacity: f > start ? 1 : 0.3}}>{f > r(189.1) ? cell('7', true) : cell('🔔')}</div>
        <div style={{width: 230, height: 230, overflow: 'hidden', position: 'relative', borderRadius: 24, background: 'linear-gradient(#fff,#d9d6cf)'}}>
          <div style={{position: 'absolute', top: third, left: 0, width: 230, display: 'flex', flexDirection: 'column'}}>
            <div style={{height: 230, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONT, fontWeight: 900, fontSize: 120}}>🍋</div>
            <div style={{height: 230, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONT, fontWeight: 900, fontSize: 160, color: C.red}}>7</div>
          </div>
        </div>
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 700, textAlign: 'center', opacity: ease(f, r(192.4), r(192.9))}}>
        <Big size={72} color={C.gold}>«Eh, ozgina qolgan edi»</Big>
      </div>
      <div style={{position: 'absolute', right: 140, top: 380, opacity: pop(f, fps, r(191.3))}}>
        <svg width="150" height="120" viewBox="0 0 150 120">
          <path d="M10 60 H120 M95 30 L125 60 L95 90" stroke={C.ink} strokeWidth="8" fill="none" strokeLinecap="round" />
        </svg>
        <div style={{fontFamily: FONT, color: C.dim, fontSize: 24, textAlign: 'center'}}>bir qadam</div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 197.7–203  BRAIN (near-miss study) ---------- */
export const BrainStudy: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  const g = 0.5 + 0.5 * Math.sin(f / 5);
  const panel = (title: string, x: number, delay: number) => (
    <div style={{position: 'absolute', left: x, top: 250, width: 640, textAlign: 'center', opacity: pop(f, fps, delay)}}>
      <svg width="520" height="400" viewBox="0 0 260 200">
        <path d="M40 120 C 20 60, 80 20, 140 30 C 200 25, 250 70, 230 120 C 240 160, 190 180, 150 170 C 120 190, 80 180, 70 160 C 40 165, 30 140, 40 120 Z" fill="rgba(244,241,234,0.08)" stroke={C.ink} strokeWidth="3" />
        <path d="M80 60 C 100 80, 90 100, 120 105 M150 45 C 140 70, 170 80, 160 110 M190 70 C 180 95, 205 110, 195 135" stroke="rgba(244,241,234,0.35)" strokeWidth="2.5" fill="none" />
        <ellipse cx="128" cy="118" rx="22" ry="15" fill={C.red} opacity={0.4 + 0.5 * g} style={{filter: 'blur(2px)'}} />
        <ellipse cx="160" cy="98" rx="16" ry="11" fill={C.gold} opacity={0.35 + 0.5 * g} style={{filter: 'blur(2px)'}} />
      </svg>
      <div style={{fontFamily: FONT, fontWeight: 900, fontSize: 48, color: C.ink, textTransform: 'uppercase'}}>{title}</div>
    </div>
  );
  return (
    <AbsoluteFill>
      <GraphicBG tint="#2a1020" />
      {panel('Haqiqiy yutuq', 220, 0)}
      {panel('Deyarli yutish', 1060, r(199.4))}
      <div style={{position: 'absolute', left: 0, right: 0, top: 100, textAlign: 'center', opacity: ease(f, 0, 10)}}>
        <div style={{fontFamily: FONT, fontSize: 32, color: C.gold, letterSpacing: 5, fontWeight: 800}}>fMRT TADQIQOTI</div>
        <div style={{fontFamily: FONT, fontSize: 30, color: C.dim, marginTop: 8}}>mukofot tizimi: striatum va insula (sxematik)</div>
      </div>
      <div style={{position: 'absolute', left: 900, top: 420, fontFamily: FONT, fontWeight: 900, fontSize: 90, color: C.gold, opacity: pop(f, fps, r(200.4))}}>≈</div>
      <Citation text="Tadqiqot: Clark va boshq., “Neuron”, 2009 (61-jild, 481–490) — near-miss natijalari yutuq bilan bir xil mukofot zonalarini faollashtiradi" delay={6} />
    </AbsoluteFill>
  );
};

/* ---------- 203.3–212  APP SHOWS NEAR-MISSES ---------- */
export const NearMissPopups: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  const pops = [
    [0, -230, 204.0],
    [60, -40, 205.6],
    [-40, 140, 206.8],
    [30, 300, 207.8],
    [-20, -320, 209.0],
  ];
  return (
    <AbsoluteFill>
      <GraphicBG tint="#3a0f16" />
      <Phone scale={0.95}>
        <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(circle at 50% 40%, #3a0d18, #0b0d12 70%)'}} />
        {pops.map(([x, y, s], i) => {
          const p = pop(f, fps, r(s), 10);
          return (
            <div
              key={i}
              style={{
                position: 'absolute',
                left: 40 + x,
                top: 390 + y,
                padding: '14px 22px',
                borderRadius: 14,
                background: i % 2 ? C.gold : C.red,
                color: i % 2 ? '#111' : '#fff',
                fontWeight: 900,
                fontSize: 30,
                opacity: p,
                transform: `scale(${0.4 + 0.6 * p}) rotate(${(i % 2 ? 4 : -5)}deg)`,
                boxShadow: '0 10px 30px rgba(0,0,0,0.5)',
                whiteSpace: 'nowrap',
              }}
            >
              {['DEYARLI!', 'YANA BIRAZ!', 'JUDA YAQIN!', '1 TA QOLDI!', 'DEYARLI!'][i]}
            </div>
          );
        })}
      </Phone>
      <div style={{position: 'absolute', left: 120, top: 360, width: 520}}>
        <Big size={64} style={{opacity: ease(f, 0, 10)}}>Ataylab</Big>
        <div style={{fontFamily: FONT, fontSize: 34, color: C.dim, marginTop: 14, opacity: ease(f, r(205.3), r(205.8))}}>«yaqinlashib qoldingiz»</div>
      </div>
      <div style={{position: 'absolute', right: 120, top: 400, width: 540, textAlign: 'right', opacity: ease(f, r(208.3), r(208.9))}}>
        <Big size={54}>
          Tashlab <span style={{color: C.red}}>ketmaydi</span>
        </Big>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 212–232.6  LOSSES DISGUISED AS WINS ---------- */
export const LDW: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  const celebrate = f > r(217.2) && f < r(222.6);
  const reveal = ease(f, r(224.6), r(225.3));
  const conf = Array.from({length: 70});
  return (
    <AbsoluteFill>
      <GraphicBG tint={celebrate ? '#3a2a0b' : '#141a26'} />
      <div style={{position: 'absolute', left: 120, top: 120, opacity: ease(f, r(214.8), r(215.3))}}>
        <div style={{fontFamily: FONT, fontSize: 30, color: C.dim}}>Tikildi</div>
        <div style={{fontFamily: MONO, fontSize: 100, fontWeight: 800, color: C.ink}}>10 000</div>
      </div>
      {celebrate && (
        <>
          {conf.map((_, i) => {
            const x = random(`x${i}`) * 1920;
            const sp = 4 + random(`s${i}`) * 8;
            const y = ((f - r(217.2)) * sp + random(`y${i}`) * 600) % 1200 - 100;
            return <div key={i} style={{position: 'absolute', left: x, top: y, width: 14, height: 22, background: [C.gold, C.red, C.blue, C.green][i % 4], transform: `rotate(${f * 8 + i * 30}deg)`}} />;
          })}
        </>
      )}
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          top: 330,
          textAlign: 'center',
          opacity: pop(f, fps, r(217.2), 9) * (1 - reveal * 0.7),
          transform: `scale(${0.6 + 0.4 * pop(f, fps, r(217.2), 9)})`,
        }}
      >
        <Big size={120} color={C.gold} style={{textShadow: `0 0 ${30 + 20 * Math.sin(f / 2)}px ${C.gold}`}}>
          Tabriklaymiz!
        </Big>
        <Big size={70}>Siz yutdingiz!</Big>
      </div>
      <div style={{position: 'absolute', right: 120, top: 120, textAlign: 'right', opacity: ease(f, r(222.6), r(223.2))}}>
        <div style={{fontFamily: FONT, fontSize: 30, color: C.dim}}>Yutuq</div>
        <div style={{fontFamily: MONO, fontSize: 100, fontWeight: 800, color: C.green}}>5 000</div>
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 640, textAlign: 'center', opacity: reveal}}>
        <div style={{fontFamily: FONT, fontSize: 34, color: C.dim}}>Haqiqiy natija</div>
        <div style={{fontFamily: MONO, fontSize: 150, fontWeight: 800, color: C.red}}>−5 000</div>
      </div>
      <div style={{position: 'absolute', left: 120, top: 860, opacity: ease(f, r(229.5), r(230.1))}}>
        <div style={{display: 'inline-block', padding: '12px 22px', background: C.red, fontFamily: FONT, fontWeight: 900, fontSize: 40, color: '#fff', textTransform: 'uppercase'}}>
          Yutuq niqobidagi yutqazish
        </div>
        <div style={{fontFamily: FONT, fontSize: 26, color: C.dim, marginTop: 8}}>Losses Disguised as Wins (LDW)</div>
      </div>
      {f > r(229.5) && <Citation text="Tadqiqot: Dixon va boshq., “Addiction”, 2010 (105-jild, 1819–1824)" delay={0} />}
    </AbsoluteFill>
  );
};

/* ---------- 240.2–253.1  BONUS ---------- */
export const Bonus: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  const hook = ease(f, r(247.1), r(248.4));
  const mult = Math.floor(interpolate(f, [r(250.6), r(252.8)], [1, 30], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
  return (
    <AbsoluteFill>
      <GraphicBG tint="#13301f" />
      <Phone x={-380} y={20} scale={0.88}>
        <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(160deg,#145a35,#0b0d12 70%)'}} />
        <div style={{position: 'absolute', top: 110, width: '100%', textAlign: 'center', fontWeight: 800, fontSize: 28, color: C.gold, letterSpacing: 3}}>XUSH KELIBSIZ</div>
        <div style={{position: 'absolute', top: 190, width: '100%', textAlign: 'center', fontWeight: 900, fontSize: 120, color: '#fff', transform: `scale(${1 + 0.05 * Math.sin(f / 4)})`}}>+100%</div>
        <div style={{position: 'absolute', top: 340, width: '100%', textAlign: 'center', fontWeight: 900, fontSize: 52}}>BONUS</div>
        <div style={{position: 'absolute', bottom: 90, left: 40, right: 40, height: 84, borderRadius: 18, background: C.gold, color: '#111', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 900, fontSize: 28}}>
          RO‘YXATDAN O‘TISH
        </div>
      </Phone>
      {/* fishing hook */}
      <svg width="420" height="560" viewBox="0 0 140 190" style={{position: 'absolute', left: 1000, top: 140, opacity: hook}}>
        <path d="M70 0 V120 C70 160 20 160 20 125 L 34 135" stroke={C.ink} strokeWidth="7" fill="none" strokeLinecap="round" />
        <path d="M20 125 L 10 140" stroke={C.ink} strokeWidth="7" strokeLinecap="round" />
        <rect x="45" y="112" width="50" height="34" rx="8" fill={C.gold} />
        <text x="70" y="135" textAnchor="middle" fontFamily={FONT} fontWeight="900" fontSize="16" fill="#111">BONUS</text>
      </svg>
      <div style={{position: 'absolute', left: 1000, top: 700, opacity: hook}}>
        <Big size={58}>
          Sovg‘a emas — <span style={{color: C.red}}>xo‘rak</span>
        </Big>
      </div>
      <div style={{position: 'absolute', left: 1000, top: 820, opacity: ease(f, r(249.6), r(250.2))}}>
        <div style={{fontFamily: FONT, fontSize: 30, color: C.dim}}>Yechib olish sharti: bonusni qayta tikish</div>
        <div style={{fontFamily: MONO, fontSize: 64, fontWeight: 800, color: C.gold}}>×{mult}</div>
      </div>
      <div style={{position: 'absolute', left: 1000, top: 150, width: 760, opacity: ease(f, r(245.2), r(245.8)) * (1 - hook)}}>
        <Big size={64}>«Sizga sovg‘a!»</Big>
      </div>
      {f > r(249.6) && <Citation text="Illyustrativ misol: real shartlar har bir kompaniyada turlicha" delay={0} />}
      <div style={{position: 'absolute', opacity: pop(f, fps, 0) * 0}} />
    </AbsoluteFill>
  );
};

/* ---------- 253.3–265.5  EARLY WINS ---------- */
export const EarlyWins: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, r} = useRel(at);
  // illustrative balance path: early rise, then decline
  const pts = Array.from({length: 61}).map((_, i) => {
    const x = i / 60;
    const y = 0.5 + 0.28 * Math.sin(Math.min(x, 0.25) * Math.PI * 2) - Math.max(0, x - 0.25) * 0.85 + 0.03 * Math.sin(i * 1.7);
    return [80 + x * 1400, 560 - y * 480];
  });
  const k = interpolate(f, [r(253.4), r(265.2)], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const n = Math.max(2, Math.floor(k * pts.length));
  const d = pts.slice(0, n).map((p, i) => `${i ? 'L' : 'M'}${p[0]} ${p[1]}`).join(' ');
  return (
    <AbsoluteFill>
      <GraphicBG tint="#1a1d2c" />
      <svg width="1600" height="640" style={{position: 'absolute', left: 160, top: 260}}>
        <line x1="80" y1="320" x2="1480" y2="320" stroke="rgba(255,255,255,0.25)" strokeDasharray="8 8" />
        <text x="1490" y="326" fill={C.dim} fontFamily={FONT} fontSize="22">boshlang‘ich pul</text>
        <path d={d} stroke={pts[n - 1][1] > 320 ? C.red : C.green} strokeWidth="7" fill="none" strokeLinejoin="round" />
        <circle cx={pts[n - 1][0]} cy={pts[n - 1][1]} r="12" fill={C.ink} />
        <text x="140" y="620" fill={C.dim} fontFamily={FONT} fontSize="24">birinchi kunlar</text>
        <text x="1260" y="620" fill={C.dim} fontFamily={FONT} fontSize="24">keyinroq</text>
      </svg>
      <div style={{position: 'absolute', left: 260, top: 130, opacity: ease(f, r(258.8), r(259.4))}}>
        <Big size={66} color={C.gold}>«Men bu ishni tushunaman»</Big>
      </div>
      <div style={{position: 'absolute', right: 140, top: 820, opacity: ease(f, r(263.0), r(263.6))}}>
        <Big size={58} color={C.red}>Eng katta tuzoq</Big>
      </div>
      <Citation text="Sxematik grafik" delay={6} />
    </AbsoluteFill>
  );
};

/* ================= ROULETTE ================= */
const EU = [0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26];
const US = ['0', '28', '9', '26', '30', '11', '7', '20', '32', '17', '5', '22', '34', '15', '3', '24', '36', '13', '1', '00', '27', '10', '25', '29', '12', '8', '19', '31', '18', '6', '21', '33', '16', '4', '23', '35', '14', '2'];
const REDS = new Set([1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36]);

export const Wheel: React.FC<{kind: 'eu' | 'us'; size: number; rot: number; highlightZero?: number; revealCount?: number}> = ({kind, size, rot, highlightZero = 0, revealCount = 99}) => {
  const labels = kind === 'eu' ? EU.map(String) : US;
  const n = labels.length;
  const R = 100;
  return (
    <svg width={size} height={size} viewBox="-110 -110 220 220">
      <circle r="108" fill="#3b2412" stroke={C.gold} strokeWidth="3" />
      <g transform={`rotate(${rot})`}>
        {labels.map((lab, i) => {
          const a0 = ((i - 0.5) / n) * Math.PI * 2 - Math.PI / 2;
          const a1 = ((i + 0.5) / n) * Math.PI * 2 - Math.PI / 2;
          const num = Number(lab);
          const zero = lab === '0' || lab === '00';
          const fill = zero ? C.green : REDS.has(num) ? '#c3242d' : '#141414';
          const show = i < revealCount || zero;
          const p = (r: number, a: number) => `${r * Math.cos(a)} ${r * Math.sin(a)}`;
          const am = (a0 + a1) / 2;
          return (
            <g key={i} opacity={show ? 1 : 0.15}>
              <path d={`M ${p(R, a0)} A ${R} ${R} 0 0 1 ${p(R, a1)} L ${p(64, a1)} A 64 64 0 0 0 ${p(64, a0)} Z`} fill={fill} stroke={C.gold} strokeWidth="0.6" />
              <text
                x={82 * Math.cos(am)}
                y={82 * Math.sin(am)}
                fill="#fff"
                fontFamily={FONT}
                fontWeight={800}
                fontSize={lab.length > 1 ? 8 : 9}
                textAnchor="middle"
                dominantBaseline="central"
                transform={`rotate(${(am * 180) / Math.PI + 90} ${82 * Math.cos(am)} ${82 * Math.sin(am)})`}
              >
                {lab}
              </text>
              {zero && highlightZero > 0 && (
                <path d={`M ${p(R + 4, a0)} A ${R + 4} ${R + 4} 0 0 1 ${p(R + 4, a1)}`} stroke="#7dffb0" strokeWidth={4 * highlightZero} fill="none" />
              )}
            </g>
          );
        })}
        <circle r="64" fill="#2a1a0d" stroke={C.gold} strokeWidth="1.5" />
        {Array.from({length: 4}).map((_, i) => (
          <rect key={i} x="-3" y="-56" width="6" height="112" fill={C.gold} transform={`rotate(${i * 45})`} opacity="0.85" />
        ))}
        <circle r="12" fill={C.gold} />
      </g>
    </svg>
  );
};

export const RouletteEU: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  const reveal = Math.floor(interpolate(f, [r(273.4), r(275.3)], [0, 37], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
  const zeroHL = ease(f, r(277.0), r(277.6)) * (0.6 + 0.4 * Math.sin(f / 3));
  const prob = ease(f, r(278.5), r(280.4));
  const edge = ease(f, r(283.6), r(286.2));
  return (
    <AbsoluteFill>
      <GraphicBG tint="#0f2a1a" />
      <div style={{position: 'absolute', left: 120, top: 150}}>
        <Wheel kind="eu" size={780} rot={f * 0.35} highlightZero={zeroHL} revealCount={reveal} />
      </div>
      <div style={{position: 'absolute', left: 1000, top: 150, width: 820, fontFamily: FONT, color: C.ink}}>
        <div style={{fontSize: 30, color: C.gold, letterSpacing: 5, fontWeight: 800}}>YEVROPA RULETKASI</div>
        <div style={{display: 'flex', gap: 30, marginTop: 30}}>
          {[
            ['37', 'raqam', C.ink, 273.6],
            ['18', 'qizil', '#e2353f', 275.6],
            ['18', 'qora', '#cfcfcf', 276.2],
            ['1', 'yashil nol', '#38d27a', 277.0],
          ].map(([n, l, col, s]) => (
            <div key={String(l)} style={{opacity: pop(f, fps, r(Number(s))), textAlign: 'center'}}>
              <div style={{fontFamily: MONO, fontSize: 84, fontWeight: 800, color: String(col)}}>{n}</div>
              <div style={{fontSize: 24, color: C.dim}}>{l}</div>
            </div>
          ))}
        </div>
        <div style={{marginTop: 50, opacity: prob}}>
          <div style={{fontSize: 30, color: C.dim}}>Qizilga tikilganda yutish ehtimoli</div>
          <div style={{fontFamily: MONO, fontSize: 70, fontWeight: 800}}>
            18 / 37 = <span style={{color: C.gold}}>48,65%</span>
          </div>
          <div style={{height: 26, width: 760, background: 'rgba(255,255,255,0.1)', borderRadius: 13, marginTop: 14, position: 'relative'}}>
            <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: `${48.65 * prob}%`, background: C.gold, borderRadius: 13}} />
            <div style={{position: 'absolute', left: '50%', top: -10, bottom: -10, width: 3, background: C.ink}} />
            <div style={{position: 'absolute', left: '50%', top: 34, marginLeft: -30, fontSize: 22, color: C.dim}}>50%</div>
          </div>
        </div>
        <div style={{marginTop: 80, opacity: edge}}>
          <div style={{fontSize: 30, color: C.dim}}>Kazino ulushi (house edge)</div>
          <div style={{fontFamily: MONO, fontSize: 110, fontWeight: 800, color: '#38d27a'}}>{(2.7 * edge).toFixed(1).replace('.', ',')}%</div>
          <div style={{fontSize: 26, color: C.dim}}>har bir tikilgan pul birligidan · 1/37</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const RouletteUS: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  const edge = ease(f, r(291.6), r(293.2));
  return (
    <AbsoluteFill>
      <GraphicBG tint="#2a1a0f" />
      <div style={{position: 'absolute', left: 120, top: 150, opacity: pop(f, fps, 0)}}>
        <Wheel kind="us" size={780} rot={-f * 0.35} highlightZero={0.6 + 0.4 * Math.sin(f / 3)} />
      </div>
      <div style={{position: 'absolute', left: 1000, top: 230, fontFamily: FONT, color: C.ink}}>
        <div style={{fontSize: 30, color: C.gold, letterSpacing: 5, fontWeight: 800}}>AMERIKA RULETKASI</div>
        <div style={{display: 'flex', gap: 40, marginTop: 30}}>
          {['0', '00'].map((z, i) => (
            <div key={z} style={{width: 150, height: 150, borderRadius: 20, background: C.green, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: MONO, fontSize: 80, fontWeight: 800, opacity: pop(f, fps, r(290.3) + i * 6)}}>
              {z}
            </div>
          ))}
        </div>
        <div style={{marginTop: 60, opacity: edge}}>
          <div style={{fontSize: 30, color: C.dim}}>Kazino ulushi</div>
          <div style={{fontFamily: MONO, fontSize: 130, fontWeight: 800, color: C.red}}>{(5.26 * edge).toFixed(2).replace('.', ',')}%</div>
          <div style={{fontSize: 26, color: C.dim}}>2/38 · 5 foizdan ortiq</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 293.9–299.5  1 vs 1000 spins (Monte-Carlo simulation, 1000 players) ---------- */
const mulberry32 = (seed: number) => () => {
  seed |= 0;
  seed = (seed + 0x6d2b79f5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
// 1000 players x 1000 bets of 10 000 so‘m on red, European wheel (p = 18/37).
const SIM = (() => {
  const rnd = mulberry32(2026);
  const players = 1000;
  const spins = 1000;
  const shown: number[][] = [];
  const mean = new Array(spins + 1).fill(0);
  let losers = 0;
  let firstSpinWinners = 0;
  for (let p = 0; p < players; p++) {
    let bal = 0;
    const path = p < 40 ? [0] : null;
    for (let i = 1; i <= spins; i++) {
      bal += rnd() < 18 / 37 ? 10000 : -10000;
      if (i === 1 && bal > 0) firstSpinWinners++;
      mean[i] += bal / players;
      if (path && i % 5 === 0) path.push(bal);
    }
    if (bal < 0) losers++;
    if (path) shown.push(path);
  }
  return {shown, mean, losers, firstSpinWinners, players};
})();

export const ThousandSpins: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, r} = useRel(at);
  const k = interpolate(f, [r(295.8), r(299.3)], [1, 1000], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const n = Math.floor(k);
  const W = 1500;
  const H = 520;
  const min = -1300000;
  const max = 900000;
  const y = (v: number) => H - ((v - min) / (max - min)) * H;
  const pathD = (arr: number[], step: number, upto: number) =>
    arr
      .slice(0, Math.floor(upto / step) + 1)
      .map((v, i) => `${i ? 'L' : 'M'}${((i * step) / 1000) * W} ${y(v)}`)
      .join(' ');
  const done = ease(f, r(299.0), r(299.6));
  return (
    <AbsoluteFill>
      <GraphicBG tint="#1a1d2c" />
      <div style={{position: 'absolute', left: 200, top: 100, fontFamily: FONT}}>
        <div style={{fontSize: 30, color: C.gold, letterSpacing: 4, fontWeight: 800}}>1 000 O‘YINCHI × 1 000 TIKISH</div>
        <div style={{fontSize: 26, color: C.dim}}>har biri qizilga 10 000 so‘mdan · kompyuter simulyatsiyasi (Yevropa ruletkasi ehtimollari)</div>
      </div>
      <div style={{position: 'absolute', left: 200, top: 200, fontFamily: FONT, fontSize: 30, color: C.ink, opacity: ease(f, r(293.9), r(294.4))}}>
        1-tikishda yutganlar: <b style={{color: C.green}}>{(SIM.firstSpinWinners / 10).toFixed(1).replace('.', ',')}%</b>
      </div>
      <svg width={W + 40} height={H + 60} style={{position: 'absolute', left: 200, top: 280, overflow: 'visible'}}>
        <line x1="0" y1={y(0)} x2={W} y2={y(0)} stroke="rgba(255,255,255,0.35)" />
        {SIM.shown.map((p, i) => (
          <path key={i} d={pathD(p, 5, n)} stroke={p[Math.floor(n / 5)] < 0 ? C.red : C.green} strokeOpacity={0.22} strokeWidth="2" fill="none" />
        ))}
        <path d={pathD(SIM.mean, 1, n)} stroke={C.ink} strokeWidth="6" fill="none" />
        <text x={W + 10} y={y(0) + 6} fill={C.dim} fontFamily={FONT} fontSize="22">0</text>
        <text x={W - 300} y={y(SIM.mean[1000]) + 44} fill={C.ink} fontFamily={FONT} fontSize="24" opacity={done}>
          o‘rtacha: −{fmt(-SIM.mean[1000])}
        </text>
      </svg>
      <div style={{position: 'absolute', right: 160, top: 100, textAlign: 'right', fontFamily: FONT}}>
        <div style={{fontSize: 28, color: C.dim, fontFamily: MONO}}>tikish: {n}</div>
        <div style={{fontSize: 30, color: C.dim, marginTop: 20, opacity: done}}>1 000 tikishdan keyin zararda</div>
        <div style={{fontSize: 96, fontWeight: 900, color: C.red, opacity: done}}>{(SIM.losers / 10).toFixed(1).replace('.', ',')}%</div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 299.9–310  ODDS MARGIN ---------- */
export const OddsMargin: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  const odds: [string, number][] = [
    ['«Real» yutadi', 2.3],
    ['Durang', 3.5],
    ['«Barsa» yutadi', 3.0],
  ];
  const showP = ease(f, r(302.2), r(303.2));
  const sum = odds.reduce((a, [, o]) => a + 100 / o, 0);
  const showSum = ease(f, r(306.8), r(307.8));
  return (
    <AbsoluteFill>
      <GraphicBG tint="#0f2333" />
      <div style={{position: 'absolute', left: 160, top: 120, fontFamily: FONT}}>
        <div style={{fontSize: 30, color: C.gold, letterSpacing: 4, fontWeight: 800}}>KOEFFITSIYENT ICHIDAGI FOIZ</div>
      </div>
      <div style={{position: 'absolute', left: 160, top: 230, display: 'flex', gap: 40}}>
        {odds.map(([n, o], i) => (
          <div key={n} style={{width: 500, padding: 34, borderRadius: 20, background: C.panel, border: '1px solid rgba(255,255,255,0.12)', opacity: pop(f, fps, 4 + i * 5), fontFamily: FONT}}>
            <div style={{fontSize: 34, color: C.ink, fontWeight: 700}}>{n}</div>
            <div style={{fontFamily: MONO, fontSize: 96, fontWeight: 800, color: C.gold}}>{o.toFixed(2)}</div>
            <div style={{fontSize: 28, color: C.dim, opacity: showP}}>
              ehtimol 1/{o.toFixed(2)} = <b style={{color: C.ink}}>{(100 / o).toFixed(1).replace('.', ',')}%</b>
            </div>
          </div>
        ))}
      </div>
      <div style={{position: 'absolute', left: 160, top: 640, fontFamily: FONT, opacity: showSum}}>
        <div style={{fontSize: 34, color: C.dim}}>Ehtimollar yig‘indisi</div>
        <div style={{fontFamily: MONO, fontSize: 110, fontWeight: 800, color: C.ink}}>
          {sum.toFixed(1).replace('.', ',')}% <span style={{color: C.red}}>&gt; 100%</span>
        </div>
        <div style={{fontSize: 34, color: C.ink, fontWeight: 700}}>
          Ortiqcha <span style={{color: C.red}}>{(sum - 100).toFixed(1).replace('.', ',')}%</span> — natijadan qat’i nazar kompaniyaniki
        </div>
      </div>
      <Citation text="Koeffitsiyentlar illyustrativ (real o‘yin emas); hisoblash usuli — standart" delay={6} />
    </AbsoluteFill>
  );
};

/* ---------- streak of blacks ---------- */
export const Streak: React.FC<{at: number; dur: number; count: number; from: number; to: number; title?: string; question?: [string, number]}> = ({
  at,
  count,
  from,
  to,
  title,
  question,
}) => {
  const {f, fps, r} = useRel(at);
  const n = Math.floor(interpolate(f, [r(from), r(to)], [0, count], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
  const size = count > 10 ? 104 : 150;
  const top = count > 10 ? 250 : 330;
  return (
    <AbsoluteFill>
      {count <= 10 && <GraphicBG tint="#1a1d2c" />}
      {title && (
        <div style={{position: 'absolute', left: 140, top: 140, fontFamily: FONT, fontSize: 30, color: C.gold, letterSpacing: 4, fontWeight: 800, opacity: ease(f, 0, 10)}}>
          {title}
        </div>
      )}
      <div style={{position: 'absolute', left: 140, right: 140, top, display: 'flex', flexWrap: 'wrap', gap: 14}}>
        {Array.from({length: count}).map((_, i) => {
          const p = i < n ? pop(f, fps, r(from) + (i * (r(to) - r(from))) / count, 14) : 0;
          return (
            <div key={i} style={{width: size, height: size, borderRadius: size / 2, background: '#111', border: `3px solid ${C.ink}`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: MONO, color: C.ink, fontSize: size / 3, opacity: p, transform: `scale(${p})`}}>
              {i + 1}
            </div>
          );
        })}
        {question && (
          <div style={{width: size, height: size, borderRadius: size / 2, background: '#c3242d', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONT, fontWeight: 900, color: '#fff', fontSize: size / 2, opacity: pop(f, fps, r(question[1]))}}>
            ?
          </div>
        )}
      </div>
      {question && (
        <div style={{position: 'absolute', left: 140, top: 560, opacity: ease(f, r(question[1]), r(question[1]) + 10)}}>
          <Big size={72}>{question[0]}</Big>
        </div>
      )}
    </AbsoluteFill>
  );
};

/* ---------- Monte Carlo date overlay ---------- */
export const DateStamp: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps} = useRel(at);
  const p = pop(f, fps, 6, 15);
  return (
    <div style={{position: 'absolute', left: 120, top: 120, fontFamily: FONT, opacity: p, transform: `translateY(${(1 - p) * 20}px)`}}>
      <div style={{display: 'inline-block', padding: '8px 16px', background: C.gold, color: '#111', fontWeight: 900, fontSize: 30, letterSpacing: 3}}>18-AVGUST, 1913</div>
      <Big size={80} style={{marginTop: 14}}>Monte-Karlo kazinosi</Big>
      <div style={{fontSize: 30, color: C.dim, marginTop: 6}}>Monako</div>
    </div>
  );
};

/* ---------- memoryless ---------- */
export const NoMemory: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  return (
    <AbsoluteFill>
      <GraphicBG tint="#0f2a1a" />
      <div style={{position: 'absolute', left: 120, top: 170}}>
        <Wheel kind="eu" size={700} rot={f * 2.2} />
      </div>
      <div style={{position: 'absolute', left: 950, top: 250, fontFamily: FONT}}>
        <Big size={76}>Xotirasi yo‘q</Big>
        <div style={{display: 'flex', gap: 18, marginTop: 40}}>
          {[1, 2, 3, 4].map((i) => (
            <div key={i} style={{padding: '16px 18px', borderRadius: 14, background: C.panel, textAlign: 'center', opacity: pop(f, fps, r(329.8) + i * 5)}}>
              <div style={{fontSize: 22, color: C.dim}}>{i}-aylanish</div>
              <div style={{fontFamily: MONO, fontSize: 40, fontWeight: 800, color: C.ink}}>18/37</div>
            </div>
          ))}
        </div>
        <div style={{marginTop: 70, opacity: ease(f, r(331.9), r(332.5))}}>
          <div style={{display: 'inline-block', padding: '10px 18px', background: C.red, fontWeight: 900, fontSize: 40, color: '#fff', textTransform: 'uppercase'}}>O‘yinchining aldanishi</div>
          <div style={{fontSize: 28, color: C.dim, marginTop: 8}}>Gambler’s fallacy · «Monte-Karlo xatosi»</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 345.9–354.2  CHASING LOSSES ---------- */
export const ChaseLoop: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  const nodes: [string, number, number, number][] = [
    ['Yutqazish', 0, 346.6, 0],
    ['Qaytarish uchun\nyana tikish', 1, 347.5, 0],
    ['Yana\nyutqazish', 2, 348.9, 0],
  ];
  const items: [string, string, number][] = [
    ['💳', 'Qarz', 350.62],
    ['📱', 'Telefon sotiladi', 351.34],
    ['💍', 'Oltin garovga', 352.92],
  ];
  const rot = f * 0.8;
  return (
    <AbsoluteFill>
      <GraphicBG tint="#2a0f15" />
      <svg width="760" height="760" viewBox="-380 -380 760 760" style={{position: 'absolute', left: 100, top: 170}}>
        <circle r="250" fill="none" stroke="rgba(226,53,63,0.5)" strokeWidth="6" strokeDasharray="30 20" transform={`rotate(${rot})`} />
        {nodes.map(([l, i, s]) => {
          const a = (i * 2 * Math.PI) / 3 - Math.PI / 2;
          const p = pop(f, fps, r(s), 14);
          return (
            <g key={i} transform={`translate(${250 * Math.cos(a)} ${250 * Math.sin(a)}) scale(${p})`}>
              <circle r="110" fill="#1a0b0e" stroke={C.red} strokeWidth="5" />
              {l.split('\n').map((ln, j, arr) => (
                <text key={j} y={(j - (arr.length - 1) / 2) * 34 + 10} textAnchor="middle" fill={C.ink} fontFamily={FONT} fontWeight="800" fontSize="28">
                  {ln}
                </text>
              ))}
            </g>
          );
        })}
      </svg>
      <div style={{position: 'absolute', left: 1020, top: 260, width: 760}}>
        {items.map(([ic, l, s]) => {
          const p = pop(f, fps, r(s), 14);
          return (
            <div key={l} style={{display: 'flex', alignItems: 'center', gap: 26, marginBottom: 36, opacity: p, transform: `translateX(${(1 - p) * 40}px)`}}>
              <div style={{fontSize: 80}}>{ic}</div>
              <Big size={56}>{l}</Big>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 354.5–363.5  BIG WIN NEVER COMES ---------- */
export const NeverComes: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, r} = useRel(at);
  const k = interpolate(f, [0, r(363)], [0, 1], {extrapolateRight: 'clamp'});
  const W = 1400;
  const pts = Array.from({length: 80}).map((_, i) => {
    const x = i / 79;
    return [x * W, 120 + x * 380 + 30 * Math.sin(i * 0.9) * (1 - x)];
  });
  const n = Math.max(2, Math.floor(k * pts.length));
  return (
    <AbsoluteFill>
      <GraphicBG tint="#1a1d2c" />
      <svg width={W + 100} height="700" style={{position: 'absolute', left: 240, top: 220}}>
        <line x1="0" y1="40" x2={W} y2="40" stroke={C.gold} strokeWidth="3" strokeDasharray="14 12" />
        <text x="0" y="24" fill={C.gold} fontFamily={FONT} fontSize="28" fontWeight="800">
          «katta yutuq» kutilgan daraja
        </text>
        <path d={pts.slice(0, n).map((p, i) => `${i ? 'L' : 'M'}${p[0]} ${p[1]}`).join(' ')} stroke={C.red} strokeWidth="7" fill="none" />
        <line x1="0" y1="560" x2={W} y2="560" stroke="rgba(255,255,255,0.3)" />
        <text x={W - 40} y="600" fill={C.dim} fontFamily={FONT} fontSize="24">0</text>
      </svg>
      <div style={{position: 'absolute', left: 240, top: 110, opacity: ease(f, r(358.1), r(358.6))}}>
        <Big size={64}>
          U yutuq <span style={{color: C.red}}>kelmaydi</span>
        </Big>
      </div>
      <div style={{position: 'absolute', right: 140, bottom: 120, opacity: ease(f, r(360.5), r(361.2)), textAlign: 'right'}}>
        <div style={{fontFamily: FONT, fontSize: 34, color: C.dim}}>tizim shunday qurilgan</div>
      </div>
      <Citation text="Sxematik grafik" delay={6} />
    </AbsoluteFill>
  );
};

/* ---------- 364–374.4  TEAM ---------- */
export const Team: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  const roles: [string, string, number][] = [
    ['Dasturchilar', C.blue, 367.34],
    ['Dizaynerlar', C.gold, 367.98],
    ['Psixologlar', C.red, 368.66],
  ];
  return (
    <AbsoluteFill>
      <GraphicBG tint="#12203a" />
      {roles.map(([name, col, s], gi) => (
        <div key={name} style={{position: 'absolute', left: 140 + gi * 560, top: 190, width: 500}}>
          <div style={{fontFamily: FONT, fontWeight: 900, fontSize: 44, color: col, opacity: pop(f, fps, r(s)), textTransform: 'uppercase'}}>{name}</div>
          <div style={{display: 'flex', flexWrap: 'wrap', gap: 10, marginTop: 20}}>
            {Array.from({length: 40}).map((_, i) => {
              const p = pop(f, fps, r(s) + i * 0.6, 18);
              return (
                <svg key={i} width="40" height="50" viewBox="0 0 40 50" style={{opacity: p * 0.9}}>
                  <circle cx="20" cy="12" r="9" fill={col} />
                  <path d="M4 48 C4 30 36 30 36 48 Z" fill={col} />
                </svg>
              );
            })}
          </div>
        </div>
      ))}
      <div style={{position: 'absolute', left: 140, top: 760, opacity: ease(f, r(370.3), r(371))}}>
        <div style={{fontFamily: FONT, fontSize: 32, color: C.dim}}>Bitta maqsad</div>
        <Big size={70}>
          Sizni <span style={{color: C.red}}>uzoqroq ushlab turish</span>
        </Big>
      </div>
      <Citation text="Sxematik illyustratsiya" delay={6} />
    </AbsoluteFill>
  );
};

/* ---------- 374.7–380.5  A/B TESTING ---------- */
export const ABTest: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  const variants: [string, string, number][] = [
    ['A', '#2f6bd8', 2.1],
    ['B', C.red, 4.7],
    ['C', C.green, 3.2],
    ['D', C.gold, 2.6],
  ];
  const win = ease(f, r(378.4), r(379.2));
  return (
    <AbsoluteFill>
      <GraphicBG tint="#1d1430" />
      <div style={{position: 'absolute', left: 140, top: 130, fontFamily: FONT}}>
        <div style={{fontSize: 30, color: C.gold, letterSpacing: 4, fontWeight: 800}}>A/B TEST</div>
        <div style={{fontSize: 30, color: C.dim, marginTop: 6}}>rang · ovoz · tugma joylashuvi</div>
      </div>
      <div style={{position: 'absolute', left: 140, top: 300, display: 'flex', gap: 50}}>
        {variants.map(([n, col, score], i) => (
          <div key={n} style={{width: 360, height: 520, borderRadius: 30, background: '#0b0d12', border: `4px solid ${win && n === 'B' ? C.red : '#2c303b'}`, position: 'relative', opacity: pop(f, fps, r(375.2) + i * 5), transform: `scale(${n === 'B' ? 1 + 0.06 * win : 1 - 0.05 * win})`}}>
            <div style={{position: 'absolute', top: 30, width: '100%', textAlign: 'center', fontFamily: MONO, fontSize: 34, color: C.dim}}>{n}</div>
            <div style={{position: 'absolute', left: 50, right: 50, top: 110 + i * 60, height: 80, borderRadius: 40, background: col}} />
            <div style={{position: 'absolute', bottom: 30, width: '100%', textAlign: 'center', fontFamily: FONT, fontSize: 26, color: C.ink, opacity: ease(f, r(377.4), r(378))}}>
              o‘yin vaqti: <b style={{fontFamily: MONO}}>{score.toFixed(1)}×</b>
            </div>
          </div>
        ))}
      </div>
      <Citation text="Sxematik illyustratsiya (raqamlar namunaviy)" delay={6} />
    </AbsoluteFill>
  );
};

/* ---------- 380.8–388.4  YOU vs SYSTEM ---------- */
export const Scale: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  const tilt = ease(f, r(381.5), r(383.5), 0, 16);
  return (
    <AbsoluteFill>
      <GraphicBG tint="#2a0f15" />
      <svg width="1400" height="700" viewBox="0 0 1400 700" style={{position: 'absolute', left: 260, top: 160}}>
        <path d="M700 640 L640 680 H760 Z" fill={C.ink} />
        <line x1="700" y1="640" x2="700" y2="160" stroke={C.ink} strokeWidth="10" />
        <g transform={`rotate(${-tilt} 700 160)`}>
          <line x1="250" y1="160" x2="1150" y2="160" stroke={C.ink} strokeWidth="10" />
          <g transform={`rotate(${tilt} 250 160)`}>
            <line x1="250" y1="160" x2="250" y2="300" stroke={C.dim} strokeWidth="4" />
            <rect x="150" y="300" width="200" height="16" fill={C.ink} />
            <circle cx="250" cy="250" r="34" fill={C.gold} />
            <text x="250" y="380" textAnchor="middle" fill={C.ink} fontFamily={FONT} fontWeight="900" fontSize="44">SIZ</text>
            <text x="250" y="420" textAnchor="middle" fill={C.dim} fontFamily={FONT} fontSize="26">+ omad</text>
          </g>
          <g transform={`rotate(${tilt} 1150 160)`}>
            <line x1="1150" y1="160" x2="1150" y2="300" stroke={C.dim} strokeWidth="4" />
            <rect x="1020" y="300" width="260" height="16" fill={C.ink} />
            {Array.from({length: 12}).map((_, i) => (
              <rect key={i} x={1035 + (i % 4) * 60} y={240 - Math.floor(i / 4) * 55} width="50" height="50" fill={C.red} opacity="0.85" />
            ))}
            <text x="1150" y="380" textAnchor="middle" fill={C.ink} fontFamily={FONT} fontWeight="900" fontSize="44">TIZIM</text>
            <text x="1150" y="420" textAnchor="middle" fill={C.dim} fontFamily={FONT} fontSize="26">matematika · dizayn · ma’lumot</text>
          </g>
        </g>
      </svg>
      <div style={{position: 'absolute', left: 0, right: 0, top: 80, textAlign: 'center', opacity: pop(f, fps, r(385.8))}}>
        <Big size={70}>Teng o‘yin emas</Big>
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 160, textAlign: 'center', opacity: pop(f, fps, r(387.36), 9)}}>
        <Big size={110} color={C.red}>Bu tuzoq</Big>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 388.6–397.4  RECAP ---------- */
export const Recap: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  const cards: [string, string, number][] = [
    ['Soatsiz devorlar', '⏱', 392.64],
    ['«Deyarli yutdim»', '7 7 🍋', 395.12],
    ['Yolg‘on tabriklar', '🎉', 396.34],
  ];
  return (
    <AbsoluteFill>
      <GraphicBG tint="#12203a" />
      <div style={{position: 'absolute', left: 0, right: 0, top: 130, textAlign: 'center', opacity: ease(f, 0, 10)}}>
        <div style={{fontFamily: FONT, fontSize: 32, color: C.gold, letterSpacing: 5, fontWeight: 800}}>ENDI SIZ TANIYSIZ</div>
      </div>
      <div style={{position: 'absolute', left: 150, right: 150, top: 300, display: 'flex', justifyContent: 'space-between'}}>
        {cards.map(([t, ic, s]) => {
          const p = pop(f, fps, r(s) - 4, 13);
          return (
            <div key={t} style={{width: 480, height: 440, borderRadius: 26, background: C.panel, border: `2px solid ${C.gold}`, opacity: p, transform: `translateY(${(1 - p) * 60}px)`, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 30}}>
              <div style={{fontSize: 110, fontFamily: FONT, fontWeight: 900, color: C.red}}>{ic}</div>
              <div style={{fontFamily: FONT, fontSize: 42, fontWeight: 900, color: C.ink, textTransform: 'uppercase', textAlign: 'center'}}>{t}</div>
              <div style={{fontSize: 60, color: C.green, fontWeight: 900}}>✓</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 397.6–407.6  MESSAGE ---------- */
export const Message: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  const no: [string, number][] = [
    ['Urishmang', 401.2],
    ['Uyaltirmang', 401.88],
  ];
  return (
    <AbsoluteFill>
      <GraphicBG tint="#13301f" />
      <div style={{position: 'absolute', left: 160, top: 220}}>
        {no.map(([w, s]) => (
          <div key={w} style={{display: 'flex', alignItems: 'center', gap: 26, marginBottom: 20, opacity: pop(f, fps, r(s))}}>
            <span style={{fontSize: 70, color: C.red, fontFamily: FONT, fontWeight: 900}}>✕</span>
            <Big size={84}>{w}</Big>
          </div>
        ))}
        <div style={{display: 'flex', alignItems: 'center', gap: 26, marginTop: 30, opacity: pop(f, fps, r(402.9))}}>
          <span style={{fontSize: 70, color: C.green, fontFamily: FONT, fontWeight: 900}}>✓</span>
          <Big size={84} color={C.green}>
            Ko‘rsating
          </Big>
        </div>
      </div>
      <div style={{position: 'absolute', left: 160, right: 160, top: 740, opacity: ease(f, r(404.5), r(405.3))}}>
        <div style={{fontFamily: FONT, fontSize: 52, fontWeight: 700, color: C.ink, fontStyle: 'italic'}}>
          «Ba’zan bitta haqiqat odamni qutqarib qolishi mumkin.»
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 407.9–425.5  CTA ---------- */
export const CTA: React.FC<{at: number; dur: number}> = ({at}) => {
  const {f, fps, r} = useRel(at);
  const items: [string, string, number][] = [
    ['💬', 'Izohlarda yozing', 407.94],
    ['↗', 'Do‘stlarga yuboring', 413.24],
    ['🔔', 'Obuna bo‘ling', 419.96],
  ];
  return (
    <AbsoluteFill>
      <GraphicBG tint="#1a1d2c" />
      <div style={{position: 'absolute', left: 0, right: 0, top: 260, display: 'flex', justifyContent: 'center', gap: 70}}>
        {items.map(([ic, t, s]) => {
          const p = pop(f, fps, r(s), 12);
          const active = f >= r(s);
          return (
            <div key={t} style={{width: 460, height: 380, borderRadius: 30, background: active ? 'rgba(226,53,63,0.16)' : C.panel, border: `3px solid ${active ? C.red : 'rgba(255,255,255,0.1)'}`, opacity: 0.25 + 0.75 * p, transform: `scale(${0.9 + 0.1 * p})`, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 24}}>
              <div style={{fontSize: 120, fontFamily: FONT, color: C.ink}}>{ic}</div>
              <div style={{fontFamily: FONT, fontSize: 40, fontWeight: 900, color: C.ink, textTransform: 'uppercase'}}>{t}</div>
            </div>
          );
        })}
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 730, textAlign: 'center', opacity: ease(f, r(421.4), r(422.2))}}>
        <div style={{fontFamily: FONT, fontSize: 40, color: C.gold, fontWeight: 800, letterSpacing: 3}}>KEYINGI VIDEODA: YANA BIR SIR</div>
      </div>
    </AbsoluteFill>
  );
};

export const useFps = () => useVideoConfig().fps;
