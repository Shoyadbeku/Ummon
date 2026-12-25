# usage: qc.sh <original voice mp3> <mp4>...   run from Remotion_Project
V=$1; shift; mkdir -p qc_out
ffmpeg -v error -y -i "$V" -ac 1 -ar 8000 qc_out/v8.wav
for F in "$@"; do ( b=$(basename "$F" .mp4)
ffprobe -v error -show_entries stream=codec_name,profile,level,pix_fmt,width,height,r_frame_rate,nb_frames,duration:format=size -of default=nw=1 "$F" > qc_out/$b.txt
ffmpeg -hide_banner -nostats -i "$F" -vf "scale=320:-1,blackdetect=d=0.3:pix_th=0.06,freezedetect=n=0.001:d=2.5" -af ebur128=peak=true -f null - > qc_out/$b.log 2>&1
grep -oE "black_start.*|freeze_(start|duration).*" qc_out/$b.log >> qc_out/$b.txt; grep -E " I:|Peak:|LRA:" qc_out/$b.log | tail -3 >> qc_out/$b.txt; echo "decode errors: $(grep -ciE 'error|invalid|missing picture' qc_out/$b.log)" >> qc_out/$b.txt
ffmpeg -v error -y -i "$F" -vn -ac 1 -ar 8000 "qc_out/m_$b.wav" ) & done; wait
python3 tools/offset.py; cat qc_out/*.txt
