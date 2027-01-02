import React from 'react';
import {AbsoluteFill, Easing, Sequence, interpolate, random, staticFile, Img, useCurrentFrame} from 'remotion';
import {Clip, GOLD, INK, Matte, PAPER, RED, Slam, Tag, camera, cl, ease, easeIn, f, pop} from './fx';

type P = {len: number};
const CH = '#F3F1E4';
const at0 = (start: number) => (t: number) => f(t) - f(start);
const ip = (x: number, a: number, b: number, c = 0, d = 1, e: (n: number) => number = ease) => interpolate(x, [a, b], [c, d], {...cl, easing: e});
const Cav: React.CSSProperties = {fontFamily: 'Caveat', fontWeight: 700};
const Mon: React.CSSProperties = {fontFamily: 'Montserrat', fontWeight: 900};
const Ant: React.CSSProperties = {fontFamily: 'Anton'};
const NOTE = 'M14 2 L34 -3 L34 24 A7 5.5 0 1 1 30 19.5 L30 6 L18 9 L18 29 A7 5.5 0 1 1 14 24.5Z';
export const Note: React.FC<{s?: number; c?: string}> = ({s = 80, c = GOLD}) => <svg viewBox="-2 -6 40 44" width={s} style={{display: 'block'}}><path d={NOTE} fill={c} /></svg>;
/** Uchib chiqadigan notalar */
export const Notes: React.FC<{at: number; x?: number; y?: number; n?: number; c?: string; life?: number; r?: number}> = ({at, x = 540, y = 900, n = 12, c = GOLD, life = 34, r = 760}) => {
  const fr = useCurrentFrame() - at;
  if (fr < 0) return null;
  return <>{Array.from({length: n}, (_, i) => {
    const t = (fr - i * 1.2) / life; if (t <= 0 || t >= 1) return null;
    const a = -Math.PI * (0.08 + 0.84 * random(`n${i}${at}`)); const d = ease(t) * r * (0.55 + random(`m${i}`) * 0.6);
    return <div key={i} style={{position: 'absolute', left: x + Math.cos(a) * d - 40, top: y + Math.sin(a) * d * 1.05 + t * t * 120 - 40, opacity: Math.min(1, (1 - t) * 2.2), transform: `rotate(${(random(`r${i}`) - 0.5) * 50 + Math.sin(fr / 5 + i) * 14}deg)`}}><Note s={50 + random(`s${i}`) * 90} c={i % 3 ? c : '#fff'} /></div>;
  })}</>;
};
/** Chapdan yoziladigan qo‘lyozma */
export const Hand: React.FC<{t: string; at: number; dur?: number; x: number; y: number; size: number; c?: string; rot?: number; style?: React.CSSProperties}> = ({t, at, dur = 9, x, y, size, c = CH, rot = 0, style}) => {
  const k = ip(useCurrentFrame(), at, at + dur, 0, 1, Easing.linear);
  return k <= 0 ? null : <div style={{...Cav, position: 'absolute', left: x, top: y, fontSize: size, color: c, lineHeight: 1, whiteSpace: 'nowrap', transform: `rotate(${rot}deg)`, transformOrigin: 'left', padding: '0 20px 12px 0', clipPath: `inset(-20% ${(1 - k) * 100}% -20% 0)`, ...style}}>{t}</div>;
};
const Draw: React.FC<{d: string; k: number; c?: string; w?: number; fill?: string}> = ({d, k, c = CH, w = 9, fill = 'none'}) => k <= 0 ? null : <path d={d} fill={fill} stroke={c} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={`${k} 2`} />;
const Svg: React.FC<{children: React.ReactNode; style?: React.CSSProperties}> = ({children, style}) => <svg viewBox="0 0 1080 1920" style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, overflow: 'visible', ...style}}>{children}</svg>;
export const Board: React.FC<{children?: React.ReactNode}> = ({children}) => (
  <AbsoluteFill style={{background: 'radial-gradient(90% 60% at 50% 38%, #2f6a50 0%, #1c4636 48%, #0c231b 100%)'}}>
    <Svg style={{opacity: 0.5}}>{Array.from({length: 26}, (_, i) => <path key={i} d={`M${random(`a${i}`) * 1080} ${random(`b${i}`) * 1700} q${200 + random(`c${i}`) * 300} ${-60 + random(`d${i}`) * 120} ${420} ${-40 + random(`e${i}`) * 90}`} stroke="#fff" strokeWidth={30 + random(`f${i}`) * 70} opacity={0.018 + random(`g${i}`) * 0.03} fill="none" strokeLinecap="round" />)}</Svg>
    {children}
  </AbsoluteFill>
);
const Paper: React.FC<{children?: React.ReactNode; grid?: boolean}> = ({children, grid}) => (
  <AbsoluteFill style={{background: grid ? `linear-gradient(#b9cfe6 3px, transparent 3px) 0 0/100% 76px, linear-gradient(90deg, #b9cfe6 3px, transparent 3px) 0 0/76px 100%, ${PAPER}` : 'radial-gradient(100% 75% at 50% 45%, #fdf3dc, #ecd9b0 70%, #c9ab74)'}}>{children}</AbsoluteFill>
);
const Dust: React.FC<{n?: number; c?: string; up?: boolean; seed?: string; max?: number}> = ({n = 34, c = '#ffd9a0', up, seed = 'd', max = 9}) => {
  const fr = useCurrentFrame();
  return <Svg>{Array.from({length: n}, (_, i) => {const v = (up ? 9 : 1.1) * (0.4 + random(`${seed}v${i}`)); const y0 = random(`${seed}y${i}`) * 2000; return <circle key={i} cx={random(`${seed}x${i}`) * 1080 + Math.sin(fr / 14 + i) * 26} cy={((y0 - fr * v) % 2000 + 2000) % 2000 - 40} r={2 + random(`${seed}r${i}`) * max} fill={c} opacity={0.18 + random(`${seed}o${i}`) * 0.55} />;})}</Svg>;
};

/* 1. HOOK: yulduz sinf doskasi oldida */
export const BoardScene: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const t = at0(0);
  const z = 1.22 - 0.22 * ip(fr, 0, 13) + fr * 0.0016;
  return <AbsoluteFill style={{transform: `scale(${z})`, transformOrigin: '50% 20%'}}><Board>
    <Svg><rect x={-30} y={60} width={1140} height={1380} rx={10} fill="none" stroke="#8a5a30" strokeWidth={46} /><rect x={-30} y={60} width={1140} height={1380} rx={10} fill="none" stroke="#c98a4e" strokeWidth={10} opacity={0.6} />
      <Draw d="M150 700 q60 -90 120 0 t120 0" k={ip(fr, 4, 16)} w={7} /><Draw d="M830 560 l60 90 l70 -140" k={ip(fr, 8, 18)} w={7} />
      <Draw d="M112 712 C300 672 760 668 980 700" k={ip(fr, t(0.95), t(1.2))} c={RED} w={22} /></Svg>
    <Hand t="MAKTABDA" at={-9} x={130} y={225} size={185} rot={-3} />
    <Slam t="DARS QOLDIRSA" at={t(0.42)} to={len + 20} y={440} size={195} color={CH} font="Anton" from="big" step={0.35} />
    <div style={{position: 'absolute', inset: 0, transform: `translateY(${(1 - ip(fr, -6, 7)) * 110 + 540}px) scale(0.98)`, filter: 'sepia(.35) saturate(1.5) contrast(1.12) brightness(1.2) drop-shadow(0 0 3px #fff6e6) drop-shadow(0 30px 50px rgba(0,0,0,.6))'}}><Matte id="sing" rate={0.6} /></div>
    <Notes at={-12} y={1150} n={14} c={CH} r={620} />
  </Board></AbsoluteFill>;
};

/* 2. Kundalik: «2» notaga aylanadi */
export const Diary: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const t = at0(4.42); const m = t(4.86);
  const k = ip(fr, m, m + 8); const s = pop(fr - m, 9, 170);
  return <AbsoluteFill style={{background: '#150d10'}}>
    <div style={{position: 'absolute', inset: -60, transform: `perspective(1600px) rotateX(${14 - 14 * k}deg) rotateZ(${-5 + 5 * k}deg) scale(${1.02 + fr * 0.002})`, filter: `brightness(${1 - 0.78 * k})`}}><Paper grid>
      <div style={{position: 'absolute', left: 190, top: 0, bottom: 0, width: 6, background: '#e27b86'}} />
      <div style={{...Cav, position: 'absolute', left: 230, top: 270, fontSize: 96, color: '#23407c', lineHeight: '152px'}}>Dushanba<br />1. Ona tili<br />2. Matematika<br />3. Fizika</div>
      <div style={{...Cav, position: 'absolute', left: 230, top: 1320, fontSize: 88, color: '#23407c', lineHeight: '152px'}}>Darsga kechikdi.<br />Chora ko‘rilsin!</div>
    </Paper></div>
    <AbsoluteFill style={{background: `radial-gradient(50% 34% at 50% 46%, #ff9b2e${k > 0.1 ? '77' : '00'}, transparent)`, opacity: k}} />
    {fr < m + 4 ? <div style={{...Cav, position: 'absolute', left: 300, top: 560, fontSize: 820, lineHeight: 1, color: RED, transform: `rotate(${-8 + k * 150}deg) scale(${(1.35 - 0.35 * ip(fr, 0, 7)) * (1 - k * 0.55)})`, clipPath: `inset(-10% ${(1 - ip(fr, 1, 9, 0, 1, Easing.linear)) * 100}% -10% 0)`}}>2</div> : null}
    {fr >= m ? <div style={{position: 'absolute', left: 290, top: 560, transform: `scale(${s}) rotate(${(1 - s) * -120 + Math.sin(fr / 6) * 5}deg)`, filter: `drop-shadow(0 0 60px ${GOLD}aa)`}}><Note s={500} /></div> : null}
    <Notes at={m + 2} y={850} n={16} />
    <Slam t="QO‘SHIQ AYT!" at={t(5.3)} to={len + 20} y={1290} size={270} color={PAPER} from="big" step={0.4} />
  </AbsoluteFill>;
};

/* 3. Ko‘rishlar hisoblagichi */
export const Count: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const v = Math.round(259302551 * ip(fr, 0, 30, 0.04, 1, Easing.bezier(0.1, 0.8, 0.2, 1)));
  const h = at0(8.22)(9.42); const b = fr > h ? 1 + 0.12 * Math.abs(Math.sin((fr - h) / 4)) : 1;
  const txt = String(v).replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
  return <AbsoluteFill style={{background: INK}}><Clip id="cnt" style={{transform: `scale(${1.25 - fr * 0.003})`, filter: 'brightness(.8)'}} />
    <AbsoluteFill style={{background: 'radial-gradient(70% 40% at 50% 48%, rgba(8,6,20,.72), transparent)'}} />
    <div style={{position: 'absolute', left: 0, right: 0, top: 560, textAlign: 'center', ...Mon, fontSize: 50, color: GOLD, letterSpacing: 2, opacity: ip(fr, 2, 10)}}>«19 YIL» KLIPI · YOUTUBE</div>
    <div style={{position: 'absolute', left: 0, right: 0, top: 640, textAlign: 'center', ...Ant, fontSize: 182, lineHeight: 1.1, color: '#fff', fontVariantNumeric: 'tabular-nums', textShadow: '0 0 60px rgba(255,200,61,.55), 0 14px 40px #000', transform: `scale(${b * (1 + ip(fr, 27, 31) * 0.04)})`}}>{txt}</div>
    <Tag t="MARTA KO‘RILGAN" at={8} to={len + 20} y={930} size={62} />
    {Array.from({length: 22}, (_, i) => {const p = (fr - h - i * 1.1) / 40; if (p <= 0 || p >= 1) return null; return <svg key={i} viewBox="0 0 24 22" width={60 + random(`h${i}`) * 90} style={{position: 'absolute', left: 60 + random(`hx${i}`) * 900, top: 1800 - ease(p) * (900 + random(`hy${i}`) * 700), opacity: 1 - p * p, transform: `rotate(${(random(`hr${i}`) - 0.5) * 50}deg)`}}><path d="M12 21 C-6 9 2 -3 12 5 C22 -3 30 9 12 21Z" fill={i % 4 ? RED : GOLD} /></svg>;})}
  </AbsoluteFill>;
};

/* 4. Studiya televizorda */
export const TvScene: React.FC<P> = () => {
  const fr = useCurrentFrame(); const z = 0.86 + 0.16 * ip(fr, 0, 46, 0, 1, Easing.linear);
  return <AbsoluteFill style={{background: 'linear-gradient(#1a1030, #0d0818 62%, #2a1712 62%, #120908)'}}>
    <AbsoluteFill style={{background: `radial-gradient(75% 42% at 50% 42%, rgba(104,82,255,${0.5 + Math.sin(fr * 1.7) * 0.05}), transparent)`}} />
    <div style={{position: 'absolute', left: 30, top: 440, width: 1020, transform: `scale(${z}) rotate(-1deg)`}}>
      <div style={{background: '#08080c', borderRadius: 30, padding: 26, boxShadow: '0 0 0 4px #33333f, 0 60px 120px #000'}}><div style={{position: 'relative', height: 545, overflow: 'hidden', borderRadius: 10}}><Clip id="tv" style={{transform: `scale(${1.06 + fr * 0.002})`}} /><div style={{position: 'absolute', inset: 0, background: 'linear-gradient(120deg, rgba(255,255,255,.2), transparent 34%)'}} /></div></div>
      <div style={{width: 380, height: 34, background: '#15151d', margin: '0 auto', borderRadius: '0 0 30px 30px'}} />
    </div>
    <Slam t="«XUSH KELIBSIZ»" at={1} to={999} y={1190} size={230} color={GOLD} step={0.5} />
    <Tag t="KO‘RSATUVIDA" at={f(12.5) - f(11.5)} to={999} y={1450} size={62} bg={PAPER} />
  </AbsoluteFill>;
};

/** Kadr ustiga bo‘r bilan chizilgan sho‘x chizmalar */
export const Doodles: React.FC<{at: number; to: number}> = ({at, to}) => {
  const fr = useCurrentFrame() - at; if (fr < 0 || fr > to - at) return null;
  const w = Math.floor(fr / 4) % 2 * 3; // "jonli" qo'l chizgisi
  return <><Svg style={{transform: `translate(${w}px,${-w}px) rotate(${w * 0.1}deg)`, filter: 'drop-shadow(0 4px 10px rgba(0,0,0,.5))'}}>
    <Draw d="M380 210 L330 40 L450 130 L545 10 L630 130 L760 45 L715 210 Z" k={ip(fr, 0, 12)} c={GOLD} w={13} />
    <Draw d="M90 420 l70 -90 l40 70 l70 -90 M120 560 q40 -70 90 -20" k={ip(fr, 6, 16)} />
    <Draw d="M1000 300 C900 250 890 400 980 400 C1050 400 1030 300 960 340" k={ip(fr, 9, 20)} />
    <Draw d="M60 900 L250 820 L150 960 L130 890 Z M130 890 L250 820" k={ip(fr, 12, 24)} w={8} />
    <Draw d="M900 760 l24 52 l56 6 l-42 38 l12 56 l-50 -28 l-50 28 l12 -56 l-42 -38 l56 -6 Z" k={ip(fr, 14, 26)} c={GOLD} w={8} /></Svg></>;
};

/* 5. Sinf jurnali */
export const Journal: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const t = at0(15.6); const k0 = t(17.45);
  const rows = ['', '', 'Ahmadaliyev J.', '', '', '', ''];
  return <AbsoluteFill style={{background: 'radial-gradient(#5a3a22, #2a180d)'}}>
    <div style={{position: 'absolute', left: -60, top: 250, width: 1200, height: 1230, background: PAPER, boxShadow: '0 70px 120px rgba(0,0,0,.7)', borderRadius: 14, transform: `perspective(1700px) rotateX(${26 - 18 * ip(fr, 0, 60)}deg) rotateZ(${-4 + fr * 0.03}deg) scale(${0.92 + 0.14 * ip(fr, 0, 70, 0, 1, Easing.linear)})`, overflow: 'hidden'}}>
      <div style={{...Mon, background: '#23407c', color: '#fff', fontSize: 62, padding: '30px 90px', letterSpacing: 3}}>SINF JURNALI</div>
      {rows.map((r, i) => <div key={i} style={{display: 'flex', height: 150, borderBottom: '4px solid #9fb4cc', background: r ? '#fff1b8' : undefined}}>
        <div style={{width: 470, paddingLeft: 90, ...Cav, fontSize: 84, lineHeight: '150px', color: '#23407c', borderRight: '4px solid #9fb4cc', whiteSpace: 'nowrap'}}>{r || <div style={{width: 250 + random(`w${i}`) * 90, height: 22, background: '#23407c33', borderRadius: 11, marginTop: 66}} />}</div>
        {[0, 1, 2, 3, 4].map((j) => {const a = k0 + j * 4; const s = r ? pop(fr - a, 9, 260) : 0; return <div key={j} style={{width: 146, borderRight: '4px solid #9fb4cc', textAlign: 'center', ...Cav, fontSize: 130, lineHeight: '138px', color: RED}}>{r && fr >= a ? <div style={{transform: `scale(${2.6 - 1.6 * s}) rotate(${-10 + j * 5}deg)`}}>k</div> : null}</div>;})}
      </div>)}
      <svg width={1200} height={1230} style={{position: 'absolute', left: 0, top: 0}}><Draw d="M60 530 C60 400 1130 400 1150 530 C1170 690 80 680 50 540" k={ip(fr, t(16.5), t(17.1))} c={RED} w={13} /></svg>
    </div>
    <Slam t="KECHIKDI" at={k0 - 4} to={len + 20} y={1390} size={330} color={PAPER} from="big" step={0.5} />
  </AbsoluteFill>;
};

/* 6. Dars paytida qog‘oz samolyotlar */
const Plane: React.FC<{s: number}> = ({s}) => <svg viewBox="0 0 120 80" width={s}><path d="M0 30 L120 0 L60 80 L48 44Z" fill="#fff" /><path d="M48 44 L120 0 L60 80Z" fill="#cfd8e3" /><path d="M0 30 L120 0 L48 44Z" fill="#f7f9fb" /><path d="M48 44 L52 72 L66 56Z" fill="#9fb0c2" /></svg>;
export const Planes: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame();
  return <AbsoluteFill style={{background: INK}}><Clip id="pln" style={{transform: camera('in', fr, len, 'pln')}} />
    {[[-3, 300, 380, 1.1, -1], [2, 620, 260, 0.9, 1], [8, 180, 480, 1.3, -1], [14, 860, 340, 1, 1], [20, 480, 620, 1.2, -1], [25, 980, 300, 0.9, -1]].map(([d, y, s, v, dir], i) => {
      const p = (fr - d) / (26 / v); if (p < 0 || p > 1) return null; const x = dir < 0 ? -400 + p * 1900 : 1300 - p * 1900; const yy = y - Math.sin(p * Math.PI) * 260 + p * 120;
      return <div key={i} style={{position: 'absolute', left: x, top: yy, transform: `scaleX(${dir < 0 ? 1 : -1}) rotate(${-22 + p * 44}deg)`, filter: `drop-shadow(0 30px 24px rgba(0,0,0,.4)) blur(${s > 450 ? 4 : 0}px)`}}><Plane s={s} /></div>;})}
    <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(8,6,14,.75) 10%, transparent 50%)'}} />
    <Slam t="DARSNI BUZDI" at={at0(18.45)(18.86)} to={len + 20} y={1350} size={280} color={GOLD} step={0.5} />
  </AbsoluteFill>;
};

/* 7. Jarima kvitansiyasi */
export const Receipt: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const t = at0(19.9);
  const feed = [0, 0.26, 0.46, 0.66, 1]; const ks = [0, 6, 16, 26, t(21.58)]; let y = 0; ks.forEach((a, i) => {if (i) y += (feed[i] - feed[i - 1]) * ip(fr, a, a + 6);});
  const e = ip(fr, t(21.9), t(21.9) + 8);
  const L: React.CSSProperties = {display: 'flex', justifyContent: 'space-between', ...Mon, fontSize: 44, marginTop: 26};
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 30%, #b3273a, #4a0c18 75%)', transform: `scale(${1.03 + fr * 0.0014}) rotate(${Math.sin(fr / 14) * 0.5}deg)`, transformOrigin: '50% 45%'}}>
    <div style={{position: 'absolute', left: 150, top: 430, width: 780, height: 1250, overflow: 'hidden'}}>
      <div style={{position: 'absolute', left: 20, right: 20, top: -1130 + y * 1130, height: 1100, background: '#fffdf6', color: INK, padding: '40px 50px', boxShadow: '0 30px 60px rgba(0,0,0,.5)', clipPath: 'polygon(0 0,100% 0,100% 98%,95% 100%,90% 98%,85% 100%,80% 98%,75% 100%,70% 98%,65% 100%,60% 98%,55% 100%,50% 98%,45% 100%,40% 98%,35% 100%,30% 98%,25% 100%,20% 98%,15% 100%,10% 98%,5% 100%,0 98%)', boxSizing: 'border-box'}}>
        <div style={{display: 'flex', alignItems: 'flex-end', height: 190, gap: 7, justifyContent: 'center'}}>{Array.from({length: 38}, (_, i) => <div key={i} style={{width: 4 + Math.floor(random(`bw${i}`) * 12), height: 190 * (1 - e + e * (0.25 + 0.75 * Math.abs(Math.sin(fr / 3.2 + i * 0.7)))), background: e > 0.4 ? (i % 2 ? RED : '#e08a00') : INK}} />)}</div>
        <div style={{borderTop: '6px dashed #999', margin: '34px 0 20px'}} />
        <div style={{...Mon, fontSize: 46, color: '#777'}}>TO‘LOV:</div>
        <div style={{...Ant, fontSize: 138, lineHeight: 1.15, color: RED, transform: `scale(${1 + 0.05 * Math.sin(fr / 3) * e})`, transformOrigin: 'left', whiteSpace: 'nowrap'}}>1 TA QO‘SHIQ</div>
        <div style={{borderTop: '6px dashed #999', margin: '20px 0 10px'}} />
        <div style={L}><span>Darsni buzish</span><span>✓</span></div><div style={L}><span>Kechikish</span><span>✓</span></div>
        <div style={{...Ant, fontSize: 190, textAlign: 'center', lineHeight: 1.1, marginTop: 40, letterSpacing: 6}}>JARIMA</div>
      </div>
    </div>
    <div style={{position: 'absolute', left: 90, top: 330, width: 900, height: 150, background: 'linear-gradient(#3d3d4a,#15151c)', borderRadius: 30, boxShadow: '0 30px 60px rgba(0,0,0,.6)'}}><div style={{position: 'absolute', left: 50, right: 50, bottom: 38, height: 22, borderRadius: 11, background: '#000'}} /><div style={{position: 'absolute', right: 60, top: 30, width: 24, height: 24, borderRadius: 12, background: fr % 6 < 3 ? '#63ff8f' : '#1d5a31'}} /></div>
  </AbsoluteFill>;
};

/* 8. Oddiy yo‘l — yopiq */
export const Road: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const t = at0(25.72); const x = t(26.72); const s = pop(fr - x, 9, 260);
  return <AbsoluteFill style={{background: 'linear-gradient(#0a0618, #2b1145 38%, #0c0716 40%, #050309)'}}>
    <AbsoluteFill style={{background: `radial-gradient(46% 20% at 50% 36%, #ffcf6b, #ff7a2caa 40%, transparent)`, opacity: 0.85 + Math.sin(fr / 3) * 0.1}} />
    <div style={{position: 'absolute', inset: 0, transform: `scale(${1 + fr * 0.006})`, transformOrigin: '50% 40%'}}><Svg>
      {[-2, -1, 0, 1, 2].map((i) => <polygon key={i} points={`540,300 ${540 + i * 330 - 90},-200 ${540 + i * 330 + 90},-200`} fill="#ffe7a8" opacity={0.13} />)}
      <rect x={380} y={600} width={320} height={130} fill="#08050f" /><rect x={360} y={724} width={360} height={18} fill={GOLD} />
      <polygon points="500,742 580,742 960,1960 120,1960" fill="#a5162c" opacity={1 - 0.65 * ip(fr, x, x + 8)} /><polygon points="535,742 545,742 590,1960 490,1960" fill="#ff5a6e" opacity={0.25} />
      {[0, 1, 2, 3].map((i) => {const p = i / 3.2; const y = 800 + p * p * 1050; const w = 50 + p * 420; const h = 50 + p * 260; return <g key={i} stroke={GOLD} strokeWidth={4 + p * 16}><path d={`M${540 - w} ${y} v${-h} M${540 + w} ${y} v${-h}`} /></g>;})}
      <Draw d="M1010 1900 C1150 1660 760 1640 820 1450 C870 1290 1080 1270 960 1110 C880 1000 700 1010 730 890 C745 820 660 800 640 745" k={ip(fr, x + 5, x + 20)} c="#ffe08a" w={16} />
    </Svg></div>
    <div style={{position: 'absolute', left: 0, right: 0, top: 1130, textAlign: 'center', ...Ant, fontSize: 190, lineHeight: 1.05, color: PAPER, opacity: ip(fr, 2, 9), textShadow: '0 10px 40px #000'}}>ODDIY YO‘L</div>
    {fr >= x ? <svg viewBox="0 0 100 100" width={760} style={{position: 'absolute', left: 160, top: 850, transform: `scale(${2.3 - 1.3 * s}) rotate(-6deg)`, opacity: Math.min(1, s * 2)}}><path d="M12 12 L88 88 M88 12 L12 88" stroke={RED} strokeWidth={13} strokeLinecap="round" /></svg> : null}
  </AbsoluteFill>;
};

/* 9. Iste’dod + mehnat */
export const Split: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const t = at0(27.25); const m = t(29.5); const k = ip(fr, m, m + 10); const j = pop(fr - m - 6, 10, 220);
  return <AbsoluteFill style={{background: INK}}>
    <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 1920 - 960 * k, overflow: 'hidden'}}><Clip id="arx" style={{transform: `scale(${1.02 + fr * 0.0016})`, transformOrigin: '50% 20%', objectPosition: '50% 20%', filter: 'contrast(1.08)'}} /><AbsoluteFill style={{background: 'linear-gradient(to top, rgba(10,6,4,.75), transparent 45%)'}} /></div>
    <div style={{position: 'absolute', left: 0, right: 0, top: 1920 - 960 * k, height: 960, overflow: 'hidden', borderTop: `12px solid ${GOLD}`}}><Sequence from={m} layout="none"><Clip id="mex" style={{transform: `scale(${1.1 + (fr - m) * 0.003})`}} /></Sequence><AbsoluteFill style={{background: 'linear-gradient(to top, rgba(6,8,16,.8), transparent 55%)'}} /></div>
    <Slam t="ISTE’DOD" at={t(28.7)} to={m - 1} y={1290} size={330} color={GOLD} from="big" step={0.4} />
    {fr >= m ? <><Slam t="ISTE’DOD" at={m - 20} to={999} y={560} size={230} color={GOLD} step={0.1} /><Slam t="MEHNAT" at={t(29.78)} to={999} y={1440} size={260} step={0.5} /></> : null}
    {fr >= m + 6 ? <div style={{position: 'absolute', left: 455, top: 881, width: 170, height: 170, borderRadius: 100, background: GOLD, transform: `scale(${j}) rotate(${(1 - j) * 180}deg)`, ...Ant, fontSize: 150, lineHeight: '156px', textAlign: 'center', color: INK, boxShadow: '0 20px 60px #000'}}>+</div> : null}
  </AbsoluteFill>;
};

/* 10. Gitara grifi — ishchidan yulduzgacha yo‘l */
export const Neck: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const k = ip(fr, 3, len - 12, 0, 1, Easing.bezier(0.4, 0, 0.3, 1)); const N = 9;
  const Y = (p: number) => 1790 - 1260 * (1 - (1 - p) ** 1.55); const X = (p: number, u: number) => 540 + u * (360 - 235 * (1 - (1 - p) ** 1.55));
  const px = X(k, Math.sin(k * 9) * 0.4), py = Y(k);
  return <AbsoluteFill style={{background: 'radial-gradient(80% 45% at 50% 26%, #6b3a12, #1d0f0a 70%, #0a0504)'}}>
    <div style={{position: 'absolute', inset: 0, transform: `scale(${1.12 - 0.1 * k}) translateY(${k * 50 - 20}px)`}}><Svg>
      <polygon points={`${X(0, -1.12)},${Y(0) + 200} ${X(0, 1.12)},${Y(0) + 200} ${X(1, 1.12)},${Y(1)} ${X(1, -1.12)},${Y(1)}`} fill="#3a2013" stroke="#8a5a30" strokeWidth={8} />
      {Array.from({length: N + 1}, (_, i) => {const p = i / N; const on = k >= p - 0.02; return <g key={i}><line x1={X(p, -1.1)} x2={X(p, 1.1)} y1={Y(p)} y2={Y(p)} stroke={on ? GOLD : '#a79a8c'} strokeWidth={(on ? 15 : 8) * (1.1 - p * 0.55)} style={{filter: on ? `drop-shadow(0 0 16px ${GOLD})` : undefined}} />{i % 2 && i < N ? <circle cx={540} cy={(Y(p) + Y(p + 1 / N)) / 2} r={24 - p * 12} fill="#efe6d2" opacity={0.8} /> : null}</g>;})}
      {[-5, -3, -1, 1, 3, 5].map((u, i) => <path key={u} d={`M${X(0, u / 5.8)} ${Y(0) + 200} Q${(X(0, u / 5.8) + X(1, u / 5.8)) / 2 + Math.sin(fr * 2.2 + i) * 9 * (1 - k)} ${(Y(0) + Y(1)) / 2} ${X(1, u / 5.8)} ${Y(1)}`} stroke="#f2e3bd" strokeWidth={7 - i * 0.7} fill="none" />)}
      <circle cx={px} cy={py} r={52 - 20 * k} fill={GOLD} style={{filter: `drop-shadow(0 0 40px ${GOLD})`}} /><circle cx={px} cy={py} r={(52 - 20 * k) * (1.4 + (fr % 10) / 7)} fill="none" stroke={GOLD} strokeWidth={6} opacity={1 - (fr % 10) / 10} />
      <g transform={`translate(540 430) scale(${0.5 + 0.5 * pop(fr - (len - 14), 8, 240)}) rotate(${fr * 1.3})`}><path d="M0 -150 L36 -46 L146 -46 L58 20 L90 126 L0 62 L-90 126 L-58 20 L-146 -46 L-36 -46Z" fill={fr > len - 15 ? GOLD : '#6d5a33'} style={{filter: fr > len - 15 ? `drop-shadow(0 0 70px ${GOLD})` : undefined}} /></g>
    </Svg></div>
    <Tag t="ISHCHI" at={1} to={999} y={1600} size={72} bg={PAPER} x={0} />
    <Tag t="YULDUZ" at={len - 15} to={999} y={640} size={82} />
  </AbsoluteFill>;
};

/* 11. Ko‘pchilik orqa o‘girdi */
const Person: React.FC<{w: number; c: string}> = ({w, c}) => <svg viewBox="0 0 200 700" width={w} style={{display: 'block', overflow: 'visible'}}><g fill={c} stroke="#07070d" strokeWidth={5}><path d="M-4 700 L-4 250 C-4 185 40 168 78 158 L78 120 L122 120 L122 158 C160 168 204 185 204 250 L204 700Z" /><path d="M54 78 C54 20 146 20 146 78 C146 118 126 142 100 142 C74 142 54 118 54 78Z" /></g></svg>;
export const Backs: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const t = at0(35.72); const g = t(37.24); const k = ip(fr, g, g + 24, 0, 1, Easing.bezier(0.4, 0, 0.7, 1));
  return <AbsoluteFill style={{background: '#07070d'}}>
    <AbsoluteFill style={{background: 'radial-gradient(34% 38% at 50% 44%, #aab4d055, transparent), conic-gradient(from 168deg at 50% -8%, transparent 0deg, #cfd8ff26 8deg, #cfd8ff26 16deg, transparent 24deg)'}} />
    <div style={{position: 'absolute', inset: 0, transform: `translateY(210px) scale(${0.66 - fr * 0.0008})`, maskImage: 'linear-gradient(#000 70%, transparent 96%)', WebkitMaskImage: 'linear-gradient(#000 70%, transparent 96%)', filter: 'grayscale(1) contrast(1.15) brightness(1.3)'}}><Matte id="sad" rate={0.4} /></div>
    {[[0, 1120, 210, '#3a4060'], [1, 1290, 280, '#272b42'], [2, 1480, 370, '#161928']].map(([r, y, w, c]: any) => Array.from({length: 6}, (_, i) => {const u = i - 2.5; const dir = u < 0 ? -1 : 1; return <div key={`${r}${i}`} style={{position: 'absolute', left: 540 + u * w * 0.98 - w / 2 + dir * k * (700 + random(`k${r}${i}`) * 500), top: y + Math.abs(Math.sin(fr / 5 + i)) * 14 * (k > 0 && k < 1 ? 1 : 0), transform: `rotate(${dir * k * 7}deg)`}}><Person w={w} c={c} /></div>;}))}
    <Slam t="TAN OLMADI" at={t(37.84)} to={len + 20} y={1340} size={300} color={RED} from="big" step={0.4} />
  </AbsoluteFill>;
};

/* 12 / 17. Diplom: avval bo‘sh, keyin she’r bilan to‘ladi */
const Cert: React.FC<{children: React.ReactNode}> = ({children}) => <div style={{position: 'absolute', left: 70, top: 380, width: 940, height: 1120, background: 'radial-gradient(#fffaf0, #f3e3bd)', boxShadow: '0 60px 120px rgba(0,0,0,.6)'}}>
  <div style={{position: 'absolute', inset: 26, border: '10px double #a9832f'}} />
  <svg viewBox="0 0 940 1120" style={{position: 'absolute', inset: 0}}>{[[60, 60, 0], [880, 60, 90], [880, 1060, 180], [60, 1060, 270]].map(([x, y, r]) => <g key={r} transform={`translate(${x} ${y}) rotate(${r})`}><path d="M0 90 C0 20 20 0 90 0 M14 70 C40 66 66 40 70 14" stroke="#a9832f" strokeWidth={8} fill="none" /></g>)}</svg>{children}</div>;
export const Diploma: React.FC<P> = () => {
  const fr = useCurrentFrame(); const t = at0(38.5); const s0 = t(40.14); const s = pop(fr - s0, 10, 300);
  return <AbsoluteFill style={{background: 'radial-gradient(#2c3550, #0c0f1c)'}}><div style={{position: 'absolute', inset: 0, transform: `perspective(1800px) rotateY(${-9 + fr * 0.16}deg) rotateZ(${2 - fr * 0.03}deg) scale(${0.96 + fr * 0.0013})`}}><Cert>
    <div style={{...Ant, fontSize: 150, textAlign: 'center', color: '#3a2c10', marginTop: 90, letterSpacing: 14}}>DIPLOM</div>
    <div style={{textAlign: 'center', ...Cav, fontSize: 92, color: '#23407c', marginTop: 10}}>Ahmadaliyev J.</div>
    <div style={{...Mon, fontSize: 50, textAlign: 'center', color: '#7a6126', marginTop: 36, opacity: ip(fr, t(38.9), t(39.3))}}>MUSIQIY MA’LUMOTI</div>
    <div style={{position: 'absolute', left: 120, right: 120, top: 760, height: 6, background: '#7a6126', transform: `scaleX(${ip(fr, t(39.2), t(39.8))})`}} /><div style={{position: 'absolute', left: 120, right: 120, top: 890, height: 6, background: '#7a6126', transform: `scaleX(${ip(fr, t(39.4), t(40))})`}} />
    {fr >= s0 ? <div style={{position: 'absolute', left: 190, top: 640, ...Ant, fontSize: 290, lineHeight: 1.05, color: RED, border: `20px solid ${RED}`, borderRadius: 26, padding: '0 44px', transform: `rotate(-11deg) scale(${2.4 - 1.4 * s})`, opacity: Math.min(0.92, s * 1.5), mixBlendMode: 'multiply'}}>YO‘Q</div> : null}
  </Cert></div>
  {Array.from({length: 12}, (_, i) => {const p = fr - 4 - i * 2.2; if (p < 0) return null; return <div key={i} style={{position: 'absolute', left: 40 + random(`fx${i}`) * 960, top: -120 + p * p * 0.55 + p * 9, transform: `rotate(${p * (random(`q${i}`) - 0.5) * 16}deg)`, opacity: 0.85}}><Note s={60 + random(`z${i}`) * 60} c="#8fa0c8" /></div>;})}</AbsoluteFill>;
};

/* 13. Atrofdagilar gaplari */
const Bub: React.FC<{t?: string; at: number; x: number; y: number; w: number; hot?: boolean; rot?: number; fs?: number}> = ({t, at, x, y, w, hot, rot = 0, fs = 54}) => {
  const fr = useCurrentFrame() - at; if (fr < 0) return null; const s = pop(fr, 11, 240);
  return <div style={{position: 'absolute', left: x, top: y, width: w, transform: `scale(${s}) rotate(${rot}deg)`, transformOrigin: 'left bottom', background: hot ? RED : '#fff', color: hot ? '#fff' : INK, borderRadius: 40, padding: '26px 34px', display: 'flex', gap: 24, alignItems: 'center', boxShadow: '0 24px 60px rgba(0,0,0,.55)'}}>
    <svg viewBox="0 0 200 200" width={88} style={{flexShrink: 0}}><circle cx={100} cy={100} r={100} fill={['#6c7aa8', '#8a6ca8', '#a87c6c', '#5f9488'][at % 4]} /><circle cx={100} cy={78} r={36} fill="#fff" /><path d="M30 176 C36 110 164 110 170 176Z" fill="#fff" /></svg>
    {t ? <div style={{...Mon, fontSize: fs, lineHeight: 1.08}}>{t}</div> : <div style={{flex: 1}}>{[1, 0.7].map((q) => <div key={q} style={{height: 20, width: `${q * 100}%`, background: '#c9cfdd', borderRadius: 10, margin: '12px 0'}} />)}</div>}</div>;
};
export const Talk: React.FC<P> = () => {
  const fr = useCurrentFrame(); const t = at0(40.85);
  return <AbsoluteFill style={{background: 'radial-gradient(70% 55% at 50% 55%, #46506e, #10131f)'}}>
    <div style={{position: 'absolute', inset: 0, transform: `translateY(250px) scale(${1.0 + fr * 0.0012})`, filter: 'grayscale(1) contrast(1.1) drop-shadow(0 0 60px #000)'}}><Matte id="sad" rate={0.45} /></div>
    <Bub at={t(41)} x={40} y={300} w={430} rot={-4} /><Bub at={t(41.25)} x={600} y={250} w={420} rot={3} /><Bub at={t(41.5)} x={30} y={1560} w={460} rot={3} />
    <Bub at={t(41.78)} x={110} y={470} w={860} hot t="BU QAYERDA O‘QIGAN?" fs={84} rot={-2} />
    <Bub at={t(42.3)} x={590} y={1480} w={450} rot={-5} /><Bub at={t(42.5)} x={20} y={820} w={330} rot={-6} /><Bub at={t(42.7)} x={730} y={860} w={330} rot={5} />
  </AbsoluteFill>;
};

/* 14. Notalar savolga aylanadi */
export const Sheet: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const t = at0(43.15); const q0 = t(43.8);
  return <AbsoluteFill style={{background: '#1a140c'}}><div style={{position: 'absolute', inset: -120, transform: `rotate(-7deg) scale(${1.02 + fr * 0.0022}) translateY(${-fr * 1.6}px)`}}><Paper><svg viewBox="0 0 1320 2160" style={{position: 'absolute', inset: 0, width: '100%', height: '100%'}}>
    {[0, 1, 2, 3, 4, 5].map((r) => <g key={r} transform={`translate(0 ${170 + r * 330})`}>{[0, 1, 2, 3, 4].map((l) => <line key={l} x1={0} x2={1320} y1={l * 36} y2={l * 36} stroke="#4b3a20" strokeWidth={5} />)}
      {Array.from({length: 8}, (_, i) => {const y = Math.floor(random(`sn${r}${i}`) * 8) * 18; const d = q0 + (r + i) * 1.1; const k = ip(fr, d, d + 6); return <g key={i} transform={`translate(${130 + i * 155} ${y})`}>{k < 0.5 ? <g transform={`scale(${1 - k * 2} 1)`}><ellipse rx={27} ry={19} transform="rotate(-20)" fill="#221806" /><line x1={24} x2={24} y1={-4} y2={-120} stroke="#221806" strokeWidth={8} /></g> : <text textAnchor="middle" y={44} fontFamily="Anton" fontSize={150} fill={RED} transform={`scale(${k * 2 - 1} 1)`}>?</text>}</g>;})}</g>)}</svg></Paper></div>
    <AbsoluteFill style={{background: 'radial-gradient(70% 30% at 50% 50%, rgba(20,12,4,.86), transparent)'}} />
    <Slam t="NOTANI" at={t(43.2)} to={len + 20} y={640} size={330} color={PAPER} step={0.5} /><Slam t="BILADIMI O‘ZI?" at={t(43.86)} to={len + 20} y={980} size={280} color={GOLD} from="big" step={0.4} />
  </AbsoluteFill>;
};

/* 15. Masxara */
export const Haha: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const t = at0(44.9); const j = (random(`j${fr >> 1}`) - 0.5) * 26;
  return <AbsoluteFill style={{background: '#000'}}><AbsoluteFill style={{transform: `scale(${1.1 + fr * 0.004})`, filter: 'grayscale(1) contrast(1.35) brightness(.62)'}}><Clip id="haha" rate={0.55} /></AbsoluteFill>
    <AbsoluteFill style={{background: 'radial-gradient(60% 50% at 50% 50%, transparent, #40000ccc)'}} />
    {Array.from({length: 15}, (_, i) => {const a = i * 2.6; const p = (fr - a) / 24; if (p < 0 || p > 1) return null; const sz = 90 + random(`hs${i}`) * 190; const ang = random(`ha${i}`) * 6.28; const d = 760 - ease(p) * 420; return <div key={i} style={{position: 'absolute', left: 540 + Math.cos(ang) * d * 0.72 - sz * 1.2, top: 860 + Math.sin(ang) * d - sz / 2, ...Ant, fontSize: sz, color: i % 2 ? '#fff' : RED, opacity: Math.sin(Math.PI * p), transform: `rotate(${(random(`hq${i}`) - 0.5) * 50}deg)`, textShadow: `${6 + j / 3}px 0 #0ff8, ${-6 + j / 3}px 0 #f008`, whiteSpace: 'nowrap'}}>HA-HA</div>;})}
    <div style={{transform: `translateX(${j}px)`}}><Slam t="MASXARA" at={t(45.28)} to={len + 20} y={1330} size={300} color={PAPER} from="big" step={0.3} /></div>
  </AbsoluteFill>;
};

/* 16. Gaplar tosh bo‘lib tushadi */
export const Weight: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const t = at0(46.72); const H = [t(47.0), t(47.45), t(47.95)]; const T = ['QAYERDA O‘QIGAN?', 'NOTANI BILADIMI?', 'HA-HA-HA'];
  const sink = H.reduce((a, h) => a + ip(fr, h + 5, h + 10) * 75, 0);
  return <AbsoluteFill style={{background: 'linear-gradient(#20222e, #0a0b11 70%, #000)'}}><Dust n={30} c="#aab" />
    <div style={{position: 'absolute', inset: 0, transform: `translateY(${520 + sink}px) scaleY(${1 - sink / 2600})`, filter: 'grayscale(1) contrast(1.15) brightness(1.25) drop-shadow(0 0 2px #aab)'}}><Matte id="lift" rate={0.55} /></div>
    {H.map((h, i) => {const p = ip(fr, h, h + 6, 0, 1, easeIn); if (fr < h) return null; const y = 490 - i * 205 + sink * 1.4; return <div key={i} style={{position: 'absolute', left: 90 + i * 24, width: 900 - i * 48, height: 200, top: -300 + p * (y + 300), background: `linear-gradient(160deg, #8b8d98, #4c4e59 60%, #2f3039)`, borderRadius: '22px 30px 18px 34px', boxShadow: 'inset 0 10px 0 #b7b9c455, inset 0 -18px 0 #0005, 0 30px 50px #000a', ...Ant, fontSize: 124, lineHeight: '194px', textAlign: 'center', color: '#fff6e6', textShadow: '0 5px 0 #0007', transform: `rotate(${[-1.5, 2, -2.5][i]}deg)`}}>{T[i]}</div>;})}
    {H.map((h, i) => fr > h + 5 && fr < h + 20 ? <Svg key={i}>{Array.from({length: 12}, (_, j) => {const p = (fr - h - 5) / 15; const a = Math.PI * (j / 11); return <circle key={j} cx={540 + Math.cos(a) * (420 + p * 260)} cy={690 - i * 205 + sink - Math.sin(a) * p * 120} r={24 * (1 - p) + 6} fill="#9a9cab" opacity={0.6 * (1 - p)} />;})}</Svg> : null)}
    <Slam t="OG‘IR BOTDI" at={t(48.0)} to={len + 20} y={1500} size={240} from="down" step={0.3} />
  </AbsoluteFill>;
};

export const Poem: React.FC<P> = () => {
  const fr = useCurrentFrame(); const t = at0(53.22); const h = t(56.35); const s = pop(fr - h, 8, 220); const st = ip(fr, t(54.5), t(54.8));
  return <AbsoluteFill style={{background: 'radial-gradient(#8a5a24, #2b1606)'}}><AbsoluteFill style={{background: 'radial-gradient(60% 44% at 50% 45%, #ffca6a66, transparent)'}} />
    <div style={{position: 'absolute', inset: 0, transform: `perspective(1800px) rotateY(${7 - fr * 0.1}deg) rotateZ(${-2 + fr * 0.02}deg) scale(${0.98 + fr * 0.0012})`}}><Cert>
      <div style={{...Ant, fontSize: 110, textAlign: 'center', color: '#3a2c10', marginTop: 80, letterSpacing: 12}}>DIPLOM</div>
      <Hand t="«Meni savodsiz" at={t(53.28)} dur={22} x={95} y={285} size={142} c="#23407c" rot={-2} /><Hand t="demang," at={t(54.3)} dur={10} x={330} y={420} size={142} c="#23407c" rot={-2} />
      <Hand t="oliy ma’lumotli" at={t(54.9)} dur={28} x={95} y={600} size={142} c={RED} rot={-2} /><Hand t="oshiqman!»" at={t(56.05)} dur={14} x={120} y={745} size={190} c={RED} rot={-2} />
      <svg viewBox="0 0 940 1120" style={{position: 'absolute', inset: 0}}><Draw d="M462 368 C560 345 680 366 800 345" k={st} c={RED} w={16} /></svg>
      {fr >= h ? <svg viewBox="-60 -60 120 120" width={270} style={{position: 'absolute', right: -10, bottom: -110, transform: `scale(${2.6 - 1.6 * s}) rotate(${-14}deg)`, opacity: Math.min(1, s * 2), filter: 'drop-shadow(0 16px 20px rgba(0,0,0,.45))'}}><path d={Array.from({length: 24}, (_, i) => {const a = i / 24 * 6.283; const r = 50 + (i % 2) * 6 + random(`w${i}`) * 3; return `${i ? 'L' : 'M'}${Math.cos(a) * r} ${Math.sin(a) * r}`;}).join('') + 'Z'} fill="#b3142c" stroke="#b3142c" strokeWidth={8} strokeLinejoin="round" /><circle r={40} fill="none" stroke="#7d0a1c" strokeWidth={4} /><path d="M0 24 C-34 0 -18 -26 0 -8 C18 -26 34 0 0 24Z" fill="#ffb3bd" /></svg> : null}
    </Cert></div><Dust n={26} c="#ffd58a" /></AbsoluteFill>;
};

/* 18. So‘z ortidagi chuqurlik: kamera qatlamlar ichidan o‘tadi */
export const Deep: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const t = at0(60.38); const z = fr * 0.05;
  const g = ip(fr, t(60.72), t(61.05), 0, 1, easeIn);
  return <AbsoluteFill style={{background: '#06040d'}}>
    {Array.from({length: 11}, (_, i) => {const d = ((i * 0.34 - z * 0.7) % 3.74 + 3.74) % 3.74 + 0.16; const s = 1 / d; return <svg key={i} viewBox="-50 -50 100 100" width={900} style={{position: 'absolute', left: 90, top: 460, transform: `scale(${s}) rotate(${d * 9}deg)`, opacity: Math.min(1, (3.9 - d) * 0.5) * Math.min(1, d * 2)}}><path d="M0 40 C-60 0 -30 -46 0 -14 C30 -46 60 0 0 40Z" fill="none" stroke={`hsl(${(340 + d * 26) % 360} 95% ${64 - d * 7}%)`} strokeWidth={1.6 + d * 0.3} /></svg>;})}
    <AbsoluteFill style={{background: 'radial-gradient(40% 24% at 50% 46%, #ffb84d88, transparent)', opacity: 0.4 + g * 0.6}} /><Dust n={40} c="#ffca80" up seed="u" max={5} />
    {fr < t(61.05) ? <div style={{position: 'absolute', left: 0, right: 0, top: 720, textAlign: 'center', ...Ant, fontSize: 250, lineHeight: 1.05, color: PAPER, transform: `scale(${1 + g * 9})`, opacity: 1 - g, filter: `blur(${g * 16}px)`}}>BUNING<br />ORTIDA</div> : null}
    <Slam t="KATTA" at={t(61.0)} to={len + 20} y={690} size={200} color={PAPER} step={0.5} /><Slam t="FALSAFA" at={t(61.42)} to={len + 20} y={880} size={390} color={GOLD} from="big" step={0.5} />
  </AbsoluteFill>;
};

/* 19. Uchta mashhur qo‘shiq */
export const Songs: React.FC<P> = () => {
  const fr = useCurrentFrame(); const t = at0(62.7); const A = [0, t(63.82), t(65.42)];
  const c = ip(fr, A[1] - 4, A[1] + 7, 0, 1, Easing.bezier(0.5, 0, 0.1, 1)) + ip(fr, A[2] - 4, A[2] + 7, 0, 1, Easing.bezier(0.5, 0, 0.1, 1));
  const D: [string, string, string, number][] = [['s1', 'EH, JO‘RALAR', '#1f6f8f', 1], ['s2', 'DADAMNING SOYASIDA', '#8c1d2c', 1], ['s3', '19 YIL', '#3a3f4c', 0.6]];
  return <AbsoluteFill style={{background: '#0c0a12'}}>{D.map(([, , col], i) => <AbsoluteFill key={i} style={{background: `radial-gradient(90% 60% at 50% 42%, ${col}, #0a0810)`, opacity: Math.max(0, 1 - Math.abs(c - i))}} />)}
    {D.map(([id, name, , rate], i) => {const o = i - c; if (Math.abs(o) > 1.9) return null; const act = Math.max(0, 1 - Math.abs(o)); return <div key={id} style={{position: 'absolute', left: 130, top: 420, width: 820, height: 820, transform: `perspective(1800px) translateX(${o * 790}px) translateZ(${-Math.abs(o) * 420}px) rotateY(${-o * 46}deg) scale(${1 + act * Math.sin(Math.min(1, Math.max(0, fr - A[i]) / 50) * 3) * 0.03})`, zIndex: 10 - Math.round(Math.abs(o) * 3)}}>
      <svg viewBox="-50 -50 100 100" width={780} style={{position: 'absolute', left: 20, top: -230 * act + 20, transform: `rotate(${fr * 7}deg)`}}><circle r={50} fill="#0d0d11" />{[46, 41, 36, 31, 26].map((r) => <circle key={r} r={r} fill="none" stroke="#2c2c35" strokeWidth={0.7} />)}<path d="M0 0 L38 -30 A48 48 0 0 1 48 -4Z" fill="#fff" opacity={0.08} /><circle r={15} fill={GOLD} /><circle r={2.4} fill="#000" /></svg>
      <div style={{position: 'absolute', inset: 0, borderRadius: 26, overflow: 'hidden', boxShadow: '0 50px 100px #000c', border: '8px solid #fff'}}><Sequence from={Math.max(0, A[i] - 6)} layout="none"><Clip id={id} rate={rate} /></Sequence><div style={{position: 'absolute', inset: 0, background: 'linear-gradient(125deg, #ffffff44, transparent 30%)'}} /></div></div>;})}
    {D.map(([id, name], i) => <Slam key={id} t={name} at={[t(62.88), t(63.88), t(65.86)][i]} to={[A[1] - 2, A[2] - 2, 999][i]} y={1310} size={i === 1 ? 190 : 260} color={PAPER} step={0.5} />)}
    <div style={{position: 'absolute', left: 190, right: 190, top: 1590, height: 12, borderRadius: 6, background: '#ffffff33'}}><div style={{width: `${(fr * 2.6) % 100}%`, height: '100%', background: GOLD, borderRadius: 6}} /></div>
  </AbsoluteFill>;
};

export const Marquee: React.FC<P> = () => {
  const fr = useCurrentFrame();
  return <AbsoluteFill style={{background: '#050608'}}><div style={{position: 'absolute', left: 0, top: 380, width: 1080, height: 1160, transform: `scale(${1.34 - 0.24 * ip(fr, 0, 36)})`, maskImage: 'linear-gradient(transparent, #000 14%, #000 78%, transparent)', WebkitMaskImage: 'linear-gradient(transparent, #000 14%, #000 78%, transparent)'}}><Clip id="mar" style={{filter: 'brightness(1.3)'}} /></div><AbsoluteFill style={{background: 'conic-gradient(from 150deg at 50% -5%, transparent, #ffe6ac33 14deg, transparent 26deg, #ffe6ac33 40deg, transparent 56deg)', opacity: 0.8}} /></AbsoluteFill>;
};

/* 20. 2022 → hozirgacha */
export const Years: React.FC<P> = () => {
  const fr = useCurrentFrame(); const t = at0(69.3); const b = t(70.85); const k = ip(fr, b - 5, b + 7);
  return <AbsoluteFill style={{background: INK}}>{[2022, 2023, 2024, 2025, 2026].map((y, i) => {const s = i ? ip(fr, b + (i - 1) * 3, b + 8 + (i - 1) * 3) : 1; const h = i ? 384 : 1920 - 1536 * k; return <div key={y} style={{position: 'absolute', left: 0, width: 1080, top: i * 384, height: h, overflow: 'hidden', transform: `translateX(${(1 - s) * (i % 2 ? 1100 : -1100)}px)`, borderBottom: `8px solid ${INK}`, boxSizing: 'border-box'}}>
    <Clip id={`y${y - 2000}`} style={{transform: `scale(${1.05 + fr * 0.0015})`}} /><AbsoluteFill style={{background: 'linear-gradient(90deg, rgba(6,4,14,.8), transparent 62%)'}} />
    <div style={{position: 'absolute', left: 60, top: i ? 60 : 700 * (1 - k) + 60 * k, ...Ant, fontSize: i ? 200 : 460 - 260 * k, lineHeight: 1.15, color: i ? PAPER : GOLD, textShadow: '0 10px 40px #000'}}>{y}</div></div>;})}</AbsoluteFill>;
};

/* 21. Shuhrat cho‘qqisi */
export const Peak: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const k = ip(fr, 0, 40, 0, 1, Easing.bezier(0.2, 0.7, 0.2, 1)); const Y = (d: number) => (1 - k) * -1100 * d;
  const cloud = (i: number) => <g key={i} opacity={0.5 + random(`co${i}`) * 0.4} transform={`translate(${((random(`cx${i}`) * 1400 + fr * (2 + random(`cv${i}`) * 4)) % 1500) - 250} ${1180 + random(`cy${i}`) * 560}) scale(${1.4 + random(`cs${i}`) * 1.8})`}><ellipse rx={130} ry={34} fill="#fff" /><ellipse cx={-50} cy={-22} rx={58} ry={38} fill="#fff" /><ellipse cx={36} cy={-34} rx={72} ry={50} fill="#fff" /></g>;
  return <AbsoluteFill style={{background: 'linear-gradient(#1b2350, #6b4d93 38%, #f0906a 66%, #ffd9a0)'}}>
    <AbsoluteFill style={{background: 'radial-gradient(38% 24% at 50% 40%, #ffe9b8cc, transparent)'}} />
    <Svg style={{transform: `translateY(${Y(0.25)}px)`}}><path d="M-60 1500 L180 1050 L330 1230 L560 930 L760 1220 L930 1010 L1180 1480 L1180 2400 L-60 2400Z" fill="#5b4a86" /></Svg>
    <Svg style={{transform: `translateY(${Y(0.5)}px)`}}>{[0, 1, 2, 3].map(cloud)}</Svg>
    <div style={{position: 'absolute', inset: 0, transform: `translateY(${Y(1)}px) scale(${1.25 - 0.2 * k})`, transformOrigin: '50% 55%'}}><div style={{position: 'absolute', left: -400, right: -400, top: 1915, height: 2000, background: '#241c3f'}} /><Svg><path d="M540 960 L700 1190 L760 1170 L930 1480 L1240 2000 L-160 2000 L170 1460 L300 1270 L350 1290Z" fill="#241c3f" /><path d="M540 960 L700 1190 L640 1240 L590 1160 L545 1260 L480 1170 L420 1270 L350 1290Z" fill="#f4f1ff" /><path d="M540 960 L700 1190 L640 1240 L590 1160 L560 1190Z" fill="#c8bfe6" /></Svg>
      <Img src={staticFile('cut/peak.png')} style={{position: 'absolute', width: 205, left: 540 - 112, top: 318, filter: 'drop-shadow(0 0 26px #ffe9b8)'}} /></div>
    <Svg style={{transform: `translateY(${Y(1.5) + 190}px)`}}>{[4, 5, 6, 7, 8, 9].map(cloud)}</Svg>
    <Slam t="SHUHRAT" at={at0(75.1)(75.95)} to={len + 20} y={1270} size={330} color={GOLD} step={0.5} /><Tag t="CHO‘QQISIDA" at={at0(75.1)(76.44)} to={len + 20} y={1640} size={72} bg={PAPER} />
  </AbsoluteFill>;
};

/* 22. Gitara: qalamdan kapodastr, uzilgan sim */
export const Strings: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const t = at0(79.95); const cut = t(81.78); const pen = pop(fr - 3, 13, 150); const g = fr - cut;
  const X = [165, 315, 465, 615, 765, 915];
  const lab = (x: string, at: number, l: number, y: number, dir: number) => {const k = ip(fr, at, at + 8); return k > 0 ? <div style={{position: 'absolute', left: l, top: y, ...Mon, fontSize: 54, background: GOLD, color: INK, padding: '12px 28px', borderRadius: 12, clipPath: `inset(0 ${dir > 0 ? (1 - k) * 100 : 0}% 0 ${dir < 0 ? (1 - k) * 100 : 0}%)`}}>{x}</div> : null;};
  return <AbsoluteFill style={{background: 'linear-gradient(90deg, #1c0f08, #4a2a17 12%, #5c3620 50%, #4a2a17 88%, #1c0f08)'}}>
    <div style={{position: 'absolute', inset: 0, transform: `scale(${1.28 - 0.24 * ip(fr, 0, 30)}) rotate(${-4 + fr * 0.05}deg)`}}><Svg>
      {Array.from({length: 22}, (_, i) => <path key={i} d={`M${i * 54 - 20} -200 q${random(`wg${i}`) * 50 - 25} 1100 ${random(`wh${i}`) * 30} 2400`} stroke="#2a1509" strokeWidth={3 + random(`wi${i}`) * 9} opacity={0.28} fill="none" />)}
      {[150, 700, 1180, 1610].map((y) => <g key={y}><rect x={-100} y={y} width={1280} height={26} fill="#c9c1b2" /><rect x={-100} y={y} width={1280} height={8} fill="#fff" opacity={0.7} /><rect x={-100} y={y + 26} width={1280} height={18} fill="#000" opacity={0.35} /></g>)}
      <circle cx={540} cy={950} r={46} fill="#e9dfc8" /><circle cx={540} cy={1400} r={46} fill="#e9dfc8" />
      {X.map((x, i) => {const w = 15 - i * 1.7; if (i === 3 && g >= 0) {const q = Math.min(1, g / 7); const c = Math.sin(g * 1.3) * 60 * Math.exp(-g / 9); return <g key={i} fill="none" stroke="#fff1b8" strokeWidth={w + 5} style={{filter: 'drop-shadow(0 0 16px #ffb52e)'}} strokeLinecap="round"><path d={`M${x} -200 L${x} ${880 - q * 120} q${90 * q + c} ${130} ${200 * q + c} ${20} q${40} ${-120} ${-70 * q} ${-60}`} /><path d={`M${x} 2200 L${x} ${1200 + q * 260} q${-110 * q - c} ${-170} ${-240 * q - c} ${10} q${-20} ${110} ${90 * q} ${50}`} /></g>;}
        const v = (i === 3 ? 14 : 7) * Math.sin(fr * 2.6 + i * 1.7) * (i === 3 ? 1 : 0.7); return <g key={i}><path d={`M${x + 9} 560 Q${x + 9 + v} 1300 ${x + 9} 2200`} stroke="#000" opacity={0.3} strokeWidth={w} fill="none" /><path d={`M${x} -200 L${x} 560 Q${x + v * 2} 1300 ${x} 2200`} stroke={i < 3 ? '#d9b06a' : '#f3ead6'} strokeWidth={w} fill="none" /></g>;})}
      <g transform={`translate(${(1 - pen) * 1400} 0)`}><rect x={10} y={470} width={960} height={90} fill="#000" opacity={0.3} /><rect x={-60} y={440} width={1000} height={88} fill="#f2b632" /><rect x={-60} y={440} width={1000} height={28} fill="#ffd66b" /><rect x={-60} y={500} width={1000} height={28} fill="#c98a14" /><polygon points="940,440 1070,484 940,528" fill="#efd2a2" /><polygon points="1028,470 1075,484 1028,498" fill="#222" />
        {[90, 120, 860, 890].map((x, i) => <path key={x} d={`M${x} 405 q${i % 2 ? 26 : -26} 80 0 160`} stroke={i % 2 ? '#ff8f9c' : '#e3485c'} strokeWidth={18} fill="none" strokeLinecap="round" />)}</g>
    </Svg></div>
    {lab('QALAM', t(80.3), 120, 300, 1)}{lab('PUL REZINASI', t(80.75), 560, 640, 1)}
    {g >= 0 && g < 9 ? <AbsoluteFill style={{background: `radial-gradient(40% 26% at 57% 46%, #fff, transparent)`, opacity: 1 - g / 9}} /> : null}
    <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(10,4,2,.85) 8%, transparent 46%)'}} />
    <Slam t="SIMI UZILSA HAM" at={cut} to={len + 20} y={1330} size={270} color={PAPER} from="big" step={0.3} />
  </AbsoluteFill>;
};

/* 23. Ishtiyoq olovi (arxiv) */
export const Fire: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const t = at0(82.9);
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 100%, #ff7a1a, #5a1503 55%, #140402)'}}>
    <div style={{position: 'absolute', left: 135, top: 230, width: 810, height: 1140, transform: `rotate(${-2.5 + fr * 0.04}deg) scale(${1 + fr * 0.0014})`, border: '18px solid #fff8ea', borderBottomWidth: 18, boxShadow: '0 0 130px #ff7a1a', overflow: 'hidden', boxSizing: 'border-box'}}><Clip id="fire" style={{filter: 'contrast(1.1) saturate(1.15)'}} /></div>
    <Svg style={{filter: 'blur(9px)'}}>{Array.from({length: 13}, (_, i) => {const x = i * 90; const h = 260 + Math.sin(fr / 2.3 + i * 1.9) * 90 + random(`fl${i}`) * 180; const w = Math.sin(fr / 3 + i) * 40; return <g key={i}><path d={`M${x - 110} 1960 Q${x - 90} ${1900 - h * 0.5} ${x + w} ${1900 - h} Q${x + 90} ${1900 - h * 0.5} ${x + 110} 1960Z`} fill={['#ff5a0a', '#ff8a1e', '#ffb52e'][i % 3]} opacity={0.75} /><path d={`M${x - 50} 1960 Q${x - 40} ${1920 - h * 0.25} ${x + w * 0.6} ${1920 - h * 0.55} Q${x + 40} ${1920 - h * 0.25} ${x + 50} 1960Z`} fill="#fff0a8" opacity={0.7} /></g>;})}</Svg>
    <Dust n={46} c="#ffd07a" up seed="em" max={8} /><Slam t="ISHTIYOQ" at={t(83.6)} to={len + 20} y={1230} size={380} color="#fff" from="big" step={0.4} />
    <Tag t="BOR EDI" at={t(84.1)} to={len + 20} y={1620} size={74} />
  </AbsoluteFill>;
};

/* 24. Hozir hamma sharoit bor */
export const Studio: React.FC<P> = () => {
  const fr = useCurrentFrame(); const t = at0(84.7); const A = [0, t(85.2), t(85.6)]; const N = ['STUDIYA', 'CHOLG‘U', 'SHAROIT'];
  return <AbsoluteFill style={{background: 'radial-gradient(#1d2a44, #070a14)'}}>{['t3', 't2', 't1'].map((id, i) => {const s = pop(fr - A[i], 13, 190); const c = pop(fr - A[i] - 7, 9, 260); return fr < A[i] ? null : <div key={id} style={{position: 'absolute', left: 60, top: 235 + i * 500, width: 960, height: 470, transform: `translateX(${(1 - s) * (i % 2 ? 1 : -1) * 1100}px) rotate(${(1 - s) * 8}deg)`, borderRadius: 30, overflow: 'hidden', boxShadow: '0 30px 70px #000'}}><Sequence from={A[i]} layout="none"><Clip id={id} style={{transform: `scale(${1.06 + fr * 0.001})`, filter: 'brightness(1.12)'}} /></Sequence><AbsoluteFill style={{background: 'linear-gradient(90deg, rgba(5,8,18,.82), transparent 75%)'}} />
    <div style={{position: 'absolute', left: 50, bottom: 30, ...Ant, fontSize: 150, lineHeight: 1.15, color: PAPER}}>{N[i]}</div><svg viewBox="0 0 100 100" width={150} style={{position: 'absolute', right: 40, top: 40, transform: `scale(${c})`}}><circle cx={50} cy={50} r={48} fill="#2fd573" /><path d="M26 52 L44 69 L76 33" stroke="#fff" strokeWidth={13} fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg></div>;})}</AbsoluteFill>;
};

/* 25. Savol: ha / yo‘q */
export const Vote: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const t = at0(88.85); const sw = Math.sin(fr / 9) * 0.5 * ip(fr, t(90.7), t(91.2)); const a = pop(fr - t(91.2), 9, 220), b = pop(fr - t(91.5), 9, 220);
  return <AbsoluteFill style={{background: INK}}>
    <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: 540 + sw * 160, background: 'linear-gradient(#1f9d63, #07402a)'}} /><div style={{position: 'absolute', right: 0, top: 0, bottom: 0, width: 540 - sw * 160, background: 'linear-gradient(#d22f45, #500b18)'}} />
    <div style={{position: 'absolute', left: 540 + sw * 160 - 6, top: 0, bottom: 0, width: 12, background: PAPER}} />
    <div style={{position: 'absolute', left: -200, top: 905, width: 1480, height: 800, transform: `scale(1.32) rotate(${sw * 3}deg)`, transformOrigin: '50% 100%', filter: 'drop-shadow(0 20px 50px #0009)'}}><Matte id="duel" rate={0.85} /></div>
    <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(6,4,10,.9) 14%, transparent 44%)'}} />
    <Slam t="NOTA BILISH" at={t(90.72)} to={len + 20} y={190} size={250} color={PAPER} step={0.4} /><Slam t="SHARTMI?" at={t(91.46)} to={len + 20} y={450} size={310} color={GOLD} from="big" step={0.35} />
    {fr < t(90.7) ? <Slam t="SIZNINGCHA…" at={2} to={t(90.66)} y={330} size={290} color={PAPER} step={0.6} /> : null}
    {[['HA', a, 60, '#2fd573'], ['YO‘Q', b, 600, RED]].map(([w, s, l, c]: any) => s > 0.01 ? <div key={w} style={{position: 'absolute', left: l, top: 1450, width: 420, height: 210, borderRadius: 50, background: c, ...Ant, fontSize: 160, lineHeight: '200px', textAlign: 'center', color: '#fff', transform: `scale(${s})`, boxShadow: 'inset 0 -16px 0 #0003, 0 30px 60px #0009'}}>{w}</div> : null)}
  </AbsoluteFill>;
};

export const Comment: React.FC<{at: number}> = ({at}) => {
  const fr = useCurrentFrame() - at; if (fr < 0) return null; const s = pop(fr, 13, 170); const x = 'Nota bilish shartmi?'; const n = Math.floor(Math.max(0, fr - 6) * 0.62);
  return <><div style={{position: 'absolute', left: 60, top: 1300, width: 960, boxSizing: 'border-box', background: '#fff', borderRadius: 90, padding: '40px 50px', display: 'flex', alignItems: 'center', gap: 30, transform: `translateY(${(1 - s) * 400}px)`, boxShadow: '0 30px 80px #000a'}}><svg viewBox="0 0 100 100" width={96}><circle cx={50} cy={50} r={50} fill={RED} /><path d="M26 32 h48 v32 h-26 l-14 14 v-14 h-8Z" fill="#fff" /></svg><div style={{...Mon, fontSize: 58, color: INK, whiteSpace: 'nowrap'}}>{x.slice(0, n)}<span style={{opacity: fr % 10 < 6 ? 1 : 0, color: RED}}>|</span></div></div><Slam t="IZOHDA YOZING" at={at + 5} to={at + 999} y={1040} size={230} color={GOLD} step={0.4} /></>;
};
