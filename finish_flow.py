"""Finish a reel ON THE EDITOR'S OWN FLOW, in their own sequence.

Usage:  1) In Premiere, export the approved flow sequence:  tools/ppro/export_flow.jsx  ->  USER_<key>.xml
        2) Add REELS[<key>] (+ FUNNY[<key>]) to reel_configs.py
        3) uv run -q --with pillow --with numpy --with numba --with scipy python finish_flow.py <key>
        4) ... python funny_audio.py <key>   (funny music bed + comic SFX + gap fillers)
        5) ... python face_clearance.py <key>   (moves any graphic that would cover the face)
        6) python apply_plan_ppro.py <key>  -> finals_v4/<key>/apply.jsx ; run it in Premiere (MCP Bridge),
           then tools/ppro/apply_face_moves.jsx

Builds the Blinkit Find pieces (graphics PNGs, music, SFX) with finish_reels.py, but instead of an XML it writes
finals_v4/<key>/plan.json: every placement plus its keyframes, so apply.jsx adds it to the OPEN sequence with all
motion on a Transform effect (never Motion, which the editor keeps for their own tweaks).
"""
import json, sys
from pathlib import Path
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import finish_reels as F  # noqa: E402

import reel_configs as C  # noqa: E402
F.REELS.update(C.REELS)
P = F.P

# --- A1 is the isolated voice
_vp = F.voice_pcm
def voice_pcm(cid):
    iso = HERE / "videos" / cid / "voice_iso.wav"
    if cid not in F._pcm and iso.exists(): F._pcm[cid] = F.pcm(iso)
    return _vp(cid)
F.voice_pcm = voice_pcm

# --- record every placement while finish() runs
PLAN = {"v1": [], "stills": {}, "wavs": {}, "tracks": []}
_still, _wav, _mf, _nt = F.still, F.wav_clip, F.motion_filter, F.new_track

def still(uid, path, a, b, keys=None, o=(0, 0)):
    s, e = F.fr(a), F.fr(b); d = e - s
    k = keys(d) if callable(keys) else keys
    PLAN["stills"][uid] = dict(path=str(path), start=s, end=e, keys=k or [], o=list(o))
    return _still(uid, path, a, b, k, o)

def wav_clip(uid, path, a, nframes, name=None):
    PLAN["wavs"][uid] = dict(path=str(path), start=F.fr(a), frames=nframes, name=name or Path(path).name)
    return _wav(uid, path, a, nframes, name)

def motion_filter(pts, base):
    PLAN["v1"].append(dict(base=base, pts=[list(p) for p in pts]))
    return _mf(pts, base)

def new_track(items):
    PLAN["tracks"].append([it.get("id") for it in items])
    return _nt(items)

F.still, F.wav_clip, F.motion_filter, F.new_track = still, wav_clip, motion_filter, new_track

if __name__ == "__main__":
    key = sys.argv[1]
    F.finish(key)
    out = HERE / "finals_v4" / key
    vt, at = [], []
    for ids in PLAN["tracks"]:
        if not ids: continue
        if ids[0] in PLAN["wavs"]: at.append([dict(PLAN["wavs"][i], uid=i) for i in ids])
        else: vt.append([dict(PLAN["stills"][i], uid=i) for i in ids])
    plan = dict(fps=F.FPS, W=F.W, H=F.H, v1=PLAN["v1"], video_tracks=vt, audio_tracks=at)
    (out / "plan.json").write_text(json.dumps(plan, ensure_ascii=False))
    print(f"plan: {len(plan['v1'])} V1 clips, {len(vt)} video tracks ({sum(map(len, vt))} items), "
          f"{len(at)} audio tracks ({sum(map(len, at))} items)")
