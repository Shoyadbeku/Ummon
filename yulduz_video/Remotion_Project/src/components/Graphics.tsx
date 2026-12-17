import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import { GOLD, INK, sans, serif } from "../theme";
import { MediaLayer } from "./Media";
import mapData from "../data/map_central_asia.json";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

const Bg: React.FC<{ bg?: string; bgFrom?: number; bgType?: "clip" | "photo"; durationFrames: number }> = ({ bg, bgFrom, bgType, durationFrames }) =>
  bg ? <AbsoluteFill style={{ filter: "blur(3px)" }}><MediaLayer kind={bgType ?? "clip"} src={bg} from={bgFrom} durationFrames={durationFrames} move="in" dim={0.62} /></AbsoluteFill>
     : <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 40%, #2a2232 0%, ${INK} 70%)` }} />;

export const TitleCard: React.FC<{ kicker?: string; title: string; sub?: string; bg?: string; bgFrom?: number; bgType?: "clip" | "photo"; durationFrames: number }> = (p) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const k = spring({ frame: f, fps, config: { damping: 200 } });
  const words = p.title.split(" ");
  return (
    <AbsoluteFill>
      <Bg {...p} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column", padding: 160 }}>
        {p.kicker ? <div style={{ fontFamily: sans, fontWeight: 800, color: GOLD, fontSize: 30, letterSpacing: 12, opacity: k, transform: `translateY(${(1 - k) * 20}px)`, marginBottom: 22 }}>{p.kicker}</div> : null}
        <div style={{ height: 3, width: 160 * k, background: GOLD, marginBottom: 30 }} />
        <div style={{ fontFamily: serif, fontWeight: 900, color: "#fff", fontSize: 92, lineHeight: 1.08, textAlign: "center", textShadow: "0 6px 40px rgba(0,0,0,.7)" }}>
          {words.map((w, i) => {
            const s = spring({ frame: f - 6 - i * 3, fps, config: { damping: 16, stiffness: 110 } });
            return <span key={i} style={{ display: "inline-block", opacity: s, transform: `translateY(${(1 - s) * 40}px)`, filter: `blur(${(1 - s) * 8}px)`, marginRight: 22 }}>{w}</span>;
          })}
        </div>
        {p.sub ? <div style={{ fontFamily: sans, fontWeight: 400, color: "rgba(255,255,255,0.8)", fontSize: 34, marginTop: 30, opacity: interpolate(f, [18, 32], [0, 1], clamp), textAlign: "center" }}>{p.sub}</div> : null}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const StatCard: React.FC<{ value: number; prefix?: string; suffix?: string; label: string; sub?: string; bg?: string; bgFrom?: number; bgType?: "clip" | "photo"; durationFrames: number }> = (p) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const prog = interpolate(f, [4, Math.min(45, p.durationFrames * 0.5)], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const v = Math.round(p.value * prog);
  const s = spring({ frame: f, fps, config: { damping: 200 } });
  const big = p.value >= 1000 ? v.toLocaleString("en-US").replace(/,/g, " ") : String(v);
  return (
    <AbsoluteFill>
      <Bg {...p} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column" }}>
        <div style={{ fontFamily: serif, fontWeight: 900, fontSize: 230, color: GOLD, lineHeight: 1, transform: `scale(${0.9 + 0.1 * s})`, textShadow: "0 10px 60px rgba(232,184,74,.35)" }}>
          {p.prefix ?? ""}{big}<span style={{ fontSize: 90, color: "#fff", marginLeft: 18 }}>{p.suffix ?? ""}</span>
        </div>
        <div style={{ height: 3, width: 220 * s, background: "rgba(255,255,255,.6)", margin: "26px 0" }} />
        <div style={{ fontFamily: sans, fontWeight: 800, fontSize: 44, color: "#fff", letterSpacing: 2, textAlign: "center", maxWidth: 1400, opacity: s }}>{p.label}</div>
        {p.sub ? <div style={{ fontFamily: sans, fontSize: 30, color: "rgba(255,255,255,.7)", marginTop: 14, opacity: interpolate(f, [15, 30], [0, 1], clamp) }}>{p.sub}</div> : null}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

type Pin = { name: string; lon: number; lat: number; main?: boolean };
const md = mapData as unknown as Record<string, { name: string; d: string }> & { _proj: { lon0: number; lon1: number; lat0: number; lat1: number; klat: number } };
const proj = (lon: number, lat: number) => {
  const { lon0, lon1, lat0, lat1, klat } = md._proj; const W = 1920, H = 1080;
  const k = Math.cos((klat * Math.PI) / 180); const s = Math.min(W / ((lon1 - lon0) * k), H / (lat1 - lat0));
  const ox = (W - (lon1 - lon0) * k * s) / 2, oy = (H - (lat1 - lat0) * s) / 2;
  return [ox + (lon - lon0) * k * s, oy + (lat1 - lat) * s];
};

export const MapScene: React.FC<{ pins: Pin[]; caption?: string; durationFrames: number }> = ({ pins, caption, durationFrames }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const main = pins.find((p) => p.main) ?? pins[0];
  const [mx, my] = proj(main.lon, main.lat);
  const zoom = interpolate(f, [0, durationFrames], [1.0, 1.9], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const draw = interpolate(f, [0, 40], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 50%, #1b2230 0%, #07080c 75%)` }}>
      <AbsoluteFill style={{ transform: `scale(${zoom})`, transformOrigin: `${(mx / 1920) * 100}% ${(my / 1080) * 100}%` }}>
        <svg width={1920} height={1080} viewBox="0 0 1920 1080">
          {Object.entries(md).filter(([k]) => k !== "_proj").map(([k, v]) => (
            <path key={k} d={(v as { d: string }).d} fill={k === "UZB" ? "rgba(232,184,74,0.16)" : "rgba(255,255,255,0.04)"} stroke={k === "UZB" ? GOLD : "rgba(255,255,255,0.25)"}
              strokeWidth={k === "UZB" ? 2.2 / zoom : 1 / zoom} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
          ))}
          {pins.map((p, i) => {
            const [x, y] = proj(p.lon, p.lat); const s = spring({ frame: f - 30 - i * 8, fps, config: { damping: 12 } });
            const pulse = (f % 45) / 45;
            return (
              <g key={i} opacity={s}>
                {p.main ? <circle cx={x} cy={y} r={(8 + pulse * 30) / zoom} fill="none" stroke={GOLD} strokeWidth={2 / zoom} opacity={1 - pulse} /> : null}
                <circle cx={x} cy={y} r={(p.main ? 8 : 5) / zoom} fill={p.main ? GOLD : "#fff"} />
                <text x={x + 14 / zoom} y={y - 10 / zoom} fill="#fff" fontFamily={sans} fontWeight={p.main ? 800 : 600} fontSize={(p.main ? 30 : 22) / zoom}>{p.name}</text>
              </g>
            );
          })}
        </svg>
      </AbsoluteFill>
      {caption ? <div style={{ position: "absolute", left: 96, top: 120, fontFamily: sans, fontWeight: 800, letterSpacing: 6, color: GOLD, fontSize: 26, opacity: draw }}>{caption}</div> : null}
      <div style={{ position: "absolute", right: 56, bottom: 30, fontFamily: sans, fontSize: 16, color: "rgba(255,255,255,.45)" }}>Xarita: Natural Earth (public domain)</div>
    </AbsoluteFill>
  );
};

export const QuoteCard: React.FC<{ text: string; who?: string; bg?: string; bgFrom?: number; bgType?: "clip" | "photo"; durationFrames: number }> = (p) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const s = spring({ frame: f, fps, config: { damping: 200 } });
  const chars = Math.floor(interpolate(f, [6, Math.min(p.durationFrames * 0.6, 70)], [0, p.text.length], clamp));
  return (
    <AbsoluteFill>
      <Bg {...p} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column", padding: 200 }}>
        <div style={{ fontFamily: serif, fontSize: 200, color: GOLD, lineHeight: 0.6, opacity: s }}>“</div>
        <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 64, color: "#fff", textAlign: "center", lineHeight: 1.25 }}>
          {p.text.slice(0, chars)}<span style={{ opacity: 0 }}>{p.text.slice(chars)}</span>
        </div>
        {p.who ? <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 28, color: GOLD, letterSpacing: 4, marginTop: 30, opacity: interpolate(f, [30, 45], [0, 1], clamp) }}>— {p.who}</div> : null}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const SplitView: React.FC<{ items: { src: string; from?: number; kind: "clip" | "photo"; caption?: string; source?: string }[]; durationFrames: number }> = ({ items, durationFrames }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const n = items.length; const gap = 14; const w = (1920 - gap * (n + 1)) / n;
  return (
    <AbsoluteFill style={{ background: INK }}>
      {items.map((it, i) => {
        const s = spring({ frame: f - i * 6, fps, config: { damping: 200 } });
        return (
          <div key={i} style={{ position: "absolute", top: 90, height: 900, left: gap + i * (w + gap), width: w, overflow: "hidden", borderRadius: 6, opacity: s, transform: `translateY(${(1 - s) * 40}px)` }}>
            <MediaLayer kind={it.kind} src={it.src} from={it.from} durationFrames={durationFrames} move="in" />
            {it.caption ? <div style={{ position: "absolute", bottom: 150, left: 0, right: 0, textAlign: "center", fontFamily: sans, fontWeight: 800, fontSize: 30, color: "#fff", textShadow: "0 2px 12px #000" }}>{it.caption}</div> : null}
            {it.source ? <div style={{ position: "absolute", top: 14, left: 14, fontFamily: sans, fontWeight: 600, fontSize: 17, color: "#fff", background: "rgba(0,0,0,.5)", padding: "4px 10px", borderRadius: 4 }}>{it.source}</div> : null}
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

export const TimelineView: React.FC<{ items: { year: string; text: string }[]; highlight?: number; durationFrames: number }> = ({ items, highlight }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const line = interpolate(f, [0, 30], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const n = items.length; const x0 = 200, x1 = 1720;
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 45%, #241d2c 0%, ${INK} 75%)` }}>
      <div style={{ position: "absolute", left: x0, top: 520, height: 3, width: (x1 - x0) * line, background: "rgba(255,255,255,.35)" }} />
      {items.map((it, i) => {
        const x = n === 1 ? (x0 + x1) / 2 : x0 + ((x1 - x0) * i) / (n - 1);
        const s = spring({ frame: f - 12 - i * 10, fps, config: { damping: 14 } });
        const hl = highlight === i;
        return (
          <div key={i} style={{ position: "absolute", left: x - 160, width: 320, top: i % 2 ? 560 : 300, textAlign: "center", opacity: s, transform: `translateY(${(1 - s) * (i % 2 ? 30 : -30)}px)` }}>
            {i % 2 ? null : <div style={{ height: 160 }} />}
            <div style={{ fontFamily: serif, fontWeight: 900, fontSize: hl ? 76 : 58, color: hl ? GOLD : "#fff" }}>{it.year}</div>
            <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 26, color: "rgba(255,255,255,.85)", marginTop: 8 }}>{it.text}</div>
            <div style={{ position: "absolute", left: 150, top: i % 2 ? -48 : 212, width: 20, height: 20, borderRadius: 10, background: hl ? GOLD : "#fff", transform: `scale(${s})` }} />
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

export const Credits: React.FC<{ lines: string[]; durationFrames: number }> = ({ lines, durationFrames }) => {
  const f = useCurrentFrame();
  const total = lines.length * 52 + 1080;
  const y = interpolate(f, [0, durationFrames], [1000, 1000 - Math.max(0, total - 900)], clamp);
  return (
    <AbsoluteFill style={{ background: INK }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: y, textAlign: "center" }}>
        <div style={{ fontFamily: sans, fontWeight: 800, letterSpacing: 10, color: GOLD, fontSize: 34, marginBottom: 40 }}>VIDEO MANBALARI · FOOTAGE SOURCES</div>
        {lines.map((l, i) => (
          <div key={i} style={{ fontFamily: sans, fontSize: l.startsWith("#") ? 30 : 26, fontWeight: l.startsWith("#") ? 800 : 400, color: l.startsWith("#") ? "#fff" : "rgba(255,255,255,.78)", lineHeight: "52px", marginTop: l.startsWith("#") ? 26 : 0 }}>{l.replace(/^#\s*/, "")}</div>
        ))}
      </div>
    </AbsoluteFill>
  );
};
