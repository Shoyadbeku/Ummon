import React from "react";
import { AbsoluteFill, OffthreadVideo, interpolate, random, spring, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";

export type ShotData = {
  id: string;
  t: number;
  e: number;
  src: string;
  in: number;
  mode: "cover" | "frame";
  fx: number;
  fy?: number;
  z?: number;
  grade: string;
  zoom: "in" | "out";
  shake?: boolean;
};

const GRADES: Record<string, string> = {
  bw: "grayscale(1) contrast(1.18) brightness(0.92)",
  memory: "sepia(0.35) saturate(0.75) contrast(1.06) brightness(0.95)",
  cold: "saturate(0.92) hue-rotate(-6deg) contrast(1.1) brightness(0.96)",
  warm: "sepia(0.14) saturate(1.12) contrast(1.08)",
  dim: "brightness(0.62) contrast(1.12) saturate(0.85)",
  ocean: "saturate(0.85) hue-rotate(8deg) brightness(0.82) contrast(1.08)",
  alarm: "saturate(1.15) contrast(1.25) brightness(0.9)",
  coma: "grayscale(0.75) brightness(0.68) contrast(1.15)",
  dawn: "sepia(0.2) saturate(1.1) brightness(1.04) contrast(1.05)",
  soft: "saturate(1.02) contrast(1.04) brightness(1.0)",
  stage: "saturate(1.18) contrast(1.12)",
  none: "contrast(1.04)",
};

const FADE_GRADES = new Set(["memory", "coma", "soft", "dawn", "ocean"]);

/** Bitta kadr: 16:9 manbani 9:16 ga joylash, Ken Burns, rang, kirish effekti. */
export const Shot: React.FC<{ shot: ShotData; durationInFrames: number }> = ({ shot, durationInFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const src = staticFile(`cuts/${shot.id}.mp4`);
  const z = shot.z ?? 1;
  const fy = shot.fy ?? 0.5;

  // Ken Burns
  const p = interpolate(frame, [0, durationInFrames], [0, 1], { extrapolateRight: "clamp" });
  const kb = shot.zoom === "in" ? 1 + 0.09 * p : 1.09 - 0.09 * p;

  // Kirish: "punch-in" (tez spring) yoki yumshoq fade
  const soft = FADE_GRADES.has(shot.grade);
  const punch = spring({ frame, fps, config: { damping: 18, stiffness: 180, mass: 0.6 } });
  const entryScale = soft ? 1 : interpolate(punch, [0, 1], [1.14, 1]);
  const blur = soft ? 0 : interpolate(frame, [0, 6], [14, 0], { extrapolateRight: "clamp" });
  const opacity = soft ? interpolate(frame, [0, 9], [0, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.quad) }) : 1;

  // Kamera titrashi (faqat avtohalokat)
  let sx = 0, sy = 0, rot = 0;
  if (shot.shake) {
    const amp = interpolate(frame, [0, 18, durationInFrames], [34, 10, 4], { extrapolateRight: "clamp" });
    sx = (random(`sx${frame}`) - 0.5) * amp;
    sy = (random(`sy${frame}`) - 0.5) * amp;
    rot = (random(`r${frame}`) - 0.5) * amp * 0.04;
  }

  const filter = `${GRADES[shot.grade] ?? GRADES.none}${blur > 0.2 ? ` blur(${blur}px)` : ""}`;

  if (shot.mode === "frame") {
    // Arxiv / keng kadr: xiralashgan fon + markazda 16:9 panel
    const panelW = 1080 * 1.0;
    const panelH = (panelW * 9) / 16;
    const coverH = 1920 * 1.05;
    const coverW = (coverH * 16) / 9;
    return (
      <AbsoluteFill style={{ opacity, transform: `translate(${sx}px,${sy}px)` }}>
        <AbsoluteFill style={{ overflow: "hidden" }}>
          <OffthreadVideo
            src={src}
            muted
            style={{
              position: "absolute",
              height: coverH,
              width: coverW,
              left: -(coverW - 1080) / 2,
              top: -(coverH - 1920) / 2,
              filter: `${GRADES[shot.grade] ?? ""} blur(38px) brightness(0.45) saturate(1.2)`,
              transform: `scale(${kb * 1.1})`,
            }}
          />
        </AbsoluteFill>
        <div
          style={{
            position: "absolute",
            left: 0,
            top: 960 - panelH / 2 - 60,
            width: panelW,
            height: panelH,
            overflow: "hidden",
            transform: `scale(${entryScale})`,
            boxShadow: "0 30px 80px rgba(0,0,0,0.7)",
            borderTop: "2px solid rgba(255,255,255,0.18)",
            borderBottom: "2px solid rgba(255,255,255,0.18)",
          }}
        >
          <OffthreadVideo
            src={src}
            muted
            style={{ width: "100%", height: "100%", objectFit: "cover", filter, transform: `scale(${kb * 1.04})` }}
          />
        </div>
      </AbsoluteFill>
    );
  }

  // Cover: balandlik bo'yicha to'ldirish, fx/fy fokus nuqtasi
  const h = 1920 * z;
  const w = (h * 16) / 9;
  const left = -(w - 1080) * shot.fx;
  const top = -(h - 1920) * fy;
  const originX = (-left + 540) / w * 100;
  const originY = (-top + 960) / h * 100;
  return (
    <AbsoluteFill style={{ overflow: "hidden", opacity }}>
      <AbsoluteFill style={{ transform: `translate(${sx}px,${sy}px) rotate(${rot}deg) scale(${entryScale})` }}>
        <OffthreadVideo
          src={src}
          muted
          style={{
            position: "absolute",
            width: w,
            height: h,
            left,
            top,
            filter,
            transform: `scale(${kb})`,
            transformOrigin: `${originX}% ${originY}%`,
          }}
        />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
