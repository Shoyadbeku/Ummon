import React from 'react';
import {AbsoluteFill, Img, useCurrentFrame} from 'remotion';
import {C} from '../theme';
import {HEAD, BODY} from '../fonts';
import {prog, ease, easeInOut} from '../anim';
import {Kicker, SerifQuote, Reveal} from './Type';
import {IconLayer, iconSrc} from './IconShot';

// Big kinetic statement over a dimmed icon.
export const Statement: React.FC<{text: string; img?: string; dur: number; kicker?: string; serif?: boolean; size?: number; wordAt?: number[]; center?: boolean}> = ({
  text,
  img,
  dur,
  kicker,
  serif = true,
  size = 76,
  wordAt,
  center = false,
}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      {img && (
        <div style={{position: 'absolute', inset: 0, opacity: 0.4}}>
          <IconLayer name={img} dur={dur} h={860} move="pullOut" rings={false} />
        </div>
      )}
      <AbsoluteFill style={{background: 'linear-gradient(90deg, rgba(12,15,22,0.85) 0%, rgba(12,15,22,0.35) 100%)'}} />
      <div style={{position: 'absolute', left: center ? 160 : 170, right: center ? 160 : 260, top: 0, bottom: 0, display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: center ? 'center' : 'flex-start', textAlign: center ? 'center' : 'left', gap: 34}}>
        {kicker && <Kicker text={kicker} delay={2} />}
        {serif ? (
          <SerifQuote text={text} delay={6} size={size} wordAt={wordAt} />
        ) : (
          <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: size, color: C.white, textTransform: 'uppercase', lineHeight: 1.05}}>
            {text.split(' ').map((w, i) => {
              const st = wordAt && wordAt[i] !== undefined ? wordAt[i] : 6 + i * 3;
              const p = prog(f, st, 12, ease);
              return (
                <span key={i} style={{display: 'inline-block', marginRight: '0.25em', opacity: p, transform: `translateY(${(1 - p) * 30}px) scale(${1.15 - 0.15 * p})`, filter: `blur(${(1 - p) * 6}px)`}}>
                  {w}
                </span>
              );
            })}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

// Two assets side by side with labels and a divider (comparison / sequence).
export const Split: React.FC<{a: {img: string; label: string}; b: {img: string; label: string; at: number}; dur: number; kicker?: string}> = ({a, b, dur, kicker}) => {
  const f = useCurrentFrame();
  const pb = prog(f, b.at, 24, easeInOut);
  const div = pb;
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', left: 480 * (1 - pb), top: 0, width: 960, height: 1080}}>
        <IconLayer name={a.img} dur={dur} x={480} y={500} h={560} move="panR" rings={false} />
        <div style={{position: 'absolute', left: 0, right: 0, top: 830, textAlign: 'center', fontFamily: HEAD, fontWeight: 600, fontSize: 44, color: C.white, letterSpacing: '0.06em', textTransform: 'uppercase', opacity: prog(f, 10, 18)}}>
          {a.label}
        </div>
      </div>
      <div style={{position: 'absolute', left: 960, top: 0, width: 960, height: 1080, clipPath: `inset(0 0 0 ${(1 - pb) * 100}%)`}}>
        <IconLayer name={b.img} dur={dur} x={480} y={500} h={560} move="panL" rings={false} delay={b.at} />
        <div style={{position: 'absolute', left: 0, right: 0, top: 830, textAlign: 'center', fontFamily: HEAD, fontWeight: 600, fontSize: 44, color: C.white, letterSpacing: '0.06em', textTransform: 'uppercase', opacity: prog(f, b.at + 10, 18)}}>
          {b.label}
        </div>
      </div>
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        <line x1={960} y1={540 - 380 * div} x2={960} y2={540 + 380 * div} stroke={C.yellow} strokeWidth={2} opacity={0.7} />
      </svg>
      {kicker && (
        <div style={{position: 'absolute', left: 0, right: 0, top: 80, display: 'flex', justifyContent: 'center'}}>
          <Kicker text={kicker} delay={2} />
        </div>
      )}
    </AbsoluteFill>
  );
};

// Opening title card — "SHAHIDLAR XOTIRASI" with year range.
export const TitleCard: React.FC<{dur: number; img: string}> = ({dur, img}) => {
  const f = useCurrentFrame();
  const t1 = 'SHAHIDLAR';
  const t2 = 'XOTIRASI';
  const lineP = prog(f, 4, 26, easeInOut);
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
      <div style={{position: 'absolute', inset: 0, opacity: 0.5}}>
        <IconLayer name={img} dur={dur} h={900} move="pushIn" rings={false} glow={C.red} />
      </div>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(10,13,19,0.35) 0%, rgba(10,13,19,0.88) 75%)'}} />
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', zIndex: 2}}>
        <div style={{fontFamily: HEAD, fontSize: 30, letterSpacing: '0.6em', color: C.yellow, opacity: prog(f, 2, 18), marginBottom: 18, paddingLeft: '0.6em'}}>
          HUJJATLI HIKOYA
        </div>
        {[t1, t2].map((t, k) => (
          <div key={k} style={{display: 'flex', fontFamily: HEAD, fontWeight: 700, fontSize: 210, lineHeight: 0.98, color: k ? C.white : C.white, letterSpacing: '0.04em'}}>
            {t.split('').map((ch, i) => {
              const p = prog(f, 4 + k * 6 + i * 1.6, 16, ease);
              return (
                <span key={i} style={{display: 'inline-block', opacity: p, transform: `translateY(${(1 - p) * 60}px)`, filter: `blur(${(1 - p) * 12}px)`}}>
                  {ch}
                </span>
              );
            })}
          </div>
        ))}
        <svg width={900} height={40} style={{marginTop: 18}}>
          <line x1={450 - 420 * lineP} y1={20} x2={450 + 420 * lineP} y2={20} stroke={C.yellow} strokeWidth={3} />
        </svg>
        <Reveal delay={22}>
          <div style={{fontFamily: HEAD, fontWeight: 500, fontSize: 56, letterSpacing: '0.3em', color: C.white, paddingLeft: '0.3em'}}>
            1937 <span style={{color: C.yellow}}>—</span> 1938
          </div>
        </Reveal>
      </div>
    </AbsoluteFill>
  );
};

// Chapter tag overlay (top-right) shown at chapter starts.
export const ChapterTag: React.FC<{num: string; text: string; dur?: number}> = ({num, text, dur = 120}) => {
  const f = useCurrentFrame();
  const p = prog(f, 6, 20, ease) * (1 - prog(f, dur - 20, 20));
  return (
    <div style={{position: 'absolute', right: 110, top: 96, display: 'flex', alignItems: 'center', gap: 16, opacity: p, transform: `translateX(${(1 - p) * 30}px)`}}>
      <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 30, color: C.bgDeep, background: C.yellow, padding: '2px 12px'}}>{num}</div>
      <div style={{fontFamily: HEAD, fontWeight: 500, fontSize: 28, letterSpacing: '0.22em', color: C.white, textTransform: 'uppercase'}}>{text}</div>
    </div>
  );
};

// Lower third for a person / place.
export const LowerThird: React.FC<{name: string; role?: string; at?: number}> = ({name, role, at = 10}) => {
  const f = useCurrentFrame();
  const p = prog(f, at, 20, ease);
  return (
    <div style={{position: 'absolute', left: 150, bottom: 210, opacity: p}}>
      <div style={{width: 520 * p, height: 3, background: C.yellow, marginBottom: 12}} />
      <Reveal delay={at + 4}>
        <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 58, color: C.white, textTransform: 'uppercase'}}>{name}</div>
      </Reveal>
      {role && (
        <Reveal delay={at + 10}>
          <div style={{fontFamily: BODY, fontSize: 26, color: C.grey}}>{role}</div>
        </Reveal>
      )}
    </div>
  );
};

export const Flash: React.FC = () => {
  const f = useCurrentFrame();
  const o = Math.max(0, 1 - f / 8) * 0.55;
  return <AbsoluteFill style={{background: '#fff6dc', opacity: o, pointerEvents: 'none'}} />;
};

// Iris spotlight on an icon, used for symbolic, emotional beats.
export const Spotlight: React.FC<{img: string; dur: number; caption?: string}> = ({img, dur, caption}) => {
  const f = useCurrentFrame();
  const r = 300 + prog(f, 0, 40, easeInOut) * 520;
  return (
    <AbsoluteFill>
      <IconLayer name={img} dur={dur} h={760} move="pushIn" rings={false} />
      <AbsoluteFill style={{background: `radial-gradient(circle ${r}px at 50% 50%, rgba(0,0,0,0) 55%, rgba(8,10,15,0.92) 100%)`}} />
      {caption && (
        <div style={{position: 'absolute', left: 0, right: 0, top: 880, textAlign: 'center', fontFamily: HEAD, fontSize: 34, letterSpacing: '0.3em', color: C.yellow, opacity: prog(f, 14, 20), textTransform: 'uppercase'}}>
          {caption}
        </div>
      )}
      <Img src={iconSrc(img)} style={{display: 'none'}} />
    </AbsoluteFill>
  );
};

// Subscribe call-to-action (animated button + bell).
export const CTA: React.FC<{dur: number; img?: string; bellAt?: number}> = ({dur, img, bellAt = 150}) => {
  const f = useCurrentFrame();
  const p = prog(f, 6, 22, ease);
  const press = prog(f, 60, 6) * (1 - prog(f, 68, 8));
  const subscribed = f > 66;
  const bp = prog(f, bellAt, 16, ease);
  const ring = f > bellAt ? Math.sin((f - bellAt) * 0.9) * 18 * Math.max(0, 1 - (f - bellAt) / 40) : 0;
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
      {img && (
        <div style={{position: 'absolute', inset: 0, opacity: 0.28}}>
          <IconLayer name={img} dur={dur} h={900} move="pushIn" rings={false} />
        </div>
      )}
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 40, zIndex: 2}}>
        <div style={{fontFamily: HEAD, fontSize: 34, letterSpacing: '0.35em', color: C.yellow, opacity: prog(f, 2, 18)}}>YASHIRIB KELINGAN HAQIQATLAR</div>
        <div style={{display: 'flex', alignItems: 'center', gap: 36}}>
          <div
            style={{
              fontFamily: HEAD,
              fontWeight: 700,
              fontSize: 72,
              letterSpacing: '0.06em',
              padding: '22px 64px',
              borderRadius: 14,
              background: subscribed ? '#2a3140' : C.red,
              color: subscribed ? C.grey : C.white,
              transform: `scale(${(0.8 + 0.2 * p) * (1 - 0.06 * press)})`,
              opacity: p,
              boxShadow: '0 20px 50px rgba(0,0,0,0.45)',
            }}
          >
            {subscribed ? 'OBUNA BO‘LINDI' : 'OBUNA BO‘LING'}
          </div>
          <svg width={120} height={120} viewBox="0 0 24 24" style={{opacity: bp, transform: `scale(${0.6 + 0.4 * bp}) rotate(${ring}deg)`, transformOrigin: '50% 10%'}}>
            <path d="M12 22a2.5 2.5 0 0 0 2.45-2h-4.9A2.5 2.5 0 0 0 12 22zm7-6V11a7 7 0 0 0-5.5-6.84V3.5a1.5 1.5 0 0 0-3 0v.66A7 7 0 0 0 5 11v5l-2 2v1h18v-1z" fill={C.yellow} />
          </svg>
        </div>
      </div>
    </AbsoluteFill>
  );
};
