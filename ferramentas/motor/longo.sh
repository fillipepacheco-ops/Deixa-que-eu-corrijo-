set -e
for i in $(seq -w 0 14); do echo "file 'out/s$i.mp4'"; done > l.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i l.txt -c copy long.mp4
G=$(ffmpeg -nostats -i audio.wav -af ebur128=framelog=quiet -f null - 2>&1 | grep "I:  " | awk '{print -13.8-$2}')
ffmpeg -y -loglevel error -i long.mp4 -i audio.wav -map 0:v -map 1:a -c:v copy -af "volume=${G}dB,aresample=176400,alimiter=limit=0.56:level=false:attack=2,aresample=44100" -c:a aac -b:a 192k -ar 44100 -movflags +faststart "$1 - video completo.mp4"
ffprobe -v error -show_entries stream=codec_type,width,height,duration -of csv=p=0 "$1 - video completo.mp4"; ls -la "$1 - video completo.mp4"
ffmpeg -nostats -i "$1 - video completo.mp4" -vn -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E "I:  |Peak:"
