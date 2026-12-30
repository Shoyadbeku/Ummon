#!/bin/bash
# Karuseldagi «Sevgijon» kartasi: 1 s lik yorug‘ plan 1.4x sekinlatiladi, karta markazga kelganda o‘ynaydi: bash sevgi_clip.sh <dl>
ffmpeg -v error -y -ss 110.98 -t 0.98 -i "$1/IZwrbsEemyc.mp4" -an -vf "crop=ih*9/16:ih:iw*0.5-ow/2:0,scale=1080:1920:flags=lanczos,eq=contrast=1.05:saturation=1.1,setpts=(PTS-STARTPTS)*1.4,fps=30,tpad=start_mode=clone:start=24:stop_mode=clone:stop=60,format=yuv420p" -frames:v 102 -c:v libx264 -crf 15 -preset fast -g 15 "$(dirname "$0")/../public/clips/x_sevgi.mp4"
