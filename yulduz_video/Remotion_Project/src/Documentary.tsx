import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useVideoConfig, interpolate, useCurrentFrame } from "remotion";
import timelineJson from "./data/timeline.json";
import { Timeline, Scene } from "./types";
import { MediaLayer } from "./components/Media";
import { ChapterBadge, Grain, LowerThird, SourceLabel } from "./components/Overlays";
import { Credits, MapScene, QuoteCard, SplitView, StatCard, TimelineView, TitleCard } from "./components/Graphics";

const tl = timelineJson as unknown as Timeline;
const XF = 8; // crossfade frames

const SceneBody: React.FC<{ s: Scene; d: number }> = ({ s, d }) => {
  switch (s.type) {
    case "clip": return <MediaLayer kind="clip" src={s.src} from={s.from} fit={s.fit} move={s.move ?? "in"} durationFrames={d} bw={s.bw} rate={s.rate} />;
    case "photo": return <MediaLayer kind="photo" src={s.src} fit={s.fit} move={s.move ?? "in"} durationFrames={d} focus={s.focus} bw={s.bw} />;
    case "title": return <TitleCard {...s} durationFrames={d} />;
    case "stat": return <StatCard {...s} durationFrames={d} />;
    case "map": return <MapScene pins={s.pins} caption={s.caption} durationFrames={d} />;
    case "quote": return <QuoteCard {...s} durationFrames={d} />;
    case "split": return <SplitView items={s.items} durationFrames={d} />;
    case "timeline": return <TimelineView items={s.items} highlight={s.highlight} durationFrames={d} />;
    case "credits": return <Credits lines={s.lines} durationFrames={d} />;
  }
};

const FadeIn: React.FC<{ children: React.ReactNode; first: boolean }> = ({ children, first }) => {
  const f = useCurrentFrame();
  const o = first ? 1 : interpolate(f, [0, XF], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return <AbsoluteFill style={{ opacity: o }}>{children}</AbsoluteFill>;
};

export const Documentary: React.FC = () => {
  const { fps } = useVideoConfig();
  const fr = (t: number) => Math.round(t * fps);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      {tl.scenes.map((s, i) => {
        const from = Math.max(0, fr(s.start) - (i ? XF : 0));
        const dur = fr(s.end) - from;
        return (
          <Sequence key={i} from={from} durationInFrames={dur} name={`${i} ${s.type} ${s.note ?? ""}`}>
            <FadeIn first={i === 0}><SceneBody s={s} d={dur} /></FadeIn>
          </Sequence>
        );
      })}
      <Grain />
      {tl.scenes.map((s, i) => s.source ? (
        <Sequence key={`src${i}`} from={fr(s.start)} durationInFrames={fr(s.end) - fr(s.start)} layout="none">
          <SourceLabel label={s.source.label} date={s.source.date} durationFrames={fr(s.end) - fr(s.start)} />
        </Sequence>) : null)}
      {(tl.chapters ?? []).map((c, i) => (
        <Sequence key={`ch${i}`} from={fr(c.start)} durationInFrames={fr(c.end) - fr(c.start)} layout="none">
          <ChapterBadge n={c.n} title={c.title} durationFrames={fr(c.end) - fr(c.start)} />
        </Sequence>
      ))}
      {tl.lowers.map((l, i) => (
        <Sequence key={`lt${i}`} from={fr(l.start)} durationInFrames={fr(l.end) - fr(l.start)} layout="none">
          <LowerThird name={l.name} role={l.role} durationFrames={fr(l.end) - fr(l.start)} />
        </Sequence>
      ))}
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
