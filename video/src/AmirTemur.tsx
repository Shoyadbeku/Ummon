import React from 'react';
import {
	AbsoluteFill,
	Audio,
	Easing,
	Img,
	interpolate,
	random,
	Sequence,
	spring,
	staticFile,
	useCurrentFrame,
	useVideoConfig,
} from 'remotion';
import captions from './captions.json';
import {FPS, H, K, scenes, Scene, sec, TOTAL_SEC, Transition, W} from './data';
import {Particles} from './Particles';

const PRE = 10; // frames rendered before a scene's cut (for fades)
const POST = 10; // frames rendered after a scene's end (under a fading-in successor)
const EXIT = 8; // frames of exit motion
const IMPACT = 11; // local frame at which the card lands
const GOLD = 'linear-gradient(180deg, #fff7d1 0%, #ffd866 38%, #f0a92b 62%, #b46f12 100%)';
const FONT = "'Inter', 'Inter Display', sans-serif";

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const dirOf = (t: Transition): [number, number] =>
	t === 'whipL' ? [-1, 0] : t === 'whipR' ? [1, 0] : t === 'whipU' ? [0, -1] : t === 'whipD' ? [0, 1] : [0, 0];

/* ------------------------------------------------------------------ */
/* One scene: map image + camera + landing card + labels + particles   */
/* ------------------------------------------------------------------ */
const SceneView: React.FC<{s: Scene; i: number; next?: Scene}> = ({s, i, next}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const f = frame - PRE; // 0 at the cut into this scene
	const len = sec(s.end) - sec(s.start);
	const nextT = next?.enter;

	if (f < 0 && s.enter !== 'fade') return null;
	if (f >= len && nextT !== 'fade') return null;

	const [L, T, R, B] = s.box.map((v) => v * K);
	const cx = (L + R) / 2;
	const cy = (T + B) / 2;

	// ---------- camera ----------
	let scale = 1 + 0.075 * Math.min(1, Math.max(0, f / len));
	let tx = Math.sin(f / 70 + i) * 6;
	let ty = Math.cos(f / 80 + i) * 6;
	let blurX = 0,
		blurY = 0,
		bright = 1,
		opacity = 1;

	// entry
	if (s.enter === 'zoom') {
		const sp = spring({frame: f, fps, config: {damping: 200, stiffness: 140}, durationInFrames: 16});
		scale *= interpolate(sp, [0, 1], [2.1, 1]);
		const b = interpolate(f, [0, 9], [18, 0], clamp);
		blurX += b;
		blurY += b;
		bright *= interpolate(f, [0, 6], [1.7, 1], clamp);
	} else if (s.enter === 'fade') {
		opacity = interpolate(f, [-PRE, 0], [0, 1], clamp);
		scale *= interpolate(f, [-PRE, 6], [1.06, 1], clamp);
	} else {
		// whip: incoming content slides in along the travel direction from the opposite edge
		const [dx, dy] = dirOf(s.enter);
		const p = interpolate(f, [0, 10], [1, 0], {...clamp, easing: Easing.out(Easing.cubic)});
		tx += -dx * p * W * 0.28;
		ty += -dy * p * H * 0.25;
		blurX += Math.abs(dx) * p * 70;
		blurY += Math.abs(dy) * p * 70;
		scale *= 1 + p * 0.6;
	}

	// exit
	if (nextT && nextT !== 'fade') {
		const e = interpolate(f, [len - EXIT, len], [0, 1], {...clamp, easing: Easing.in(Easing.cubic)});
		if (nextT === 'zoom') {
			scale *= 1 + e * 1.8;
			blurX += e * 22;
			blurY += e * 22;
			bright *= 1 + e * 0.9;
		} else {
			const [dx, dy] = dirOf(nextT);
			tx += dx * e * W * 0.28;
			ty += dy * e * H * 0.25;
			scale *= 1 + e * 0.6;
			blurX += Math.abs(dx) * e * 70;
			blurY += Math.abs(dy) * e * 70;
		}
	}

	// impact shake
	const amp = s.heavy ? 30 : 12;
	if (f >= IMPACT) {
		const d = Math.exp(-(f - IMPACT) / (s.heavy ? 7 : 4.5));
		tx += Math.sin((f - IMPACT) * 2.9) * amp * d;
		ty += Math.cos((f - IMPACT) * 3.7) * amp * 0.8 * d;
	}

	// ---------- card landing ----------
	const land = spring({frame: f - 1, fps, config: {damping: 12, stiffness: 150, mass: 0.85}});
	let cScale = Math.max(0.988, interpolate(land, [0, 1], [2.3, 1]));
	const cRot = interpolate(land, [0, 1], [-10, 0]);
	const cBlur = interpolate(land, [0, 0.8], [10, 0], clamp);
	const lift = Math.max(0, 1 - land);
	// gentle "breathing" after landing; never below 1 so the baked card stays covered
	cScale *= 1 + 0.014 * (0.5 - 0.5 * Math.cos((2 * Math.PI * Math.max(0, f - IMPACT)) / 75));
	const radius = (R - L) * 0.055;

	// shine sweep
	const shine = interpolate(f, [IMPACT + 4, IMPACT + 30], [-0.6, 1.6], clamp);
	// impact ring
	const ring = interpolate(f, [IMPACT, IMPACT + 16], [0, 1], clamp);

	const filterId = `mb-${i}`;
	const needBlur = blurX > 0.3 || blurY > 0.3;

	return (
		<AbsoluteFill style={{opacity, overflow: 'hidden', backgroundColor: '#05141c'}}>
			<svg width={0} height={0} style={{position: 'absolute'}}>
				<filter id={filterId} x="-10%" y="-10%" width="120%" height="120%">
					<feGaussianBlur stdDeviation={`${blurX.toFixed(2)} ${blurY.toFixed(2)}`} />
				</filter>
			</svg>
			<AbsoluteFill
				style={{
					transform: `translate(${tx}px, ${ty}px) scale(${scale})`,
					transformOrigin: `${cx}px ${cy}px`,
					filter: `${needBlur ? `url(#${filterId}) ` : ''}brightness(${bright})`,
				}}
			>
				<Img src={staticFile(s.img)} style={{width: W, height: H, position: 'absolute'}} />
				{/* map darkening behind the card while it is in the air */}
				<AbsoluteFill style={{background: 'rgba(0,0,0,1)', opacity: lift * 0.35}} />
				{/* impact ring */}
				{ring > 0 && ring < 1 && (
					<div
						style={{
							position: 'absolute',
							left: L,
							top: T,
							width: R - L,
							height: B - T,
							borderRadius: radius,
							border: `${8 * (1 - ring)}px solid rgba(255,214,110,${1 - ring})`,
							boxShadow: `0 0 ${60 * (1 - ring)}px rgba(255,190,70,${0.9 * (1 - ring)})`,
							transform: `scale(${1 + ring * 0.45})`,
						}}
					/>
				)}
				{/* dust burst */}
				{f >= IMPACT && f < IMPACT + 34 &&
					Array.from({length: 26}).map((_, k) => {
						const a = (k / 26) * Math.PI * 2 + random(`a${i}${k}`) * 0.3;
						const t = (f - IMPACT) / 34;
						const dist = 60 + t * (180 + random(`d${i}${k}`) * 260);
						const ex = cx + Math.cos(a) * ((R - L) / 2 + dist * 0.6);
						const ey = cy + Math.sin(a) * ((B - T) / 2 + dist * 0.4);
						const sz = 50 + random(`z${i}${k}`) * 90;
						return (
							<div
								key={k}
								style={{
									position: 'absolute',
									left: ex - sz / 2,
									top: ey - sz / 2,
									width: sz,
									height: sz,
									borderRadius: '50%',
									background: 'radial-gradient(circle, rgba(235,215,180,0.55), rgba(235,215,180,0) 70%)',
									opacity: (1 - t) * 0.9,
									transform: `scale(${0.6 + t * 1.4})`,
								}}
							/>
						);
					})}
				{/* the card */}
				<div
					style={{
						position: 'absolute',
						left: L,
						top: T,
						width: R - L,
						height: B - T,
						transform: `scale(${cScale}) rotate(${cRot}deg)`,
						borderRadius: radius,
						overflow: 'hidden',
						boxShadow: `0 ${20 + lift * 90}px ${40 + lift * 120}px rgba(0,0,0,${0.55 + lift * 0.2})`,
						filter: cBlur > 0.2 ? `blur(${cBlur}px)` : undefined,
					}}
				>
					<Img src={staticFile(`img/s${String(i + 1).padStart(2, '0')}_card.png`)} style={{width: '100%', height: '100%'}} />
					<div
						style={{
							position: 'absolute',
							inset: 0,
							background: `linear-gradient(115deg, transparent ${shine * 100 - 18}%, rgba(255,255,255,0.55) ${shine * 100}%, transparent ${shine * 100 + 18}%)`,
							mixBlendMode: 'overlay',
						}}
					/>
				</div>
			</AbsoluteFill>
			<Particles type={s.particles} f={Math.max(0, f)} seed={`p${i}`} card={[L, T, R, B]} />
			<Labels s={s} i={i} f={f} len={len} />
		</AbsoluteFill>
	);
};

/* ------------------------------------------------------------------ */
/* Year counter + place label                                          */
/* ------------------------------------------------------------------ */
const Labels: React.FC<{s: Scene; i: number; f: number; len: number}> = ({s, i, f, len}) => {
	const {fps} = useVideoConfig();
	const exit = interpolate(f, [len - 9, len - 1], [0, 1], clamp);
	const out = {opacity: 1 - exit, transform: `translateY(${-40 * exit}px)`};

	if (i === 0) return <Intro f={f} />;
	if (i === 12) return <BigCounter f={f} />;
	if (i === 13) return null;

	const appear = spring({frame: f - 6, fps, config: {damping: 14, stiffness: 120}});
	const yearVal = s.year
		? Math.round(interpolate(f, [6, 30], [s.year - 75, s.year], {...clamp, easing: Easing.out(Easing.cubic)}))
		: 0;
	const lineW = interpolate(spring({frame: f - 12, fps, config: {damping: 20}}), [0, 1], [0, 120]);
	const labelIn = spring({frame: f - (s.year ? 12 : 6), fps, config: {damping: 16}});

	return (
		<AbsoluteFill style={{alignItems: 'center', paddingTop: s.year ? 120 : 190, fontFamily: FONT, ...out}}>
			{s.year ? (
				<div
					style={{
						fontSize: 200,
						fontWeight: 900,
						lineHeight: 1,
						letterSpacing: -4,
						backgroundImage: GOLD,
						WebkitBackgroundClip: 'text',
						backgroundClip: 'text',
						color: 'transparent',
						filter: 'drop-shadow(0 6px 0 rgba(60,30,0,0.9)) drop-shadow(0 0 30px rgba(255,180,60,0.55))',
						transform: `scale(${interpolate(appear, [0, 1], [0.4, 1])})`,
						opacity: Math.min(1, appear * 1.5),
						fontVariantNumeric: 'tabular-nums',
					}}
				>
					{yearVal}
				</div>
			) : null}
			{s.label ? (
				<div style={{display: 'flex', alignItems: 'center', gap: 22, marginTop: 14, opacity: labelIn, transform: `translateY(${(1 - labelIn) * 30}px)`}}>
					<div style={{width: lineW, height: 4, background: 'linear-gradient(90deg, transparent, #ffd866)'}} />
					<div
						style={{
							fontSize: s.year ? 46 : 58,
							fontWeight: 800,
							color: 'white',
							letterSpacing: 8,
							textShadow: '0 4px 14px rgba(0,0,0,0.9), 0 0 2px black',
							whiteSpace: 'nowrap',
						}}
					>
						{s.label}
					</div>
					<div style={{width: lineW, height: 4, background: 'linear-gradient(270deg, transparent, #ffd866)'}} />
				</div>
			) : null}
		</AbsoluteFill>
	);
};

const NAME_AT = sec(3.55);
const Intro: React.FC<{f: number}> = ({f}) => {
	const {fps} = useVideoConfig();
	const route = spring({frame: f - 8, fps, config: {damping: 16}});
	const routeOut = interpolate(f, [NAME_AT - 8, NAME_AT], [1, 0], clamp);
	const name = 'AMIR TEMUR';
	const sub = spring({frame: f - NAME_AT - 18, fps, config: {damping: 18}});
	return (
		<AbsoluteFill style={{alignItems: 'center', fontFamily: FONT}}>
			<div
				style={{
					position: 'absolute',
					top: 210,
					fontSize: 64,
					fontWeight: 800,
					color: 'white',
					letterSpacing: 10,
					opacity: route * routeOut,
					transform: `scale(${0.8 + 0.2 * route})`,
					textShadow: '0 4px 16px rgba(0,0,0,0.9)',
				}}
			>
				DEHLI <span style={{color: '#ffd866'}}>⟶</span> ANQARA
			</div>
			<div style={{position: 'absolute', top: 150, display: 'flex'}}>
				{name.split('').map((ch, k) => {
					const p = spring({frame: f - NAME_AT - k * 2, fps, config: {damping: 12, stiffness: 160}});
					return (
						<span
							key={k}
							style={{
								display: 'inline-block',
								width: ch === ' ' ? 40 : undefined,
								fontSize: 128,
								fontWeight: 900,
								lineHeight: 1,
								backgroundImage: GOLD,
								WebkitBackgroundClip: 'text',
								backgroundClip: 'text',
								color: 'transparent',
								filter: `drop-shadow(0 6px 0 rgba(60,30,0,0.9)) drop-shadow(0 0 28px rgba(255,180,60,0.6)) blur(${(1 - Math.min(1, p)) * 10}px)`,
								opacity: Math.min(1, p * 1.4),
								transform: `translateY(${(1 - p) * 80}px) scale(${0.6 + 0.4 * p})`,
							}}
						>
							{ch}
						</span>
					);
				})}
			</div>
			<div
				style={{
					position: 'absolute',
					top: 320,
					fontSize: 46,
					fontWeight: 700,
					color: 'white',
					letterSpacing: 14,
					opacity: sub,
					textShadow: '0 4px 14px rgba(0,0,0,0.9)',
				}}
			>
				1336 — 1405
			</div>
		</AbsoluteFill>
	);
};

const COUNTER_AT = sec(62.0) - sec(59.0);
const BigCounter: React.FC<{f: number}> = ({f}) => {
	const {fps} = useVideoConfig();
	const p = interpolate(f, [COUNTER_AT, COUNTER_AT + 22], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
	const pop = spring({frame: f - COUNTER_AT, fps, config: {damping: 10, stiffness: 140}});
	const title = spring({frame: f - 6, fps, config: {damping: 16}});
	return (
		<AbsoluteFill style={{alignItems: 'center', fontFamily: FONT}}>
			<div style={{position: 'absolute', top: 170, fontSize: 56, fontWeight: 800, color: 'white', letterSpacing: 8, opacity: title, textShadow: '0 4px 14px rgba(0,0,0,0.9)'}}>
				TEMURIYLAR IMPERIYASI
			</div>
			{f >= COUNTER_AT && (
				<div
					style={{
						position: 'absolute',
						top: 250,
						fontSize: 190,
						fontWeight: 900,
						lineHeight: 1,
						backgroundImage: GOLD,
						WebkitBackgroundClip: 'text',
						backgroundClip: 'text',
						color: 'transparent',
						filter: 'drop-shadow(0 6px 0 rgba(60,30,0,0.9)) drop-shadow(0 0 30px rgba(255,180,60,0.6))',
						transform: `scale(${0.5 + 0.5 * pop})`,
					}}
				>
					{Math.round(35 * p)} YIL
				</div>
			)}
		</AbsoluteFill>
	);
};

/* ------------------------------------------------------------------ */
/* Captions                                                            */
/* ------------------------------------------------------------------ */
type Word = {t: number; e: number; w: string; k: boolean};
const WORDS = captions.words as Word[];
const CHUNKS = captions.chunks as number[][];

const Captions: React.FC = () => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const now = frame / fps;
	let ci = -1;
	for (let c = 0; c < CHUNKS.length; c++) {
		const a = WORDS[CHUNKS[c][0]].t;
		const nextStart = c + 1 < CHUNKS.length ? WORDS[CHUNKS[c + 1][0]].t : Infinity;
		const b = Math.min(WORDS[CHUNKS[c][CHUNKS[c].length - 1]].e + 0.5, nextStart);
		if (now >= a && now < b) ci = c;
	}
	if (ci < 0) return null;
	const chunk = CHUNKS[ci];
	const startF = WORDS[chunk[0]].t * fps;
	const pop = spring({frame: frame - startF, fps, config: {damping: 12, stiffness: 200}});
	return (
		<AbsoluteFill style={{justifyContent: 'flex-start', alignItems: 'center', paddingTop: 1480, fontFamily: FONT}}>
			<div
				style={{
					display: 'flex',
					flexWrap: 'wrap',
					justifyContent: 'center',
					gap: '4px 34px',
					maxWidth: 960,
					transform: `scale(${0.75 + 0.25 * pop})`,
					opacity: Math.min(1, pop * 2),
				}}
			>
				{chunk.map((wi) => {
					const w = WORDS[wi];
					const active = now >= w.t && now < w.e;
					const said = now >= w.t;
					const color = active ? '#ffd23f' : w.k && said ? '#ffe9a0' : 'white';
					const s = active ? 1.07 : 1;
					return (
						<span
							key={wi}
							style={{
								fontSize: 86,
								fontWeight: 900,
								color,
								opacity: said ? 1 : 0.55,
								transform: `scale(${s}) translateY(${active ? -6 : 0}px)`,
								display: 'inline-block',
								WebkitTextStroke: '10px black',
								paintOrder: 'stroke fill',
								textShadow: '0 8px 18px rgba(0,0,0,0.7)',
								letterSpacing: -1,
							}}
						>
							{w.w}
						</span>
					);
				})}
			</div>
		</AbsoluteFill>
	);
};

/* ------------------------------------------------------------------ */
/* Global overlays: flashes, light leaks, vignette, grain              */
/* ------------------------------------------------------------------ */
const Overlays: React.FC = () => {
	const frame = useCurrentFrame();
	let flash = 0;
	let leak = 0;
	let leakX = 0;
	scenes.forEach((s, i) => {
		const c = sec(s.start);
		const d = frame - c;
		const strength = s.enter === 'zoom' ? 0.75 : s.enter === 'fade' ? 0.35 : 0.3;
		if (d >= -2 && d < 8) flash = Math.max(flash, strength * interpolate(d, [-2, 0, 8], [0, 1, 0], clamp));
		if (d >= -12 && d < 22) {
			const l = interpolate(d, [-12, 2, 22], [0, 1, 0], clamp);
			if (l > leak) {
				leak = l;
				leakX = interpolate(d, [-12, 22], [-0.3, 1.2]) * W + (i % 2 ? 0 : 0);
			}
		}
	});
	// ending fade
	const endDark = interpolate(frame, [sec(65.35), sec(65.8)], [0, 0.72], clamp);
	return (
		<AbsoluteFill style={{pointerEvents: 'none'}}>
			<AbsoluteFill
				style={{
					background: `radial-gradient(ellipse 60% 40% at ${leakX}px 35%, rgba(255,150,40,0.85), rgba(255,80,0,0) 70%)`,
					mixBlendMode: 'screen',
					opacity: leak * 0.55,
				}}
			/>
			<AbsoluteFill style={{background: 'black', opacity: endDark}} />
			<AbsoluteFill style={{background: 'radial-gradient(ellipse 85% 70% at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.7) 100%)'}} />
			<AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.45) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 70%, rgba(0,0,0,0.55) 100%)'}} />
			<svg width={W} height={H} style={{position: 'absolute', opacity: 0.09, mixBlendMode: 'overlay'}}>
				<filter id="grain">
					<feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={frame % 12} />
				</filter>
				<rect width="100%" height="100%" filter="url(#grain)" />
			</svg>
			<AbsoluteFill style={{background: 'white', opacity: flash}} />
		</AbsoluteFill>
	);
};

const Outro: React.FC = () => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const f = frame - sec(65.5);
	if (f < 0) return null;
	const txt = 'DAVOMI BOR...';
	return (
		<AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', fontFamily: FONT}}>
			<div style={{display: 'flex'}}>
				{txt.split('').map((ch, k) => {
					const p = spring({frame: f - k * 1.5, fps, config: {damping: 11, stiffness: 170}});
					return (
						<span
							key={k}
							style={{
								display: 'inline-block',
								width: ch === ' ' ? 34 : undefined,
								fontSize: 120,
								fontWeight: 900,
								backgroundImage: GOLD,
								WebkitBackgroundClip: 'text',
								backgroundClip: 'text',
								color: 'transparent',
								filter: 'drop-shadow(0 6px 0 rgba(60,30,0,0.9)) drop-shadow(0 0 30px rgba(255,180,60,0.7))',
								opacity: Math.min(1, p * 1.5),
								transform: `translateY(${(1 - p) * -120}px) scale(${0.5 + 0.5 * p})`,
							}}
						>
							{ch}
						</span>
					);
				})}
			</div>
		</AbsoluteFill>
	);
};

/* ------------------------------------------------------------------ */
/* Sound design                                                        */
/* ------------------------------------------------------------------ */
type Sfx = {at: number; src: string; vol: number};
const buildSfx = (): Sfx[] => {
	const list: Sfx[] = [{at: 0, src: 'whoosh', vol: 0.55}];
	scenes.forEach((s, i) => {
		const c = s.start;
		if (i > 0) {
			if (s.enter === 'zoom') list.push({at: c - 0.45, src: 'whoosh', vol: 0.6});
			else if (s.enter === 'fade') list.push({at: c - 0.2, src: 'shimmer', vol: 0.35});
			else list.push({at: c - 0.28, src: 'whip', vol: 0.6});
		}
		list.push({at: c + IMPACT / FPS - 0.02, src: s.heavy ? 'impact' : 'thud', vol: s.heavy ? 0.6 : 0.45});
		if (s.year) list.push({at: c + 0.25, src: 'shimmer', vol: 0.28});
	});
	list.push({at: 1.6, src: 'riser', vol: 0.4});
	list.push({at: NAME_AT / FPS, src: 'impact', vol: 0.55});
	list.push({at: 59.0 + COUNTER_AT / FPS, src: 'shimmer', vol: 0.4});
	list.push({at: 63.5, src: 'riser', vol: 0.45});
	list.push({at: 65.5, src: 'impact', vol: 0.75});
	return list.filter((x) => x.at >= 0);
};
const SFX = buildSfx();

const Sound: React.FC = () => (
	<>
		<Audio src={staticFile('voice.mp3')} volume={1} />
		<Audio
			src={staticFile('sfx/music.wav')}
			volume={(f) => interpolate(f, [0, sec(65.3), sec(65.6), sec(TOTAL_SEC) - 20, sec(TOTAL_SEC)], [0.13, 0.13, 0.38, 0.38, 0], clamp)}
		/>
		{SFX.map((x, k) => (
			<Sequence key={k} from={sec(x.at)} durationInFrames={sec(2.5)}>
				<Audio src={staticFile(`sfx/${x.src}.wav`)} volume={x.vol} />
			</Sequence>
		))}
	</>
);

/* ------------------------------------------------------------------ */
export const AmirTemur: React.FC = () => {
	return (
		<AbsoluteFill style={{backgroundColor: '#05141c'}}>
			{scenes.map((s, i) => {
				const from = sec(s.start) - PRE;
				const dur = sec(s.end) - sec(s.start) + PRE + POST;
				return (
					<Sequence key={i} from={from} durationInFrames={dur} layout="none">
						<AbsoluteFill>
							<SceneView s={s} i={i} next={scenes[i + 1]} />
						</AbsoluteFill>
					</Sequence>
				);
			})}
			<Overlays />
			<Outro />
			<Sound />
		</AbsoluteFill>
	);
};
