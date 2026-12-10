import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {Guruh} from './reja';

// Ovozga so'zma-so'z mos subtitr: aytilayotgan so'z sariq bo'lib "sakraydi"
export const Subtitr: React.FC<{guruhlar: Guruh[]}> = ({guruhlar}) => {
	const frame = useCurrentFrame();
	const {fps, width, height} = useVideoConfig();
	const ms = (frame / fps) * 1000;
	const g = guruhlar.find((x) => ms >= x.startMs && ms < x.endMs);
	if (!g) return null;
	const boshKadr = (g.startMs / 1000) * fps;
	const kirish = spring({frame: frame - boshKadr, fps, config: {damping: 14, stiffness: 220}});
	const vertikal = height > width;
	const shrift = Math.min(width, height) * (vertikal ? 0.088 : 0.068);

	return (
		<AbsoluteFill style={{justifyContent: vertikal ? 'center' : 'flex-end', alignItems: 'center', paddingBottom: vertikal ? 0 : height * 0.09, paddingTop: vertikal ? height * 0.35 : 0}}>
			<div
				style={{
					display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: `${shrift * 0.05}px ${shrift * 0.42}px`, maxWidth: '86%',
					transform: `scale(${interpolate(kirish, [0, 1], [0.82, 1])}) translateY(${(1 - kirish) * 18}px)`,
					opacity: kirish,
				}}
			>
				{g.sozlar.map((s, i) => {
					const faol = ms >= s.startMs && ms < (g.sozlar[i + 1]?.startMs ?? g.endMs);
					const aytilgan = ms >= s.startMs;
					const pop = spring({frame: frame - (s.startMs / 1000) * fps, fps, config: {damping: 10, stiffness: 300}, durationInFrames: 8});
					return (
						<span
							key={i}
							style={{
								fontSize: shrift, fontWeight: 800, lineHeight: 1.2,
								color: faol ? '#ffd400' : aytilgan ? '#fff' : 'rgba(255,255,255,0.85)',
								transform: `scale(${faol ? 1 + 0.07 * pop : 1})`,
								display: 'inline-block',
								textShadow: '0 4px 18px rgba(0,0,0,0.9), 0 0 3px #000',
								WebkitTextStroke: `${Math.max(2, shrift * 0.06)}px #000`,
								paintOrder: 'stroke fill',
							}}
						>
							{s.text}
						</span>
					);
				})}
			</div>
		</AbsoluteFill>
	);
};
