import '@fontsource/montserrat/800.css';
import '@fontsource/montserrat/900.css';
import React, {useMemo} from 'react';
import {AbsoluteFill, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import type {SubtitleCue} from '../lib/types';

export interface SubtitleChunk {
  text: string;
  start: number;
  end: number;
}

/**
 * Cue larni 1–2 so'zli bo'laklarga ajratadi. Vaqt harf soniga qarab taqsimlanadi.
 * Uzun so'z (9+ harf) yolg'iz chiqadi.
 */
export const buildChunks = (cues: SubtitleCue[], maxWords = 2): SubtitleChunk[] => {
  const out: SubtitleChunk[] = [];
  for (const cue of cues) {
    const words = cue.text.trim().split(/\s+/).filter(Boolean);
    const groups: string[][] = [];
    let cur: string[] = [];
    for (const w of words) {
      const long = w.length >= 9;
      if (cur.length && (cur.length >= maxWords || long || cur[0].length >= 9)) {
        groups.push(cur);
        cur = [];
      }
      cur.push(w);
    }
    if (cur.length) groups.push(cur);
    const weights = groups.map((g) => g.join(' ').length + 2);
    const total = weights.reduce((a, b) => a + b, 0);
    let s = cue.start;
    groups.forEach((g, i) => {
      const d = ((cue.end - cue.start) * weights[i]) / total;
      out.push({text: g.join(' '), start: s, end: s + d});
      s += d;
    });
  }
  return out;
};

/** Qalin oq, qora konturli, ekran markazidan sal pastda, so'zma-so'z chiqadigan subtitr. */
export const Subtitles: React.FC<{cues: SubtitleCue[]; uppercase?: boolean}> = ({cues, uppercase = false}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const chunks = useMemo(() => buildChunks(cues), [cues]);
  const t = frame / fps;
  const chunk = chunks.find((c) => t >= c.start && t < c.end);
  if (!chunk) return null;

  const local = frame - Math.round(chunk.start * fps);
  const pop = spring({frame: local, fps, config: {damping: 12, stiffness: 260, mass: 0.5}});
  const scale = 0.7 + 0.3 * pop;
  // Bo'lak bir qatorga sig'sin: uzun matnda shrift avtomatik kichrayadi (Montserrat 900 ≈ 0.68em/harf).
  const fontSize = Math.min(112, Math.floor(920 / (chunk.text.length * 0.68)));

  return (
    <AbsoluteFill style={{justifyContent: 'flex-start', alignItems: 'center', pointerEvents: 'none'}}>
      <div
        style={{
          position: 'absolute',
          top: '60%',
          width: '88%',
          textAlign: 'center',
          transform: `translateY(-50%) scale(${scale})`,
          fontFamily: 'Montserrat, Arial Black, sans-serif',
          fontWeight: 900,
          fontSize,
          whiteSpace: 'nowrap',
          lineHeight: 1.05,
          color: '#ffffff',
          WebkitTextStroke: '16px #000000',
          paintOrder: 'stroke fill',
          textShadow: '0 8px 18px rgba(0,0,0,0.45)',
          letterSpacing: 1,
          textTransform: uppercase ? 'uppercase' : 'none',
        }}
      >
        {chunk.text}
      </div>
    </AbsoluteFill>
  );
};
