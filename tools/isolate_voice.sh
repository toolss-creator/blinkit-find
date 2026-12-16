#!/usr/bin/env bash
# Remove traffic / horns / background noise so only the speaker's voice is left (DeepFilterNet 3).
# Usage: tools/isolate_voice.sh videos/C1446/voice_clean.wav   -> videos/C1446/voice_iso.wav
# Output keeps the exact length and loudness of the input, so Premiere "Replace Footage" keeps the edit.
set -euo pipefail
in="$1"; out="${2:-$(dirname "$in")/voice_iso.wav}"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
ffmpeg -v error -y -i "$in" -ar 48000 -ac 1 "$tmp/in.wav"
uv run -q --python 3.11 --with deepfilternet==0.5.6 --with torch==2.0.1 --with torchaudio==2.0.2 --with "numpy<2" \
  deepFilter "$tmp/in.wav" -o "$tmp/out" >/dev/null
L=$(ffmpeg -hide_banner -i "$in" -af ebur128 -f null - 2>&1 | grep -E '^\s+I:' | tail -1 | awk '{print $2}')
ffmpeg -v error -y -i "$tmp/out/in_DeepFilterNet3.wav" -af "loudnorm=I=$L:TP=-1.5:LRA=11:linear=true" \
  -ar 48000 -ac 1 -c:a pcm_s16le "$out"
echo "$out"
