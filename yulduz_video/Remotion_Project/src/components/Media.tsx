import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, interpolate, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import { Fit, Move } from "../types";

const moveTransform = (move: Move, p: number, focus = { x: 50, y: 40 }) => {
  const e = Easing.inOut(Easing.cubic)(p);
  switch (move) {
    case "in": return `scale(${1.04 + 0.12 * e})`;
    case "out": return `scale(${1.16 - 0.12 * e})`;
    case "left": return `scale(1.14) translateX(${3 - 6 * e}%)`;
    case "right": return `scale(1.14) translateX(${-3 + 6 * e}%)`;
    case "up": return `scale(1.14) translateY(${2.5 - 5 * e}%)`;
    default: return `scale(1.02)`;
  }
};

export const MediaLayer: React.FC<{ kind: "clip" | "photo"; src: string; from?: number; fit?: Fit; move?: Move; durationFrames: number; focus?: { x: number; y: number }; bw?: boolean; rate?: number; dim?: number }> =
({ kind, src, from = 0, fit = "cover", move = "in", durationFrames, focus, bw, rate = 1, dim = 0 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = Math.min(1, Math.max(0, frame / Math.max(1, durationFrames)));
  const origin = focus ? `${focus.x}% ${focus.y}%` : "50% 45%";
  const grade = `${bw ? "grayscale(1) contrast(1.1) " : ""}saturate(${bw ? 1 : 1.06}) contrast(1.06) brightness(${1 - dim})`;
  const el = (style: React.CSSProperties) => kind === "clip"
    ? <OffthreadVideo src={staticFile(src)} startFrom={Math.round(from * fps)} playbackRate={rate} muted style={style} />
    : <Img src={staticFile(src)} style={style} />;
  const tf = moveTransform(move, p, focus);
  if (fit === "contain") {
    return (
      <AbsoluteFill style={{ backgroundColor: "#000" }}>
        <AbsoluteFill style={{ filter: `blur(40px) brightness(0.45) ${grade}`, transform: "scale(1.2)" }}>
          {el({ width: "100%", height: "100%", objectFit: "cover" })}
        </AbsoluteFill>
        <AbsoluteFill style={{ transform: tf.replace(/scale\(([\d.]+)\)/, (_, s) => `scale(${1 + (parseFloat(s) - 1) * 0.4})`), transformOrigin: origin, filter: grade }}>
          {el({ width: "100%", height: "100%", objectFit: "contain" })}
        </AbsoluteFill>
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor: "#000" }}>
      <AbsoluteFill style={{ transform: tf, transformOrigin: origin, filter: grade }}>
        {el({ width: "100%", height: "100%", objectFit: "cover", objectPosition: origin })}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Fade: React.FC<{ durationFrames: number; inF?: number; outF?: number; children: React.ReactNode }> = ({ durationFrames, inF = 9, outF = 0, children }) => {
  const f = useCurrentFrame();
  const o = Math.min(interpolate(f, [0, inF], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
    outF ? interpolate(f, [durationFrames - outF, durationFrames], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1);
  return <AbsoluteFill style={{ opacity: o }}>{children}</AbsoluteFill>;
};
