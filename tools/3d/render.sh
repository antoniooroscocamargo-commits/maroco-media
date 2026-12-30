#!/bin/bash
# Uso (dentro de la carpeta de trabajo): bash render.sh <salida.mp4>
# Lanzar en segundo plano: tarda 5-12 min. La animacion termina en T[ultimo].a-.1 y sigue el cierre p4.mp4 (5.8 s).
set -e
F=$(python3 -c "import json;print(round((json.load(open('t.json'))[-1]['a']-.1)*30))"); M=$((F/2))
python3 film.py run 0 $M p0.mp4 & A=$!; python3 film.py run $M $F p1.mp4 & C=$!; wait $A; wait $C
printf "file p0.mp4\nfile p1.mp4\nfile p4.mp4\n" > l.txt
ffmpeg -v error -y -f concat -i l.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -af loudnorm=I=-15:TP=-1.5 -ar 44100 -shortest -movflags +faststart "$1"
ffprobe -v error -show_entries stream=width,height,duration -of csv "$1"
