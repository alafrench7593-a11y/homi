#!/bin/bash
# Rendu complet : 5 épisodes × (avec / sans sous-titres) + mixage final + miniatures.
set -e
cd "$(dirname "$0")"
OUT=../LIVRAISON
for EP in E1 E2 E3 E4 E5; do
  mkdir -p $OUT/$EP
  HOOKEND=$(python3 -c "import json;d=json.load(open('src/data.json'))['$EP']['segments']['hook'];print(int((d['end']-0.15)*60))")
  for SUB in true false; do
    NAME=$([ $SUB = true ] && echo avec_sous-titres || echo sans_sous-titres)
    if [ ! -f $OUT/$EP/HOMI_Science_S1_${EP}_${NAME}.mp4 ]; then
      npx remotion render src/Root.tsx $EP /tmp/homi_${EP}_${SUB}.mp4 --props="{\"ep\":\"$EP\",\"subtitles\":$SUB}" --concurrency=4 --muted --codec=h264 --crf=18 --log=error
      ffmpeg -v error -y -i /tmp/homi_${EP}_${SUB}.mp4 -i $OUT/$EP/audio/mix_final.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $OUT/$EP/HOMI_Science_S1_${EP}_${NAME}.mp4
      rm /tmp/homi_${EP}_${SUB}.mp4
    fi
  done
  npx remotion still src/Root.tsx $EP $OUT/$EP/miniature.png --frame=$HOOKEND --props="{\"ep\":\"$EP\",\"subtitles\":false}" --log=error
  echo "$EP terminé"
done
