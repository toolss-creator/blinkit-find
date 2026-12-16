"""Builds the funny cut of C1442.MP4 (v3) as Premiere XML + an ffmpeg preview.

v3 changes: no off-camera talk, short silent unboxing beat, "gatiya harakat" removed,
every cut snapped to a silent gap + 2-frame audio fades, header in the Reels safe zone,
and every shot reframed (min 112% scale, shifted down) so her head stays below the header.
"""
import subprocess, sys
from pathlib import Path

SRC = __import__("os").environ.get("REEL_SRC", "footage") + "/C1442.MP4"
OUT = Path(__file__).resolve().parent
GFX = OUT / "graphics"
NAME = "TEMP import - delete me"
FPS = 25
W, H = 2160, 3840
SRC_FRAMES = int(166.56 * FPS)
FADE = 2  # audio fade frames at each cut

# Head-clearance framing: head top sits at ~800px in the raw frame; header bottom is ~816px.
HEAD_Y, TARGET_Y = 800, 870

# (in_sec, out_sec, zoom, note). zoom = number (static %) or list of (sec_into_clip, %) keyframes.
# All in/out points sit in silent gaps (checked against the loudness map).
CUTS = [
    (3.45, 8.35, [(0, 112), (4.9, 128)], "Hook push-in: Blinkit pe pyaar ho jayega"),
    (21.25, 23.20, 120, "Bag rip -> avocado reveal"),
    (72.85, 77.98, [(0, 122), (5.13, 145)], "Nikal ja bhai nikal ja (unboxing, comedy creep-in)"),
    (79.15, 81.58, 118, "Avocado pops out of the plastic"),
    (92.80, 96.95, 112, "Ordered this... so cute"),
    (97.38, 102.33, 118, "Keychain, under 150 on Blinkit"),
    (110.87, 114.97, 112, "1st soft toy, 2nd keychain"),
    (122.05, 124.00, 122, "Blooper: third... avocado (fumble)"),
    (130.78, 132.05, 130, "Blooper: third... avocado again"),
    (132.05, 133.32, [(0, 112), (0.16, 150)], "I think we are saying it wrong: SNAP zoom"),
    (140.50, 146.02, 112, "Thirdly: reminds me to eat healthy"),
    (151.28, 153.85, 120, "You should buy this, buy it"),
    (162.00, 165.00, 112, "CTA: comment for link... come on bye"),
]
# overlays: (png, start: sec or (cut_index, sec_into_cut), end same / None = sequence end, pop?)
OVERLAYS = [
    ("header.png", 0, None, False),
    ("price.png", (5, 3.62), (6, 0.30), True),   # on the word "150"
    ("cta.png", (12, 0.95), None, True),          # on "comment"
]


def fr(s): return int(round(s * FPS))


def url(p): return "file://" + str(p).replace(" ", "%20")


def shift(scale):
    """Downward offset (px) that puts the head top at TARGET_Y, limited so no black edge shows."""
    s = scale / 100
    need = TARGET_Y - H / 2 + (H / 2 - HEAD_Y) * s
    room = H / 2 * (s - 1) - 8
    return max(0.0, min(need, room))


def kf_param(pid, name, points, fmt, base=0):
    first = fmt(points[0][1])
    if len(points) == 1:
        return f"<parameter authoringApp=\"PremierePro\"><parameterid>{pid}</parameterid><name>{name}</name>{first}</parameter>"
    kf = "".join(f"<keyframe><when>{base + fr(t)}</when>{fmt(v)}</keyframe>" for t, v in points)
    return f"<parameter authoringApp=\"PremierePro\"><parameterid>{pid}</parameterid><name>{name}</name>{first}{kf}</parameter>"


def motion(zoom, reframe=True, base=0):
    """Keyframe <when> is in SOURCE frames (Premiere/FCP7 xmeml), so offset by the clip in-point `base`."""
    pts = zoom if isinstance(zoom, list) else [(0, zoom)]
    if all(v == 100 for _, v in pts) and not reframe: return ""
    sc = kf_param("scale", "Scale", pts, lambda v: f"<value>{v}</value>", base)
    params = sc
    if reframe:
        cpts = [(t, shift(v) / H) for t, v in pts]
        params += kf_param("center", "Center", cpts, lambda v: f"<value><horiz>0</horiz><vert>{v:.5f}</vert></value>", base)
    return f"""<filter><effect><name>Basic Motion</name><effectid>basic</effectid><effectcategory>motion</effectcategory><effecttype>motion</effecttype><mediatype>video</mediatype>{params}</effect></filter>"""


def audio_fade(d, fade_in, fade_out, base=0):
    pts = []
    if fade_in: pts += [(0, 0), (FADE, 1)]
    if fade_out: pts += [(d - FADE, 1), (d, 0)]
    if not pts: return ""
    kf = "".join(f"<keyframe><when>{base + w}</when><value>{v}</value></keyframe>" for w, v in pts)
    return f"""<filter><effect><name>Audio Levels</name><effectid>audiolevels</effectid><effectcategory>audiolevels</effectcategory><effecttype>audiolevels</effecttype><mediatype>audio</mediatype>
<parameter authoringApp="PremierePro"><parameterid>level</parameterid><name>Level</name><valuemin>0</valuemin><valuemax>3.98109</valuemax><value>1</value>{kf}</parameter></effect></filter>"""


RATE = f"<rate><timebase>{FPS}</timebase><ntsc>FALSE</ntsc></rate>"
FILE = f"""<file id="file-1"><name>C1442.MP4</name><pathurl>{url(SRC)}</pathurl>{RATE}<duration>{SRC_FRAMES}</duration>
<media><video><samplecharacteristics><width>{W}</width><height>{H}</height></samplecharacteristics></video>
<audio><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics><channelcount>2</channelcount></audio></media></file>"""


def clipitem(kind, i, start, end, cin, cout, zoom, fin, fout):
    if kind == "v":
        fid = FILE if i == 0 else '<file id="file-1"/>'
        name, extra = "C1442.MP4", motion(zoom, base=cin)
    else:  # cleaned mono voice (right mic channel, denoised, compressed, -14 LUFS), same timing as the MP4
        fid = VOICE_FILE if i == 0 else '<file id="file-2"/>'
        name = VOICE.name
        extra = "<sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack>" + audio_fade(cout - cin, fin, fout, base=cin)
    return f"""<clipitem id="{kind}-{i}"><name>{name}</name><enabled>TRUE</enabled><duration>{SRC_FRAMES}</duration>{RATE}
<start>{start}</start><end>{end}</end><in>{cin}</in><out>{cout}</out>{fid}{extra}</clipitem>"""


VOICE = OUT / "audio/C1442_voice_fixed.wav"
VOICE_FILE = f"""<file id="file-2"><name>{VOICE.name}</name><pathurl>{url(VOICE)}</pathurl>{RATE}<duration>{SRC_FRAMES}</duration>
<media><audio><samplecharacteristics><depth>24</depth><samplerate>48000</samplerate></samplecharacteristics><channelcount>1</channelcount></audio></media></file>"""


def still(i, png, start, end, pop):
    d = end - start
    return f"""<clipitem id="g-{i}"><name>{png}</name><enabled>TRUE</enabled><duration>{d}</duration>{RATE}
<start>{start}</start><end>{end}</end><in>0</in><out>{d}</out>
<file id="gf-{i}"><name>{png}</name><pathurl>{url(GFX / png)}</pathurl>{RATE}<duration>{d}</duration>
<media><video><samplecharacteristics><width>{W}</width><height>{H}</height></samplecharacteristics></video></media></file>{motion([(0, 80), (0.12, 108), (0.24, 100)], reframe=False) if pop else ''}</clipitem>"""


def timeline():
    starts, t = [], 0
    for s, e, *_ in CUTS:
        starts.append(t); t += fr(e) - fr(s)
    return starts, t


def seq_time(x, starts, total):
    if x is None: return total
    if isinstance(x, tuple): return starts[x[0]] + fr(x[1])
    return fr(x)


def contiguous(i, j):
    """True when cut j continues straight on from cut i in the source (no audible edit)."""
    return 0 <= i < len(CUTS) and 0 <= j < len(CUTS) and fr(CUTS[i][1]) == fr(CUTS[j][0])


def extra_audio_tracks(total):
    """Music bed (A2) and SFX (A3) from audio/placements.json written by make_sound.py."""
    import json
    pf = OUT / "audio/placements.json"
    if not pf.exists(): return ""
    tracks = {}
    for k, pl in enumerate(json.loads(pf.read_text())):
        path = OUT / "audio" / pl["file"]
        d = int(pl["dur"] * FPS)
        st = fr(pl["start"])
        d = min(d, total - st)
        if d <= 0: continue
        tracks.setdefault(pl["track"], []).append(f"""<clipitem id="x-{k}"><name>{pl['file']}</name><enabled>TRUE</enabled><duration>{d}</duration>{RATE}
<start>{st}</start><end>{st + d}</end><in>0</in><out>{d}</out>
<file id="xf-{k}"><name>{pl['file']}</name><pathurl>{url(path)}</pathurl>{RATE}<duration>{d}</duration>
<media><audio><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics><channelcount>1</channelcount></audio></media></file>
<sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack></clipitem>""")
    return "".join(f"<track>{''.join(v)}</track>" for _, v in sorted(tracks.items()))


def build_xml():
    starts, total = timeline()
    v, a1 = [], []
    for i, (s, e, zoom, _) in enumerate(CUTS):
        cin, cout, st = fr(s), fr(e), starts[i]
        fin, fout = not contiguous(i - 1, i), not contiguous(i, i + 1)
        args = (st, st + cout - cin, cin, cout, zoom, fin, fout)
        v.append(clipitem("v", i, *args)); a1.append(clipitem("a1", i, *args))
    gtracks = "".join(
        f"<track>{still(i, png, seq_time(a, starts, total), seq_time(b, starts, total), pop)}</track>"
        for i, (png, a, b, pop) in enumerate(OVERLAYS))
    fmt = f"""<format><samplecharacteristics>{RATE}<width>{W}</width><height>{H}</height><pixelaspectratio>square</pixelaspectratio><fielddominance>none</fielddominance></samplecharacteristics></format>"""
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE xmeml>
<xmeml version="4"><sequence id="seq-1"><name>{NAME}</name><duration>{total}</duration>{RATE}
<media><video>{fmt}<track>{''.join(v)}</track>{gtracks}</video>
<audio><numOutputChannels>2</numOutputChannels><track>{''.join(a1)}</track>{extra_audio_tracks(total)}</audio></media>
</sequence></xmeml>"""
    (OUT / "Reel_Avocado_FunnyCut_v3.xml").write_text(xml)
    return starts, total


def lerp_expr(pts, dur, fn):
    """ffmpeg expression (in input time `it`) that linearly interpolates fn(zoom) through keyframes."""
    pts = pts + [(dur, pts[-1][1])]
    expr = f"{fn(pts[-1][1]):.5f}"
    for (ta, va), (tb, vb) in reversed(list(zip(pts, pts[1:]))):
        if tb <= ta: continue
        a, b = fn(va), fn(vb)
        expr = f"if(lt(it,{tb}),{a:.5f}+({b - a:.5f})*(it-{ta})/{tb - ta},{expr})"
    return expr


def build_preview(starts, total):
    parts, n = [], len(CUTS)
    for i, (s, e, zoom, _) in enumerate(CUTS):
        pts = zoom if isinstance(zoom, list) else [(0, zoom)]
        z = lerp_expr(pts, e - s, lambda v: v / 100)
        # crop window top-left y (fraction of input height) for zoom s and downward shift d
        y = lerp_expr(pts, e - s, lambda v: (0.5 - 0.5 / (v / 100)) - shift(v) / H / (v / 100))
        fi = "" if contiguous(i - 1, i) else ",afade=t=in:d=0.08"
        fo = "" if contiguous(i, i + 1) else f",afade=t=out:st={e - s - 0.08:.3f}:d=0.08"
        parts.append(
            f"[0:v]trim={s}:{e},setpts=PTS-STARTPTS,scale=1080:1920,"
            f"zoompan=z='{z}':d=1:x='iw/2-iw/zoom/2':y='ih*({y})':s=540x960:fps=25,setsar=1[v{i}];"
            f"[1:a]atrim={s}:{e},asetpts=PTS-STARTPTS{fi}{fo}[a{i}];")
    g = "".join(parts) + "".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[cv][a];"
    last = "cv"
    for k, (png, a, b, _) in enumerate(OVERLAYS):
        ta, tb = seq_time(a, starts, total) / FPS, seq_time(b, starts, total) / FPS
        g += f"[{k + 2}:v]scale=540:960[o{k}];[{last}][o{k}]overlay=enable='between(t,{ta:.2f},{tb:.2f})'[x{k}];"
        last = f"x{k}"
    inputs = ["-i", SRC, "-i", str(VOICE)] + sum((["-i", str(GFX / p)] for p, *_ in OVERLAYS), [])
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", g.rstrip(";"), "-map", f"[{last}]", "-map", "[a]",
                    "-c:v", "libx264", "-crf", "22", "-preset", "veryfast", "-r", "25", "-c:a", "aac", "-b:a", "192k",
                    str(OUT / "Reel_Avocado_FunnyCut_v3_PREVIEW.mp4")], check=True)


if __name__ == "__main__":
    starts, total = build_xml()
    print(f"XML: {len(CUTS)} cuts + {len(OVERLAYS)} overlays, {total / FPS:.1f}s")
    for i, (s, e, z, note) in enumerate(CUTS):
        print(f"  {starts[i] / FPS:5.1f}s  src {s:6.2f}-{e:6.2f}  {note}")
    if "--no-preview" not in sys.argv:
        build_preview(starts, total); print("preview done")
