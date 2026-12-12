import boxes from './boxes.json';

export const FPS = 30;
export const W = 1080;
export const H = 1920;
/** Source images are 1449x2576; scale factor to the 1080x1920 frame. */
export const K = W / 1449;
export const TOTAL_SEC = 67.5;

export type Transition = 'zoom' | 'whipL' | 'whipR' | 'whipU' | 'whipD' | 'fade';
export type Particles = 'none' | 'embers' | 'dust' | 'snow' | 'stars' | 'rays' | 'gold';

export type Scene = {
	img: string;
	/** card box in source-image pixels [L, T, R, B] */
	box: number[];
	start: number; // seconds
	end: number; // seconds
	/** how this scene enters (the cut into it) */
	enter: Transition;
	year?: number;
	label?: string;
	particles: Particles;
	/** stronger camera shake on card impact (battles) */
	heavy?: boolean;
};

const cuts = [0, 5.2, 9.0, 12.0, 18.4, 24.1, 30.6, 34.6, 40.5, 45.3, 52.1, 54.96, 59.0, 64.1, TOTAL_SEC];

const meta: Omit<Scene, 'img' | 'box' | 'start' | 'end'>[] = [
	{enter: 'zoom', particles: 'gold'},
	{enter: 'zoom', year: 1336, label: 'KESH', particles: 'dust'},
	{enter: 'fade', label: 'SHAHRISABZ', particles: 'gold'},
	{enter: 'zoom', year: 1370, label: 'SAMARQAND — POYTAXT', particles: 'gold'},
	{enter: 'whipD', year: 1398, label: 'DEHLI', particles: 'embers', heavy: true},
	{enter: 'whipL', year: 1402, label: 'ANQARA JANGI', particles: 'dust', heavy: true},
	{enter: 'whipR', year: 1404, label: 'XITOY YURISHI', particles: 'snow'},
	{enter: 'whipL', year: 1405, label: "O'TROR", particles: 'snow'},
	{enter: 'zoom', label: "ULUG'BEK RASADXONASI", particles: 'stars'},
	{enter: 'whipD', year: 1526, label: 'BOBURIYLAR IMPERIYASI', particles: 'dust'},
	{enter: 'whipU', label: 'REGISTON · YUNESKO', particles: 'rays'},
	{enter: 'fade', label: "GO'RI AMIR MAQBARASI", particles: 'rays'},
	{enter: 'zoom', particles: 'rays'},
	{enter: 'zoom', particles: 'gold'},
];

export const scenes: Scene[] = meta.map((m, i) => {
	const id = `s${String(i + 1).padStart(2, '0')}`;
	return {
		...m,
		img: `img/${id}.jpg`,
		box: (boxes as Record<string, number[]>)[id],
		start: cuts[i],
		end: cuts[i + 1],
	};
});

export const sec = (s: number) => Math.round(s * FPS);
