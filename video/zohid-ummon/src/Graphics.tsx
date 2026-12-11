import React from "react";
import { AbsoluteFill, Easing, interpolate, random, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { evolvePath } from "@remotion/paths";
import { DISPLAY, GOLD, HAND, OCEAN, RED, SANS, SERIF } from "./fonts";

const SHADOW = "0 4px 18px rgba(0,0,0,0.85), 0 0 2px rgba(0,0,0,0.9)";

/** Kirish/chiqish opacity (har bir grafik Sequence ichida, frame=0 dan) */
const useInOut = (dur: number, inF = 6, outF = 7) => {
  const frame = useCurrentFrame();
  return interpolate(frame, [0, inF, dur - outF, dur], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
};

export type Line = { text: string; size?: number; color?: string; font?: string; delay?: number; weight?: number; tracking?: number };

/** So'zma-so'z ko'tariluvchi kinetik sarlavha */
export const Kinetic: React.FC<{ lines: Line[]; y?: number; dur: number; align?: "center" | "left"; band?: boolean }> = ({ lines, y = 1240, dur, align = "center", band = true }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const op = useInOut(dur);
  let wordIndex = 0;
  return (
    <AbsoluteFill style={{ opacity: op }}>
      {band && (
        <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(0,0,0,0) ${((y - 420) / 1920) * 100}%, rgba(0,0,0,0.55) ${(y / 1920) * 100}%, rgba(0,0,0,0) ${((y + 520) / 1920) * 100}%)` }} />
      )}
      <div style={{ position: "absolute", top: y, left: 90, right: 120, transform: "translateY(-50%)", textAlign: align, display: "flex", flexDirection: "column", alignItems: align === "center" ? "center" : "flex-start", gap: 6 }}>
        {lines.map((ln, li) => {
          const words = ln.text.split(" ");
          return (
            <div key={li} style={{ display: "flex", flexWrap: "wrap", justifyContent: align === "center" ? "center" : "flex-start", columnGap: (ln.size ?? 84) * 0.24 }}>
              {words.map((w, wi) => {
                const d = (ln.delay ?? 0) + wordIndex++ * 3;
                const s = spring({ frame: frame - d, fps, config: { damping: 15, stiffness: 160, mass: 0.7 } });
                return (
                  <span
                    key={wi}
                    style={{
                      display: "inline-block",
                      fontFamily: ln.font ?? DISPLAY,
                      fontWeight: ln.weight ?? 700,
                      fontSize: ln.size ?? 84,
                      lineHeight: 1.08,
                      letterSpacing: ln.tracking ?? 1,
                      color: ln.color ?? "#fff",
                      textShadow: SHADOW,
                      opacity: s,
                      transform: `translateY(${(1 - s) * 46}px) scale(${0.92 + 0.08 * s})`,
                      filter: `blur(${(1 - s) * 6}px)`,
                    }}
                  >
                    {w}
                  </span>
                );
              })}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/** Ro'yxat: har bir so'z paydo bo'lib, keyin qizil chiziq bilan o'chiriladi */
export const StrikeList: React.FC<{ items: { text: string; at: number; strikeAt: number }[]; dur: number }> = ({ items, dur }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const op = useInOut(dur);
  return (
    <AbsoluteFill style={{ opacity: op, background: "radial-gradient(ellipse at 50% 62%, rgba(0,0,0,0.6), rgba(0,0,0,0) 60%)" }}>
      <div style={{ position: "absolute", top: 1080, width: "100%", display: "flex", flexDirection: "column", alignItems: "center", gap: 26 }}>
        {items.map((it, i) => {
          const s = spring({ frame: frame - it.at, fps, config: { damping: 14, stiffness: 170 } });
          const k = interpolate(frame - it.strikeAt, [0, 7], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
          return (
            <div key={i} style={{ position: "relative", opacity: s, transform: `translateX(${(1 - s) * (i % 2 ? 80 : -80)}px)` }}>
              <span style={{ fontFamily: DISPLAY, fontWeight: 700, fontSize: 104, color: k > 0.5 ? "rgba(255,255,255,0.55)" : "#fff", textShadow: SHADOW, letterSpacing: 2 }}>{it.text}</span>
              <div style={{ position: "absolute", left: -18, right: -18, top: "52%", height: 12, background: RED, transformOrigin: "left", transform: `scaleX(${k}) rotate(-3deg)`, boxShadow: `0 0 18px ${RED}` }} />
              <span style={{ position: "absolute", right: -92, top: 6, fontFamily: SANS, fontWeight: 700, fontSize: 80, color: RED, opacity: k, transform: `scale(${0.5 + k * 0.5})` }}>✕</span>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/** Katta, nurli bitta so'z (ISTE'DOD) */
export const BigWord: React.FC<{ word: string; dur: number; color?: string; size?: number; y?: number; kicker?: string; kickerAt?: number; wordAt?: number }> = ({ word, dur, color = GOLD, size = 200, y = 1000, kicker, kickerAt = 0, wordAt = 0 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const op = useInOut(dur, 4, 8);
  const ks = spring({ frame: frame - kickerAt, fps, config: { damping: 16 } });
  const s = spring({ frame: frame - wordAt, fps, config: { damping: 11, stiffness: 200, mass: 0.8 } });
  const glow = interpolate(frame - wordAt, [0, 6, 30], [0, 1, 0.55], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const track = interpolate(frame - wordAt, [0, dur], [30, 8], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ opacity: op }}>
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% ${(y / 1920) * 100}%, rgba(244,196,90,${0.25 * glow}), rgba(0,0,0,0.35) 55%)` }} />
      {kicker && (
        <div style={{ position: "absolute", top: y - size * 0.95, width: "100%", textAlign: "center", fontFamily: DISPLAY, fontWeight: 500, fontSize: 56, letterSpacing: 6, color: "#fff", opacity: ks, transform: `translateY(${(1 - ks) * 30}px)`, textShadow: SHADOW }}>{kicker}</div>
      )}
      <div
        style={{
          position: "absolute",
          top: y,
          width: "100%",
          textAlign: "center",
          transform: `translateY(-50%) scale(${interpolate(s, [0, 1], [1.8, 1])})`,
          opacity: s,
          fontFamily: DISPLAY,
          fontWeight: 700,
          fontSize: size,
          letterSpacing: track,
          color,
          textShadow: `0 0 ${40 * glow}px ${color}, 0 0 ${90 * glow}px rgba(244,196,90,0.6), ${SHADOW}`,
        }}
      >
        {word}
      </div>
    </AbsoluteFill>
  );
};

/** Raqamli hisoblagich */
export const Counter: React.FC<{ from: number; to: number; startAt: number; endAt: number; suffix?: string; label: string; dur: number; prefixLabel?: string; color?: string }> = ({ from, to, startAt, endAt, suffix = "", label, dur, prefixLabel, color = GOLD }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const op = useInOut(dur);
  const v = interpolate(frame, [startAt, endAt], [from, to], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const done = frame >= endAt;
  const pop = spring({ frame: frame - endAt, fps, config: { damping: 9, stiffness: 220 } });
  const ls = spring({ frame: frame - startAt - 4, fps, config: { damping: 16 } });
  return (
    <AbsoluteFill style={{ opacity: op, background: "radial-gradient(circle at 50% 52%, rgba(0,0,0,0.55), rgba(0,0,0,0.05) 62%)" }}>
      {prefixLabel && <div style={{ position: "absolute", top: 760, width: "100%", textAlign: "center", fontFamily: DISPLAY, fontSize: 54, letterSpacing: 6, color: "#fff", opacity: ls, textShadow: SHADOW }}>{prefixLabel}</div>}
      <div style={{ position: "absolute", top: 1000, width: "100%", textAlign: "center", transform: `translateY(-50%) scale(${done ? 1 + 0.08 * (1 - pop) : 1})`, fontFamily: DISPLAY, fontWeight: 700, fontSize: 290, color, textShadow: `0 0 40px rgba(244,196,90,0.45), ${SHADOW}`, fontVariantNumeric: "tabular-nums" }}>
        {Math.round(v)}
        {suffix}
      </div>
      <div style={{ position: "absolute", top: 1180, width: "100%", textAlign: "center", fontFamily: DISPLAY, fontWeight: 700, fontSize: 78, letterSpacing: 8, color: "#fff", opacity: ls, transform: `translateY(${(1 - ls) * 30}px)`, textShadow: SHADOW }}>{label}</div>
    </AbsoluteFill>
  );
};

/** 13 → 14 yosh */
export const AgeFlip: React.FC<{ dur: number; secondAt: number }> = ({ dur, secondAt }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const op = useInOut(dur);
  const a = spring({ frame, fps, config: { damping: 12 } });
  const b = spring({ frame: frame - secondAt, fps, config: { damping: 12 } });
  const ls = spring({ frame: frame - 10, fps, config: { damping: 16 } });
  return (
    <AbsoluteFill style={{ opacity: op, background: "radial-gradient(circle at 50% 55%, rgba(0,0,0,0.6), rgba(0,0,0,0) 65%)" }}>
      <div style={{ position: "absolute", top: 880, width: "100%", display: "flex", justifyContent: "center", alignItems: "baseline", gap: 18, fontFamily: DISPLAY, fontWeight: 700, color: GOLD, textShadow: SHADOW }}>
        <span style={{ fontSize: 260, opacity: a, transform: `translateY(${(1 - a) * 60}px)`, display: "inline-block" }}>13</span>
        <span style={{ fontSize: 160, color: "#fff", opacity: b }}>–</span>
        <span style={{ fontSize: 260, opacity: b, transform: `translateY(${(1 - b) * 60}px)`, display: "inline-block" }}>14</span>
      </div>
      <div style={{ position: "absolute", top: 1200, width: "100%", textAlign: "center", fontFamily: DISPLAY, fontWeight: 500, fontSize: 64, letterSpacing: 4, color: "#fff", opacity: ls, textShadow: SHADOW }}>
        YOSHIDA QO‘SHIQ
        <br />
        YOZA BOSHLADI
      </div>
    </AbsoluteFill>
  );
};

/** Yil tasmasi: yillar gorizontal suriladi va kerakli yilda to'xtaydi */
export const YearRoll: React.FC<{ year: number; fromYear: number; dur: number; color?: string; sub?: string }> = ({ year, fromYear, dur, color = GOLD, sub }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const op = useInOut(dur);
  const s = spring({ frame, fps, config: { damping: 20, stiffness: 70, mass: 1 } });
  const years: number[] = [];
  for (let y = fromYear - 3; y <= year + 3; y++) years.push(y);
  const step = 300;
  const pos = interpolate(s, [0, 1], [fromYear, year]);
  const ss = spring({ frame: frame - 14, fps, config: { damping: 16 } });
  return (
    <AbsoluteFill style={{ opacity: op, background: "linear-gradient(180deg, rgba(0,0,0,0.15), rgba(0,0,0,0.55) 50%, rgba(0,0,0,0.15))" }}>
      <div style={{ position: "absolute", top: 1010, left: 0, right: 0, height: 3, background: "rgba(255,255,255,0.35)" }} />
      {years.map((y) => {
        const x = 540 + (y - pos) * step;
        const dist = Math.abs(y - pos);
        const active = Math.max(0, 1 - dist);
        return (
          <React.Fragment key={y}>
            <div style={{ position: "absolute", left: x - 2, top: 990, width: 4, height: 40, background: active > 0.5 ? color : "rgba(255,255,255,0.6)" }} />
            <div
              style={{
                position: "absolute",
                left: x,
                top: 900,
                transform: `translate(-50%,-50%) scale(${0.5 + 0.5 * active})`,
                fontFamily: DISPLAY,
                fontWeight: 700,
                fontSize: 220,
                color: active > 0.5 ? color : "rgba(255,255,255,0.35)",
                textShadow: active > 0.5 ? `0 0 40px ${color}88, ${SHADOW}` : "none",
                whiteSpace: "nowrap",
              }}
            >
              {y}
            </div>
          </React.Fragment>
        );
      })}
      {sub && <div style={{ position: "absolute", top: 1090, width: "100%", textAlign: "center", fontFamily: DISPLAY, fontWeight: 500, fontSize: 60, letterSpacing: 10, color: "#fff", opacity: ss, textShadow: SHADOW }}>{sub}</div>}
    </AbsoluteFill>
  );
};

/** Daftar varag'i + qo'lyozma yozuv animatsiyasi */
export const Notebook: React.FC<{ dur: number; lines: string[] }> = ({ dur, lines }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const op = useInOut(dur);
  const s = spring({ frame, fps, config: { damping: 15 } });
  return (
    <AbsoluteFill style={{ opacity: op }}>
      <div
        style={{
          position: "absolute",
          left: 110,
          top: 930,
          width: 860,
          height: 520,
          background: "repeating-linear-gradient(180deg, #f3ecd9 0px, #f3ecd9 62px, #a9c3dc 63px, #f3ecd9 64px)",
          borderLeft: "6px solid #e28b8b",
          borderRadius: 10,
          boxShadow: "0 40px 90px rgba(0,0,0,0.65)",
          transform: `translateY(${(1 - s) * 220}px) rotate(${-4 + s * 2}deg)`,
          padding: "50px 56px",
          boxSizing: "border-box",
        }}
      >
        {lines.map((ln, i) => {
          const start = 8 + i * 22;
          const reveal = interpolate(frame, [start, start + 24], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
          return (
            <div key={i} style={{ fontFamily: HAND, fontWeight: 600, fontSize: 68, lineHeight: "64px", color: "#1d3c78", clipPath: `inset(0 ${100 - reveal}% 0 0)`, whiteSpace: "nowrap" }}>
              {ln}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/** SVG chiziqli ikona chizilishi */
const DrawPath: React.FC<{ d: string; progress: number; stroke?: string; width?: number }> = ({ d, progress, stroke = "#fff", width = 8 }) => {
  const ev = evolvePath(progress, d);
  return <path d={d} fill="none" stroke={stroke} strokeWidth={width} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={ev.strokeDasharray} strokeDashoffset={ev.strokeDashoffset} />;
};

const MONITOR = "M 20 20 L 220 20 L 220 150 L 20 150 Z M 100 150 L 90 190 M 140 150 L 150 190 M 70 192 L 170 192";
const CHIP = "M 85 60 L 155 60 L 155 112 L 85 112 Z M 98 60 L 98 48 M 120 60 L 120 48 M 142 60 L 142 48 M 98 112 L 98 124 M 120 112 L 120 124 M 142 112 L 142 124";

export const ComputerCard: React.FC<{ dur: number }> = ({ dur }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const op = useInOut(dur);
  const p = interpolate(frame, [2, 26], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  const p2 = interpolate(frame, [18, 36], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const t1 = spring({ frame: frame - 6, fps, config: { damping: 15 } });
  const t2 = spring({ frame: frame - 16, fps, config: { damping: 15 } });
  return (
    <AbsoluteFill style={{ opacity: op, background: "radial-gradient(circle at 50% 50%, rgba(0,0,0,0.25), rgba(0,0,0,0.7) 70%)" }}>
      <svg width={360} height={300} viewBox="0 0 240 200" style={{ position: "absolute", left: 360, top: 560, filter: `drop-shadow(0 0 14px ${OCEAN})` }}>
        <DrawPath d={MONITOR} progress={p} stroke={OCEAN} />
        <DrawPath d={CHIP} progress={p2} stroke={GOLD} width={6} />
      </svg>
      <div style={{ position: "absolute", top: 930, width: "100%", textAlign: "center", fontFamily: DISPLAY, fontWeight: 500, fontSize: 58, letterSpacing: 10, color: "#fff", opacity: t1, textShadow: SHADOW }}>MAHALLADA</div>
      <div style={{ position: "absolute", top: 1010, width: "100%", textAlign: "center", fontFamily: DISPLAY, fontWeight: 700, fontSize: 112, color: "#fff", opacity: t2, transform: `translateY(${(1 - t2) * 40}px)`, textShadow: SHADOW, lineHeight: 1.05 }}>
        KOMPYUTER
        <br />
        <span style={{ color: OCEAN }}>USTASI</span>
      </div>
    </AbsoluteFill>
  );
};

const SUN = "M 60 60 m -26 0 a 26 26 0 1 0 52 0 a 26 26 0 1 0 -52 0 M 60 10 L 60 22 M 60 98 L 60 110 M 10 60 L 22 60 M 98 60 L 110 60 M 25 25 L 33 33 M 87 87 L 95 95 M 25 95 L 33 87 M 87 33 L 95 25";
const MOON = "M 78 20 A 42 42 0 1 0 98 86 A 34 34 0 1 1 78 20 Z";

/** Kunduzi / kechasi split-ekran */
export const DayNight: React.FC<{ dur: number; nightAt: number }> = ({ dur, nightAt }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const op = useInOut(dur);
  const d = spring({ frame, fps, config: { damping: 16 } });
  const n = spring({ frame: frame - nightAt, fps, config: { damping: 16 } });
  const line = interpolate(frame, [0, 14], [0, 1], { extrapolateRight: "clamp" });
  const pd = interpolate(frame, [0, 20], [0, 1], { extrapolateRight: "clamp" });
  const pn = interpolate(frame - nightAt, [0, 20], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ opacity: op }}>
      <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(255,170,60,${0.32 * d}) 0%, rgba(0,0,0,0.25) 50%, rgba(20,40,120,${0.5 * n}) 50.1%, rgba(0,0,10,0.7) 100%)` }} />
      <div style={{ position: "absolute", top: 958, left: 90, right: 90, height: 4, background: "#fff", transformOrigin: "center", transform: `scaleX(${line})`, boxShadow: "0 0 18px #fff" }} />
      <div style={{ position: "absolute", top: 470, width: "100%", display: "flex", flexDirection: "column", alignItems: "center", opacity: d, transform: `translateY(${(1 - d) * -40}px)` }}>
        <svg width={170} height={170} viewBox="0 0 120 120"><DrawPath d={SUN} progress={pd} stroke={GOLD} width={7} /></svg>
        <div style={{ fontFamily: DISPLAY, fontWeight: 700, fontSize: 96, color: GOLD, textShadow: SHADOW, letterSpacing: 4 }}>KUNDUZI</div>
        <div style={{ fontFamily: DISPLAY, fontWeight: 500, fontSize: 60, color: "#fff", textShadow: SHADOW }}>kompyuter tuzatar</div>
      </div>
      <div style={{ position: "absolute", top: 1040, width: "100%", display: "flex", flexDirection: "column", alignItems: "center", opacity: n, transform: `translateY(${(1 - n) * 40}px)` }}>
        <svg width={170} height={170} viewBox="0 0 120 120"><DrawPath d={MOON} progress={pn} stroke={OCEAN} width={7} /></svg>
        <div style={{ fontFamily: DISPLAY, fontWeight: 700, fontSize: 96, color: OCEAN, textShadow: SHADOW, letterSpacing: 4 }}>KECHASI</div>
        <div style={{ fontFamily: DISPLAY, fontWeight: 500, fontSize: 60, color: "#fff", textShadow: SHADOW }}>she’r yozardi</div>
      </div>
    </AbsoluteFill>
  );
};

/** «UMMON» — ichi to'lqin bilan to'ladigan logotip */
export const UmmonLogo: React.FC<{ dur: number; sub?: string }> = ({ dur, sub }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const op = useInOut(dur, 4, 8);
  const fill = interpolate(frame, [4, 40], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const s = spring({ frame, fps, config: { damping: 14, stiffness: 120 } });
  const ss = spring({ frame: frame - 22, fps, config: { damping: 16 } });
  const wave = (k: number) => {
    let d = `M 0 ${300 - fill * 300}`;
    for (let x = 0; x <= 1000; x += 20) {
      const yy = 300 - fill * 300 + Math.sin(x / 70 + frame / 5 + k) * 14;
      d += ` L ${x} ${yy}`;
    }
    return `${d} L 1000 400 L 0 400 Z`;
  };
  return (
    <AbsoluteFill style={{ opacity: op, background: "radial-gradient(circle at 50% 50%, rgba(0,40,70,0.35), rgba(0,0,0,0.65) 70%)" }}>
      <svg width={1000} height={320} viewBox="0 0 1000 320" style={{ position: "absolute", left: 40, top: 800, transform: `scale(${0.85 + 0.15 * s})`, overflow: "visible" }}>
        <defs>
          <clipPath id="ummonText">
            <text x="500" y="270" textAnchor="middle" fontFamily={DISPLAY} fontWeight={700} fontSize={300} letterSpacing={18}>UMMON</text>
          </clipPath>
          <linearGradient id="sea" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#bff1ff" />
            <stop offset="0.5" stopColor={OCEAN} />
            <stop offset="1" stopColor="#0b5d8a" />
          </linearGradient>
        </defs>
        <text x="500" y="270" textAnchor="middle" fontFamily={DISPLAY} fontWeight={700} fontSize={300} letterSpacing={18} fill="none" stroke="rgba(255,255,255,0.85)" strokeWidth={4}>UMMON</text>
        <g clipPath="url(#ummonText)">
          <path d={wave(0)} fill="url(#sea)" />
          <path d={wave(2)} fill="rgba(255,255,255,0.25)" />
        </g>
      </svg>
      {sub && <div style={{ position: "absolute", top: 1170, width: "100%", textAlign: "center", fontFamily: DISPLAY, fontWeight: 500, fontSize: 58, letterSpacing: 6, color: "#fff", opacity: ss, textShadow: SHADOW }}>{sub}</div>}
    </AbsoluteFill>
  );
};

/** Qo'shiqlar ro'yxati (trek-list) — biri ketidan biri qo'shiladi */
export const TrackList: React.FC<{ dur: number; items: { title: string; at: number }[] }> = ({ dur, items }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const op = useInOut(dur);
  const current = items.reduce((acc, it, i) => (frame >= it.at ? i : acc), 0);
  return (
    <AbsoluteFill style={{ opacity: op, background: "linear-gradient(180deg, rgba(0,0,0,0) 40%, rgba(0,0,0,0.65) 62%, rgba(0,0,0,0.2) 90%)" }}>
      <div style={{ position: "absolute", top: 1010, left: 100, fontFamily: SANS, fontWeight: 700, fontSize: 34, letterSpacing: 8, color: GOLD, textShadow: SHADOW }}>♪ QO‘SHIQLARI</div>
      {items.map((it, i) => {
        const s = spring({ frame: frame - it.at, fps, config: { damping: 15, stiffness: 160 } });
        const activeK = i === current ? 1 : 0.45;
        return (
          <div key={i} style={{ position: "absolute", top: 1070 + i * 120, left: 100, display: "flex", alignItems: "center", gap: 28, opacity: s * activeK + (s > 0 ? 0 : 0), transform: `translateX(${(1 - s) * -120}px)` }}>
            <div style={{ width: 70, height: 70, borderRadius: 35, border: `4px solid ${i === current ? GOLD : "#fff"}`, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: SANS, fontSize: 30, color: i === current ? GOLD : "#fff" }}>{i === current ? "▶" : "✓"}</div>
            <div style={{ fontFamily: DISPLAY, fontWeight: 700, fontSize: i === current ? 84 : 66, color: "#fff", textShadow: SHADOW, letterSpacing: 1 }}>«{it.title}»</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

/** EKG chizig'i + koma yozuvi */
export const ECG: React.FC<{ dur: number }> = ({ dur }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const op = useInOut(dur, 5, 8);
  const pts: string[] = [];
  for (let x = 0; x <= 1080; x += 6) {
    const ph = (x + frame * 22) % 360;
    let y = 0;
    if (ph > 150 && ph < 165) y = -(ph - 150) * 10;
    else if (ph >= 165 && ph < 180) y = -150 + (ph - 165) * 16;
    else if (ph >= 180 && ph < 190) y = 90 - (ph - 180) * 9;
    pts.push(`${x},${y * 0.9}`);
  }
  const ts = spring({ frame: frame - 6, fps, config: { damping: 14 } });
  return (
    <AbsoluteFill style={{ opacity: op, background: "rgba(0,0,0,0.35)" }}>
      <svg width={1080} height={400} style={{ position: "absolute", top: 760 }} viewBox="0 -200 1080 400">
        <polyline points={pts.join(" ")} fill="none" stroke="#5CFF9A" strokeWidth={6} style={{ filter: "drop-shadow(0 0 10px #5CFF9A)" }} />
      </svg>
      <div style={{ position: "absolute", top: 1130, width: "100%", textAlign: "center", fontFamily: DISPLAY, fontWeight: 700, color: "#fff", textShadow: SHADOW, opacity: ts, transform: `scale(${0.9 + 0.1 * ts})` }}>
        <div style={{ fontSize: 170, lineHeight: 1 }}>
          <span style={{ color: "#5CFF9A" }}>2+</span> OY
        </div>
        <div style={{ fontSize: 84, letterSpacing: 18 }}>KOMA</div>
      </div>
    </AbsoluteFill>
  );
};

/** Glitch matn (sana / avtohalokat) */
export const Glitch: React.FC<{ text: string; dur: number; size?: number; y?: number; color?: string; sub?: string }> = ({ text, dur, size = 120, y = 1180, color = RED, sub }) => {
  const frame = useCurrentFrame();
  const op = useInOut(dur, 2, 6);
  const g = frame < 10 || random(`g${Math.floor(frame / 2)}`) > 0.82;
  const dx = g ? (random(`dx${frame}`) - 0.5) * 26 : 0;
  return (
    <AbsoluteFill style={{ opacity: op }}>
      <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(120,0,0,0) 35%, rgba(80,0,0,0.55) ${(y / 1920) * 100}%, rgba(0,0,0,0) 85%)` }} />
      <div style={{ position: "absolute", top: y, width: "100%", textAlign: "center", transform: "translateY(-50%)" }}>
        {g && (
          <>
            <div style={{ position: "absolute", width: "100%", fontFamily: DISPLAY, fontWeight: 700, fontSize: size, color: "#00e5ff", opacity: 0.7, transform: `translateX(${dx + 8}px)` }}>{text}</div>
            <div style={{ position: "absolute", width: "100%", fontFamily: DISPLAY, fontWeight: 700, fontSize: size, color: "#ff2e63", opacity: 0.7, transform: `translateX(${-dx - 8}px)` }}>{text}</div>
          </>
        )}
        <div style={{ position: "relative", fontFamily: DISPLAY, fontWeight: 700, fontSize: size, color, letterSpacing: 4, textShadow: `0 0 30px ${color}AA, ${SHADOW}`, transform: `translateX(${dx * 0.4}px)` }}>{text}</div>
        {sub && <div style={{ position: "relative", fontFamily: DISPLAY, fontWeight: 500, fontSize: 58, letterSpacing: 10, color: "#fff", textShadow: SHADOW }}>{sub}</div>}
      </div>
    </AbsoluteFill>
  );
};

/** Iqtibos kartasi — so'zlar ovozga mos chiqadi */
export const Quote: React.FC<{ dur: number; words: { w: string; at: number }[]; author: string }> = ({ dur, words, author }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const op = useInOut(dur);
  const s = spring({ frame, fps, config: { damping: 16 } });
  const as = spring({ frame: frame - (words[words.length - 1]?.at ?? 0) - 6, fps, config: { damping: 16 } });
  return (
    <AbsoluteFill style={{ opacity: op, background: "linear-gradient(180deg, rgba(0,0,0,0) 35%, rgba(0,0,0,0.75) 60%, rgba(0,0,0,0.4))" }}>
      <div style={{ position: "absolute", left: 90, right: 120, top: 980, opacity: s, transform: `translateY(${(1 - s) * 40}px)` }}>
        <div style={{ fontFamily: SERIF, fontSize: 220, lineHeight: 0.6, color: GOLD, height: 90 }}>“</div>
        <div style={{ fontFamily: SERIF, fontWeight: 600, fontSize: 74, lineHeight: 1.18, color: "#fff", textShadow: SHADOW }}>
          {words.map((it, i) => {
            const k = interpolate(frame - it.at, [0, 6], [0.15, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
            return (
              <span key={i} style={{ opacity: k }}>
                {it.w}{" "}
              </span>
            );
          })}
        </div>
        <div style={{ marginTop: 30, display: "flex", alignItems: "center", gap: 18, opacity: as }}>
          <div style={{ width: 70, height: 4, background: GOLD }} />
          <div style={{ fontFamily: DISPLAY, fontWeight: 500, fontSize: 48, letterSpacing: 6, color: GOLD }}>{author}</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** Sana bloki: 2026 / 19 MAY */
export const DateStack: React.FC<{ dur: number; dayAt: number }> = ({ dur, dayAt }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const op = useInOut(dur);
  const a = spring({ frame, fps, config: { damping: 14 } });
  const b = spring({ frame: frame - dayAt, fps, config: { damping: 12, stiffness: 180 } });
  return (
    <AbsoluteFill style={{ opacity: op, background: "radial-gradient(circle at 50% 52%, rgba(0,0,0,0.55), rgba(0,0,0,0.1) 65%)" }}>
      <div style={{ position: "absolute", top: 760, width: "100%", textAlign: "center", fontFamily: DISPLAY, fontWeight: 500, fontSize: 120, letterSpacing: 40, color: "rgba(255,255,255,0.9)", opacity: a, transform: `translateY(${(1 - a) * -40}px)`, textShadow: SHADOW }}>2026</div>
      <div style={{ position: "absolute", top: 900, width: "100%", textAlign: "center", fontFamily: DISPLAY, fontWeight: 700, fontSize: 230, color: GOLD, opacity: b, transform: `scale(${interpolate(b, [0, 1], [1.6, 1])})`, textShadow: `0 0 40px rgba(244,196,90,0.5), ${SHADOW}` }}>19 MAY</div>
    </AbsoluteFill>
  );
};

/** Joylashuv belgisi (pin) + radar to'lqinlari */
export const LocationPin: React.FC<{ dur: number; place: string; city: string }> = ({ dur, place, city }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const op = useInOut(dur);
  const drop = spring({ frame, fps, config: { damping: 10, stiffness: 160 } });
  const ts = spring({ frame: frame - 8, fps, config: { damping: 15 } });
  return (
    <AbsoluteFill style={{ opacity: op, background: "radial-gradient(circle at 50% 46%, rgba(0,0,0,0.0), rgba(0,0,0,0.55) 70%)" }}>
      {[0, 1, 2].map((i) => {
        const k = ((frame + i * 12) % 36) / 36;
        return <div key={i} style={{ position: "absolute", left: 540 - 200 * k, top: 820 - 70 * k, width: 400 * k, height: 140 * k, borderRadius: "50%", border: `4px solid rgba(244,196,90,${1 - k})` }} />;
      })}
      <svg width={120} height={170} viewBox="0 0 60 85" style={{ position: "absolute", left: 480, top: 640 - (1 - drop) * 300, filter: "drop-shadow(0 10px 20px rgba(0,0,0,0.7))" }}>
        <path d="M30 2 C14 2 2 14 2 30 C2 52 30 82 30 82 C30 82 58 52 58 30 C58 14 46 2 30 2 Z" fill={GOLD} />
        <circle cx={30} cy={29} r={10} fill="#1a1a1a" />
      </svg>
      <div style={{ position: "absolute", top: 900, width: "100%", textAlign: "center", opacity: ts, transform: `translateY(${(1 - ts) * 40}px)` }}>
        <div style={{ fontFamily: DISPLAY, fontWeight: 700, fontSize: 150, color: "#fff", letterSpacing: 6, textShadow: SHADOW }}>{place}</div>
        <div style={{ fontFamily: DISPLAY, fontWeight: 500, fontSize: 58, letterSpacing: 18, color: GOLD, textShadow: SHADOW }}>{city}</div>
      </div>
    </AbsoluteFill>
  );
};

/** Yakuniy kadr */
export const EndCard: React.FC<{ dur: number }> = ({ dur }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const a = spring({ frame, fps, config: { damping: 18 } });
  const b = spring({ frame: frame - 8, fps, config: { damping: 18 } });
  const fadeOut = interpolate(frame, [dur - 14, dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const bg = interpolate(frame, [0, 16], [0, 0.72], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: `rgba(0,0,0,${bg})`, opacity: fadeOut }}>
      <div style={{ position: "absolute", top: 820, width: "100%", textAlign: "center", fontFamily: DISPLAY, fontWeight: 700, fontSize: 210, letterSpacing: 30 * a, color: "#fff", opacity: a, textShadow: SHADOW }}>ZOHID</div>
      <div style={{ position: "absolute", top: 1080, left: 340, right: 340, height: 3, background: GOLD, transform: `scaleX(${b})` }} />
      <div style={{ position: "absolute", top: 1110, width: "100%", textAlign: "center", fontFamily: DISPLAY, fontWeight: 500, fontSize: 52, letterSpacing: 10, color: GOLD, opacity: b }}>«UMMON» GURUHI ASOSCHISI</div>
    </AbsoluteFill>
  );
};
