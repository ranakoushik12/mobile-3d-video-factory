#!/usr/bin/env bash
# Convert the WebM downloaded by the in-app Record button to a vertical H.264 MP4.
set -euo pipefail
IN="${1:-timing_attack.webm}"
OUT="${2:-timing_attack.mp4}"
ffmpeg -y -i "$IN" \
  -vf "scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2" \
  -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -movflags +faststart \
  "$OUT"
echo "Wrote $OUT"
