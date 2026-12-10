// Montaj rejasi: hook, sahnalar (rasmlar) va subtitr guruhlarini ovoz vaqtlariga moslaydi.
export const FPS = 30;
export const HOOK_KADR = Math.round(FPS * 3.2); // hook davomiyligi (ovozdan oldin)
export const OXIR_KADR = Math.round(FPS * 2.5); // yakuniy kadr
export const OTISH_KADR = 18; // sahnalar orasidagi o'tish

export type Soz = {text: string; startMs: number; endMs: number};
export type Loyiha = {
	format: string;
	ovozSoniya: number;
	rasmlar: string[];
	sozlar: Soz[];
	hook: string | null;
};
export type Sahna = {rasm: string; kadr: number; turi: number};
export type Guruh = {sozlar: Soz[]; startMs: number; endMs: number};

const gapOxiri = (s: string) => /[.!?…]["»”)]*$/.test(s);

// Hook matni: berilgan bo'lsa o'sha, bo'lmasa birinchi gap (eng ko'pi 6 so'z)
export const hookMatni = (l: Loyiha) => {
	if (l.hook) return l.hook;
	const gap: string[] = [];
	for (const s of l.sozlar) {
		gap.push(s.text);
		if (gapOxiri(s.text) || gap.length >= 6) break;
	}
	return gap.join(' ').replace(/[.,;:]+$/, '');
};

export const rejaTuz = (l: Loyiha) => {
	const ovozKadr = Math.ceil(l.ovozSoniya * FPS);
	const n = l.rasmlar.length;
	// Kesish nuqtalari: tekis taqsimlanadi, keyin eng yaqin gap oxiriga (yoki so'zlar orasidagi pauzaga) suriladi
	const nomzodlar = l.sozlar
		.map((s, i) => {
			const keyingi = l.sozlar[i + 1];
			const pauza = keyingi ? keyingi.startMs - s.endMs : 1000;
			const ball = (gapOxiri(s.text) ? 2 : /[,;:—]$/.test(s.text) ? 1 : 0) + Math.min(pauza / 400, 1.5);
			return {ms: keyingi ? (s.endMs + keyingi.startMs) / 2 : s.endMs, ball};
		})
		.filter((x) => x.ball >= 0.5);
	const slot = l.ovozSoniya * 1000 / n;
	const chegaralar = [0];
	for (let i = 1; i < n; i++) {
		const maqsad = i * slot;
		let eng = {ms: maqsad, qiymat: 0};
		for (const c of nomzodlar) {
			const masofa = Math.abs(c.ms - maqsad) / slot;
			if (masofa > 0.4 || c.ms <= chegaralar[i - 1] + slot * 0.5) continue;
			const qiymat = c.ball - masofa * 4;
			if (qiymat > eng.qiymat) eng = {ms: c.ms, qiymat};
		}
		chegaralar.push(eng.ms);
	}
	chegaralar.push(l.ovozSoniya * 1000);
	const kadrlar = chegaralar.map((ms) => Math.round((ms / 1000) * FPS));
	kadrlar[kadrlar.length - 1] = ovozKadr;

	const sahnalar: Sahna[] = l.rasmlar.map((rasm, i) => ({
		rasm,
		// TransitionSeries'da o'tish ikki sahnani ustma-ust qo'yadi: o'tish kesish nuqtasi atrofida markazlashadi
		kadr: kadrlar[i + 1] - kadrlar[i] + (i === n - 1 ? OXIR_KADR + OTISH_KADR / 2 : OTISH_KADR),
		turi: i,
	}));

	// Subtitr guruhlari: 2–4 so'z, gap oxirida yoki uzun pauzada uziladi
	const guruhlar: Guruh[] = [];
	let joriy: Soz[] = [];
	l.sozlar.forEach((s, i) => {
		joriy.push(s);
		const keyingi = l.sozlar[i + 1];
		const uzunlik = joriy.map((x) => x.text).join(' ').length;
		const uz =
			!keyingi || gapOxiri(s.text) || joriy.length >= 4 || uzunlik > 22 || keyingi.startMs - s.endMs > 450 ||
			(/[,;:]$/.test(s.text) && joriy.length >= 2);
		if (uz) {
			guruhlar.push({sozlar: joriy, startMs: joriy[0].startMs, endMs: Math.max(s.endMs, keyingi ? Math.min(keyingi.startMs, s.endMs + 400) : s.endMs + 600)});
			joriy = [];
		}
	});

	return {ovozKadr, sahnalar, guruhlar, jamiKadr: HOOK_KADR + ovozKadr + OXIR_KADR};
};
