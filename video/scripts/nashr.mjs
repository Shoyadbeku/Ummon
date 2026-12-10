// Tayyor videoni saytga qo'shadi: ../videolar/<nom>.mp4, poster va royxat.json
// Foydalanish: npm run nashr -- "Video nomi"
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.resolve(import.meta.dirname, '..');
const SAYT = path.resolve(ROOT, '..', 'videolar');
const manba = path.join(ROOT, 'out', 'hikoya.mp4');
if (!fs.existsSync(manba)) throw new Error('out/hikoya.mp4 yo\'q: avval npm run render');
const nom = process.argv[2] || 'Hikoya';
const slug = nom.toLowerCase().normalize('NFKD').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'hikoya';
const sana = new Date().toISOString().slice(0, 10);
const fayl = `${slug}-${sana}.mp4`;

fs.mkdirSync(SAYT, {recursive: true});
// faststart: brauzerda to'liq yuklanmasdan ijro boshlanadi
execFileSync('ffmpeg', ['-y', '-v', 'error', '-i', manba, '-c', 'copy', '-movflags', '+faststart', path.join(SAYT, fayl)]);
execFileSync('ffmpeg', ['-y', '-v', 'error', '-ss', '1.2', '-i', manba, '-frames:v', '1', '-vf', 'scale=1280:-2', '-q:v', '4', path.join(SAYT, fayl.replace('.mp4', '.jpg'))]);
const [w, h, d] = execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration', '-of', 'csv=p=0:s=,', manba])
	.toString().trim().split(/[\n,]/).filter(Boolean).map(Number);

const royxatFayl = path.join(SAYT, 'royxat.json');
const royxat = fs.existsSync(royxatFayl) ? JSON.parse(fs.readFileSync(royxatFayl, 'utf8')) : [];
const yozuv = {
	nom, sana, fayl: `videolar/${fayl}`, poster: `videolar/${fayl.replace('.mp4', '.jpg')}`,
	olcham: `${w}×${h}`, davomiylik: Math.round(d), hajm: fs.statSync(path.join(SAYT, fayl)).size,
};
fs.writeFileSync(royxatFayl, JSON.stringify([yozuv, ...royxat.filter((v) => v.fayl !== yozuv.fayl)], null, 2) + '\n');
console.log(`Saytga qo'shildi: ${yozuv.fayl}`);
