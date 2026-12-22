"""Final mix. Usage: python mix.py work_dir out.wav   (work_dir: voice_clean.wav, music.wav, sfx.wav)
The narration is the original recording: only cleaned and levelled, never cut, moved or re-voiced."""
import json,subprocess,sys
w,out=sys.argv[1:3];D='529.5'
run=lambda a:subprocess.run(['ffmpeg','-v','error','-y',*a],check=True)
run(['-i',f'{w}/voice_clean.wav','-i',f'{w}/music.wav','-i',f'{w}/sfx.wav','-filter_complex',
 f'[0]apad=whole_dur={D},aformat=channel_layouts=stereo,asplit=2[v][sc];[1]volume=0.34[m];[m][sc]sidechaincompress=threshold=0.04:ratio=4:attack=60:release=600:knee=4[md];[2]volume=0.42[s];[v][md][s]amix=inputs=3:normalize=0:duration=first[o]',
 '-map','[o]','-ar','48000','-ac','2',f'{w}/pre.wav'])
e=subprocess.run(['ffmpeg','-hide_banner','-i',f'{w}/pre.wav','-af','loudnorm=I=-14:TP=-1:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
m=json.loads(e[e.rindex('{'):e.rindex('}')+1])
run(['-i',f'{w}/pre.wav','-af',f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000",'-ar','48000',out])
print(m['input_i'],m['input_tp'])
