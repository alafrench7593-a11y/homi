#!/bin/bash
set -e
cd "$(dirname "$0")"
for V in L1 L2 L3; do
  O=../LIVRAISON/LANCEMENT/$V; mkdir -p $O
  npx remotion render src/Root.tsx $V /tmp/homi_$V.mp4 --concurrency=4 --muted --codec=h264 --crf=17 --log=error
  ffmpeg -v error -y -i /tmp/homi_$V.mp4 -i $O/audio/mix_final.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $O/HOMI_Lancement_$V.mp4
  rm /tmp/homi_$V.mp4
  npx remotion still src/Root.tsx $V $O/miniature.png --frame=$(python3 -c "import json;d=json.load(open('src/launch.json'))['$V'];print(int((d['scenes'][-1]['start']+3)*60))") --log=error
  echo "$V terminé"
done
