// Run in Premiere (MCP Bridge / ExtendScript) with the approved flow sequence ACTIVE.
// Set $.global.KEY = "<key>" first. Writes USER_<key>.xml next to the scripts (FCP7 XML of the editor's own cuts).
(function () {
  var seq = app.project.activeSequence; if (!seq) return "open the flow sequence first";
  var root = (new File($.fileName)).parent.parent.parent.fsName;           // repo root
  var out = root + "/USER_" + $.global.KEY + ".xml";
  var r = seq.exportAsFinalCutProXML(out, 1);
  var o = seq.name + " -> " + out + " (" + r + ")\n";
  var v = seq.videoTracks[0].clips;
  for (var i = 0; i < v.numItems; i++) o += "  " + v[i].start.seconds.toFixed(2) + "-" + v[i].end.seconds.toFixed(2) + " @" + v[i].inPoint.seconds.toFixed(2) + "\n";
  return o;
})();
