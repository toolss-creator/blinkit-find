"""Write a Premiere ExtendScript (ES3) that applies finals_v4/<key>/plan.json to the ACTIVE sequence through the MCP Bridge.

Every movement goes on a Transform effect; the Motion effect is never touched (the user keeps it for their own tweaks).
  V1 (the user's clips, rotated 90 in Motion): Transform scale + position keys at SOURCE time, face kept centred.
  Graphics: each plan track goes on a new video track above V1, every PNG animated with Transform (anchor = its centre).
  Audio: music + SFX on new audio tracks under the voice.
Run inside Premiere with:  $.evalFile("<this folder>/finals_v4/<key>/apply.jsx")
"""
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
key = sys.argv[1]
plan = json.loads((HERE / "finals_v4" / key / "plan.json").read_text())
FPS, W, H = plan["fps"], plan["W"], plan["H"]
SW, SH = 3840.0, 2160.0          # V1 source pixels (landscape; Motion rotates it 90 clockwise)

v1 = []
for c in plan["v1"]:
    # frame offset (dx, dy) in px -> Transform position on the un-rotated source: frame +x = source -y, frame +y = source +x
    v1.append([[(c["base"] + round(p[0] * FPS)) / FPS, p[1], 0.5 + p[3] / SW, 0.5 - p[2] / SH] for p in c["pts"]])

vt = []
for track in plan["video_tracks"]:
    items = []
    for it in track:
        cx, cy = 0.5 + it["o"][0] / W, 0.5 + it["o"][1] / H
        keys = [[k[0] / FPS, k[1], cx + k[2] / W, cy + k[3] / H, k[4]] for k in it["keys"]]
        items.append(dict(path=it["path"], s=it["start"] / FPS, e=it["end"] / FPS, ax=cx, ay=cy, keys=keys))
    vt.append(items)
at = [[dict(path=it["path"], s=it["start"] / FPS) for it in track] for track in plan["audio_tracks"]]
BIN = key + " - finish"

js = r"""
var PLAN_V1 = %s;
var PLAN_VT = %s;
var PLAN_AT = %s;
var BIN_NAME = %s;
var log = [];
function T(s){ var t = new Time(); t.seconds = s; return t; }
function propsOf(comp){ var o = {}; for (var i = 0; i < comp.properties.numItems; i++) o[comp.properties[i].displayName] = comp.properties[i]; return o; }
function transformOf(trackItem, qeItem){
  for (var k = 0; k < trackItem.components.numItems; k++) if (trackItem.components[k].matchName == "AE.ADBE Geometry") return trackItem.components[k];
  if (!qeItem) throw new Error("QE item not found at " + trackItem.start.seconds + " " + trackItem.name);
  qeItem.addVideoEffect(qe.project.getVideoEffectByName("Transform"));
  for (var k2 = 0; k2 < trackItem.components.numItems; k2++) if (trackItem.components[k2].matchName == "AE.ADBE Geometry") return trackItem.components[k2];
  return null;
}
function qeItemAt(qeTrack, startSec){
  for (var i = 0; i < qeTrack.numItems; i++){ var it = qeTrack.getItemAt(i);
    if (it.name && it.name != "" && Math.abs(it.start.secs - startSec) < 0.021) return it; }
  return null;
}
function keyed(prop, list, base){            // list: [[t, value], ...]; base added to t
  prop.setTimeVarying(true);
  for (var i = 0; i < list.length; i++){ prop.addKey(base + list[i][0]); prop.setValueAtKey(base + list[i][0], list[i][1], i == list.length - 1); }
}
function trackItemAt(track, startSec){
  for (var i = 0; i < track.clips.numItems; i++) if (Math.abs(track.clips[i].start.seconds - startSec) < 0.021) return track.clips[i];
  return null;
}

app.enableQE();
var seq = app.project.activeSequence, qs = qe.project.getActiveSequence();
var V0 = seq.videoTracks.numTracks, A0 = seq.audioTracks.numTracks;
var FRESH = (V0 == 1 && A0 == 1), RESUME = (V0 == 1 + PLAN_VT.length && A0 == 1 + PLAN_AT.length);
if (!FRESH && !RESUME) throw new Error("unexpected tracks V" + V0 + " A" + A0);

// ---- 1. import every file into its own bin
var bin = null;
for (var b = 0; b < app.project.rootItem.children.numItems; b++) if (app.project.rootItem.children[b].name == BIN_NAME) bin = app.project.rootItem.children[b];
if (!bin) bin = app.project.rootItem.createBin(BIN_NAME);
var paths = [], seen = {};
for (var t = 0; t < PLAN_VT.length; t++) for (var i = 0; i < PLAN_VT[t].length; i++) if (!seen[PLAN_VT[t][i].path]){ seen[PLAN_VT[t][i].path] = 1; paths.push(PLAN_VT[t][i].path); }
for (var t2 = 0; t2 < PLAN_AT.length; t2++) for (var j = 0; j < PLAN_AT[t2].length; j++) if (!seen[PLAN_AT[t2][j].path]){ seen[PLAN_AT[t2][j].path] = 1; paths.push(PLAN_AT[t2][j].path); }
var byPath = {}, need = [];
for (var c0 = 0; c0 < bin.children.numItems; c0++) byPath[bin.children[c0].getMediaPath()] = bin.children[c0];
for (var p0 = 0; p0 < paths.length; p0++) if (!byPath[paths[p0]]) need.push(paths[p0]);
if (need.length) app.project.importFiles(need, true, bin, false);
for (var c = 0; c < bin.children.numItems; c++) byPath[bin.children[c].getMediaPath()] = bin.children[c];
for (var p = 0; p < paths.length; p++) if (!byPath[paths[p]]) throw new Error("not imported: " + paths[p]);
log.push("imported " + paths.length);

// ---- 2. new tracks above V1 / below A1
if (FRESH) qs.addTracks(PLAN_VT.length, 1, PLAN_AT.length, 1, 1, 0, 0);
log.push("tracks V" + seq.videoTracks.numTracks + " A" + seq.audioTracks.numTracks);

// ---- 3. graphics, one plan track per video track, animated on Transform
for (var vt = 0; vt < PLAN_VT.length; vt++){
  var track = seq.videoTracks[1 + vt];
  for (var n = 0; n < PLAN_VT[vt].length; n++){
    var it = PLAN_VT[vt][n];
    var ti = trackItemAt(track, it.s);
    if (!ti){ track.overwriteClip(byPath[it.path], it.s); ti = trackItemAt(track, it.s); }
    if (!ti) throw new Error("placed clip not found " + it.path);
    ti.end = T(it.e);
    var qi = qeItemAt(qe.project.getActiveSequence().getVideoTrackAt(1 + vt), it.s);
    var tf = transformOf(ti, qi); if (!tf) throw new Error("no Transform on " + it.path);
    var pr = propsOf(tf), base = ti.inPoint.seconds;
    pr["Uniform Scale"].setValue(true, true);
    pr["Anchor Point"].setValue([it.ax, it.ay], true);
    var sc = [], po = [], op = [];
    for (var k = 0; k < it.keys.length; k++){ var kk = it.keys[k]; sc.push([kk[0], kk[1]]); po.push([kk[0], [kk[2], kk[3]]]); op.push([kk[0], kk[4]]); }
    keyed(pr["Scale Height"] || pr["Scale"], sc, base); keyed(pr["Position"], po, base); keyed(pr["Opacity"], op, base);
  }
}
log.push("graphics placed");

// ---- 4. V1: zoom drift + punch-ins + face centring on Transform, at source time
var v1 = seq.videoTracks[0], qv1 = qs.getVideoTrackAt(0);
if (v1.clips.numItems != PLAN_V1.length) throw new Error("V1 has " + v1.clips.numItems + " clips, plan has " + PLAN_V1.length);
for (var ci = 0; ci < PLAN_V1.length; ci++){
  var clip = v1.clips[ci], tf1 = transformOf(clip, qeItemAt(qe.project.getActiveSequence().getVideoTrackAt(0), clip.start.seconds)), p1 = propsOf(tf1);
  p1["Uniform Scale"].setValue(true, true);
  p1["Anchor Point"].setValue([0.5, 0.5], true);
  var s1 = p1["Scale Height"] || p1["Scale"], q1 = p1["Position"];
  if (s1.isTimeVarying()) s1.setTimeVarying(false);
  if (q1.isTimeVarying()) q1.setTimeVarying(false);
  var ks = [], kp = [];
  for (var m = 0; m < PLAN_V1[ci].length; m++){ var pv = PLAN_V1[ci][m]; ks.push([pv[0], pv[1]]); kp.push([pv[0], [pv[2], pv[3]]]); }
  keyed(s1, ks, 0); keyed(q1, kp, 0);
}
log.push("V1 transforms " + PLAN_V1.length);

// ---- 5. music + SFX
for (var a = 0; a < PLAN_AT.length; a++){
  var atr = seq.audioTracks[1 + a];
  for (var z = 0; z < PLAN_AT[a].length; z++) if (!trackItemAt(atr, PLAN_AT[a][z].s)) atr.overwriteClip(byPath[PLAN_AT[a][z].path], PLAN_AT[a][z].s);
}
log.push("audio placed");
log.join(" | ");
""" % (json.dumps(v1), json.dumps(vt, ensure_ascii=False), json.dumps(at, ensure_ascii=False), json.dumps(BIN))

out = HERE / "finals_v4" / key / "apply.jsx"
out.write_text(js, encoding="utf-8")
print(out, len(js), "bytes;", sum(map(len, vt)), "graphics on", len(vt), "tracks;", sum(map(len, at)), "audio on", len(at), "tracks")
