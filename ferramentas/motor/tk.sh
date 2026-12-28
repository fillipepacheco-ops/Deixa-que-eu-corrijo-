# $1 capa vertical  $2 vídeo vertical final  $3 saída
ffmpeg -y -loglevel error -loop 1 -framerate 30 -t 0.5 -i "$1" -vf "scale=1080:1920:out_color_matrix=bt709:out_range=tv,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset veryfast -crf 18 -video_track_timescale 15360 cap.mp4
printf "file 'cap.mp4'\nfile 'vp.mp4'\n" > lt.txt; ffmpeg -y -loglevel error -f concat -safe 0 -i lt.txt -c copy tkv.mp4
ffmpeg -y -loglevel error -i tkv.mp4 -i "$2" -map 0:v -map 1:a -c:v copy -af "adelay=500:all=1" -c:a aac -b:a 192k -movflags +faststart "$3"
