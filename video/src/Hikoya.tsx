import {loadFont} from '@remotion/google-fonts/Montserrat';
import {linearTiming, springTiming, TransitionPresentation, TransitionSeries} from '@remotion/transitions';
import {fade} from '@remotion/transitions/fade';
import {slide} from '@remotion/transitions/slide';
import {wipe} from '@remotion/transitions/wipe';
import {iris} from '@remotion/transitions/iris';
import React from 'react';
import {AbsoluteFill, Audio, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Hook} from './Hook';
import {Sahna} from './Sahna';
import {Subtitr} from './Subtitr';
import {FPS, HOOK_KADR, hookMatni, Loyiha, OTISH_KADR, rejaTuz} from './reja';
import {Yakun} from './Yakun';

const {fontFamily} = loadFont('normal', {weights: ['600', '800', '900'], subsets: ['latin', 'latin-ext', 'cyrillic']});

// eslint-disable-next-line @typescript-eslint/no-explicit-any
const otishlar = (i: number, w: number, h: number): TransitionPresentation<any> => {
	switch (i % 5) {
		case 0: return fade();
		case 1: return slide({direction: 'from-right'});
		case 2: return wipe({direction: 'from-left'});
		case 3: return iris({width: w, height: h});
		default: return fade();
	}
};

export const Hikoya: React.FC<{loyiha: Loyiha | null}> = ({loyiha}) => {
	const frame = useCurrentFrame();
	const {width, height, durationInFrames} = useVideoConfig();
	if (!loyiha) return <AbsoluteFill style={{background: '#000'}} />;
	const {sahnalar, guruhlar, ovozKadr} = rejaTuz(loyiha);

	// Fon musiqasi: hookda balandroq, nutq ostida pastroq, oxirida so'nadi
	const musiqaOvozi = (f: number) =>
		interpolate(
			f,
			[0, 10, HOOK_KADR - 10, HOOK_KADR + 10, HOOK_KADR + ovozKadr, HOOK_KADR + ovozKadr + 15, durationInFrames - 20, durationInFrames],
			[0, 0.55, 0.55, 0.13, 0.13, 0.4, 0.4, 0],
			{extrapolateLeft: 'clamp', extrapolateRight: 'clamp'},
		);

	return (
		<AbsoluteFill style={{background: '#000', fontFamily}}>
			<TransitionSeries>
				<TransitionSeries.Sequence durationInFrames={HOOK_KADR + OTISH_KADR / 2}>
					<Hook matn={hookMatni(loyiha)} rasmlar={loyiha.rasmlar} />
				</TransitionSeries.Sequence>
				<TransitionSeries.Transition
					presentation={fade()}
					timing={springTiming({config: {damping: 200}, durationInFrames: OTISH_KADR})}
				/>
				{sahnalar.flatMap((s, i) => [
					<TransitionSeries.Sequence key={`s${i}`} durationInFrames={s.kadr}>
						<Sahna rasm={s.rasm} turi={s.turi} />
					</TransitionSeries.Sequence>,
					i < sahnalar.length - 1 ? (
						<TransitionSeries.Transition
							key={`t${i}`}
							presentation={otishlar(i, width, height)}
							timing={linearTiming({durationInFrames: OTISH_KADR})}
						/>
					) : null,
				])}
			</TransitionSeries>

			{/* Kino ko'rinishi: vinyetka */}
			<AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,0.55) 100%)', pointerEvents: 'none'}} />

			<Sequence from={HOOK_KADR} durationInFrames={ovozKadr + 10}>
				<Subtitr guruhlar={guruhlar} />
			</Sequence>

			<Sequence from={HOOK_KADR + ovozKadr - 5}>
				<Yakun />
			</Sequence>

			{/* Yuqoridagi ingichka progress chizig'i */}
			<div
				style={{
					position: 'absolute', top: 0, left: 0, height: Math.max(6, height * 0.006),
					width: `${(frame / durationInFrames) * 100}%`,
					background: 'linear-gradient(90deg,#ffd400,#ff7a00)',
					opacity: frame < HOOK_KADR ? 0 : 0.9,
				}}
			/>

			{/* Ovozlar */}
			<Audio src={staticFile('musiqa.mp3')} volume={musiqaOvozi} loop />
			<Sequence from={HOOK_KADR}>
				<Audio src={staticFile('ovoz.mp3')} />
			</Sequence>
			<Audio src={staticFile('sfx/whoosh.mp3')} volume={0.5} />
			<Sequence from={Math.round(FPS * 0.35)}><Audio src={staticFile('sfx/zarba.mp3')} volume={0.8} /></Sequence>
			<Sequence from={HOOK_KADR - 22}><Audio src={staticFile('sfx/whoosh.mp3')} volume={0.45} /></Sequence>
			<Sequence from={HOOK_KADR - 2}><Audio src={staticFile('sfx/zarba.mp3')} volume={0.5} /></Sequence>
			{sahnalar.slice(1).map((_, i) => {
				const boshi = HOOK_KADR + sahnalar.slice(0, i + 1).reduce((a, s) => a + s.kadr - OTISH_KADR, 0) - OTISH_KADR / 2;
				return (
					<Sequence key={i} from={boshi - 8} durationInFrames={30}>
						<Audio src={staticFile('sfx/whoosh.mp3')} volume={0.12} />
					</Sequence>
				);
			})}
		</AbsoluteFill>
	);
};
