import React from 'react';
import {AbsoluteFill, Audio, Easing, interpolate, random, spring, staticFile, useCurrentFrame} from 'remotion';
import {Big, Cam, f, Finish, GOLD, inOut, lerp, out, P, PAPER, Plate, RED, shake, Shot, Strip, T, V, Year} from './kit';
import {MAP} from './map';

const FONTS = `@font-face{font-family:Anton;src:url(${staticFile('font/Anton.ttf')})}@font-face{font-family:Oswald;src:url(${staticFile('font/Oswal.ttf')})}@font-face{font-family:Playfair;src:url(${staticFile('font/Playf.ttf')})}`;

/* ---------- 1. HOOK: one strip of film, three generations ---------- */
const Hook: React.FC = () => {
  const fr = useCurrentFrame();
  const H = 1750;
  const p = interpolate(fr, [0, 13, 21, 33, 64], [0, 0.03, 1, 2, 2.03], {easing: Easing.bezier(0.6, 0, 0.3, 1), extrapolateRight: 'clamp'});
  const pv = interpolate(fr - 1, [0, 13, 21, 33, 64], [0, 0.03, 1, 2, 2.03], {easing: Easing.bezier(0.6, 0, 0.3, 1), extrapolateRight: 'clamp', extrapolateLeft: 'clamp'});
  const v = Math.abs(p - pv);
  const sc = interpolate(fr, [0, 11, 33, 64], [1.75, 1.0, 0.98, 1.12], {easing: Easing.bezier(0.2, 0.9, 0.3, 1), extrapolateRight: 'clamp'});
  const s = shake(fr, fr < 9 ? 26 : 0);
  const cell = (i: number, c: React.ReactNode) => (
    <div key={i} style={{position: 'absolute', left: 116, width: 848, top: 85 + i * H, height: H - 60, overflow: 'hidden', borderRadius: 26}}>{c}</div>
  );
  return (
    <AbsoluteFill style={{background: '#070605', overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `translate(${s.x}px,${s.y}px) scale(${sc}) rotate(${lerp(fr, 0, 14, -4, 0)}deg)`, filter: v > 0.01 ? `blur(${Math.min(16, v * 130)}px)` : undefined}}>
        <div style={{position: 'absolute', inset: 0, transform: `translateY(${-p * H}px)`}}>
          <div style={{position: 'absolute', left: 0, right: 0, top: -400, height: H * 3 + 1200, background: '#0d0b08'}}>
            {Array.from({length: 52}, (_, i) => [20, 990].map((x) => <div key={x + '-' + i} style={{position: 'absolute', left: x, top: i * 125, width: 68, height: 78, borderRadius: 14, background: '#d8c9a8'}} />))}
          </div>
          {cell(0, <V src="hook" style={{filter: 'contrast(1.12) saturate(1.2)'}} />)}
          {cell(1, <div style={{display: 'flex', height: '100%'}}><P src="cl" style={{width: '50%'}} /><P src="cr" style={{width: '50%'}} /></div>)}
          {cell(2, <P src="nabi" style={{filter: 'sepia(.35) contrast(1.12)', transform: `scale(${1.05 + fr * 0.002})`}} />)}
        </div>
      </AbsoluteFill>
      {fr < 5 ? <AbsoluteFill style={{background: '#fff', opacity: lerp(fr, 0, 5, 0.3, 0)}} /> : null}
    </AbsoluteFill>
  );
};

/* ---------- 2. Split screen ---------- */
const Split: React.FC = () => {
  const fr = useCurrentFrame();
  const a = lerp(fr, 0, 12, -1100, 0), b = lerp(fr, 4, 16, 1100, 0);
  const tag = (t: string, d: number, st: React.CSSProperties) => {
    const k = spring({frame: fr - d, fps: 30, config: {damping: 13, stiffness: 170}});
    return <div style={{position: 'absolute', fontFamily: 'Anton', fontSize: 118, color: PAPER, background: RED, padding: '2px 34px 8px', transform: `scale(${k}) rotate(-3deg)`, ...st}}>{t}</div>;
  };
  return (
    <AbsoluteFill style={{background: '#080808'}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 954, overflow: 'hidden', transform: `translateX(${a}px)`}}><V src="tam_a" style={{transform: `scale(${1.05 + fr * 0.0016})`}} />{tag('ONASI', 9, {left: 56, bottom: 130})}</div>
      <div style={{position: 'absolute', left: 0, top: 966, width: 1080, height: 954, overflow: 'hidden', transform: `translateX(${b}px)`}}><V src="ota_a" style={{transform: `scale(${1.12 - fr * 0.0012})`, filter: 'brightness(1.15) contrast(1.05)'}} />{tag('OTASI', 13, {left: 56, bottom: 190})}</div>
      <div style={{position: 'absolute', top: 954, height: 12, left: 0, width: `${lerp(fr, 6, 20, 0, 100)}%`, background: GOLD}} />
    </AbsoluteFill>
  );
};

/* ---------- 3. Childhood: colour drains on "o'tmadi" ---------- */
const Childhood: React.FC = () => {
  const fr = useCurrentFrame();
  const hit = f(8.5 - 5.9);
  const g = lerp(fr, hit, hit + 8, 0, 1);
  const s = shake(fr, fr >= hit && fr < hit + 10 ? 34 * (1 - (fr - hit) / 10) : 0);
    return (
    <AbsoluteFill>
      <Cam dur={3.4} enter="iris" z={[1.03, 1.2]} y={[0, -40]}>
        <AbsoluteFill style={{transform: `translate(${s.x}px,${s.y}px)`, filter: `brightness(${1.22 - g * 0.5}) saturate(${1.25 - g * 1.25}) contrast(${1.05 + g * 0.2})`}}><V src="ray_a" /></AbsoluteFill>
      </Cam>
      <AbsoluteFill style={{background: 'linear-gradient(180deg,rgba(0,0,0,.72),transparent 34%)', opacity: lerp(fr, 30, 45, 0, 1)}} />
      <Big text="BOLALIGI" s={1.36} e={3.3} y={210} size={128} align="center" />
      <Big text="QUVONCHLI" s={1.92} e={3.3} y={355} size={214} color={GOLD} align="center" />
      <div style={{position: 'absolute', left: 90, top: 480, height: 22, width: lerp(fr, hit, hit + 5, 0, 900, Easing.linear), background: RED, transform: 'rotate(-3deg)', opacity: fr > 96 ? 0 : 1}} />
    </AbsoluteFill>
  );
};

/* ---------- 4. Date card ---------- */
const DateCard: React.FC = () => {
  const fr = useCurrentFrame();
  const n = f(2.05);
  const flip = Math.min(5, Math.floor(lerp(fr, 2, 24, 0, 5.99, Easing.linear)));
  const day = [11, 12, 13, 14, 15, 16][flip];
  const ph = fr < 24 ? ((fr - 2) % 3.67) / 3.67 : 1;
  const k = spring({frame: fr, fps: 30, config: {damping: 14, stiffness: 150}});
  const ex = lerp(fr, n - 7, n, 0, 1, Easing.in(Easing.cubic));
  return (
    <div style={{position: 'absolute', left: 240, top: 560, width: 600, height: 700, transform: `perspective(1600px) translateY(${(1 - k) * 900 - ex * 1500}px) rotateX(${(1 - k) * 40}deg) rotate(${-4 + k * 1}deg) scale(${1 + fr * 0.001})`, background: PAPER, borderRadius: 26, boxShadow: '0 50px 120px rgba(0,0,0,.65)', overflow: 'hidden'}}>
      <div style={{height: 170, background: RED, color: PAPER, fontFamily: 'Anton', fontSize: 100, lineHeight: '165px', textAlign: 'center', letterSpacing: 5}}>SENTABR</div>
      <div style={{height: 530, fontFamily: 'Anton', fontSize: 440, lineHeight: '520px', color: '#15110c', textAlign: 'center', transformOrigin: '50% 0', transform: `perspective(900px) rotateX(${(1 - ph) * -50}deg)`}}>{day}</div>
    </div>
  );
};

/* ---------- 5. Maps ---------- */
const MapView: React.FC<{mode: 'tash' | 'ru'}> = ({mode}) => {
  const fr = useCurrentFrame();
  const [tx, ty] = MAP.tash, [rx, ry] = MAP.rus;
  const t = lerp(fr, 0, mode === 'tash' ? 30 : 26, 0, 1, inOut);
  const cx = mode === 'tash' ? 640 + (tx - 640) * t : tx + (590 - tx) * t;
  const cy = mode === 'tash' ? -520 + (ty + 520) * t : ty + (-600 - ty) * t;
  const w = mode === 'tash' ? 640 - 540 * t : 170 + 370 * t;
  const h = (w * 1920) / 1080;
  const px = w / 1080;
  const arc = lerp(fr, 8, 26, 0, 1, inOut);
  const ping = (fr % 24) / 24;
  const pin = (x: number, y: number, d: number, c: string) => {
    const k = spring({frame: fr - d, fps: 30, config: {damping: 11, stiffness: 190}});
    return (
      <g transform={`translate(${x},${y}) scale(${px})`}>
        <circle r={30 + ping * 130} fill="none" stroke={c} strokeWidth={6} opacity={(1 - ping) * k} />
        <g transform={`translate(0,${(1 - k) * -500})`} opacity={k > 0.02 ? 1 : 0}><path d="M0 0C-30 -52 -62 -78 -62 -122A62 62 0 1 1 62 -122C62 -78 30 -52 0 0Z" fill={c} /><circle cy={-122} r={24} fill={PAPER} /></g>
      </g>
    );
  };
  const mx = (tx + rx) / 2 + 60, my = Math.min(ty, ry) - 70;
  return (
    <AbsoluteFill style={{background: '#0a1016', perspective: 1700}}>
      <AbsoluteFill style={{transform: `rotateX(${28 - t * 10}deg) scale(1.3)`}}>
        <svg viewBox={`${cx - w / 2} ${cy - h / 2} ${w} ${h}`} width={1080} height={1920} style={{overflow: 'visible'}}>
          {MAP.rest.map((d, i) => <path key={i} d={d} fill="#22343f" stroke="#48626f" strokeWidth={1.6 * px} />)}
          <path d={MAP.ru} fill={mode === 'ru' ? `rgba(226,58,46,${0.15 + 0.6 * lerp(fr, 18, 28, 0, 1)})` : '#22343f'} stroke={mode === 'ru' ? '#ff8a72' : '#48626f'} strokeWidth={2 * px} />
          <path d={MAP.uz} fill={GOLD} fillOpacity={0.88} stroke="#ffe3a3" strokeWidth={3 * px} />
          {mode === 'ru' ? <path d={`M${tx} ${ty}Q${mx} ${my} ${rx} ${ry}`} fill="none" stroke={PAPER} strokeWidth={9 * px} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - arc} /> : null}
          {pin(tx, ty, mode === 'tash' ? 14 : -20, RED)}
          {mode === 'ru' ? pin(rx, ry, 21, '#ff5a45') : null}
        </svg>
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'linear-gradient(180deg,rgba(6,10,14,.9),transparent 30%,transparent 74%,rgba(6,10,14,.95))'}} />
    </AbsoluteFill>
  );
};

/* ---------- Photo print on a dark desk ---------- */
const Print: React.FC<{src: string; w: number; h: number; from: [number, number]; to: [number, number]; r: number; d?: number; drift?: number; filter?: string}> = ({src, w, h, from, to, r, d = 0, drift = 0.0016, filter}) => {
  const fr = useCurrentFrame() - d;
  const k = spring({frame: fr, fps: 30, config: {damping: 17, stiffness: 140}});
  if (fr < 0) return null;
  return (
    <div style={{position: 'absolute', left: 540 - w / 2, top: 960 - h / 2, width: w, height: h, padding: 22, background: PAPER, boxSizing: 'border-box', boxShadow: '0 40px 110px rgba(0,0,0,.7)', transform: `translate(${from[0] + (to[0] - from[0]) * k}px,${from[1] + (to[1] - from[1]) * k}px) rotate(${r + (1 - k) * 26}deg) scale(${1 + fr * drift})`}}>
      <div style={{width: '100%', height: '100%', overflow: 'hidden'}}><P src={src} style={{filter, transform: `scale(${1.04 + fr * 0.0012})`}} /></div>
    </div>
  );
};
const Desk: React.FC<{src: string}> = ({src}) => {
  const fr = useCurrentFrame();
  return <AbsoluteFill style={{background: '#140806'}}><P src={src} style={{filter: 'blur(26px) brightness(.55) sepia(.45) saturate(1.3)', transform: `scale(${1.25 + fr * 0.003})`}} /></AbsoluteFill>;
};

/* ---------- 6. Title seal ---------- */
const Seal: React.FC = () => {
  const fr = useCurrentFrame();
  const k = spring({frame: fr, fps: 30, config: {damping: 12, stiffness: 160}});
  const sh = lerp(fr, 14, 40, -60, 160, Easing.linear);
  return (
    <div style={{position: 'absolute', left: 60, right: 60, top: 1210, height: 370, transform: `scale(${2 - k}) rotate(${(1 - k) * -10 - 2}deg)`, opacity: Math.min(1, k * 1.6), borderRadius: 22, overflow: 'hidden', background: `linear-gradient(110deg,#a86f16,${GOLD} 40%,#ffe9ae 52%,${GOLD} 62%,#a86f16)`, color: '#1b1206', textAlign: 'center', fontFamily: 'Anton', boxShadow: '0 30px 90px rgba(0,0,0,.6)'}}>
      <div style={{position: 'absolute', inset: 14, border: '5px solid #1b1206', borderRadius: 14}} />
      <div style={{fontSize: 84, marginTop: 42, lineHeight: 1.2}}>XIZMAT KO‘RSATGAN</div>
      <div style={{fontSize: 146, lineHeight: 1.12, letterSpacing: 6}}>ARTIST</div>
      <div style={{position: 'absolute', top: -50, bottom: -50, left: `${sh}%`, width: 120, background: 'rgba(255,255,255,.65)', transform: 'rotate(18deg)', filter: 'blur(16px)'}} />
    </div>
  );
};

/* ---------- 7. The couple photograph tears ---------- */
const Tear: React.FC = () => {
  const fr = useCurrentFrame();
  const h0 = f(33.92 - 32.25);
  const k = lerp(fr, h0, h0 + 26, 0, 1, Easing.bezier(0.3, 0, 0.2, 1));
  const s = shake(fr, fr >= h0 && fr < h0 + 9 ? 30 : 0);
  const lit = fr >= h0 && fr < h0 + 16 ? 0.35 + random('l' + Math.floor(fr / 2)) * 0.65 : 0;
  const edge = Array.from({length: 27}, (_, i) => ({y: (i / 26) * 100, x: 50 + (random('e' + i) - 0.5) * 7}));
  const L = `polygon(0 0,${edge.map((p) => `${p.x}% ${p.y}%`).join(',')},0 100%)`;
  const R = `polygon(100% 0,${edge.map((p) => `${p.x}% ${p.y}%`).join(',')},100% 100%)`;
  const both = (
    <div style={{position: 'absolute', inset: 0, padding: 26, background: PAPER, display: 'flex', boxSizing: 'border-box'}}>
      <P src="cl" style={{width: '50%'}} /><P src="cr" style={{width: '50%'}} />
    </div>
  );
  const z = 1 + fr * 0.0022;
  return (
    <AbsoluteFill style={{background: '#07080c'}}>
      <AbsoluteFill style={{opacity: 0.35 + lit * 0.65}}><V src="light" trim={8} style={{filter: 'saturate(.6)'}} /></AbsoluteFill>
      <AbsoluteFill style={{transform: `translate(${s.x}px,${s.y}px) scale(${z})`}}>
        <div style={{position: 'absolute', left: 70, top: 510, width: 940, height: 860, clipPath: L, transform: `translate(${-k * 60}px,${k * 14}px) rotate(${-k * 7}deg)`, transformOrigin: '20% 100%'}}>{both}</div>
        <div style={{position: 'absolute', left: 70, top: 510, width: 940, height: 860, clipPath: R, transform: `translate(${k * 130}px,${k * k * 1250}px) rotate(${k * 34}deg)`, transformOrigin: '80% 100%', filter: `grayscale(${k}) brightness(${1 - k * 0.45})`}}>{both}</div>
      </AbsoluteFill>
      <AbsoluteFill style={{background: '#dfe6ff', opacity: fr >= h0 && fr < h0 + 5 ? lerp(fr, h0, h0 + 5, 0.9, 0) : 0}} />
    </AbsoluteFill>
  );
};

/* ---------- 8. In memoriam ---------- */
const Memorial: React.FC = () => {
  const fr = useCurrentFrame();
  const o = lerp(fr, 0, 12, 0, 1);
  return (
    <AbsoluteFill style={{background: '#050505'}}>
      <AbsoluteFill style={{mixBlendMode: 'lighten', transform: 'translate(-215px,860px) scale(.8)', WebkitMaskImage: 'radial-gradient(420px 900px at 70% 40%,#000 60%,transparent)'}}><V src="cand" /></AbsoluteFill>
      <div style={{position: 'absolute', left: 230, top: 250, width: 620, height: 800, overflow: 'hidden', opacity: o, transform: `scale(${1 + fr * 0.0016})`, WebkitMaskImage: 'radial-gradient(330px 430px at 50% 46%,#000 62%,transparent)'}}><P src="cr" style={{filter: 'grayscale(1) contrast(1.12) brightness(.92)'}} /></div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 1060, textAlign: 'center', fontFamily: 'Playfair', color: PAPER, fontSize: 92, letterSpacing: lerp(fr, 3, 38, 26, 5), opacity: lerp(fr, 3, 16, 0, 1), textShadow: '0 4px 24px #000'}}>1952 – 1985</div>
    </AbsoluteFill>
  );
};

/* ---------- 9. Six ---------- */
const Six: React.FC = () => {
  const fr = useCurrentFrame() - f(43.25 - 41.4);
  if (fr < 0) return null;
  const k = spring({frame: fr, fps: 30, config: {damping: 13, stiffness: 150}});
  return (
    <div style={{position: 'absolute', left: 60, top: 260, transform: `scale(${2.4 - 1.4 * k})`, opacity: Math.min(1, k * 2), transformOrigin: '30% 50%', fontFamily: 'Anton', filter: 'drop-shadow(0 12px 50px rgba(0,0,0,.7))', display: 'flex', alignItems: 'flex-end'}}>
      <div style={{fontSize: 700, lineHeight: 1, color: GOLD, height: 740}}>6</div>
      <div style={{fontSize: 190, color: PAPER, lineHeight: 1, marginLeft: 34, paddingBottom: 40}}>YOSH</div>
    </div>
  );
};

/* ---------- 10. University plate with highlight ---------- */
const Plaque: React.FC = () => {
  const fr = useCurrentFrame();
  const k = lerp(fr, 5, 22, 0, 1);
  return (
    <AbsoluteFill style={{background: '#0c0f12'}}>
      <AbsoluteFill style={{opacity: 0.32, filter: 'blur(14px)'}}><V src="uni_a" trim={12} /></AbsoluteFill>
      <div style={{position: 'absolute', left: 0, top: 640, width: 1080, height: 590, transform: `scale(${1.02 + fr * 0.003})`, boxShadow: '0 40px 120px #000'}}>
        <V src="uni_b" />
        <svg viewBox="0 0 1080 590" style={{position: 'absolute', inset: 0}}><rect x={128} y={146} width={892} height={160} rx={16} fill="none" stroke={RED} strokeWidth={13} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - k} /></svg>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 11. 1999 cover ---------- */
const Cover: React.FC = () => {
  const fr = useCurrentFrame();
  const k = spring({frame: fr, fps: 30, config: {damping: 16, stiffness: 110}});
  return (
    <AbsoluteFill style={{background: 'radial-gradient(900px 1200px at 50% 38%,#b98a4a,#2a1609 80%)'}}>
      <div style={{position: 'absolute', left: 190, top: 210, width: 700, height: 933, perspective: 1600}}>
        <div style={{width: '100%', height: '100%', transform: `rotateY(${(1 - k) * 100 - 9 + fr * 0.22}deg) scale(${0.96 + fr * 0.0012})`, borderRadius: 16, overflow: 'hidden', boxShadow: '-30px 50px 110px rgba(0,0,0,.65)'}}><P src="cass" /><div style={{position: 'absolute', inset: 0, background: `linear-gradient(115deg,transparent ${fr * 2 - 20}%,rgba(255,255,255,.45) ${fr * 2 - 8}%,transparent ${fr * 2 + 6}%)`}} /></div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 12. Nihol medal (original stylised drawing) ---------- */
const Medal: React.FC = () => {
  const fr = useCurrentFrame();
  const k = spring({frame: fr, fps: 30, config: {damping: 14, stiffness: 90}});
  const leaf = lerp(fr, 10, 30, 0, 1);
  const rays = Array.from({length: 24}, (_, i) => <path key={i} d="M0 0L-26 -900L26 -900Z" transform={`rotate(${i * 15 + fr * 0.5})`} fill={GOLD} opacity={0.13} />);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: 'rgba(12,2,2,.62)', opacity: k}} />
      <svg viewBox="-540 -800 1080 1920" style={{position: 'absolute', inset: 0}}>
        <defs>
          <linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#fff0bd" /><stop offset=".45" stopColor={GOLD} /><stop offset="1" stopColor="#8d5a0c" /></linearGradient>
          <linearGradient id="h" x1="1" y1="1" x2="0" y2="0"><stop offset="0" stopColor="#ffe9a8" /><stop offset="1" stopColor="#9a6412" /></linearGradient>
        </defs>
        <g opacity={k}>{rays}</g>
        <g transform={`scale(${Math.cos((1 - k) * 9) * (0.8 + 0.2 * k)},${0.8 + 0.2 * k})`}>
          <circle r={300} fill="url(#g)" /><circle r={262} fill="url(#h)" /><circle r={246} fill="#7d4e0a" /><circle r={240} fill="url(#g)" />
          {Array.from({length: 40}, (_, i) => <circle key={i} r={6} cx={281 * Math.cos((i * Math.PI) / 20)} cy={281 * Math.sin((i * Math.PI) / 20)} fill="#7d4e0a" />)}
          <g fill="#6b3f05" transform="translate(0,30)">
            <path d="M-9 150C-14 60 -10 0 0 -60C10 0 14 60 9 150Z" />
            <path transform={`scale(${leaf})`} d="M0 -40C-30 -150 -120 -180 -170 -170C-160 -90 -90 -40 0 -40Z" />
            <path transform={`scale(${leaf})`} d="M0 -70C20 -180 100 -220 160 -214C156 -130 90 -72 0 -70Z" />
            <path transform={`translate(0,60) scale(${leaf})`} d="M0 0C40 -60 100 -66 136 -52C112 -4 56 14 0 0Z" />
          </g>
        </g>
      </svg>
    </AbsoluteFill>
  );
};

/* ---------- 13. 2005 → 2011 ---------- */
const YEARS: [number, string, number, number][] = [
  [2005, 'y05', 62.92, 63.26], [2006, 'y06', 63.26, 63.6], [2007, 'y07', 63.6, 63.94], [2008, 'y08', 63.94, 64.24], [2009, 'y09', 64.24, 64.54], [2010, 'y10', 64.54, 64.86], [2011, 'y11', 64.86, 66.8],
];
const Era: React.FC = () => {
  const fr = useCurrentFrame() + f(62.92);
  const t = fr / 30;
  const cur = [...YEARS].reverse().find((y) => t >= y[2] - 0.001) ?? YEARS[0];
  const loc = fr - f(cur[2]);
  const pr = interpolate(t, [62.92, 63.26, 63.6, 63.94, 64.24, 64.54, 64.86], [0, 1 / 6, 2 / 6, 3 / 6, 4 / 6, 5 / 6, 1], {extrapolateRight: 'clamp'});
  const o = lerp(fr, f(66.55), f(66.8), 1, 0, Easing.linear);
  return (
    <>
      {YEARS.map(([y, src, s, e], i) => <T key={y} s={s - 62.92} e={e - 62.92 + 0.1}><Cam dur={Math.max(0.5, e - s)} enter={i === 0 ? 'flash' : i % 2 ? 'punch' : 'flash'} z={[1.05, 1.16]} filter="contrast(1.08) saturate(1.15)"><V src={src} /></Cam></T>)}
      <AbsoluteFill style={{background: 'linear-gradient(180deg,transparent 52%,rgba(4,4,8,.9) 80%)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 1090, textAlign: 'center', fontFamily: 'Anton', fontSize: 400, lineHeight: 1.1, color: cur[0] === 2005 || cur[0] === 2011 ? GOLD : PAPER, transform: `scale(${lerp(loc, 0, 7, 1.28, 1)})`, opacity: o, filter: 'drop-shadow(0 10px 40px rgba(0,0,0,.7))'}}>{cur[0]}</div>
      <div style={{position: 'absolute', left: 100, right: 100, top: 1570, height: 14, borderRadius: 7, background: 'rgba(245,239,227,.28)', opacity: o}}>
        <div style={{height: '100%', width: `${pr * 100}%`, background: RED, borderRadius: 7}} />
        {[0, 1, 2, 3, 4, 5, 6].map((i) => <div key={i} style={{position: 'absolute', left: `${(i / 6) * 100}%`, top: -13, width: 40, height: 40, marginLeft: -20, borderRadius: 20, background: pr >= i / 6 - 0.02 ? GOLD : '#6b665e', border: '6px solid #0b0a0c', boxSizing: 'border-box'}} />)}
      </div>
    </>
  );
};

/* ---------- 14. Mystery eyes ---------- */
const Eyes: React.FC = () => {
  const fr = useCurrentFrame();
  const h = lerp(fr, 0, 22, 45, 330, inOut);
  return (
    <AbsoluteFill style={{background: '#030305'}}>
      <div style={{position: 'absolute', left: 0, right: 0, top: 860 - h, height: h * 2, overflow: 'hidden'}}>
        <div style={{position: 'absolute', left: 0, top: h - 330, width: 1080, height: 660, transform: `scale(${1.1 + fr * 0.0035})`, filter: 'contrast(1.2) brightness(.92) saturate(.85)'}}><P src="eyes" /></div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 15. Camera flashes ---------- */
const Flashes: React.FC = () => {
  const fr = useCurrentFrame();
  return <>{[3, 11, 16, 27, 33].map((d, i) => {
    const k = fr - d;
    if (k < 0 || k > 7) return null;
    return <AbsoluteFill key={d} style={{mixBlendMode: 'screen', opacity: 1 - k / 7, background: `radial-gradient(620px 620px at ${[12, 88, 25, 80, 50][i]}% ${[22, 34, 62, 14, 80][i]}%, #fff, rgba(190,215,255,.55) 32%, transparent 72%)`}} />;
  })}</>;
};

/* ---------- 16. The portrait on the surgeon's wall (illustrated scene) ---------- */
const Wall: React.FC = () => {
  const fr = useCurrentFrame();
  const hang = f(74.45 - 73.2);
  const k = spring({frame: fr - 6, fps: 30, config: {damping: 15, stiffness: 90}});
  const sw = fr > hang - 14 ? 9 * Math.exp(-(fr - hang + 14) / 17) * Math.cos((fr - hang + 14) / 3.4) : 9;
  const z = lerp(fr, 0, 86, 0.86, 1.36, inOut);
  const side = (x: number, y: number, w: number, h: number, c: React.ReactNode) => <div style={{position: 'absolute', left: x, top: y, width: w, height: h, background: '#241a12', padding: 14, boxSizing: 'border-box', boxShadow: '0 18px 40px rgba(0,0,0,.5)'}}><div style={{background: '#d9d4c6', width: '100%', height: '100%', overflow: 'hidden', padding: 14, boxSizing: 'border-box'}}>{c}</div></div>;
  const lines = (n: number) => Array.from({length: n}, (_, i) => <div key={i} style={{height: 7, margin: '14px auto', width: `${50 + random('w' + i) * 44}%`, background: '#8f897b'}} />);
  return (
    <AbsoluteFill style={{background: '#0d1a1c', overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `scale(${z}) translateY(${lerp(fr, 0, 86, 0, 30, inOut)}px)`}}>
        <div style={{position: 'absolute', inset: -300, background: 'radial-gradient(780px 900px at 50% 44%,#5f8f8d,#234547 52%,#0c1a1c 88%)'}} />
        <div style={{position: 'absolute', left: -300, right: -300, top: 1500, height: 900, background: 'linear-gradient(180deg,#5b3d25,#22150c)'}} /><div style={{position: 'absolute', left: -300, right: -300, top: 1488, height: 22, background: '#cbbd9f'}} />
        {side(-70, 470, 230, 300, lines(9))}{side(-40, 850, 210, 260, <svg viewBox="0 0 100 130"><path d="M50 25v80M10 65h80" stroke="#2f8f6b" strokeWidth={26} /></svg>)}{side(925, 430, 230, 300, lines(9))}{side(905, 820, 250, 210, lines(5))}
        <div style={{position: 'absolute', left: 230, top: 330, width: 620, height: 830, transformOrigin: '50% -8%', transform: `translateY(${(1 - k) * -1300}px) rotate(${sw}deg)`}}>
          <svg viewBox="0 0 620 90" style={{position: 'absolute', top: -84, left: 0, width: 620}}><path d="M80 90L310 12L540 90" fill="none" stroke="#1d1712" strokeWidth={5} /></svg>
          <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(135deg,#c89a4c,#6f4716 45%,#d8ae63 60%,#5b390f)', boxShadow: '0 50px 80px rgba(0,0,0,.6)', padding: 34, boxSizing: 'border-box'}}>
            <div style={{width: '100%', height: '100%', background: '#f3ecdc', padding: 34, boxSizing: 'border-box'}}><div style={{width: '100%', height: '100%', overflow: 'hidden'}}><P src="wall" /></div></div>
            <div style={{position: 'absolute', inset: 34, background: `linear-gradient(118deg,transparent ${10 + fr * 0.8}%,rgba(255,255,255,.3) ${20 + fr * 0.8}%,transparent ${31 + fr * 0.8}%)`}} />
          </div>
        </div>
        <div style={{position: 'absolute', left: 529, top: 252, width: 24, height: 24, borderRadius: 12, background: '#e8d9b0', boxShadow: '0 6px 8px #0008'}} />
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'linear-gradient(180deg,rgba(255,240,200,.2),transparent 45%)', clipPath: 'polygon(38% 0,62% 0,100% 78%,0 78%)', filter: 'blur(26px)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 1560, textAlign: 'center', fontFamily: 'Oswald', fontSize: 42, color: PAPER, opacity: 0.85}}>Tasviriy sahna</div>
    </AbsoluteFill>
  );
};

/* ---------- 17. Songs ---------- */
const SONGS: [string, string][] = [['m1', 'Ayt nega'], ['m2', 'So‘naman'], ['m3', 'Unutaman'], ['m4', 'Doimo']];
const Songs: React.FC = () => {
  const fr = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: 'radial-gradient(900px 1300px at 50% 45%,#5b1414,#0b0507 85%)'}}>
      {SONGS.map(([src, name], i) => {
        const k = spring({frame: fr - 1 - i * 5, fps: 30, config: {damping: 14, stiffness: 150}});
        const active = Math.floor(fr / 13) % 4 === i && fr > 42;
        return (
          <div key={src} style={{position: 'absolute', left: 40 + (i % 2) * 510, top: 270 + Math.floor(i / 2) * 690, width: 490, height: 660, borderRadius: 30, overflow: 'hidden', background: '#000', transform: `translateY(${(1 - k) * 1300}px) rotate(${(1 - k) * (i % 2 ? 14 : -14)}deg) scale(${active ? 1.03 : 1})`, boxShadow: active ? `0 0 0 9px ${GOLD}` : '0 24px 60px #000a'}}>
            <V src={src} style={{filter: 'contrast(1.06) saturate(1.12)'}} />
            <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg,transparent 55%,rgba(0,0,0,.88))'}} />
            <div style={{position: 'absolute', left: 30, bottom: 34, fontFamily: 'Anton', fontSize: 68, color: PAPER}}>{name}</div>
            <div style={{position: 'absolute', right: 28, bottom: 48, display: 'flex', gap: 7, alignItems: 'flex-end', height: 56}}>{[0, 1, 2, 3].map((b) => <div key={b} style={{width: 11, borderRadius: 4, background: GOLD, height: 12 + 42 * Math.abs(Math.sin(fr * 0.27 + b * 1.7 + i))}} />)}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

/* ---------- 18. Comment box ---------- */
const Comment: React.FC = () => {
  const fr = useCurrentFrame();
  const k = spring({frame: fr - 1, fps: 30, config: {damping: 14, stiffness: 150}});
  const txt = 'Men tinglaydigan qo‘shiq…';
  const n = Math.floor(lerp(fr, 7, 27, 0, txt.length, Easing.linear));
  const press = fr > 29 && fr < 34 ? 0.86 : 1;
  return (
    <>
      <AbsoluteFill style={{background: 'linear-gradient(180deg,transparent 45%,rgba(0,0,0,.8))'}} />
      <div style={{position: 'absolute', left: 50, top: 1310, width: 980, height: 170, borderRadius: 85, background: PAPER, transform: `translateY(${(1 - k) * 700}px)`, boxShadow: '0 30px 90px #000a', display: 'flex', alignItems: 'center'}}>
        <div style={{flex: 1, paddingLeft: 60, fontFamily: 'Oswald', fontSize: 58, color: '#17120d'}}>{txt.slice(0, n)}<span style={{opacity: Math.floor(fr / 6) % 2 ? 0.1 : 1, color: RED}}>|</span></div>
        <div style={{width: 130, height: 130, borderRadius: 65, background: RED, marginRight: 20, transform: `scale(${press})`, display: 'grid', placeItems: 'center'}}><svg width={66} height={66} viewBox="0 0 24 24"><path d="M12 21V4M5 11l7-7 7 7" stroke={PAPER} strokeWidth={3.4} fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg></div>
      </div>
    </>
  );
};

/* ================= EDIT ================= */
export const Film: React.FC = () => (
  <AbsoluteFill style={{background: '#000'}}>
    <style>{FONTS}</style>
    <Audio src={staticFile('mix.wav')} />

    <T s={0} e={2.25}><Hook /></T>
    <Big text="RAYHON" s={0} e={0.55} y={1230} size={300} align="center" step={0.5} />
    <T s={2.15} e={2.8}><Strip><Cam dur={0.65} enter="punch" z={[1.02, 1.1]}><V src="hor" trim={8} /></Cam></Strip></T>
    <T s={2.75} e={3.4}><Strip><Cam dur={0.65} enter="cut" z={[1.15, 1.05]}><V src="toh" /></Cam></Strip></T>
    <T s={3.35} e={4.4}><Strip><Cam dur={0.95} enter="cut" z={[1.02, 1.14]}><V src="zuh" /></Cam></Strip></T>
    <Big text="O‘ZBEK" s={1.12} e={4.2} y={1230} size={210} align="center" />
    <Big text="KINOSI" s={1.5} e={4.2} y={1440} size={210} color={GOLD} align="center" />

    <T s={4.2} e={6.45}><Split /></T>
    <Big text="AKTYORLAR" s={4.92} e={5.85} y={865} size={168} align="center" color={GOLD} step={0.6} />
    <T s={5.9} e={9.4}><Childhood /></T>

    <Shot s={9.2} e={10.7} src="tash_a" enter="whipU" z={[1.25, 1.06]} filter="sepia(.25) contrast(1.05)" />
    <Year to={1978} s={9.62} e={10.95} y={660} roll={13} />
    <Shot s={10.7} e={12.9} src="tash_b" enter="flash" z={[1.05, 1.16]} filter="sepia(.25) brightness(1.06) blur(3px)" />
    <T s={10.85} e={12.95}><DateCard /></T>
    <T s={12.9} e={14.55}><MapView mode="tash" /></T>
    <Big text="TOSHKENT" s={13.3} e={14.4} y={1240} size={220} align="center" />
    <T s={14.4} e={16.05}><Desk src="mch" /><Print src="mch" w={990} h={1010} from={[0, 1500]} to={[0, -60]} r={-4} /></T>

    <Shot s={15.85} e={17.95} src="tam_b" enter="whipL" z={[1.04, 1.13]} filter="brightness(1.08) saturate(1.12)" />
    <Plate s={16.15} e={17.9} role="Onasi" a="TAMARA" b="SHOKIROVA" />
    <Shot s={17.95} e={20.3} src="tam_c" enter="whipR" z={[1.18, 1.05]} filter="brightness(1.45) contrast(1.05)" />
    <T s={18.65} e={20.35}><Seal /></T>
    <T s={20.3} e={21.85}><Desk src="mom1" />
      <Print src="mom2" w={700} h={860} from={[-1200, 200]} to={[-120, -330]} r={-8} />
      <Print src="mom3" w={700} h={860} from={[1200, 0]} to={[130, 60]} r={7} d={8} />
      <Print src="mom1" w={780} h={960} from={[0, 1700]} to={[0, 40]} r={-2} d={17} />
    </T>

    <Shot s={21.65} e={23.45} src="ota_b" enter="whipU" z={[1.04, 1.14]} filter="contrast(1.12) brightness(.92)" />
    <Plate s={21.9} e={23.45} role="Otasi" a="OTABEK" b="G‘ANIYEV" />
    <Shot s={23.45} e={24.95} src="ota_c" enter="punch" z={[1.05, 1.16]} filter="contrast(1.12) brightness(.92)" />
    <Big text="AKTYOR" s={24.02} e={24.9} y={1330} size={260} align="center" color={GOLD} />

    <T s={24.95} e={26.2}><Cam dur={1.25} enter="whipL" z={[1.06, 1.18]} filter="sepia(.35) contrast(1.1)"><P src="nabi" /></Cam></T>
    <T s={26.15} e={27.4}><Cam dur={1.2} enter="flash" z={[1.05, 1.15]} filter="sepia(.35) contrast(1.05)"><P src="nabiold" /></Cam></T>
    <Plate s={25.4} e={27.2} role="Katta bobosi" a="NABI" b="G‘ANIYEV" />
    <Shot s={27.2} e={29.2} src="proj" enter="punch" z={[1.05, 1.25]} filter="brightness(1.7) contrast(1.05)" />
    <Big text="O‘ZBEK" s={27.3} e={29.15} y={1080} size={230} />
    <Big text="KINOSI" s={27.88} e={29.15} y={1310} size={230} color={GOLD} />
    <T s={29.2} e={30.7}><Strip><Cam dur={1.5} enter="cut" z={[1.02, 1.12]}><V src="hor2" /></Cam></Strip></T>
    <T s={30.6} e={32.45}><Strip><Cam dur={1.7} enter="flash" z={[1.12, 1.02]}><V src="zuh2" /></Cam></Strip></T>
    <T s={29.2} e={32.45}><div style={{position: 'absolute', left: 0, right: 0, top: 1160, height: 475, background: 'linear-gradient(180deg,transparent,rgba(8,6,4,.88) 62%)'}} /></T>
    <Big text="«TOHIR VA ZUHRA»" s={29.4} e={32.2} y={1385} size={118} align="center" step={0.6} />
    <Big text="1945" s={29.8} e={32.2} y={1520} size={118} align="center" color={GOLD} />

    <T s={32.25} e={35.1}><Tear /></T>

    <Shot s={34.95} e={36.4} src="ota_d" enter="iris" z={[1.04, 1.14]} filter="brightness(1.15)" />
    <Shot s={36.4} e={37.35} src="ota_e" enter="whipL" z={[1.05, 1.13]} filter="contrast(1.12) brightness(.9)" />
    <Shot s={37.35} e={38.45} src="ota_f" enter="whipL" z={[1.04, 1.16]} filter="contrast(1.12) brightness(.88)" />
    <Big text="ENG YAXSHI" s={36.04} e={38.3} y={1270} size={170} />
    <Big text="ROLLARI" s={36.7} e={38.3} y={1440} size={170} color={GOLD} />
    <Shot s={38.45} e={40.1} src="rain" enter="flash" z={[1.2, 1.05]} filter="grayscale(.7) brightness(.62) contrast(1.25)" />
    <T s={40.1} e={41.6}><Memorial /></T>

    <T s={41.4} e={44.8}><Cam dur={3.3} enter="iris" z={[1.04, 1.2]} x={[0, -30]} filter="brightness(1.55) saturate(1.1)"><V src="ray_c" /></Cam><Six /></T>

    <T s={44.65} e={45.45}><Cam dur={0.7} enter="punch" z={[1.05, 1.2]}><AbsoluteFill style={{background: '#2a1a0c'}}><P src="oyi" style={{objectPosition: '32% 0'}} /></AbsoluteFill></Cam></T>
    <T s={45.3} e={46.1}><Cam dur={0.65} enter="punch" z={[1.05, 1.2]}><P src="bw" style={{position: 'absolute', filter: 'blur(30px) brightness(.5)', transform: 'scale(1.2)'}} /><div style={{position: 'absolute', top: 285, width: 1080, height: 1350}}><P src="bw" /></div></Cam></T>
    <Shot s={45.95} e={47.15} src="doimo" enter="punch" z={[1.08, 1.2]} filter="brightness(1.08)" />
    <Big text="O‘Z YO‘LI" s={46.0} e={47.1} y={1290} size={230} align="center" color={GOLD} />

    <Shot s={47.15} e={48.25} src="uni_a" enter="whipD" z={[1.3, 1.06]} filter="contrast(1.05)" />
    <T s={48.25} e={49.35}><Plaque /></T>
    <Shot s={49.25} e={50.4} src="uni_c" enter="whipL" z={[1.05, 1.16]} />
    <Shot s={50.4} e={52.1} src="uni_d" enter="whipL" z={[1.18, 1.06]} filter="contrast(1.05)" />
    <Big text="INGLIZ" s={49.3} e={52.0} y={1180} size={200} step={0.7} />
    <Big text="FILOLOGIYASI" s={49.92} e={52.0} y={1385} size={180} color={GOLD} step={0.6} />

    <T s={52.1} e={54.35}><Cover /></T>
    <Year to={1999} s={52.3} e={54.2} y={1165} size={400} roll={20} />
    <Shot s={54.15} e={56.6} src="s99" enter="iris" z={[1.0, 1.32]} y={[0, 90]} filter="contrast(1.06)" />
    <Big text="ILK QADAM" s={55.1} e={56.5} y={1310} size={236} align="center" />

    <Shot s={56.6} e={60.7} src="s02" enter="flash" z={[1.04, 1.2]} filter="contrast(1.06)" />
    <Year to={2002} s={56.7} e={58.35} y={1080} size={440} roll={17} color={GOLD} />
    <T s={58.35} e={60.75}><Medal /></T>
    <Big text="«NIHOL»" s={58.42} e={60.6} y={1150} size={270} align="center" color={GOLD} />
    <Big text="MUKOFOTI" s={58.98} e={60.6} y={1420} size={150} align="center" />

    <Shot s={60.62} e={61.45} src="g1" enter="flash" z={[1.05, 1.18]} filter="contrast(1.08) saturate(1.1)" />
    <Shot s={61.45} e={62.2} src="g2" enter="whipR" z={[1.05, 1.16]} filter="contrast(1.05) saturate(1.1)" />
    <Shot s={62.2} e={62.95} src="g3" enter="whipL" z={[1.05, 1.22]} filter="brightness(1.3)" />
    <Big text="ENG GULLAGAN" s={61.5} e={62.9} y={1220} size={172} align="center" step={0.6} />
    <Big text="DAVRI" s={62.3} e={62.9} y={1400} size={220} align="center" color={GOLD} />
    <T s={62.92} e={66.95}><Era /></T>

    <T s={66.8} e={69.5}><Eyes /></T>
    <Big text="ENG" s={67.05} e={69.35} y={300} size={130} align="center" />
    <Big text="HAYRATLANARLISI" s={67.3} e={69.35} y={1330} size={128} align="center" color={GOLD} step={0.7} />

    <T s={69.4} e={71.0}><Cam dur={1.4} enter="flash" z={[1.05, 1.13]}><V src="intv" trim={20} /></Cam><Flashes /></T>
    <T s={70.8} e={72.05}><MapView mode="ru" /></T>
    <Big text="ROSSIYA" s={71.05} e={71.95} y={250} size={240} align="center" />
    <Shot s={71.9} e={73.25} src="surg" enter="whipU" z={[1.05, 1.16]} filter="contrast(1.05)" />
    <Big text="JARROH" s={72.0} e={73.15} y={1330} size={270} align="center" />
    <T s={73.2} e={76.15}><Wall /></T>
    <Shot s={76.0} e={77.75} src="intv2" trim={10} enter="punch" z={[1.12, 1.04]} />
    <Shot s={77.75} e={79.3} src="smile" enter="flash" z={[1.05, 1.2]} filter="brightness(1.05)" />
    <Big text="HAYRATDA" s={78.0} e={79.2} y={1300} size={240} align="center" color={GOLD} />

    <T s={79.2} e={82.85}><Songs /></T>
    <Shot s={82.7} e={84} src="endc" enter="punch" z={[1.04, 1.12]} filter="contrast(1.1) saturate(1.15)" />
    <T s={82.8} e={84}><Comment /></T>

    <Finish leaks={[4.2, 10.7, 15.85, 21.65, 26.15, 47.15, 52.1, 56.6, 60.62, 62.92, 69.4, 77.75]} />
  </AbsoluteFill>
);
