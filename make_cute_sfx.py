"""Cute / engagement SFX layer (track A4) for the v2 edit: wow, angel choir, aww crowd, cash register,
toy squeak, slide whistle, drumroll riser, kiss, keychain jingle, heart plink, nom-nom.
All synthesized here (no samples, no copyright). Timings are word times from a Whisper pass on the edit.
Run with the whisper Python (numpy + numba)."""
import sys, json
from pathlib import Path
import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_sound as ms  # noqa: E402
from make_sound import SR, t_, add, glock, hz, norm, write, db, AUD, FPS  # noqa: E402

rng = np.random.default_rng(11)


@njit(cache=True)
def resonate(x, f, bw):
    """Time-varying 2-pole resonator (formant filter). f, bw per sample in Hz."""
    y = np.zeros_like(x); y1 = 0.0; y2 = 0.0
    for i in range(len(x)):
        r = np.exp(-np.pi * bw[i] / 48000.0)
        c = 2 * r * np.cos(2 * np.pi * f[i] / 48000.0)
        y0 = (1 - r) * x[i] + c * y1 - r * r * y2
        y[i] = y0; y2 = y1; y1 = y0
    return y


def glottal(f0):
    """Band-limited-ish buzzy source following an f0 contour (per-sample Hz)."""
    ph = np.cumsum(f0) / SR
    saw = 2 * (ph % 1) - 1
    return saw - np.concatenate([[0], saw[:-1]]) * 0.6  # tilt toward a softer voice


def interp(points, n):
    """points: [(time_fraction, value), ...] -> per-sample curve."""
    xs, ys = zip(*points)
    return np.interp(np.linspace(0, 1, n), xs, ys)


def voice(dur, f0_pts, formant_pts, breath=0.08, vib=5.5, vib_depth=0.02):
    n = int(dur * SR); t = np.arange(n) / SR
    f0 = interp(f0_pts, n) * (1 + vib_depth * np.sin(2 * np.pi * vib * t))
    src = glottal(f0) + breath * rng.standard_normal(n)
    out = np.zeros(n)
    for k, gain, bw in ((0, 1.0, 90), (1, 0.6, 110), (2, 0.25, 160)):
        f = interp([(p, v[k]) for p, v in formant_pts], n)
        out += gain * resonate(src, f, np.full(n, bw, float))
    return out


def env_adsr(n, a, r):
    e = np.ones(n); A = int(a * SR); R = int(r * SR)
    e[:A] = np.linspace(0, 1, A); e[-R:] *= np.linspace(1, 0, R)
    return e


def reverb(x, size=1.6, mix=0.35):
    n = int(size * SR); t = np.arange(n) / SR
    ir = rng.standard_normal(n) * np.exp(-t * 4.5 / size)
    ir = np.convolve(ir, np.ones(24) / 24, mode="same")  # darken
    L = len(x) + n
    wet = np.fft.irfft(np.fft.rfft(x, 2 * L) * np.fft.rfft(ir, 2 * L))[:L]
    wet *= np.abs(x).max() / (np.abs(wet).max() + 1e-9)
    return np.concatenate([x, np.zeros(n)]) * (1 - mix) + wet * mix


U, O, A, AA, M = (300, 870, 2240), (570, 840, 2410), (800, 1200, 2800), (700, 1100, 2600), (250, 900, 2200)


# ---------------------------------------------------------------- the sounds
def sfx_wow():
    """Cartoon kid 'wooOOW' with a pitch swoop."""
    x = voice(0.75, [(0, 260), (0.45, 420), (1, 300)], [(0, U), (0.3, AA), (0.75, O), (1, U)], breath=0.05)
    return reverb(x * env_adsr(len(x), 0.03, 0.18), 0.8, 0.2)


def sfx_angel():
    """'Aaaah' angel choir on a C-major chord with shimmer."""
    dur = 2.2; n = int(dur * SR)
    out = np.zeros(n)
    for note, o in (("C", 4), ("E", 4), ("G", 4), ("C", 5), ("E", 5), ("G", 5)):
        f = hz(note, o)
        for det in (-0.004, 0.004):
            out += voice(dur, [(0, f * (1 + det)), (1, f * (1 + det))], [(0, A), (1, A)], breath=0.15,
                         vib=5 + rng.random(), vib_depth=0.008)
    out *= env_adsr(n, 0.35, 0.8)
    sh = np.zeros(n)
    for i, (nn, o) in enumerate([("C", 7), ("G", 6), ("E", 7), ("C", 8), ("G", 7)]):
        add(sh, 0.15 + i * 0.12, glock(hz(nn, o), 1.0) * 0.5)
    return reverb(out / np.abs(out).max() + 0.35 * sh, 2.2, 0.45)


def sfx_aww():
    """Small crowd going 'awwww' (falling pitch), staggered voices."""
    dur = 1.3; out = np.zeros(int(dur * SR) + SR)
    for k in range(7):
        f = 230 + 110 * rng.random(); d = dur - 0.15 * rng.random()
        x = voice(d, [(0, f * 1.25), (0.25, f * 1.3), (1, f * 0.85)], [(0, O), (0.2, AA), (1, O)],
                  breath=0.2, vib=4 + 2 * rng.random(), vib_depth=0.015)
        add(out, 0.06 * rng.random(), x * env_adsr(len(x), 0.12, 0.5))
    return reverb(out[: int(dur * SR) + 4000], 1.0, 0.3)


def sfx_mwah():
    """Cute kiss: lip smack + short 'mwah'."""
    n = int(0.06 * SR); t = np.arange(n) / SR
    smack = rng.standard_normal(n) * np.exp(-t * 120)
    smack = resonate(smack, np.full(n, 1800.0), np.full(n, 600.0)) * 3
    x = voice(0.38, [(0, 330), (0.5, 380), (1, 300)], [(0, M), (0.35, A), (1, AA)], breath=0.1)
    x *= env_adsr(len(x), 0.04, 0.15)
    out = np.zeros(int(0.5 * SR)); add(out, 0, smack / np.abs(smack).max()); add(out, 0.05, x / np.abs(x).max() * 0.8)
    return reverb(out, 0.6, 0.15)


def sfx_cash():
    """Cha-ching: drawer clack + two bright bells."""
    out = np.zeros(int(1.3 * SR))
    for st, f in ((0.0, 2200), (0.03, 1500)):
        n = int(0.05 * SR); t = np.arange(n) / SR
        add(out, st, resonate(rng.standard_normal(n), np.full(n, float(f)), np.full(n, 400.0)) * np.exp(-t * 80) * 4)
    for st, f in ((0.09, 2637), (0.19, 3520)):
        t = t_(1.0)
        b = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in ((1, 1, 4), (2.4, .5, 7), (3.9, .3, 10)))
        add(out, st, b * (1 + 0.3 * np.sin(2 * np.pi * 28 * t)))
    return out


def sfx_squeak():
    """Rubber toy squeak, twice."""
    out = np.zeros(int(0.6 * SR))
    for st in (0.0, 0.26):
        n = int(0.2 * SR); t = np.arange(n) / SR
        f = 950 + 650 * np.sin(np.pi * t / 0.2)
        ph = np.cumsum(f) / SR
        x = (np.sin(2 * np.pi * ph) + 0.5 * np.sin(4 * np.pi * ph) + 0.2 * np.sin(6 * np.pi * ph))
        x *= np.sin(np.pi * t / 0.2) ** 0.7 * (1 + 0.4 * np.sin(2 * np.pi * 60 * t))
        add(out, st, x)
    return out


def sfx_jingle():
    """Keychain jingle: random high bells."""
    out = np.zeros(int(0.8 * SR))
    for k in range(14):
        f = 3000 + 3500 * rng.random(); t = t_(0.35)
        add(out, 0.25 * rng.random() ** 1.5, np.sin(2 * np.pi * f * t) * np.exp(-t * (14 + 10 * rng.random())) * (0.5 + 0.5 * rng.random()))
    return out


def sfx_heart():
    """Two-note rising 'plink-plink' (love)."""
    out = np.zeros(int(0.7 * SR))
    for st, nn, o in ((0, "E", 6), (0.11, "B", 6)):
        t = t_(0.5); f = hz(nn, o)
        add(out, st, (np.sin(2 * np.pi * f * t) + 0.3 * np.sign(np.sin(2 * np.pi * f * t))) * np.exp(-t * 9) * np.minimum(1, t * 800))
    return out


def sfx_slide_whistle():
    """Comedic slide whistle up (avocado escaping the bag)."""
    n = int(0.9 * SR); t = np.arange(n) / SR
    f = 500 * (3.2 ** (t / 0.9) ** 1.4) * (1 + 0.012 * np.sin(2 * np.pi * 7 * t))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.12 * rng.standard_normal(n)
    return x * env_adsr(n, 0.05, 0.12)


def sfx_drumroll(dur=2.0):
    """Accelerating snare roll + rising noise: builds suspense before the reveal."""
    n = int(dur * SR); out = np.zeros(n + SR // 4)
    t = 0.0
    while t < dur:
        k = int(0.06 * SR); tt = np.arange(k) / SR
        hit = rng.standard_normal(k); hit = hit - ms.onepole_lp(hit, 1200)
        add(out, t, hit * np.exp(-tt * 45) * (0.35 + 0.65 * t / dur))
        t += 0.11 - 0.07 * (t / dur)
    tt = np.arange(n) / SR
    rise = ms.onepole_lp(rng.standard_normal(n), 300 + 6000 * (tt / dur) ** 2) * (tt / dur) ** 2
    out[:n] += rise * 0.8
    return out


def sfx_nom():
    """'Nom nom' chomps."""
    out = np.zeros(int(0.55 * SR))
    for st in (0.0, 0.22):
        x = voice(0.16, [(0, 260), (1, 240)], [(0, M), (0.5, O), (1, M)], breath=0.05)
        add(out, st, x * env_adsr(len(x), 0.01, 0.05))
    return out


def sfx_twinkle_hook():
    """Bright 'ting' at frame 1 so the very first second has a hook."""
    out = np.zeros(int(1.0 * SR))
    for i, (nn, o) in enumerate([("G", 6), ("C", 7), ("E", 7), ("G", 7)]):
        add(out, i * 0.045, glock(hz(nn, o), 0.8) * (1 - 0.15 * i))
    return out


# ---------------------------------------------------------------- placement
# Word times came from a Whisper pass on an earlier version of the edit; they are anchored to the SOURCE
# clip (via that edit's clip list) so they follow any later trims the user makes in v2.
OLD_CLIPS = [(0.0, 4.92, 3.44), (4.92, 6.88, 21.24), (6.88, 12.04, 72.84), (12.04, 14.48, 79.16),
             (14.48, 18.64, 92.8), (18.64, 23.6, 97.36), (23.6, 27.68, 110.88), (27.68, 33.24, 140.48),
             (33.24, 38.56, 151.28), (38.56, 41.56, 162.0)]


def src(old_t):
    for st, en, a in OLD_CLIPS:
        if st <= old_t < en: return a + old_t - st
    raise ValueError(old_t)


EVENTS = [  # name, source time (s) or ("seq", t) / ("before_clip_at", src, lead), synth, peak dB
    ("twinkle_hook", src(0.0), sfx_twinkle_hook, -16),
    ("heart_love", src(1.70), sfx_heart, -17),
    ("drumroll", ("before", 79.16, 1.45), lambda: sfx_drumroll(1.45), -17),   # builds into the avocado reveal
    ("angel_reveal", 79.16, sfx_angel, -13),
    ("wow_see", src(15.70), sfx_wow, -18),
    ("aww_cute", src(18.05), sfx_aww, -15),
    ("jingle_keychain", src(19.85), sfx_jingle, -19),
    ("cash_150", src(22.35), sfx_cash, -15),
    ("squeak_softtoy", src(24.70), sfx_squeak, -16),
    ("nom_food", src(31.20), sfx_nom, -15),
    ("wow_150", src(35.90), sfx_wow, -14),
    ("mwah_bye", src(40.00), sfx_mwah, -13),
]


def resolve(clips, when):
    if isinstance(when, tuple):
        _, s0, lead = when; t = ms.src_to_seq(clips, s0)
        return None if t is None else max(0.0, t - lead)
    return ms.src_to_seq(clips, when)


MAXLEN = {"angel_reveal": 2.9, "aww_cute": 1.6, "wow_see": 1.0, "wow_150": 1.0, "drumroll": 2.1}

if __name__ == "__main__":
    clips, T, _ = ms.load_edit()
    total = int(round(T * FPS))
    places = json.loads((AUD / "placements.json").read_text())
    places = [p for p in places if not p["file"].startswith("cute_")]
    for f in AUD.glob("cute_*.wav"): f.unlink()
    layer = np.zeros(int(T * SR) + SR)
    # two lanes so overlapping cute sounds never collide on one Premiere track
    lane_end = {4: -1.0, 5: -1.0}
    for name, when, fn, pk in EVENTS:
        st = resolve(clips, when)
        if st is None: print("  (cut from edit)", name); continue
        x = norm(fn(), pk)
        cap = int(MAXLEN.get(name, 99) * SR)
        if len(x) > cap: x = x[:cap]; x[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR))
        dur = len(x) / SR
        if st + dur > T: x = x[: int((T - st) * SR)]; x[-480:] *= np.linspace(1, 0, 480); dur = len(x) / SR
        f = f"cute_{name}.wav"; write(AUD / f, x); add(layer, st, x)
        lane = 4 if lane_end[4] <= st else 5
        lane_end[lane] = st + dur + 0.04
        places.append({"file": f, "start": st, "dur": dur, "track": lane})
        print(f"  {st:6.2f}s  A{lane}  {name}  ({dur:.2f}s)")
    (AUD / "placements.json").write_text(json.dumps(places, indent=1))
    write(AUD / "cute_layer_preview.wav", layer)


def build_cute_xml(name="TEMP cute - delete me"):
    """Audio-only sequence: empty A1 (voice) and A3 (sfx), re-timed music on A2, cute lanes on A4/A5."""
    allp = json.loads((AUD / "placements.json").read_text())
    places = [p for p in allp if p["file"].startswith("cute_")] + [dict(p, track=2) for p in allp if p["file"].startswith("music_bed")]
    _, T, _ = ms.load_edit(); total = int(round(T * FPS))
    mc = ms.mc
    lanes = {2: [], 4: [], 5: []}
    for k, pl in enumerate(places):
        st = int(round(pl["start"] * FPS)); d = min(int(pl["dur"] * FPS), total - st)
        if d <= 0: continue
        lanes[pl["track"]].append(f"""<clipitem id="c-{k}"><name>{pl['file']}</name><enabled>TRUE</enabled><duration>{d}</duration>{mc.RATE}
<start>{st}</start><end>{st + d}</end><in>0</in><out>{d}</out>
<file id="cf-{k}"><name>{pl['file']}</name><pathurl>{mc.url(AUD / pl['file'])}</pathurl>{mc.RATE}<duration>{d}</duration>
<media><audio><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics><channelcount>1</channelcount></audio></media></file>
<sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack></clipitem>""")
    fmt = f"<format><samplecharacteristics>{mc.RATE}<width>{mc.W}</width><height>{mc.H}</height><pixelaspectratio>square</pixelaspectratio></samplecharacteristics></format>"
    tracks = "<track></track>" + f"<track>{''.join(lanes[2])}</track>" + "<track></track>" + "".join(f"<track>{''.join(lanes[t])}</track>" for t in (4, 5))
    (HERE / "Reel_CuteSFX.xml").write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE xmeml>
<xmeml version="4"><sequence id="seq-c"><name>{name}</name><duration>{total}</duration>{mc.RATE}
<media><video>{fmt}</video><audio><numOutputChannels>2</numOutputChannels>{tracks}</audio></media>
</sequence></xmeml>""")
    return sum(map(len, lanes.values()))


if __name__ == "__main__":
    print("cute xml clips:", build_cute_xml())
