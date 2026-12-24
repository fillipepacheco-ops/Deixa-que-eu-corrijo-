G=$(ffmpeg -nostats -i vaudio.wav -af ebur128=framelog=quiet -f null - 2>&1 | grep "I:  " | awk '{print -13.6-$2}')
for x in "hp:resumo YouTube horizontal" "vp:resumo TikTok vertical"; do f="Sinfonia Brasilia - ${x#*:}.mp4"
ffmpeg -y -loglevel error -i ${x%%:*}.mp4 -i vaudio.wav -map 0:v -map 1:a -c:v copy -af "volume=${G}dB,alimiter=limit=0.56:level=false" -c:a aac -b:a 192k -ar 44100 -movflags +faststart "$f"
echo "$f"; ffprobe -v error -show_entries stream=codec_type,width,height,duration -of csv=p=0 "$f"; ffmpeg -nostats -i "$f" -vn -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E "I:  |Peak:"; done
