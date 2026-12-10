import React from 'react';
import {AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

// Hook: tez kesilgan rasmlar, "zarba" zoomi, oq chaqnash va so'zma-so'z chiqadigan katta matn
export const Hook: React.FC<{matn: string; rasmlar: string[]}> = ({matn, rasmlar}) => {
	const frame = useCurrentFrame();
	const {fps, width, height} = useVideoConfig();
	const kesim = 9; // har bir tezkor kadr ~0.3 s
	const tanlov = rasmlar.length > 1 ? [...rasmlar.slice(1), rasmlar[0]] : rasmlar;
	const indeks = Math.floor(frame / kesim) % tanlov.length;
	const ichki = frame % kesim;
	const zarba = interpolate(ichki, [0, kesim], [1.35, 1.12]);
	const silkinish = Math.sin(frame * 2.7) * interpolate(frame, [8, 20], [10, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
	const chaqnash = interpolate(frame, [9, 11, 16], [0, 0.85, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

	const sozlar = matn.split(/\s+/).filter(Boolean);
	const vertikal = height > width;
	const shrift = Math.min(width, height) * (sozlar.length > 5 ? 0.11 : 0.135) * (vertikal ? 1.15 : 1);

	return (
		<AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
			<Img
				src={staticFile(tanlov[indeks])}
				style={{
					width: '100%', height: '100%', objectFit: 'cover',
					transform: `scale(${zarba}) translateX(${silkinish}px)`,
					filter: 'brightness(0.5) contrast(1.25) saturate(1.3)',
				}}
			/>
			<AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.1), rgba(0,0,0,0.65))'}} />
			<AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', padding: '0 8%'}}>
				<div style={{display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: `${shrift * 0.08}px ${shrift * 0.35}px`, maxWidth: vertikal ? '95%' : '85%'}}>
					{sozlar.map((s, i) => {
						const p = spring({frame: frame - 10 - i * 4, fps, config: {damping: 11, stiffness: 180}});
						const urgu = i === sozlar.length - 1 || s.length > 7;
						return (
							<span
								key={i}
								style={{
									fontSize: shrift, fontWeight: 900, lineHeight: 1.12, textTransform: 'uppercase',
									color: urgu ? '#ffd400' : '#fff',
									transform: `scale(${0.4 + 0.6 * p}) translateY(${(1 - p) * 40}px)`,
									opacity: p,
									textShadow: '0 6px 30px rgba(0,0,0,0.8), 0 0 2px #000',
									WebkitTextStroke: `${Math.max(2, shrift * 0.02)}px rgba(0,0,0,0.6)`,
									paintOrder: 'stroke fill',
								}}
							>
								{s}
							</span>
						);
					})}
				</div>
			</AbsoluteFill>
			<AbsoluteFill style={{background: '#fff', opacity: chaqnash}} />
		</AbsoluteFill>
	);
};
