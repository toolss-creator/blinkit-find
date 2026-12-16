"""Generic reel builder (same style as the first (avocado) reel), driven by a per-video config in reels.py.

For each reel it:
  * snaps every cut to a quiet gap in the voice and adds 2-frame audio fades,
  * centres the subject on every cut (Apple Vision face detection) and keeps her head below the header,
  * renders header / text-box PNGs, a ducked music bed, whooshes, pops and cute SFX,
  * writes one Premiere XML (one sequence) into reels/<id>/.

Run with the whisper Python (numpy + numba):  python -I build_reel.py C1445 [C1446 ...]
"""
import sys, json, subprocess, wave, statistics as st
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_sound as ms          # noqa: E402  music(), duck(), SFX synths, write()
import make_cute_sfx as cs       # noqa: E402  wow / angel / aww / cash / squeak ...
from PIL import Image, ImageDraw, ImageFont, ImageFilter  # noqa: E402

FPS, W, H, SR = 25, 2160, 3840, 48000
FADE = 2
TARGET_Y = 870          # head top lands here on screen (header bottom is ~816)
MAX_SCALE = 130
FACE_SWIFT = HERE / "tools/face.swift"
FONTS = Path.home() / "Library/Fonts"
BI, B = str(FONTS / "Poppins-ExtraBoldItalic.ttf"), str(FONTS / "Poppins-ExtraBold.ttf")
EMOJI = "/System/Library/Fonts/Apple Color Emoji.ttc"
RATE = f"<rate><timebase>{FPS}</timebase><ntsc>FALSE</ntsc></rate>"


def fr(s): return int(round(s * FPS))
def url(p): return "file://" + str(p).replace(" ", "%20")


# ---------------------------------------------------------------- graphics
def canvas(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def tsize(font, s):
    l, t, r, b = font.getbbox(s); return r - l, b - t, l, t


def emoji_img(e, size):
    em = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
    ImageDraw.Draw(em).text((0, 0), e, font=ImageFont.truetype(EMOJI, 160), embedded_color=True)
    return em.crop(em.getbbox()).resize((size, size), Image.LANCZOS)


def header_png(path, tag, title, emoji, top=480, blinkit=False):
    """Yellow tag box (+ emoji) over a white italic title with soft shadow."""
    img = canvas(); d = ImageDraw.Draw(img)
    f = ImageFont.truetype(B, 122)
    pad_x, pad_y = 38, 22
    if blinkit:
        w1, h1, l1, t1 = tsize(f, "blink"); w2, *_ = tsize(f, "it"); bw = w1 + w2 + 2 * pad_x - 4
    else:
        w1, h1, l1, t1 = tsize(f, tag); bw = w1 + 2 * pad_x
    bh = h1 + 2 * pad_y
    em = emoji_img(emoji, 150) if emoji else None
    gap = 34
    row = bw + (gap + em.width if em else 0)
    x0 = (W - row) // 2
    d.rectangle([x0, top, x0 + bw, top + bh], fill=(248, 203, 70, 255))
    tx, ty = x0 + pad_x - l1, top + pad_y - t1
    if blinkit:
        d.text((tx, ty), "blink", font=f, fill=(12, 12, 12, 255))
        d.text((tx + w1 + l1 - 4, ty), "it", font=f, fill=(12, 131, 31, 255))
    else:
        d.text((tx, ty), tag, font=f, fill=(12, 12, 12, 255))
    if em: img.alpha_composite(em, (x0 + bw + gap, top + (bh - em.height) // 2))
    ft = ImageFont.truetype(BI, 112)
    tw, th, tl, tt = tsize(ft, title)
    tx, ty = (W - tw) // 2 - tl, top + bh + 30 - tt
    sh = canvas(); ImageDraw.Draw(sh).text((tx, ty + 6), title, font=ft, fill=(0, 0, 0, 200))
    img = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), img)
    ImageDraw.Draw(img).text((tx, ty), title, font=ft, fill=(255, 255, 255, 255))
    img.save(path)


def box_png(path, lines, size=118, center_y=2520, color=(225, 6, 0, 255)):
    img = canvas(); d = ImageDraw.Draw(img)
    f = ImageFont.truetype(BI, size)
    sizes = [tsize(f, s) for s in lines]
    lh = int(size * 1.12)
    bw = max(s[0] for s in sizes) + 120; bh = lh * len(lines) + 44
    x0, y0 = (W - bw) // 2, center_y - bh // 2
    d.rectangle([x0, y0, x0 + bw, y0 + bh], fill=color)
    for i, (s, (w, h, l, t)) in enumerate(zip(lines, sizes)):
        d.text(((W - w) // 2 - l, y0 + 22 + i * lh + (lh - h) // 2 - t), s, font=f, fill=(255, 255, 255, 255))
    img.save(path)


# ---------------------------------------------------------------- audio helpers
def read_wav(p):
    with wave.open(str(p)) as w:
        sw, n, raw = w.getsampwidth(), w.getnframes(), None
        raw = w.readframes(n)
    if sw == 3:
        b = np.frombuffer(raw, np.uint8).reshape(-1, 3)
        return ((b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16)) << 8 >> 8) / 2 ** 23
    return np.frombuffer(raw, np.int16) / 32768


def loud_map(v, hop=0.02):
    n = int(hop * SR); k = len(v) // n
    return 20 * np.log10(np.sqrt((v[: k * n].reshape(k, n) ** 2).mean(1)) + 1e-9)


def snap(t, lm, direction, hop=0.02, reach=0.35, quiet=-36):
    """Move a cut point to the nearest quiet moment (direction -1 = earlier for in-points, +1 = later for outs)."""
    i0 = int(t / hop)
    for k in range(int(reach / hop) + 1):
        for i in ((i0 + direction * k, i0 - direction * k) if k else (i0,)):
            if 0 <= i < len(lm) and lm[i] < quiet: return round(i * hop * FPS) / FPS
    return t


# ---------------------------------------------------------------- faces
def faces(src, times, work):
    work.mkdir(parents=True, exist_ok=True)
    paths = []
    for t in times:
        p = work / f"f_{t:08.2f}.png"
        if not p.exists():
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1",
                            "-vf", "scale=540:960", str(p)], check=True)
        paths.append(p)
    out = subprocess.run(["swift", str(FACE_SWIFT), *map(str, paths)], capture_output=True, text=True).stdout
    res = {}
    for line in out.splitlines():
        parts = line.rsplit(" ", 3)          # paths contain spaces ("blinkit brai")
        if len(parts) == 4:
            try: res[parts[0]] = tuple(map(float, parts[1:]))
            except ValueError: pass
    return [res.get(str(p)) for p in paths]


def framing(face_list, zoom_pts, max_scale=MAX_SCALE, head_k=0.95, cx=None):
    """Per-keyframe (scale%, dx, dy) that centres the face and puts the head top at TARGET_Y."""
    fl = [f for f in face_list if f]
    if not fl: return [(z, 0.0, 0.0) for _, z in zoom_pts]
    fx = cx if cx is not None else st.median(f[0] for f in fl); fy = st.median(f[1] for f in fl); fw = st.median(f[2] for f in fl)
    head = fy * H - head_k * fw * W     # head_k > 1 for hats
    floor = min(max_scale, 100 / (1 - 2 * abs(fx - 0.5)) + 1)
    out = []
    for _, z in zoom_pts:
        z = max(z, floor); s = z / 100
        rx, ry = W / 2 * (s - 1), H / 2 * (s - 1) - 8
        dx = max(-rx, min(rx, -(fx - 0.5) * W * s))
        dy = max(-ry, min(ry, TARGET_Y - H / 2 - (head - H / 2) * s))
        out.append((round(z, 1), dx, dy))
    return out


# ---------------------------------------------------------------- XML pieces
def motion(pts, base):
    """pts: [(sec_into_clip, scale, dx, dy)]. Keyframe <when> is in SOURCE frames. Position = px / 3840 on both axes."""
    def param(pid, name, fmt):
        first = fmt(pts[0])
        kf = "" if len(pts) == 1 else "".join(f"<keyframe><when>{base + fr(p[0])}</when>{fmt(p)}</keyframe>" for p in pts)
        return f'<parameter authoringApp="PremierePro"><parameterid>{pid}</parameterid><name>{name}</name>{first}{kf}</parameter>'
    sc = param("scale", "Scale", lambda p: f"<value>{p[1]}</value>")
    ce = param("center", "Center", lambda p: f"<value><horiz>{p[2] / H:.6f}</horiz><vert>{p[3] / H:.6f}</vert></value>")
    return f"<filter><effect><name>Basic Motion</name><effectid>basic</effectid><effectcategory>motion</effectcategory><effecttype>motion</effecttype><mediatype>video</mediatype>{sc}{ce}</effect></filter>"


def pop_motion():
    pts = [(0, 80), (0.12, 108), (0.24, 100)]
    kf = "".join(f"<keyframe><when>{fr(t)}</when><value>{v}</value></keyframe>" for t, v in pts)
    return f'<filter><effect><name>Basic Motion</name><effectid>basic</effectid><effectcategory>motion</effectcategory><effecttype>motion</effecttype><mediatype>video</mediatype><parameter authoringApp="PremierePro"><parameterid>scale</parameterid><name>Scale</name><value>80</value>{kf}</parameter></effect></filter>'


def audio_fade(d, fin, fout, base):
    pts = ([(0, 0), (FADE, 1)] if fin else []) + ([(d - FADE, 1), (d, 0)] if fout else [])
    if not pts: return ""
    kf = "".join(f"<keyframe><when>{base + w}</when><value>{v}</value></keyframe>" for w, v in pts)
    return f'<filter><effect><name>Audio Levels</name><effectid>audiolevels</effectid><effectcategory>audiolevels</effectcategory><effecttype>audiolevels</effecttype><mediatype>audio</mediatype><parameter authoringApp="PremierePro"><parameterid>level</parameterid><name>Level</name><valuemin>0</valuemin><valuemax>3.98109</valuemax><value>1</value>{kf}</parameter></effect></filter>'


def still_item(k, path, start, end, pop):
    d = end - start
    return f"""<clipitem id="g-{k}"><name>{path.name}</name><enabled>TRUE</enabled><duration>{d}</duration>{RATE}
<start>{start}</start><end>{end}</end><in>0</in><out>{d}</out>
<file id="gf-{k}"><name>{path.name}</name><pathurl>{url(path)}</pathurl>{RATE}<duration>{d}</duration>
<media><video><samplecharacteristics><width>{W}</width><height>{H}</height></samplecharacteristics></video></media></file>{pop_motion() if pop else ''}</clipitem>"""


def wav_item(k, path, start, d):
    return f"""<clipitem id="x-{k}"><name>{path.name}</name><enabled>TRUE</enabled><duration>{d}</duration>{RATE}
<start>{start}</start><end>{start + d}</end><in>0</in><out>{d}</out>
<file id="xf-{k}"><name>{path.name}</name><pathurl>{url(path)}</pathurl>{RATE}<duration>{d}</duration>
<media><audio><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics><channelcount>1</channelcount></audio></media></file>
<sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack></clipitem>"""


# ---------------------------------------------------------------- build
SFX = {"whoosh": lambda: ms.sfx_whoosh(0.45), "pop": ms.sfx_pop, "ding": ms.sfx_ding, "sparkle": ms.sfx_sparkle,
       "boing": ms.sfx_boing, "scratch": ms.sfx_scratch, "wow": cs.sfx_wow, "angel": cs.sfx_angel, "aww": cs.sfx_aww,
       "mwah": cs.sfx_mwah, "cash": cs.sfx_cash, "squeak": cs.sfx_squeak, "jingle": cs.sfx_jingle, "heart": cs.sfx_heart,
       "slide": cs.sfx_slide_whistle, "drumroll": lambda: cs.sfx_drumroll(1.4), "nom": cs.sfx_nom,
       "twinkle": cs.sfx_twinkle_hook}
PEAK = {"whoosh": -17, "pop": -10, "ding": -15, "sparkle": -16, "boing": -14, "scratch": -12, "wow": -15, "angel": -13,
        "aww": -15, "mwah": -13, "cash": -15, "squeak": -16, "jingle": -19, "heart": -17, "slide": -16, "drumroll": -17,
        "nom": -15, "twinkle": -16}
MAXLEN = {"angel": 2.9, "aww": 1.6, "wow": 1.0}


def build(cfg):
    rid = cfg["id"]; out = HERE / "reels" / rid; out.mkdir(parents=True, exist_ok=True)
    src, voice_p = cfg["src"], HERE / "videos" / rid / "voice_fixed.wav"
    src_frames = int(cfg["src_dur"] * FPS)
    voice = read_wav(voice_p); lm = loud_map(voice)

    # 1. cuts snapped to quiet gaps
    cuts, opts = [], []
    for c in cfg["cuts"]:
        a, b, zoom = c[0], c[1], c[2]
        a2 = a if c[3:4] == ("keep",) else snap(a, lm, -1)
        b2 = b if c[3:4] == ("keep",) else snap(b, lm, +1)
        cuts.append((a2, b2, zoom))
        opts.append(next((o for o in c[3:] if isinstance(o, dict)), {}))
    for i in range(len(cuts) - 1):  # snapping must not create overlaps between neighbours
        if cuts[i][1] > cuts[i + 1][0] and cuts[i][0] < cuts[i + 1][0]:
            cuts[i] = (cuts[i][0], cuts[i + 1][0], cuts[i][2])
    starts, t = [], 0
    for a, b, _ in cuts: starts.append(t); t += fr(b) - fr(a)
    total = t
    T = total / FPS

    def seq(src_t):
        """source seconds -> sequence seconds (None if that moment was cut)."""
        for (a, b, _), s0 in zip(cuts, starts):
            if a - 1e-6 <= src_t < b: return s0 / FPS + (src_t - a)
        return None

    # 2. framing per cut
    times = []
    for a, b, _ in cuts: times += [a + 0.1, (a + b) / 2, b - 0.12]
    fc = faces(src, times, HERE / "videos" / rid / "faces")
    v_items, a_items, frames_pts = [], [], []
    for i, ((a, b, zoom), s0) in enumerate(zip(cuts, starts)):
        zp = zoom if isinstance(zoom, list) else [(0, zoom)]
        fm = framing(fc[3 * i: 3 * i + 3], zp, cfg.get("max_scale", MAX_SCALE), cfg.get("head_k", 0.95), opts[i].get("cx"))
        pts = [(tz, z, dx, dy) for (tz, _), (z, dx, dy) in zip(zp, fm)]
        frames_pts.append(pts)
        cin, cout = fr(a), fr(b)
        cont_prev = i > 0 and fr(cuts[i - 1][1]) == cin
        cont_next = i + 1 < len(cuts) and fr(cuts[i + 1][0]) == cout
        fid = (f'<file id="file-1"><name>{Path(src).name}</name><pathurl>{url(src)}</pathurl>{RATE}<duration>{src_frames}</duration>'
               f'<media><video><samplecharacteristics><width>{W}</width><height>{H}</height></samplecharacteristics></video>'
               f'<audio><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics><channelcount>2</channelcount></audio></media></file>') if i == 0 else '<file id="file-1"/>'
        vid = (f'<file id="file-2"><name>{voice_p.name}</name><pathurl>{url(voice_p)}</pathurl>{RATE}<duration>{src_frames}</duration>'
               f'<media><audio><samplecharacteristics><depth>24</depth><samplerate>48000</samplerate></samplecharacteristics><channelcount>1</channelcount></audio></media></file>') if i == 0 else '<file id="file-2"/>'
        common = f"<enabled>TRUE</enabled><duration>{src_frames}</duration>{RATE}<start>{s0}</start><end>{s0 + cout - cin}</end><in>{cin}</in><out>{cout}</out>"
        v_items.append(f'<clipitem id="v-{i}"><name>{Path(src).name}</name>{common}{fid}{motion(pts, cin)}</clipitem>')
        a_items.append(f'<clipitem id="a-{i}"><name>{voice_p.name}</name>{common}{vid}<sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack>{audio_fade(cout - cin, not cont_prev, not cont_next, cin)}</clipitem>')
        print(f"  {s0 / FPS:5.1f}s src {a:6.2f}-{b:6.2f}  scale {pts[0][1]}..{pts[-1][1]}  dx {pts[0][2]:+.0f} dy {pts[0][3]:+.0f}")

    # 3. graphics
    g_tracks = []
    hp = out / "header.png"; header_png(hp, **cfg["header"])
    g_tracks.append(still_item(0, hp, 0, total, False))
    for k, bx in enumerate(cfg.get("boxes", []), 1):
        p = out / f"{bx['name']}.png"; box_png(p, bx["lines"], bx.get("size", 118), bx.get("y", 2520))
        a = fr(seq(bx["at"])); b = total if bx.get("until") is None else fr(seq(bx["until"] - 0.05) + 0.05)
        g_tracks.append(still_item(k, p, a, b, True))

    # 4. sound: voice timeline -> ducked music, SFX
    vt = np.zeros(int(T * SR) + SR)
    for (a, b, _), s0 in zip(cuts, starts): ms.add(vt, s0 / FPS, voice[int(a * SR):int(b * SR)])
    bed = ms.duck(ms.music(T, None), vt) * ms.db(-1)
    mp = out / "music_bed.wav"; ms.write(mp, bed)
    events = [("twinkle", 0.0)]
    events += [("whoosh", starts[i] / FPS - 0.3) for i in cfg.get("whoosh_cuts", [])]
    events += [("pop", fr(seq(bx["at"])) / FPS) for bx in cfg.get("boxes", [])]
    for name, src_t, *lead in cfg.get("sfx", []):
        s = seq(src_t)
        if s is not None: events.append((name, max(0.0, s - (lead[0] if lead else 0))))
    lanes, items, k = {}, [], 0
    mix = np.zeros_like(bed)
    for name, s in sorted(events, key=lambda e: e[1]):
        x = ms.norm(SFX[name](), PEAK[name])
        cap = int(MAXLEN.get(name, 9) * SR)
        if len(x) > cap: x = x[:cap]; x[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR))
        if s + len(x) / SR > T: x = x[: max(480, int((T - s) * SR))]; x[-480:] *= np.linspace(1, 0, 480)
        p = out / f"sfx_{k:02d}_{name}.wav"; ms.write(p, x); ms.add(mix, s, x)
        st_f, d = fr(s), max(1, int(len(x) / SR * FPS))
        lane = next(l for l in range(3, 9) if lanes.get(l, -1) <= st_f)
        lanes[lane] = st_f + d + 1
        items.append((lane, wav_item(k, p, st_f, min(d, total - st_f)))); k += 1
    a_tracks = [f"<track>{''.join(a_items)}</track>", f"<track>{wav_item(900, mp, 0, total)}</track>"]
    for lane in range(3, max(lanes or [2]) + 1):
        a_tracks.append(f"<track>{''.join(it for l, it in items if l == lane)}</track>")

    # 5. XML
    fmt = f"<format><samplecharacteristics>{RATE}<width>{W}</width><height>{H}</height><pixelaspectratio>square</pixelaspectratio><fielddominance>none</fielddominance></samplecharacteristics></format>"
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE xmeml>
<xmeml version="4"><sequence id="seq-{rid}"><name>{cfg['name']}</name><duration>{total}</duration>{RATE}
<media><video>{fmt}<track>{''.join(v_items)}</track>{''.join(f'<track>{g}</track>' for g in g_tracks)}</video>
<audio><numOutputChannels>2</numOutputChannels>{''.join(a_tracks)}</audio></media>
</sequence></xmeml>"""
    xp = HERE / f"{rid}_{cfg['slug']}.xml"; xp.write_text(xml)
    full = vt[: len(bed)] + bed + mix
    ms.write(out / "preview_mix.wav", full / max(1.0, np.abs(full).max() / ms.db(-1)))
    json.dump({"cuts": cuts, "starts": starts, "total": total, "frames": frames_pts}, open(out / "timeline.json", "w"))
    overlays = [(hp, 0, T)] + [(out / f"{bx['name']}.png", fr(seq(bx["at"])) / FPS,
                                 T if bx.get("until") is None else fr(seq(bx["until"] - 0.05) + 0.05) / FPS) for bx in cfg.get("boxes", [])]
    if "--no-preview" not in sys.argv:
        preview(src, cuts, frames_pts, overlays, out / "preview_mix.wav", HERE / f"{rid}_{cfg['slug']}_PREVIEW.mp4")
    print(f"{rid}: {len(cuts)} cuts, {T:.1f}s, {k} sfx -> {xp.name}")
    return xp


def lerp(pts, dur, fn):
    """ffmpeg expression in input time `it` interpolating fn(point) through keyframes."""
    pts = list(pts) + [(dur,) + tuple(pts[-1][1:])]
    expr = f"{fn(pts[-1]):.6f}"
    for pa, pb in reversed(list(zip(pts, pts[1:]))):
        if pb[0] <= pa[0]: continue
        a, b = fn(pa), fn(pb)
        expr = f"if(lt(it,{pb[0]}),{a:.6f}+({b - a:.6f})*(it-{pa[0]})/{pb[0] - pa[0]},{expr})"
    return expr


def preview(src, cuts, frames_pts, overlays, mix_wav, dst):
    """540x960 preview: same crop/zoom as the Premiere motion, graphics burned in, full audio mix."""
    parts = []
    for i, ((a, b, _), pts) in enumerate(zip(cuts, frames_pts)):
        z = lerp(pts, b - a, lambda p: p[1] / 100)
        x = lerp(pts, b - a, lambda p: 0.5 - 0.5 / (p[1] / 100) - p[2] / W / (p[1] / 100))
        y = lerp(pts, b - a, lambda p: 0.5 - 0.5 / (p[1] / 100) - p[3] / H / (p[1] / 100))
        parts.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,scale=1080:1920,"
                     f"zoompan=z='{z}':d=1:x='iw*({x})':y='ih*({y})':s=540x960:fps=25,setsar=1[v{i}];")
    g = "".join(parts) + "".join(f"[v{i}]" for i in range(len(cuts))) + f"concat=n={len(cuts)}:v=1:a=0[cv];"
    last = "cv"
    for k, (png, ta, tb) in enumerate(overlays):
        g += f"[{k + 2}:v]scale=540:960[o{k}];[{last}][o{k}]overlay=enable='between(t,{ta:.2f},{tb:.2f})'[x{k}];"
        last = f"x{k}"
    inputs = ["-i", src, "-i", str(mix_wav)] + sum((["-i", str(p)] for p, *_ in overlays), [])
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", g.rstrip(";"), "-map", f"[{last}]", "-map", "1:a",
                    "-c:v", "libx264", "-crf", "23", "-preset", "veryfast", "-r", "25", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", str(dst)], check=True)


if __name__ == "__main__":
    import reels
    for rid in [a for a in sys.argv[1:] if not a.startswith("--")]:
        build(reels.REELS[rid])
