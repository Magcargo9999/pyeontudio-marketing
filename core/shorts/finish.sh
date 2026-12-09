#!/bin/bash
# 바탕 영상 + 글자층(Remotion, 투명) → 최종 mp4. 음량 -14 LUFS / -1 dBTP.
# PROPS=<props.json> 을 주면 그 값으로 글자층을 그린다(연재 틀 novel.py가 씀)
# 사용: core/shorts/finish.sh <작업 폴더(base.mkv·base.wav 있는 곳)> <Remotion 구성 id> <결과.mp4>
set -e
W="$1"; COMP="$2"; OUTMP4="$3"
cd "$(dirname "$0")"
if [ -z "$SKIP_RENDER" ]; then rm -rf "$W/ov"; mkdir -p "$W/ov"; npx remotion render "$COMP" "$W/ov" --sequence --image-format=png --log=error ${PROPS:+--props="$PROPS"}; fi
cd - >/dev/null
python3 "$(dirname "$0")/loud.py" "$W/base.wav" "$W/mix.wav" -14 1.3
ffmpeg -v error -y -i "$W/base.mkv" -framerate 30 -pattern_type glob -i "$W/ov/element-*.png" -i "$W/mix.wav" \
  -filter_complex "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v];[2:a]anull[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 16 -profile:v high -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 192k -shortest "$OUTMP4"
ffmpeg -hide_banner -i "$OUTMP4" -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1
