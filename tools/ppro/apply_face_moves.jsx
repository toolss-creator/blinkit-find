// After apply.jsx: shift every graphic that would cover the face (finals_v4/<key>/face_moves.json from face_clearance.py).
// Only the Transform Position keys move; timing and animation stay. Set $.global.KEY = "<key>" first; sequence ACTIVE.
(function () {
  var s = app.project.activeSequence, root = (new File($.fileName)).parent.parent.parent.fsName;
  var f = new File(root + "/finals_v4/" + $.global.KEY + "/face_moves.json"); f.open("r"); var M = eval("(" + f.read() + ")"); f.close();
  var W = 2160, H = 3840, log = [];
  for (var i = 0; i < M.length; i++) {
    var m = M[i], tr = s.videoTracks[m.track - 1], ti = null;
    for (var j = 0; j < tr.clips.numItems; j++) if (Math.abs(tr.clips[j].start.seconds - m.start) < 0.03) ti = tr.clips[j];
    if (!ti) { log.push("MISSING " + m.name + "@" + m.start); continue; }
    var tf = null; for (var k = 0; k < ti.components.numItems; k++) if (ti.components[k].matchName == "AE.ADBE Geometry") tf = ti.components[k];
    var po = null; for (var p = 0; p < tf.properties.numItems; p++) if (tf.properties[p].displayName == "Position") po = tf.properties[p];
    var ox = m.dx / W, oy = m.dy / H;
    if (po.isTimeVarying()) { var ks = po.getKeys(); for (var q = 0; q < ks.length; q++) { var v = po.getValueAtKey(ks[q]); po.setValueAtKey(ks[q], [v[0] + ox, v[1] + oy], q == ks.length - 1); } }
    else { var v2 = po.getValue(); po.setValue([v2[0] + ox, v2[1] + oy], true); }
    log.push(m.name);
  }
  return "moved " + log.length + ": " + log.join(", ");
})();
