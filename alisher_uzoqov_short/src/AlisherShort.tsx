import React from 'react';
import {AbsoluteFill, Audio, Img, interpolate, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {Clip} from './components/Clip';
import {Flash, Glitch, Grade, Grain, LightLeak, PunchIn, Shake, VHS, Vignette, WhipIn} from './components/fx';
import {Counter, FactBadge, IconBall, IconEyeOff, IconFilm, IconMic, Pill, Slam, Stamp, StaggerText} from './components/type';
import {FlightMap, UzbekMap} from './components/MapGraphic';
import {BODY, C, HEAD} from './components/theme';
import {Fonts} from './components/fonts';

/* Scene boundaries in frames (30 fps), cut on the voice-over timing. */
export const SC = {
  hook: [0, 107],
  myst: [107, 177],
  f1: [177, 332],
  fam: [332, 482],
  f2: [482, 643],
  f3: [643, 811],
  f4a: [811, 939],
  f4b: [939, 1046],
  f5: [1046, 1241],
  f6: [1241, 1446],
  f7: [1446, 1617],
  hk: [1617, 1710],
  cta: [1710, 1882],
} as const;
export const TOTAL_FRAMES = 1882;

const Seq: React.FC<{r: readonly [number, number]; children: React.ReactNode; name?: string}> = ({r, children, name}) => (
  <Sequence from={r[0]} durationInFrames={r[1] - r[0]} name={name}>
    {children}
  </Sequence>
);

const Center: React.FC<{top: number; children: React.ReactNode}> = ({top, children}) => (
  <div style={{position: 'absolute', top, left: 0, width: '100%', display: 'flex', justifyContent: 'center'}}>{children}</div>
);

const Look: React.FC<{warm?: boolean; vig?: number}> = ({warm, vig}) => (
  <>
    <Grade warm={warm} />
    <Vignette strength={vig} />
  </>
);

/* ---------------- 0. HOOK ---------------- */
const Hook: React.FC = () => {
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Shake at={[31]} amp={22}>
        <Glitch at={[0, 10, 20, 31]} dur={5}>
          <Sequence durationInFrames={10}><PunchIn dur={6} from={1.6}><Clip src="film4" from={0.6} zoom={[1.1, 1.2]} /></PunchIn></Sequence>
          <Sequence from={10} durationInFrames={10}><PunchIn dur={6} from={1.6}><Clip src="hook3" from={1.6} zoom={[1.0, 1.08]} objectPosition="45% 50%" /></PunchIn></Sequence>
          <Sequence from={20} durationInFrames={11}><PunchIn dur={6} from={1.6}><Clip src="hook2" from={1.0} zoom={[1.05, 1.15]} /></PunchIn></Sequence>
          <Sequence from={31}><PunchIn dur={10} from={1.5}><Clip src="hook4" from={1.5} zoom={[1.15, 1.38]} filter="contrast(1.15) brightness(0.9)" /></PunchIn></Sequence>
        </Glitch>
        <Look vig={0.85} />
        <Sequence from={31}>
          <Center top={250}><Slam text="7" at={0} size={640} color={C.gold} out={68} /></Center>
          <Center top={830}><StaggerText text="FAKT" at={6} size={130} color={C.white} spacing={30} out={68} /></Center>
          <Center top={1210}><StaggerText text="ALISHER" at={14} size={190} stagger={1.4} out={70} /></Center>
          <Center top={1385}><StaggerText text="UZOQOV" at={20} size={190} stagger={1.4} color={C.gold} out={70} /></Center>
          <Center top={1600}><StaggerText text="O‘ZBEK KINOSI YULDUZI" at={32} size={44} font={BODY} weight={800} spacing={6} stagger={0.6} out={70} /></Center>
        </Sequence>
      </Shake>
      <Flash at={0} dur={5} />
      <Flash at={10} dur={4} max={0.6} />
      <Flash at={20} dur={4} max={0.6} />
      <Flash at={31} dur={8} />
    </AbsoluteFill>
  );
};

/* ---------------- 1. "Beshinchisi" mystery ---------------- */
const Mystery: React.FC = () => {
  const frame = useCurrentFrame();
  const q = 0.5 + 0.5 * Math.sin(frame / 4);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Glitch at={[0, 36, 52]} dur={5}>
        <Clip src="myst" from={0} zoom={[1.5, 1.75]} filter="brightness(0.55) contrast(1.2)" />
      </Glitch>
      <Vignette strength={0.95} />
      <Center top={430}>
        <div style={{position: 'relative'}}>
          <Slam text="5" at={2} size={760} color={C.red} />
          <div style={{position: 'absolute', right: -150, top: 40, fontFamily: HEAD, fontSize: 300, color: '#fff', opacity: q, textShadow: `0 0 40px ${C.red}`}}>?</div>
        </div>
      </Center>
      <Center top={1340}><Pill text="DEYARLI HECH KIM BILMAYDI" at={14} color="#fff" size={52} /></Center>
      <Flash at={0} dur={6} color={C.red} max={0.5} />
    </AbsoluteFill>
  );
};

/* ---------------- 2. FACT 1: born 25.08.1984 in Tashkent ---------------- */
const Fact1: React.FC = () => {
  const frame = useCurrentFrame();
  const mapOut = interpolate(frame, [64, 74], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{background: '#05070b'}}>
      <Sequence durationInFrames={78}>
        <Clip src="tash2" from={0} zoom={[1.25, 1.4]} filter="blur(6px) brightness(0.35) saturate(1.2)" />
        <AbsoluteFill style={{opacity: mapOut}}>
          <UzbekMap at={0} />
        </AbsoluteFill>
      </Sequence>
      <Sequence from={70}>
        <WhipIn dur={8}>
          <Clip src="tash1" from={1.3} zoom={[1.1, 1.25]} pan={[40, -40]} />
        </WhipIn>
        <Look />
        <LightLeak at={2} dur={30} />
      </Sequence>
      <div style={{position: 'absolute', top: 210, left: 60}}><FactBadge n={1} at={4} /></div>
      <Center top={1330}>
        <Counter from={1900} to={1984} at={30} dur={34} size={330} color={C.gold} />
      </Center>
      <Center top={1640}><Pill text="25-AVGUST · TOSHKENT" at={52} size={52} /></Center>
      <Flash at={0} dur={6} max={0.7} />
      <Flash at={70} dur={5} max={0.5} />
    </AbsoluteFill>
  );
};

/* ---------------- 3. Family tree ---------------- */
const Node: React.FC<{at: number; top: number; img?: string; initials?: string; name: string; role: string; color?: string; sepia?: boolean}> = ({at, top, img, initials, name, role, color = C.gold, sepia}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const sp = spring({frame: frame - at, fps, config: {damping: 13, stiffness: 150}});
  if (frame < at) return null;
  return (
    <div style={{position: 'absolute', top, left: 0, width: '100%', display: 'flex', alignItems: 'center', gap: 40, paddingLeft: 90, opacity: Math.min(1, sp * 1.5), transform: `translateX(${(1 - sp) * 120}px)`}}>
      <div style={{width: 300, height: 300, borderRadius: '50%', overflow: 'hidden', border: `8px solid ${color}`, boxShadow: `0 0 60px ${color}66`, flexShrink: 0, transform: `scale(${0.6 + 0.4 * sp})`, background: '#1a1d26', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        {img ? (
          <Img src={staticFile(img)} style={{width: '100%', height: '100%', objectFit: 'cover', filter: sepia ? 'sepia(0.75) contrast(1.1) saturate(0.8)' : undefined, transform: `scale(${1.15 - 0.1 * sp})`}} />
        ) : (
          <svg width="220" height="220" viewBox="0 0 24 24" fill="rgba(255,255,255,0.55)"><circle cx="12" cy="8" r="4.2" /><path d="M3.5 21c.8-4.6 4.3-7 8.5-7s7.7 2.4 8.5 7z" /></svg>
        )}
        {initials ? null : null}
      </div>
      <div>
        <div style={{fontFamily: HEAD, fontSize: 92, color: '#fff', lineHeight: 0.95, letterSpacing: 2}}>{name}</div>
        <div style={{fontFamily: BODY, fontWeight: 700, fontSize: 38, color, marginTop: 10}}>{role}</div>
      </div>
    </div>
  );
};
const Line: React.FC<{at: number; y1: number; y2: number}> = ({at, y1, y2}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame - at, [0, 14], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
  return <div style={{position: 'absolute', left: 236, top: y1, width: 8, height: (y2 - y1) * p, background: `linear-gradient(${C.gold}, ${C.gold}55)`, borderRadius: 4, boxShadow: `0 0 20px ${C.gold}`}} />;
};
const Family: React.FC = () => (
  <AbsoluteFill style={{background: '#06070a'}}>
    <Clip src="alport" from={0} zoom={[1.3, 1.45]} filter="blur(18px) brightness(0.28)" />
    <AbsoluteFill style={{background: 'radial-gradient(circle at 30% 40%, rgba(255,200,61,0.10), transparent 60%)'}} />
    <Center top={190}><div style={{fontFamily: BODY, fontWeight: 800, fontSize: 40, color: 'rgba(255,255,255,0.7)', letterSpacing: 14}}>SAN’ATKORLAR SULOLASI</div></Center>
    <Node at={6} top={320} img="img/mamur.jpg" name="MA’MURJON UZOQOV" role="Bobosi · Xalq xonandasi" sepia />
    <Line at={60} y1={630} y2={800} />
    <Node at={70} top={800} name="MUHAMMADJON UZOQOV" role="Otasi · Xonanda va aktyor" color={C.cyan} />
    <Line at={100} y1={1110} y2={1280} />
    <Node at={108} top={1280} img="img/alisher.jpg" name="ALISHER" role="Nevarasi" color={C.red} />
    <LightLeak at={0} dur={40} />
    <Flash at={0} dur={6} max={0.5} />
  </AbsoluteFill>
);

/* ---------------- 4. FACT 2: on screen as a baby (home video) ---------------- */
const Fact2: React.FC = () => {
  const frame = useCurrentFrame();
  const z = interpolate(frame, [0, 161], [0.92, 1.08]);
  const blink = Math.floor(frame / 12) % 2 === 0;
  const secs = Math.floor(frame / 30);
  return (
    <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 45%, #2b2218, #07060a 70%)'}}>
      <AbsoluteFill style={{transform: `scale(${z})`}}>
        <div style={{position: 'absolute', left: 70, top: 560, width: 940, height: 760, borderRadius: 60, background: 'linear-gradient(145deg,#3b3530,#14110e)', boxShadow: '0 40px 120px rgba(0,0,0,0.8), inset 0 2px 0 rgba(255,255,255,0.08)'}}>
          <div style={{position: 'absolute', left: 50, top: 50, width: 840, height: 580, borderRadius: 50, overflow: 'hidden', background: '#000'}}>
            <Clip src="baby" from={1.5} zoom={[1.2, 1.35]} filter="sepia(0.55) saturate(0.9) contrast(1.15) brightness(0.95) blur(0.6px)" />
            <VHS />
            <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,0.8))'}} />
            <div style={{position: 'absolute', top: 26, left: 34, fontFamily: HEAD, fontSize: 54, color: '#fff', letterSpacing: 3, textShadow: '2px 2px 0 #000'}}>▶ PLAY</div>
            <div style={{position: 'absolute', top: 26, right: 34, fontFamily: HEAD, fontSize: 54, color: '#fff', letterSpacing: 3, textShadow: '2px 2px 0 #000', display: 'flex', alignItems: 'center', gap: 12}}>
              <span style={{color: C.red, opacity: blink ? 1 : 0}}>●</span> REC
            </div>
            <div style={{position: 'absolute', bottom: 22, left: 34, fontFamily: HEAD, fontSize: 50, color: '#fff', letterSpacing: 3, textShadow: '2px 2px 0 #000'}}>
              AUG 1984 · 00:00:{String(secs).padStart(2, '0')}
            </div>
          </div>
          <div style={{position: 'absolute', bottom: 34, right: 60, display: 'flex', gap: 26}}>
            {[0, 1].map((i) => (
              <div key={i} style={{width: 56, height: 56, borderRadius: '50%', background: 'radial-gradient(circle at 35% 35%, #777, #222)'}} />
            ))}
          </div>
        </div>
      </AbsoluteFill>
      <div style={{position: 'absolute', top: 210, left: 60}}><FactBadge n={2} at={4} /></div>
      <Center top={1430}><Pill text="EKRANDA — CHAQALOQLIGIDA" at={50} size={50} /></Center>
      <Center top={1540}><Pill text="1984 · UY VIDEOSI" at={70} size={44} color="#fff" /></Center>
      <Flash at={0} dur={6} max={0.6} />
    </AbsoluteFill>
  );
};

/* ---------------- 5. FACT 3: football + songs (split screen) ---------------- */
const Half: React.FC<{top: number; children: React.ReactNode}> = ({top, children}) => (
  <div style={{position: 'absolute', left: 0, top, width: 1080, height: 960, overflow: 'hidden'}}>{children}</div>
);
const Fact3: React.FC = () => {
  const frame = useCurrentFrame();
  const split = interpolate(frame, [0, 12], [0, 1], {extrapolateRight: 'clamp', easing: Easing.out(Easing.exp)});
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <div style={{position: 'absolute', inset: 0, transform: `translateY(${(1 - split) * -960}px)`}}>
        <Half top={0}>
          <Sequence durationInFrames={82}><Clip src="foot1" from={1.2} zoom={[1.0, 1.12]} /></Sequence>
          <Sequence from={82}><Clip src="foot2" from={0} zoom={[1.05, 1.18]} objectPosition="50% 30%" /></Sequence>
          <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.5), transparent 40%)'}} />
        </Half>
      </div>
      <div style={{position: 'absolute', inset: 0, transform: `translateY(${(1 - split) * 960}px)`}}>
        <Half top={960}>
          <Sequence durationInFrames={84}><Clip src="stage1" from={0} zoom={[1.45, 1.55]} panY={[130, 130]} /></Sequence>
          <Sequence from={84}><Clip src="stage2" from={2.4} zoom={[1.45, 1.55]} panY={[130, 130]} /></Sequence>
          <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(0,0,0,0.6), transparent 45%)'}} />
        </Half>
      </div>
      <Grain opacity={0.08} />
      <div style={{position: 'absolute', top: 954, left: 0, width: `${split * 100}%`, height: 12, background: C.gold, boxShadow: `0 0 30px ${C.gold}`}} />
      <div style={{position: 'absolute', top: 190, left: 60}}><FactBadge n={3} at={2} /></div>
      <div style={{position: 'absolute', top: 780, left: 60}}><Pill text="PROFESSIONAL FUTBOL" at={36} icon={<IconBall size={56} />} /></div>
      <div style={{position: 'absolute', top: 1000, left: 60}}><Pill text="QO‘SHIQLAR KUYLAGAN" at={112} color={C.red} textColor="#fff" icon={<IconMic size={56} color="#fff" />} /></div>
      <Flash at={0} dur={6} max={0.6} />
    </AbsoluteFill>
  );
};

/* ---------------- 6a. FACT 4: 50+ films ---------------- */
const TILES = [
  ['film1', 0.2], ['film4', 0.2], ['film6', 1.2], ['film3', 0.5], ['film5', 0.3], ['film7', 1.0],
] as const;
const Fact4a: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const cam = interpolate(frame, [0, 128], [1.0, 1.12]);
  const dim = interpolate(frame, [26, 40], [0, 0.55], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <AbsoluteFill style={{transform: `scale(${cam}) rotate(-4deg)`}}>
        {TILES.map(([src, from], i) => {
          const col = i % 2;
          const row = Math.floor(i / 2);
          const sp = spring({frame: frame - i * 3, fps, config: {damping: 14, stiffness: 160}});
          return (
            <div key={src} style={{position: 'absolute', left: -60 + col * 600, top: -40 + row * 680, width: 580, height: 660, overflow: 'hidden', borderRadius: 18, transform: `scale(${0.4 + 0.6 * sp})`, opacity: Math.min(1, sp * 1.3), border: '4px solid rgba(255,255,255,0.15)'}}>
              <Clip src={src} from={from} zoom={[1.1, 1.2]} />
            </div>
          );
        })}
      </AbsoluteFill>
      <AbsoluteFill style={{background: `rgba(0,0,0,${dim})`}} />
      <Vignette strength={0.9} />
      <div style={{position: 'absolute', top: 190, left: 60}}><FactBadge n={4} at={2} /></div>
      <Center top={640}>
        <div style={{display: 'flex', alignItems: 'flex-start'}}>
          <Counter from={0} to={50} at={30} dur={48} size={520} color={C.gold} />
          <div style={{fontFamily: HEAD, fontSize: 300, color: '#fff', marginTop: 20, opacity: interpolate(frame, [76, 82], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>+</div>
        </div>
      </Center>
      <Center top={1180}><Pill text="FILM VA SPEKTAKL" at={46} size={60} icon={<IconFilm size={64} />} /></Center>
      <Flash at={0} dur={6} max={0.6} />
    </AbsoluteFill>
  );
};

/* ---------------- 6b. doesn't watch own films ---------------- */
const Fact4b: React.FC = () => {
  const frame = useCurrentFrame();
  const eye = interpolate(frame, [14, 30], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const {fps} = useVideoConfig();
  const sp = spring({frame: frame - 6, fps, config: {damping: 12}});
  return (
    <AbsoluteFill>
      <PunchIn dur={8}><Clip src="set1" from={1.5} zoom={[1.15, 1.3]} filter="saturate(0.8)" /></PunchIn>
      <Look vig={0.9} />
      <AbsoluteFill style={{background: 'rgba(0,0,0,0.35)'}} />
      <Center top={1260}>
        <div style={{transform: `scale(${sp})`, background: 'rgba(0,0,0,0.55)', borderRadius: '50%', padding: 50, boxShadow: `0 0 80px ${C.red}55`}}>
          <IconEyeOff size={260} progress={eye} />
        </div>
      </Center>
      <Center top={1000}><Pill text="O‘Z FILMLARINI KO‘RMAYDI" at={18} color={C.red} textColor="#fff" size={56} /></Center>
      <Center top={1120}><Pill text="HATTO PREMYERALARNI HAM" at={58} color="#fff" size={44} /></Center>
      <Flash at={0} dur={5} max={0.5} />
    </AbsoluteFill>
  );
};

/* ---------------- 7. FACT 5: Jaloliddin Manguberdi / Turkey ---------------- */
const Fact5: React.FC = () => {
  const frame = useCurrentFrame();
  const desat = interpolate(frame, [124, 132], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Shake at={[0, 124]} amp={20}>
        <Sequence durationInFrames={30}><PunchIn dur={8}><Clip src="jal5" from={0.3} zoom={[1.15, 1.3]} filter="contrast(1.1)" /></PunchIn></Sequence>
        <Sequence from={30} durationInFrames={32}><WhipIn dur={7}><Clip src="jal2" from={1.0} zoom={[1.2, 1.35]} /></WhipIn></Sequence>
        <Sequence from={62} durationInFrames={64}>
          <Clip src="ist1" from={0} zoom={[1.2, 1.35]} filter="brightness(0.38) blur(3px)" />
          <FlightMap at={4} />
        </Sequence>
        <Sequence from={126} durationInFrames={36}>
          <Clip src="jal4" from={0.6} zoom={[1.2, 1.3]} filter={`grayscale(${desat}) contrast(1.2)`} />
        </Sequence>
        <Sequence from={162}>
          <Clip src="jal1" from={0.5} zoom={[1.2, 1.35]} filter="grayscale(1) contrast(1.2) brightness(0.8)" />
        </Sequence>
        <Look vig={0.9} />
        <Sequence durationInFrames={62}>
          <div style={{position: 'absolute', top: 190, left: 60}}><FactBadge n={5} at={2} color={C.red} /></div>
          <Center top={1300}><StaggerText text="JALOLIDDIN" at={14} size={150} color={C.gold} stagger={1.2} /></Center>
          <Center top={1440}><StaggerText text="MANGUBERDI" at={20} size={150} stagger={1.2} /></Center>
          <Center top={1610}><Pill text="TARIXIY SERIAL" at={30} size={44} color="#fff" /></Center>
        </Sequence>
        <Sequence from={124}>
          <Center top={820}><Stamp text="ISHTIROK ETMAGAN" at={0} size={110} /></Center>
        </Sequence>
      </Shake>
      <Flash at={0} dur={8} color={C.red} max={0.7} />
      <Flash at={62} dur={5} max={0.4} />
      <Flash at={124} dur={5} color={C.red} max={0.5} />
    </AbsoluteFill>
  );
};

/* ---------------- 8. FACT 6: 2013 quit, but came back ---------------- */
const Rewind: React.FC<{children: React.ReactNode}> = ({children}) => {
  const frame = useCurrentFrame();
  const skew = Math.sin(frame * 1.7) * 6;
  return (
    <AbsoluteFill style={{transform: `skewX(${skew}deg) scale(1.06)`, filter: 'contrast(1.3) saturate(1.4)'}}>
      {children}
      <VHS intensity={1.4} />
      <div style={{position: 'absolute', top: 220, right: 70, fontFamily: HEAD, fontSize: 90, color: '#fff', textShadow: '3px 3px 0 #000'}}>◀◀ REW</div>
    </AbsoluteFill>
  );
};
const Fact6: React.FC = () => {
  const frame = useCurrentFrame();
  const burn = interpolate(frame, [40, 66], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Sequence durationInFrames={64}>
        <Clip src="film3" from={0.3} zoom={[1.15, 1.35]} filter="grayscale(1) contrast(1.25) brightness(0.75)" />
        <AbsoluteFill style={{background: `radial-gradient(circle at 50% 50%, transparent ${70 - burn * 50}%, rgba(255,90,0,${0.6 * burn}) ${85 - burn * 40}%, #000 100%)`}} />
      </Sequence>
      <Sequence from={64} durationInFrames={20}>
        <Rewind><Clip src="film2" from={0.5} rate={2} zoom={[1.2, 1.2]} /></Rewind>
      </Sequence>
      <Sequence from={84} durationInFrames={66}>
        <PunchIn dur={8}><Clip src="set2" from={0.3} zoom={[1.2, 1.32]} pan={[60, -30]} /></PunchIn>
      </Sequence>
      <Sequence from={150}>
        <WhipIn dur={7} dir={-1}><Clip src="comeback" from={1.3} zoom={[1.3, 1.45]} /></WhipIn>
      </Sequence>
      <Look vig={0.85} />
      <Sequence durationInFrames={64}>
        <div style={{position: 'absolute', top: 190, left: 60}}><FactBadge n={6} at={2} /></div>
        <Center top={700}><Slam text="2013" at={8} size={400} color="#fff" /></Center>
        <Center top={1110}><Stamp text="KINODAN KETDI" at={26} size={100} rotate={-6} /></Center>
      </Sequence>
      <Sequence from={84}>
        <Center top={1330}><Pill text="LEKIN…" at={8} size={60} color="#fff" /></Center>
        <Center top={1460}><Pill text="YANA SURATGA TUSHDI" at={22} size={56} /></Center>
      </Sequence>
      <Flash at={0} dur={6} max={0.6} />
      <Flash at={84} dur={6} max={0.6} />
      <Flash at={150} dur={4} max={0.4} />
    </AbsoluteFill>
  );
};

/* ---------------- 9. FACT 7: biggest fee ---------------- */
const Fact7: React.FC = () => {
  const frame = useCurrentFrame();
  const dashIn = interpolate(frame, [82, 92], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Sequence durationInFrames={58}><PunchIn dur={8}><Clip src="int1" from={1.0} zoom={[1.2, 1.32]} pan={[-60, -60]} /></PunchIn></Sequence>
      <Sequence from={58} durationInFrames={58}><WhipIn dur={7}><Clip src="int3" from={0.3} zoom={[1.15, 1.28]} /></WhipIn></Sequence>
      <Sequence from={116}><WhipIn dur={7} dir={-1}><Clip src="int2" from={1.2} zoom={[1.2, 1.3]} pan={[-60, -60]} /></WhipIn></Sequence>
      <Look vig={0.85} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, transparent 40%, rgba(0,0,0,0.75) 70%)'}} />
      <div style={{position: 'absolute', top: 190, left: 60}}><FactBadge n={7} at={2} /></div>
      <Center top={1080}>
        <div style={{display: 'flex', alignItems: 'flex-end', gap: 10}}>
          <Counter from={0} to={7} at={33} dur={40} size={380} color="#4DFF88" prefix="$" />
          <div style={{fontFamily: HEAD, fontSize: 380, lineHeight: 0.9, color: '#4DFF88', opacity: dashIn, transform: `translateX(${(1 - dashIn) * 80}px)`, textShadow: '0 10px 60px rgba(0,0,0,0.6)'}}>–8</div>
        </div>
      </Center>
      <Center top={1430}><Pill text="MING DOLLAR" at={60} size={62} color="#4DFF88" /></Center>
      <Center top={1560}><Pill text="BITTA FILM UCHUN ENG KATTA GONORAR" at={20} size={36} color="#fff" /></Center>
      <Flash at={0} dur={6} max={0.6} />
    </AbsoluteFill>
  );
};

/* ---------------- 10. "Hech kim" ---------------- */
const HechKim: React.FC = () => (
  <AbsoluteFill style={{background: '#000'}}>
    <Shake at={[51]} amp={26}>
      <Clip src="hechkim" from={2.2} zoom={[1.0, 1.3]} filter="grayscale(0.85) contrast(1.15) brightness(0.8)" />
      <Vignette strength={0.95} />
      <Center top={330}><StaggerText text="«SIZ KIMSIZ?»" at={4} size={110} font={BODY} weight={900} stagger={1} out={46} /></Center>
      <Center top={330}><Slam text="HECH KIM." at={51} size={300} color="#fff" /></Center>
    </Shake>
    <Flash at={51} dur={8} />
  </AbsoluteFill>
);

/* ---------------- 11. CTA ---------------- */
const CTA: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const pulse = 1 + 0.05 * Math.sin(frame / 3);
  const sub = spring({frame: frame - 122, fps, config: {damping: 9, stiffness: 200}});
  const bubble = spring({frame: frame - 100, fps, config: {damping: 9, stiffness: 200}});
  const fadeOut = interpolate(frame, [160, 172], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const posters = ['film1', 'film4', 'film8', 'film3', 'film6', 'comeback'];
  return (
    <AbsoluteFill style={{background: '#000', opacity: fadeOut}}>
      <Clip src="cta" from={0} zoom={[1.2, 1.35]} filter="blur(14px) brightness(0.35)" />
      <Center top={250}><StaggerText text="QAYSI FILMI" at={4} size={150} stagger={1.2} /></Center>
      <Center top={395}><StaggerText text="SIZGA YOQADI?" at={10} size={150} color={C.gold} stagger={1.2} /></Center>
      <div style={{position: 'absolute', top: 640, left: 60, width: 960, display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 20}}>
        {posters.map((p, i) => {
          const sp = spring({frame: frame - 14 - i * 4, fps, config: {damping: 13, stiffness: 160}});
          return (
            <div key={p} style={{height: 400, borderRadius: 16, overflow: 'hidden', position: 'relative', transform: `translateY(${(1 - sp) * 200}px) rotate(${(i % 2 ? 1 : -1) * (1 - sp) * 10}deg)`, opacity: Math.min(1, sp * 1.3), border: '4px solid rgba(255,255,255,0.25)', boxShadow: '0 20px 40px rgba(0,0,0,0.6)'}}>
              <Clip src={p} from={p === 'film8' ? 1.6 : 0.4} zoom={[1.2, 1.3]} />
            </div>
          );
        })}
      </div>
      <Center top={1520}>
        <div style={{display: 'flex', alignItems: 'center', gap: 30}}>
          <div style={{transform: `scale(${bubble})`, display: 'flex', alignItems: 'center', gap: 16, background: '#fff', color: '#111', borderRadius: 60, padding: '20px 34px', fontFamily: BODY, fontWeight: 900, fontSize: 42}}>
            <svg width="54" height="54" viewBox="0 0 24 24" fill="#111"><path d="M4 4h16v11H8l-4 4z" /></svg>
            IZOHDA
          </div>
          <div style={{transform: `scale(${sub * pulse})`, display: 'flex', alignItems: 'center', gap: 16, background: '#FF0033', color: '#fff', borderRadius: 60, padding: '20px 38px', fontFamily: BODY, fontWeight: 900, fontSize: 42, boxShadow: '0 0 50px rgba(255,0,51,0.6)'}}>
            <svg width="50" height="50" viewBox="0 0 24 24" fill="#fff"><path d="M12 22a2.5 2.5 0 0 0 2.4-2h-4.8a2.5 2.5 0 0 0 2.4 2zm7-6V11a7 7 0 0 0-5.5-6.8V3a1.5 1.5 0 0 0-3 0v1.2A7 7 0 0 0 5 11v5l-2 2v1h18v-1z" /></svg>
            OBUNA BO‘LING
          </div>
        </div>
      </Center>
      <Flash at={0} dur={6} max={0.5} />
    </AbsoluteFill>
  );
};

/* ---------------- Fact progress bar (retention) ---------------- */
const FACT_STARTS = [SC.f1[0], SC.f2[0], SC.f3[0], SC.f4a[0], SC.f5[0], SC.f6[0], SC.f7[0]];
const Progress: React.FC = () => {
  const frame = useCurrentFrame();
  if (frame < SC.f1[0] || frame >= SC.hk[0]) return null;
  const o = interpolate(frame, [SC.f1[0], SC.f1[0] + 10, SC.hk[0] - 8, SC.hk[0]], [0, 1, 1, 0]);
  return (
    <div style={{position: 'absolute', top: 120, left: 60, right: 60, display: 'flex', gap: 10, opacity: o}}>
      {FACT_STARTS.map((st, i) => {
        const end = FACT_STARTS[i + 1] ?? SC.hk[0];
        const p = Math.max(0, Math.min(1, (frame - st) / (end - st)));
        return (
          <div key={i} style={{flex: 1, height: 10, borderRadius: 5, background: 'rgba(255,255,255,0.25)', overflow: 'hidden'}}>
            <div style={{width: `${p * 100}%`, height: '100%', background: i === 4 ? C.red : C.gold}} />
          </div>
        );
      })}
    </div>
  );
};

export const AlisherShort: React.FC = () => (
  <AbsoluteFill style={{background: '#000'}}>
    <Fonts />
    <Seq r={SC.hook} name="Hook"><Hook /></Seq>
    <Seq r={SC.myst} name="Mystery"><Mystery /></Seq>
    <Seq r={SC.f1} name="Fakt1 Toshkent 1984"><Fact1 /></Seq>
    <Seq r={SC.fam} name="Oila"><Family /></Seq>
    <Seq r={SC.f2} name="Fakt2 Chaqaloq"><Fact2 /></Seq>
    <Seq r={SC.f3} name="Fakt3 Futbol+Qoshiq"><Fact3 /></Seq>
    <Seq r={SC.f4a} name="Fakt4 50+"><Fact4a /></Seq>
    <Seq r={SC.f4b} name="Fakt4 Ko'rmaydi"><Fact4b /></Seq>
    <Seq r={SC.f5} name="Fakt5 Manguberdi"><Fact5 /></Seq>
    <Seq r={SC.f6} name="Fakt6 2013"><Fact6 /></Seq>
    <Seq r={SC.f7} name="Fakt7 Gonorar"><Fact7 /></Seq>
    <Seq r={SC.hk} name="Hech kim"><HechKim /></Seq>
    <Seq r={SC.cta} name="CTA"><CTA /></Seq>
    <Progress />
    <Grain opacity={0.12} />
    <Audio src={staticFile('audio/mix.wav')} />
  </AbsoluteFill>
);
