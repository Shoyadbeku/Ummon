import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

// Har bir rasm uchun Ken Burns harakati: navbat bilan yaqinlashish, uzoqlashish va yonga siljish
const HARAKATLAR = [
	{s: [1.05, 1.22], x: [0, 0], y: [0, -2]},
	{s: [1.22, 1.06], x: [-3, 3], y: [0, 0]},
	{s: [1.08, 1.2], x: [3, -2], y: [2, -1]},
	{s: [1.2, 1.08], x: [0, 0], y: [-3, 2]},
	{s: [1.1, 1.25], x: [-2, 2], y: [2, 0]},
];

export const Sahna: React.FC<{rasm: string; turi: number}> = ({rasm, turi}) => {
	const frame = useCurrentFrame();
	const {durationInFrames} = useVideoConfig();
	const h = HARAKATLAR[turi % HARAKATLAR.length];
	const t = interpolate(frame, [0, durationInFrames], [0, 1], {easing: Easing.inOut(Easing.sin), extrapolateRight: 'clamp'});
	const lerp = ([a, b]: number[]) => a + (b - a) * t;
	const src = staticFile(rasm);
	return (
		<AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
			{/* Rasm nisbati video bilan mos kelmasa: orqada xira kattalashtirilgan nusxa */}
			<Img src={src} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', filter: 'blur(40px) brightness(0.55) saturate(1.2)', transform: 'scale(1.2)'}} />
			<Img
				src={src}
				style={{
					position: 'absolute', width: '100%', height: '100%', objectFit: 'contain',
					transform: `scale(${lerp(h.s)}) translate(${lerp(h.x)}%, ${lerp(h.y)}%)`,
					filter: 'contrast(1.06) saturate(1.1)',
				}}
			/>
		</AbsoluteFill>
	);
};
