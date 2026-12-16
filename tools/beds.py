"""Four original, soft background-music beds - one per reel, none repeated (and none reusing the avocado reel's ukulele bed).

  lofi    - Pen:            78 BPM, warm e-piano 7th chords, soft kick, faint brush hats + vinyl hiss  (F major)
  pizz    - Secret Santa:   104 BPM, quirky pizzicato arpeggios, plucked bass, finger snaps            (G major)
  musicbox- Christmas hat:  96 BPM 3/4 waltz, music box melody, soft sleigh-bell ticks                 (D major)
  piano   - Office tree:    86 BPM, cozy broken-chord piano, warm bass, chime on each bar, shaker      (A major)

bed(style, seconds) -> mono float array at 48 kHz, peak-normalised (the reel script sets the final level and ducking).
"""
import numpy as np

SR = 48000
NOTE = {n: 440 * 2 ** ((i - 9) / 12) for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}
rng = np.random.default_rng(11)


def hz(n, o): return NOTE[n] * 2 ** (o - 4)
def t_(d): return np.arange(int(d * SR)) / SR


def add(buf, start, x, g=1.0):
    i = int(start * SR)
    if i >= len(buf) or i < 0: return
    x = x[: len(buf) - i]; buf[i:i + len(x)] += x * g


def lp(x, cut):
    """Cheap low-pass: FFT brick-wall with a soft knee (fine for noise colouring)."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / np.sqrt(1 + (f / cut) ** 4), len(x))


def hp(x, cut): return x - lp(x, cut)


# ---------------------------------------------------------------- instruments
def epiano(f, d=1.8):
    t = t_(d)
    y = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 3) + 0.08 * np.sin(2 * np.pi * 7 * f * t) * np.exp(-t * 18)
    return y * np.exp(-t * 1.6) * (1 + 0.12 * np.sin(2 * np.pi * 4.5 * t)) * np.minimum(1, t * 250)


def piano(f, d=2.0):
    t = t_(d); y = 0
    for n in range(1, 6):
        y = y + (1 / n ** 1.6) * np.sin(2 * np.pi * f * n * 1.0007 ** n * t) * np.exp(-t * (1.4 + 0.9 * n))
    return y * np.minimum(1, t * 600)


def pizz(f, d=0.45):
    t = t_(d)
    y = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) + 0.15 * np.sin(6 * np.pi * f * t)
    return y * np.exp(-t * 11) * np.minimum(1, t * 900)


def musicbox(f, d=1.6):
    t = t_(d)
    y = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 5) + 0.12 * np.sin(2 * np.pi * 6.2 * f * t) * np.exp(-t * 9)
    return y * np.exp(-t * 2.6) * np.minimum(1, t * 3000)


def chime(f, d=2.5):
    t = t_(d)
    return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in ((1, 1, 1.6), (2.76, .35, 3.5), (5.4, .15, 6))) * np.minimum(1, t * 2000)


def softbass(f, d=0.7):
    t = t_(d)
    return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 4) * np.minimum(1, t * 200)


def softkick():
    t = t_(0.35); f = 42 + 70 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10)


def noise_hit(d, cut_lo, cut_hi, decay):
    t = t_(d); n = rng.standard_normal(len(t))
    return hp(lp(n, cut_hi), cut_lo) * np.exp(-t * decay)


def snap():
    t = t_(0.08)
    return noise_hit(0.08, 1800, 7000, 60) + 0.4 * np.sin(2 * np.pi * 2100 * t) * np.exp(-t * 80)


def bell_tick():
    t = t_(0.25)
    return sum(np.sin(2 * np.pi * f * t) for f in (5400, 6650, 7900, 9100)) * np.exp(-t * 26) * 0.25 + noise_hit(0.25, 6000, 12000, 30) * 0.5


# ---------------------------------------------------------------- styles
def lofi(total):
    bpm = 78; B = 60 / bpm; BAR = 4 * B
    ch = [[("F", 3), ("A", 3), ("C", 4), ("E", 4)], [("E", 3), ("G", 3), ("B", 3), ("D", 4)],
          [("D", 3), ("F", 3), ("A", 3), ("C", 4)], [("C", 3), ("E", 3), ("G", 3), ("B", 3)]]
    mel = [[(0.5, "A", 5), (1.5, "C", 6), (3, "E", 5)], [(1, "G", 5), (2.5, "B", 5)],
           [(0.5, "F", 5), (1.5, "A", 5), (3, "C", 6)], [(1, "E", 5), (2, "G", 5), (3.5, "D", 5)]]
    L = int((total + 2) * SR); keys, bs, drm, mel_b = (np.zeros(L) for _ in range(4))
    kk = softkick(); hh = noise_hit(0.09, 5000, 11000, 45) * 0.18
    for b in range(int(total / BAR) + 2):
        t0 = b * BAR; c = ch[b % 4]
        for beat in (0, 2.5):
            for j, (n, o) in enumerate(c): add(keys, t0 + beat * B + j * 0.018, epiano(hz(n, o)), 0.55 if beat else 0.7)
        for beat in (0, 2.75): add(bs, t0 + beat * B, softbass(hz(c[0][0], 2), 0.9))
        if b >= 1:
            for beat in (0, 2.5): add(drm, t0 + beat * B, kk, 0.6)
            for e in range(8): add(drm, t0 + e * B / 2 + (0.03 if e % 2 else 0), hh, 1 if e % 2 else 0.6)
        if b >= 2 and b % 2 == 0:
            for beat, n, o in mel[(b // 2) % 4]: add(mel_b, t0 + beat * B, epiano(hz(n, o), 1.2), 0.35)
    vinyl = lp(rng.standard_normal(L), 2500) * 0.0025
    return 0.32 * keys + 0.45 * bs + 0.4 * drm + 0.3 * mel_b + vinyl


def pizz_office(total):
    bpm = 104; B = 60 / bpm; BAR = 4 * B
    ch = [[("G", 3), ("D", 4), ("B", 3), ("G", 4)], [("E", 3), ("B", 3), ("G", 3), ("E", 4)],
          [("C", 3), ("G", 3), ("E", 3), ("C", 4)], [("D", 3), ("A", 3), ("F#", 3), ("D", 4)]]
    hook = [[(0, "B", 5), (0.5, "D", 6), (1.5, "B", 5), (2, "G", 5)], [(0, "G", 5), (1, "B", 5), (2.5, "E", 6)],
            [(0, "E", 5), (0.5, "G", 5), (1.5, "C", 6), (3, "G", 5)], [(0, "F#", 5), (1, "A", 5), (2, "D", 6), (3.5, "A", 5)]]
    L = int((total + 2) * SR); arp, bs, perc, top = (np.zeros(L) for _ in range(4))
    sn = snap()
    for b in range(int(total / BAR) + 2):
        t0 = b * BAR; c = ch[b % 4]
        for e in range(8): add(arp, t0 + e * B / 2, pizz(hz(*c[e % 4])), 0.8 if e % 2 == 0 else 0.55)
        for beat in (0, 1, 2, 3): add(bs, t0 + beat * B, pizz(hz(c[0][0], 2), 0.5), 0.9 if beat % 2 == 0 else 0.6)
        if b >= 1:
            for beat in (1, 3): add(perc, t0 + beat * B, sn, 0.5)
        if b >= 2 and b % 2 == 1:
            for beat, n, o in hook[b % 4]: add(top, t0 + beat * B, pizz(hz(n, o), 0.6), 0.45)
    return 0.3 * arp + 0.4 * bs + 0.35 * perc + 0.35 * top


def musicbox_waltz(total):
    bpm = 96; B = 60 / bpm; BAR = 3 * B
    ch = [("D", [("D", 4), ("F#", 4), ("A", 4)]), ("B", [("B", 3), ("D", 4), ("F#", 4)]),
          ("G", [("G", 3), ("B", 3), ("D", 4)]), ("A", [("A", 3), ("C#", 4), ("E", 4)])]
    mel = [[(0, "F#", 6), (1, "A", 6), (2, "D", 7)], [(0, "F#", 6), (1.5, "D", 6), (2, "B", 5)],
           [(0, "G", 6), (1, "B", 6), (2, "D", 7)], [(0, "E", 6), (1, "C#", 6), (2, "A", 5)],
           [(0, "A", 6), (1, "F#", 6), (2, "D", 6)], [(0, "D", 6), (1, "F#", 6), (2.5, "B", 5)],
           [(0, "B", 5), (1, "D", 6), (2, "G", 6)], [(0, "A", 5), (1.5, "C#", 6), (2, "E", 6)]]
    L = int((total + 2) * SR); box, acc, bells, bs = (np.zeros(L) for _ in range(4))
    bt = bell_tick()
    for b in range(int(total / BAR) + 2):
        t0 = b * BAR; root, notes = ch[b % 4]
        add(bs, t0, softbass(hz(root, 2), 1.4), 0.8)
        for beat in (1, 2):
            for j, (n, o) in enumerate(notes): add(acc, t0 + beat * B + j * 0.01, musicbox(hz(n, o), 0.9), 0.35)
        for beat, n, o in mel[b % 8]: add(box, t0 + beat * B, musicbox(hz(n, o)), 0.6)
        if b >= 1:
            for e in range(6): add(bells, t0 + e * B / 2, bt, 0.7 if e % 2 == 0 else 0.4)
    return 0.4 * box + 0.3 * acc + 0.35 * bells + 0.4 * bs


def cozy_piano(total):
    bpm = 86; B = 60 / bpm; BAR = 4 * B
    ch = [[("A", 2), ("E", 3), ("A", 3), ("C#", 4), ("E", 4)], [("F#", 2), ("C#", 3), ("F#", 3), ("A", 3), ("C#", 4)],
          [("D", 2), ("A", 2), ("D", 3), ("F#", 3), ("A", 3)], [("E", 2), ("B", 2), ("E", 3), ("G#", 3), ("B", 3)]]
    order = [0, 1, 2, 3, 4, 3, 2, 1]
    tops = [("C#", 6), ("A", 5), ("F#", 5), ("G#", 5)]
    L = int((total + 2) * SR); pno, bs, ch_b, sh = (np.zeros(L) for _ in range(4))
    shk = noise_hit(0.12, 4000, 10000, 30) * 0.15
    for b in range(int(total / BAR) + 2):
        t0 = b * BAR; c = ch[b % 4]
        for e, k in enumerate(order): add(pno, t0 + e * B / 2, piano(hz(*c[k]), 1.6), 0.75 if e % 4 == 0 else 0.5)
        add(bs, t0, softbass(hz(c[0][0], 1), 1.6), 0.9); add(bs, t0 + 2 * B, softbass(hz(c[1][0], 2), 1.2), 0.6)
        add(ch_b, t0, chime(hz(*tops[b % 4])), 0.35)
        if b >= 1:
            for e in range(8): add(sh, t0 + e * B / 2, shk, 1 if e % 2 else 0.5)
    return 0.35 * pno + 0.45 * bs + 0.3 * ch_b + 0.5 * sh


STYLES = {"lofi": lofi, "pizz": pizz_office, "musicbox": musicbox_waltz, "piano": cozy_piano}


def bed(style, total):
    x = STYLES[style](total)[: int(total * SR)]
    x = x - np.convolve(x, np.ones(2400) / 2400, "same") * 0  # (no DC issues; kept for clarity)
    fade = int(1.2 * SR); x[-fade:] *= np.linspace(1, 0, fade) ** 1.5
    x[: int(0.05 * SR)] *= np.linspace(0, 1, int(0.05 * SR))
    return x / (np.abs(x).max() + 1e-9)
