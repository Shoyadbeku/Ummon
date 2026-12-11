import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, random, staticFile, useCurrentFrame } from "remotion";
import shotsJson from "./shots.json";
import { Shot, ShotData } from "./Shot";
import { FPS, TOTAL_FRAMES, f } from "./timing";
import { GOLD, OCEAN, SERIF } from "./fonts";
import {
  AgeFlip,
  BigWord,
  ComputerCard,
  Counter,
  DateStack,
  DayNight,
  ECG,
  EndCard,
  Glitch,
  Kinetic,
  LocationPin,
  Notebook,
  Quote,
  StrikeList,
  TrackList,
  UmmonLogo,
  YearRoll,
} from "./Graphics";

const shots = shotsJson as ShotData[];

/** s soniyadan e soniyagacha ko'rinadigan grafik qatlam */
const G: React.FC<{ s: number; e: number; children: (dur: number) => React.ReactNode }> = ({ s, e, children }) => {
  const dur = f(e) - f(s);
  return (
    <Sequence from={f(s)} durationInFrames={dur} layout="absolute-fill">
      {children(dur)}
    </Sequence>
  );
};

/** Ovoz effekti */
const Sfx: React.FC<{ id: string; at: number; vol?: number; len?: number }> = ({ id, at, vol = 0.5, len }) => (
  <Sequence from={Math.max(0, f(at))} durationInFrames={len ? f(len) : undefined} layout="none">
    <Audio src={staticFile(`audio/sfx_${id}.mp3`)} volume={vol} />
  </Sequence>
);

/** Oq/rangli chaqnash */
const Flash: React.FC<{ at: number; color?: string; peak?: number; len?: number }> = ({ at, color = "#fff", peak = 0.85, len = 10 }) => {
  const frame = useCurrentFrame();
  const o = interpolate(frame, [f(at), f(at) + 1, f(at) + len], [0, peak, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  if (o <= 0.001) return null;
  return <AbsoluteFill style={{ background: color, opacity: o, mixBlendMode: color === "#fff" ? "screen" : "normal" }} />;
};

/** Plyonka donadorligi */
const Grain: React.FC = () => {
  const frame = useCurrentFrame();
  const seed = Math.floor(random(`grain${frame}`) * 1000);
  return (
    <AbsoluteFill style={{ opacity: 0.09, mixBlendMode: "overlay", pointerEvents: "none" }}>
      <svg width="100%" height="100%">
        <filter id={`n${frame}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={seed} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#n${frame})`} />
      </svg>
    </AbsoluteFill>
  );
};

const Progress: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <div style={{ position: "absolute", top: 0, left: 0, height: 6, width: `${(frame / TOTAL_FRAMES) * 100}%`, background: `linear-gradient(90deg, ${GOLD}, #fff)`, opacity: 0.85 }} />
  );
};

/** Musiqa balandligi (ovozni bosmaydi) */
const musicVol = (fr: number) => {
  const t = fr / FPS;
  return interpolate(
    t,
    [0, 0.6, 52.6, 54.9, 55.6, 60.8, 62.4, 74.5, 76, 78, 86, 89.4, 90.2, 91],
    [0, 0.22, 0.2, 0.2, 0.06, 0.06, 0.18, 0.2, 0.32, 0.28, 0.28, 0.35, 0.3, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
};

export const ZohidUmmon: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      {/* ===== VIDEO ===== */}
      {shots.map((s) => {
        const dur = f(s.e) - f(s.t);
        return (
          <Sequence key={s.id} from={f(s.t)} durationInFrames={dur} layout="absolute-fill">
            <Shot shot={s} durationInFrames={dur} />
          </Sequence>
        );
      })}

      {/* Doimiy qatlamlar: vinyetka va pastki gradient */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 45%, rgba(0,0,0,0.55) 100%)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.35) 0%, rgba(0,0,0,0) 14%, rgba(0,0,0,0) 72%, rgba(0,0,0,0.45) 100%)" }} />

      {/* ===== MATN VA GRAFIKA ===== */}
      <G s={0.05} e={1.88}>
        {(d) => (
          <Kinetic
            dur={d}
            y={1150}
            lines={[
              { text: "U SAN’ATKORLAR", size: 104 },
              { text: "OILASIDA", size: 104 },
              { text: "TUG‘ILMAGAN", size: 150, color: GOLD },
            ]}
          />
        )}
      </G>
      <G s={1.95} e={4.5}>
        {(d) => <Kinetic dur={d} lines={[{ text: "OTASI OILANI", size: 96 }, { text: "TASHLAB KETGAN", size: 112, color: "#FF5A5A", delay: 8 }]} />}
      </G>
      <G s={4.56} e={6.2}>
        {(d) => <Kinetic dur={d} lines={[{ text: "ONASINING", size: 92 }, { text: "YOLG‘IZ O‘G‘LI", size: 128, color: GOLD }]} />}
      </G>
      <G s={6.25} e={8.85}>
        {(d) => (
          <StrikeList
            dur={d}
            items={[
              { text: "PRODYUSER", at: f(6.84 - 6.25), strikeAt: f(7.45 - 6.25) },
              { text: "TANISH-BILISH", at: f(7.52 - 6.25), strikeAt: f(8.3 - 6.25) },
            ]}
          />
        )}
      </G>
      <G s={8.9} e={11.25}>
        {(d) => <BigWord dur={d} kicker="BOR-YO‘G‘I BITTA NARSASI BOR EDI" kickerAt={0} wordAt={f(10.78 - 8.9)} word="ISTE’DOD" size={210} y={1060} />}
      </G>
      <G s={11.25} e={14.0}>
        {(d) => <AgeFlip dur={d} secondAt={f(11.88 - 11.25)} />}
      </G>
      <G s={14.0} e={16.3}>
        {(d) => <Notebook dur={d} lines={["Qoralamalar...", "yangi qo‘shiq ♪", "she’r — 1-bandi"]} />}
      </G>
      <G s={16.3} e={19.0}>
        {(d) => <ComputerCard dur={d} />}
      </G>
      <G s={19.0} e={21.55}>
        {(d) => <DayNight dur={d} nightAt={f(20.04 - 19.0)} />}
      </G>
      <G s={21.6} e={23.75}>
        {(d) => <YearRoll dur={d} year={2007} fromYear={2001} />}
      </G>
      <G s={23.8} e={25.95}>
        {(d) => (
          <Kinetic
            dur={d}
            lines={[
              { text: "BOLALIKDAGI DO‘STI", size: 86 },
              { text: "JASUR UCHUN", size: 124, color: GOLD, delay: f(24.72 - 23.8) - 6 },
              { text: "qo‘shiq yozadi", size: 64, font: SERIF, weight: 600, delay: f(25.2 - 23.8) },
            ]}
          />
        )}
      </G>
      <G s={25.98} e={28.08}>
        {(d) => <UmmonLogo dur={d} sub="SHU QO‘SHIQDAN TUG‘ILDI" />}
      </G>
      <G s={28.1} e={29.45}>
        {(d) => <Kinetic dur={d} lines={[{ text: "GURUHNI", size: 96 }, { text: "ZOHID TUZGAN", size: 130, color: GOLD }]} />}
      </G>
      <G s={29.45} e={33.72}>
        {(d) => (
          <TrackList
            dur={d}
            items={[
              { title: "SOKIN TUN", at: 0 },
              { title: "SEVAVERAMAN", at: f(30.9 - 29.45) },
              { title: "QANDAY UNUTDING", at: f(32.46 - 29.45) },
            ]}
          />
        )}
      </G>
      <G s={33.75} e={36.35}>
        {(d) => <Kinetic dur={d} lines={[{ text: "BUTUN BIR", size: 100 }, { text: "AVLOD", size: 180, color: GOLD }, { text: "sevib tinglagan qo‘shiqlar", size: 60, font: SERIF, weight: 600, delay: 24 }]} />}
      </G>
      <G s={36.4} e={37.58}>
        {(d) => <Kinetic dur={d} lines={[{ text: "ORTIDA —", size: 84 }, { text: "ZOHIDNING QALAMI", size: 112, color: GOLD }]} />}
      </G>
      <G s={37.6} e={39.48}>
        {(d) => <Kinetic dur={d} lines={[{ text: "U FAQAT O‘ZI UCHUN", size: 92 }, { text: "YOZMAGAN", size: 140, color: GOLD }]} />}
      </G>
      <G s={39.52} e={41.72}>
        {(d) => (
          <Kinetic
            dur={d}
            lines={[
              { text: "UNING QO‘SHIQLARINI", size: 74 },
              { text: "LOLA HAM", size: 150, color: GOLD, delay: f(40.64 - 39.52) - 6 },
              { text: "KUYLAGAN", size: 100, delay: f(41.0 - 39.52) },
            ]}
          />
        )}
      </G>
      <G s={41.76} e={44.28}>
        {(d) => <Counter dur={d} from={0} to={500} suffix="+" startAt={4} endAt={f(43.0 - 41.76)} prefixLabel="REPERTUARIDA" label="QO‘SHIQ" />}
      </G>
      <G s={44.32} e={46.58}>
        {(d) => <Kinetic dur={d} lines={[{ text: "BIR AVLODNING", size: 92 }, { text: "MUSIQA", size: 150, color: GOLD }, { text: "XAZINASI", size: 150, color: GOLD }]} />}
      </G>
      <G s={46.6} e={48.25}>
        {(d) => <YearRoll dur={d} year={2018} fromYear={2010} />}
      </G>
      <G s={48.28} e={50.28}>
        {(d) => <Kinetic dur={d} lines={[{ text: "ZOHID", size: 150, color: GOLD }, { text: "GURUHNI TARK ETADI", size: 92 }]} />}
      </G>
      <G s={50.3} e={52.68}>
        {(d) => <Kinetic dur={d} lines={[{ text: "U YAKKA IJOD", size: 120 }, { text: "qilishni xohlagan edi", size: 68, font: SERIF, weight: 600, delay: 14 }]} />}
      </G>
      <G s={52.72} e={54.92}>
        {(d) => <Glitch dur={d} text="2022" size={250} y={1050} sub="" />}
      </G>
      <G s={54.15} e={54.92}>
        {(d) => <Kinetic dur={d} y={1250} band={false} lines={[{ text: "SENTYABR", size: 90, tracking: 14 }]} />}
      </G>
      <G s={54.96} e={56.38}>
        {(d) => (
          <>
            <Glitch dur={d} text="AVTOHALOKAT" size={140} y={1180} />
            <Kinetic dur={d} y={1060} band={false} lines={[{ text: "DAHSHATLI", size: 80, tracking: 12 }]} />
          </>
        )}
      </G>
      <G s={56.38} e={57.98}>
        {(d) => <ECG dur={d} />}
      </G>
      <G s={58.0} e={60.88}>
        {(d) => <Kinetic dur={d} lines={[{ text: "SHIFOKORLAR", size: 104 }, { text: "u qanday bo‘lishini", size: 62, font: SERIF, weight: 600, delay: 10 }, { text: "ANIQ AYTA OLMASDI", size: 96, delay: 30 }]} />}
      </G>
      <G s={60.9} e={62.42}>
        {(d) => <Kinetic dur={d} lines={[{ text: "LEKIN ZOHID", size: 100 }, { text: "KO‘ZINI OCHDI", size: 136, color: GOLD, delay: f(61.76 - 60.9) - 4 }]} />}
      </G>
      <G s={62.45} e={64.62}>
        {(d) => <Kinetic dur={d} lines={[{ text: "U HAMON", size: 84 }, { text: "ERKIN YURA OLMAYDI", size: 100 }]} />}
      </G>
      <G s={64.66} e={67.05}>
        {(d) => <Kinetic dur={d} lines={[{ text: "QO‘LLARINI AVVALGIDEK", size: 80 }, { text: "HARAKATLANTIRA", size: 104 }, { text: "OLMAYDI", size: 104 }]} />}
      </G>
      <G s={67.08} e={69.42}>
        {(d) => (
          <Kinetic
            dur={d}
            lines={[
              { text: "RAFIQASI", size: 84 },
              { text: "KAMOLA ♥", size: 150, color: GOLD, delay: f(67.66 - 67.08) },
              { text: "har bir mashg‘ulotda yonida", size: 60, font: SERIF, weight: 600, delay: 30 },
            ]}
          />
        )}
      </G>
      <G s={69.46} e={71.22}>
        {(d) => <Kinetic dur={d} lines={[{ text: "ZOHID ESA", size: 96 }, { text: "YANA YOZYAPTI", size: 136, color: GOLD }]} />}
      </G>
      <G s={71.25} e={74.55}>
        {(d) => (
          <Quote
            dur={d}
            author="ZOHID"
            words={[
              { w: "Hozir", at: f(71.28 - 71.25) },
              { w: "yangi", at: f(71.84 - 71.25) },
              { w: "matnlar", at: f(72.02 - 71.25) },
              { w: "yozishga", at: f(72.34 - 71.25) },
              { w: "harakat", at: f(72.7 - 71.25) },
              { w: "qilyapman", at: f(73.06 - 71.25) },
            ]}
          />
        )}
      </G>
      <G s={74.6} e={76.58}>
        {(d) => <DateStack dur={d} dayAt={f(75.64 - 74.6)} />}
      </G>
      <G s={76.6} e={78.03}>
        {(d) => <LocationPin dur={d} place="HUMO ARENA" city="TOSHKENT" />}
      </G>
      <G s={78.06} e={81.48}>
        {(d) => (
          <Kinetic
            dur={d}
            lines={[
              { text: "BIR PAYTLAR «UMMON»NI TUZGAN YIGIT", size: 56, font: SERIF, weight: 600 },
              { text: "TO‘LA ZAL QARSHISIDA", size: 96, delay: 22 },
              { text: "O‘TIRGAN HOLDA KUYLADI", size: 92, color: GOLD, delay: f(80.2 - 78.06) },
            ]}
          />
        )}
      </G>
      <G s={81.52} e={84.42}>
        {(d) => <Kinetic dur={d} lines={[{ text: "MINGLAB", size: 170, color: GOLD }, { text: "ODAM", size: 120 }, { text: "so‘zma-so‘z jo‘r bo‘lib aytdi", size: 62, font: SERIF, weight: 600, delay: 34 }]} />}
      </G>
      <G s={84.48} e={86.28}>
        {(d) => <Kinetic dur={d} lines={[{ text: "TAQDIR UNDAN", size: 92 }, { text: "KO‘P NARSANI", size: 120 }, { text: "TORTIB OLDI", size: 120, color: "#FF5A5A" }]} />}
      </G>
      <G s={86.32} e={89.45}>
        {(d) => <BigWord dur={d} kicker="LEKIN ENG KATTA BOYLIGI —" kickerAt={0} wordAt={f(88.08 - 86.32)} word="ISTE’DODI" size={180} y={980} />}
      </G>
      <G s={88.4} e={89.45}>
        {(d) => <Kinetic dur={d} y={1200} band={false} lines={[{ text: "O‘Z JOYIDA QOLDI", size: 84, tracking: 4 }]} />}
      </G>
      <G s={89.45} e={91.0}>
        {(d) => <EndCard dur={d} />}
      </G>

      {/* Chaqnashlar */}
      <Flash at={0} peak={1} len={9} />
      <Flash at={10.78} color="#fff" peak={0.6} len={8} />
      <Flash at={25.95} color={OCEAN} peak={0.35} len={10} />
      <Flash at={54.96} color="#ff1a1a" peak={0.55} len={7} />
      <Flash at={61.76} color="#fff" peak={0.7} len={18} />
      <Flash at={88.08} color="#fff" peak={0.5} len={12} />

      <Grain />
      <Progress />

      {/* ===== AUDIO ===== */}
      <Audio src={staticFile("audio/voice_clean.wav")} volume={1} />
      <Audio src={staticFile("audio/music_bed.wav")} volume={musicVol} />
      <Sequence from={f(77.6)} durationInFrames={f(8)} layout="none">
        <Audio
          src={staticFile("audio/arena_crowd.wav")}
          volume={(fr) => interpolate(fr, [0, 20, f(6.2), f(8)], [0, 0.32, 0.32, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}
        />
      </Sequence>

      <Sfx id="788" at={0} vol={0.55} />
      <Sfx id="1492" at={1.82} vol={0.25} />
      <Sfx id="1490" at={6.12} vol={0.22} />
      <Sfx id="2350" at={10.6} vol={0.3} />
      <Sfx id="772" at={10.74} vol={0.35} />
      <Sfx id="1492" at={11.18} vol={0.2} />
      <Sfx id="1490" at={16.2} vol={0.2} />
      <Sfx id="1088" at={21.4} vol={0.25} />
      <Sfx id="1486" at={25.85} vol={0.3} />
      <Sfx id="1492" at={29.4} vol={0.14} />
      <Sfx id="1492" at={30.82} vol={0.14} />
      <Sfx id="1492" at={32.38} vol={0.14} />
      <Sfx id="772" at={42.95} vol={0.3} />
      <Sfx id="1490" at={46.48} vol={0.22} />
      <Sfx id="2951" at={52.62} vol={0.3} />
      <Sfx id="2908" at={54.9} vol={0.45} />
      <Sfx id="1457" at={54.92} vol={0.18} len={1.2} />
      <Sfx id="498" at={56.3} vol={0.4} />
      <Sfx id="494" at={57.2} vol={0.22} len={3.6} />
      <Sfx id="790" at={59.3} vol={0.28} len={2.6} />
      <Sfx id="1143" at={74.45} vol={0.35} />
      <Sfx id="2908" at={88.0} vol={0.3} />
      <Sfx id="1143" at={89.4} vol={0.3} />
    </AbsoluteFill>
  );
};
