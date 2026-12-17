"""Flow cuts for review: one sequence per reel, picture + production-clean voice only (no music/SFX/graphics yet).
Every cut is moved to a pause so no word is clipped; each section gets a sequence marker (INTRO / UNBOXING / ...)."""
import subprocess, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from flows import FLOWS, SRC

HERE = Path(__file__).resolve().parent
FPS, W, H, SR = 25, 2160, 3840, 48000
FF = "ffmpeg"
RATE = f"<rate><timebase>{FPS}</timebase><ntsc>FALSE</ntsc></rate>"
url = lambda p: "file://" + str(p).replace(" ", "%20")
MOTION_T = ('<filter><effect><name>Basic Motion</name><effectid>basic</effectid><effectcategory>motion</effectcategory><effecttype>motion</effecttype><mediatype>video</mediatype>'
          '<parameter authoringApp="PremierePro"><parameterid>scale</parameterid><name>Scale</name><value>100</value></parameter>'
          '<parameter authoringApp="PremierePro"><parameterid>rotation</parameterid><name>Rotation</name><value>{ROT}</value></parameter>'
          '<parameter authoringApp="PremierePro"><parameterid>center</parameterid><name>Center</name><value><horiz>0</horiz><vert>0</vert></value></parameter></effect></filter>')

_lm = {}
def voice_of(cid):
    """Prefer the isolated voice (traffic/horns removed) when it exists."""
    d = HERE / "videos" / cid
    return d / "voice_iso.wav" if (d / "voice_iso.wav").exists() else d / "voice_clean.wav"

def loud(cid, hop=0.02):
    if cid not in _lm:
        pcm = subprocess.run([FF, "-v", "error", "-i", str(voice_of(cid)), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                             capture_output=True).stdout
        x = np.frombuffer(pcm, np.float32); n = int(hop * SR); k = len(x) // n
        lm = 20 * np.log10(np.sqrt((x[: k * n].reshape(k, n) ** 2).mean(1)) + 1e-9)
        _lm[cid] = (lm, min(-34.0, float(np.percentile(lm, 12)) + 10))   # "quiet" = within 10 dB of room tone
    return _lm[cid]

def snap(cid, t, d, hop=0.02, reach=1.5, run=4):
    """Find the nearest real pause (>= 80 ms within 8 dB of room tone) walking away from the speech:
    in-points (d=-1) walk back up to 1.5 s, out-points (d=+1) walk forward up to 1.5 s, so a sentence is never cut short.
    Cut in the middle of that pause. Falls back to the quietest 60 ms nearby if she never pauses."""
    lm, q = loud(cid); thr = q + 8
    i0 = int(round(t / hop))
    for k in range(int(reach / hop)):
        i = i0 + d * k
        lo, hi = (i - run + 1, i + 1) if d < 0 else (i, i + run)
        if lo < 1 or hi >= len(lm): break
        if (lm[lo:hi] < thr).all():
            return (lo + run / 2) * hop
    sm = np.convolve(lm, np.ones(3) / 3, "same")
    idx = np.arange(max(1, i0 - 15), min(len(sm) - 1, i0 + 15))
    return (int(idx[np.argmin(sm[idx])]) + 0.5) * hop

def level_at(cid, t):
    lm, _ = loud(cid); i = int(t / 0.02); return float(lm[max(0, min(len(lm) - 1, i))])

def build(key, cfg):
    MOTION = MOTION_T.replace('{ROT}', str(cfg.get('rotation', 0)))
    files, vitems, aitems, markers, warn = {}, [], [], [], []
    pos = 0
    for n, (cid, a, b, label) in enumerate(cfg["cuts"]):
        a2, b2 = snap(cid, a, -1), snap(cid, b, +1)
        fi, fo = int(round(a2 * FPS)), int(round(b2 * FPS))
        ln = fo - fi
        for edge, t in (("in", fi / FPS), ("out", fo / FPS)):
            lv = level_at(cid, t)
            if lv > loud(cid)[1] + 12: warn.append(f"  ! cut {n+1} {edge} at {cid} {t:.2f}s is {lv:.0f} dB (speech?)")
        src, voice = Path(SRC) / f"{cid}.MP4", voice_of(cid)
        vf, af = f"v-{cid}", f"a-{cid}"
        if vf not in files:
            dur = int(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
                                           capture_output=True, text=True).stdout) * FPS)
            files[vf] = (f'<file id="{vf}"><name>{src.name}</name><pathurl>{url(src)}</pathurl>{RATE}<duration>{dur}</duration>'
                         f'<media><video><samplecharacteristics><width>{W}</width><height>{H}</height></samplecharacteristics></video>'
                         f'<audio><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics><channelcount>2</channelcount></audio></media></file>')
            files[af] = (f'<file id="{af}"><name>{voice.name}</name><pathurl>{url(voice)}</pathurl>{RATE}<duration>{dur}</duration>'
                         f'<media><audio><samplecharacteristics><depth>24</depth><samplerate>48000</samplerate></samplecharacteristics><channelcount>1</channelcount></audio></media></file>')
            fv, fa = files[vf], files[af]
        else:
            fv, fa = f'<file id="{vf}"/>', f'<file id="{af}"/>'
        common = f"<enabled>TRUE</enabled><duration>{ln}</duration>{RATE}<start>{pos}</start><end>{pos + ln}</end><in>{fi}</in><out>{fo}</out>"
        vitems.append(f'<clipitem id="vi-{n}"><name>{cid}.MP4</name>{common}{fv}{MOTION}</clipitem>')
        aitems.append(f'<clipitem id="ai-{n}"><name>{cid} clean voice</name>{common}{fa}'
                      f'<sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack></clipitem>')
        if label:
            markers.append(f'<marker><name>{label}</name><comment>{cid} {a2:.2f}-{b2:.2f}</comment><in>{pos}</in><out>-1</out></marker>')
        print(f"  {pos / FPS:5.1f}s  {cid} {a2:7.2f}-{b2:7.2f} ({ln / FPS:4.1f}s)  {label or ''}")
        pos += ln
    fmt = f"<format><samplecharacteristics>{RATE}<width>{W}</width><height>{H}</height><pixelaspectratio>square</pixelaspectratio><fielddominance>none</fielddominance></samplecharacteristics></format>"
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE xmeml>
<xmeml version="4"><sequence id="seq-{key}"><name>{cfg['name']}</name><duration>{pos}</duration>{RATE}
{''.join(markers)}
<media><video>{fmt}<track>{''.join(vitems)}</track></video><audio><numOutputChannels>2</numOutputChannels><track>{''.join(aitems)}</track></audio></media>
</sequence></xmeml>"""
    out = HERE / f"FLOW_{key}.xml"; out.write_text(xml)
    print(f"{out.name}: '{cfg['name']}'  {len(cfg['cuts'])} cuts, {pos / FPS:.1f}s"); [print(w) for w in warn]
    return out

if __name__ == "__main__":
    keys = [k for k in sys.argv[1:]] or list(FLOWS)
    for k in keys: build(k, FLOWS[k])
