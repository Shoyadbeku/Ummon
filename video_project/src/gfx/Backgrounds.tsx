import React from 'react';
import {AbsoluteFill, interpolate} from 'remotion';
import {C} from '../theme';
import {rng} from '../util';

const Smoke: React.FC<{frame: number}> = ({frame}) => (
  <AbsoluteFill style={{background: '#050608'}}>
    {[0, 1, 2, 3, 4].map((i) => (
      <div key={i} style={{position: 'absolute', left: -200 + i * 480 + Math.sin(frame / 60 + i) * 90, top: 100 + i * 140 + Math.cos(frame / 70 + i * 2) * 110,
        width: 900, height: 900, borderRadius: '50%', background: `radial-gradient(circle, rgba(${60 + i * 8},${72 + i * 6},${90 + i * 4},0.28), transparent 65%)`, filter: 'blur(30px)'}} />
    ))}
  </AbsoluteFill>
);

/** Qo'rg'oshin niqob siluet — "ishlangan" metall, ko'z teshiklari, yorug' chizig'i */
export const MaskShape: React.FC<{glow?: number}> = ({glow = 0}) => (
  <svg viewBox="0 0 400 560" width="520" height="728">
    <defs>
      <linearGradient id="lead" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stopColor="#8d949c" /><stop offset="0.5" stopColor="#4d535a" /><stop offset="1" stopColor="#2a2e33" />
      </linearGradient>
      <filter id="rough"><feTurbulence baseFrequency="0.04" numOctaves="3" seed="3" result="n" /><feDisplacementMap in="SourceGraphic" in2="n" scale="9" /></filter>
    </defs>
    <g filter="url(#rough)">
      <path d="M200 20 C320 20 370 120 360 250 C352 360 300 500 200 540 C100 500 48 360 40 250 C30 120 80 20 200 20 Z" fill="url(#lead)" stroke="#111" strokeWidth="5" />
      <path d="M95 215 Q140 190 175 225 Q150 255 100 250 Z" fill="#050505" />
      <path d="M305 215 Q260 190 225 225 Q250 255 300 250 Z" fill="#050505" />
      <path d="M200 270 L185 360 L215 360 Z" fill="#33383d" />
      <path d="M140 430 Q200 470 260 430" stroke="#111" strokeWidth="8" fill="none" />
      <path d="M60 140 Q200 90 340 140" stroke="rgba(255,255,255,0.18)" strokeWidth="6" fill="none" />
    </g>
    <circle cx="136" cy="232" r={6 + glow * 9} fill={C.blue} opacity={0.35 + glow * 0.65} />
    <circle cx="264" cy="232" r={6 + glow * 9} fill={C.blue} opacity={0.35 + glow * 0.65} />
  </svg>
);

const Mask: React.FC<{frame: number}> = ({frame}) => (
  <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 45%, #1b2230 0%, #07080b 70%)', alignItems: 'center', justifyContent: 'center'}}>
    <div style={{transform: `scale(${1 + frame * 0.0012}) rotate(${Math.sin(frame / 40) * 1.5}deg)`, filter: 'drop-shadow(0 30px 60px rgba(0,0,0,.8))'}}>
      <MaskShape glow={0.5 + 0.5 * Math.sin(frame / 12)} />
    </div>
  </AbsoluteFill>
);

const Ecg: React.FC<{frame: number}> = ({frame}) => {
  const pts: string[] = [];
  const W = 2112, mid = 594;
  for (let x = 0; x <= W; x += 6) {
    const px = x - frame * 6 + W; // chapga suriladi
    const beat = frame < 38 ? ((px % 300) / 300) : 99; // 1.3 s dan keyin yurak to'xtaydi — tekis chiziq
    let y = 0;
    if (beat < 0.1) y = -120 * Math.sin((beat / 0.1) * Math.PI);
    else if (beat > 0.12 && beat < 0.2) y = 260 * Math.sin(((beat - 0.12) / 0.08) * Math.PI) * (beat < 0.16 ? -1 : 1);
    pts.push(`${x},${mid + y}`);
  }
  return (
    <AbsoluteFill style={{background: '#04070a'}}>
      <svg width="2112" height="1188" style={{position: 'absolute'}}>
        {Array.from({length: 42}).map((_, i) => <line key={i} x1={i * 52} y1="0" x2={i * 52} y2="1188" stroke="rgba(80,255,170,0.07)" />)}
        {Array.from({length: 24}).map((_, i) => <line key={'h' + i} x1="0" y1={i * 52} x2="2112" y2={i * 52} stroke="rgba(80,255,170,0.07)" />)}
        <polyline points={pts.join(' ')} fill="none" stroke="#5dffb0" strokeWidth="6" strokeLinejoin="round" style={{filter: 'drop-shadow(0 0 14px #5dffb0)'}} />
      </svg>
    </AbsoluteFill>
  );
};

export const GfxBackground: React.FC<{kind: string; frame: number}> = ({kind, frame}) => {
  if (kind === 'mask') return <Mask frame={frame} />;
  if (kind === 'ecg') return <Ecg frame={frame} />;
  return <Smoke frame={frame} />;
};
