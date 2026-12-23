import React, {useMemo} from 'react';
import {AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {geoMercator, geoPath, geoGraticule10} from 'd3-geo';
import {feature} from 'topojson-client';
import world from 'world-atlas/countries-50m.json';
import {BODY, C, Cam, DISPLAY, Dust, FPS, Rise, Slam, clamp, inOut, out, useP, useSpring} from './lib';

/** Odometer: every digit rolls separately and lands exactly on the target. */
export const Odometer: React.FC<{value: string; at: number; dur: number; size: number; color?: string}> = ({value, at, dur, size, color = C.gold}) => {
  const fr = useCurrentFrame();
  const h = size * 1.14;
  return (
    <div style={{display: 'flex', fontFamily: DISPLAY, fontSize: size, lineHeight: `${h}px`, color}}>
      {[...value].map((d, i) => {
        const end = 10 * (i + 1) + Number(d);
        const p = interpolate(fr, [at * FPS, (at + dur * (0.7 + (0.3 * i) / value.length)) * FPS], [0, 1], {...clamp, easing: Easing.bezier(0.2, 0.7, 0.1, 1)});
        const v = Math.max(0, (1 - p) * 5 * Math.min(1, (fr - at * FPS) / 4));
        return (
          <div key={i} style={{height: h, overflow: 'hidden'}}>
            <div style={{transform: `translateY(${-p * end * h}px)`, filter: v > 0.6 ? `blur(${v}px)` : undefined}}>
              {Array.from({length: end + 1}, (_, k) => <div key={k} style={{height: h}}>{k % 10}</div>)}
            </div>
          </div>
        );
      })}
    </div>
  );
};

/** Camera dives from Eurasia to Tashkent. Real geodata (Natural Earth 1:50m). */
export const TashkentMap: React.FC<{dur: number}> = ({dur}) => {
  const fr = useCurrentFrame();
  const fc = useMemo(() => (feature(world as any, (world as any).objects.countries) as any).features as any[], []);
  const p = interpolate(fr, [0, dur * FPS * 0.72], [0, 1], {...clamp, easing: Easing.bezier(0.6, 0, 0.15, 1)});
  const scale = Math.exp(Math.log(560) + (Math.log(6800) - Math.log(560)) * p);
  const lon = 62 + (69.24 - 62) * p, lat = 42 + (41.1 - 42) * p;
  const proj = geoMercator().center([lon, lat]).scale(scale).translate([540, 900]).clipExtent([[-60, -60], [1140, 1980]]);
  const path = geoPath(proj);
  const [px, py] = proj([69.24, 41.3])!;
  const uz = fc.find((c) => c.properties.name === 'Uzbekistan');
  const pin = useSpring(dur * 0.42, 11, 200);
  return (
    <AbsoluteFill style={{background: '#0d1420'}}>
      <div style={{position: 'absolute', inset: 0, transform: `perspective(1600px) rotateX(${24 - 14 * p}deg) scale(1.42)`}}>
        <svg width={1080} height={1920}>
          <defs><radialGradient id="uzg"><stop offset="0" stopColor="#ffd479" /><stop offset="1" stopColor="#d98a18" /></radialGradient></defs>
          <path d={path(geoGraticule10()) ?? ''} fill="none" stroke="#24344d" strokeWidth={1.5} />
          {fc.map((c, i) => <path key={i} d={path(c) ?? ''} fill="#1c2a40" stroke="#3d5475" strokeWidth={1.6} />)}
          <path d={path(uz) ?? ''} fill="url(#uzg)" stroke="#fff3d6" strokeWidth={4} opacity={0.92} />
          {[0, 1, 2].map((k) => {
            const q = ((fr + k * 9) % 27) / 27;
            return <circle key={k} cx={px} cy={py} r={20 + q * 170 * pin} fill="none" stroke={C.red} strokeWidth={7 * (1 - q)} opacity={pin * (1 - q)} />;
          })}
          <circle cx={px} cy={py} r={24 * pin} fill={C.red} stroke="#fff" strokeWidth={7} />
        </svg>
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 1040, display: 'flex', justifyContent: 'center'}}>
        <Slam t="Toshkent" at={dur * 0.4} size={230} />
      </div>
    </AbsoluteFill>
  );
};

/** Text sits between the blurred plate and the cut-out person. */
export const Depth: React.FC<{img: string; cut: string; dur: number; children: React.ReactNode; bg?: string; px?: number; scale?: number; y?: number}> = ({img, cut, dur, children, bg, px = 26, scale = 1, y = 0}) => {
  const fr = useCurrentFrame();
  const p = fr / (dur * FPS);
  return (
    <AbsoluteFill style={{background: bg ? undefined : C.ink, overflow: 'hidden'}}>
      {bg ? <AbsoluteFill style={{background: bg}} /> : <Img src={staticFile(img)} style={{width: '100%', height: '100%', objectFit: 'cover', filter: 'blur(30px) brightness(.6) saturate(.85)', transform: `scale(${1.18 + p * 0.03}) translateX(${-px * (p - 0.5)}px)`}} />}
      <Dust n={16} />
      <AbsoluteFill>{children}</AbsoluteFill>
      <Img src={staticFile(cut)} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', transformOrigin: '50% 100%', transform: `translate(${px * 1.6 * (p - 0.5)}px,${y}px) scale(${scale * (1.03 + p * 0.07)})`, filter: 'drop-shadow(0 20px 50px rgba(0,0,0,.6))'}} />
    </AbsoluteFill>
  );
};

export const DateCard: React.FC = () => {
  const s = useSpring(0, 13, 210);
  const flip = useP(0.1, 0.55, inOut);
  const card: React.CSSProperties = {position: 'absolute', inset: 0, borderRadius: 54, background: C.ivory, display: 'flex', flexDirection: 'column', alignItems: 'center', overflow: 'hidden', backfaceVisibility: 'hidden'};
  const Face: React.FC<{d: string}> = ({d}) => (
    <><div style={{width: '100%', background: C.red, height: 170, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: DISPLAY, color: '#fff', fontSize: 110, letterSpacing: 8}}>IYUN</div>
      <div style={{fontFamily: DISPLAY, fontSize: 480, lineHeight: '560px', color: C.ink}}>{d}</div></>
  );
  return (
    <div style={{position: 'absolute', left: 230, top: 560, width: 620, height: 730, perspective: 1500, transform: `scale(${s}) rotate(${(1 - s) * -20 - 3}deg)`}}>
      <div style={{...card, boxShadow: '0 60px 120px rgba(0,0,0,.6)'}}><Face d="2" /></div>
      <div style={{...card, transformOrigin: '50% 0', transform: `rotateX(${flip * 178}deg)`}}><Face d="1" /></div>
    </div>
  );
};

/** Vertical timeline whose line keeps drawing across three shots. */
export const Path3: React.FC<{total: number}> = ({total}) => {
  const fr = useCurrentFrame();
  const items: [number, string, string][] = [[0.05, 'SAN’AT', 'KOLLEJI'], [1.5, 'SAN’AT VA', 'MADANIYAT INSTITUTI'], [3.85, 'AKTYORLIK', '']];
  const line = interpolate(fr, [0, 0.4 * FPS, 1.45 * FPS, 1.9 * FPS, 3.8 * FPS, 4.2 * FPS, total * FPS], [0, 40, 60, 330, 350, 640, 660], clamp);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(8,7,10,.92) 12%, rgba(8,7,10,.6) 45%, transparent 66%)'}} />
      <div style={{position: 'absolute', left: 97, top: 900, width: 8, height: line, borderRadius: 4, background: C.gold, boxShadow: `0 0 30px ${C.gold}`}} />
      {items.map(([t, a, b], i) => {
        const past = i < 2 && fr > (items[i + 1][0]) * FPS;
        return <Node key={i} t={t} y={870 + i * 290} a={a} b={b} dim={past} big={i === 2} />;
      })}
    </AbsoluteFill>
  );
};
const Node: React.FC<{t: number; y: number; a: string; b: string; dim: boolean; big: boolean}> = ({t, y, a, b, dim, big}) => {
  const s = useSpring(t, 10, 220);
  return (
    <div style={{position: 'absolute', left: 70, top: y, display: 'flex', alignItems: 'flex-start', opacity: dim ? 0.6 : 1}}>
      <div style={{width: 62, height: 62, marginTop: 14, borderRadius: '50%', background: C.gold, border: `10px solid ${C.ink}`, boxShadow: `0 0 0 5px ${C.gold}`, transform: `scale(${s})`}} />
      <div style={{marginLeft: 44}}>
        <Rise t={a} at={t} size={big ? 170 : 104} color={big ? C.gold : C.ivory} />
        {b ? <Rise t={b} at={t + 0.12} size={b.length > 10 ? 88 : 104} color={C.gold} /> : null}
      </div>
    </div>
  );
};

/** The straight road versus the crossed-out turns. */
export const Road: React.FC = () => {
  const d1 = useP(0.1, 1.5, inOut), d2 = useP(0.35, 0.85), x = useSpring(0.95, 9, 260);
  const main = 'M540 1660 C540 1400 540 1200 540 980 L540 520';
  const l = 'M540 1300 C500 1130 300 1130 190 940', r = 'M540 1180 C590 1030 790 1040 890 860';
  const Cross = ({cx, cy}: {cx: number; cy: number}) => (
    <g transform={`translate(${cx} ${cy}) scale(${x}) rotate(45)`}><rect x={-75} y={-14} width={150} height={28} rx={14} fill={C.red} /><rect x={-14} y={-75} width={28} height={150} rx={14} fill={C.red} /></g>
  );
  return (
    <AbsoluteFill>
      <svg width={1080} height={1920}>
        {[l, r].map((d) => <path key={d} d={d} pathLength={1} fill="none" stroke="#8b8794" strokeWidth={30} strokeLinecap="round" strokeDasharray={`${d2} 1`} />)}
        <path d={main} pathLength={1} fill="none" stroke={C.gold} strokeWidth={110} opacity={0.2} strokeLinecap="round" strokeDasharray={`${d1} 1`} />
        <path d={main} pathLength={1} fill="none" stroke={C.gold} strokeWidth={46} strokeLinecap="round" strokeDasharray={`${d1} 1`} />
        <g transform={`translate(540 ${1660 - d1 * 1140})`}><path d="M0 -120 L95 50 L0 5 L-95 50 Z" fill={C.ivory} /></g>
        <Cross cx={190} cy={940} /><Cross cx={890} cy={860} />
      </svg>
      <div style={{position: 'absolute', top: 250, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}><Rise t="To‘g‘ri yo‘l" at={0.95} size={190} color={C.gold} /></div>
    </AbsoluteFill>
  );
};

/** Empty-talk bubbles hit a ring and break. */
export const Shield: React.FC = () => {
  const fr = useCurrentFrame();
  const ring = useSpring(0.05, 12, 150);
  const list = [[-1, 0.35, 640], [1, 0.62, 860], [-1, 0.95, 1130], [1, 1.25, 560], [-1, 1.55, 820], [1, 1.8, 1080]];
  const hit = Math.max(...list.map(([, t]) => { const k = fr - (t + 0.3) * FPS; return k >= 0 ? Math.exp(-k / 4) : 0; }));
  return (
    <AbsoluteFill>
      <svg width={1080} height={1920} style={{position: 'absolute'}}>
        <circle cx={540} cy={880} r={(395 + hit * 14) * ring} fill="rgba(255,194,74,.07)" stroke={C.gold} strokeWidth={8 + hit * 16} style={{filter: `drop-shadow(0 0 ${18 + hit * 50}px ${C.gold})`}} />
        <circle cx={540} cy={880} r={435 * ring} fill="none" stroke={C.gold} opacity={0.4} strokeWidth={3} strokeDasharray="18 26" transform={`rotate(${fr * 1.4} 540 880)`} />
      </svg>
      {list.map(([s, t, y], i) => {
        const k = fr - t * FPS;
        if (k < 0) return null;
        const p = Math.min(1, k / 9), b = Math.max(0, k - 9);
        const edge = Math.sqrt(Math.max(0, 395 ** 2 - (y - 880) ** 2));
        const x = 540 + s * (interpolate(p, [0, 1], [900, edge + 70]) + b * 17);
        return (
          <div key={i} style={{position: 'absolute', left: x - 105, top: y - 65 + b * b * 0.7, width: 210, height: 130, borderRadius: 44, background: '#e9e6ee', opacity: interpolate(b, [0, 16], [1, 0], clamp), transform: `rotate(${s * b * 7}deg) scale(${1 - b * 0.02})`, display: 'flex', gap: 18, alignItems: 'center', justifyContent: 'center', boxShadow: '0 20px 40px rgba(0,0,0,.45)'}}>
            {[0, 1, 2].map((q) => <div key={q} style={{width: 28, height: 28, borderRadius: 14, background: b ? C.red : '#55505f'}} />)}
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

/** Anonymous figures that lose their nerve and back away. */
export const Backing: React.FC = () => {
  const fr = useCurrentFrame();
  const come = useP(0, 0.75, Easing.out(Easing.cubic)), go = useP(1.35, 2.7, Easing.in(Easing.cubic));
  return (
    <AbsoluteFill>
      {[[135, 0.95], [955, 1.0], [300, 0.72], [800, 0.74]].map(([x, s], i) => {
        const dir = x < 540 ? -1 : 1;
        const z = s * (0.55 + 0.45 * come) * (1 - go * 0.55);
        const tremble = come > 0.95 ? Math.sin(fr * 2.4 + i) * 5 * (1 - go) : 0;
        return (
          <svg key={i} viewBox="0 0 300 700" style={{position: 'absolute', left: x - 260 + dir * go * 330 + tremble, top: 560, width: 520, height: 1210, transformOrigin: '50% 40%', transform: `scale(${z})`, filter: `blur(${3 + go * 9}px)`, opacity: come * (1 - go * 0.85)}}>
            <path d="M150 20c40 0 62 32 60 74-2 38-18 62-30 74v26c60 14 100 34 108 96l12 410H0l12-410c8-62 48-82 108-96v-26c-12-12-28-36-30-74-2-42 20-74 60-74z" fill="#0d070b" stroke="#ff6673" strokeOpacity={0.95} strokeWidth={6} />
          </svg>
        );
      })}
    </AbsoluteFill>
  );
};

/** Three film strips running at different speeds. */
export const FilmWall: React.FC<{imgs: string[]}> = ({imgs}) => {
  const fr = useCurrentFrame();
  const inn = useP(0, 0.7);
  return (
    <AbsoluteFill style={{background: '#08070a', perspective: 1700}}>
      <div style={{position: 'absolute', inset: -260, display: 'flex', gap: 34, justifyContent: 'center', transform: `rotateX(16deg) rotateZ(${-11 + inn * 3}deg) scale(${1.5 - inn * 0.35 + fr * 0.0006})`}}>
        {[0, 1, 2].map((c) => (
          <div key={c} style={{width: 420, position: 'relative', background: '#000', padding: '0 42px', transform: `translateY(${(c % 2 ? 1 : -1) * (fr * 7 + (1 - inn) * -900) - (c % 2 ? 1500 : 200)}px)`, height: 4400}}>
            {[6, 392].map((l) => <div key={l} style={{position: 'absolute', left: l, top: 0, bottom: 0, width: 22, background: 'repeating-linear-gradient(#cfc8ba 0 26px, transparent 26px 54px)', opacity: 0.75}} />)}
            {Array.from({length: 10}, (_, k) => <Img key={k} src={staticFile(imgs[(k + c * 3) % imgs.length])} style={{display: 'block', width: 336, height: 420, objectFit: 'cover', objectPosition: '50% 25%', marginBottom: 14, borderRadius: 6}} />)}
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

/** Curved wall of clip covers: they pop in one after another. */
export const ClipWall: React.FC<{imgs: string[]}> = ({imgs}) => {
  const fr = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 50%, #3a1020, #0a0709 70%)', perspective: 1400}}>
      <div style={{position: 'absolute', inset: '-180px -330px', transformStyle: 'preserve-3d', transform: `rotateY(${-17 + fr * 0.33}deg) rotateX(7deg) scale(${1.14 - fr * 0.0011})`, display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 26, alignContent: 'center'}}>
        {Array.from({length: 24}, (_, i) => {
          const o = (i * 7) % 24;
          const s = interpolate(fr, [o * 0.55, o * 0.55 + 8], [0, 1], {...clamp, easing: Easing.out(Easing.back(1.7))});
          return <Img key={i} src={staticFile(imgs[(i * 5 + Math.floor(i / 8) * 3) % imgs.length])} style={{width: '100%', aspectRatio: '16/9', objectFit: 'cover', borderRadius: 22, transform: `scale(${s})`, boxShadow: '0 26px 50px rgba(0,0,0,.6)'}} />;
        })}
      </div>
    </AbsoluteFill>
  );
};

export const Count: React.FC<{v: string; unit: string; sub?: string; dur: number; plus?: string}> = ({v, unit, dur, plus}) => {
  const s = useSpring(0.05, 14, 200);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: 'radial-gradient(62% 38% at 50% 49%, rgba(8,7,10,.93), rgba(8,7,10,.55) 65%, transparent)'}} />
      <div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', transform: `scale(${0.7 + 0.3 * s})`}}>
        <div style={{display: 'flex', alignItems: 'center'}}>
          {plus === '~' ? <span style={{fontFamily: DISPLAY, fontSize: 300, color: C.gold}}>~</span> : null}
          <Odometer value={v} at={0.05} dur={dur} size={520} />
          {plus === '+' ? <span style={{fontFamily: DISPLAY, fontSize: 340, color: C.gold}}>+</span> : null}
        </div>
        <Rise t={unit} at={dur * 0.8} size={132} />
      </div>
    </AbsoluteFill>
  );
};

/** Voice bars driven by a deterministic oscillator. */
export const Bars: React.FC = () => {
  const fr = useCurrentFrame();
  return (
    <div style={{position: 'absolute', left: 90, right: 90, top: 1330, height: 260, display: 'flex', alignItems: 'center', gap: 12}}>
      {Array.from({length: 37}, (_, i) => {
        const e = Math.exp(-(((i - 18) / 11) ** 2));
        const h = 16 + e * 210 * Math.abs(Math.sin(fr * 0.42 + i * 0.9) * Math.cos(fr * 0.19 + i * 0.37)) * Math.min(1, fr / 7);
        return <div key={i} style={{flex: 1, height: h, borderRadius: 9, background: i % 2 ? C.gold : C.ivory}} />;
      })}
    </div>
  );
};

export const CommentBar: React.FC = () => {
  const fr = useCurrentFrame();
  const s = useSpring(0, 13, 190);
  const press = useP(0.95, 1.1);
  const blink = Math.floor(fr / 8) % 2;
  return (
    <div style={{position: 'absolute', left: 70, right: 70, top: 1130, transform: `translateY(${(1 - s) * 500}px)`}}>
      <div style={{display: 'flex', alignItems: 'center', height: 176, borderRadius: 88, background: C.ivory, padding: '0 24px 0 60px', boxShadow: '0 40px 90px rgba(0,0,0,.55)'}}>
        <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 60, color: C.ink, flex: 1}}>{'Izohlarda yozing'.slice(0, Math.max(0, Math.floor((fr - 4) / 1.4)))}<span style={{opacity: blink, color: C.red}}>|</span></div>
        <div style={{width: 128, height: 128, borderRadius: 64, background: C.red, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${1 + 0.22 * Math.sin(press * Math.PI)})`}}>
          <svg width={64} height={64} viewBox="0 0 24 24"><path d="M12 21V4M12 4l-7 7M12 4l7 7" stroke="#fff" strokeWidth={3.4} fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>
        </div>
      </div>
    </div>
  );
};
export {Cam, out};
