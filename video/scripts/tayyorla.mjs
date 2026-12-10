// Kirish fayllarini Remotion uchun tayyorlaydi:
//   kirish/*.mp3|wav|m4a|ogg|opus   -> ovoz (birinchisi; "musiqa" so'zi bor fayl fon musiqasi hisoblanadi)
//   kirish/*.zip                    -> rasmlar (nom tartibida)
//   kirish/*.jpg|png|webp           -> qo'shimcha rasmlar
// Natija: public/ovoz.mp3, public/musiqa.mp3, public/rasmlar/*, public/loyiha.json
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import {
	downloadWhisperModel,
	installWhisperCpp,
	toCaptions,
	transcribe,
} from '@remotion/install-whisper-cpp';

const ROOT = path.resolve(import.meta.dirname, '..');
const KIRISH = path.join(ROOT, 'kirish');
const PUBLIC = path.join(ROOT, 'public');
const RASMLAR = path.join(PUBLIC, 'rasmlar');
const ISH = path.join(ROOT, '.ish');
const MODEL = process.env.WHISPER_MODEL || 'large-v3-turbo';
const TIL = process.env.TIL || 'uz';
const FORMAT = process.env.FORMAT || '16:9';

const AUDIO = /\.(mp3|wav|m4a|ogg|opus|aac|flac|webm|mp4)$/i;
const RASM = /\.(jpe?g|png|webp|avif|bmp)$/i;
const tabiiy = (a, b) => a.localeCompare(b, undefined, {numeric: true, sensitivity: 'base'});
const ff = (...args) => execFileSync('ffmpeg', ['-y', '-v', 'error', ...args], {stdio: 'inherit'});
const davomiylik = (f) =>
	Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).toString().trim());

fs.mkdirSync(ISH, {recursive: true});
fs.rmSync(RASMLAR, {recursive: true, force: true});
fs.mkdirSync(RASMLAR, {recursive: true});
if (!fs.existsSync(KIRISH)) throw new Error(`"${KIRISH}" papkasi yo'q: ovoz va zip faylni shu yerga qo'ying.`);
const fayllar = fs.readdirSync(KIRISH).sort(tabiiy);

// 1. Ovoz va musiqa
const audiolar = fayllar.filter((f) => AUDIO.test(f));
const musiqaFayl = audiolar.find((f) => /musiqa|music|fon|bg/i.test(f));
const ovozFayl = audiolar.find((f) => f !== musiqaFayl);
if (!ovozFayl) throw new Error('kirish/ papkasida ovoz fayli topilmadi.');
console.log(`Ovoz: ${ovozFayl}`);
// Ovozni tozalash: past chastotali shovqinni kesish, balandlikni -16 LUFS ga keltirish
ff('-i', path.join(KIRISH, ovozFayl), '-af', 'highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '44100', '-ac', '2', '-b:a', '192k', path.join(PUBLIC, 'ovoz.mp3'));
ff('-i', path.join(PUBLIC, 'ovoz.mp3'), '-ar', '16000', '-ac', '1', '-c:a', 'pcm_s16le', path.join(ISH, 'ovoz16k.wav'));
const ovozSoniya = davomiylik(path.join(PUBLIC, 'ovoz.mp3'));

if (musiqaFayl) {
	console.log(`Fon musiqasi: ${musiqaFayl}`);
	ff('-i', path.join(KIRISH, musiqaFayl), '-af', 'loudnorm=I=-20', '-ar', '44100', '-ac', '2', '-b:a', '160k', path.join(PUBLIC, 'musiqa.mp3'));
} else {
	console.log('Fon musiqasi berilmadi: mualliflik huquqisiz ambient musiqa yaratilmoqda.');
	const t = Math.ceil(ovozSoniya + 8);
	// Am - F - C - G akkordlari, yumshoq "pad" tovushi + sekin puls
	const akkordlar = [
		[220.0, 261.63, 329.63],
		[174.61, 220.0, 261.63],
		[130.81, 196.0, 261.63],
		[196.0, 246.94, 293.66],
	];
	const qism = 6;
	const ifoda = akkordlar
		.map((a, i) => {
			const shart = `between(mod(t\\,${qism * 4})\\,${i * qism}\\,${(i + 1) * qism})`;
			return a.map((f) => `${shart}*(sin(2*PI*${f}*t)+0.35*sin(2*PI*${f * 2}*t))`).join('+');
		})
		.join('+');
	ff(
		'-f', 'lavfi', '-i', `aevalsrc='0.06*(${ifoda})*(0.75+0.25*sin(2*PI*0.5*t))':s=44100:d=${t}`,
		'-f', 'lavfi', '-i', `anoisesrc=c=pink:a=0.015:d=${t}:r=44100`,
		'-filter_complex', '[0][1]amix=inputs=2:normalize=0,lowpass=f=1800,aecho=0.8:0.7:400|700:0.35|0.25,afade=t=in:d=3,loudnorm=I=-22,aformat=channel_layouts=stereo[a]',
		'-map', '[a]', '-b:a', '160k', path.join(PUBLIC, 'musiqa.mp3'),
	);
}

// Hook va o'tishlar uchun ovoz effektlari (sintez qilinadi, litsenziya muammosi yo'q)
fs.mkdirSync(path.join(PUBLIC, 'sfx'), {recursive: true});
ff('-f', 'lavfi', '-i', 'anoisesrc=c=white:a=0.6:d=0.9:r=44100', '-af',
	"bandpass=f=1200:w=1800,volume='if(lt(t,0.55),t/0.55,1-(t-0.55)/0.35)':eval=frame,afade=t=out:st=0.6:d=0.3,aformat=channel_layouts=stereo",
	'-b:a', '128k', path.join(PUBLIC, 'sfx', 'whoosh.mp3'));
ff('-f', 'lavfi', '-i', "aevalsrc='0.9*sin(2*PI*(45+60*exp(-8*t))*t)*exp(-3*t)':s=44100:d=1.6", '-af',
	'aformat=channel_layouts=stereo', '-b:a', '128k', path.join(PUBLIC, 'sfx', 'zarba.mp3'));

// 2. Rasmlar: zip(lar) va alohida rasmlar
let rasmlar = [];
for (const zip of fayllar.filter((f) => /\.zip$/i.test(f))) {
	const ichi = path.join(ISH, 'zip', path.parse(zip).name);
	fs.rmSync(ichi, {recursive: true, force: true});
	fs.mkdirSync(ichi, {recursive: true});
	execFileSync('unzip', ['-q', '-o', path.join(KIRISH, zip), '-d', ichi]);
	const yur = (d) =>
		fs.readdirSync(d, {withFileTypes: true}).flatMap((e) => {
			const p = path.join(d, e.name);
			if (e.name.startsWith('.') || e.name === '__MACOSX') return [];
			return e.isDirectory() ? yur(p) : RASM.test(e.name) ? [p] : [];
		});
	rasmlar.push(...yur(ichi).sort((a, b) => tabiiy(path.relative(ichi, a), path.relative(ichi, b))));
}
rasmlar.push(...fayllar.filter((f) => RASM.test(f)).map((f) => path.join(KIRISH, f)));
if (rasmlar.length === 0) throw new Error('Rasm topilmadi: zip faylni kirish/ papkasiga qo\'ying.');
const rasmNomlari = rasmlar.map((r, i) => {
	const nom = `${String(i + 1).padStart(3, '0')}.jpg`;
	// Hammasini JPG ga, uzun tomoni 2400px gacha (Ken Burns zoom uchun zaxira bilan)
	ff('-i', r, '-vf', "scale='min(2400,iw)':-2:flags=lanczos", '-q:v', '3', path.join(RASMLAR, nom));
	return `rasmlar/${nom}`;
});
console.log(`Rasmlar: ${rasmNomlari.length} ta`);

// 3. Nutqni so'zma-so'z vaqtlari bilan matnga aylantirish (whisper.cpp)
const whisperDir = path.join(ROOT, '.whisper');
await installWhisperCpp({to: whisperDir, version: '1.7.4'});
await downloadWhisperModel({folder: whisperDir, model: MODEL});
const {transcription} = await transcribe({
	inputPath: path.join(ISH, 'ovoz16k.wav'),
	whisperPath: whisperDir,
	whisperCppVersion: '1.7.4',
	model: MODEL,
	language: TIL,
	tokenLevelTimestamps: true,
	splitOnWord: true,
	printOutput: false,
});
const {captions} = toCaptions({whisperCppOutput: {transcription}});
let sozlar = captions
	.map((c) => ({text: c.text.trim(), startMs: c.startMs, endMs: c.endMs}))
	.filter((c) => c.text && !/^\[.*\]$/.test(c.text));

// kirish/matn.txt berilgan bo'lsa: subtitr imlosi shu matndan olinadi, vaqtlar esa Whisperdan.
// Har ikki matn harflar ketma-ketligi sifatida solishtiriladi va har bir so'z nisbiy o'rni bo'yicha vaqtga bog'lanadi.
const matnFayl = fayllar.find((f) => /\.txt$/i.test(f));
if (matnFayl && sozlar.length) {
	const harf = (s) => s.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');
	const vaqtlar = []; // Whisper matnidagi har bir harfning vaqti
	for (const s of sozlar) {
		const h = harf(s.text);
		for (let i = 0; i < h.length; i++) vaqtlar.push(s.startMs + ((s.endMs - s.startMs) * i) / Math.max(1, h.length));
	}
	const matnSozlar = fs.readFileSync(path.join(KIRISH, matnFayl), 'utf8').split(/\s+/).filter((w) => harf(w));
	const jami = matnSozlar.reduce((a, w) => a + harf(w).length, 0);
	const vaqt = (ulush) => vaqtlar[Math.min(vaqtlar.length - 1, Math.max(0, Math.round(ulush * (vaqtlar.length - 1))))];
	let o = 0;
	const yangi = matnSozlar.map((w) => {
		const startMs = Math.round(vaqt(o / jami));
		o += harf(w).length;
		return {text: w, startMs, endMs: Math.round(vaqt(o / jami))};
	});
	for (let i = 0; i < yangi.length - 1; i++) yangi[i].endMs = Math.min(Math.max(yangi[i].endMs, yangi[i].startMs + 80), yangi[i + 1].startMs);
	console.log(`Subtitr matni ${matnFayl} dan olindi (${yangi.length} so'z).`);
	sozlar = yangi;
}
fs.writeFileSync(path.join(ISH, 'matn.txt'), sozlar.map((s) => s.text).join(' '));
console.log(`So'zlar: ${sozlar.length} ta`);

fs.writeFileSync(
	path.join(PUBLIC, 'loyiha.json'),
	JSON.stringify({format: FORMAT, ovozSoniya, rasmlar: rasmNomlari, sozlar, hook: process.env.HOOK || null}, null, 1),
);
console.log('Tayyor: public/loyiha.json. Endi: npm run render');
