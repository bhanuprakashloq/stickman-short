#!/bin/bash
set -e
TITLE="${1:-Stickman Short}"
OUT_DIR="out"
FRAME_DIR="."
FRAMES=$(ls f*.jpg 2>/dev/null | wc -l)
if [ "$FRAMES" -eq 0 ]; then
    echo "No frames found!"
    exit 1
fi
SAFE_TITLE=$(echo "$TITLE" | tr ' ' '-' | tr '[:upper:]' '[:lower:]')
ffmpeg -y -framerate 30 -i f%04d.jpg -i mix_raw.wav \
    -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p \
    -c:a aac -b:a 128k -af "loudnorm=I=-14:TP=-1:LRA=11" \
    -shortest "${OUT_DIR}/${SAFE_TITLE}.mp4"
echo "Created ${OUT_DIR}/${SAFE_TITLE}.mp4"