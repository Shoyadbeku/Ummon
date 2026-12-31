import React from 'react';
import {AbsoluteFill, interpolate, random, useCurrentFrame} from 'remotion';
import {geoMercator, geoOrthographic, geoPath, geoInterpolate} from 'd3-geo';
import {feature} from 'topojson-client';
import world from 'world-atlas/countries-50m.json';
import {Bg, Card, Clip, GOLD, INK, NIGHT, Odo, PAPER, Pic, RED, Shade, Slam, Tag, Txt, camera, cl, ease, fit, io, pop, tw} from './fx';

export type Shot = {id: string; t: number; e: number; kind: string; tr: string; c: any[]; x: any[]; g: string; mv: string; p: any; label: string};
type P = {s: Shot; len: number; T: (t: number) => number};
const W = 1920, H = 1080;
const Cam: React.FC<{s: Shot; len: number; i?: number; mv?: string; style?: React.CSSProperties}> = ({s, len, i = 0, mv, style}) => {
  const fr = useCurrentFrame();
  return <AbsoluteFill style={{transform: camera(mv ?? s.mv, fr, len, s.id), ...style}}><Clip id={`${s.id}_${i}`} /></AbsoluteFill>;
};
const Blur: React.FC<{id: string; d?: number}> = ({id, d = 0.45}) => <AbsoluteFill><Clip id={id + '_b'} style={{transform: 'scale(1.12)'}} /><AbsoluteFill style={{background: `rgba(8,6,16,${d})`}} /></AbsoluteFill>;
const Low: React.FC<{t: string; at?: number}> = ({t, at = 8}) => <Tag t={t} at={at} x={64} y={64} size={34} center={false} />;

const Full: React.FC<P> = ({s, len}) => <><Cam s={s} len={len} /><Shade a={s.x.length ? 0.6 : 0.35} pos={s.x[0] && s.x[0][3] < 300 ? 't' : 'b'} />{s.p.low ? <Low t={s.p.low} /> : null}</>;

/* Shisha sinishi */
const Shatter: React.FC<P> = ({s, len, T}) => {
  const fr = useCurrentFrame(), at = T(s.p.at) + 3, k = Math.max(0, fr - at);
  const C = 6, R = 4, pt = (i: number, j: number) => [i === 0 ? 0 : i === C ? 100 : (i / C) * 100 + (random(`a${i}${j}`) - 0.5) * 11, j === 0 ? 0 : j === R ? 100 : (j / R) * 100 + (random(`b${i}${j}`) - 0.5) * 15];
  if (fr < at) return <><Cam s={s} len={len} /><Slam t="QOLIPLAR" at={4} y={170} size={150} />
    <svg viewBox="0 0 1920 1080" style={{position: 'absolute', opacity: fr > at - 5 ? 1 : 0}}>{Array.from({length: 14}, (_, i) => {const a = (i / 14) * 6.28; const r = tw(fr, at - 5, at, 0, 1100); return <path key={i} d={`M960 540 L${960 + Math.cos(a) * r * 0.5 + 30 * Math.sin(i * 3)} ${540 + Math.sin(a) * r * 0.5} L${960 + Math.cos(a + 0.08) * r} ${540 + Math.sin(a + 0.08) * r}`} stroke="#fff" strokeWidth={3} fill="none" opacity={0.85} />;})}</svg></>;
  return (
    <>
      <Bg c="#c2261a" b="#1a0610" />
      <Slam t="BUZIB TASHLAGAN" at={at + 1} y={500} size={230} color={GOLD} from="big" step={0.4} />
      {Array.from({length: C * R}, (_, q) => {
        const i = q % C, j = (q / C) | 0, p = [pt(i, j), pt(i + 1, j), pt(i + 1, j + 1), pt(i, j + 1)], cx = (p[0][0] + p[2][0]) / 2 - 50, cy = (p[0][1] + p[2][1]) / 2 - 50, v = 0.7 + random(`v${q}`);
        const z = k * 0.028 * v;
        return <AbsoluteFill key={q} style={{clipPath: `polygon(${p.map((a) => a[0] + '% ' + a[1] + '%').join(',')})`, transformOrigin: `${cx + 50}% ${cy + 50}%`, transform: `translate(${cx * k * 0.75 * v}px, ${cy * k * 0.55 * v + k * k * 1.7}px) rotate(${(random(`r${q}`) - 0.5) * k * 7}deg) scale(${1 + z})`, filter: 'brightness(1.12)'}}><Pic src="cut/h5.jpg" style={{width: W, height: H, transform: 'scale(1.09)'}} /></AbsoluteFill>;
      })}
    </>
  );
};

const Title: React.FC<P> = ({s, len}) => {
  const fr = useCurrentFrame(), k = ease(Math.min(1, fr / 22));
  return (
    <>
      <Blur id={`${s.id}_1`} d={0.35} />
      <AbsoluteFill style={{background: 'radial-gradient(50% 60% at 62% 50%, #ff2e5866, transparent 70%)'}} />
      <div style={{position: 'absolute', inset: 0, transform: `translateX(${-fr * 0.5}px)`}}>
        <Slam t="LOLA" at={2} x={620} y={330} size={430} color={PAPER} from="left" />
      </div>
      <Pic src="cut/t1.png" style={{width: 1920, height: 1080, left: 330 + (1 - k) * 300 - fr * 0.4, top: 30, transform: `scale(${1.02 + fr * 0.0009})`, filter: 'drop-shadow(-18px 10px 40px rgba(0,0,0,.6))'}} />
      <div style={{position: 'absolute', inset: 0, transform: `translateX(${fr * 0.5}px)`}}>
        <Slam t="YO‘LDOSHEVA" at={7} x={760} y={700} size={270} color={GOLD} max={1250} step={0.7} />
      </div>
      <Tag t="10 TA HAYRATLANARLI FAKT" at={34} x={150} y={855} size={42} center={false} bg={RED} color="#fff" />
    </>
  );
};

const Wall: React.FC<P> = ({s, len, T}) => {
  const fr = useCurrentFrame(), at = T(s.p.at), sh = fr > at ? Math.max(0.25, 1 - (fr - at) / 40) : 0;
  return (
    <AbsoluteFill style={{background: INK, perspective: 1500}}>
      <AbsoluteFill style={{transform: `rotateX(${interpolate(fr, [0, len], [16, 4])}deg) rotateY(${interpolate(fr, [0, len], [-16, 8])}deg) scale(${interpolate(fr, [0, len], [1.55, 1.1])}) translate(${Math.sin(fr * 2.7) * 22 * sh}px, ${Math.cos(fr * 3.4) * 17 * sh}px)`}}>
        {s.c.map((_, i) => <div key={i} style={{position: 'absolute', left: (i % 3) * 648, top: ((i / 3) | 0) * 368, width: 630, height: 354, borderRadius: 14, overflow: 'hidden', boxShadow: '0 0 0 3px #ffffff22'}}><Clip id={`${s.id}_${i}`} /></div>)}
      </AbsoluteFill>
      <Shade pos="all" a={0.22} />
      <Slam t={s.id === 'i1' ? 'INTERNET LARZADA' : 'O‘NTA FAKT'} at={at} y={540} size={230} color={s.id === 'i1' ? PAPER : GOLD} from="big" step={0.4} />
    </AbsoluteFill>
  );
};

const Duel: React.FC<P> = ({s, len, T}) => {
  const fr = useCurrentFrame(), b = T(s.p.b), e = T(s.p.e), k = tw(fr, b - 5, b + 6, 100, 50), z = tw(fr, e - 5, e + 6);
  return (
    <>
      <Cam s={s} len={len} /><Shade />
      <Slam t="OLQISH" at={T(s.p.a)} to={e} x={fr > b - 5 ? 470 : 960} y={690} size={190} color={GOLD} />
      <AbsoluteFill style={{clipPath: `polygon(${k + 4}% 0, 100% 0, 100% 100%, ${k - 4}% 100%)`}}><AbsoluteFill style={{left: `${k / 2}%`}}><Cam s={s} len={len} i={1} /></AbsoluteFill><Shade /><Slam t="TANQID" at={b} to={e} x={1450} y={690} size={190} color={RED} /></AbsoluteFill>
      <div style={{position: 'absolute', left: `${k}%`, top: -60, height: 1200, width: 10, background: PAPER, transform: 'rotate(4.1deg)', opacity: k < 99 ? 1 : 0}} />
      {z > 0 ? <AbsoluteFill style={{clipPath: `circle(${z * 75}% at 50% 45%)`}}><Cam s={s} len={len} i={2} /><Shade /><Slam t="BETAKROR YULDUZ" at={e} y={690} size={190} color={GOLD} step={0.6} /></AbsoluteFill> : null}
    </>
  );
};

/* Kinotitr: xlopushka + kadr */
const FilmCard: React.FC<P> = ({s, len}) => {
  const fr = useCurrentFrame(), k = tw(fr, 3, 13), sz = fit(`«${s.p.name}»`, 110, 740);
  return (
    <>
      <Cam s={s} len={len} /><Shade a={0.5} />
      {[0, 1].map((i) => <div key={i} style={{position: 'absolute', left: 0, right: 0, height: 74, [i ? 'bottom' : 'top']: -74 + 74 * k, background: '#000'}} />)}
      <div style={{position: 'absolute', left: 90, top: 560, transform: `translateX(${(1 - k) * -700}px)`}}>
        <div style={{width: 820, height: 54, transformOrigin: '0 100%', transform: `rotate(${interpolate(fr, [6, 12, 15], [-22, -22, 0], cl)}deg)`, background: 'repeating-linear-gradient(115deg,#fff 0 60px,#111 60px 120px)', borderRadius: 6}} />
        <div style={{width: 820, background: '#14131cf2', padding: '18px 30px 24px', boxSizing: 'border-box', borderRadius: '0 0 12px 12px'}}>
          <div style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: 30, color: GOLD}}>{`BADIIY FILM · ${s.p.year}`}</div>
          <div style={{fontFamily: 'Anton', fontSize: sz, color: PAPER, lineHeight: 1.2, whiteSpace: 'nowrap'}}>{`«${s.p.name}»`}</div>
        </div>
      </div>
    </>
  );
};

/* Musiqa pleyeri */
const Song: React.FC<P> = ({s, len}) => {
  const fr = useCurrentFrame(), k = pop(fr - 2, 15, 160);
  return (
    <>
      <Blur id={`${s.id}_0`} d={0.35} />
      <Card x={760} y={440} w={1160} h={652} rot={-1.6} r={26} border="4px solid #ffffff30"><Cam s={s} len={len} /></Card>
      <div style={{position: 'absolute', left: 1290, top: 250, width: 520, padding: '34px 36px 36px', background: '#12101eee', borderRadius: 26, transform: `translateX(${(1 - k) * 600}px) rotate(1.4deg)`, boxShadow: '0 26px 70px rgba(0,0,0,.6)'}}>
        <div style={{display: 'flex', alignItems: 'flex-end', gap: 9, height: 110}}>{Array.from({length: 18}, (_, i) => <div key={i} style={{width: 15, borderRadius: 6, background: i % 3 ? GOLD : RED, height: 16 + 94 * Math.abs(Math.sin(fr * (0.17 + random(`q${i}`) * 0.18) + i))}} />)}</div>
        <div style={{fontFamily: 'Anton', fontSize: fit(s.p.name, 92, 440), color: PAPER, marginTop: 18, whiteSpace: 'nowrap'}}>{s.p.name}</div>
        <div style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: 25, color: '#ffffffb0'}}>{`Lola Yo‘ldosheva${s.p.year ? '\n' + s.p.year : ''}`.split('\n').map((a, i) => <div key={i} style={{color: i ? GOLD : undefined, marginTop: 4}}>{a}</div>)}</div>
        <div style={{height: 8, borderRadius: 4, background: '#ffffff30', marginTop: 24}}><div style={{height: 8, borderRadius: 4, width: `${18 + (fr / len) * 60}%`, background: GOLD}} /></div>
      </div>
    </>
  );
};

const Sealed: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame();
  return (
    <><Bg c="#7a1f4a" />
      {Array.from({length: 10}, (_, i) => {
        const x = 330 + (i % 5) * 315, y = i < 5 ? 290 : 660, s = pop(fr - i * 1.6, 13, 170), fl = i === 3 || i === 7 ? tw(fr, 34, 48, 0, 180, io) : 0;
        return <div key={i} style={{position: 'absolute', left: x - 125, top: y - 165, width: 250, height: 330, perspective: 900, transform: `translate(${(1 - s) * (960 - x)}px, ${(1 - s) * 700}px) rotate(${(i % 2 ? 3 : -3) * s}deg)`}}>
          <div style={{width: '100%', height: '100%', transform: `rotateY(${fl}deg)`, transformStyle: 'preserve-3d', borderRadius: 20, background: fl > 90 ? GOLD : 'linear-gradient(150deg,#2d2752,#17142c)', border: `4px solid ${GOLD}`, boxSizing: 'border-box', boxShadow: '0 20px 50px rgba(0,0,0,.5)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <div style={{fontFamily: 'Anton', fontSize: 170, color: fl > 90 ? INK : GOLD, transform: fl > 90 ? 'rotateY(180deg)' : undefined}}>{fl > 90 ? '!' : i + 1}</div>
          </div></div>;
      })}
      <Tag t="SIRLI VA KUTILMAGAN" at={10} y={452} size={46} bg={RED} color="#fff" rot={-2} />
    </>
  );
};
const Wipe: React.FC<P> = ({s, len}) => {
  const fr = useCurrentFrame(), k = interpolate(fr, [18, len - 26], [0, 100], {...cl, easing: io});
  return <><Cam s={s} len={len} style={{filter: 'grayscale(1) contrast(1.15) brightness(.8)'}} /><AbsoluteFill style={{clipPath: `polygon(0 0,${k + 6}% 0,${k - 6}% 100%,0 100%)`}}><Cam s={s} len={len} style={{filter: 'saturate(1.7) contrast(1.05) brightness(1.1) sepia(.25)'}} /></AbsoluteFill><div style={{position: 'absolute', left: `${k}%`, top: -80, width: 9, height: 1240, background: GOLD, transform: 'rotate(12deg)', boxShadow: `0 0 40px ${GOLD}`}} /><Shade pos="t" a={0.6} /></>;
};
const Ten: React.FC<P> = ({s}) => {
  const fr = useCurrentFrame(), z = 1 + fr * 0.0016;
  return <><Bg c="#c2261a" b="#1c0a18" />
    {s.c.map((_, i) => {const a = [[-1, -1], [1, -1], [-1, 1], [1, 1], [0, 0]][i], k = pop(fr - i * 2, 13, 160); return i === 4 ? null : <div key={i} style={{position: 'absolute', left: 960 + a[0] * 620 * (0.3 + 0.7 * k) - 250, top: 470 + a[1] * 235 * (0.3 + 0.7 * k) - 145, width: 500, height: 282, borderRadius: 16, overflow: 'hidden', transform: `rotate(${a[0] * a[1] * 5}deg) scale(${k})`, border: `6px solid ${PAPER}`}}><Clip id={`${s.id}_${i}`} /></div>;})}
    <div style={{position: 'absolute', inset: 0, transform: `scale(${z})`}}><Odo n="10" at={2} y={420} size={560} color={GOLD} dur={18} /><Slam t="HAYRATLANARLI FAKT" at={14} y={770} size={150} step={0.6} /></div></>;
};

/* Fakt bo‘limi kartasi */
const Chap: React.FC<P> = ({s, len}) => {
  const fr = useCurrentFrame(), {n, a, b, col} = s.p, out = interpolate(fr, [58, 74], [0, 1], {...cl, easing: io}), kr = ease(Math.min(1, fr / 18));
  return (
    <><AbsoluteFill style={{background: INK}} />
      <div style={{position: 'absolute', right: 0, top: 0, bottom: 0, width: interpolate(out, [0, 1], [1150, 1920]), overflow: 'hidden', clipPath: `polygon(${20 * (1 - out)}% 0,100% 0,100% 100%,0 100%)`}}><div style={{position: 'absolute', right: 0, top: 0, width: 1920, height: 1080, transform: `translateX(${(1 - out) * 330}px)`}}><Cam s={s} len={len} /></div><Shade a={0.3} /></div>
      <div style={{position: 'absolute', inset: 0, transform: `translateX(${-out * 1250}px)`, opacity: 1 - out * 0.4}}>
        <div style={{position: 'absolute', left: -120, top: -80, width: 960, height: 1240, background: `linear-gradient(160deg, ${col}, ${col}cc)`, clipPath: 'polygon(0 0,100% 0,78% 100%,0 100%)', transform: `translateX(${(1 - kr) * -1000}px)`}} />
        <div style={{position: 'absolute', left: 90, top: 90, fontFamily: 'Montserrat', fontWeight: 900, fontSize: 58, letterSpacing: 14, color: INK, opacity: kr}}>FAKT</div>
        <div style={{position: 'absolute', left: 60, top: 85}}><Odo n={String(n)} at={2} x={n === 10 ? 300 : 210} y={370} size={540} color={INK} dur={16} /></div>
        <div style={{position: 'absolute', left: 90, top: 730}}>{[a, b].map((t: string, i: number) => {const k = tw(fr, 10 + i * 5, 22 + i * 5); return <div key={i} style={{overflow: 'hidden', height: 100}}><div style={{fontFamily: 'Anton', fontSize: fit(t, 84, 590), color: INK, lineHeight: 1.15, whiteSpace: 'nowrap', transform: `translateY(${(1 - k) * 110}%)`}}>{t}</div></div>;})}</div>
      </div>
      {fr > 66 ? <div style={{position: 'absolute', left: 64, top: 56, display: 'flex', alignItems: 'center', gap: 20, transform: `translateX(${(1 - tw(fr, 66, 80)) * -700}px)`}}><div style={{width: 96, height: 96, borderRadius: 48, background: col, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Anton', fontSize: 58, color: INK}}>{n}</div><div style={{fontFamily: 'Anton', fontSize: 54, color: PAPER, textShadow: '0 4px 20px #000'}}>{`${a} ${b}`}</div></div> : null}
    </>
  );
};
const Split2: React.FC<P> = ({s, len, T}) => {
  const fr = useCurrentFrame(), k = ease(Math.min(1, fr / 14));
  return <><AbsoluteFill style={{background: INK}} />{[0, 1].map((i) => <div key={i} style={{position: 'absolute', left: i ? 966 : 0, top: 0, width: 954, height: H, overflow: 'hidden', transform: `translateY(${(1 - k) * (i ? 1080 : -1080)}px)`}}><div style={{position: 'absolute', left: i ? -520 : -420, width: 1920, height: 1080}}><Cam s={s} len={len} i={i} /></div><Shade a={0.7} /><Tag t={i ? s.p.n2 : s.p.n1} at={14 + i * 5} x={477} y={700} size={48} bg={i ? GOLD : RED} color={i ? INK : '#fff'} /></div>)}
    <Tag t="KUTILMAGAN QARINDOSHLIK" at={T(s.p.at)} y={250} size={58} bg={PAPER} rot={-2} /></>;
};
const Calendar: React.FC<P> = ({s, len, T}) => {
  const fr = useCurrentFrame(), d = T(s.p.d);
  return <><Cam s={s} len={len} style={{left: 330}} /><AbsoluteFill style={{background: 'linear-gradient(90deg,#141226 38%,#141226cc 52%,transparent 75%)'}} />
    <Odo n="1985" at={5} x={520} y={250} size={330} color={GOLD} />
    <Card x={520} y={630} w={560} h={400} at={d - 12} rot={-3} bg={PAPER}><div style={{height: 96, background: RED, fontFamily: 'Anton', fontSize: 58, color: '#fff', textAlign: 'center', lineHeight: '92px'}}>SENTABR</div>{[1, 2, 3, 4].map((n) => {const a = tw(fr, d - 8 + n * 3, d - 2 + n * 3); return fr >= d - 8 + n * 3 || n === 1 ? <div key={n} style={{position: 'absolute', left: 0, right: 0, top: 96, bottom: 0, background: PAPER, fontFamily: 'Anton', fontSize: 270, textAlign: 'center', lineHeight: '296px', color: INK, transformOrigin: '50% 0', transform: `rotateX(${(1 - a) * -70}deg)`, opacity: n === 1 ? 1 : a}}>{n}</div> : null;})}</Card></>;
};
const Photo: React.FC<P> = ({s, len}) => {
  const fr = useCurrentFrame(), k = pop(fr - 2, 14, 120), wide = s.p.crop === 'w';
  return <><Blur id={`${s.id}_0`} d={0.5} />
    <div style={{position: 'absolute', left: wide ? 200 : 180, top: 90, width: wide ? 960 : 900, height: 730, background: '#fff', padding: '22px 22px 0', boxSizing: 'border-box', transform: `rotate(${-3 + (1 - k) * -14}deg) scale(${0.7 + 0.3 * k + fr * 0.0004})`, boxShadow: '0 40px 90px rgba(0,0,0,.6)', opacity: Math.min(1, k * 2)}}><div style={{position: 'relative', width: '100%', height: 640, overflow: 'hidden', background: '#222'}}><div style={{position: 'absolute', width: 1500, height: 844, left: wide ? -420 : -230, top: wide ? -90 : -60}}><Clip id={`${s.id}_0`} /></div></div></div>
    <Slam t={s.p.cap.split(' ').slice(0, wide ? 2 : 1).join(' ')} at={8} x={1500} y={380} size={150} max={700} /><Slam t={s.p.cap.split(' ').slice(wide ? 2 : 1).join(' ')} at={14} x={1500} y={550} size={150} max={700} color={GOLD} /><Tag t={s.p.sub} at={24} x={1500} y={650} size={42} bg={RED} color="#fff" /></>;
};
const Vinyl: React.FC<P> = ({s, T}) => {
  const fr = useCurrentFrame(), k = ease(Math.min(1, fr / 20)), at = T(s.p.at);
  return <><Bg c="#c2561a" b="#1d0f14" />
    <div style={{position: 'absolute', left: 560 - 370 + k * 190, top: 65, width: 740, height: 740, borderRadius: 370, background: 'repeating-radial-gradient(circle,#15131a 0 5px,#24212c 5px 8px)', transform: `rotate(${fr * 7}deg)`, boxShadow: '0 30px 90px #000a'}}><div style={{position: 'absolute', inset: 0, borderRadius: 370, background: 'conic-gradient(transparent 0 8%,#ffffff2e 12%,transparent 17% 55%,#ffffff22 61%,transparent 66%)'}} /><div style={{position: 'absolute', left: 250, top: 250, width: 240, height: 240, borderRadius: 120, background: GOLD, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Anton', fontSize: 40, color: INK}}>{s.p.n.split(' ')[0]}</div></div>
    <div style={{position: 'absolute', left: 90, top: 85, width: 640, height: 700, background: 'linear-gradient(140deg,#ff2e58,#ffc83d)', borderRadius: 10, boxShadow: '20px 20px 60px #0008', transform: `translateX(${(1 - k) * -800}px) rotate(-3deg)`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Anton', color: INK, fontSize: fit(s.p.n.split(' ')[0], 190, 540), flexDirection: 'column', lineHeight: 1.1}}>{s.p.n.split(' ').map((a: string) => <div key={a}>{a}</div>)}</div>
    <Slam t={s.p.n} at={at} x={1450} y={400} size={170} max={760} color={PAPER} step={0.6} /><Tag t={s.p.sub} at={at + 12} x={1450} y={510} size={40} /><Txt t="Illyustrativ grafika" x={1450} y={700} size={22} color="#ffffff90" /></>;
};
/* Oila shajarasi */
const Person: React.FC<{x: number; y: number; r?: number; t: string; sub?: string; at: number; col?: string; img?: React.ReactNode}> = ({x, y, r = 95, t, sub, at, col = GOLD, img}) => {
  const fr = useCurrentFrame(), k = pop(fr - at, 12, 190);
  if (fr < at) return null;
  return <div style={{position: 'absolute', left: x - 200, top: y - r, width: 400, display: 'flex', flexDirection: 'column', alignItems: 'center', transform: `scale(${k})`}}>
    <div style={{position: 'relative', width: r * 2, height: r * 2, borderRadius: r, overflow: 'hidden', border: `7px solid ${col}`, boxSizing: 'border-box', background: '#2a2548'}}>{img ?? <svg viewBox="0 0 100 100"><circle cx="50" cy="38" r="17" fill={col} opacity=".85" /><path d="M16 100 Q18 62 50 62 Q82 62 84 100Z" fill={col} opacity=".85" /></svg>}</div>
    <div style={{fontFamily: 'Anton', fontSize: 46, color: PAPER, marginTop: 8, whiteSpace: 'nowrap', textShadow: '0 4px 20px #000'}}>{t}</div>{sub ? <div style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: 24, color: col, whiteSpace: 'nowrap'}}>{sub}</div> : null}</div>;
};
const Line: React.FC<{d: string; at: number; dur?: number; col?: string; w?: number; dash?: boolean}> = ({d, at, dur = 12, col = GOLD, w = 6, dash}) => {
  const fr = useCurrentFrame(), k = tw(fr, at, at + dur, 0, 1, io);
  return k <= 0 ? null : <path d={d} pathLength={1} stroke={col} strokeWidth={w} fill="none" strokeLinecap="round" strokeDasharray={dash ? '0.02 0.014' : '1'} strokeDashoffset={dash ? 0 : 1 - k} opacity={dash ? k : 1} />;
};
const Sv: React.FC<{children: React.ReactNode}> = ({children}) => <svg viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, width: W, height: H}}>{children}</svg>;
const Face: React.FC<{id: string; x: number; y: number; z?: number}> = ({id, x, y, z = 1}) => <div style={{position: 'absolute', width: 640 * z, height: 360 * z, left: x, top: y}}><Clip id={id} /></div>;
const Family: React.FC<P> = ({s, T}) => {
  const m = T(s.p.mom), a = T(s.p.an), b = T(s.p.asal), c = T(s.p.uka);
  return <><Bg c="#8a5a1a" /><Sv><Line d="M620 190 H1300" at={m} /><Line d="M960 190 V395" at={m + 8} /><Line d="M960 395 H300 V500" at={a - 6} /><Line d="M960 395 H740 V500" at={b - 6} /><Line d="M960 395 H1620 V500" at={c - 8} /><Line d="M960 395 H1180 V480" at={m + 12} col={RED} /></Sv>
    <Person x={620} y={150} t="RAVSHANBEK" sub="OTASI" at={2} /><Person x={1300} y={150} t="GULNORA" sub="ONASI" at={m} />
    <Person x={1180} y={590} r={118} t="LOLA" at={m + 14} col={RED} img={<Face id={`${s.id}_0`} x={-235} y={-20} />} />
    <Person x={300} y={590} t="ANORA" sub="SINGLISI" at={a} /><Person x={740} y={590} t="ASAL" sub="SINGLISI" at={b} /><Person x={1620} y={590} t="UKASI" at={c} /></>;
};
const Relation: React.FC<P> = ({s, T}) => {
  const a = T(s.p.sh), b = T(s.p.xo), c = T(s.p.lo), o = T(s.p.og);
  return <><Bg c="#2a5a8a" /><Sv><Line d="M400 400 H960" at={b - 8} w={9} /><Line d="M960 400 H1520" at={c - 6} w={9} col={RED} /></Sv>
    <Person x={400} y={400} r={165} t="SHAHZODA" sub="XONANDA" at={Math.max(0, a - 6)} img={<Face id={`${s.id}_0`} x={-300} y={-10} z={1.35} />} />
    <Person x={960} y={400} r={130} t="XOLID" sub="SHAHZODANING O‘G‘LI" at={b - 2} col="#7CC8FF" />
    <Person x={1520} y={400} r={165} t="LOLA" sub="YO‘LDOSHEVA" at={c - 2} col={RED} img={<Face id={`${s.id}_1`} x={-315} y={-20} z={1.3} />} />
    <Tag t="O‘GAY UKA" at={o} x={1240} y={240} size={52} bg={RED} color="#fff" rot={-3} /></>;
};
/* Past sifatli arxiv: monitor ichida */
const Mon: React.FC<P> = ({s, len}) => {
  const fr = useCurrentFrame(), k = pop(fr, 15, 140);
  return <><Blur id={`${s.id}_0`} d={0.5} />
    <div style={{position: 'absolute', left: 330, top: s.x.length ? 175 : 85, width: 1260, height: s.x.length ? 640 : 709, borderRadius: 24, overflow: 'hidden', border: '10px solid #0d0c14', outline: '3px solid #ffffff3a', boxShadow: '0 40px 100px #000b', transform: `scale(${0.86 + 0.14 * k}) rotate(${interpolate(fr, [0, len], [-1.2, 0.8])}deg)`}}><Cam s={s} len={len} /><div style={{position: 'absolute', inset: 0, background: 'repeating-linear-gradient(0deg,#0000 0 3px,#0002 3px 5px)'}} />
      <div style={{position: 'absolute', left: 40, top: 24, fontFamily: 'Montserrat', fontWeight: 800, fontSize: 25, color: '#fff', textShadow: '0 2px 8px #000'}}><span style={{color: fr % 24 < 14 ? RED : 'transparent'}}>● </span>{s.p.cap}</div></div></>;
};
const Flip: React.FC<P> = ({s, len, T}) => {
  const fr = useCurrentFrame(), a = T(s.p.a), b = T(s.p.b), c = T(s.p.c3), A = ['L', 'O', 'L', 'A', ''], B = ['M', 'A', 'Y', 'Y', 'A'];
  return <><Cam s={s} len={len} style={{filter: 'brightness(.42) saturate(.8) blur(5px)'}} />
    <div style={{position: 'absolute', left: 0, right: 0, top: 270, display: 'flex', justifyContent: 'center', gap: 22}}>{A.map((_, i) => {
      const k = pop(fr - a - i * 2, 13, 180), r = tw(fr, b - 4 + i * 3, b + 8 + i * 3, 0, 180, io), back = r > 90, w5 = i === 4 ? tw(fr, b - 6, b + 4, 0, 1) : 1;
      return <div key={i} style={{width: 250 * w5, height: 350, perspective: 1000, transform: `translateY(${(1 - k) * 500}px)`, opacity: Math.min(1, k * 2) * w5, marginLeft: i === 4 ? -22 * (1 - w5) : 0}}><div style={{width: 250, height: 350, borderRadius: 22, background: back ? 'linear-gradient(#5BC8FF,#2a86d8)' : `linear-gradient(${GOLD},#f09a2a)`, transform: `rotateY(${r}deg)`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Anton', fontSize: 270, color: INK, boxShadow: '0 24px 60px #000a'}}><div style={{transform: back ? 'rotateY(180deg)' : undefined}}>{back ? B[i] : A[i]}</div></div></div>;})}</div>
    <Txt t="BIRINCHI SAHNA NOMI" at={b + 14} y={175} size={44} color={GOLD} /><Tag t="ASOSAN RUS TILIDA" at={c} y={700} size={52} bg={PAPER} rot={-1.5} /></>;
};
const Tv: React.FC<P> = ({s, len, T}) => {
  const fr = useCurrentFrame(), at = T(s.p.at), k = pop(fr, 14, 130), on = tw(fr, 2, 9, 0, 1), n = random(`n${fr}`);
  return <><Bg c="#8a3a1a" b="#1b0f16" />
    <div style={{position: 'absolute', left: 170, top: 55, width: 980, height: 770, transform: `translateY(${(1 - k) * 300}px) scale(${1 + fr * 0.0006})`}}>
      <Sv><path d="M440 60 L300 -60 M560 60 L720 -70" stroke="#c9c3b5" strokeWidth="9" transform="scale(1.02)" /></Sv>
      <div style={{position: 'absolute', inset: '50px 0 0', borderRadius: 46, background: 'linear-gradient(160deg,#7a4a26,#4a2a14)', boxShadow: '0 40px 90px #000a, inset 0 0 0 5px #a8703c'}} />
      <div style={{position: 'absolute', left: 46, top: 96, width: 730, height: 606, borderRadius: '60px / 50px', overflow: 'hidden', background: '#000', border: '14px solid #17120f', boxSizing: 'border-box'}}><div style={{position: 'absolute', left: -170, top: 0, width: 1026, height: 577, transform: `scaleY(${on})`}}><Clip id={`${s.id}_0`} /></div><div style={{position: 'absolute', inset: 0, background: `repeating-linear-gradient(0deg,#0000 0 3px,#0004 3px 6px)`}} /><div style={{position: 'absolute', left: 0, right: 0, height: 70, top: ((fr * 11) % 800) - 90, background: '#ffffff18'}} /><div style={{position: 'absolute', inset: 0, background: '#fff', opacity: n * 0.05, borderRadius: 40}} /></div>
      {[0, 1].map((i) => <div key={i} style={{position: 'absolute', left: 822, top: 140 + i * 150, width: 108, height: 108, borderRadius: 54, background: 'radial-gradient(#e8dcc0,#8f7a55)', transform: `rotate(${fr * (i ? -2 : 3)}deg)`}}><div style={{position: 'absolute', left: 48, top: 8, width: 11, height: 46, background: '#3a2414'}} /></div>)}
      <div style={{position: 'absolute', left: 822, top: 470, width: 108, height: 210, background: 'repeating-linear-gradient(0deg,#2a180c 0 9px,#6a4222 9px 18px)', borderRadius: 8}} /></div>
    <Slam t="MAYYA" at={2} x={1530} y={300} size={230} max={650} color="#5BC8FF" /><Slam t={s.p.cap} at={at} x={1530} y={520} size={150} max={680} color={PAPER} step={0.6} /><Tag t="Lolaning ilk taxallusi" at={at + 10} x={1530} y={630} size={34} /></>;
};
/* Xaritalar */
const WF: any = (feature as any)(world as any, (world as any).objects.countries);
const by = (n: string) => WF.features.find((q: any) => q.properties.name === n);
const MapBase: React.FC<{c: [number, number]; sc: number; hi: Record<string, string>; children?: (p: any) => React.ReactNode}> = ({c, sc, hi, children}) => {
  const p = geoMercator().center(c).scale(sc).translate([960, 480]), g = geoPath(p);
  return <><AbsoluteFill style={{background: 'radial-gradient(#1b2b52,#0c1024)'}} /><Sv>{WF.features.map((q: any, i: number) => {const b = g.bounds(q); if (b[1][0] < -200 || b[0][0] > 2120 || b[1][1] < -200 || b[0][1] > 1280) return null; const h = hi[q.properties.name]; return <path key={i} d={g(q) || ''} fill={h || '#26335c'} stroke="#4a5b92" strokeWidth={1.3} />;})}{children?.(p)}</Sv></>;
};
const MSK: [number, number] = [37.6, 55.75], TAS: [number, number] = [69.24, 41.3];
const Dot: React.FC<{p: any; at: number; t: string; col?: string; dx?: number; dy?: number}> = ({p, at, t, col = RED, dx = 26, dy = 14}) => {
  const fr = useCurrentFrame(), k = pop(fr - at, 11, 200);
  return fr < at ? null : <g transform={`translate(${p[0]},${p[1]})`}>{[0, 1].map((i) => <circle key={i} r={((fr * 2.4 + i * 34) % 68) + 8} fill="none" stroke={col} strokeWidth={4} opacity={1 - ((fr * 2.4 + i * 34) % 68) / 68} />)}<circle r={14 * k} fill={col} stroke="#fff" strokeWidth={4} /><text x={dx} y={dy} fontFamily="Anton" fontSize={56} fill={PAPER} stroke="#0c1024" strokeWidth={10} paintOrder="stroke">{t}</text></g>;
};
const MapRu: React.FC<P> = ({s, len}) => {
  const fr = useCurrentFrame(), pu = s.p.mode === 'pulse', z = interpolate(fr, [0, len], [0, 1]);
  if (pu) return <><MapBase c={[62, 58]} sc={640 + z * 60} hi={{Russia: '#2f6fb8'}}>{(p) => <>{Array.from({length: 5}, (_, i) => {const r = (fr * 9 + i * 130) % 650, q = p(MSK); return <circle key={i} cx={q[0]} cy={q[1]} r={r} fill="none" stroke={GOLD} strokeWidth={7} opacity={Math.max(0, 1 - r / 650)} />;})}<Dot p={p(MSK)} at={2} t="MOSKVA" /></>}</MapBase><Slam t="KATTA QIZIQISH" at={14} y={760} size={150} color={GOLD} step={0.6} /></>;
  const k = tw(fr, 10, 48, 0, 1, io);
  return <MapBase c={[54, 49]} sc={1250 + z * 90} hi={{Russia: '#2f6fb8', Uzbekistan: k > 0.9 ? GOLD : '#7a6420'}}>{(p) => {const it = geoInterpolate(MSK, TAS), N = 40, arc = (u: number) => {const q = p(it(u)); return [q[0], q[1] - Math.sin(Math.PI * u) * 110];}, pts = Array.from({length: Math.floor(N * k) + 1}, (_, i) => arc(i / N)), a = arc(k), b = arc(Math.min(1, k + 0.02));
    return <><path d={'M' + pts.map((q) => q.join(',')).join('L')} stroke={GOLD} strokeWidth={8} strokeDasharray="4 17" strokeLinecap="round" fill="none" /><Dot p={p(MSK)} at={2} t="MOSKVA" dx={-190} /><Dot p={p(TAS)} at={44} t="TOSHKENT" col={GOLD} />{k > 0 && k < 0.99 ? <g transform={`translate(${a[0]},${a[1]}) rotate(${(Math.atan2(b[1] - a[1], b[0] - a[0]) * 180) / Math.PI + 90}) scale(2.4)`}><path d="M0 -20 L4 -8 L22 4 L22 9 L4 4 L3 14 L9 19 L9 22 L0 19 L-9 22 L-9 19 L-3 14 L-4 4 L-22 9 L-22 4 L-4 -8Z" fill="#fff" /></g> : null}</>;}}</MapBase>;
};
const MapUz: React.FC<P> = ({s, len, T}) => {
  const fr = useCurrentFrame(), at = T(s.p.at), z = tw(fr, 0, len, 0, 1, (x) => x), k = pop(fr - at, 11, 150);
  const p = geoMercator().center([64.6, 41.4]).scale(3500 + z * 250).translate([960, 450]), d = geoPath(p)(by('Uzbekistan')) || '';
  return <><Bg c="#2a5a9a" /><Sv><defs><clipPath id="uzc"><path d={d} /></clipPath></defs><path d={d} fill="#1b2b52" stroke={GOLD} strokeWidth={10} style={{filter: 'drop-shadow(0 20px 40px #000a)'}} /></Sv>
    <AbsoluteFill style={{clipPath: `path("${d}")`}}><div style={{position: 'absolute', left: 260, top: 60, width: 1420, height: 800}}><Cam s={s} len={len} /></div><AbsoluteFill style={{background: '#0c102444'}} /></AbsoluteFill>
    {Array.from({length: 26}, (_, i) => {const x = 420 + random(`sx${i}`) * 1100, y = 180 + random(`sy${i}`) * 520, q = pop(fr - 6 - i * 1.6, 11, 200); return <div key={i} style={{position: 'absolute', left: x, top: y, fontSize: 40, color: GOLD, transform: `scale(${q * (0.6 + 0.4 * Math.sin(fr / 5 + i))})`}}>★</div>;})}
    {fr > at ? <div style={{position: 'absolute', left: 960 - 230, top: 210, fontSize: 420, lineHeight: 1, color: GOLD, transform: `scale(${k}) rotate(${(1 - k) * 90}deg)`, textShadow: '0 20px 60px #000'}}>★</div> : null}<Slam t="CHINAKAM YULDUZ" at={at} y={740} size={170} step={0.6} /></>;
};
/* Tarozi: musiqa va huquq */
const Balance: React.FC<P> = ({s, T}) => {
  const fr = useCurrentFrame(), a = T(s.p.a), b = T(s.p.b), r = tw(fr, a, a + 14, 0, -9, io) + tw(fr, b, b + 16, 0, 22, io), rad = (r * Math.PI) / 180;
  const L = [960 - Math.cos(rad) * 520, 250 - Math.sin(rad) * 520], R = [960 + Math.cos(rad) * 520, 250 + Math.sin(rad) * 520];
  const pan = (q: number[], col: string) => <g><path d={`M${q[0]} ${q[1]} L${q[0] - 170} ${q[1] + 250} M${q[0]} ${q[1]} L${q[0] + 170} ${q[1] + 250}`} stroke="#d9c79a" strokeWidth={6} /><path d={`M${q[0] - 200} ${q[1] + 250} H${q[0] + 200} Q${q[0] + 150} ${q[1] + 330} ${q[0]} ${q[1] + 330} Q${q[0] - 150} ${q[1] + 330} ${q[0] - 200} ${q[1] + 250}Z`} fill={col} /></g>;
  return <><Bg c="#1a6a5a" /><Sv><path d="M960 180 V800 M780 810 H1140" stroke="#d9c79a" strokeWidth={24} strokeLinecap="round" /><path d={`M${L[0]} ${L[1]} L${R[0]} ${R[1]}`} stroke="#f0dcaa" strokeWidth={20} strokeLinecap="round" /><circle cx={960} cy={250} r={30} fill={GOLD} />{pan(L, RED)}{pan(R, '#7CFFB2')}
      <g transform={`translate(${L[0] - 70},${L[1] + 60}) scale(${pop(fr - a + 4)})`}><path d="M40 160 V20 L130 0 V140" stroke="#fff" strokeWidth={16} fill="none" /><ellipse cx={18} cy={164} rx={30} ry={22} fill="#fff" /><ellipse cx={108} cy={144} rx={30} ry={22} fill="#fff" /></g>
      <g transform={`translate(${R[0]},${R[1] + 150}) scale(${pop(fr - b + 4)})`}>{[0, 1, 2].map((i) => <rect key={i} x={-120 + i * 10} y={56 - i * 48} width={240 - i * 20} height={42} rx={6} fill={['#8a2be2', '#ffc83d', '#2f8fe0'][i]} stroke="#0003" strokeWidth={3} />)}<path d="M-70 -92 L0 -128 L70 -92 L0 -56Z" fill="#111" stroke="#fff" strokeWidth={3} /></g></Sv>
    <Tag t="MUSIQA" at={a} x={L[0]} y={L[1] + 350} size={46} bg={RED} color="#fff" /><Tag t="HUQUQSHUNOSLIK" at={b} x={R[0]} y={R[1] + 350} size={46} bg="#7CFFB2" /></>;
};
const Diploma: React.FC<P> = ({s, T}) => {
  const fr = useCurrentFrame(), at = T(s.p.at), k = pop(fr, 14, 110), st = pop(fr - at, 12, 260);
  return <><Bg light c="#c2a05a" /><div style={{position: 'absolute', left: 380, top: 80, width: 1160, height: 730, background: '#fffaf0', border: '18px double #a8843a', boxSizing: 'border-box', transform: `rotate(${-2 + (1 - k) * -20}deg) scale(${0.6 + 0.4 * k + fr * 0.0005})`, boxShadow: '0 40px 90px #0006'}}>
    <Txt t="DIPLOM" x={562} y={60} size={130} font="Playfair" color="#6a4a14" /><Txt t="Huquqshunoslik" at={12} x={562} y={270} size={62} color="#2a2140" /><Txt t="Lola Yo‘ldosheva" at={20} x={562} y={375} size={78} font="Playfair" color="#a8283c" />
    {[0, 1].map((i) => <div key={i} style={{position: 'absolute', left: 200, top: 520 + i * 44, height: 8, borderRadius: 4, background: '#6a4a1455', width: tw(fr, 24 + i * 6, 44 + i * 6, 0, 460 - i * 130)}} />)}
    <div style={{position: 'absolute', right: 90, bottom: 60, width: 170, height: 170, borderRadius: 85, background: 'radial-gradient(#ff5a4a,#a8182a)', transform: `scale(${fr < at ? 0 : 2.2 - 1.2 * st})`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 100, color: GOLD}}>★</div></div><Txt t="Illyustrativ grafika — asl hujjat emas" y={828} size={24} color="#4a3510" /></>;
};
const Stamp: React.FC<P> = ({s, len, T}) => {
  const fr = useCurrentFrame(), at = T(s.p.at), k = tw(fr, at, at + 5, 2.6, 1), sz = fit(s.p.word, 190, 1300);
  return <><Cam s={s} len={len} /><Shade a={0.55} />{fr >= at ? <div style={{position: 'absolute', left: 0, right: 0, top: 560, display: 'flex', justifyContent: 'center', transform: `rotate(-6deg) scale(${k})`, opacity: tw(fr, at, at + 3)}}><div style={{border: `14px solid ${s.p.col}`, borderRadius: 24, padding: '4px 46px 10px', fontFamily: 'Anton', fontSize: sz, lineHeight: 1.2, color: s.p.col, background: '#0b0a12b0', whiteSpace: 'nowrap'}}>{s.p.word}</div></div> : null}</>;
};
const FilmStrip: React.FC<P> = ({s, len}) => {
  const fr = useCurrentFrame(), x = interpolate(fr, [0, len], [420, -760]);
  return <><Bg c="#8a4a1a" b="#17100e" /><div style={{position: 'absolute', left: x, top: 130, height: 640, width: 3000, background: '#0a0909', transform: 'rotate(-3deg)', display: 'flex', gap: 26, alignItems: 'center', boxShadow: '0 30px 80px #000a'}}>{[0, 1].map((i) => <div key={i} style={{position: 'absolute', left: 0, right: 0, height: 40, [i ? 'bottom' : 'top']: 16, background: 'repeating-linear-gradient(90deg,#f3e7cf 0 44px,transparent 44px 88px)', borderRadius: 4}} />)}{[0, 1, 2].map((i) => <div key={i} style={{position: 'relative', width: 880, height: 495, overflow: 'hidden', flexShrink: 0, borderRadius: 10, marginLeft: i ? 0 : 20}}><Cam s={s} len={len} i={i} /></div>)}</div>
    <Slam t="«SEVINCH»" at={6} x={500} y={760} size={170} color={GOLD} max={760} /><Tag t="2004-YIL" at={14} x={1050} y={735} size={48} bg={RED} color="#fff" /></>;
};
const Cinema: React.FC<P> = ({s, len, T}) => {
  const fr = useCurrentFrame(), at = T(s.p.at);
  return <><AbsoluteFill style={{background: '#07060c'}} /><AbsoluteFill style={{background: 'radial-gradient(60% 60% at 50% 34%,#3a4a7a88,transparent)'}} />
    <div style={{position: 'absolute', left: 360, top: 40, width: 1200, height: 610, overflow: 'hidden', borderRadius: 8, boxShadow: '0 0 130px #8fb0ff66', transform: `scale(${1 + fr * 0.0008})`}}><Cam s={s} len={len} /></div>
    <Sv>{[0, 1, 2].map((r) => Array.from({length: 13 + r}, (_, i) => {const x = ((i + 0.5 + (r % 2) * 0.4) / (12.5 + r)) * 1920, y = 790 + r * 95 + Math.sin(fr / 9 + i * 2 + r) * (fr > at ? 7 : 1.5), R = 38 + r * 7, c = ['#1c1b2c', '#13121f', '#0a0912'][r]; return <g key={r + '-' + i} fill={c}><circle cx={x} cy={y} r={R} /><rect x={x - R * 1.6} y={y + R * 0.7} width={R * 3.2} height={200} rx={30} />{fr > at && r < 2 && (i + r) % 2 ? [0, 1].map((q) => {const d = (fr * 3 + i * 19 + q * 26) % 52; return <path key={q} d={`M${x + (q ? 13 : -13)} ${y + d - 8} q8 13 0 18 q-8 -5 0 -18`} fill="#8fd0ff" opacity={1 - d / 52} />;}) : null}</g>;}))}</Sv>
    <Slam t="BUTUN ZAL YIG‘LADI" at={at} y={610} size={130} color="#BFE3FF" step={0.6} /></>;
};
/* YouTube uslubidagi pleyer + hisoblagich */
const Player: React.FC<P> = ({s, len, T}) => {
  const fr = useCurrentFrame(), at = T(s.p.at), k = pop(fr, 15, 150), n = s.p.n, v = tw(fr, Math.max(4, at - 18), at + 10, 0, n), dec = n < 5, z = pop(fr - at - 6, 10, 200);
  return <><Bg c="#8a1a2a" b="#12101c" /><div style={{position: 'absolute', left: 90, top: 80, width: 1130, transform: `translateY(${(1 - k) * 400}px) rotate(-1deg)`}}><div style={{position: 'relative', height: 636, borderRadius: 22, overflow: 'hidden', boxShadow: '0 30px 90px #000b'}}><Cam s={s} len={len} /><div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 10, background: '#ffffff50'}}><div style={{height: 10, background: '#ff0033', width: `${10 + (fr / len) * 70}%`}} /></div></div><div style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: 42, color: PAPER, marginTop: 20}}>{s.p.name}</div></div>
    <div style={{position: 'absolute', left: 1270, width: 600, top: 170, textAlign: 'center', fontFamily: 'Anton', color: GOLD, fontSize: dec ? 280 : 330, lineHeight: 1.1, transform: `scale(${1 + 0.08 * Math.max(0, z) * (z < 1 ? 1 : 1)})`, textShadow: '0 16px 50px #000a'}}>{fr < Math.max(4, at - 18) ? '' : dec ? v.toFixed(1).replace('.', ',') : Math.round(v)}</div>
    {at > 34 ? <><Slam t={s.p.name.split(/[ ,]+/)[0].toUpperCase()} at={3} to={at - 19} x={1570} y={330} size={170} max={580} color={PAPER} /><Slam t={(s.p.name.split(/[ ,]+/)[1] ?? (dec ? 'YANGI KLIP' : 'FILMI')).toUpperCase()} at={8} to={at - 19} x={1570} y={510} size={150} max={580} color={GOLD} /></> : null}
    <Slam t="MILLION+" at={Math.max(6, at + 4)} x={1570} y={600} size={140} max={560} /><Tag t="ko‘rish · YouTube" at={at + 10} x={1570} y={690} size={38} bg="#ff0033" color="#fff" /></>;
};
const Pillars: React.FC<P> = ({s, T}) => {
  const fr = useCurrentFrame(), a = T(s.p.a), b = T(s.p.b), e = T(s.p.e);
  const P1 = (x: number, at: number, t: string, col: string) => {const k = pop(fr - at, 14, 120); return <g transform={`translate(${x},${(1 - k) * 900})`}><rect x={-120} y={350} width={240} height={400} fill={col} /><path d="M-60 350 V750 M0 350 V750 M60 350 V750" stroke="#0003" strokeWidth={14} /><rect x={-155} y={310} width={310} height={46} rx={8} fill={col} /><rect x={-165} y={745} width={330} height={50} rx={8} fill={col} /><text textAnchor="middle" y={288} fontFamily="Anton" fontSize={64} fill={PAPER}>{t}</text></g>;};
  const r = pop(fr - e, 13, 130);
  return <><Bg c="#4a3a9a" /><Sv>{P1(600, a, 'ISTE’DOD', GOLD)}{P1(1320, b, 'MAXSUS TA’LIM', '#5BC8FF')}{fr < a - 2 ? <circle cx={960} cy={400} r={300 + fr * 2} fill="none" stroke="#ffffff22" strokeWidth={6} /> : null}{fr > e - 2 ? <g transform={`translate(0,${(1 - r) * -500})`}><path d="M960 30 L1560 205 H360Z" fill={RED} stroke="#fff3" strokeWidth={4} /><text x={960} y={175} textAnchor="middle" fontFamily="Anton" fontSize={92} fill="#fff">AKTYORLIK</text></g> : null}</Sv><Slam t="BU KASB UCHUN" at={2} to={a - 3} y={330} size={190} /><Slam t="NIMA KERAK?" at={12} to={a - 3} y={560} size={230} color={GOLD} /></>;
};
const DarkStage: React.FC<P> = ({s, len, T}) => {
  const fr = useCurrentFrame(), at = T(s.p.at), off = tw(fr, at - 8, at, 0, 1);
  return <><Cam s={s} len={len} style={{filter: `brightness(${1 - off * 0.82}) saturate(${1 - off * 0.7})`}} />{fr > at - 8 ? <><Odo n="6" at={at - 4} x={760} y={440} size={600} color={GOLD} /><Slam t="YIL" at={at + 4} x={1160} y={490} size={380} /></> : <Slam t="KATTA SAHNA" at={6} to={at - 9} y={640} size={190} />}</>;
};
const Curtain: React.FC<P> = ({s, len, T}) => {
  const fr = useCurrentFrame(), at = T(s.p.at), k = tw(fr, at - 8, at + 14, 0, 1, io);
  const C = (l: boolean) => <div style={{position: 'absolute', top: 0, bottom: 0, width: 990, [l ? 'left' : 'right']: -990 * (1 - k), background: 'repeating-linear-gradient(90deg,#5a0a18 0 26px,#b01a30 60px,#8a1022 90px,#5a0a18 120px)', boxShadow: '0 0 80px #000'}} />;
  return <><Cam s={s} len={len} />{C(true)}{C(false)}<Slam t="SAHNADAN UZOQLASHDI" at={at + 8} y={470} size={170} color={GOLD} step={0.5} /></>;
};
const Names: React.FC<P> = ({s, T}) => {
  const fr = useCurrentFrame();
  const C = (x: number, at: number, t: string, col: string, r: number) => <Card x={x} y={440} w={760} h={420} at={at - 4} rot={r} bg={col}><div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}><svg viewBox="0 0 100 90" width={120}><path d="M50 86 C-20 40 14 -8 50 22 C86 -8 120 40 50 86Z" fill="#fff" transform={`translate(50 45) scale(${1 + 0.07 * Math.sin(fr / 4)}) translate(-50 -45)`} /></svg><div style={{fontFamily: 'Anton', fontSize: fit(t, 130, 660), color: INK}}>{t}</div></div></Card>;
  return <><Bg light c="#ff8aa8" />{C(540, T(s.p.a), 'SHAHINABEGIM', '#FF9EBB', -3)}{C(1390, T(s.p.b), 'SHOHDIYOR', '#8FD3FF', 3)}<Tag t="IKKI FARZAND" at={6} y={110} size={54} bg={INK} color={PAPER} /></>;
};
const House: React.FC<P> = ({s, T}) => {
  const fr = useCurrentFrame(), a = T(s.p.a), b = T(s.p.b), k = pop(fr, 14, 110);
  return <><Bg light c="#c27a3a" /><Sv><g transform={`translate(960 830) scale(${0.7 + 0.3 * k}) translate(-960 -830)`}><path d="M560 830 V430 L960 150 L1360 430 V830Z" fill="#fff6e6" stroke="#6a3a1a" strokeWidth={12} /><path d="M500 460 L960 130 L1420 460" stroke="#b8442a" strokeWidth={44} fill="none" strokeLinejoin="round" strokeLinecap="round" /><rect x={880} y={600} width={160} height={230} rx={80} fill="#8a4a22" />{[660, 1130].map((x, i) => <g key={x}><rect x={x} y={500} width={130} height={150} rx={10} fill={fr > 12 + i * 12 ? '#ffd76a' : '#5a6a8a'} stroke="#6a3a1a" strokeWidth={8} /><path d={`M${x + 65} 500 V650 M${x} 575 H${x + 130}`} stroke="#6a3a1a" strokeWidth={6} /></g>)}</g>
    {[['M0 0 h60 v46 q0 14 -14 14 h-32 q-14 0 -14 -14Z M60 12 q26 0 26 18 t-26 14', 340, 330], ['M0 60 h110 M12 60 V22 q0 -22 22 -22 h42 q22 0 22 22 V60', 1500, 300], ['M50 0 V70 M22 70 h56 l14 60 h-84Z', 1540, 600], ['M0 0 h100 v70 h-100Z M0 0 l50 40 l50 -40', 270, 610]].map(([d, x, y], i) => <g key={i} transform={`translate(${x},${(y as number) + Math.sin(fr / 10 + i) * 14}) scale(${1.5 * pop(fr - b - i * 3)})`}><path d={d as string} fill="none" stroke="#6a3a1a" strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" /></g>)}</Sv>
    <Tag t="AN’ANAVIY OILA" at={a} y={60} size={56} bg={RED} color="#fff" rot={-2} /><Tag t="UY ISHLARI" at={b} y={742} size={56} rot={2} /></>;
};
const Tear: React.FC<P> = ({s, T}) => {
  const fr = useCurrentFrame(), y = T(s.p.yr), at = T(s.p.at), k = tw(fr, at - 4, at + 26, 0, 1);
  const zig = [52, 47, 54, 46, 53, 48, 51], L = zig.map((x, i) => `${x}% ${(i / 6) * 100}%`);
  const half = (l: boolean) => <div style={{position: 'absolute', left: 460, top: 90, width: 1000, height: 700, clipPath: l ? `polygon(0 0,${L.join(',')},0 100%)` : `polygon(100% 0,${L.join(',')},100% 100%)`, transform: `translate(${(l ? -1 : 1) * k * 210}px,${k * 40}px) rotate(${(l ? -1 : 1) * k * 9}deg)`, filter: `drop-shadow(0 20px 40px #000a) grayscale(${k})`}}><div style={{position: 'absolute', inset: 0, background: '#fff'}} /><div style={{position: 'absolute', inset: 22, overflow: 'hidden'}}><div style={{position: 'absolute', width: 1520, height: 855, left: -400, top: -95}}><Clip id={`${s.id}_0`} /></div></div></div>;
  return <><Bg c="#2a3a5a" b="#0e1018" />{half(true)}{half(false)}{fr >= y ? <Odo n="2011" at={y} y={440} size={300} color={GOLD} dur={16} /> : null}</>;
};
const Permit: React.FC<P> = ({s, T}) => {
  const fr = useCurrentFrame(), at = T(s.p.at), k = pop(fr, 14, 120), st = tw(fr, at, at + 5, 2.6, 1);
  return <><Bg c="#3a4a9a" /><div style={{position: 'absolute', left: 500, top: 60, width: 920, height: 780, background: '#fdf8ec', boxSizing: 'border-box', padding: 60, transform: `translateY(${(1 - k) * 700}px) rotate(2deg) scale(${1 + fr * 0.0006})`, boxShadow: '0 40px 90px #0009'}}>
    <div style={{fontFamily: 'Playfair', fontStyle: 'italic', fontSize: 100, color: '#1c1a2a'}}>«Imagine»</div><div style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: 32, color: '#5a5470', marginTop: 8}}>John Lennon qo‘shig‘idan foydalanish</div>
    {[0, 1, 2, 3].map((i) => <div key={i} style={{height: 11, marginTop: 30, borderRadius: 5, background: '#1c1a2a26', width: `${tw(fr, 6 + i * 4, 22 + i * 4, 0, [100, 92, 97, 60][i])}%`}} />)}
    <svg viewBox="0 0 400 110" style={{position: 'absolute', left: 60, bottom: 60, width: 400}}><path d="M10 80 C40 10 60 10 62 60 S90 100 110 50 S140 30 150 70 S190 90 210 40 S250 20 262 66 S320 90 390 30" fill="none" stroke="#1c3a9a" strokeWidth={6} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - tw(fr, 14, 46, 0, 1, io)} /></svg></div>
    {fr >= at ? <div style={{position: 'absolute', left: 860, top: 480, transform: `rotate(-12deg) scale(${st})`, border: '14px solid #1f9a55', borderRadius: 22, padding: '0 36px 8px', fontFamily: 'Anton', fontSize: 150, color: '#1f9a55', background: '#fdf8ecdd'}}>RUXSAT</div> : null}<Txt t="Illyustrativ grafika — asl hujjat emas" y={850} size={24} color="#ffffffa0" /></>;
};
const Globe: React.FC<P> = ({s, len, T}) => {
  const fr = useCurrentFrame(), at = T(s.p.at), p = geoOrthographic().scale(370 + fr * 0.4).translate([960, 440]).rotate([-(20 + fr * 0.55), -24]), g = geoPath(p), pt: [number, number][] = [[-0.12, 51.5], [-74, 40.7], [2.3, 48.8], [37.6, 55.7], [139.7, 35.6], [28.9, 41], [13.4, 52.5]];
  return <><Bg c="#1a4a9a" b="#080c1c" /><Sv><circle cx={960} cy={440} r={376 + fr * 0.4} fill="#12305e" stroke="#7ab8ff" strokeWidth={4} />{WF.features.map((q: any, i: number) => <path key={i} d={g(q) || ''} fill={q.properties.name === 'Uzbekistan' ? GOLD : '#3a6ab0'} stroke="#12305e" strokeWidth={0.8} />)}{pt.map((q, i) => <path key={i} d={g({type: 'LineString', coordinates: [TAS, q]} as any) || ''} stroke={RED} strokeWidth={5} fill="none" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - tw(fr, 8 + i * 4, 30 + i * 4, 0, 1, io)} />)}</Sv>
    <Card x={300} y={430} w={440} h={248} at={6} rot={-4} border="4px solid #fff"><Clip id={`${s.id}_0`} /></Card><Slam t="XALQARO HODISA" at={at} y={750} size={170} color={GOLD} step={0.6} /></>;
};
const Licence: React.FC<P> = ({s, T}) => {
  const fr = useCurrentFrame(), d = T(s.p.d), at = T(s.p.at), o = T(s.p.org), k = pop(fr - o + 14, 14, 110), st = tw(fr, at, at + 5, 2.8, 1), sh = fr > at && fr < at + 10 ? Math.sin(fr * 3) * 10 : 0;
  return <><Bg c="#8a1a2a" b="#160c18" /><div style={{position: 'absolute', inset: 0, transform: `translate(${sh}px,${-sh * 0.6}px)`}}>
    <div style={{opacity: 1 - tw(fr, o - 14, o - 6)}}><Odo n="14.07.2015" at={3} y={440} size={360} color={GOLD} dur={Math.max(20, d)} /></div>
    {fr > o - 15 ? <div style={{position: 'absolute', left: 400, top: 80, width: 1120, height: 720, background: '#f7f0df', border: '14px solid #3a5a8a', boxSizing: 'border-box', borderRadius: 14, transform: `rotate(-1.5deg) scale(${0.6 + 0.4 * k})`, opacity: Math.min(1, k * 2), boxShadow: '0 40px 90px #000a'}}><Txt t="LITSENZIYA" x={546} y={36} size={110} font="Anton" color="#23406a" w={400} /><Txt t="«O‘ZBEKNAVO» ESTRADA BIRLASHMASI" x={546} y={186} size={34} color="#5a6a8a" />
      <div style={{position: 'absolute', left: 80, top: 280, width: 300, height: 350, overflow: 'hidden', border: '6px solid #23406a'}}><Face id={`${s.id}_0`} x={-430} y={-20} z={1.75} /></div>
      <div style={{position: 'absolute', left: 430, top: 290, fontFamily: 'Montserrat', fontWeight: 800, fontSize: 36, color: '#23406a', lineHeight: 1.75}}>Lola Yo‘ldosheva<br />Kasbi: xonanda<br />14.07.2015</div></div> : null}
    {fr >= at ? <div style={{position: 'absolute', left: 0, right: 0, top: 400, display: 'flex', justifyContent: 'center', transform: `rotate(-10deg) scale(${st})`}}><div style={{border: `18px solid ${RED}`, borderRadius: 26, padding: '0 50px 10px', fontFamily: 'Anton', fontSize: 190, color: RED, background: '#f7f0dfcc'}}>TO‘XTATILDI</div></div> : null}</div><Txt t="Illyustrativ grafika — asl hujjat emas" y={826} size={24} color="#ffffffa0" /></>;
};
const Hl: React.FC<{x: number; y: number; w: number; h: number; at: number}> = ({x, y, w, h, at}) => {const fr = useCurrentFrame(); return <div style={{position: 'absolute', left: x, top: y, height: h, width: tw(fr, at, at + 14, 0, w, io), background: '#ffd400', mixBlendMode: 'multiply', opacity: 0.75}} />;};
const Doc: React.FC<P> = ({s, len, T}) => {
  const fr = useCurrentFrame(), z = interpolate(fr, [0, len], [1, 1.07]);
  if (s.p.img === 'podr') return <><Bg light c="#7a8aa8" /><div style={{position: 'absolute', left: 310, top: 50, width: 1300, height: 770, overflow: 'hidden', borderRadius: 16, boxShadow: '0 40px 90px #0007', transform: `scale(${z}) rotate(-1deg)`, background: '#fff'}}><Pic src="art/podr.jpg" style={{width: 1300}} /><Hl x={36} y={126} w={810} h={96} at={14} /><Hl x={36} y={226} w={700} h={96} at={24} /><Hl x={36} y={326} w={815} h={96} at={34} /></div><Tag t="«Mashhur xonanda Lola Yo‘ldosheva litsenziyadan mahrum qilindi»" at={48} y={742} size={36} bg={INK} color={PAPER} /></>;
  const a = T(s.p.say[0][1]), b = T(s.p.say[1][1]);
  return <><Bg light c="#c2643a" /><div style={{position: 'absolute', left: 260, top: 80, width: 1400, height: 440, borderRadius: 18, background: '#fff', overflow: 'hidden', boxShadow: '0 40px 90px #0006', transform: `scale(${z}) rotate(-0.8deg)`}}><Pic src="art/rferl_h.png" style={{width: 1300, left: 40, top: 20}} /><div style={{position: 'absolute', left: 0, right: 0, top: 160, height: 3, background: '#0002'}} /><Pic src="art/rferl.png" style={{width: 1300, left: 50, top: 210}} /><Hl x={614} y={278} w={248} h={50} at={a} /><Hl x={940} y={278} w={256} h={50} at={b} /></div>
    <Slam t={s.p.say[0][0]} at={a} to={b - 2} y={690} size={170} color={RED} step={0.5} /><Slam t={s.p.say[1][0]} at={b} y={690} size={170} color={RED} step={0.5} /></>;
};
const News: React.FC<P> = ({s, T}) => {
  const fr = useCurrentFrame(), at = T(s.p.at), z = tw(fr, 0, at + 10, 0, 1, io), sc = 2100 - z * 1720;
  const p = geoMercator().center([69 - z * 30, 41 + z * 4]).scale(sc).translate([960, 480]), g = geoPath(p), tg: [number, number][] = [[37.6, 55.75], [14.4, 50.08], [-0.12, 51.5], [71.4, 51.1], [28.97, 41], [-74, 40.7]];
  return <><AbsoluteFill style={{background: 'radial-gradient(#2a1b42,#0c0a1c)'}} /><Sv>{WF.features.map((q: any, i: number) => {const b = g.bounds(q); return b[1][0] < -100 || b[0][0] > 2020 ? null : <path key={i} d={g(q) || ''} fill={q.properties.name === 'Uzbekistan' ? GOLD : '#3a2f62'} stroke="#5a4b92" strokeWidth={1.2} />;})}
    {tg.map((q, i) => {const A = p(TAS)!, B = p(q)!, d = `M${A} Q${(A[0] + B[0]) / 2} ${Math.min(A[1], B[1]) - 140} ${B}`, t0 = at - 4 + i * 4; return <g key={i}><path d={d} stroke={RED} strokeWidth={6} fill="none" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - tw(fr, t0, t0 + 16, 0, 1, io)} />{fr > t0 + 14 ? <circle cx={B[0]} cy={B[1]} r={12 * pop(fr - t0 - 14)} fill="#fff" /> : null}</g>;})}</Sv>
    <Slam t="O‘ZBEKISTON" at={4} to={at - 4} y={760} size={150} color={GOLD} step={0.6} /><Slam t="XORIJIY MATBUOT" at={at} y={760} size={170} step={0.6} /></>;
};
const YtGone: React.FC<P> = ({s, T}) => {
  const fr = useCurrentFrame(), m = s.p.mode, at = m === 'gone' ? T(s.p.at) : m === 'tease' ? 26 : 0;
  const n = s.c.length;
  return <><Bg c="#8a1a2a" b="#0f0f14" /><div style={{position: 'absolute', left: 230, top: 40, width: 1460, display: 'flex', alignItems: 'center', gap: 18}}><svg width={84} height={60} viewBox="0 0 84 60"><rect width={84} height={60} rx={16} fill="#ff0033" /><path d="M34 16 L58 30 L34 44Z" fill="#fff" /></svg><div style={{fontFamily: 'Montserrat', fontWeight: 900, fontSize: 40, color: PAPER}}>Lola · YouTube kanali</div><div style={{marginLeft: 'auto', fontFamily: 'Montserrat', fontWeight: 800, fontSize: 32, color: '#fff9'}}>{(() => {const g = s.c.filter((_, i) => m === 'back' ? fr > 6 + i * 5 : fr < at + i * 7).length; return m === 'back' ? 'kanal tiklandi' : g ? 'videolar' : '0 ta video';})()}</div></div>
    {s.c.map((_, i) => {const t0 = at + i * (m === 'tease' ? 3 : 7), k = m === 'back' ? pop(fr - 6 - i * 5, 13, 200) : 1 - tw(fr, t0, t0 + 9, 0, 1, io), x = 230 + (i % 3) * 495, y = 130 + ((i / 3) | 0) * 262;
      return <div key={i} style={{position: 'absolute', left: x, top: y, width: 470, height: 246}}><div style={{position: 'absolute', inset: 0, borderRadius: 16, border: '3px dashed #ffffff30', boxSizing: 'border-box'}} />{k > 0.01 ? <div style={{position: 'absolute', inset: 0, borderRadius: 16, overflow: 'hidden', transform: `scale(${k}) rotate(${(1 - k) * (i % 2 ? 14 : -14)}deg)`, filter: m !== 'back' && k < 0.98 ? 'grayscale(1) brightness(1.6)' : undefined}}>{fr < 90 || m === 'back' ? <Clip id={`${s.id}_${i}`} /> : <Clip id={`${s.id}_${i}`} />}</div> : null}</div>;})}
    {m === 'gone' ? <><Slam t="2020" at={T(s.p.yr)} to={at - 6} y={470} size={420} color={GOLD} /><Slam t="VAQTINCHA O‘CHIRILDI" at={at + 26} y={500} size={210} color={RED} step={0.5} /></> : m === 'back' ? <Slam t="QAYTA TIKLANDI" at={36} y={500} size={200} color={GOLD} step={0.5} /> : <Slam t="O‘CHIRILDI?" at={50} y={500} size={240} color={RED} step={0.6} />}</>;
};
const Bars: React.FC<P> = ({s, len, T}) => {
  const fr = useCurrentFrame(), at = T(s.p.at);
  return <><Cam s={s} len={len} />{Array.from({length: 9}, (_, i) => <div key={i} style={{position: 'absolute', left: 90 + i * 215, top: -1100 + 1100 * tw(fr, at - 6 + i, at + 4 + i, 0, 1, (x) => x * x), width: 34, height: 1090, background: 'linear-gradient(90deg,#15151c,#8a8f9e,#23242e)', boxShadow: '12px 0 24px #0008'}} />)}<Slam t="ERKINLIK CHEKLANSA" at={at + 10} y={650} size={170} step={0.5} /></>;
};
const Rewind: React.FC<P> = ({s, len, T}) => {
  const fr = useCurrentFrame(), at = T(s.p.at), y = Math.round(tw(fr, 14, at + 6, 2017, 1999, io)), v = y !== 1999 && fr > 14;
  return <><Cam s={s} len={len} style={{filter: `sepia(${tw(fr, 0, at)}) brightness(.7)`}} />
    {v ? Array.from({length: 7}, (_, i) => <div key={i} style={{position: 'absolute', left: 0, right: 0, height: 5 + random(`h${i}${fr}`) * 26, top: random(`t${i}${fr}`) * 1080, background: '#ffffff26'}} />) : null}
    <div style={{position: 'absolute', left: 0, right: 0, top: 210, textAlign: 'center', fontFamily: 'Anton', fontSize: 470, lineHeight: 1.1, color: GOLD, textShadow: v ? '-14px 0 #ff2e58aa, 14px 0 #5bc8ffaa' : '0 16px 60px #000', transform: `skewX(${v ? -7 : 0}deg)`}}>{y}</div><Txt t="◀◀ VAQT ORTGA QAYTADI" y={120} size={44} /></>;
};
const Paths: React.FC<P> = ({s, T}) => {
  const fr = useCurrentFrame(), sp = T(s.p.split), yr = T(s.p.yrs), j = T(s.p.join);
  const A = 'M180 440 C420 440 480 140 760 140 S1280 140 1420 440', B = 'M180 440 C420 440 480 740 760 740 S1280 740 1420 440', k = tw(fr, sp - 10, sp + 34, 0, 0.55, io) + tw(fr, yr, j + 24, 0, 0.45, io), h = pop(fr - j - 22, 10, 160);
  const L = (d: string, c: string) => <><path d={d} stroke="#ffffff22" strokeWidth={12} strokeDasharray="6 24" strokeLinecap="round" fill="none" /><path d={d} stroke={c} strokeWidth={14} strokeLinecap="round" fill="none" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - k} /></>;
  return <><Bg c="#7a2a6a" /><Sv>{L(A, GOLD)}{L(B, '#5BC8FF')}<circle cx={180} cy={440} r={26} fill="#fff" /><text x={180} y={380} textAnchor="middle" fontFamily="Anton" fontSize={64} fill={PAPER}>1999</text><text x={180} y={530} textAnchor="middle" fontFamily="Montserrat" fontWeight={800} fontSize={34} fill={PAPER}>London</text>
      <path d="M0 60 C-110 -10 -56 -92 0 -40 C56 -92 110 -10 0 60Z" fill={RED} transform={`translate(1500 440) scale(${Math.max(0, h) * (2.1 + 0.1 * Math.sin(fr / 4))})`} /></Sv>
    <Slam t="HAR KIM O‘Z YO‘LIDA" at={sp} to={yr - 4} y={440} x={860} size={110} max={900} step={0.6} />{fr >= yr ? <Slam t="15+ YIL" at={yr} x={790} y={440} size={230} max={800} color={GOLD} /> : null}<Tag t="TAQDIR BIRLASHTIRDI" at={j + 22} x={1500} y={650} size={42} bg={RED} color="#fff" /></>;
};
const Trophies: React.FC<P> = ({s, T}) => {
  const fr = useCurrentFrame();
  return <><Bg c="#8a6a1a" /><Slam t="«TARONA» MUKOFOTI" at={3} y={130} size={110} color={GOLD} step={0.6} />{[['SAHNA LIBOSI', s.p.a], ['AYOL XONANDA', s.p.b], ['ALBOM', s.p.c3]].map(([t, a], i) => {const at = T(a) - 4, k = pop(fr - at, 12, 150), x = 400 + i * 560; return <div key={i} style={{position: 'absolute', left: x - 260, top: 230, width: 520, transform: `translateY(${(1 - k) * 700}px)`, opacity: fr < at ? 0 : 1, textAlign: 'center'}}><AbsoluteFill style={{background: 'radial-gradient(circle at 50% 38%,#ffd76a66,transparent 60%)', height: 500}} /><svg viewBox="0 0 200 230" width={330}><path d="M50 20 H150 V80 Q150 135 100 140 Q50 135 50 80Z" fill="#ffc83d" /><path d="M50 35 H22 Q18 90 60 96 M150 35 H178 Q182 90 140 96" stroke="#ffc83d" strokeWidth={11} fill="none" /><path d="M90 138 H110 V180 H90Z" fill="#d99a1a" /><path d="M60 180 H140 L150 212 H50Z" fill="#7a3a1a" /><path d="M66 28 H80 V90 Q78 112 90 124 Q64 116 66 80Z" fill="#fff7" /><text x={100} y={88} textAnchor="middle" fontSize={46} fill="#7a3a1a">★</text></svg><div style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: 34, color: GOLD}}>ENG YAXSHI</div><div style={{fontFamily: 'Anton', fontSize: 68, color: PAPER, whiteSpace: 'nowrap'}}>{t}</div></div>;})}</>;
};
const Order: React.FC<P> = ({s, len, T}) => {
  const fr = useCurrentFrame(), at = T(s.p.at), k = pop(fr, 15, 120);
  return <><Bg c="#2a7a5a" b="#0c1a1c" /><div style={{position: 'absolute', left: 110, top: 80, width: 1080, height: 720, overflow: 'hidden', border: '16px solid #fff', boxSizing: 'border-box', transform: `rotate(-2deg) scale(${0.8 + 0.2 * k})`, boxShadow: '0 40px 90px #000a'}}><Pic src="art/order.jpg" style={{width: 1080, height: 720, left: -10, top: -14, transform: `scale(${1.02 + (fr / len) * 0.12})`, transformOrigin: '45% 40%'}} /></div>
    <Slam t="«DO‘STLIK»" at={at} x={1555} y={330} size={190} max={640} color={GOLD} /><Slam t="ORDENI" at={at + 8} x={1555} y={510} size={190} max={600} /><Tag t="2025-yil avgust" at={at + 18} x={1555} y={640} size={42} bg={RED} color="#fff" /></>;
};
const Nominee: React.FC<P> = ({s, len, T}) => {
  const fr = useCurrentFrame(), at = T(s.p.at), k = pop(fr, 15, 130);
  return <><Blur id={`${s.id}_0`} d={0.55} /><div style={{position: 'absolute', left: 90, top: 90, width: 1060, height: 560, overflow: 'hidden', borderRadius: 18, background: '#000', boxShadow: '0 40px 90px #000c', transform: `translateX(${(1 - k) * -900}px) scale(${1 + fr * 0.0006})`}}><Pic src="art/bmva.png" style={{width: 1060}} /><div style={{position: 'absolute', left: 14, top: 220, height: 40, width: tw(fr, 14, 30, 0, 430, io), border: `5px solid ${GOLD}`, borderRadius: 8, boxShadow: `0 0 30px ${GOLD}`}} /></div>
    <Card x={1530} y={360} w={600} h={338} at={8} rot={3} border="6px solid #fff"><Cam s={s} len={len} /></Card><Tag t="BEST CONCEPT · 2026" at={16} x={1530} y={560} size={40} bg="#ff1fd0" color="#fff" /><Slam t="NOMZOD" at={at} x={960} y={775} size={170} color={GOLD} /></>;
};
const Question: React.FC<P> = ({s, len}) => {
  const fr = useCurrentFrame();
  return <><Cam s={s} len={len} /><Shade pos="all" a={0.35} />{Array.from({length: 10}, (_, i) => {const a = (i / 10) * 6.283 + fr * 0.02, k = pop(fr - i * 1.5, 12, 170); return <div key={i} style={{position: 'absolute', left: 960 + Math.cos(a) * 700 * k - 65, top: 430 + Math.sin(a) * 330 * k - 65, width: 130, height: 130, borderRadius: 65, background: i % 2 ? GOLD : RED, color: i % 2 ? INK : '#fff', fontFamily: 'Anton', fontSize: 76, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${k})`, boxShadow: '0 14px 40px #0009'}}>{i + 1}</div>;})}<Slam t="QAYSI BIRI?" at={12} y={430} size={250} max={1100} /></>;
};
const Quiz: React.FC<P> = ({s, len, T}) => {
  const O = [['A', 'MAYYA', 'Rossiyadagi ilk nomi', s.p.a, '#5BC8FF'], ['B', 'IMAGINE', 'Yoko Ono ruxsati', s.p.b, '#9D8CFF'], ['C', 'HUQUQSHUNOS', 'Oliy ma’lumoti', s.p.c3, '#7CFFB2']];
  return <><Bg c="#4a2a8a" />{O.map(([l, t, u, a, c]: any, i) => {const at = T(a) - 3; return <Card key={i} x={350 + i * 610} y={450} w={560} h={640} at={at} rot={[-2, 0, 2][i]} border={`8px solid ${c}`}><div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 400, overflow: 'hidden'}}><div style={{position: 'absolute', left: -78, width: 711, height: 400}}><Clip id={`${s.id}_${i}`} /></div></div><div style={{position: 'absolute', left: 24, top: 344, width: 104, height: 104, borderRadius: 52, background: c, fontFamily: 'Anton', fontSize: 66, color: INK, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{l}</div><div style={{position: 'absolute', left: 30, right: 20, top: 456, fontFamily: 'Anton', fontSize: fit(t, 90, 440), color: PAPER}}>{t}</div><div style={{position: 'absolute', left: 30, top: 572, fontFamily: 'Montserrat', fontWeight: 800, fontSize: 30, color: c}}>{u}</div></Card>;})}</>;
};
const Comment: React.FC<P> = () => {
  const fr = useCurrentFrame(), t = 'Meni eng ko‘p ajablantirgan fakt — ', n = Math.floor(interpolate(fr, [10, 62], [0, t.length], cl)), k = pop(fr, 14, 150);
  return <><Bg light c="#8a8aff" />{['A', 'B', 'C', '?'].map((c, i) => <div key={i} style={{position: 'absolute', left: 260 + i * 400, top: 120 + Math.sin(fr / 9 + i) * 20, width: 200, height: 160, borderRadius: 40, background: ['#5BC8FF', '#9D8CFF', '#3fd98a', RED][i], fontFamily: 'Anton', fontSize: 100, color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${pop(fr - i * 3, 11, 180)}) rotate(${(i - 1.5) * 5}deg)`}}>{c}</div>)}
    <div style={{position: 'absolute', left: 310, top: 400, width: 1300, height: 250, background: '#fff', borderRadius: 36, boxShadow: '0 30px 80px #0005', transform: `translateY(${(1 - k) * 400}px)`}}><div style={{position: 'absolute', left: 44, top: 58, width: 110, height: 110, borderRadius: 55, background: GOLD, fontFamily: 'Anton', fontSize: 60, display: 'flex', alignItems: 'center', justifyContent: 'center', color: INK}}>S</div><div style={{position: 'absolute', left: 190, top: 48, fontFamily: 'Montserrat', fontWeight: 800, fontSize: 30, color: '#888'}}>Izoh qoldiring</div><div style={{position: 'absolute', left: 190, top: 96, fontFamily: 'Montserrat', fontWeight: 800, fontSize: 46, color: INK, whiteSpace: 'pre'}}>{t.slice(0, n)}<span style={{opacity: fr % 16 < 9 ? 1 : 0, color: RED}}>|</span></div><div style={{position: 'absolute', left: 190, right: 60, top: 180, height: 5, background: INK}} /></div><Slam t="IZOHLARDA YOZING" at={30} y={760} size={140} color={RED} step={0.5} /></>;
};
const Mystery: React.FC<P> = () => {
  const fr = useCurrentFrame();
  return <><Bg c="#5a1a7a" b="#0d0a18" />{[0, 1, 2].map((i) => {const k = pop(fr - 4 - i * 6, 13, 130), x = 430 + i * 530; return <div key={i} style={{position: 'absolute', left: x - 220, top: 130, width: 440, height: 600, transform: `translateY(${(1 - k) * 800}px) rotate(${(i - 1) * 3}deg)`, borderRadius: 26, overflow: 'hidden', background: ['linear-gradient(#5BC8FF,#1a3a7a)', 'linear-gradient(#ffc83d,#a83a1a)', 'linear-gradient(#ff6fa3,#5a1a6a)'][i], boxShadow: '0 30px 80px #000a'}}><svg viewBox="0 0 440 600"><circle cx={220} cy={230} r={98} fill="#0d0a18" /><path d="M40 600 Q50 372 220 362 Q390 372 400 600Z" fill="#0d0a18" /><text x={220} y={280} textAnchor="middle" fontFamily="Anton" fontSize={140} fill={PAPER} transform={`translate(220 230) scale(${1 + 0.08 * Math.sin(fr / 6 + i)}) translate(-220 -230)`}>?</text></svg></div>;})}<Slam t="KEYINGI YULDUZ KIM?" at={40} y={790} size={140} color={GOLD} step={0.6} /></>;
};
const Subscribe: React.FC<P> = ({s, len, T}) => {
  const fr = useCurrentFrame(), a = T(s.p.a), b = T(s.p.b), on = fr > a + 8, lk = fr > b + 4, cx = interpolate(fr, [a - 12, a + 6, b - 8, b + 3], [1500, 860, 860, 1290], {...cl, easing: io}), cy = interpolate(fr, [a - 12, a + 6, b - 8, b + 3], [1000, 700, 700, 690], {...cl, easing: io}), pr = (t: number) => (fr >= t && fr < t + 5 ? 0.9 : 1);
  return <><Blur id={`${s.id}_0`} d={0.3} /><Pic src="cut/o8.png" style={{width: 1920, height: 1080, left: 0, top: 0, filter: 'drop-shadow(0 10px 40px #000a)'}} /><Shade a={0.7} />
    <div style={{position: 'absolute', left: 520, top: 600, width: 620, height: 170, borderRadius: 85, background: on ? '#e8e8ee' : '#ff0033', transform: `scale(${pr(a + 5) * (1 + 0.02 * Math.sin(fr / 5))})`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Anton', fontSize: 82, color: on ? INK : '#fff', boxShadow: '0 24px 60px #0009'}}>{on ? 'OBUNA ✓' : 'OBUNA BO‘LING'}</div>
    <div style={{position: 'absolute', left: 1190, top: 600, width: 200, height: 170, borderRadius: 60, background: lk ? GOLD : '#ffffffee', transform: `scale(${pr(b + 2) * (lk ? 1 + 0.15 * Math.max(0, 1 - (fr - b) / 14) : 1)})`, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><svg viewBox="0 0 24 24" width={110}><path fill={INK} d="M2 21h4V9H2v12zm20-11c0-1.1-.9-2-2-2h-6.3l1-4.6V3c0-.4-.2-.8-.4-1.1L13.200 1 6.600 7.600C6.200 8 6 8.500 6 9v10c0 1.100.9 2 2 2h9c.8 0 1.500-.5 1.800-1.200l3-7c.1-.3.2-.5.2-.8v-2z" /></svg></div>
    <svg viewBox="0 0 24 24" width={90} style={{position: 'absolute', left: cx, top: cy, filter: 'drop-shadow(0 6px 12px #000a)'}}><path d="M4 1 L20 12 L12.500 13 L17 21 L13.500 23 L9 14.500 L4 19Z" fill="#fff" stroke="#000" strokeWidth={1.200} /></svg></>;
};
import shots from './data/shots.json';
const CREDITS = Array.from(new Set((shots as any).shots.flatMap((q: Shot) => q.label ? q.label.replace('Manba: ', '').replace(' / YouTube', '').split(' · ') : []))) as string[];
const Credits: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame();
  return <><Bg c="#4a3a1a" /><Slam t="VIDEO MANBALARI" at={3} y={120} size={110} color={GOLD} step={0.5} /><div style={{position: 'absolute', left: 170, right: 130, top: 235, columns: 3, columnGap: 40}}>{CREDITS.map((c, i) => <div key={c} style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: 28, lineHeight: '56px', color: PAPER, opacity: tw(fr, 6 + i, 16 + i), breakInside: 'avoid', whiteSpace: 'nowrap'}}><span style={{color: RED}}>▸ </span>{c.replace(/\(rferl.org\), /, '')}</div>)}</div>
    <Txt t="Barcha havolalar video tavsifida. Videolar huquqi o‘z egalariga tegishli." at={30} y={880} size={32} color={GOLD} /><Txt t="Musiqa va ovoz effektlari shu video uchun original yaratilgan." at={36} y={930} size={26} color="#ffffffb0" /></>;
};

export const KINDS: Record<string, React.FC<P>> = {full: Full, shatter: Shatter, title: Title, wall: Wall, duel: Duel, filmcard: FilmCard, song: Song, sealed: Sealed, wipe: Wipe, ten: Ten, chap: Chap, split2: Split2, calendar: Calendar, photo: Photo, vinyl: Vinyl, family: Family, relation: Relation, mon: Mon, flip: Flip, tv: Tv, mapru: MapRu, mapuz: MapUz, balance: Balance, diploma: Diploma, stamp: Stamp, filmstrip: FilmStrip, cinema: Cinema, player: Player, pillars: Pillars, darkstage: DarkStage, curtain: Curtain, names: Names, house: House, tear: Tear, permit: Permit, globe: Globe, licence: Licence, doc: Doc, news: News, ytgone: YtGone, bars: Bars, rewind: Rewind, paths: Paths, trophies: Trophies, order: Order, nominee: Nominee, question: Question, quiz: Quiz, comment: Comment, mystery: Mystery, subscribe: Subscribe, credits: Credits};
