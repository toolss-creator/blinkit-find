"""Usage: python face_clearance.py <key>   (after finish_flow.py <key>)

Find every graphic in a finished reel that overlaps the subject's face, and where to move it.

Face box per 0.25 s of reel time: Apple Vision on the source frame, mapped through the V1 framing (scale + offset in
finals_v4/<key>/plan.json), padded for hair (top) and beard (bottom). Graphic box: the PNG's opaque area at rest.
Writes finals_v4/<key>/face_moves.json: [{track, start, dx, dy}] -> shift for every Position key of that clip.
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import finish_reels as F  # noqa: E402  (footage folder: REEL_SRC)
key = sys.argv[1]
OUT = HERE / "finals_v4" / key; plan = json.loads((OUT / "plan.json").read_text())
W, H, FPS = plan["W"], plan["H"], plan["fps"]
# the user's V1 cuts from their exported flow: (reel start, reel end, source in)
import xml.etree.ElementTree as ET
_seq = ET.parse(HERE / f"USER_{key}.xml").getroot().find(".//sequence")
_v1 = _seq.find("media/video").findall("track")[0].findall("clipitem")
CID = _v1[0].findtext("name").split(".")[0]
SRC = f"{F.SRC}/{CID}.MP4"
V1 = [(int(c.findtext("start")) / FPS, int(c.findtext("end")) / FPS, int(c.findtext("in")) / FPS) for c in _v1]
PAD_TOP, PAD_BOT, PAD_SIDE, GAP = 0.45, 0.20, 0.12, 50     # x face height / width, px gap kept around the face

work = HERE / "videos" / CID / "facebox"; work.mkdir(exist_ok=True)
times = np.round(np.arange(0, V1[-1][1], 0.25), 2)
frames = []
for t in times:
    ci = next(i for i, c in enumerate(V1) if c[0] <= t < c[1]); src_t = V1[ci][2] + t - V1[ci][0]
    p = work / f"t_{src_t:08.2f}.png"
    if not p.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{src_t:.2f}", "-i", SRC, "-frames:v", "1", "-vf", "scale=540:960", str(p)], check=True)
    frames.append((t, ci, p))
res = {}
for line in subprocess.run(["swift", str(HERE / "tools/facebox.swift"), *[str(p) for _, _, p in frames]], capture_output=True, text=True).stdout.splitlines():
    parts = line.rsplit(" ", 4)
    if len(parts) == 5:
        try: res[parts[0]] = tuple(map(float, parts[1:]))
        except ValueError: pass

def framing_at(ci, t):
    pts = plan["v1"][ci]["pts"]; u = t - V1[ci][0]
    ks = [p[0] for p in pts]
    return [float(np.interp(u, ks, [p[j] for p in pts])) for j in (1, 2, 3)]   # scale %, dx, dy

faces = []
for t, ci, p in frames:
    f = res.get(str(p))
    if not f: continue
    x, y, w, h = f; s, dx, dy = framing_at(ci, t); s /= 100
    X0 = W / 2 + ((x - w * PAD_SIDE) * W - W / 2) * s + dx; X1 = W / 2 + ((x + w * (1 + PAD_SIDE)) * W - W / 2) * s + dx
    Y0 = H / 2 + ((y - h * PAD_TOP) * H - H / 2) * s + dy;   Y1 = H / 2 + ((y + h * (1 + PAD_BOT)) * H - H / 2) * s + dy
    faces.append((t, X0, Y0, X1, Y1))
faces = np.array(faces)
print(f"face boxes: {len(faces)} of {len(frames)} frames; typical x {np.median(faces[:,1]):.0f}-{np.median(faces[:,3]):.0f}, "
      f"y {np.median(faces[:,2]):.0f}-{np.median(faces[:,4]):.0f}")

SKIP = ("header_logo", "header_title", "particles", "snow")             # header sits above the head; confetti/hearts are a full-frame sprinkle
moves = []
for ti, track in enumerate(plan["video_tracks"]):
    for it in track:
        name = Path(it["path"]).stem
        if name.startswith(SKIP): continue
        a = np.array(Image.open(it["path"]))[:, :, 3]; ys, xs = np.nonzero(a > 40)
        bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max(), ys.max()
        s, e = it["start"] / FPS, it["end"] / FPS
        fb = faces[(faces[:, 0] >= s - 0.25) & (faces[:, 0] <= e + 0.25)]
        if not len(fb): continue
        F0, G0, F1, G1 = fb[:, 1].min() - GAP, fb[:, 2].min() - GAP, fb[:, 3].max() + GAP, fb[:, 4].max() + GAP
        if bx1 < F0 or bx0 > F1 or by1 < G0 or by0 > G1:
            continue
        w, h = bx1 - bx0, by1 - by0
        # options: slide fully left / right of the face (if it fits on screen), or drop below the chin
        opts = []
        if F0 - w >= 30: opts.append((abs((F0 - w) - bx0) + 0, F0 - w - bx0, 0, "left of face"))
        if W - 30 - F1 >= w: opts.append((abs(F1 - bx0), F1 - bx0, 0, "right of face"))
        if G1 + h <= 3350: opts.append((abs(G1 - by0) * 1.2, 0, G1 - by0, "below chin"))
        if not opts: opts.append((0, 0, 3350 - h - by0, "bottom (tight)"))
        _, mx, my, where = min(opts)
        moves.append(dict(track=ti + 2, start=s, name=name, dx=float(mx), dy=float(my), where=where,
                          box=[int(bx0), int(by0), int(bx1), int(by1)], face=[int(F0), int(G0), int(F1), int(G1)]))
        print(f"V{ti + 2:<2} {name:24s} {s:5.2f}-{e:5.2f}s box {bx0}-{bx1} x {by0}-{by1}  face {F0:.0f}-{F1:.0f} x {G0:.0f}-{G1:.0f}"
              f"  -> {where} (dx {mx:+.0f}, dy {my:+.0f})")

# second pass: a moved graphic must not land on another graphic that is on screen at the same time
allg = []
for ti, track in enumerate(plan["video_tracks"]):
    for it in track:
        name = Path(it["path"]).stem
        if name.startswith(SKIP): continue
        a = np.array(Image.open(it["path"]))[:, :, 3]; ys, xs = np.nonzero(a > 40)
        mv = next((m for m in moves if m["name"] == name and abs(m["start"] - it["start"] / FPS) < 0.01), None)
        dx, dy = (mv["dx"], mv["dy"]) if mv else (0, 0)
        allg.append(dict(name=name, s=it["start"] / FPS, e=it["end"] / FPS, mv=mv,
                         b=[xs.min() + dx, ys.min() + dy, xs.max() + dx, ys.max() + dy]))
for g in allg:
    if not g["mv"]: continue
    for _ in range(4):
        hit = [o for o in allg if o is not g and o["s"] < g["e"] and g["s"] < o["e"] and not (o["b"][2] < g["b"][0] or o["b"][0] > g["b"][2]
               or o["b"][3] + 20 < g["b"][1] or o["b"][1] > g["b"][3] + 20)]
        if not hit: break
        o = hit[0]; h = g["b"][3] - g["b"][1]; push = o["b"][3] + 30 - g["b"][1]
        if g["b"][3] + push > 3420: push = o["b"][1] - 30 - g["b"][3]          # no room below: sit just above it
        g["b"][1] += push; g["b"][3] += push; g["mv"]["dy"] += push
        print(f"   {g['name']} clashes with {o['name']} -> extra dy {push:+.0f} (now y {g['b'][1]:.0f}-{g['b'][3]:.0f})")
(OUT / "face_moves.json").write_text(json.dumps(moves))
print(len(moves), "graphics overlap the face")
