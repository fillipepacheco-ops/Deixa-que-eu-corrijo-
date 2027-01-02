# antes: python3 vertical.py info; TK=1 python3 vertical.py info; python3 audio.py vtimeline.json vaudio.wav; python3 audio.py vtimeline_tk.json vaudio_tk.wav
# o TikTok tem fecho próprio ("Comenta MENTORIA"), por isso usa outro áudio
for x in "hp:vaudio:resumo YouTube horizontal" "vp:vaudio_tk:resumo TikTok vertical"; do IFS=: read v a n <<< "$x"; f="Sinfonia Brasilia - $n.mp4"
G=$(ffmpeg -nostats -i $a.wav -af ebur128=framelog=quiet -f null - 2>&1 | grep "I:  " | awk '{print -13.6-$2}')
ffmpeg -y -loglevel error -i $v.mp4 -i $a.wav -map 0:v -map 1:a -c:v copy -af "volume=${G}dB,aresample=176400,alimiter=limit=0.56:level=false:attack=2,aresample=44100" -c:a aac -b:a 192k -ar 44100 -movflags +faststart "$f"
echo "$f"; ffprobe -v error -show_entries stream=codec_type,width,height,duration -of csv=p=0 "$f"; ffmpeg -nostats -i "$f" -vn -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E "I:  |Peak:"; done
