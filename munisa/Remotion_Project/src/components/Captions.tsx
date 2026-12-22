import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Timeline} from '../types';
import {COLORS, SANS} from '../theme';

/** Optional burned-in word-synced captions (prop showSubtitles). The delivered film ships Subtitles.srt instead. */
export const Captions: React.FC<{tl: Timeline}> = ({tl}) => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  const s = tl.sentences.find((x) => t >= x.start - 0.05 && t < x.end + 0.2);
  if (!s) return null;
  const i = Math.max(0, s.words.findIndex((w) => t < w.e));
  const a = Math.floor(i / 7) * 7;
  return (
    <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', paddingBottom: 96}}>
      <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 46, color: '#fff', textShadow: '0 3px 14px rgba(0,0,0,.9)'}}>
        {s.words.slice(a, a + 7).map((w, j) => <span key={j} style={{color: t >= w.s && t < w.e ? COLORS.gold : '#fff'}}>{w.w} </span>)}
      </div>
    </AbsoluteFill>
  );
};
