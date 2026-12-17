#!/usr/bin/env bash
# One clip -> production voice + transcript. The recipe every finished reel used.
#   tools/voice.sh C1456            (clip file: $REEL_SRC/C1456.MP4, default ./footage)
# Writes videos/<clip>/: raw.wav, voice_iso.wav (mono, both ears in Premiere, -14 LUFS, same length as the clip),
#                        iso16k.wav and en/iso16k.json (Whisper, Hindi -> English, word timings).
# Steps: pick the channel that has the voice (Sony bodies record it on one side only) -> high-pass 85 Hz ->
#        DeepFilterNet 3 with --atten-lim 22 (GENTLE: removes traffic / horns / hiss but keeps room tone, so the voice
#        never "cuts out" between words) -> EQ (-4 dB @220 Hz mud, +2.5 dB @3 kHz clarity, +1.5 dB @9 kHz air) ->
#        de-ess -> 2.2:1 compression -> 2-pass loudnorm to -14 LUFS / -1.5 dBTP.
set -euo pipefail
cid="$1"; src="${REEL_SRC:-footage}/$cid.MP4"; d="videos/$cid"; mkdir -p "$d/en"; tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
ffmpeg -v error -y -i "$src" -vn -ac 2 -ar 48000 -c:a pcm_s16le "$d/raw.wav"
vol(){ ffmpeg -hide_banner -i "$d/raw.wav" -af "pan=mono|c0=c$1,volumedetect" -f null - 2>&1 | sed -n 's/.*mean_volume: \(-*[0-9.]*\).*/\1/p'; }
c0=$(vol 0); c1=$(vol 1); ch=$(python3 -c "print(1 if $c1 > $c0 else 0)"); echo "voice on channel $ch (L $c0 dB, R $c1 dB)"
ffmpeg -v error -y -i "$d/raw.wav" -af "pan=mono|c0=c$ch,highpass=f=85" -ar 48000 -c:a pcm_s16le "$tmp/in.wav"
uv run -q --python 3.11 --with deepfilternet==0.5.6 --with torch==2.0.1 --with torchaudio==2.0.2 --with "numpy<2" \
  deepFilter --atten-lim 22 "$tmp/in.wav" -o "$tmp/out" >/dev/null 2>&1
PRE="equalizer=f=220:t=q:w=1.0:g=-4,equalizer=f=450:t=q:w=1.2:g=-1.5,equalizer=f=3000:t=q:w=1.4:g=2.5,equalizer=f=9000:t=q:w=1:g=1.5,deesser=i=0.3,acompressor=threshold=-20dB:ratio=2.2:attack=8:release=150:makeup=1"
J=$(ffmpeg -hide_banner -i "$tmp/out/in_DeepFilterNet3.wav" -af "$PRE,loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$J" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i "$tmp/out/in_DeepFilterNet3.wav" -af "$PRE,loudnorm=I=-14:TP=-1.5:LRA=9:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,alimiter=limit=0.84:level=false" \
  -ar 48000 -ac 1 -c:a pcm_s16le "$d/voice_iso.wav"
ffmpeg -v error -y -i "$d/voice_iso.wav" -ar 16000 -ac 1 "$d/iso16k.wav"
whisper "$d/iso16k.wav" --model small --task translate --language hi --word_timestamps True --output_format json --output_dir "$d/en" >/dev/null 2>&1
python3 -c "
import json; d=json.load(open('$d/en/iso16k.json'))
for s in d['segments']: print('%6.2f-%6.2f %s' % (s['start'], s['end'], s['text'].strip()))"
