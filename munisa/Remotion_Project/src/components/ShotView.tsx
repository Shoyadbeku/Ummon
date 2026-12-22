import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Shot} from '../types';

export const TRANS = 10; // frames
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const Media: React.FC<{s: Shot; style: React.CSSProperties; muted?: boolean}> = ({s, style}) => {
  const f = useCurrentFrame();
  if (s.type === 'video' && s.frames) return <Img src={staticFile(`seq/${s.id}/${Math.max(0, Math.min(s.frames - 1, f))}.jpg`)} style={style} />;
  return s.type === 'video'
    ? <OffthreadVideo src={staticFile(s.file!)} muted style={style} />
    : <Img src={staticFile(s.file!)} style={style} />;
};

/** One shot: slow camera move + entrance transition. Never stretches: cover crops, contain keeps the aspect. */
export const ShotView: React.FC<{s: Shot; len: number; seed: number}> = ({s, len, seed}) => {
  const f = useCurrentFrame();
  const {width} = useVideoConfig();
  const p = f / Math.max(1, len);
  const [z0, z1] = s.zoom ?? (s.type === 'photo' ? [1.04, 1.16] : [1.0, 1.05]);
  const [px, py] = s.pan ?? (s.type === 'photo' ? [seed % 2 ? 26 : -26, -10] : [0, 0]);
  const e = Easing.inOut(Easing.sin)(Math.min(1, p));
  const k = interpolate(f, [0, TRANS], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
  const t = s.trans ?? 'cut';
  let op = 1, tx = 0, sc = 1, bl = s.blur ?? 0;
  if (t === 'fade') op = k;
  if (t === 'whip') { tx = (1 - k) * width * 0.32 * (seed % 2 ? 1 : -1); bl += (1 - k) * 26; op = Math.min(1, k * 2.2); }
  if (t === 'zoom') { sc = 1 + (1 - k) * 0.28; bl += (1 - k) * 12; op = Math.min(1, k * 2); }
  const zoom = (z0 + (z1 - z0) * e) * sc;
  const focus = s.focus ?? [50, 40];
  const fill: React.CSSProperties = {position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', objectPosition: `${focus[0]}% ${focus[1]}%`};
  if (s.type === 'bg') return (
    <AbsoluteFill style={{opacity: op, background: `radial-gradient(ellipse 90% 90% at ${38 + 24 * p}% 34%, #3a1a37 0%, #1a0d20 48%, #08060b 100%)`}} />
  );
  const tf = `translate(${tx + px * e + (s.shift ?? 0)}px, ${py * e}px) scale(${zoom})`;
  return (
    <AbsoluteFill style={{opacity: op, overflow: 'hidden', backgroundColor: '#08060b'}}>
      {s.fit === 'contain' ? (
        <>
          <Img src={staticFile(s.back!)} style={{...fill, transform: `scale(${1.12 - 0.05 * e})`}} />
          {/* foreground moves against the background: 2.5D separation without altering the picture */}
          <AbsoluteFill style={{transform: tf, filter: bl ? `blur(${bl}px)` : undefined, alignItems: 'center', justifyContent: 'center'}}>
            <Media s={s} style={{maxWidth: '94%', height: '92%', objectFit: 'contain', boxShadow: '0 24px 60px rgba(0,0,0,.65)'}} />
          </AbsoluteFill>
        </>
      ) : (
        <AbsoluteFill style={{transform: tf, transformOrigin: `${focus[0]}% ${focus[1]}%`, filter: bl > 0.3 ? `blur(${bl}px)` : undefined}}>
          <Media s={s} style={fill} />
        </AbsoluteFill>
      )}
      {s.dim ? <AbsoluteFill style={{backgroundColor: '#0a0610', opacity: s.dim * Math.min(1, f / 8)}} /> : null}
    </AbsoluteFill>
  );
};
