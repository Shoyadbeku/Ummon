import React from 'react';
import {AbsoluteFill, random} from 'remotion';
import {H, Particles as P, W} from './data';

/** Screen-space ambient particles. `f` = local frame of the scene, `len` = scene length in frames. */
export const Particles: React.FC<{type: P; f: number; seed: string; card: number[]}> = ({type, f, seed, card}) => {
	if (type === 'none') return null;
	const r = (i: number, k: string) => random(`${seed}-${type}-${i}-${k}`);

	if (type === 'rays') {
		const rot = -18 + Math.sin(f / 40) * 6;
		return (
			<AbsoluteFill style={{mixBlendMode: 'screen', opacity: 0.55, pointerEvents: 'none'}}>
				<div
					style={{
						position: 'absolute',
						left: -W * 0.5,
						top: -H * 0.35,
						width: W * 2,
						height: H * 1.2,
						transform: `rotate(${rot}deg)`,
						transformOrigin: '50% 0%',
						background:
							'repeating-conic-gradient(from 160deg at 50% 0%, rgba(255,220,150,0.0) 0deg, rgba(255,214,140,0.22) 4deg, rgba(255,220,150,0.0) 9deg, rgba(255,220,150,0.0) 14deg)',
						maskImage: 'linear-gradient(to bottom, black 0%, transparent 75%)',
						WebkitMaskImage: 'linear-gradient(to bottom, black 0%, transparent 75%)',
						filter: 'blur(6px)',
					}}
				/>
			</AbsoluteFill>
		);
	}

	const counts: Record<string, number> = {embers: 55, dust: 26, snow: 110, stars: 26, gold: 40};
	const n = counts[type];
	const items = [];
	for (let i = 0; i < n; i++) {
		const sx = r(i, 'x') * W;
		const sy = r(i, 'y') * H;
		const sp = 0.4 + r(i, 's') * 1.2;
		const size = r(i, 'z');
		let x = 0,
			y = 0,
			style: React.CSSProperties = {};
		if (type === 'embers') {
			y = (sy - f * (5 + sp * 6)) % H;
			if (y < 0) y += H;
			x = sx + Math.sin(f / (12 + sp * 8) + i) * 30;
			const d = 3 + size * 7;
			const fl = 0.5 + 0.5 * Math.sin(f * 0.6 + i * 3);
			style = {
				width: d,
				height: d,
				borderRadius: '50%',
				background: size > 0.6 ? '#fff1b0' : '#ff9a2e',
				boxShadow: `0 0 ${d * 2}px ${d}px rgba(255,120,20,${0.45 * fl})`,
				opacity: 0.35 + 0.65 * fl,
			};
		} else if (type === 'snow') {
			y = (sy + f * (3 + sp * 5)) % H;
			x = (sx + f * (1.5 + sp) + Math.sin(f / 20 + i) * 25) % W;
			const d = 2 + size * 8;
			style = {
				width: d,
				height: d,
				borderRadius: '50%',
				background: 'white',
				opacity: 0.45 + size * 0.5,
				filter: size > 0.8 ? 'blur(2px)' : undefined,
			};
		} else if (type === 'dust') {
			x = (sx + f * (1 + sp * 2.5)) % (W + 300) - 150;
			y = sy + Math.sin(f / 30 + i) * 20;
			const d = 80 + size * 240;
			style = {
				width: d,
				height: d,
				borderRadius: '50%',
				background: 'radial-gradient(circle, rgba(214,170,110,0.35) 0%, rgba(214,170,110,0) 70%)',
				opacity: 0.55,
			};
		} else if (type === 'gold') {
			y = (sy - f * (1 + sp * 1.5)) % H;
			if (y < 0) y += H;
			x = sx + Math.sin(f / 25 + i) * 18;
			const d = 3 + size * 6;
			const tw = 0.5 + 0.5 * Math.sin(f * 0.25 + i * 7);
			style = {
				width: d,
				height: d,
				borderRadius: '50%',
				background: '#ffe39a',
				boxShadow: `0 0 ${d * 3}px ${d}px rgba(255,200,80,${0.4 * tw})`,
				opacity: 0.2 + 0.8 * tw,
			};
		} else if (type === 'stars') {
			const [L, T, R, B] = card;
			x = L + r(i, 'cx') * (R - L);
			y = T + r(i, 'cy') * (B - T) * 0.55;
			const tw = Math.max(0, Math.sin(f * 0.18 + i * 5));
			const d = 10 + size * 26;
			style = {
				width: d,
				height: d,
				opacity: tw,
				background:
					'radial-gradient(circle, white 0 8%, transparent 9%), linear-gradient(90deg, transparent 46%, rgba(255,255,255,0.9) 50%, transparent 54%), linear-gradient(0deg, transparent 46%, rgba(255,255,255,0.9) 50%, transparent 54%)',
				filter: 'drop-shadow(0 0 6px rgba(180,210,255,0.9))',
				transform: `rotate(${f * 2 + i * 30}deg) scale(${0.6 + tw * 0.6})`,
			};
		}
		items.push(<div key={i} style={{position: 'absolute', left: x, top: y, ...style}} />);
	}
	return <AbsoluteFill style={{pointerEvents: 'none', mixBlendMode: type === 'dust' ? 'normal' : 'screen'}}>{items}</AbsoluteFill>;
};
