import React from 'react';
import {AbsoluteFill, Audio, Easing, Img, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
import {At, C, EIO, Kin, Look, Photo, Rays, Scene, Shade, Tag, Vid, f, lerp, shake, sp} from './fx';
import {Yard, camMove} from './Yard';
import map from './map.json';

const fit: React.CSSProperties = {position: 'absolute', maxWidth: 'none'};
const Cut: React.FC<{src: string; w: number; x: number; y: number; rot?: number; glow?: string; s?: number}> = ({src, w, x, y, rot = 0, glow, s = 1}) =>
  <Img src={staticFile(`img/${src}`)} style={{...fit, width: w, left: x, top: y, transform: `rotate(${rot}deg) scale(${s})`, transformOrigin: '50% 60%', filter: `${glow ? `drop-shadow(0 0 34px ${glow}) ` : ''}drop-shadow(0 26px 40px rgba(0,0,0,.55)) contrast(1.06)`}} />;

/* 1. HOOK 0–4.44 */
const Hook = () => {
  const fr = useCurrentFrame(); const p = sp(fr, -3, 15, 120, 0.9), s1 = shake(fr, 3, 26), s2 = shake(fr, f(2.95), 26);
  const cam = fr >= f(1.62) && fr < f(2.45), end = fr >= f(2.45); const pop = sp(fr, f(2.45), 13, 180);
  return <AbsoluteFill style={{background: '#0d1220', transform: `translate(${s1.x + s2.x}px,${s1.y + s2.y}px)`}}>
    <AbsoluteFill style={{background: end ? 'radial-gradient(circle at 50% 45%, #ffd15c, #f08a1d 55%, #7a2208)' : 'radial-gradient(circle at 50% 45%, #2fc4ea, #0c5f93 55%, #071c38)'}} />
    <Rays color={end ? 'rgba(255,240,170,.6)' : 'rgba(255,255,255,.28)'} speed={1.1} />
    {cam && <AbsoluteFill><Vid id={1512} z={[1.12, 1.3]} len={30} from={-0 + 6} /><Shade top={0.6} /></AbsoluteFill>}
    {!cam && !end && <At y={300}><Kin t="TELE" at={f(0.5)} size={330} mode="slam" color="#fff" /></At>}
    {!cam && !end && <At y={610}><Kin t="BOSHLOVCHI" at={f(0.82)} size={206} mode="slam" color={C.gold} /></At>}
    {end && <At y={262}><Kin t="DILSHOD" at={f(2.48)} size={300} color="#fff" /></At>}
    {!cam && <Cut src="hero_cut.png" w={1230 + (1 - p) * 900} x={-75 - (1 - p) * 450} y={(end ? 600 : 760) - (1 - p) * 220 + (end ? (1 - pop) * 160 : 0)} rot={(end ? -1.5 : 2) + Math.sin(fr / 26) * 1.2} glow={end ? 'rgba(255,240,190,.75)' : 'rgba(255,255,255,.5)'} s={1 + fr * 0.0008} />}
    {!end && !cam && <AbsoluteFill style={{background: 'linear-gradient(180deg,transparent 66%,rgba(5,12,28,.75) 100%)'}} />}
    {cam && <At y={820}><Kin t="PRODYUSER" at={f(1.74)} size={228} mode="slam" color="#fff" /></At>}
    {cam && <REC />}
    {end && <AbsoluteFill style={{background: 'linear-gradient(180deg,transparent 60%,rgba(60,14,0,.85) 100%)'}} />}
    {end && <At y={1290}><Kin t="MIRZAMURODOV" at={f(2.95)} size={188} mode="slam" color={C.gold} /></At>}
    {fr < 9 && <AbsoluteFill style={{opacity: lerp(fr, 0, 9, 0.55, 0, Easing.linear), mixBlendMode: 'screen'}}><Vid id={4307} z={[1.3, 1.3]} /></AbsoluteFill>}
    {[f(1.62), f(2.45)].map((q) => <AbsoluteFill key={q} style={{background: '#fff', opacity: fr >= q ? lerp(fr, q, q + 6, 0.85, 0) : 0}} />)}
  </AbsoluteFill>;
};
const REC = () => {const fr = useCurrentFrame(); return <AbsoluteFill>
  {[[60, 230, 0], [960, 230, 90], [960, 1500, 180], [60, 1500, 270]].map(([x, y, r]) => <div key={r} style={{position: 'absolute', left: x, top: y, width: 70, height: 70, borderLeft: '7px solid #fff', borderTop: '7px solid #fff', transform: `rotate(${r}deg)`}} />)}
  <div style={{position: 'absolute', left: 90, top: 258, display: 'flex', alignItems: 'center', gap: 16, fontFamily: 'Inter', color: '#fff', fontSize: 40}}><div style={{width: 30, height: 30, borderRadius: 30, background: C.red, opacity: fr % 20 < 12 ? 1 : 0.2}} />REC</div></AbsoluteFill>;};

/* 2. Teatr rad etdi 4.44–7.64 */
const S2a = () => <AbsoluteFill><Vid id={43400} z={[1.35, 1.05]} len={36} /><Shade top={0.7} /><At y={430}><Kin t="TEATR" at={9} size={300} color={C.paper} stagger={1.4} /></At></AbsoluteFill>;
const S2b = () => {const fr = useCurrentFrame(); const at = f(0.98), s = shake(fr, at + 3, 34), p = sp(fr, at, 15, 260, 0.6);
  return <AbsoluteFill style={{transform: `translate(${s.x}px,${s.y}px)`}}><Vid id={43397} z={[1.05, 1.3]} py={-30} len={66} dim={0.28} /><Shade top={0.8} />
    <At y={330}><Kin t="“TILING" at={1} size={210} color={C.gold} /></At>
    <At y={560}><div style={{textAlign: 'center'}}>{[...'CHUCHUK”'].map((c, i) => <span key={i} style={{display: 'inline-block', fontFamily: 'Oswald', fontWeight: 700, fontSize: 224, lineHeight: 1.05, color: C.gold, textShadow: '0 10px 40px #000', opacity: fr > 14 + i ? 1 : 0, transform: `translateY(${Math.sin(fr / 3 + i * 1.1) * 13}px) rotate(${Math.sin(fr / 4 + i) * 5}deg)`}}>{c}</span>)}</div></At>
    {fr >= at && <div style={{position: 'absolute', left: 90, top: 1090, width: 900, textAlign: 'center', transform: `rotate(-9deg) scale(${3 - 2 * p})`, opacity: Math.min(1, p * 1.5)}}><span style={{display: 'inline-block', border: `16px solid ${C.red}`, borderRadius: 18, color: C.red, background: 'rgba(12,8,10,.72)', fontFamily: 'Oswald', fontWeight: 700, fontSize: 158, padding: '4px 34px 18px', lineHeight: 1.2}}>OLISHMAGAN</span></div>}
  </AbsoluteFill>;};

/* 3. Yillar o'tib → Prezident 7.64–11.33 */
const Clock = () => {const fr = useCurrentFrame(); const a = 5 * fr + fr ** 2 * 0.62; const z = lerp(fr, 0, 45, 0.9, 1.5, Easing.in(Easing.quad));
  return <AbsoluteFill><Vid id={41575} z={[1.1, 1.5]} len={42} dim={0.35} /><AbsoluteFill style={{transform: `scale(${z})`}}><svg viewBox="0 0 1080 1920"><g transform="translate(540 900)">
    <circle r="350" fill="rgba(8,10,20,.45)" stroke="#fff" strokeOpacity=".9" strokeWidth="7" />{Array.from({length: 60}, (_, i) => <rect key={i} x="-3" y="-335" width={i % 5 ? 4 : 10} height={i % 5 ? 20 : 52} fill={i % 5 ? '#ffffff99' : C.gold} transform={`rotate(${i * 6})`} />)}
    {[0, 1, 2, 3, 4, 5].map((k) => <rect key={k} x="-7" y="-300" width="14" height="330" rx="7" fill="#fff" opacity={k ? 0.22 - k * 0.03 : 1} transform={`rotate(${a - k * (2 + fr * 0.35)})`} />)}
    <rect x="-10" y="-200" width="20" height="230" rx="10" fill={C.gold} transform={`rotate(${a / 12})`} /><circle r="20" fill={C.red} /></g></svg></AbsoluteFill>
    <At y={1330}><Kin t="YILLAR O‘TIB..." at={3} size={150} /></At></AbsoluteFill>;};
const Duo: React.FC<{sub?: React.ReactNode; swap?: boolean; names?: boolean}> = ({sub, names = true}) => {const fr = useCurrentFrame(); const p = lerp(fr, 0, 13, 0, 1), q = lerp(fr, names ? f(1.05) : 5, (names ? f(1.05) : 5) + 13, 0, 1);
  return <AbsoluteFill style={{background: '#000'}}>
    <div style={{position: 'absolute', inset: 0, clipPath: `polygon(0 0, 100% 0, 100% ${100 - q * 53}%, 0 ${100 - q * 45}%)`}}><AbsoluteFill style={{transform: `translateY(${(1 - p) * -200}px)`}}>
      <Photo src="p6.jpg" h={[1720, 1800]} cx={[0.47, 0.44]} cy={0.5} oy={-60 - q * 170} len={100} blur={7} /><Photo src="p6_cut.png" h={[1720, 1900]} cx={[0.45, 0.43]} cy={0.5} oy={-40 - q * 190} len={100} /></AbsoluteFill></div>
    <div style={{position: 'absolute', inset: 0, clipPath: `polygon(0 ${156 - q * 100}%, 100% ${148 - q * 100}%, 100% 100%, 0 100%)`, opacity: q > 0 ? 1 : 0}}>
      <Photo src="podium.jpg" ar={16 / 9} h={[1560, 1640]} cx={[0.58, 0.55]} cy={0.5} oy={530} len={100} /></div>
    <svg viewBox="0 0 1080 1920" style={{position: 'absolute', opacity: q}}><path d={`M0 ${1066} L1080 ${912}`} stroke={C.gold} strokeWidth="12" strokeDasharray="1100" strokeDashoffset={1100 * (1 - q)} /></svg>
    <Shade top={0.25} bottom={0.6} />
    {names && <At y={215} x={60}><Tag t="Shavkat Mirziyoyev · Prezident" at={8} /></At>}{names && <At y={1585} x={60}><Tag t="Dilshod Mirzamurodov" at={f(1.05) + 8} bg={C.cyan} /></At>}{sub}
  </AbsoluteFill>;};

/* 4. Xarita: Sirdaryo 11.33–13.0 */
const Mapa: React.FC<{route?: boolean}> = ({route}) => {const fr = useCurrentFrame(); const sir = [745, 392], t = map.tashkent as number[];
  const z = route ? lerp(fr, 0, 50, 3.0, 4.6) : interpolate(fr, [0, 14, 34, 50], [0.98, 1.06, 4.3, 5.2], {extrapolateRight: 'clamp', easing: EIO});
  const k = route ? 1 : lerp(fr, 12, 34, 0, 1, EIO); const cx = 500 + (sir[0] + (route ? 12 : 0) - 500) * k, cy = 325 + (sir[1] - (route ? 24 : 0) - 325) * k;
  const pin = route ? 1 : sp(fr, 20, 11, 190); const draw = route ? lerp(fr, 8, 44, 0, 1, EIO) : 0; const S = 1 / z;
  return <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 45%, #15305a, #060a18 75%)'}}>
    <AbsoluteFill style={{backgroundImage: 'linear-gradient(rgba(120,180,255,.09) 2px,transparent 2px),linear-gradient(90deg,rgba(120,180,255,.09) 2px,transparent 2px)', backgroundSize: '90px 90px', transform: `perspective(900px) rotateX(18deg) scale(${1.4 + fr * 0.004})`}} />
    <AbsoluteFill style={{transform: 'perspective(1600px) rotateX(16deg) scale(1.08)'}}><svg viewBox="0 0 1080 1920"><g transform={`translate(540 880) scale(${z}) translate(${-cx} ${-cy})`}>
      {map.regions.map((r, i) => <path key={i} d={r.d} transform="translate(0 5)" fill="#02040b" />)}
      {map.regions.map((r, i) => {const on = r.name === 'Sirdaryo', g = on ? lerp(fr, route ? -20 : 16, route ? -10 : 26, 0, 1) : 0; return <path key={i} d={r.d} fill={on && g > 0 ? C.gold : '#23497f'} fillOpacity={on ? 1 : lerp(fr, route ? -20 : i * 0.7, route ? -10 : 9 + i * 0.7, 0, 1)} stroke={on && g > 0 ? '#fff3c9' : '#7fb4f2'} strokeWidth={(on ? 5 : 2.4) * S} />;})}
      {route && <><path d={`M${sir[0]} ${sir[1]} Q${sir[0] - 14} ${t[1] - 6} ${t[0]} ${t[1]}`} fill="none" stroke="#fff" strokeWidth={10 * S} strokeDasharray="100" pathLength={100} strokeDashoffset={100 * (1 - draw)} strokeLinecap="round" />{draw > 0.96 && [0, 1].map((i) => <circle key={i} cx={t[0]} cy={t[1]} r={(18 + ((fr * 2 + i * 30) % 60)) * S} fill="none" stroke="#fff" strokeWidth={5 * S} opacity={1 - ((fr * 2 + i * 30) % 60) / 60} />)}<circle cx={t[0]} cy={t[1]} r={16 * S} fill={C.red} stroke="#fff" strokeWidth={5 * S} /></>}
      <g transform={`translate(${sir[0]} ${sir[1]}) scale(${S * pin * 1.5}) translate(0 ${-(1 - pin) * 260})`}><path d="M0 0 C-60 -74 -52 -140 0 -142 C52 -140 60 -74 0 0Z" fill={C.red} stroke="#fff" strokeWidth="6" /><circle cy="-88" r="20" fill="#fff" /></g>
    </g></svg></AbsoluteFill>
    {route ? <><At y={1290} x={-190}><Kin t="SIRDARYO" at={4} size={92} color={C.gold} /></At><At y={430} x={170}><Kin t="TOSHKENT" at={30} size={92} /></At></> : <At y={1240}><Kin t="SIRDARYO" at={f(0.66)} size={236} mode="slam" color={C.gold} /></At>}
  </AbsoluteFill>;};
const Field = () => {const fr = useCurrentFrame(); const p = lerp(fr, 3, 18, 0, 1); return <AbsoluteFill><AbsoluteFill style={{transform: `scale(${1 + lerp(fr, 0, 49, 0, 0.9, Easing.in(Easing.cubic))})`, transformOrigin: '66% 49%'}}><Vid id={41397} z={[1.02, 1.05]} />
    <svg viewBox="0 0 1080 1920" style={{position: 'absolute'}}><circle cx="720" cy="945" r={150} fill="none" stroke={C.gold} strokeWidth="10" pathLength={100} strokeDasharray="100" strokeDashoffset={100 * (1 - p)} transform="rotate(-90 720 945)" /><path d="M620 1056 L470 1220" stroke={C.gold} strokeWidth="8" pathLength={100} strokeDasharray="100" strokeDashoffset={100 * (1 - lerp(fr, 12, 22, 0, 1))} /></svg></AbsoluteFill><Shade />
    <At y={1270} x={-60}><Kin t="BIR HOVLI" at={5} size={170} /></At></AbsoluteFill>;};

/* 5. 1990-yillar, devor-darmiyon 14.62–19 */
const Year = () => {const fr = useCurrentFrame(); const y = Math.round(lerp(fr, 0, 24, 2026, 1990, Easing.out(Easing.cubic))); const c = camMove(fr, 0, 56, {x: 1300, y: 900, z: 0.92}, {x: 1300, y: 1000, z: 0.8});
  return <AbsoluteFill><AbsoluteFill style={{filter: 'sepia(.75) contrast(1.05)'}}><Yard cam={c} /></AbsoluteFill><AbsoluteFill style={{background: 'rgba(20,10,5,.35)'}} />
    <At y={470}><div style={{display: 'flex', justifyContent: 'center', gap: 10}}>{[...String(y)].map((d, i) => <div key={i} style={{fontFamily: 'Oswald', fontWeight: 700, fontSize: 380, lineHeight: 1.1, width: 215, textAlign: 'center', color: C.paper, textShadow: '0 12px 50px #000', filter: fr < 22 && i > 1 ? `blur(${(22 - fr) * 0.35}px)` : undefined, transform: fr < 24 && i > 1 ? `translateY(${(random(`${fr}${i}`) - 0.5) * 60}px)` : undefined}}>{d}</div>)}</div></At>
    <At y={900}><Kin t="YILLAR" at={24} size={150} color={C.gold} /></At></AbsoluteFill>;};
const Wall = () => {const fr = useCurrentFrame(); const c = camMove(fr, 0, 66, {x: 1330, y: 1060, z: 0.78}, {x: 1330, y: 1090, z: 0.9}); const g = lerp(fr, f(0.65), f(0.65) + 8, 0, 1) * (0.7 + 0.3 * Math.sin(fr / 3));
  return <AbsoluteFill><Yard cam={c} wallGlow={g} kid={{x: 940, walk: 0, mouth: 0}} /><Shade top={0.6} bottom={0.5} /><At y={330}><Kin t="DEVOR-" at={f(0.6)} size={210} /></At><At y={550}><Kin t="DARMIYON" at={f(0.95)} size={210} color={C.gold} /></At></AbsoluteFill>;};

/* 6–7. Hofiz va kichkina Dilshod 19–29.1 */
const Mic = () => <AbsoluteFill><Vid id={44049} z={[1.35, 1.08]} len={70} /><Shade top={0.75} bottom={0.8} /><At y={300}><Kin t="HOFIZ" at={2} size={130} color={C.gold} /></At><At y={1150}><Kin t="QURBONJON" at={f(0.45)} size={196} /></At><At y={1360}><Kin t="AYTMATOV" at={f(1.1)} size={196} /></At></AbsoluteFill>;
const mouth = (fr: number) => Math.max(0, Math.sin(fr / 2.6) * 0.6 + Math.sin(fr / 4.3) * 0.5);
const Sing = () => {const fr = useCurrentFrame(); return <Yard cam={camMove(fr, 0, 88, {x: 1790, y: 1140, z: 1.75}, {x: 1540, y: 1090, z: 1.12})} sing={mouth(fr)} rings={lerp(fr, 4, 16, 0, 1)} />;};
const Child = () => {const fr = useCurrentFrame(); const w = lerp(fr, f(0.5), f(2.1), 0, 1, Easing.linear); return <Yard cam={camMove(fr, f(0.2), f(2.6), {x: 640, y: 1130, z: 1.5}, {x: 860, y: 1130, z: 1.42})} rings={1} kid={{x: 590 + w * 330, walk: w < 1 && w > 0 ? fr / 2.4 : 0, mouth: 0}} />;};
const ChildClose = () => {const fr = useCurrentFrame(); return <Yard cam={camMove(fr, 0, 74, {x: 920, y: 1190, z: 2.7}, {x: 960, y: 1180, z: 3.5})} rings={1} kid={{x: 920 + Math.sin(fr / 8) * 8, walk: 0, mouth: mouth(fr + 2)}} />;};

/* 8. San'atga mehr 29.11–34 */
const Love = () => {const fr = useCurrentFrame(); const n = f(1.05), x = f(1.5); const cr = lerp(fr, x, x + 7, 0, 1); const s = shake(fr, x + 3, 18);
  return <AbsoluteFill style={{transform: `translate(${s.x}px,${s.y}px)`}}><Vid id={443} z={[1.05, 1.22]} len={84} dim={0.5} />
    <At y={330}><Kin t="SAN’ATGA MEHR" at={5} size={150} color={C.paper} /></At>
    {fr >= n && <At y={830}><div style={{position: 'relative', transform: `rotate(${cr * -4}deg)`, opacity: 1 - cr * 0.35}}><Kin t="OILASI" at={n} size={300} mode="slam" /><div style={{position: 'absolute', left: 120, top: 172, height: 26, width: 840 * cr, background: C.red, transform: 'rotate(-5deg)', borderRadius: 13}} /></div></At>}
    <At y={1200}><Kin t="EMAS" at={x} size={210} mode="slam" color={C.red} /></At></AbsoluteFill>;};
const Neigh = () => {const fr = useCurrentFrame(); return <AbsoluteFill><Vid id={4632} z={[1.3, 1.08]} len={70} dim={0.1} /><Rays color="rgba(255,205,110,.32)" y="26%" /><Shade top={0.4} bottom={0.85} /><At y={1010}><Kin t="HOFIZ" at={f(0.8)} size={290} mode="slam" color={C.gold} /></At><At y={1310}><Kin t="QO‘SHNISI" at={f(1.32)} size={218} mode="slam" /></At>
  {Array.from({length: 26}, (_, i) => {const q = Math.max(0, fr - f(0.8)) / 40; const a = i * 0.77; return <div key={i} style={{position: 'absolute', left: 540 + Math.cos(a) * q * (420 + random(`e${i}`) * 420), top: 1150 + Math.sin(a) * q * 560, width: 10, height: 10, borderRadius: 9, background: C.gold, opacity: q > 0 ? Math.max(0, 1 - q) : 0}} />;})}</AbsoluteFill>;};

/* 9–10. Yo'l va eshik 34–38.8 */
const Road1 = () => <AbsoluteFill><Vid id={41574} z={[1.05, 1.35]} len={36} /><Shade top={0.7} /><At y={420}><Kin t="YO‘L" at={9} size={320} mode="slam" /></At></AbsoluteFill>;
const Road2 = () => <AbsoluteFill><Vid id={43298} z={[1.6, 1.25]} len={36} /><Shade top={0.8} bottom={0.6} /><At y={270}><Kin t="OSON" at={0} size={270} mode="slam" color={C.gold} /></At><At y={1180}><Kin t="BO‘LMADI" at={8} size={228} mode="slam" color={C.red} /></At></AbsoluteFill>;
const Doors = () => {const fr = useCurrentFrame(); const hit = f(1.75), a = interpolate(fr, [4, hit - 8, hit], [84, 62, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.quad)}); const s = shake(fr, hit, 46, 16); const z = lerp(fr, 0, hit, 1, 1.12, Easing.linear) + (fr >= hit ? 0.04 : 0);
  const door = (m: 1 | -1) => <div style={{position: 'absolute', left: m === 1 ? 90 : 540, top: 330, width: 450, height: 1230, transformOrigin: m === 1 ? '0 50%' : '100% 50%', transform: `rotateY(${m * a * -1}deg)`, background: 'linear-gradient(90deg,#4a1d12,#7a3219 45%,#54210f)', boxShadow: 'inset 0 0 60px rgba(0,0,0,.6)', border: '6px solid #2a0f08', boxSizing: 'border-box'}}>
    {[60, 480, 900].map((y, i) => <div key={y} style={{position: 'absolute', left: 48, right: 48, top: y, height: i === 2 ? 260 : 360, border: '10px solid #c98a35', borderRadius: 10, background: 'linear-gradient(135deg,#6b2a15,#401509)', boxShadow: 'inset 0 0 40px rgba(0,0,0,.55)'}} />)}
    <div style={{position: 'absolute', top: 620, [m === 1 ? 'right' : 'left']: 14, width: 26, height: 190, borderRadius: 14, background: 'linear-gradient(180deg,#ffe49a,#b9771e)'}} /></div>;
  return <AbsoluteFill style={{background: '#160a0c', transform: `translate(${s.x}px,${s.y}px) scale(${z})`}}>
    <div style={{position: 'absolute', left: 90, top: 330, width: 900, height: 1230, overflow: 'hidden'}}><div style={{position: 'absolute', left: -90, top: -330, width: 1080, height: 1920}}><Vid id={43407} z={[1.05, 1.15]} /></div><AbsoluteFill style={{background: 'radial-gradient(circle at 50% 40%,rgba(255,180,80,.45),transparent 70%)'}} /></div>
    <AbsoluteFill style={{perspective: 1500}}>{door(1)}{door(-1)}</AbsoluteFill>
    <div style={{position: 'absolute', left: 50, top: 290, width: 980, height: 1290, border: '40px solid #b27a2e', borderBottomWidth: 0, boxSizing: 'border-box', boxShadow: '0 0 80px #000, inset 0 0 40px #000'}} />
    <div style={{position: 'absolute', left: 230, top: 190, width: 620, height: 120, background: '#2a0f08', border: '8px solid #d79b45', borderRadius: 14, textAlign: 'center', fontFamily: 'Oswald', fontWeight: 700, fontSize: 80, lineHeight: '102px', color: C.gold, letterSpacing: 16, boxSizing: 'border-box'}}>TEATR</div>
    <div style={{position: 'absolute', left: 0, right: 0, top: 1570, bottom: -200, background: 'linear-gradient(180deg,#3a1a14,#0c0507)'}} />
    {fr >= hit && Array.from({length: 24}, (_, i) => {const q = (fr - hit) / 28; return <div key={i} style={{position: 'absolute', left: 540 + (random(`d${i}`) - 0.5) * 1100 * (0.3 + q), top: 1500 - random(`f${i}`) * 300 * q, width: 90, height: 90, borderRadius: 90, background: 'rgba(220,190,160,.35)', filter: 'blur(22px)', opacity: Math.max(0, 1 - q)}} />;})}
    {fr >= hit && <At y={850} rot={-6}><Kin t="YOPILDI" at={hit} maxW={760} size={280} mode="slam" color={C.red} style={{WebkitTextStroke: '4px #fff'}} /></At>}
    <AbsoluteFill style={{background: '#000', opacity: lerp(fr, hit, hit + 3, 0, 0.25)}} />
  </AbsoluteFill>;};

/* 11. O'ndan birini ham 38.8–45.2 */
const Says = () => {const fr = useCurrentFrame(); return <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 42%,#1d5a78,#07131f 75%)'}}><Rays color="rgba(120,210,255,.14)" /><Cut src="podium_cut.png" w={2150} x={-545 - fr * 1.2} y={620} s={1 + fr * 0.0015} glow="rgba(80,200,255,.5)" /><AbsoluteFill style={{background: 'linear-gradient(180deg,transparent 64%,#050b14 92%)'}} />
  <At y={250} x={90}><Kin t="“" at={2} size={520} color={C.gold} mode="slam" style={{textAlign: 'left'}} /></At><At y={1340}><Kin t="FARZANDLARI" at={f(1.35)} size={190} mode="slam" /></At></AbsoluteFill>;};
const Ten = () => {const fr = useCurrentFrame(); const c0 = f(0.35), one = f(2.15), nn = f(3.1); const z = lerp(fr, one, one + 14, 1, 1.05); const br = lerp(fr, nn, nn + 12, 0, 1);
  return <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 50%,#2a1420,#08060c 80%)'}}><AbsoluteFill style={{transform: `scale(${z})`}}>
    <At y={270}><Kin t="QIYINCHILIKLAR" at={2} size={142} color={C.paper} /></At>
    {Array.from({length: 10}, (_, i) => {const p = sp(fr, c0 + i * 4, 13, 210); return <div key={i} style={{position: 'absolute', left: 130, top: 1370 - i * 92 - (1 - p) * 500, width: 370, height: 78, borderRadius: 12, background: `linear-gradient(90deg,#ff6a3d,${C.red})`, boxShadow: '0 8px 24px rgba(232,53,43,.45), inset 0 3px 0 rgba(255,255,255,.35)', opacity: Math.min(1, p * 2) * (fr > one ? 0.75 : 1)}} />;})}
    <div style={{position: 'absolute', left: 580, top: 542, width: 370, height: 906, borderRadius: 14, border: '5px dashed rgba(120,210,255,.45)', boxSizing: 'border-box', opacity: lerp(fr, one - 14, one - 4, 0, 1)}} />
    {fr >= one && Array.from({length: 5}, (_, i) => <div key={i} style={{position: 'absolute', left: 584 + i * 73, top: 1366 + br * br * (300 + random(`m${i}`) * 500) - br * 90, width: 73, height: 78, background: C.cyan, opacity: (1 - br) * sp(fr, one), transform: `translateX(${(i - 2) * br * 90}px) rotate(${(random(`n${i}`) - 0.5) * br * 260}deg)`, borderRadius: br ? 6 : 0}} />)}
    <At y={850} x={580} w={370}><Kin t={fr >= nn ? '< 1/10' : '1/10'} key={fr >= nn ? 'z' : 'o'} at={fr >= nn ? nn : one + 3} maxW={350} size={fr >= nn ? 190 : 150} color={C.cyan} mode="slam" /></At>
    <At y={1478} x={130} w={370}><Kin t="DILSHOD" at={c0} size={88} color={C.gold} /></At><At y={1478} x={580} w={370}><Kin t="FARZANDLARI" at={one - 12} maxW={360} size={68} color={C.cyan} /></At>
  </AbsoluteFill></AbsoluteFill>;};

/* 12–13. Xafa emas, minnatdor 45.2–53.4 */
const Dom = () => <AbsoluteFill><Vid id={5246} z={[1.1, 1.3]} len={40} /><Shade /><At y={1250}><Kin t="QIZIG‘I..." at={2} size={170} color={C.gold} /></At></AbsoluteFill>;
const Hit = () => {const fr = useCurrentFrame(); const s = shake(fr, 8, 30); return <AbsoluteFill style={{transform: `translate(${s.x}px,${s.y}px)`}}><Vid id={40969} z={[1.05, 1.25]} len={40} /><Shade top={0.75} /><At y={380}><Kin t="YIQITMOQCHI" at={4} size={204} mode="slam" color={C.red} /></At></AbsoluteFill>;};
const Calm = () => {const fr = useCurrentFrame(); return <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 50%,#ffcf57,#e07b17 60%,#5b1c07)'}}><Rays color="rgba(255,250,200,.4)" speed={0.8} /><At y={290}><Kin t="XAFA EMAS" at={1} size={236} mode="slam" /></At><Cut src="podium_cut.png" w={2300} x={-600} y={610} s={1 + fr * 0.0016} glow="rgba(255,240,180,.8)" /><AbsoluteFill style={{background: 'linear-gradient(180deg,transparent 65%,rgba(60,16,0,.9) 98%)'}} /></AbsoluteFill>;};
const Runner = () => <AbsoluteFill><Vid id={32809} z={[1.1, 1.4]} len={66} from={4} /><Shade top={0.75} bottom={0.5} /><At y={300}><Kin t="TO‘SQINLIK" at={f(1.0)} size={206} mode="slam" color={C.red} /></At><Bars /></AbsoluteFill>;
const Bars = () => {const fr = useCurrentFrame(); const s = shake(fr, f(1.0), 20); return <AbsoluteFill style={{transform: `translate(${s.x}px,${s.y}px)`}}>{[0, 1, 2].map((i) => {const p = sp(fr, f(0.95) + i * 4, 14, 230); return <div key={i} style={{position: 'absolute', left: -40, top: 1080 + i * 150, width: 1160, height: 92, transform: `translateX(${(1 - p) * (i % 2 ? 1300 : -1300)}px) rotate(${[-3, 2.5, -1.5][i]}deg)`, background: 'repeating-linear-gradient(115deg,#E8352B 0 90px,#fff 90px 180px)', boxShadow: '0 14px 30px rgba(0,0,0,.6)', opacity: 0.96}} />;})}</AbsoluteFill>;};
const Steps = () => {const fr = useCurrentFrame(); const climb = lerp(fr, 14, 58, 0, 6, Easing.inOut(Easing.quad)); const st = Math.floor(climb), k = climb - st; const px = 130 + (st + k) * 130, py = 1390 - (st + EIO(k)) * 118 - Math.sin(k * Math.PI) * 60;
  return <AbsoluteFill style={{background: 'radial-gradient(circle at 78% 30%,#ffd977,#d5721c 40%,#2a0d12 85%)'}}><Rays y="30%" color="rgba(255,240,180,.35)" />
    {Array.from({length: 7}, (_, i) => {const p = sp(fr, i * 2, 14, 190); return <div key={i} style={{position: 'absolute', left: 60 + i * 130, top: 1390 - i * 118, width: 1100, height: 1400, transform: `translateY(${(1 - p) * 900}px) rotate(${(1 - p) * 20}deg)`, background: `linear-gradient(180deg,${i % 2 ? '#7d1f1a' : '#96261f'},#1c0809 70%)`, borderTop: `14px solid ${lerp(fr, 10 + i * 6, 18 + i * 6, 0, 1) > 0.5 ? C.gold : C.red}`}} />;}).reverse().reverse()}
    <svg viewBox="0 0 1080 1920" style={{position: 'absolute'}}><g transform={`translate(${px} ${py - 6})`} fill="none" stroke="#120709" strokeWidth="30" strokeLinecap="round"><circle cx="0" cy="-222" r="34" fill="#120709" stroke="none" /><path d="M0 -170V-90" strokeWidth="46" /><path d={`M0 -84 L${22 + Math.sin(k * 6) * 24} -44 L${14 + Math.sin(k * 6) * 26} -8`} /><path d={`M0 -84 L${-14 - Math.sin(k * 6) * 24} -44 L${-26 - Math.sin(k * 6) * 26} -8`} />{climb > 5.9 ? <path d="M0 -164 L-52 -232M0 -164 L52 -232" strokeWidth="22" /> : <path d={`M0 -160 L${36 * Math.cos(k * 6)} -112M0 -160 L${-36 * Math.cos(k * 6)} -112`} strokeWidth="22" />}</g></svg>
    <At y={330}><Kin t="MINNATDOR" at={2} size={232} mode="slam" /></At></AbsoluteFill>;};

/* 14–15. Bir kun keldi, uchrashuv 53.4–63.44 */
const Day = () => <AbsoluteFill><Vid id={50267} z={[1.45, 1.05]} len={48} /><Shade top={0.3} /><At y={840}><Kin t="BIR KUN" at={f(0.35)} size={270} mode="slam" /></At><At y={1130}><Kin t="KELDI" at={f(0.72)} size={330} mode="slam" color={C.gold} /></At></AbsoluteFill>;
const Hall = () => {const fr = useCurrentFrame(); return <AbsoluteFill><Photo src="p3.jpg" h={[1980, 2160]} cx={[0.72, 0.3]} len={54} /><Shade top={0.55} bottom={0.9} /><At y={1270} x={60}><Tag t="2026-yil 26-oktabr · “O‘zbekfilm”" at={12} /></At><At y={1350} x={60} w={960}><Kin t="KINO VA TELEVIDENIYE" at={8} size={108} style={{textAlign: 'left'}} /></At>{fr < 0 && null}</AbsoluteFill>;};
const Cam = () => <AbsoluteFill><Vid id={44069} z={[1.05, 1.2]} len={26} /><Shade /></AbsoluteFill>;
const Crowd = () => <AbsoluteFill><Photo src="p1.jpg" h={[2050, 2260]} cx={[0.2, 0.45]} len={34} /><Shade top={0.3} /></AbsoluteFill>;
const Pres = () => {const fr = useCurrentFrame(); return <AbsoluteFill><Photo src="p2.jpg" h={[1930, 2020]} cx={[0.5, 0.5]} len={40} blur={5} /><Photo src="p2_cut.png" h={[1930, 2240]} cx={[0.5, 0.5]} cy={0.46} len={40} /><Shade top={0.1} bottom={0.8} /><At y={1370}><Kin t="PREZIDENT" at={2} size={210} mode="slam" /></At>{fr < 0 && null}</AbsoluteFill>;};
const Watch = () => <Duo names={false} sub={<><At y={1530}><Kin t="YO‘LINI KUZATIB BORMOQDA" at={8} size={122} color={C.gold} stagger={0.6} /></At></>} />;

/* 16. Onasiga rahmat 63.44–67.84 */
const Mom = () => {const fr = useCurrentFrame(); const c = camMove(fr, 0, 128, {x: 860, y: 1050, z: 1.05}, {x: 700, y: 1210, z: 1.9}); const q = lerp(fr, f(1.0), f(2.6), 0, 1, EIO); const ex = 1500 + (735 - 1500) * q, ey = 480 + (1290 - 480) * q - Math.sin(q * Math.PI) * 190; const op = lerp(fr, f(2.6), f(2.6) + 12, 0, 1);
  return <AbsoluteFill><Yard cam={c} night={1} mother>
    {fr > f(1.0) && <g transform={`translate(${ex} ${ey}) rotate(${(1 - q) * 40 - 6}) scale(${1 - op * 0.3})`} opacity={1 - op}><circle r="170" fill="url(#sun)" opacity=".8" /><rect x="-66" y="-44" width="132" height="88" rx="8" fill="#fff6e0" /><path d="M-66 -40 L0 14 L66 -40" fill="none" stroke="#d99a2b" strokeWidth="7" /><circle cy="12" r="15" fill={C.red} /></g>}
    {op > 0 && Array.from({length: 9}, (_, i) => {const k = ((fr - f(2.6)) * 1.1 + i * 9) % 80 / 80; return <path key={i} transform={`translate(${690 + Math.sin(i * 2.1 + k * 3) * 170} ${1230 - k * 420}) scale(${0.5 + random(`o${i}`) * 0.6})`} d="M0 24 C-44 -10 -26 -44 0 -20 C26 -44 44 -10 0 24Z" fill={i % 2 ? C.gold : '#ff6b5e'} opacity={op * Math.sin(k * Math.PI)} />;})}
  </Yard><Shade top={0.6} bottom={0.4} /><At y={290}><Kin t="ONASIGA" at={f(0.4)} size={210} /></At><At y={510}><Kin t="ALOHIDA RAHMAT" at={f(1.6)} size={150} color={C.gold} /></At></AbsoluteFill>;};

/* 17–19. Savol va CTA */
const Ask = () => {const fr = useCurrentFrame(); const p = sp(fr, 0, 15, 130); return <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 45%,#234a9a,#0a1230 60%,#04060f)'}}><Rays color="rgba(130,170,255,.22)" speed={0.7} />
  {[[70, 620, 420, -14], [800, 560, 480, 12], [40, 1010, 230, 10], [900, 1010, 250, -10]].map(([x, y, z, r], i) => <div key={i} style={{position: 'absolute', left: x, top: y, fontFamily: 'Oswald', fontWeight: 700, fontSize: z, lineHeight: 1, color: C.gold, opacity: 0.85, transform: `scale(${sp(fr, 4 + i * 4)}) rotate(${r + Math.sin(fr / 9 + i) * 7}deg)`}}>?</div>)}
  <Cut src="hero_cut.png" w={1130} x={-25} y={560 + (1 - p) * 700} glow="rgba(130,180,255,.7)" s={1 + fr * 0.001} /><AbsoluteFill style={{background: 'linear-gradient(180deg,transparent 58%,rgba(4,6,15,.94) 90%)'}} />
  <At y={270}><Kin t="SIZNINGCHA" at={3} size={176} color={C.gold} /></At><At y={1290}><Kin t="NIMA OLIB CHIQDI?" at={f(1.65)} size={168} mode="slam" /></At></AbsoluteFill>;};
const Vote = () => {const fr = useCurrentFrame(); const b = f(1.0), p = lerp(fr, b - 2, b + 11, 0, 1), y = 1920 - p * 960;
  return <AbsoluteFill style={{background: '#000'}}><div style={{position: 'absolute', inset: 0, clipPath: `polygon(0 0,100% 0,100% ${(y - 60 * p) / 19.2}%,0 ${(y + 60 * p) / 19.2}%)`}}><AbsoluteFill style={{transform: `translateY(${-p * 330}px)`}}><Clip40962 /></AbsoluteFill><AbsoluteFill style={{background: 'linear-gradient(180deg,rgba(232,53,43,.12),rgba(60,5,5,.45))'}} /><At y={760 - p * 330}><Kin t="MEHNATMI?" at={2} size={236} mode="slam" /></At></div>
    <div style={{position: 'absolute', inset: 0, clipPath: `polygon(0 ${(y + 60 * p) / 19.2}%,100% ${(y - 60 * p) / 19.2}%,100% 100%,0 100%)`}}><AbsoluteFill style={{transform: 'translateY(420px)'}}><Vid id={4113} z={[1.05, 1.15]} /></AbsoluteFill><AbsoluteFill style={{background: 'rgba(60,25,0,.25)'}} /><At y={1130}><Kin t="ONASINING" at={b + 5} size={176} mode="slam" /></At><At y={1310}><Kin t="DUOSIMI?" at={b + 17} size={230} mode="slam" color={C.gold} /></At></div>
    {p > 0 && <div style={{position: 'absolute', left: -20, width: 1120, top: y - 7, height: 14, background: C.gold, transform: 'rotate(-6.34deg)', boxShadow: `0 0 50px ${C.gold}`}} />}</AbsoluteFill>;};
const Clip40962 = () => <Vid id={40962} z={[1.05, 1.2]} len={80} />;
const CTA = () => {const fr = useCurrentFrame(); const p = sp(fr, 1, 12, 220); return <AbsoluteFill><Vid id={4915} z={[1.2, 1.35]} len={34} dim={0.35} blur={3} />
  <div style={{position: 'absolute', left: 110, top: 560, width: 860, height: 470, borderRadius: 90, background: C.gold, transform: `scale(${p}) rotate(${-3 + Math.sin(fr / 6)}deg)`, boxShadow: '0 40px 90px rgba(0,0,0,.6)'}}><div style={{position: 'absolute', left: 120, bottom: -86, width: 0, height: 0, borderTop: `100px solid ${C.gold}`, borderRight: '120px solid transparent'}} />
    <div style={{textAlign: 'center', fontFamily: 'Oswald', fontWeight: 700, fontSize: 178, color: C.ink, lineHeight: 1.12, paddingTop: 28}}>IZOHLARDA<br />YOZING</div></div>
  <svg viewBox="0 0 200 200" style={{position: 'absolute', left: 440, top: 1200 + Math.sin(fr / 2.6) * 26, width: 200}}><path d="M100 10V170M30 104L100 176L170 104" stroke="#fff" strokeWidth="26" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg></AbsoluteFill>;};

export const Main: React.FC = () => <AbsoluteFill style={{background: C.ink}}>
  <Scene a={0} b={4.44} tout="zoom" name="1 Hook"><Hook /></Scene>
  <Scene a={4.44} b={5.5} tin="zoom" name="2a Teatr"><S2a /></Scene>
  <Scene a={5.5} b={7.64} tin="flash" tout="left" name="2b Rad"><S2b /></Scene>
  <Scene a={7.64} b={9.05} tin="left" tout="zoom" name="3a Yillar"><Clock /></Scene>
  <Scene a={9.05} b={11.33} tin="flash" tout="up" name="3b Prezident"><Duo /></Scene>
  <Scene a={11.33} b={13} tin="up" tout="zoom" name="4a Xarita"><Mapa /></Scene>
  <Scene a={13} b={14.62} tin="iris" tout="zoom" name="4b Hovli"><Field /></Scene>
  <Scene a={14.62} b={16.5} tin="zoom" name="5a 1990"><Year /></Scene>
  <Scene a={16.5} b={19} tin="flash" tout="left" name="5b Devor"><Wall /></Scene>
  <Scene a={19} b={21} tin="left" tout="zoom" name="6a Hofiz"><Mic /></Scene>
  <Scene a={21} b={23.9} tin="zoom" tout="left" name="6b Kuylaydi"><Sing /></Scene>
  <Scene a={23.9} b={26.6} tin="left" name="7a Bola"><Child /></Scene>
  <Scene a={26.6} b={29.11} tin="zoom" tout="up" name="7b Bola yaqin"><ChildClose /></Scene>
  <Scene a={29.11} b={31.1} tin="up" name="8a Oilasi emas"><Love /></Scene>
  <Scene a={31.1} b={34} tin="flash" tout="zoom" name="8b Hofiz"><Neigh /></Scene>
  <Scene a={34} b={35} tin="zoom" name="9a Yo'l"><Road1 /></Scene>
  <Scene a={35} b={36.07} tin="flash" tout="left" name="9b Oson emas"><Road2 /></Scene>
  <Scene a={36.07} b={38.79} tin="left" tout="zoom" name="10 Eshik"><Doors /></Scene>
  <Scene a={38.79} b={40.9} tin="zoom" tout="left" name="11a Aytishicha"><Says /></Scene>
  <Scene a={40.9} b={45.2} tin="left" tout="up" name="11b O'ndan bir"><Ten /></Scene>
  <Scene a={45.2} b={46.35} tin="up" name="12a Domino"><Dom /></Scene>
  <Scene a={46.35} b={47.7} tin="flash" name="12b Yiqitish"><Hit /></Scene>
  <Scene a={47.7} b={48.95} tin="zoom" tout="left" name="12c Xafa emas"><Calm /></Scene>
  <Scene a={48.95} b={51.35} tin="left" tout="up" name="13a To'siq"><Runner /></Scene>
  <Scene a={51.35} b={53.41} tin="up" tout="zoom" name="13b Minnatdor"><Steps /></Scene>
  <Scene a={53.41} b={55} tin="flash" tout="zoom" name="14 Bir kun"><Day /></Scene>
  <Scene a={55} b={56.45} tin="zoom" name="15a Zal"><Hall /></Scene>
  <Scene a={56.45} b={57.1} tin="flash" name="15b Ijodkor"><Cam /></Scene>
  <Scene a={57.1} b={57.9} tin="left" name="15c Auditoriya"><Crowd /></Scene>
  <Scene a={57.9} b={58.95} tin="zoom" name="15d Prezident"><Pres /></Scene>
  <Scene a={58.95} b={60.9} tin="iris" tout="zoom" name="15e Yo'l"><Mapa route /></Scene>
  <Scene a={60.9} b={63.44} tin="flash" tout="up" name="15f Kuzatadi"><Watch /></Scene>
  <Scene a={63.44} b={67.84} tin="up" tout="zoom" name="16 Onasi"><Mom /></Scene>
  <Scene a={67.84} b={70.8} tin="zoom" tout="left" name="17 Savol"><Ask /></Scene>
  <Scene a={70.8} b={73.59} tin="left" tout="zoom" name="18 Tanlov"><Vote /></Scene>
  <Scene a={73.59} b={74.67} tin="zoom" name="19 CTA"><CTA /></Scene>
  <Look />
  <Audio src={staticFile('mix.wav')} />
</AbsoluteFill>;
