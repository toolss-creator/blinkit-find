"""Re-center the subject horizontally on every V1 clip of the user's exported v2 edit.
Reads v2_current_edit.xml + face positions (Apple Vision) and writes Reel_Center_V1.xml: a TEMP sequence
holding only the V1 clips with corrected Basic Motion, to paste over v2's V1."""
import xml.etree.ElementTree as ET, statistics as st, copy, sys
D = "faces"   # face positions from: swift tools/face.swift <frames>  > faces/faces.txt
W, H, MAXS = 2160, 3840, 1.30
F = {}
for l in open(f"{D}/faces.txt"):
    n, *v = l.split()
    if len(v) == 3:
        F.setdefault(int(n[1:].split("_")[0]), []).append(tuple(map(float, v)))

tree = ET.parse("v2_current_edit.xml"); root = tree.getroot()
seq = root.find(".//sequence")
vtracks = seq.findall("media/video/track")
fulfile = next(f for f in seq.iter("file") if f.find("pathurl") is not None and "C1442.MP4" in f.findtext("pathurl"))


def param(eff, pid):
    return next(p for p in eff.findall("parameter") if p.findtext("parameterid") == pid)


for i, c in enumerate(vtracks[0].findall("clipitem")):
    eff = c.find("filter/effect")
    sp, cp = param(eff, "scale"), param(eff, "center")
    fx = st.median(f[0] for f in F[i]); fy = st.median(f[1] for f in F[i]); fw = st.median(f[2] for f in F[i])
    head = fy * H - 0.95 * fw * W          # approx top of head, source px
    skf = sp.findall("keyframe")
    smin = min([float(k.findtext("value")) for k in skf] or [float(sp.findtext("value"))]) / 100
    # scale needed so the centering shift doesn't reveal the frame edge
    s_need = 1 / (1 - 2 * abs(fx - 0.5))
    ratio = 1.0
    if s_need > smin:
        ratio = min(MAXS, s_need) / smin
        for v in [sp.find("value")] + [k.find("value") for k in skf]:
            if v is not None: v.text = f"{float(v.text) * ratio:.2f}"
    def fix(val, s):
        """val: <value> with horiz/vert at scale s (already updated)."""
        hz, vt = val.find("horiz"), val.find("vert")
        s_old = s / ratio
        room_x = W / 2 * (s - 1); room_y = H / 2 * (s - 1) - 8
        dx = max(-room_x, min(room_x, -(fx - 0.5) * W * s))
        old_head = H / 2 + (head - H / 2) * s_old + float(vt.text) * W   # export stores vert as a fraction of 2160; import reads it as a fraction of 3840
        dy = old_head - (H / 2 + (head - H / 2) * s)
        dy = max(-room_y, min(room_y, dy))
        hz.text = f"{dx / H:.6f}"; vt.text = f"{dy / H:.6f}"  # importer: both axes as fractions of 3840
        return dx, dy
    sv = lambda when: (float(next(k for k in skf if k.findtext("when") == when).findtext("value")) / 100
                       if skf else float(sp.findtext("value")) / 100)
    out = [fix(cp.find("value"), sv(None) if not skf else min(float(k.findtext("value")) for k in skf) / 100)]
    for k in cp.findall("keyframe"):
        out.append(fix(k.find("value"), sv(k.findtext("when"))))
    for l in c.findall("link"): c.remove(l)
    fe = c.find("file")
    if fe is not None and fe.find("pathurl") is None:
        c.remove(fe); c.insert(list(c).index(c.find("out")) + 1 if c.find("out") is not None else 0, copy.deepcopy(fulfile))
        break_ = None
    print(f"clip {i}: face x {fx:.3f} -> scale x{ratio:.2f}, shift " + ", ".join(f"({dx:+.0f},{dy:+.0f})" for dx, dy in out))

# keep only V1 clips: empty other video tracks and all audio tracks
for t in vtracks[1:]:
    for c in t.findall("clipitem"): t.remove(c)
for t in seq.findall("media/audio/track"):
    for c in t.findall("clipitem") + t.findall("transitionitem"): t.remove(c)
# only one full file definition allowed: keep it on the first V1 clip
seen = False
for c in vtracks[0].findall("clipitem"):
    fe = c.find("file")
    if fe is None: continue
    if fe.find("pathurl") is not None:
        if seen: c.remove(fe); ET.SubElement(c, "file", id=fe.get("id"))
        seen = True
seq.find("name").text = "TEMP center2 - delete me"
tree.write("Reel_Center_V1.xml", encoding="UTF-8", xml_declaration=True)
