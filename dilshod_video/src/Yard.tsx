import React from 'react';
import {AbsoluteFill, random, useCurrentFrame} from 'remotion';
import {lerp} from './fx';
export type Cam = {x: number; y: number; z: number};
const W = 2600, H = 1920;
const Poplar = ({x, h, c}: {x: number; h: number; c: string}) => {const fr = useCurrentFrame(); return <path transform={`rotate(${Math.sin(fr / 28 + x) * 0.8} ${x} 1240)`} d={`M${x} 1240 C${x - 62} ${1240 - h * 0.35} ${x - 44} ${1240 - h * 0.8} ${x} ${1240 - h} C${x + 44} ${1240 - h * 0.8} ${x + 62} ${1240 - h * 0.35} ${x} 1240Z`} fill={c} />;};
const House = ({x, lit, flip}: {x: number; lit: number; flip?: boolean}) => (
  <g transform={`translate(${x} 0)${flip ? ' translate(840 0) scale(-1 1)' : ''}`}>
    <path d="M-40 800 L40 700 L800 700 L880 800Z" fill="#3a1f22" /><path d="M-40 800 L880 800 L880 822 L-40 822Z" fill="#1d1016" />
    <rect x="0" y="822" width="840" height="500" fill="url(#mud)" /><rect x="0" y="822" width="840" height="60" fill="#000" opacity=".28" />
    <rect x="0" y="1290" width="840" height="34" fill="#22141a" />
    {[90, 560].map((q) => <g key={q}><rect x={q - 14} y="926" width="208" height="208" fill="#2a1a1c" /><rect x={q} y="940" width="180" height="180" fill="url(#win)" opacity={0.35 + lit * 0.65} /><path d={`M${q + 90} 940V1120M${q} 1022H${q + 180}`} stroke="#2a1a1c" strokeWidth="10" /></g>)}
    <rect x="322" y="908" width="176" height="416" fill="#25161a" /><rect x="336" y="922" width="148" height="402" fill="url(#win)" opacity={0.5 + lit * 0.5} />
    <path d="M336 922 L370 944 L370 1324 L336 1324Z" fill="#54301f" />
    {/* ayvon ustunlari */}
    {[-10, 270, 540, 836].map((q) => <g key={q}><rect x={q} y="822" width="18" height="500" fill="#2b171a" /><rect x={q - 9} y="822" width="36" height="22" fill="#4a2a24" /></g>)}
  </g>);
/** Bola silueti: yurish va og'iz harakati */
export const Kid: React.FC<{x: number; walk: number; mouth: number; y?: number; s?: number}> = ({x, walk, mouth, y = 1400, s = 1}) => {
  const a = Math.sin(walk) * 24, b = Math.abs(Math.cos(walk)) * 6;
  return <g transform={`translate(${x} ${y - b}) scale(${s})`}>
    <ellipse cx="0" cy={6 + b} rx="70" ry="12" fill="#000" opacity=".4" />
    <g stroke="#1b2a45" strokeWidth="24" strokeLinecap="round"><path d={`M-14 -92 L${-14 + a} -8`} /><path d={`M14 -92 L${14 - a} -8`} /></g>
    <path d={`M${-32 + a} -4h36M${-4 - a} -4h36`} stroke="#120d12" strokeWidth="14" strokeLinecap="round" />
    <path d="M-42 -190 Q0 -212 42 -190 L36 -84 Q0 -74 -36 -84Z" fill="#c9503a" /><path d="M-40 -150H40M-39 -120H39" stroke="#f3d9b0" strokeWidth="9" opacity=".8" />
    <g stroke="#d99a6c" strokeWidth="16" strokeLinecap="round" fill="none"><path d={`M-40 -178 Q-62 -140 ${-50 - a * 0.7} -108`} /><path d={`M40 -178 Q${66 + mouth * 14} ${-150 - mouth * 20} ${52 + a * 0.7 + mouth * 14} ${-108 - mouth * 42}`} /></g>
    <rect x="-13" y="-214" width="26" height="28" fill="#c98757" />
    <circle cx="0" cy="-256" r="54" fill="#e0a477" /><circle cx="-52" cy="-252" r="11" fill="#d2925f" /><circle cx="52" cy="-252" r="11" fill="#d2925f" />
    <path d="M-56 -258 Q-60 -322 0 -320 Q60 -322 56 -258 Q40 -290 6 -288 Q-30 -290 -56 -258Z" fill="#1c1214" />
    <circle cx="-19" cy="-256" r="6.5" fill="#1c1214" /><circle cx="19" cy="-256" r="6.5" fill="#1c1214" /><circle cx="-17" cy="-258" r="2" fill="#fff" /><circle cx="21" cy="-258" r="2" fill="#fff" />
    <path d="M-28 -272q9 -7 18 -2M10 -274q9 -5 18 2" stroke="#1c1214" strokeWidth="4" fill="none" strokeLinecap="round" />
    <circle cx="-32" cy="-238" r="9" fill="#e8755a" opacity=".45" /><circle cx="32" cy="-238" r="9" fill="#e8755a" opacity=".45" />
    <ellipse cx="0" cy="-227" rx={13 - mouth * 3} ry={2.5 + mouth * 12} fill="#5c1420" />{mouth > 0.4 && <ellipse cx="0" cy={-221 + mouth * 3} rx="7" ry="4" fill="#e06a63" />}
  </g>;
};
/** Hofiz: do'ppi, dutor */
export const Singer: React.FC<{x: number; y?: number; s?: number; mouth: number}> = ({x, y = 1400, s = 1, mouth}) => {
  const fr = useCurrentFrame(); const r = Math.sin(fr / 9) * 2.5, st = Math.sin(fr / 2.2) * 9;
  return <g transform={`translate(${x} ${y}) scale(${s}) rotate(${r})`}>
    <ellipse cx="0" cy="6" rx="130" ry="14" fill="#000" opacity=".4" />
    <path d="M-70 -10 L-52 -180 L52 -180 L70 -10Z" fill="#1f2c49" /><path d="M-88 -10 Q-96 -330 0 -352 Q96 -330 88 -10 L18 -10 L0 -190 L-18 -10Z" fill="#23508a" />
    <path d="M-18 -10 L-6 -346 M18 -10 L6 -346" stroke={'#ffc23a'} strokeWidth="6" /><path d="M-22 -346 L0 -290 L22 -346Z" fill="#f4ead6" />
    <g transform="translate(6 -190) rotate(-24)"><ellipse cx="-46" cy="0" rx="62" ry="44" fill="#a8602c" /><ellipse cx="-46" cy="-3" rx="46" ry="31" fill="#d89048" /><rect x="0" y="-8" width="230" height="15" rx="5" fill="#5a2f18" /><path d="M-60 -4H226M-60 3H226" stroke="#ffe9b8" strokeWidth="1.6" /><rect x="224" y="-16" width="26" height="30" rx="5" fill="#40200f" /></g>
    <g stroke="#2a5c9c" strokeWidth="34" strokeLinecap="round" fill="none"><path d={`M-72 -300 Q-128 -220 -60 ${-176 + st}`} /><path d="M72 -300 Q148 -262 142 -262" /></g>
    <circle cx="-54" cy={-172 + st} r="17" fill="#d99a6c" /><circle cx="150" cy="-262" r="17" fill="#d99a6c" />
    <rect x="-17" y="-374" width="34" height="34" fill="#bd7d50" />
    <g transform={`rotate(${-7 + mouth * -4} 0 -372)`}><ellipse cx="0" cy="-424" rx="56" ry="64" fill="#d99a6c" /><path d="M-56 -440 L-50 -486 Q0 -512 50 -486 L56 -440 Q0 -458 -56 -440Z" fill="#14161f" /><path d="M-32 -474q9 -14 18 0q-9 10 -18 0M14 -474q9 -14 18 0q-9 10 -18 0" fill="#fff" opacity=".9" />
      <path d="M-34 -424q12 -9 22 0M12 -424q12 -9 22 0" stroke="#241414" strokeWidth="5" fill="none" strokeLinecap="round" /><path d="M-26 -396 Q0 -412 26 -396" stroke="#241414" strokeWidth="9" fill="none" strokeLinecap="round" /><ellipse cx="0" cy="-382" rx={15} ry={4 + mouth * 14} fill="#4d101a" /></g>
  </g>;
};
export const Mother: React.FC<{x: number; y: number; s?: number}> = ({x, y, s = 1}) => {
  const fr = useCurrentFrame(); const b = Math.sin(fr / 22) * 2;
  return <g transform={`translate(${x} ${y}) scale(${s})`}><path d="M-120 0 Q-128 -190 -46 -232 Q0 -250 46 -232 Q128 -190 120 0Z" fill="#7d2f49" /><path d="M-66 -170 Q0 -120 66 -170 L78 0 L-78 0Z" fill="#94405a" />
    <g transform={`translate(0 ${b})`}><path d="M-72 -270 Q-78 -372 0 -376 Q78 -372 72 -270 Q88 -206 58 -178 Q0 -150 -58 -178 Q-88 -206 -72 -270Z" fill="#f3e3c8" /><ellipse cx="0" cy="-278" rx="46" ry="54" fill="#dba179" /><path d="M-46 -290 Q0 -346 46 -290 Q0 -318 -46 -290Z" fill="#b9b0ab" /><path d="M-28 -276q9 7 18 0M10 -276q9 7 18 0" stroke="#3a1c1c" strokeWidth="4" fill="none" strokeLinecap="round" /><path d="M-13 -250q13 9 26 0" stroke="#7a2f2f" strokeWidth="4.5" fill="none" strokeLinecap="round" /></g>
    <g fill="#dba179"><path d="M-10 -96 Q-34 -150 -14 -182 Q0 -160 -2 -96Z" /><path d="M10 -96 Q34 -150 14 -182 Q0 -160 2 -96Z" /></g></g>;
};
export const Yard: React.FC<{cam: Cam; night?: number; kid?: {x: number; walk: number; mouth: number} | null; sing?: number; rings?: number; mother?: boolean; wallGlow?: number; children?: React.ReactNode}> = ({cam, night = 0, kid, sing = 0, rings = 0, mother, wallGlow = 0, children}) => {
  const fr = useCurrentFrame();
  const L = (d: number, ch: React.ReactNode, key: string) => {const z = 1 + (cam.z - 1) * d, cx = W / 2 + (cam.x - W / 2) * d, cy = H / 2 + (cam.y - H / 2) * d;
    return <g key={key} transform={`translate(540 960) scale(${z}) translate(${-cx} ${-cy})`}>{ch}</g>;};
  return <AbsoluteFill><svg viewBox="0 0 1080 1920" width="1080" height="1920">
    <defs>
      <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={night ? '#070a1f' : '#1a1440'} /><stop offset=".38" stopColor={night ? '#141a40' : '#7a2f55'} /><stop offset=".56" stopColor={night ? '#27305c' : '#ef7f3d'} /><stop offset=".68" stopColor={night ? '#3a4070' : '#ffc46b'} /></linearGradient>
      <linearGradient id="mud" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={night ? '#5b4a55' : '#b0714a'} /><stop offset="1" stopColor={night ? '#2e2636' : '#6b3c30'} /></linearGradient>
      <linearGradient id="gr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={night ? '#2c2436' : '#7c4632'} /><stop offset="1" stopColor="#170d14" /></linearGradient>
      <radialGradient id="win"><stop offset="0" stopColor="#fff0b0" /><stop offset="1" stopColor="#ffa83d" /></radialGradient>
      <radialGradient id="sun"><stop offset="0" stopColor="#fff6cf" /><stop offset=".18" stopColor="#ffdc8a" stopOpacity=".85" /><stop offset="1" stopColor="#ff9a45" stopOpacity="0" /></radialGradient>
      <pattern id="br" width="92" height="52" patternUnits="userSpaceOnUse"><rect width="92" height="52" fill="#8a5238" /><rect x="2" y="2" width="86" height="21" fill="#a5674a" /><rect x="-44" y="28" width="86" height="21" fill="#9c5f43" /><rect x="48" y="28" width="86" height="21" fill="#ad7050" /></pattern>
      <filter id="b8"><feGaussianBlur stdDeviation="9" /></filter><filter id="b3"><feGaussianBlur stdDeviation="3" /></filter>
    </defs>
    <rect width="1080" height="1920" fill="url(#sky)" />
    {Array.from({length: 60}, (_, i) => <circle key={i} cx={random(`a${i}`) * 1080} cy={random(`b${i}`) * 760} r={1 + random(`c${i}`) * 2.4} fill="#fff" opacity={(night ? 0.9 : 0.35) * (0.5 + 0.5 * Math.sin(fr / 11 + i))} />)}
    {L(0.25, <circle cx={1500} cy={night ? 420 : 1010} r={night ? 260 : 620} fill="url(#sun)" opacity={night ? 0.8 : 1} />, 'sun')}
    {L(0.45, <g filter="url(#b3)"><path d="M-400 1180 Q300 1040 900 1130 T2200 1090 T3200 1160 V1500 H-400Z" fill={night ? '#1a1d3b' : '#8a3c4a'} />{[60, 330, 700, 980, 1430, 1700, 2020, 2300, 2560].map((q, i) => <Poplar key={q} x={q} h={420 + (i % 3) * 110} c={night ? '#12142c' : '#57253a'} />)}</g>, 'far')}
    {L(0.8, <g>{[1010, 1120, 1560, 2500].map((q, i) => <Poplar key={q} x={q} h={620 + (i % 2) * 90} c={night ? '#0b0d1f' : '#33172a'} />)}</g>, 'mid')}
    {L(1, <g>
      <rect x="-800" y="1310" width="4400" height="1400" fill="url(#gr)" />
      <House x={180} lit={night ? 1 : 0.8} /><House x={1640} lit={night ? 0.3 : 0.7} flip />
      <g><rect x="1262" y="960" width="76" height="470" fill="url(#br)" /><rect x="1250" y="936" width="100" height="30" fill="#5d3527" /><rect x="1262" y="960" width="18" height="470" fill="#ffcf8a" opacity=".28" />{wallGlow > 0 && <rect x="1244" y="930" width="112" height="506" fill="none" stroke="#ffc23a" strokeWidth="9" opacity={wallGlow} />}</g>
      {/* tok so'risi */}
      <g><path d="M170 760H1180M170 790H1180" stroke="#2b171a" strokeWidth="14" />{Array.from({length: 46}, (_, i) => <ellipse key={i} cx={180 + i * 22} cy={770 + random(`g${i}`) * 56 + Math.sin(fr / 20 + i) * 3} rx={26 + random(`h${i}`) * 18} ry={20 + random(`k${i}`) * 12} fill={['#2f4a25', '#3f6330', '#243a20'][i % 3]} />)}{[330, 520, 760, 940, 1090].map((q, k) => <g key={q}>{Array.from({length: 9}, (_, i) => <circle key={i} cx={q + ((i % 3) - 1) * 14 * (1 - Math.floor(i / 3) * 0.25)} cy={836 + Math.floor(i / 3) * 18} r="10" fill={k % 2 ? '#7b3b78' : '#93b34a'} />)}</g>)}</g>
      {/* tapchan */}
      <g><rect x="1900" y="1330" width="420" height="26" fill="#6b2a2a" /><rect x="1900" y="1318" width="420" height="16" fill="#c0413a" /><path d="M1900 1322H2320" stroke="#ffc23a" strokeWidth="3" strokeDasharray="16 12" /><path d="M1916 1356V1420M2304 1356V1420" stroke="#2b171a" strokeWidth="18" /></g>
      {rings > 0 && [0, 1, 2, 3, 4].map((i) => {const q = ((fr * 1.1 + i * 22) % 110) / 110; return <path key={i} d={`M${1700 - q * 900} ${1010 - 190 * q - 60} Q${1640 - q * 1010} 1000 ${1700 - q * 900} ${1010 + 190 * q + 60}`} fill="none" stroke="#ffd36b" strokeWidth={10 * (1 - q) + 2} opacity={rings * (1 - q) * 0.95} />;})}
      {!night && <Singer x={1760} y={1420} mouth={sing} />}
      {kid && <Kid x={kid.x} walk={kid.walk} mouth={kid.mouth} />}
      {mother && <Mother x={690} y={1440} s={1.15} />}
      {rings > 0 && Array.from({length: 7}, (_, i) => {const q = ((fr * 0.9 + i * 17) % 120) / 120; return <text key={i} x={1640 - q * 1000} y={1000 - Math.sin(q * Math.PI) * 330 + Math.sin(fr / 7 + i) * 20} fontSize={62} fill="#fff1c4" opacity={rings * Math.sin(q * Math.PI)} transform={`rotate(${Math.sin(fr / 10 + i) * 12} ${1640 - q * 1000} 900)`}>{i % 2 ? '♪' : '♫'}</text>;})}
      {children}
    </g>, 'main')}
    {L(1.35, <g filter="url(#b8)" fill="#0d070c"><path d="M-300 1960 Q-60 1610 330 1840 L330 2500 H-300Z" /><path d="M2350 1960 Q2700 1560 3000 1830 V2500 H2350Z" /></g>, 'fg')}
    {Array.from({length: 26}, (_, i) => <circle key={i} cx={(random(`p${i}`) * 1080 + fr * (0.4 + random(`q${i}`))) % 1080} cy={900 + random(`r${i}`) * 800 - ((fr * 0.7 * random(`s${i}`)) % 300)} r={2 + random(`t${i}`) * 3} fill="#ffe2a0" opacity={0.25 + 0.35 * Math.sin(fr / 13 + i) ** 2} />)}
  </svg></AbsoluteFill>;
};
export const camMove = (fr: number, a: number, b: number, A: Cam, B: Cam): Cam => ({x: lerp(fr, a, b, A.x, B.x), y: lerp(fr, a, b, A.y, B.y), z: lerp(fr, a, b, A.z, B.z)});
