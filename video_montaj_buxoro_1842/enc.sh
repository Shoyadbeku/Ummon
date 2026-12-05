set -e
ffmpeg -v error -y -f concat -safe 0 -i list.txt -c:v libx264 -preset medium -b:v 3400k -maxrate 6000k -bufsize 10000k -pass 1 -passlogfile p2 -pix_fmt yuv420p -r 30 -an -f mp4 /dev/null
ffmpeg -v error -y -f concat -safe 0 -i list.txt -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -b:v 3400k -maxrate 6000k -bufsize 10000k -pass 2 -passlogfile p2 -pix_fmt yuv420p -r 30 -profile:v high -level 4.1 -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest final.mp4
echo ENCODED
