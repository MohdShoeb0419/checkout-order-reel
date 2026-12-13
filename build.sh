#!/usr/bin/env bash
# Builds out/reel.mp4 (1440x2560, 30 fps, 14 s loop, H.264 + AAC) and out/cover.png.
# Needs: Node 18+, Python 3 with numpy, ffmpeg. First run: npm install && npx playwright install chromium && pip install -r requirements.txt
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out
python3 tools/gen_audio.py out/sfx.wav 10.8
node tools/render.mjs film out/video_only.mp4
ffmpeg -v error -y -i out/video_only.mp4 -i out/sfx.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart out/reel.mp4
node tools/render.mjs cover out/cover.png 7.8
echo "done: out/reel.mp4, out/cover.png"
