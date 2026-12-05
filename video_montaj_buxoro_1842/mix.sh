ffmpeg -v error -y -i voice.mp3 -i music.wav -i amb.wav -i sfx.wav -filter_complex "
[0:a]aresample=48000,adelay=6000,apad,pan=stereo|c0=c0|c1=c0,asplit=3[v][vk][vk2];
[1:a]volume=-8dB[m];[2:a]volume=2dB[am];[m][am]amix=inputs=2:normalize=0[bed];
[bed][vk]sidechaincompress=threshold=0.03:ratio=5:attack=40:release=700:makeup=1[bedd];
[3:a]volume=-6dB[sx];[sx][vk2]sidechaincompress=threshold=0.05:ratio=3:attack=10:release=300[sxd];
[v][bedd][sxd]amix=inputs=3:normalize=0,volume=-1.5dB,atrim=0:626.2,afade=t=out:st=623.5:d=2.7,alimiter=limit=0.89:level=false[out]" -map "[out]" -c:a pcm_s16le mix.wav
