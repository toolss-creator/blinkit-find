"""One sequence per clip: the full raw clip on V1 (no effects) + its cleaned mono voice on A1, frame-aligned.
No cuts, music, SFX or text, so the edit can be built by hand."""
import subprocess
from pathlib import Path
import sys; sys.path.insert(0, str(Path(__file__).resolve().parent))
from reels import REELS, CARD

HERE = Path(__file__).resolve().parent
FPS, W, H = 25, 2160, 3840
RATE = f"<rate><timebase>{FPS}</timebase><ntsc>FALSE</ntsc></rate>"
# neutral Basic Motion (100%, centred): with it Premiere shows the rotated-portrait camera files upright, as in the edited sequences
ROT = float(sys.argv[2]) if len(sys.argv) > 2 else 90
SCALE = float(sys.argv[3]) if len(sys.argv) > 3 else 100   # camera files load as landscape: rotate 90 CW at 100% = upright full frame
MOTION = (f'<filter><effect><name>Basic Motion</name><effectid>basic</effectid><effectcategory>motion</effectcategory><effecttype>motion</effecttype><mediatype>video</mediatype>'
          f'<parameter authoringApp="PremierePro"><parameterid>scale</parameterid><name>Scale</name><value>{SCALE}</value></parameter>'
          f'<parameter authoringApp="PremierePro"><parameterid>rotation</parameterid><name>Rotation</name><value>{ROT}</value></parameter>'
          '<parameter authoringApp="PremierePro"><parameterid>center</parameterid><name>Center</name><value><horiz>0</horiz><vert>0</vert></value></parameter></effect></filter>')
url = lambda p: "file://" + str(p).replace(" ", "%20")

SUFFIX = sys.argv[1] if len(sys.argv) > 1 else ''
for rid, cfg in REELS.items():
    src, voice = Path(cfg["src"]), HERE / "videos" / rid / "voice_fixed.wav"
    vdur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(voice)],
                                capture_output=True, text=True).stdout)
    n = int(min(cfg["src_dur"], vdur) * FPS)
    common = f"<enabled>TRUE</enabled><duration>{n}</duration>{RATE}<start>0</start><end>{n}</end><in>0</in><out>{n}</out>"
    v = (f'<clipitem id="v-0"><name>{src.name}</name>{common}<file id="file-1"><name>{src.name}</name><pathurl>{url(src)}</pathurl>{RATE}<duration>{n}</duration>'
         f'<media><video><samplecharacteristics><width>{W}</width><height>{H}</height></samplecharacteristics></video>'
         f'<audio><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics><channelcount>2</channelcount></audio></media></file>{MOTION}</clipitem>')
    a = (f'<clipitem id="a-0"><name>{voice.name}</name>{common}<file id="file-2"><name>{voice.name}</name><pathurl>{url(voice)}</pathurl>{RATE}<duration>{n}</duration>'
         f'<media><audio><samplecharacteristics><depth>24</depth><samplerate>48000</samplerate></samplecharacteristics><channelcount>1</channelcount></audio></media></file>'
         f'<sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack></clipitem>')
    fmt = f"<format><samplecharacteristics>{RATE}<width>{W}</width><height>{H}</height><pixelaspectratio>square</pixelaspectratio><fielddominance>none</fielddominance></samplecharacteristics></format>"
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE xmeml>
<xmeml version="4"><sequence id="seq-{rid}"><name>{cfg['name']} - RAW{SUFFIX}</name><duration>{n}</duration>{RATE}
<media><video>{fmt}<track>{v}</track></video><audio><numOutputChannels>2</numOutputChannels><track>{a}</track></audio></media>
</sequence></xmeml>"""
    out = HERE / f"{rid}_RAW_clean.xml"; out.write_text(xml)
    print(f"{out.name}: {cfg['name']}  {n / FPS:.2f}s  (clip {cfg['src_dur']}s, voice {vdur:.2f}s)")
