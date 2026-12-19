import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {colors, fonts} from '../theme';
import {Footage} from './Media';
import mapData from '../map.json';
import sb from '../storyboard.json';

type P = Record<string, any> & {bgClip?: string};

const useIn = (delay = 0, damping = 200) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  return spring({frame: frame - delay, fps, config: {damping}});
};
const useOut = (len = 10) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  return interpolate(frame, [durationInFrames - len, durationInFrames], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
};

const Backdrop: React.FC<{clip?: string; dim?: number; children?: React.ReactNode}> = ({clip, dim = 0.62, children}) => (
  <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 40%, #1c1f29 0%, ${colors.ink} 70%)`}}>
    {clip ? <Footage src={clip} fx="in" dim={dim} blur={6} /> : <Pattern />}
    {children}
  </AbsoluteFill>
);

// Subtle Uzbek girih-like geometric pattern (original SVG), slowly rotating.
const Pattern: React.FC = () => {
  const frame = useCurrentFrame();
  const rot = frame * 0.05;
  return (
    <AbsoluteFill style={{opacity: 0.09, alignItems: 'center', justifyContent: 'center'}}>
      <svg width="1600" height="1600" viewBox="-100 -100 200 200" style={{transform: `rotate(${rot}deg)`}}>
        {Array.from({length: 12}).map((_, i) => (
          <g key={i} transform={`rotate(${i * 30})`}>
            <polygon points="0,-95 18,-40 0,-20 -18,-40" fill="none" stroke={colors.gold} strokeWidth="0.6" />
            <circle cx="0" cy="-60" r="10" fill="none" stroke={colors.gold} strokeWidth="0.4" />
          </g>
        ))}
        <circle r="20" fill="none" stroke={colors.gold} strokeWidth="0.6" />
      </svg>
    </AbsoluteFill>
  );
};

export const FactCard: React.FC<P> = ({n, title, bgClip}) => {
  const s = useIn(0, 14);
  const t = useIn(8);
  const o = useOut(8);
  const frame = useCurrentFrame();
  const line = interpolate(frame, [6, 26], [0, 520], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  return (
    <Backdrop clip={bgClip} dim={0.7}>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: o}}>
        <div style={{fontFamily: fonts.title, fontWeight: 600, fontSize: 34, letterSpacing: 14, color: colors.gold, opacity: t}}>FAKT</div>
        <div style={{fontFamily: fonts.serif, fontWeight: 900, fontSize: 300, lineHeight: 1, color: '#fff', transform: `scale(${interpolate(s, [0, 1], [1.6, 1])})`, opacity: s, textShadow: '0 10px 60px rgba(0,0,0,0.6)'}}>
          {n}
        </div>
        <div style={{width: line, height: 3, background: colors.gold, margin: '18px 0 26px'}} />
        <div style={{fontFamily: fonts.title, fontWeight: 800, fontSize: 56, color: '#fff', textAlign: 'center', maxWidth: 1400, opacity: t, transform: `translateY(${(1 - t) * 30}px)`, textTransform: 'uppercase', letterSpacing: 2}}>
          {title}
        </div>
      </AbsoluteFill>
    </Backdrop>
  );
};

export const TenFacts: React.FC<P> = ({bgClip}) => {
  const frame = useCurrentFrame();
  const a = useIn(4, 12);
  const b = useIn(16);
  return (
    <Backdrop clip={bgClip} dim={0.55}>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
        <div style={{display: 'flex', gap: 22, marginBottom: 30}}>
          {Array.from({length: 10}).map((_, i) => {
            const s = spring({frame: frame - 10 - i * 4, fps: 30, config: {damping: 12}});
            return <div key={i} style={{width: 46, height: 46, borderRadius: 23, border: `2px solid ${colors.gold}`, color: colors.gold, fontFamily: fonts.title, fontWeight: 800, fontSize: 20, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${s})`}}>{i + 1}</div>;
          })}
        </div>
        <div style={{fontFamily: fonts.serif, fontWeight: 900, fontSize: 150, color: '#fff', transform: `scale(${interpolate(a, [0, 1], [0.8, 1])})`, opacity: a, textShadow: '0 10px 60px rgba(0,0,0,0.7)'}}>10 TA FAKT</div>
        <div style={{fontFamily: fonts.title, fontWeight: 600, fontSize: 40, letterSpacing: 10, color: colors.gold, opacity: b}}>SIRLI · KUTILMAGAN · HAQIQIY</div>
      </AbsoluteFill>
    </Backdrop>
  );
};

export const DateCard: React.FC<P> = ({big, small, note, bgClip}) => {
  const s = useIn(0, 12);
  const t = useIn(10);
  const o = useOut(8);
  return (
    <Backdrop clip={bgClip}>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: o}}>
        <div style={{width: 420, background: colors.paper, borderRadius: 18, overflow: 'hidden', boxShadow: '0 30px 90px rgba(0,0,0,0.6)', transform: `rotateX(${(1 - s) * 70}deg) scale(${0.8 + 0.2 * s})`, transformOrigin: 'top', opacity: s}}>
          <div style={{background: colors.red, color: '#fff', fontFamily: fonts.title, fontWeight: 800, fontSize: 40, textAlign: 'center', padding: '16px 0', letterSpacing: 4}}>{small}</div>
          <div style={{fontFamily: fonts.serif, fontWeight: 900, fontSize: 230, textAlign: 'center', color: colors.ink, lineHeight: 1.15}}>{big}</div>
        </div>
        {note ? <div style={{marginTop: 34, fontFamily: fonts.body, fontSize: 34, color: colors.paper, opacity: t}}>{note}</div> : null}
      </AbsoluteFill>
    </Backdrop>
  );
};

export const Question: React.FC<P> = ({text}) => {
  const frame = useCurrentFrame();
  const words = String(text).split(' ');
  return (
    <Backdrop>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', flexDirection: 'row', gap: 26}}>
        {words.map((w, i) => {
          const s = spring({frame: frame - i * 4, fps: 30, config: {damping: 11}});
          return <span key={i} style={{fontFamily: fonts.title, fontWeight: 900, fontSize: 104, color: i === words.length - 1 ? colors.gold : '#fff', transform: `translateY(${(1 - s) * 60}px)`, opacity: s}}>{w}</span>;
        })}
      </AbsoluteFill>
    </Backdrop>
  );
};

export const MapAsaka: React.FC<P> = () => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const m = mapData as any;
  const p = interpolate(frame, [0, durationInFrames], [0, 1], {easing: Easing.inOut(Easing.cubic)});
  const scale = interpolate(p, [0, 1], [1, 2.6]);
  const [ax, ay] = m.asaka as [number, number];
  const tx = interpolate(p, [0, 1], [0, 960 - ax]);
  const ty = interpolate(p, [0, 1], [0, 540 - ay]);
  const pin = spring({frame: frame - 40, fps: 30, config: {damping: 10}});
  const lab = useIn(55);
  return (
    <AbsoluteFill style={{background: '#0d1117', overflow: 'hidden'}}>
      <svg width={1920} height={1080} style={{position: 'absolute', transform: `translate(${tx * scale}px, ${ty * scale}px) scale(${scale})`, transformOrigin: `${ax}px ${ay}px`}}>
        {['KAZ', 'TKM', 'AFG', 'KGZ', 'TJK'].map((k) => <path key={k} d={m[k]} fill="#1a2030" stroke="#2c3550" strokeWidth={1.2 / scale} />)}
        <path d={m.UZB} fill="#2a3a2a" stroke={colors.gold} strokeWidth={2.2 / scale} />
        <circle cx={m.tashkent[0]} cy={m.tashkent[1]} r={5 / scale} fill="#fff" opacity={0.8} />
        <text x={m.tashkent[0] + 10 / scale} y={m.tashkent[1] - 8 / scale} fontSize={22 / scale} fill="#fff" fontFamily={fonts.body} opacity={0.75}>Toshkent</text>
        <circle cx={ax} cy={ay} r={(10 + 30 * ((frame % 30) / 30)) / scale} fill="none" stroke={colors.gold} strokeWidth={2 / scale} opacity={(1 - (frame % 30) / 30) * pin} />
        <circle cx={ax} cy={ay} r={(7 * pin) / scale} fill={colors.gold} />
      </svg>
      <div style={{position: 'absolute', left: 1000, top: 470, opacity: lab, transform: `translateX(${(1 - lab) * 30}px)`}}>
        <div style={{fontFamily: fonts.title, fontWeight: 900, fontSize: 72, color: '#fff'}}>ASAKA</div>
        <div style={{fontFamily: fonts.body, fontSize: 30, color: colors.paper}}>Andijon viloyati · 1947</div>
      </div>
      <div style={{position: 'absolute', right: 40, bottom: 34, fontFamily: fonts.body, fontSize: 16, color: 'rgba(255,255,255,0.5)'}}>Xarita: Natural Earth (public domain)</div>
    </AbsoluteFill>
  );
};

export const NameCard: React.FC<P> = ({a, b, year}) => {
  const frame = useCurrentFrame();
  const s1 = useIn(0);
  const strike = interpolate(frame, [26, 40], [0, 100], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const s2 = useIn(38, 13);
  return (
    <Backdrop>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
        <div style={{fontFamily: fonts.body, fontSize: 32, color: colors.gold, letterSpacing: 6, marginBottom: 20, opacity: s1}}>{year}</div>
        <div style={{position: 'relative', fontFamily: fonts.serif, fontWeight: 900, fontSize: 120, color: 'rgba(255,255,255,0.75)', opacity: s1}}>
          {a}
          <div style={{position: 'absolute', left: 0, top: '54%', height: 8, width: `${strike}%`, background: colors.red}} />
        </div>
        <div style={{fontSize: 60, color: colors.gold, margin: '6px 0', opacity: s2}}>↓</div>
        <div style={{fontFamily: fonts.serif, fontWeight: 900, fontSize: 140, color: '#fff', transform: `scale(${0.85 + 0.15 * s2})`, opacity: s2}}>{b}</div>
      </AbsoluteFill>
    </Backdrop>
  );
};

export const OffAir: React.FC<P> = ({year, bgClip}) => {
  const frame = useCurrentFrame();
  const glitch = frame < 12 ? (frame % 3) * 6 : 0;
  const s = useIn(10, 12);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{filter: 'grayscale(1) contrast(1.3)', transform: `translateX(${glitch}px)`}}>
        {bgClip ? <Footage src={bgClip} fx="none" dim={0.5} /> : null}
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'repeating-linear-gradient(0deg, rgba(255,255,255,0.05) 0 2px, transparent 2px 5px)'}} />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
        <div style={{border: `6px solid ${colors.red}`, padding: '20px 50px', transform: `rotate(-4deg) scale(${interpolate(s, [0, 1], [2, 1])})`, opacity: s}}>
          <div style={{fontFamily: fonts.title, fontWeight: 900, fontSize: 96, color: colors.red, letterSpacing: 6}}>EFIRDAN CHETLATILDI</div>
          <div style={{fontFamily: fonts.title, fontWeight: 800, fontSize: 64, color: '#fff', textAlign: 'center'}}>{year}</div>
        </div>
        <div style={{marginTop: 40, fontFamily: fonts.body, fontSize: 32, color: colors.paper, opacity: s}}>Davlat televideniyesi va radiosi</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Counter: React.FC<P> = ({to, unit, sub, bgClip}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const v = Math.round(interpolate(frame, [6, Math.min(durationInFrames - 10, 60)], [0, to], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)}));
  const s = useIn(0);
  const t = useIn(30);
  return (
    <Backdrop clip={bgClip} dim={0.68}>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: s}}>
        <div style={{display: 'flex', alignItems: 'baseline', gap: 20}}>
          <div style={{fontFamily: fonts.serif, fontWeight: 900, fontSize: 260, color: '#fff', fontVariantNumeric: 'tabular-nums'}}>{v}</div>
          <div style={{fontFamily: fonts.title, fontWeight: 800, fontSize: 72, color: colors.gold}}>{unit}</div>
        </div>
        <div style={{fontFamily: fonts.body, fontSize: 38, color: colors.paper, opacity: t}}>{sub}</div>
      </AbsoluteFill>
    </Backdrop>
  );
};

export const Album: React.FC = () => {
  const frame = useCurrentFrame();
  const disc = useIn(0, 16);
  const t1 = useIn(14);
  const t2 = useIn(26);
  const t3 = useIn(40);
  return (
    <Backdrop>
      <AbsoluteFill style={{flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 90}}>
        <div style={{position: 'relative', width: 520, height: 520, transform: `translateX(${(1 - disc) * -200}px)`, opacity: disc}}>
          <div style={{position: 'absolute', inset: 0, borderRadius: '50%', background: 'repeating-radial-gradient(circle, #111 0 3px, #1d1d1d 3px 6px)', transform: `rotate(${frame * 3}deg)`, boxShadow: '0 30px 80px rgba(0,0,0,0.7)'}}>
            <div style={{position: 'absolute', left: 170, top: 170, width: 180, height: 180, borderRadius: '50%', background: colors.gold, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: fonts.title, fontWeight: 900, fontSize: 22, color: colors.ink, textAlign: 'center'}}>O'ZBEGIM</div>
          </div>
        </div>
        <div style={{maxWidth: 820}}>
          <div style={{fontFamily: fonts.title, fontWeight: 800, fontSize: 90, color: colors.gold, opacity: t1}}>2005</div>
          <div style={{fontFamily: fonts.body, fontWeight: 600, fontSize: 40, color: '#fff', opacity: t1, marginBottom: 18}}>Buyuk Britaniya · musiqa leybli</div>
          <div style={{fontFamily: fonts.serif, fontWeight: 700, fontSize: 52, color: '#fff', lineHeight: 1.2, opacity: t2}}>"O'rta Osiyo musiqasi bo'yicha umumiy qo'llanma"</div>
          <div style={{fontFamily: fonts.body, fontSize: 34, color: colors.paper, marginTop: 20, opacity: t3}}>xalqaro albomi · ijro: Sherali Jo'rayev</div>
        </div>
      </AbsoluteFill>
      <div style={{position: 'absolute', right: 40, bottom: 34, fontFamily: fonts.body, fontSize: 16, color: 'rgba(255,255,255,0.5)'}}>Illyustrativ grafika · albom muqovasi ko'rsatilmagan</div>
    </Backdrop>
  );
};

export const EventCard: React.FC = () => {
  const frame = useCurrentFrame();
  const rows: [string, string][] = [
    ['23.04.2004', 'Toshkent'],
    ['Buyuk Britaniya elchisi qarorgohi', ''],
    ['Qirolicha Yelizaveta II', '78 yillik yubiley'],
    ['1000+', 'nufuzli mehmon'],
  ];
  return (
    <Backdrop>
      <AbsoluteFill style={{justifyContent: 'center', paddingLeft: 220}}>
        <div style={{fontFamily: fonts.title, fontWeight: 600, fontSize: 30, letterSpacing: 10, color: colors.gold, marginBottom: 30, opacity: spring({frame, fps: 30, config: {damping: 200}})}}>TANTANA</div>
        {rows.map(([a, b], i) => {
          const s = spring({frame: frame - 10 - i * 22, fps: 30, config: {damping: 200}});
          return (
            <div key={i} style={{display: 'flex', alignItems: 'baseline', gap: 26, marginBottom: 26, opacity: s, transform: `translateX(${(1 - s) * 60}px)`}}>
              <div style={{width: 10, height: 10, background: colors.gold, borderRadius: 5, transform: 'translateY(-10px)'}} />
              <div style={{fontFamily: fonts.title, fontWeight: 800, fontSize: 64, color: '#fff'}}>{a}</div>
              <div style={{fontFamily: fonts.body, fontSize: 40, color: colors.paper}}>{b}</div>
            </div>
          );
        })}
      </AbsoluteFill>
    </Backdrop>
  );
};

export const Ensemble: React.FC = () => {
  const a = useIn(0);
  const b = useIn(14);
  return (
    <Backdrop>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', gap: 20}}>
        <div style={{display: 'flex', gap: 40, alignItems: 'center', opacity: a}}>
          {["SHERALI JO'RAYEV", 'SEVARA NAZARXON', 'SHOTLANDIYALIK ANSAMBL'].map((n, i) => (
            <React.Fragment key={n}>
              {i ? <div style={{fontSize: 56, color: colors.gold}}>+</div> : null}
              <div style={{fontFamily: fonts.title, fontWeight: 800, fontSize: 46, color: '#fff', padding: '18px 28px', border: '2px solid rgba(232,176,75,0.6)', borderRadius: 10}}>{n}</div>
            </React.Fragment>
          ))}
        </div>
        <div style={{fontFamily: fonts.body, fontSize: 38, color: colors.paper, opacity: b, marginTop: 30}}>bir sahnada · o'zbek milliy musiqasi sehri</div>
      </AbsoluteFill>
    </Backdrop>
  );
};

export const Poet: React.FC<P> = ({name}) => {
  const s = useIn(0, 14);
  return (
    <Backdrop>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
        <div style={{fontFamily: fonts.serif, fontWeight: 900, fontSize: 92, color: '#fff', textAlign: 'center', transform: `scale(${0.9 + 0.1 * s})`, opacity: s}}>{name}</div>
      </AbsoluteFill>
    </Backdrop>
  );
};

export const SongList: React.FC<P> = ({bgClip}) => {
  const frame = useCurrentFrame();
  const songs = ['"Bobodehqon"', '"Zamon"', '"Sohibqiron"', '"Ona Turkiston"', '"Do\'st bo\'lsang yonimda tur"'];
  // timings follow the words in the voice (approx. seconds into this shot)
  const at = [1.3, 2.9, 3.7, 4.7, 5.6];
  return (
    <Backdrop clip={bgClip} dim={0.66}>
      <AbsoluteFill style={{justifyContent: 'center', paddingLeft: 200}}>
        <div style={{fontFamily: fonts.title, fontWeight: 600, fontSize: 30, letterSpacing: 8, color: colors.gold, marginBottom: 24}}>MATNI HOFIZNING O'ZIGA TEGISHLI</div>
        {songs.map((t, i) => {
          const s = spring({frame: frame - at[i] * 30, fps: 30, config: {damping: 200}});
          return <div key={t} style={{fontFamily: fonts.serif, fontWeight: 700, fontSize: 70, color: '#fff', opacity: s, transform: `translateX(${(1 - s) * 80}px)`, lineHeight: 1.25}}>{t}</div>;
        })}
      </AbsoluteFill>
    </Backdrop>
  );
};

export const Book: React.FC<P> = ({year, title}) => {
  const frame = useCurrentFrame();
  const open = interpolate(frame, [4, 30], [0, -150], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const t = useIn(20);
  return (
    <Backdrop>
      <AbsoluteFill style={{flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 100}}>
        <div style={{perspective: 1400}}>
          <div style={{position: 'relative', width: 360, height: 500, background: '#5a2a1f', borderRadius: 6, boxShadow: '0 30px 80px rgba(0,0,0,0.7)'}}>
            <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(135deg,#8a3b2b,#4a1d15)', borderRadius: 6, transformOrigin: 'left', transform: `rotateY(${open}deg)`, display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 30, backfaceVisibility: 'hidden'}}>
              <div style={{fontFamily: fonts.serif, fontWeight: 900, fontSize: 40, color: colors.gold, textAlign: 'center'}}>{title}</div>
            </div>
          </div>
        </div>
        <div style={{opacity: t}}>
          <div style={{fontFamily: fonts.title, fontWeight: 900, fontSize: 120, color: colors.gold}}>{year}</div>
          <div style={{fontFamily: fonts.serif, fontWeight: 700, fontSize: 60, color: '#fff'}}>"{title}"</div>
          <div style={{fontFamily: fonts.body, fontSize: 34, color: colors.paper, marginTop: 10}}>Sherali Jo'rayevning kitobi</div>
        </div>
      </AbsoluteFill>
      <div style={{position: 'absolute', right: 40, bottom: 34, fontFamily: fonts.body, fontSize: 16, color: 'rgba(255,255,255,0.5)'}}>Illyustrativ grafika</div>
    </Backdrop>
  );
};

export const Deputy: React.FC = () => {
  const frame = useCurrentFrame();
  const bar = interpolate(frame, [10, 70], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
  const t = useIn(0);
  const years = [1990, 1991, 1992, 1993, 1994, 1995];
  return (
    <Backdrop>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
        <div style={{fontFamily: fonts.title, fontWeight: 800, fontSize: 64, color: '#fff', opacity: t}}>O'ZBEKISTON RESPUBLIKASI OLIY KENGASHI</div>
        <div style={{fontFamily: fonts.body, fontSize: 38, color: colors.gold, marginTop: 8, opacity: t}}>xalq deputati</div>
        <div style={{position: 'relative', width: 1300, height: 120, marginTop: 70}}>
          <div style={{position: 'absolute', top: 40, left: 0, width: 1300, height: 4, background: 'rgba(255,255,255,0.15)'}} />
          <div style={{position: 'absolute', top: 40, left: 0, width: 1300 * bar, height: 4, background: colors.gold}} />
          {years.map((y, i) => {
            const on = bar >= i / 5 - 0.001;
            return (
              <div key={y} style={{position: 'absolute', left: (1300 / 5) * i - 50, top: 0, width: 100, textAlign: 'center'}}>
                <div style={{width: 22, height: 22, borderRadius: 11, margin: '30px auto 14px', background: on ? colors.gold : '#333'}} />
                <div style={{fontFamily: fonts.title, fontWeight: 800, fontSize: 32, color: on ? '#fff' : '#666'}}>{y}</div>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    </Backdrop>
  );
};

export const Timeline: React.FC<P> = ({items}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const step = (durationInFrames - 30) / (items as any[]).length;
  return (
    <Backdrop>
      <AbsoluteFill style={{justifyContent: 'center', paddingLeft: 260}}>
        <div style={{position: 'absolute', left: 230, top: 200, bottom: 200, width: 3, background: 'rgba(232,176,75,0.4)'}} />
        {(items as [string, string][]).map(([y, txt], i) => {
          const s = spring({frame: frame - i * step, fps: 30, config: {damping: 200}});
          return (
            <div key={i} style={{display: 'flex', alignItems: 'center', gap: 40, margin: '22px 0', opacity: s, transform: `translateY(${(1 - s) * 30}px)`}}>
              <div style={{width: 20, height: 20, borderRadius: 10, background: colors.gold, marginLeft: -39}} />
              <div style={{fontFamily: fonts.title, fontWeight: 900, fontSize: 64, color: colors.gold, minWidth: y ? 330 : 0}}>{y}</div>
              <div style={{fontFamily: fonts.body, fontWeight: 600, fontSize: 50, color: '#fff'}}>{txt}</div>
            </div>
          );
        })}
      </AbsoluteFill>
    </Backdrop>
  );
};

export const Memorial: React.FC<P> = ({bgClip}) => {
  const frame = useCurrentFrame();
  const a = interpolate(frame, [0, 30], [0, 1], {extrapolateRight: 'clamp'});
  const b = interpolate(frame, [40, 70], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <AbsoluteFill style={{filter: 'grayscale(1)', opacity: 0.55}}>{bgClip ? <Footage src={bgClip} fx="in" /> : null}</AbsoluteFill>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
        <div style={{fontFamily: fonts.serif, fontWeight: 900, fontSize: 110, color: '#fff', opacity: a, letterSpacing: 4}}>1947 — 2023</div>
        <div style={{width: 300 * b, height: 2, background: colors.gold, margin: '24px 0'}} />
        <div style={{fontFamily: fonts.body, fontSize: 40, color: colors.paper, opacity: b}}>4-sentabr, 2023-yil</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const SongTitle: React.FC<P> = ({text, bgClip}) => {
  const s = useIn(0, 13);
  return (
    <Backdrop clip={bgClip} dim={0.5}>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
        <div style={{fontFamily: fonts.serif, fontWeight: 900, fontSize: 140, color: '#fff', letterSpacing: 4, transform: `scale(${1.15 - 0.15 * s})`, opacity: s, textShadow: '0 10px 50px rgba(0,0,0,0.8)'}}>"{text}"</div>
      </AbsoluteFill>
    </Backdrop>
  );
};

export const Outro: React.FC<P> = ({bgClip}) => {
  const frame = useCurrentFrame();
  const q = useIn(0);
  const sub = spring({frame: frame - 9.5 * 30, fps: 30, config: {damping: 10}});
  const like = spring({frame: frame - 18.5 * 30, fps: 30, config: {damping: 10}});
  return (
    <Backdrop clip={bgClip} dim={0.6}>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', gap: 40}}>
        <div style={{fontFamily: fonts.title, fontWeight: 800, fontSize: 64, color: '#fff', textAlign: 'center', maxWidth: 1400, opacity: q}}>Sizga qaysi qo'shig'i eng qadrli?</div>
        <div style={{fontFamily: fonts.body, fontSize: 36, color: colors.paper, opacity: q}}>Fikringizni izohlarda yozib qoldiring</div>
        <div style={{display: 'flex', gap: 40, marginTop: 40}}>
          <div style={{transform: `scale(${sub})`, background: '#E62117', color: '#fff', fontFamily: fonts.title, fontWeight: 800, fontSize: 44, padding: '20px 50px', borderRadius: 12}}>OBUNA BO'LING</div>
          <div style={{transform: `scale(${like})`, background: '#fff', color: colors.ink, fontFamily: fonts.title, fontWeight: 800, fontSize: 44, padding: '20px 50px', borderRadius: 12}}>👍 LAYK</div>
        </div>
      </AbsoluteFill>
    </Backdrop>
  );
};

export const Credits: React.FC = () => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const sources = Object.entries((sb as any).sources as Record<string, [string, string]>);
  const y = interpolate(frame, [20, durationInFrames - 20], [0, -40], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{background: colors.ink}}>
      <Pattern />
      <AbsoluteFill style={{alignItems: 'center', paddingTop: 70, transform: `translateY(${y}px)`}}>
        <div style={{fontFamily: fonts.title, fontWeight: 900, fontSize: 64, color: colors.gold, letterSpacing: 6}}>VIDEO MANBALARI</div>
        <div style={{fontFamily: fonts.body, fontSize: 26, color: colors.paper, marginBottom: 40, opacity: 0.8}}>FOOTAGE SOURCES · barcha havolalar video tavsifida</div>
        {sources.map(([id, [ch, title]]) => (
          <div key={id} style={{fontFamily: fonts.body, fontSize: 28, color: '#fff', margin: '8px 0', textAlign: 'center', maxWidth: 1500}}>
            <b style={{color: colors.gold}}>{ch}</b> / YouTube — {title}
          </div>
        ))}
        <div style={{fontFamily: fonts.body, fontSize: 28, color: '#fff', marginTop: 30, textAlign: 'center'}}>
          <b style={{color: colors.gold}}>Wikimedia Commons</b> — Hofiz va Rumiy miniaturalari (PD), Usmon Azim (CC BY-SA 4.0),<br />
          Yelizaveta II (PD), Ka'ba (CC BY 2.0), Masjid al-Haram (CC BY-SA 4.0)
        </div>
        <div style={{fontFamily: fonts.body, fontSize: 28, color: '#fff', marginTop: 16}}>
          <b style={{color: colors.gold}}>Natural Earth</b> — xarita (public domain) · Musiqa va tovush effektlari: original sintez
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const GRAPHICS: Record<string, React.FC<any>> = {
  FactCard, TenFacts, DateCard, Question, MapAsaka, NameCard, OffAir, Counter, Album, EventCard, Ensemble, Poet, SongList, Book, Deputy, Timeline, Memorial, SongTitle, Outro, Credits,
};
