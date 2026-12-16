"""Sound design for the first (avocado) reel: a synthesized cute music bed (ducked under the voice)
plus cartoon SFX, all timed from the cut list in make_cut.py. Run with a Python that has numpy.

Outputs (48 kHz mono WAV, so Premiere keeps each on one centered track):
  audio/music_bed.wav        full-timeline music, already ducked under the voice
  audio/sfx_<name>.wav       one file per sound effect
  Reel_Avocado_FunnyCut_v3_PREVIEW_MIX.mp4   preview with voice + music + SFX
"""
import sys, wave, subprocess
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_cut as mc  # noqa: E402

SR = 48000
AUD = HERE / "audio"
rng = np.random.default_rng(7)


def write(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def db(x): return 10 ** (x / 20)


def t_(dur): return np.arange(int(dur * SR)) / SR


def onepole_lp(x, cut):
    """One-pole low-pass; `cut` may be a per-sample array of cutoff Hz."""
    cut = np.broadcast_to(np.asarray(cut, float), x.shape)
    a = np.exp(-2 * np.pi * cut / SR)
    y = np.empty_like(x); s = 0.0
    for i in range(len(x)):
        s = (1 - a[i]) * x[i] + a[i] * s; y[i] = s
    return y


# ---------------------------------------------------------------- music
BPM = 112
BEAT = 60 / BPM
BAR = 4 * BEAT
NOTE = {n: 440 * 2 ** ((i - 9) / 12) for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}


def hz(name, octave): return NOTE[name] * 2 ** (octave - 4)


CHORDS = [("C", [("C", 4), ("E", 4), ("G", 4), ("C", 5)]),
          ("G", [("G", 3), ("B", 3), ("D", 4), ("G", 4)]),
          ("A", [("A", 3), ("C", 4), ("E", 4), ("A", 4)]),
          ("F", [("F", 3), ("A", 3), ("C", 4), ("F", 4)])]
# glockenspiel motif per bar: (beat offset, note, octave)
MOTIF = [[(0, "E", 6), (1.5, "G", 6), (2, "C", 7), (3, "G", 6)],
         [(0, "D", 6), (1.5, "B", 5), (2, "G", 6), (3.5, "D", 6)],
         [(0, "C", 6), (1, "E", 6), (2, "A", 6), (3, "E", 6)],
         [(0, "F", 6), (1.5, "A", 6), (2, "C", 7), (3, "A", 6)]]


def add(buf, start, x):
    i = int(start * SR)
    if i >= len(buf): return
    x = x[: len(buf) - i]; buf[i:i + len(x)] += x


def pluck(f, dur=0.9):
    t = t_(dur)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t * 4) + 0.45 * np.sin(4 * np.pi * f * t) * np.exp(-t * 7)
            + 0.2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 10)) * np.minimum(1, t * 400)


def glock(f, dur=1.2):
    t = t_(dur)
    return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)) * np.exp(-t * 3.2) * np.minimum(1, t * 800)


def bass(f, dur=0.5):
    t = t_(dur)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 5) * np.minimum(1, t * 300)


def kick():
    t = t_(0.3); f = 45 + 90 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12)


def clap():
    t = t_(0.18); n = rng.standard_normal(len(t))
    n = n - onepole_lp(n, 900)  # crude high-pass
    return n * np.exp(-t * 28) * 0.6


def hat():
    t = t_(0.05); n = rng.standard_normal(len(t))
    return (n - onepole_lp(n, 6000)) * np.exp(-t * 90) * 0.25


def music(total, drop):
    L = int((total + 1) * SR)
    uke, glk, bs, drm = (np.zeros(L) for _ in range(4))
    nbars = int(total / BAR) + 2
    k, c, h = kick(), clap(), hat()
    for b in range(nbars):
        t0 = b * BAR
        name, notes = CHORDS[b % 4]
        for beat in (0, 1.5, 2, 3.5):  # strum pattern
            for j, (n, o) in enumerate(notes):
                add(uke, t0 + beat * BEAT + j * 0.012, pluck(hz(n, o)) * (0.9 if beat in (0, 2) else 0.6))
        root = notes[0]
        for beat in (0, 2, 2.75):
            add(bs, t0 + beat * BEAT, bass(hz(root[0], 2)))
        if b % 2 == 1 or b > 3:  # sparkle melody, sparser in the intro
            for beat, n, o in MOTIF[b % 4]:
                add(glk, t0 + beat * BEAT, glock(hz(n, o)))
        if b >= 1:  # drums come in after the first bar
            for beat in (0, 2):
                add(drm, t0 + beat * BEAT, k * 0.9)
            for beat in (1, 3):
                add(drm, t0 + beat * BEAT, c)
            for e in range(8):
                add(drm, t0 + e * BEAT / 2, h)
    mix = 0.22 * uke + 0.16 * glk + 0.35 * bs + 0.5 * drm
    # record-scratch dropout for the punchline
    if drop:
        a, b = int(drop[0] * SR), int(drop[1] * SR)
        env = np.ones(L)
        env[a:b] = 0
        fade = int(0.03 * SR); env[a - fade:a] = np.linspace(1, 0, fade)
        env[b:b + int(0.25 * SR)] = np.linspace(0, 1, int(0.25 * SR))
        mix *= env
    mix = mix[: int(total * SR)]
    end_f = int(0.6 * SR); mix[-end_f:] *= np.linspace(1, 0, end_f)
    return mix / (np.abs(mix).max() + 1e-9)


# ---------------------------------------------------------------- SFX
def sfx_whoosh(dur=0.55):
    t = t_(dur); n = rng.standard_normal(len(t))
    sweep = 400 + 5000 * np.sin(np.pi * t / dur) ** 2
    y = onepole_lp(n, sweep); y = onepole_lp(y, sweep * 1.3)
    return y * np.sin(np.pi * t / dur) ** 1.5


def sfx_pop():
    t = t_(0.12); f = 300 + 700 * np.exp(-t * 60)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 35)


def sfx_ding(dur=1.2):
    t = t_(dur); f = hz("G", 6)
    tail = np.minimum(1, (dur - t) / 0.15)
    return tail * sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in ((1, 1, 3), (2.76, .4, 6), (5.4, .2, 9))) * np.minimum(1, t * 2000)


def sfx_sparkle():
    out = np.zeros(int(0.9 * SR))
    for i, (n, o) in enumerate([("C", 7), ("E", 7), ("G", 7), ("C", 8), ("E", 8)]):
        add(out, i * 0.06, glock(hz(n, o), 0.6) * (1 - i * 0.12))
    return out


def sfx_boing():
    t = t_(0.7); f = 180 * (1 + 0.35 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4)) * (1 + 0.6 * np.exp(-t * 10))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 4) * np.minimum(1, t * 500)


def sfx_scratch():
    t = t_(0.45); rate = np.sin(2 * np.pi * 3.3 * t)  # back-and-forth record motion
    f = 250 + 900 * np.abs(rate)
    saw = 2 * ((np.cumsum(f * np.sign(rate + 1e-9)) / SR) % 1) - 1
    n = rng.standard_normal(len(t)) * 0.5
    y = onepole_lp(saw + n, 2500 + 2000 * np.abs(rate))
    return y * np.minimum(1, t * 200) * np.exp(-t * 2)


def norm(x, peak_db): return x / (np.abs(x).max() + 1e-9) * db(peak_db)


# ---------------------------------------------------------------- timing from the user's current edit
EDIT_XML = HERE / "v2_current_edit.xml"   # File > Export > Final Cut Pro XML of the v2 sequence
FPS = 25


def load_edit():
    """Clips of the edited v2 (A1 voice track) + overlay start times, all in seconds."""
    import xml.etree.ElementTree as ET
    seq = ET.parse(EDIT_XML).getroot().find(".//sequence")
    f = lambda c, k: int(c.findtext(k)) / FPS
    clips = [(f(c, "start"), f(c, "end"), f(c, "in"), f(c, "out")) for c in seq.find("media/audio/track").findall("clipitem")]
    overlays = {}
    for tr in seq.findall("media/video/track")[1:]:
        for c in tr.findall("clipitem"):
            overlays.setdefault(c.findtext("name"), f(c, "start"))
    return clips, int(seq.findtext("duration")) / FPS, overlays


def src_to_seq(clips, t):
    for st, en, a, b in clips:
        if a <= t < b: return st + (t - a)
    return None


def seq_events():
    clips, T, ov = load_edit()
    m = lambda t: src_to_seq(clips, t)
    W = 0.48  # whoosh length; it peaks into the cut
    spec = [  # (name, seq time or None if that moment was cut, synth, peak_db)
        ("whoosh_reveal", m(21.25) and m(21.25) - W, lambda: sfx_whoosh(W), -12),
        ("pop_avocado", m(80.55), sfx_pop, -9),
        ("sparkle_cute", m(95.86), sfx_sparkle, -16),
        ("ding_price", ov.get("price.png"), sfx_ding, -14),
        ("boing_eat_me", m(144.88), sfx_boing, -14),
        ("ding_150_again", m(155.10), lambda: sfx_ding(0.95), -16),
        ("whoosh_cta", m(162.01) and m(162.01) - W, lambda: sfx_whoosh(W), -14),
        ("pop_cta", ov.get("cta.png"), sfx_pop, -10),
    ]
    ev = [e for e in spec if e[1] is not None]
    return ev, T, None, clips


def voice_timeline(clips, T):
    """Edited voice (from the cleaned WAV) laid out on the sequence timeline, for ducking + preview."""
    with wave.open(str(mc.VOICE)) as w:
        sw = w.getsampwidth(); raw = w.readframes(w.getnframes())
    if sw == 3:
        b = np.frombuffer(raw, np.uint8).reshape(-1, 3)
        v = ((b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16)) << 8 >> 8) / 2 ** 23
    else:
        v = np.frombuffer(raw, np.int16) / 32768
    out = np.zeros(int(T * SR) + SR)
    for st, en, a, b in clips:
        add(out, st, v[int(a * SR):int(b * SR)])
    return out


def duck(music_x, voice, depth_db=-9):
    hop = 480
    n = len(music_x) // hop
    vv = np.pad(voice, (0, max(0, len(music_x) - len(voice))))[: n * hop]
    env = np.sqrt((vv.reshape(n, hop) ** 2).mean(1))
    talk = (20 * np.log10(env + 1e-9) > -38).astype(float)
    g = np.empty(n); s = 0.0
    for i, x in enumerate(talk):  # fast attack (~30 ms), slow release (~400 ms)
        s += (x - s) * (0.35 if x > s else 0.025); g[i] = s
    gain = db(depth_db * g)
    gain = np.repeat(gain, hop)[: len(music_x)]
    gain = np.pad(gain, (0, len(music_x) - len(gain)), constant_values=gain[-1])
    return music_x * gain


if __name__ == "__main__":
    import json
    AUD.mkdir(exist_ok=True)
    ev, T, drop, clips = seq_events()
    voice = voice_timeline(clips, T)
    bed = duck(music(T, drop), voice) * db(-1)  # bed ~ -26 LUFS, well under the -14 LUFS voice
    write(AUD / "music_bed_v2.wav", bed)
    sfx_mix = np.zeros_like(bed)
    places = [{"file": "music_bed_v2.wav", "start": 0.0, "dur": len(bed) / SR, "track": 1}]
    for name, st, fn, pk in ev:
        x = norm(fn(), pk); write(AUD / f"sfx_{name}.wav", x); add(sfx_mix, st, x)
        places.append({"file": f"sfx_{name}.wav", "start": round(st, 3), "dur": len(x) / SR, "track": 2})
        print(f"  {st:6.2f}s  {name}")
    (AUD / "placements.json").write_text(json.dumps(places, indent=1))
    full = voice[: len(bed)] + bed + sfx_mix
    write(AUD / "_preview_mix.wav", full / max(1.0, np.abs(full).max() / db(-1)))
    print(f"music + sfx done ({T:.2f}s timeline)")


def build_sound_xml(name="TEMP sound2 - delete me"):
    """Audio-only sequence (empty A1 for the voice, music on A2, SFX on A3) to copy-paste onto v2's A2/A3."""
    import json
    places = json.loads((AUD / "placements.json").read_text())
    _, T, _ = load_edit()
    total = int(round(T * FPS))
    tracks = {}
    for k, pl in enumerate(places):
        st = int(round(pl["start"] * FPS)); d = min(int(pl["dur"] * FPS), total - st)
        if d <= 0: continue
        tracks.setdefault(pl["track"], []).append(f"""<clipitem id="x-{k}"><name>{pl['file']}</name><enabled>TRUE</enabled><duration>{d}</duration>{mc.RATE}
<start>{st}</start><end>{st + d}</end><in>0</in><out>{d}</out>
<file id="xf-{k}"><name>{pl['file']}</name><pathurl>{mc.url(AUD / pl['file'])}</pathurl>{mc.RATE}<duration>{d}</duration>
<media><audio><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics><channelcount>1</channelcount></audio></media></file>
<sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack></clipitem>""")
    fmt = f"<format><samplecharacteristics>{mc.RATE}<width>{mc.W}</width><height>{mc.H}</height><pixelaspectratio>square</pixelaspectratio></samplecharacteristics></format>"
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE xmeml>
<xmeml version="4"><sequence id="seq-s"><name>{name}</name><duration>{total}</duration>{mc.RATE}
<media><video>{fmt}</video><audio><numOutputChannels>2</numOutputChannels><track></track>{''.join(f"<track>{''.join(v)}</track>" for _, v in sorted(tracks.items()))}</audio></media>
</sequence></xmeml>"""
    (HERE / "Reel_SoundDesign.xml").write_text(xml)
    return len(places)


if __name__ == "__main__":
    print("sound xml clips:", build_sound_xml())
