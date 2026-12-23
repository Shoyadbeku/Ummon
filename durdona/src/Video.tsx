import React from 'react';
import {AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {C, Cam, Center, DISPLAY, Enter, FPS, Finish, Leak, Rise, Seg, Shade, Slam, clamp, f, useP, useSpring} from './lib';
import {Backing, Bars, ClipWall, CommentBar, Count, DateCard, Depth, FilmWall, Odometer, Path3, Road, Shield, TashkentMap} from './graphics';

export const DURATION = 2239; // 74.63 s, ovoz uzunligi
const T = 6; // kadrlar ustma-ust tushadigan quyruq

const PHOTOS = ['atlas', 'red', 'crown', 'smile', 'dutor', 'vest', 'apple', 'frame', 'snow', 'moto', 'car'].map((n) => `i/${n}.jpg`);
const KLIPS = ['y6ErzZ', 'o5Hhez', 'z9bfOu', 'FSLEjs', 'ILDf73', 'UKxpCa', 'Czx50d', 'lgmUzC'].map((n) => `i/klip_${n}.jpg`);

const Flash: React.FC<{at: number[]}> = ({at}) => {
  const fr = useCurrentFrame();
  const o = Math.max(0, ...at.map((t) => (fr >= f(t) ? Math.exp(-(fr - f(t)) / 2) : 0)));
  return <AbsoluteFill style={{background: '#fff', opacity: o * 0.8}} />;
};
/** Red strike-through box over a phrase */
const Marker: React.FC<{at: number; w: number; h?: number; color?: string}> = ({at, w, h = 22, color = C.red}) => {
  const p = useP(at, at + 0.28);
  return <div style={{width: w * p, height: h, background: color, transform: 'rotate(-2deg)', marginTop: 14}} />;
};
const Split: React.FC = () => {
  const a = useP(0, 0.35), b = useP(0.12, 0.5);
  const half = (top: boolean, src: string, p: number, label: string, at: number) => (
    <div style={{position: 'absolute', left: 0, right: 0, top: top ? 0 : 960, height: 960, overflow: 'hidden', transform: `translateX(${(top ? -1 : 1) * (1 - p) * 100}%)`}}>
      <AbsoluteFill style={{height: 1920, top: top ? -480 : -480}}><Cam src={src} dur={2.4} z={[1.08, 1.16]} filter="blur(7px) brightness(.55) saturate(.5)" /></AbsoluteFill>
      <div style={{position: 'absolute', left: 0, right: 0, top: 320, display: 'flex', justifyContent: 'center'}}><Rise t={label} at={at} size={176} /></div>
    </div>
  );
  const s = useSpring(1.35, 9, 230);
  return (
    <AbsoluteFill style={{background: C.ink}}>
      {half(true, 'v/s_cam.mp4', a, 'Rejissyorlar', 0.08)}
      {half(false, 'v/s_speak.mp4', b, 'Aktyorlar', 0.95)}
      <div style={{position: 'absolute', top: 954, left: 0, right: 0, height: 12, background: C.red, transform: `scaleX(${b})`}} />
      <div style={{position: 'absolute', left: 430, top: 850, width: 220, height: 220, borderRadius: 110, background: C.red, color: '#fff', fontFamily: DISPLAY, fontSize: 160, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${s}) rotate(${(1 - s) * 90}deg)`}}>?</div>
    </AbsoluteFill>
  );
};
const YearCard: React.FC = () => {
  const fr = useCurrentFrame();
  const s = useSpring(0, 15, 120);
  const card = (src: string, x: number, y: number, r: number, k: number) => (
    <div style={{position: 'absolute', left: x, top: y + Math.sin(fr / 18 + k) * 9, width: 560, height: 700, borderRadius: 26, overflow: 'hidden', border: `12px solid ${C.ivory}`, boxShadow: '0 50px 100px rgba(0,0,0,.6)', transform: `translateY(${(1 - s) * 900 * (1 + k * 0.4)}px) rotate(${r + fr * 0.03}deg)`}}>
      <img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
    </div>
  );
  return (
    <AbsoluteFill>
      <Cam src="i/poppy.jpg" dur={2.7} filter="blur(14px) brightness(.45)" z={[1.2, 1.3]} />
      {card('i/blossom.jpg', 60, 330, -9, 1)}
      {card('i/school.jpg', 440, 420, 7, 0)}
      <div style={{position: 'absolute', left: 0, right: 0, top: 1130, display: 'flex', justifyContent: 'center', filter: 'drop-shadow(0 12px 40px rgba(0,0,0,.95))'}}>
        <Odometer value="1998" at={0.35} dur={1.5} size={400} />
      </div>
    </AbsoluteFill>
  );
};
const Never: React.FC = () => {
  const fr = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: `radial-gradient(circle at 50% 48%, #ff4a55, #a90f22 70%)`}}>
      <AbsoluteFill style={{opacity: 0.16, transform: `rotate(${fr * 0.5}deg) scale(1.8)`, background: 'repeating-conic-gradient(#000 0 6deg, transparent 6deg 12deg)'}} />
      <Center><Slam t="Hech" at={0} size={420} /><Slam t="Qachon" at={0.38} size={330} color={C.ink} /></Center>
    </AbsoluteFill>
  );
};
const Poll: React.FC = () => {
  const l = useSpring(1.45, 11, 210), r = useSpring(1.6, 11, 210);
  const pill = (t: string, s: number, bg: string, col: string) => <div style={{flex: 1, height: 190, borderRadius: 95, background: bg, color: col, fontFamily: DISPLAY, fontSize: 120, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${s})`, boxShadow: '0 30px 60px rgba(0,0,0,.5)'}}>{t}</div>;
  return (
    <AbsoluteFill>
      <Center top={880}><Rise t="O‘z qadri" at={0.02} size={230} color={C.gold} /><Slam t="Qiyinmi?" at={1.22} size={210} from={2} /></Center>
      <div style={{position: 'absolute', left: 80, right: 80, top: 1400, display: 'flex', gap: 36}}>{pill('HA', l, C.ivory, C.ink)}{pill('YO‘Q', r, C.red, '#fff')}</div>
    </AbsoluteFill>
  );
};
const Vignettes: React.FC = () => {
  const fr = useCurrentFrame();
  // hook: tez "crash zoom" va yorug'lik zarbasi
  const o = interpolate(fr, [0, 6], [0.9, 0], clamp);
  return <AbsoluteFill style={{background: '#fff', opacity: o}} />;
};

export const Video: React.FC = () => (
  <AbsoluteFill style={{background: C.ink}}>
    {/* 1. HOOK */}
    <Seg a={0} b={1.26} tail={T} name="hook yuz">
      <Cam src="v/d_hook.mp4" dur={1.4} z={[1.05, 1.14]} punch={1.1} shake={16} origin="50% 38%" />
      <Shade o={0.95} /><Vignettes />
      <Center top={1120}><Slam t="Shou" at={0.0} size={300} from={1.8} /><Slam t="Biznes" at={0.24} size={330} color={C.gold} from={2.6} /></Center>
    </Seg>
    <Seg a={1.26} b={1.98} tail={T} name="paparatsi"><Enter type="left"><Cam src="v/s_papa.mp4" dur={0.9} z={[1.15, 1.3]} /><Flash at={[0.12, 0.3, 0.52]} /></Enter></Seg>
    <Seg a={1.98} b={3.0} tail={T} name="olomon"><Enter type="zoom"><Cam src="v/s_crowd.mp4" dur={1.2} z={[1.05, 1.3]} /><Leak color="#6a4bff" /></Enter></Seg>
    <Seg a={3.0} b={4.36} tail={T} name="mashhur"><Enter type="flash"><Cam src="v/s_red.mp4" dur={1.5} z={[1.2, 1.32]} /><Shade /><Flash at={[0.35, 0.8, 1.05]} />
      <Center top={1060}><Rise t="Mashhur" at={0.02} size={270} color={C.gold} /></Center></Enter></Seg>
    <Seg a={4.36} b={5.68} tail={T} name="imzo"><Enter type="right"><Cam src="v/s_sign.mp4" dur={1.4} z={[1.05, 1.25]} filter="contrast(1.15) brightness(.82) sepia(.18)" />
      <Center top={1060}><Slam t="Rozi bo‘l" at={0.44} size={270} color={C.red} /><Marker at={0.72} w={760} /></Center></Enter></Seg>
    <Seg a={5.68} b={7.6} tail={T} name="taklif"><Enter type="zoom"><Cam src="v/s_shake.mp4" dur={2} z={[1.05, 1.32]} filter="contrast(1.2) brightness(.6) saturate(.6)" /><Shade />
      <Center top={1010}><Rise t="Taklif" at={0.4} size={360} /></Center></Enter></Seg>

    {/* 2. DURDONA */}
    <Seg a={7.6} b={8.42} tail={T} name="durdona"><Enter type="flash"><Cam src="v/d_smile.mp4" dur={1} z={[1.04, 1.12]} punch={0.35} shake={10} /><Shade o={0.9} /><Leak />
      <Center top={1120}><Slam t="Durdona" at={0} size={290} color={C.gold} from={2} /></Center></Enter></Seg>
    <Seg a={8.42} b={10.86} tail={T} name="javob"><Enter type="left"><Cam src="v/d_answer.mp4" dur={2.6} z={[1.05, 1.2]} /><Shade o={0.9} />
      <Center top={1080}><Rise t="Boshqacha" at={0.95} size={230} /><Rise t="javob" at={1.55} size={290} color={C.gold} /></Center></Enter></Seg>

    {/* 3. BIOGRAFIYA */}
    <Seg a={10.86} b={13.56} tail={T} name="1998"><Enter type="up"><YearCard /></Enter></Seg>
    <Seg a={13.56} b={14.58} tail={T} name="2 iyun"><Enter type="zoom"><Cam src="i/frame.jpg" dur={1.2} filter="blur(12px) brightness(.5)" z={[1.2, 1.3]} /><DateCard /></Enter></Seg>
    <Seg a={14.58} b={15.62} tail={T} name="xarita"><Enter type="cut"><TashkentMap dur={1.12} /></Enter></Seg>
    <Seg a={15.62} b={16.16} tail={T} name="toshkent"><Enter type="zoom"><Cam src="i/toshkent.jpg" dur={0.8} z={[1.02, 1.12]} x={[25, -25]} pos="38% 50%" /></Enter></Seg>
    <Seg a={16.16} b={17.3} tail={T} name="kollej"><Enter type="up"><Cam src="v/s_seats.mp4" dur={1.3} z={[1.35, 1.2]} filter="brightness(1.35)" /></Enter></Seg>
    <Seg a={17.3} b={20.0} tail={T} name="institut"><Enter type="left"><Cam src="v/s_script.mp4" dur={2.9} z={[1.04, 1.16]} /></Enter></Seg>
    <Seg a={20.0} b={21.36} tail={T} name="aktyorlik"><Enter type="zoom"><Cam src="i/red.jpg" dur={1.5} z={[1.05, 1.2]} origin="30% 30%" /></Enter></Seg>
    <Seg a={16.16} b={21.36} name="yo'l chizig'i"><Path3 total={5.2} /></Seg>

    {/* 4. NOJO'YA TAKLIFLAR */}
    <Seg a={21.36} b={22.92} tail={T} name="intervyu 1"><Enter type="flash"><Cam src="v/d_talk1.mp4" dur={1.7} z={[1.03, 1.12]} /></Enter></Seg>
    <Seg a={22.92} b={24.7} tail={T} name="nojo'ya"><Enter type="zoom"><Cam src="v/s_iris.mp4" dur={1.8} z={[1.3, 1.7]} filter="brightness(.55) sepia(1) hue-rotate(-50deg) saturate(4)" />
      <Center><Slam t="Nojo‘ya" at={0.02} size={310} color={C.red} /><Rise t="takliflar" at={0.66} size={220} /></Center></Enter></Seg>
    <Seg a={24.7} b={26.06} tail={T} name="xlopushka"><Enter type="right"><Cam src="v/s_clap.mp4" dur={1.5} z={[1.04, 1.22]} /></Enter></Seg>
    <Seg a={26.06} b={27.7} tail={T} name="suratga olish"><Enter type="cut"><Cam src="v/s_set.mp4" dur={1.8} z={[1.25, 1.08]} filter="brightness(1.15)" /></Enter></Seg>
    <Seg a={27.7} b={30.28} tail={T} name="xarakter"><Enter type="up">
      <Depth img="i/atlas.jpg" cut="i/atlas_c.png" dur={2.7} y={470}><div style={{position: 'absolute', top: 200, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}><Rise t="Xarakter" at={1.25} size={258} color={C.gold} /></div></Depth></Enter></Seg>
    <Seg a={30.28} b={32.58} tail={T} name="split"><Split /></Seg>

    {/* 5. POZITSIYA */}
    <Seg a={32.58} b={33.96} tail={T} name="intervyu 2"><Enter type="left"><Cam src="v/d_talk2.mp4" dur={1.6} z={[1.04, 1.14]} /></Enter></Seg>
    <Seg a={33.96} b={35.72} tail={T} name="hurmat"><Enter type="zoom">
      <Depth img="i/smile.jpg" cut="i/smile_c.png" dur={1.9} y={505}><div style={{position: 'absolute', top: 165, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center'}}><Rise t="O‘zini" at={0.02} size={190} /><Rise t="hurmat" at={0.5} size={290} color={C.gold} /></div></Depth></Enter></Seg>
    <Seg a={35.72} b={36.98} tail={T} name="yaqin plan"><Enter type="cut"><Cam src="v/d_close2.mp4" from={0.24} dur={1.4} z={[1.03, 1.16]} /></Enter></Seg>
    <Seg a={36.98} b={38.76} tail={T} name="hech qachon"><Never /></Seg>
    <Seg a={38.76} b={41.4} tail={T} name="yo'l"><Enter type="up"><Cam src="v/s_city.mp4" dur={2.7} z={[1.25, 1.1]} filter="brightness(.85) blur(4px)" /><Road /></Enter></Seg>
    <Seg a={41.4} b={42.94} tail={T} name="sahna"><Enter type="left"><Cam src="v/d_stage.mp4" dur={1.7} z={[1.05, 1.2]} shake={18} /></Enter></Seg>
    <Seg a={42.94} b={44.12} tail={T} name="imo-ishora"><Enter type="cut"><Cam src="v/d_gest.mp4" dur={1.3} z={[1.22, 1.1]} punch={0.2} /></Enter></Seg>

    {/* 6. NATIJA */}
    <Seg a={44.12} b={46.36} tail={T} name="natija"><Enter type="zoom"><Cam src="v/s_proj.mp4" dur={2.4} z={[1.05, 1.35]} /><Shade o={0.9} /><Leak o={0.6} />
      <Center top={1060}><Slam t="Natija?" at={0.05} size={295} color={C.gold} /></Center></Enter></Seg>
    <Seg a={46.36} b={48.24} tail={T} name="daraja"><Enter type="right"><Cam src="i/car.jpg" dur={2} z={[1.02, 1.16]} origin="50% 20%" /><Shade />
      <Center top={1080}><Rise t="O‘z" at={0.02} size={200} /><Rise t="darajasi" at={0.6} size={260} color={C.gold} /></Center></Enter></Seg>
    <Seg a={48.24} b={49.36} tail={T} name="jamoa"><Enter type="left"><Cam src="v/d_team.mp4" dur={1.2} z={[1.03, 1.14]} /></Enter></Seg>
    <Seg a={49.36} b={52.36} tail={T} name="qalqon"><Enter type="zoom">
      <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 45%, #2b2233, #0b0a0d 70%)'}} />
      <div style={{position: 'absolute', left: 190, top: 530, width: 700, height: 745, overflow: 'hidden', borderRadius: '0 0 350px 350px'}}><img src={staticFile('i/vest_c.png')} style={{width: 700, position: 'absolute', top: -20, left: 0}} /></div>
      <Shield />
      <Center top={1330}><Rise t="Ortiqcha gap" at={1.35} size={170} /><Marker at={2.12} w={860} /></Center>
    </Enter></Seg>
    <Seg a={52.36} b={54.0} tail={T} name="yaqin plan 2"><Enter type="flash"><Cam src="v/d_close3.mp4" dur={1.8} z={[1.03, 1.14]} /></Enter></Seg>
    <Seg a={54.0} b={56.8} tail={T} name="qo'rqadi"><Enter type="cut">
      <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 40%, #6b1522, #12080d 70%)'}} /><Backing />
      <Depth img="" bg="transparent" cut="i/white_c.png" dur={2.9} y={330} scale={0.92}>{null}</Depth>
      <Center top={210}><Rise t="Qo‘rqadi" at={2.2} size={280} color={C.red} /></Center>
    </Enter></Seg>
    <Seg a={56.8} b={58.66} tail={T} name="yordamsiz"><Enter type="up"><Cam src="i/captain.jpg" dur={2} z={[1.32, 1.22]} y={[150, 130]} origin="55% 75%" />
      <Center top={170}><Rise t="Hech kimning" at={0.05} size={150} /><Rise t="yordamisiz" at={0.95} size={210} color={C.gold} /></Center></Enter></Seg>
    <Seg a={58.66} b={60.56} tail={T} name="katta natija"><Enter type="zoom"><Cam src="v/s_phone.mp4" dur={2} z={[1.05, 1.25]} /><Shade /><Leak color="#ff2e60" />
      <Center top={1090}><Slam t="Katta" at={0.24} size={250} from={2.4} /><Slam t="natija" at={0.76} size={290} color={C.gold} from={2.4} /></Center></Enter></Seg>

    {/* 7. RAQAMLAR */}
    <Seg a={60.56} b={64.24} tail={T} name="50 film"><Enter type="up"><FilmWall imgs={PHOTOS} /></Enter></Seg>
    <Seg a={62.0} b={64.24} name="50"><Count v="50" plus="~" unit="film va serial" dur={0.95} /></Seg>
    <Seg a={64.24} b={67.06} tail={T} name="100 klip"><Enter type="zoom"><ClipWall imgs={KLIPS} /></Enter></Seg>
    <Seg a={64.34} b={67.06} name="100"><Count v="100" plus="+" unit="klipda bosh rol" dur={1.1} /></Seg>
    <Seg a={67.06} b={67.94} tail={T} name="qo'shiq 1"><Enter type="flash"><Cam src="v/d_sing2.mp4" dur={1} z={[1.05, 1.12]} /></Enter></Seg>
    <Seg a={67.94} b={68.86} tail={T} name="qo'shiq 2"><Enter type="cut"><Cam src="v/d_sing1.mp4" dur={1} z={[1.18, 1.3]} /></Enter></Seg>
    <Seg a={67.06} b={68.86} name="to'lqin"><Shade /><Bars /><Center top={1090}><Rise t="Qo‘shiq" at={0.44} size={230} color={C.gold} /></Center></Seg>

    {/* 8. SAVOL */}
    <Seg a={68.86} b={70.62} tail={T} name="savol"><Enter type="left"><Cam src="v/d_end.mp4" dur={1.8} z={[1.03, 1.14]} /></Enter></Seg>
    <Seg a={70.62} b={73.0} tail={T} name="qadr"><Enter type="zoom"><Cam src="i/crown.jpg" dur={2.5} z={[1.02, 1.14]} origin="50% 25%" /><Shade o={0.95} /><Poll /></Enter></Seg>
    <Seg a={73.0} b={74.7} name="izoh"><Enter type="up"><Cam src="i/tulip.jpg" dur={1.7} z={[1.04, 1.12]} origin="60% 40%" /><Shade o={0.6} /><CommentBar /></Enter></Seg>

    <Finish />
    <Audio src={staticFile('mix.wav')} />
  </AbsoluteFill>
);
export {FPS};
