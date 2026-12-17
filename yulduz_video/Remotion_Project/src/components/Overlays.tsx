import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, random } from "remotion";
import { GOLD, sans, serif } from "../theme";
import { Cue } from "../types";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** On-screen footage attribution, documentary style (bottom-left, above subtitles' safe zone) */
export const SourceLabel: React.FC<{ label: string; date?: string; durationFrames: number }> = ({ label, date, durationFrames }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const s = spring({ frame: f - 4, fps, config: { damping: 200 } });
  const out = interpolate(f, [durationFrames - 8, durationFrames], [1, 0], clamp);
  return (
    <div style={{ position: "absolute", left: 56, top: 52, display: "flex", alignItems: "center", gap: 12, opacity: s * out, transform: `translateX(${(1 - s) * -24}px)` }}>
      <div style={{ width: 4, height: 30, background: GOLD, borderRadius: 2 }} />
      <div style={{ fontFamily: sans, fontSize: 21, fontWeight: 600, color: "rgba(255,255,255,0.92)", letterSpacing: 0.5, background: "rgba(0,0,0,0.45)", padding: "6px 14px", borderRadius: 4, backdropFilter: "blur(6px)" }}>
        {label}{date ? <span style={{ color: "rgba(255,255,255,0.6)", fontWeight: 400 }}>{"  ·  " + date}</span> : null}
      </div>
    </div>
  );
};

export const LowerThird: React.FC<{ name: string; role?: string; durationFrames: number }> = ({ name, role, durationFrames }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const a = spring({ frame: f, fps, config: { damping: 18, stiffness: 120 } });
  const b = spring({ frame: f - 6, fps, config: { damping: 200 } });
  const out = interpolate(f, [durationFrames - 10, durationFrames], [1, 0], clamp);
  return (
    <div style={{ position: "absolute", left: 96, bottom: 130, opacity: out }}>
      <div style={{ height: 4, width: 380 * a, background: GOLD, marginBottom: 12 }} />
      <div style={{ overflow: "hidden" }}>
        <div style={{ fontFamily: serif, fontWeight: 900, fontSize: 58, color: "#fff", transform: `translateY(${(1 - b) * 70}px)`, textShadow: "0 4px 24px rgba(0,0,0,.6)" }}>{name}</div>
      </div>
      {role ? <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 24, letterSpacing: 4, textTransform: "uppercase", color: GOLD, opacity: b, marginTop: 6 }}>{role}</div> : null}
    </div>
  );
};

/** Karaoke-style subtitles synced word-by-word to the original narration */
export const Subtitles: React.FC<{ cues: Cue[] }> = ({ cues }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const t = f / fps;
  const cue = cues.find((c) => t >= c.start && t < c.end + 0.05);
  if (!cue) return null;
  const local = (t - cue.start) * fps;
  const pop = spring({ frame: local, fps, config: { damping: 200 }, durationInFrames: 8 });
  return (
    <div style={{ position: "absolute", bottom: 78, left: 0, right: 0, display: "flex", justifyContent: "center", opacity: pop }}>
      <div style={{ maxWidth: 1500, textAlign: "center", fontFamily: sans, fontWeight: 800, fontSize: 46, lineHeight: 1.28, color: "#fff",
        textShadow: "0 3px 0 rgba(0,0,0,.55), 0 0 28px rgba(0,0,0,.75)", padding: "6px 22px", transform: `translateY(${(1 - pop) * 10}px)` }}>
        {cue.words.map((w, i) => {
          const active = t >= w.s;
          return <span key={i} style={{ color: active ? "#fff" : "rgba(255,255,255,0.55)", transition: "none" }}>{w.w}{" "}</span>;
        })}
      </div>
    </div>
  );
};

export const Grain: React.FC = () => {
  const f = useCurrentFrame();
  const seed = Math.floor(f / 2);
  const x = Math.floor(random(`gx${seed}`) * 200), y = Math.floor(random(`gy${seed}`) * 200);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(to top, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0) 28%)" }} />
      <AbsoluteFill style={{ opacity: 0.07, mixBlendMode: "overlay",
        backgroundImage: `url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2' seed='${seed % 7}'/></filter><rect width='300' height='300' filter='url(%23n)'/></svg>")`,
        backgroundPosition: `${x}px ${y}px` }} />
    </AbsoluteFill>
  );
};

/** Chapter badge shown at the top-right during each "fakt" */
export const ChapterBadge: React.FC<{ n: string; title: string; durationFrames: number }> = ({ n, title, durationFrames }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const s = spring({ frame: f - 20, fps, config: { damping: 200 } });
  const out = interpolate(f, [durationFrames - 10, durationFrames], [1, 0], clamp);
  return (
    <div style={{ position: "absolute", right: 56, top: 52, opacity: s * out * 0.9, display: "flex", alignItems: "center", gap: 10, fontFamily: sans }}>
      <div style={{ color: GOLD, fontWeight: 800, fontSize: 20, letterSpacing: 3 }}>{n}</div>
      <div style={{ color: "rgba(255,255,255,0.8)", fontWeight: 600, fontSize: 18, letterSpacing: 2, textTransform: "uppercase" }}>{title}</div>
    </div>
  );
};
