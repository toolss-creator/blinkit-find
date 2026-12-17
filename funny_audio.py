"""Usage: python funny_audio.py <key>   (after finish_flow.py <key>)

Louder funny music bed + comic SFX on the jokes + fillers so no stretch is silent.
Rewrites finals_v4/<key>/plan.json audio tracks (music + SFX lanes) before anything is placed in Premiere."""
import json, sys, subprocess
from pathlib import Path
import numpy as np
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import finish_reels as F          # noqa: E402
import make_sound as ms           # noqa: E402
import make_cute_sfx as cs        # noqa: E402

import reel_configs as C  # noqa: E402
KEY = sys.argv[1]; OUT = HERE / "finals_v4" / KEY; SR, FPS = F.SR, F.FPS
plan = json.loads((OUT / "plan.json").read_text())
seq = ET.parse(HERE / f"USER_{KEY}.xml").getroot().find(".//sequence")
T = int(seq.findtext("duration")) / FPS
A1 = seq.find("media/audio").findall("track")[0].findall("clipitem")
CID = A1[0].findtext("name").split()[0].split(".")[0]
src = F.pcm(HERE / "videos" / CID / "voice_iso.wav")
voice = np.zeros(int(T * SR))
for c in seq.find("media/audio").findall("track")[0].findall("clipitem"):
    s, i, o = int(c.findtext("start")) / FPS, int(c.findtext("in")) / FPS, int(c.findtext("out")) / FPS
    seg = src[int(i * SR): int(o * SR)]; a = int(s * SR); voice[a: a + len(seg)] += seg[: len(voice) - a]

# funny bed, clearly audible: -16 dB RMS, ducked -9 dB under the voice
m = F.pcm(F.MUS / (C.REELS[KEY]["music"][0] + ".mp3"), 0.0, T + 0.1)[: len(voice)]; m = np.pad(m, (0, len(voice) - len(m)))
m = m / (np.sqrt((m ** 2).mean()) + 1e-9) * 10 ** (-17 / 20)
n_in, n_out = int(0.15 * SR), int(1.2 * SR)
m[:n_in] *= np.linspace(0, 1, n_in); m[-n_out:] *= np.linspace(1, 0, n_out) ** 1.5
m = np.clip(m * F.duck_env(voice, -9.0), -0.6, 0.6)
mus = OUT / ("music_" + C.REELS[KEY]["music"][0] + ".wav"); F.write_wav(mus, m)

# comic SFX on the jokes (reel seconds)
def sound(name):
    if name.startswith("drumroll:"): d = float(name.split(":")[1]); return lambda: cs.sfx_drumroll(d)
    if name == "whoosh": return lambda: ms.sfx_whoosh(0.5)
    return getattr(cs, "sfx_" + name, None) or getattr(ms, "sfx_" + name)
NEW = [(n, t, sound(s), pk) for n, t, s, pk in C.FUNNY.get(KEY, [])]
items = [dict(path=it["path"], start=it["start"]) for tr in plan["audio_tracks"][1:] for it in tr]
def add(name, t, fn, pk, k):
    x = ms.norm(fn(), pk - 2); x = x[: max(0, len(voice) - int(t * SR))]
    p = OUT / f"sfxf_{k:02d}_{name}.wav"; F.write_wav(p, x); items.append(dict(path=str(p), start=F.fr(t)))
for k, n in enumerate(NEW): add(*n, k)

# fill every gap longer than 2 s with a light SFX, so the reel never goes quiet
FILL = [("pop", ms.sfx_pop, -20), ("sparkle", ms.sfx_sparkle, -21), ("whoosh", lambda: ms.sfx_whoosh(0.5), -22),
        ("heart", cs.sfx_heart, -20), ("twinkle", cs.sfx_twinkle_hook, -21)]
def spans():
    out = []
    for it in items:
        n = int(np.ceil(len(F.pcm(Path(it["path"]))) / SR * FPS)); out.append((it["start"] / FPS, it["start"] / FPS + n / FPS))
    return sorted(out)
k, f = len(NEW), 0
while True:
    sp = spans(); edges = [0.0] + [e for _, e in sp]; starts = [s for s, _ in sp] + [T - 0.8]
    gap = next(((e, s) for e, s in zip(sorted(edges), sorted(starts)) if s - e > 2.0), None)
    if not gap: break
    t = round(gap[0] + min(1.0, (gap[1] - gap[0]) / 2), 2); name, fn, pk = FILL[f % len(FILL)]
    add(name, t, fn, pk, k); k += 1; f += 1

# re-lane everything (greedy) -> SFX tracks
lanes, place = [], []
for it in sorted(items, key=lambda d: d["start"]):
    n = int(np.ceil(len(F.pcm(Path(it["path"]))) / SR * FPS)); s, e = it["start"], it["start"] + n
    li = next((i for i, ln in enumerate(lanes) if all(e <= a or s >= b for a, b in ln)), None)
    if li is None: lanes.append([]); li = len(lanes) - 1
    lanes[li].append((s, e)); place.append((li, dict(path=it["path"], start=s, frames=n, name=Path(it["path"]).name, uid=Path(it["path"]).stem)))
music_item = dict(plan["audio_tracks"][0][0], path=str(mus), name=mus.name)
plan["audio_tracks"] = [[music_item]] + [[d for l, d in place if l == i] for i in range(len(lanes))]
(OUT / "plan.json").write_text(json.dumps(plan, ensure_ascii=False))

mix_sfx = np.zeros_like(voice)
for _, d in place:
    x = F.pcm(Path(d["path"])); i0 = int(d["start"] / FPS * SR); mix_sfx[i0: i0 + len(x)] += x[: len(mix_sfx) - i0]
mix = voice + m + mix_sfx; F.write_wav(OUT / "mixdown_check.wav", mix)
r = subprocess.run([F.FF, "-hide_banner", "-i", str(OUT / "mixdown_check.wav"), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
I = r.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0].strip(); P = r.split("True peak:")[1].split("Peak:")[1].split("dBFS")[0].strip()
spk = np.abs(voice) > 0.02
print(f"music under speech {F.rms_db(m[spk]):.1f} dB, gaps {F.rms_db(m[~spk]):.1f} dB, voice {F.rms_db(voice[spk]):.1f} dB | mix {I} LUFS, peak {P} dB")
print(f"SFX: {len(place)} on {len(lanes)} tracks, {f} gap fillers; longest gap now "
      f"{max(b - a for a, b in zip([0.0] + [e for _, e in spans()], [s for s, _ in spans()] + [T])):.1f}s")
