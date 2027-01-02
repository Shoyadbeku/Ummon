"""Ovoz: asl diktor yozuvi (tozalash, EQ, de-ess, kompressiya) + musiqa (ovoz ostida pasayadi) + SFX.
Ovoz vaqt bo'yicha umuman siljitilmaydi va so'zlar o'zgartirilmaydi.
python mix.py ovoz.mp3 ish_papkasi chiqish.wav"""
import json, subprocess, sys
src, W, out = sys.argv[1:4]
def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
def meas(f, I):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", f"loudnorm=I={I}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    return json.loads(r[r.rindex("{"):r.rindex("}") + 1])
ff("-i", src, "-af", "aresample=48000:resampler=soxr,highpass=f=75:poles=2,afftdn=nr=9:nf=-48:tn=1,atrim=start=0.033,asetpts=PTS-STARTPTS,equalizer=f=250:t=q:w=1.1:g=-2.5,equalizer=f=3200:t=q:w=1:g=2.2,equalizer=f=9500:t=h:w=1:g=1.5,deesser=i=0.4:m=0.5:f=0.5,acompressor=threshold=-24dB:ratio=2.6:attack=8:release=120:makeup=2,acompressor=threshold=-12dB:ratio=4:attack=2:release=60", "-ac", "1", f"{W}/v0.wav")
g = -16.5 - float(meas(f"{W}/v0.wav", -16)["input_i"])
ff("-i", f"{W}/v0.wav", "-i", f"{W}/music.wav", "-i", f"{W}/sfx.wav", "-filter_complex",
   f"[0]volume={g:.2f}dB,alimiter=limit=0.9:level=0,pan=stereo|c0=c0|c1=c0,asplit=2[v][sc];[1]volume=0.44,equalizer=f=2500:t=q:w=1.2:g=-3[m];[m][sc]sidechaincompress=threshold=0.045:ratio=4:attack=60:release=650:knee=4[md];[2]volume=0.42[s];[v][md][s]amix=inputs=3:normalize=0:duration=first,apad,atrim=0:522[o]",
   "-map", "[o]", "-ar", "48000", f"{W}/pre.wav")
m = meas(f"{W}/pre.wav", -14)
ff("-i", f"{W}/pre.wav", "-af", f"volume={-14 - float(m['input_i']):.2f}dB,aresample=192000,alimiter=limit=0.70:attack=3:release=60:level=0,aresample=48000,afade=t=out:st=521.4:d=0.6", "-ar", "48000", "-c:a", "pcm_s16le", out)
print({k: meas(out, -14)[k] for k in ("input_i", "input_tp", "input_lra")}, "ovoz kuchi", round(g, 1))
