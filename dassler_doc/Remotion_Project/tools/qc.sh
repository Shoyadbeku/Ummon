cd /tmp/claude-0/s/470951329248/scratchpad/proj
for F in fin/*.mp4; do ( b=$(basename $F .mp4)
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration:format=size -of csv=p=0 $F > qc_$b.txt
ffmpeg -hide_banner -i $F -vf "scale=320:-1,blackdetect=d=0.4:pix_th=0.06,freezedetect=n=0.001:d=2.5" -af ebur128=peak=true -f null - > qf_$b.txt 2>&1
grep -oE "black_start.*|freeze_(start|duration).*" qf_$b.txt >> qc_$b.txt; grep -E " I:|Peak:|LRA:" qf_$b.txt | tail -3 >> qc_$b.txt; echo "decode errors: $(grep -ciE 'error|invalid|missing picture' qf_$b.txt)" >> qc_$b.txt
ffmpeg -v error -y -i $F -vn -ac 1 -ar 8000 m_$b.wav ) & done; ffmpeg -v error -y -i ../voice.mp3 -ac 1 -ar 8000 v8.wav; wait
python3 - <<'E'
import numpy as np,wave,glob
r=lambda p:np.frombuffer(wave.open(p).readframes(10**9),'<i2').astype(float)
v=r('v8.wav')
for f in glob.glob('m_*.wav'):
    m=r(f);o=[]
    for t in(5,100,200,300,400,430):
        a=v[t*8000:(t+5)*8000];b=m[(t-1)*8000:(t+6)*8000];n=len(a)+len(b)
        c=np.fft.irfft(np.fft.rfft(b,n)*np.conj(np.fft.rfft(a,n)),n)[:16000];o.append((c.argmax()-8000)/8)
    print(f,'voice offset ms',o)
E
cat qc_*.txt
