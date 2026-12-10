import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';

// Yakun: tasvir qorayadi va "Obuna bo'ling" chaqirig'i chiqadi
export const Yakun: React.FC = () => {
	const frame = useCurrentFrame();
	const {fps, width, height} = useVideoConfig();
	const qorayish = interpolate(frame, [0, 25], [0, 0.75], {extrapolateRight: 'clamp'});
	const p = spring({frame: frame - 12, fps, config: {damping: 12}});
	const shrift = Math.min(width, height) * 0.075;
	const matn = process.env.REMOTION_OXIR ?? "Obuna bo‘ling!";
	return (
		<AbsoluteFill style={{background: `rgba(0,0,0,${qorayish})`, justifyContent: 'center', alignItems: 'center'}}>
			<div style={{fontSize: shrift, fontWeight: 900, color: '#fff', transform: `scale(${p})`, opacity: p, textShadow: '0 6px 30px rgba(0,0,0,0.8)'}}>
				{matn}
			</div>
			<div style={{marginTop: shrift * 0.4, height: shrift * 0.12, width: interpolate(p, [0, 1], [0, shrift * 5]), background: '#ffd400', borderRadius: 99}} />
		</AbsoluteFill>
	);
};
