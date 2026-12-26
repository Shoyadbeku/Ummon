import React from 'react';
import {AbsoluteFill, Easing, interpolate, random, useCurrentFrame} from 'remotion';
import {Big, BODY, C, cl, Clip, DISPLAY, Leak, ramp, Roll, Shade, Tag, usePop, useT, Wide} from './kit';

const Bg: React.FC<{id: string; dark?: number}> = ({id, dark = 0.45}) => <Clip id={id} zoom={[1.25, 1.35]} filter={`blur(26px) brightness(${dark}) saturate(1.3)`} />;
const center: React.CSSProperties = {position: 'absolute', width: '100%', textAlign: 'center'};

/** Hook sarlavhasi */
export const HookText: React.FC = () => {
  const t = useT(); const p = usePop(1.95, 9, 240);
  return (<>
    <AbsoluteFill style={{background: 'linear-gradient(180deg, transparent 50%, rgba(5,4,10,.86) 82%)'}} />
    <div style={{position: 'absolute', left: 60, top: 1130, transform: `scale(${1 + t * 0.02})`, transformOrigin: '0 100%'}}>
      <Big text="Tanimaydigan" at={0.04} size={170} />
      <div style={{display: 'flex', alignItems: 'center', gap: 30}}>
        <Big text="odam" at={0.3} size={182} />
        <div style={{opacity: t > 1.95 ? 1 : 0, transform: `scale(${2.6 - 1.6 * p}) rotate(-4deg)`, background: C.amber, color: C.ink, fontFamily: DISPLAY, fontSize: 182, lineHeight: 1.06, padding: '0 34px 14px'}}>KAM</div>
      </div>
    </div>
  </>);
};

/** "Shohruhxon o'zi kim?" */
export const WhoIs: React.FC = () => {
  const t = useT(); const p = usePop(1.0, 8, 160);
  return (<>
    <Clip id="q1" zoom={[1.1, 1.34]} filter="brightness(.42) contrast(1.2) saturate(.35)" />
    <div style={{position: 'absolute', left: 300, top: 150, fontFamily: DISPLAY, fontSize: 1150, lineHeight: 1.15, color: C.red, opacity: 0.9 * Math.min(1, p), mixBlendMode: 'screen', transform: `perspective(1200px) rotateY(${(1 - p) * 120 + Math.sin(t * 2.2) * 14}deg) scale(${p})`}}>?</div>
    <div style={{position: 'absolute', left: 60, top: 1050}}><Big text="Shohruhxon" at={0.05} size={190} /><Big text="o‘zi kim?" at={0.95} size={250} color={C.amber} /></div>
  </>);
};

/** Yurak ustidan chizish */
export const Crossed: React.FC = () => {
  const t = useT(); const r = interpolate(t, [1.1, 1.18, 1.7], [0, 0.5, 0.12], cl);
  return (<><Clip id="x1" zoom={[1.02, 1.1]} hit={1.12} /><AbsoluteFill style={{background: C.red, mixBlendMode: 'multiply', opacity: r}} /><Shade /></>);
};

export const RealName: React.FC = () => {
  const t = useT(); const p = ramp(t, 0.85, 1.5);
  return (<>
    <Clip id="n1" zoom={[1.0, 1.14]} /><Shade />
    <div style={{position: 'absolute', left: 64, top: 1110}}>
      <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 50, color: C.amber, opacity: ramp(t, 0.5, 0.8), letterSpacing: 6}}>ASL ISMI</div>
      <Big text="Shohruh" at={1.05} size={200} /><Big text="Yo‘ldoshev" at={1.3} size={200} />
      <div style={{height: 12, width: 860 * p, background: C.amber, marginTop: 14}} />
    </div>
  </>);
};

export const Born: React.FC = () => {
  const t = useT(); const c = usePop(2.05, 11, 170), k = usePop(0.02, 14, 120);
  return (<>
    <Bg id="a85" dark={0.5} />
    <div style={{position: 'absolute', left: 150, top: 640, width: 780, height: 830, transform: `perspective(1500px) translateY(${(1 - k) * 1200}px) rotate(${-3 + t}deg) rotateY(${Math.sin(t * 1.5) * 5}deg)`, border: '22px solid #f4ecd9', borderBottomWidth: 90, boxShadow: '0 50px 100px rgba(0,0,0,.7)', overflow: 'hidden', background: '#222'}}>
      <Clip id="a85" zoom={[1.02, 1.14]} filter="sepia(.35) contrast(1.05)" />
      <div style={{position: 'absolute', left: 24, bottom: 18, fontFamily: BODY, fontWeight: 800, fontSize: 38, color: '#fff', textShadow: '0 2px 10px #000'}}>Toshkent, 1985-yil (arxiv)</div>
    </div>
    <div style={{...center, top: 210}}><Roll from={2026} to={1985} at={0.12} dur={1.0} size={400} /></div>
    <div style={{position: 'absolute', right: 110, top: 1300, width: 330, textAlign: 'center', opacity: t > 2.05 ? 1 : 0, transform: `scale(${c}) rotate(${8 - 3 * c}deg)`, borderRadius: 26, overflow: 'hidden', boxShadow: '0 30px 70px rgba(0,0,0,.7)'}}>
      <div style={{background: C.red, color: '#fff', fontFamily: DISPLAY, fontSize: 74, lineHeight: 1.35}}>MAY</div><div style={{background: '#fff', color: C.ink, fontFamily: DISPLAY, fontSize: 210, lineHeight: 1.2}}>29</div>
    </div>
  </>);
};

export const Tashkent: React.FC = () => {
  const t = useT(); const p = usePop(0.18, 9, 200);
  return (<>
    <Clip id="tosh" zoom={[1.5, 1.05]} /><Shade />
    <svg viewBox="0 0 100 130" style={{position: 'absolute', left: 440, top: 860 - (1 - p) * 700, width: 200, filter: 'drop-shadow(0 24px 30px rgba(0,0,0,.6))'}}><path d="M50 128C20 84 6 68 6 46a44 44 0 0 1 88 0c0 22-14 38-44 82z" fill={C.red} /><circle cx="50" cy="46" r="18" fill="#fff" /></svg>
    <div style={{...center, top: 1160}}><Big text="Toshkent" at={0.2} size={230} style={{display: 'inline-block'}} /></div><Leak at={0.05} />
  </>);
};

export const Parents: React.FC = () => {
  const t = useT(); const s = ramp(t, 2.2, 2.65, Easing.bezier(0.7, 0, 0.2, 1)); const h = 1920 - 960 * s;
  return (<AbsoluteFill style={{background: C.ink}}>
    <div style={{position: 'absolute', top: 0, left: 0, width: 1080, height: h, overflow: 'hidden'}}>
      <Clip id="ota" zoom={[1.02, 1.12]} /><Shade />
      <Tag name="Alisher Yo‘ldoshev" role="aktyor, otasi" at={0.75} style={{bottom: 70 + 480 * (1 - s)}} size={90} />
    </div>
    <div style={{position: 'absolute', top: h, left: 0, width: 1080, height: 960, overflow: 'hidden'}}>
      <Clip id="ona" zoom={[1.02, 1.12]} /><Shade />
      <Tag name="Zeba Navro‘zova" role="onasi" at={2.45} style={{bottom: 90}} size={90} color="#FF8FB1" />
    </div>
    <div style={{position: 'absolute', top: h - 6, width: 1080 * ramp(t, 2.4, 2.9), height: 12, background: C.amber}} />
  </AbsoluteFill>);
};

export const Blood: React.FC = () => {
  const t = useT(); const W = 1080, Y = 860; let d = `M0 ${Y}`;
  for (let x = 0; x <= W; x += 6) { const u = (x % 360) / 360; const y = u > 0.42 && u < 0.58 ? Math.sin((u - 0.42) / 0.16 * Math.PI * 2) * -190 * (1 - Math.abs(u - 0.5) * 5) : u > 0.7 && u < 0.82 ? -34 * Math.sin((u - 0.7) / 0.12 * Math.PI) : 0; d += `L${x} ${Y + y}`; }
  const beat = Math.exp(-((t % 0.72) * 7)); const p = ramp(t, 0.15, 2.0, Easing.linear);
  return (<>
    <Clip id="blood" zoom={[1.08, 1.2]} filter="saturate(1.25) contrast(1.1)" hit={1.1} /><AbsoluteFill style={{background: 'radial-gradient(circle, transparent 30%, rgba(150,0,25,.85) 110%)', opacity: 0.55 + beat * 0.45}} /><Shade />
    <svg viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}><path d={d} pathLength={1} fill="none" stroke="#fff" strokeWidth={10} strokeLinejoin="round" strokeDasharray={`${p} 1`} style={{filter: `drop-shadow(0 0 ${16 + beat * 24}px ${C.red})`}} /></svg>
    <div style={{...center, top: 1090}}><Big text="San’at" at={0.7} size={250} style={{display: 'inline-block'}} /><br /><Big text="qonida bor" at={1.45} size={170} color={C.amber} style={{display: 'inline-block'}} /></div>
  </>);
};

export const Year: React.FC<{id: string; from: number; to: number}> = ({id, from, to}) => (<><Clip id={id} zoom={[1.3, 1.05]} filter="contrast(1.05) saturate(.8)" /><Shade /><div style={{...center, top: 1000}}><Roll from={from} to={to} at={0.08} dur={0.6} size={430} color={C.amber} /></div></>);

/** Kino plyonka ramkasi */
const Film: React.FC<{y: number}> = ({y}) => { const t = useT(); return <div style={{position: 'absolute', left: -60, right: -60, top: y, height: 74, background: '#08070c'}}><div style={{position: 'absolute', inset: '18px 0', backgroundImage: 'repeating-linear-gradient(90deg, #e9e2d2 0 46px, transparent 46px 86px)', backgroundPositionX: -t * 520}} /></div>; };
export const Romeo: React.FC = () => (<><Bg id="r3" dark={0.55} /><div style={{position: 'absolute', inset: 0, transform: 'rotate(-3deg)'}}><Film y={530} /><Film y={1232} /></div><Wide id="r1" top={620} w={1066} h={600} at={0} rot={-3} from="r" border="#08070c" /><Leak at={0.1} /></>);

const Label: React.FC<{text: string; at: number; color?: string}> = ({text, at, color = C.amber}) => { const p = ramp(useT(), at, at + 0.4); return <div style={{position: 'absolute', left: 0, bottom: 0, background: color, color: C.ink, fontFamily: DISPLAY, fontSize: 96, lineHeight: 1.12, padding: '4px 34px 12px', clipPath: `inset(0 ${(1 - p) * 100}% 0 0)`}}>{text}</div>; };
export const Films07: React.FC = () => {
  const t = useT(); const u = ramp(t, 0.9, 1.35, Easing.bezier(0.7, 0, 0.2, 1));
  return (<>
    <Bg id="y2" dark={0.5} />
    <div style={{...center, top: 760 - 620 * u, transform: `scale(${1.15 - 0.4 * u})`}}><Roll from={2006} to={2007} at={0.05} dur={0.3} size={430} color={C.amber} /></div>
    <Wide id="y2" top={540} at={1.1} from="l" rot={-3} w={960}><Label text="YARIM BAXT" at={1.4} /></Wide>
    <Wide id="b2" top={1125} at={2.45} from="r" rot={3} w={960}><Label text="BO‘RILAR" at={2.75} color={C.white} /></Wide>
  </>);
};
export const Fame: React.FC = () => (<><Clip id="f2" zoom={[1.3, 1.08]} hit={0.02} /><Shade /><div style={{...center, top: 1130}}><Big text="Shuhrat" at={0.03} size={290} color={C.amber} style={{display: 'inline-block'}} /></div></>);

/** Pattern interrupt: "o'sha kulgili voqea" */
export const Funny: React.FC = () => {
  const f = useCurrentFrame(), t = useT(); const g = t < 0.5 ? 1 - t * 2 : 0; const a = usePop(0.55, 10, 220), b = usePop(1.15, 9, 240);
  return (<>
    <Clip id="k1" zoom={[1.05, 1.2]} hit={0.55} />
    {g > 0 && [0, 1, 2, 3, 4, 5].map((i) => <div key={i} style={{position: 'absolute', left: (random(`l${i}${f}`) - 0.5) * 160 * g, top: random(`t${i}${f}`) * 1900, width: 1080, height: 20 + random(`h${i}${f}`) * 90, background: [C.blue, C.red, '#fff'][i % 3], opacity: 0.5 * g, mixBlendMode: 'screen'}} />)}
    <Shade />
    <div style={{position: 'absolute', left: 70, top: 1060, transform: `scale(${a}) rotate(-5deg)`, background: '#fff', color: C.ink, fontFamily: DISPLAY, fontSize: 170, lineHeight: 1.1, padding: '6px 40px 16px'}}>KULGILI</div>
    <div style={{position: 'absolute', left: 250, top: 1255, transform: `scale(${b}) rotate(3deg)`, background: C.red, color: '#fff', fontFamily: DISPLAY, fontSize: 190, lineHeight: 1.1, padding: '6px 40px 16px'}}>VOQEA</div>
  </>);
};

export const Yunetta: React.FC = () => (<><Clip id="yu1" zoom={[1.02, 1.14]} /><Shade /><Tag name="Yunetta Akopyan" role="instabloger" at={0.95} style={{top: 1190}} size={118} color="#FF8FB1" /></>);

export const Phone: React.FC = () => {
  const t = useT(); const p = usePop(0, 14, 130); const buzz = t < 1.35 && t % 0.6 < 0.42 ? Math.sin(t * 150) * 9 : 0; const live = ramp(t, 1.4, 1.65);
  return (<>
    <Bg id="yu2" dark={0.6} />
    {[0, 0.4, 0.8].map((d) => { const q = ((t + d) % 1.2) / 1.2; return <div key={d} style={{position: 'absolute', left: 540 - q * 800, top: 900 - q * 800, width: q * 1600, height: q * 1600, borderRadius: '50%', border: `6px solid ${C.green}`, opacity: (1 - q) * 0.5 * (1 - live)}} />; })}
    <div style={{position: 'absolute', left: 225, top: 330, width: 630, height: 1180, borderRadius: 92, background: 'linear-gradient(165deg,#25203f,#0d0b18 70%)', border: '14px solid #050409', outline: '3px solid #57506f', boxShadow: '0 70px 130px rgba(0,0,0,.75)', transform: `perspective(1700px) translateY(${(1 - p) * 1500}px) translateX(${buzz}px) rotateY(${-10 + t * 5}deg) rotateZ(${buzz * 0.12}deg)`, textAlign: 'center', color: '#fff', fontFamily: BODY}}>
      <div style={{width: 180, height: 44, borderRadius: 30, background: '#050409', margin: '24px auto 0'}} />
      <div style={{fontSize: 46, fontWeight: 700, marginTop: 62, color: '#b9b3d0'}}>{live > 0.5 ? 'Suhbat ketmoqda' : 'Kiruvchi qo‘ng‘iroq'}</div>
      <svg viewBox="0 0 24 24" style={{width: 220, marginTop: 50, background: '#3a3360', borderRadius: '50%', padding: 44, boxSizing: 'border-box'}} fill="#fff"><path d="M12 12a5 5 0 1 0 0-10 5 5 0 0 0 0 10zm0 2c-5 0-10 2.5-10 7v1h20v-1c0-4.500-5-7-10-7z" /></svg>
      <div style={{height: 220, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 11, marginTop: 30, opacity: live}}>{Array.from({length: 21}, (_, i) => <div key={i} style={{width: 11, borderRadius: 9, background: C.green, height: 24 + Math.abs(Math.sin(t * 13 + i * 1.3) * Math.sin(t * 5 + i * 0.6)) * 170}} />)}</div>
      <div style={{display: 'flex', justifyContent: 'space-around', padding: '30px 60px'}}>
        {[C.red, C.green].map((c, i) => <div key={c} style={{width: 150, height: 150, borderRadius: '50%', background: c, opacity: i ? 1 - live : 1, transform: `translateX(${i ? 0 : live * 165}px) scale(${i ? 1 + Math.abs(Math.sin(t * 9)) * 0.1 : 1})`, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><svg viewBox="0 0 24 24" width={76} fill="#fff" style={{transform: i ? undefined : 'rotate(135deg)'}}><path d="M6.600 10.800a15 15 0 0 0 6.600 6.600l2.200-2.200a1 1 0 0 1 1-.25 11.400 11.400 0 0 0 3.600.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.500a1 1 0 0 1 1 1c0 1.250.2 2.450.57 3.570a1 1 0 0 1-.25 1z" /></svg></div>)}
      </div>
    </div>
  </>);
};

/** Diagonal split-screen: duet taklifi */
export const DuetSplit: React.FC = () => {
  const t = useT(); const p = ramp(t, 0, 0.45); const m = usePop(0.18, 9, 190), q = usePop(1.05, 8, 200);
  return (<AbsoluteFill style={{background: C.amber}}>
    <AbsoluteFill style={{transform: `translateY(${(p - 1) * 1100}px)`, clipPath: 'polygon(0 0,100% 0,100% 41%,0 53%)'}}><Clip id="dS" zoom={[1.05, 1.12]} pan={[0, 0]} origin="50% 0%" style={{top: -330}} /></AbsoluteFill>
    <AbsoluteFill style={{transform: `translateY(${(1 - p) * 1100}px)`, clipPath: 'polygon(0 54%,100% 42%,100% 100%,0 100%)'}}><Clip id="dY" zoom={[1.05, 1.12]} origin="50% 0%" style={{top: 740}} /><Shade /></AbsoluteFill>
    <div style={{...center, top: 775, transform: `rotate(-6.6deg) scale(${m})`}}><span style={{background: C.ink, color: C.amber, fontFamily: DISPLAY, fontSize: 210, lineHeight: 1.1, padding: '0 56px 16px', boxShadow: '0 30px 70px rgba(0,0,0,.6)'}}>DUET</span></div>
    <div style={{...center, top: 1470, opacity: t > 1.05 ? 1 : 0, transform: `scale(${q})`}}><span style={{background: '#fff', color: C.ink, borderRadius: 60, fontFamily: BODY, fontWeight: 800, fontSize: 104, padding: '14px 60px 24px', boxShadow: '0 30px 70px rgba(0,0,0,.55)'}}>Rozimisiz?</span></div>
  </AbsoluteFill>);
};

export const Think: React.FC = () => { const t = useT(); const p = usePop(0.4, 10, 180); return (<><Clip id="th1" zoom={[1.02, 1.22]} origin="48% 35%" /><Shade />
  <div style={{position: 'absolute', left: 560, top: 250, background: '#fff', borderRadius: 90, padding: '52px 60px', display: 'flex', gap: 26, transform: `scale(${p})`, transformOrigin: '10% 110%', boxShadow: '0 30px 60px rgba(0,0,0,.45)'}}>{[0, 1, 2].map((i) => <div key={i} style={{width: 50, height: 50, borderRadius: 50, background: C.ink, transform: `translateY(${-Math.max(0, Math.sin(t * 8 - i * 0.8)) * 30}px)`}} />)}</div></>); };

export const Friends: React.FC = () => {
  const t = useT(); const p = usePop(0.6, 13, 170); const s = 'Shohruhxon o‘zi kim?'; const n = Math.floor(interpolate(t, [0.75, 2.3], [0, s.length], cl)); const q = usePop(2.35, 7, 190);
  return (<><Clip id="fr" zoom={[1.04, 1.2]} origin="45% 45%" /><Shade />
    <div style={{position: 'absolute', left: 70, top: 1120, width: 860, minHeight: 250, boxSizing: 'border-box', background: C.blue, color: C.ink, borderRadius: '70px 70px 70px 14px', padding: '34px 56px 48px', fontFamily: BODY, fontWeight: 800, fontSize: 92, lineHeight: 1.15, transform: `scale(${p})`, transformOrigin: '0 100%', boxShadow: '0 34px 80px rgba(0,0,0,.55)'}}>{s.slice(0, n)}<span style={{opacity: t % 0.4 < 0.2 && t < 2.5 ? 1 : 0}}>|</span></div>
    <div style={{position: 'absolute', right: 110, top: 760, fontFamily: DISPLAY, fontSize: 320, lineHeight: 1, color: '#fff', opacity: t > 2.35 ? 1 : 0, transform: `scale(${q}) rotate(${14 + Math.sin(t * 9) * 6}deg)`, textShadow: '0 20px 50px rgba(0,0,0,.6)'}}>?</div></>);
};

export const Axror: React.FC = () => (<><Clip id="ax1" zoom={[1.02, 1.14]} /><Shade /><Tag name="Axror Yorqulov" role="bloger" at={0.6} style={{top: 1200}} size={124} color={C.green} /></>);
export const Zorsan: React.FC = () => { const t = useT(); const p = usePop(0.08, 8, 210); return (<><Clip id="ax2" zoom={[1.05, 1.24]} hit={0.08} origin="50% 40%" /><Shade />
  <div style={{position: 'absolute', left: 60, top: 1080, transform: `scale(${p}) rotate(${-4 + Math.sin(t * 3) * 1.2}deg)`, transformOrigin: '30% 0', background: C.green, color: C.ink, borderRadius: 50, fontFamily: DISPLAY, padding: '18px 56px 34px', boxShadow: '0 34px 80px rgba(0,0,0,.6)'}}><div style={{fontSize: 140, lineHeight: 1.15}}>BUNCHALAR</div><div style={{fontSize: 236, lineHeight: 1.1}}>ZO‘RSAN!</div><div style={{position: 'absolute', left: 230, top: -58, borderLeft: '46px solid transparent', borderRight: '46px solid transparent', borderBottom: `62px solid ${C.green}`}} /></div></>); };

export const Aha: React.FC = () => { const t = useT(); const p = ramp(t, 0, 0.5); return (<><Clip id="aha" zoom={[1.32, 1.08]} origin="50% 32%" /><AbsoluteFill style={{background: 'repeating-conic-gradient(from 0deg at 50% 34%, rgba(255,226,140,.5) 0 5deg, transparent 5deg 15deg)', transform: `scale(2.2) rotate(${t * 16}deg)`, transformOrigin: '50% 34%', opacity: 0.5 * p * (1 - ramp(t, 1.2, 1.9)), mixBlendMode: 'screen', maskImage: 'radial-gradient(circle at 50% 34%, transparent 12%, #000 30%)'}} /><Leak at={0.05} /></>); };

/** Televizor o'chadi: shou-biznesga qiziqmagan */
export const TvOff: React.FC = () => {
  const t = useT(); const o = 1.9; const k = ramp(t, o, o + 0.16, Easing.in(Easing.quad)), k2 = ramp(t, o + 0.16, o + 0.4); const z = interpolate(t, [0, 2.9], [1, 1.12]);
  return (<AbsoluteFill style={{background: 'radial-gradient(circle at 50% 45%, #46325f 0%, #1b1430 60%, #100c1e 100%)'}}>
    <div style={{position: 'absolute', left: 90, top: 560, width: 900, transform: `scale(${z}) perspective(1500px) rotateY(${Math.sin(t) * 6}deg)`}}>
      <svg viewBox="0 0 900 200" style={{position: 'absolute', top: -196, left: 0}}><path d="M450 196L290 14M450 196L620 34" stroke="#c9c2d8" strokeWidth={10} strokeLinecap="round" /></svg>
      <div style={{background: 'linear-gradient(160deg,#a86a3c,#5d3419)', borderRadius: 56, padding: 46, boxShadow: `0 60px 120px rgba(0,0,0,.6), 0 0 ${150 * (1 - k)}px rgba(120,170,255,.45)`}}>
        <div style={{position: 'relative', height: 560, borderRadius: 46, overflow: 'hidden', background: '#14131b', border: '12px solid #2a1a10'}}>
          <div style={{position: 'absolute', inset: 0, overflow: 'hidden', transform: `scaleY(${Math.max(0.008, 1 - k)}) scaleX(${1 - k2})`, filter: `brightness(${1 + k * 5})`}}><Clip id="tv" zoom={[1.02, 1.12]} /></div>
          <div style={{position: 'absolute', inset: 0, background: 'repeating-linear-gradient(0deg, rgba(0,0,0,.22) 0 3px, transparent 3px 7px), linear-gradient(135deg, rgba(255,255,255,.16), transparent 40%)'}} />
        </div>
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 30}}><div style={{fontFamily: DISPLAY, fontSize: 54, color: '#f3dcc0'}}>SHOU-BIZNES</div><div style={{display: 'flex', gap: 22}}>{[0, 1].map((i) => <div key={i} style={{width: 78, height: 78, borderRadius: '50%', background: '#e9d3b4', transform: `rotate(${i ? 40 : k * 120}deg)`, position: 'relative'}}><div style={{position: 'absolute', left: 34, top: 6, width: 9, height: 32, background: '#5d3419'}} /></div>)}</div></div>
      </div>
    </div>
  </AbsoluteFill>);
};

export const You: React.FC = () => { const p = usePop(0.05, 10, 170); return (<><Bg id="w1" dark={0.7} /><Wide id="w1" top={760} w={1040} at={0} /><div style={{...center, top: 330, transform: `scale(${p})`, fontFamily: DISPLAY, fontSize: 420, lineHeight: 1.05, color: C.amber, textShadow: '0 20px 60px rgba(0,0,0,.6)'}}>SIZ?</div></>); };

export const Poll: React.FC = () => {
  const t = useT(); const a = usePop(1.2, 10, 190), b = usePop(1.8, 10, 190); const tap = 1 + Math.sin(t * 7) * 0.02;
  return (<><Clip id="mic" zoom={[1.05, 1.25]} /><Shade />
    <div style={{...center, top: 870}}><Big text="Shohruhxon bilan" at={0.05} size={120} style={{display: 'inline-block'}} /><br /><Big text="duet" at={0.55} size={250} color={C.amber} style={{display: 'inline-block'}} /></div>
    <div style={{position: 'absolute', left: 70, right: 150, top: 1350, display: 'flex', gap: 36}}>{([['HA', C.green, a, 1.2], ['YO‘Q', C.red, b, 1.8]] as const).map(([x, c, s, at]) => <div key={x} style={{flex: 1, textAlign: 'center', background: c, color: x === 'HA' ? C.ink : '#fff', borderRadius: 50, fontFamily: DISPLAY, fontSize: 150, lineHeight: 1.1, padding: '10px 0 22px', opacity: t > at ? 1 : 0, transform: `scale(${s * tap})`, boxShadow: '0 26px 60px rgba(0,0,0,.55)'}}>{x}</div>)}</div></>);
};

export const Comment: React.FC = () => {
  const t = useT(); const p = usePop(0.02, 14, 190); const s = 'Izohda yozing'; const n = Math.floor(interpolate(t, [0.1, 0.6], [0, s.length], cl)); const h = usePop(0.62, 7, 230);
  return (<><Bg id="end" dark={0.75} /><Wide id="end" top={470} w={1040} at={0} />
    <div style={{position: 'absolute', left: 50, width: 900, top: 1190, background: '#fff', borderRadius: 90, padding: '34px 44px', display: 'flex', alignItems: 'center', gap: 34, transform: `translateY(${(1 - p) * 700}px)`, boxShadow: '0 40px 90px rgba(0,0,0,.6)'}}>
      <div style={{width: 110, height: 110, borderRadius: '50%', background: `linear-gradient(135deg,${C.amber},${C.red})`, flexShrink: 0}} /><div style={{fontFamily: BODY, fontWeight: 800, fontSize: 80, color: C.ink, flex: 1, whiteSpace: 'nowrap'}}>{s.slice(0, n)}<span style={{color: C.blue}}>|</span></div>
      <svg viewBox="0 0 24 24" width={100} fill={C.blue} style={{transform: `scale(${0.8 + 0.4 * h}) rotate(${-18 * h}deg)`, flexShrink: 0}}><path d="M2 21l21-9L2 3v7l15 2-15 2z" /></svg>
    </div></>);
};
