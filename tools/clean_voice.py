"""Production voice clean for the Sony clips (voice only on the right channel).
raw.wav -> voice_clean.wav (48k/24-bit mono, -14 LUFS, -1.5 dBTP) + voice16k.wav for Whisper.
Chain: right channel -> HP 80 / LP 14k -> FFT denoise (noise floor measured per clip) -> de-ess
       -> mud cut 300 Hz, presence +2.5 dB 3.2 kHz, air +1.5 dB 10 kHz -> gentle compressor -> 2-pass loudnorm -> limiter."""
import json, re, subprocess, sys
import numpy as np
from pathlib import Path

FF = "ffmpeg"
HERE = Path(__file__).resolve().parent.parent

def noise_floor(raw):
    pcm = subprocess.run([FF, "-v", "error", "-i", str(raw), "-af", "pan=mono|c0=c1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    win = x[: len(x) // 1600 * 1600].reshape(-1, 1600)          # 100 ms windows
    rms = 20 * np.log10(win.std(1) + 1e-9)
    return float(np.percentile(rms, 8))                         # quietest 8 % = room tone

def run(rid):
    d = HERE / "videos" / rid; raw = d / "raw.wav"
    nf = max(-70, min(-30, round(noise_floor(raw))))
    pre = (f"pan=mono|c0=c1,highpass=f=80,lowpass=f=14000,afftdn=nr=14:nf={nf}:tn=1,"
           "deesser=i=0.4,equalizer=f=300:t=q:w=1.2:g=-2.5,equalizer=f=3200:t=q:w=1.5:g=2.5,"
           "equalizer=f=10000:t=q:w=1:g=1.5,acompressor=threshold=-22dB:ratio=3:attack=5:release=120:makeup=2")
    out = subprocess.run([FF, "-hide_banner", "-i", str(raw), "-af", pre + ",loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(re.findall(r"\{[^{}]*\}", out)[-1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run([FF, "-v", "error", "-y", "-i", str(raw), "-af", f"{pre},{ln},alimiter=limit=0.84:level=false",
                    "-ar", "48000", "-ac", "1", "-c:a", "pcm_s24le", str(d / "voice_clean.wav")], check=True)
    subprocess.run([FF, "-v", "error", "-y", "-i", str(d / "voice_clean.wav"), "-ar", "16000", "-ac", "1", str(d / "voice16k.wav")], check=True)
    chk = subprocess.run([FF, "-hide_banner", "-i", str(d / "voice_clean.wav"), "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", chk)[-1]; P = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", chk)[-1]
    print(f"{rid}: room tone {nf} dB -> voice_clean.wav  {I} LUFS, true peak {P} dB", flush=True)

if __name__ == "__main__":
    for rid in sys.argv[1:]: run(rid)
