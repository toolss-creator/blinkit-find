// Sort the active project's Project panel into folders:
//   01 Sequences, 02 Footage, 03 Clean Voice, Reel - <key>/{Graphics,Music,SFX}, 99 Unused - old versions. Only moves items; deletes nothing but bins left empty.
// Set DRY = true to just report the plan.
(function () {
var DRY = $.global.ORG_DRY === true;
var pj = app.project;   // the ACTIVE project
if (!pj) return "project not open";
var root = pj.rootItem;
// 1. which items does any sequence use?
var used = {};
for (var s = 0; s < pj.sequences.numSequences; s++) {
  var sq = pj.sequences[s], groups = [sq.videoTracks, sq.audioTracks];
  for (var g = 0; g < 2; g++) for (var t = 0; t < groups[g].numTracks; t++) {
    var cl = groups[g][t].clips; for (var c = 0; c < cl.numItems; c++) { var pi = cl[c].projectItem; if (pi) used[pi.nodeId] = 1; }
  }
}
// 2. collect every non-bin item
var items = [], oldBins = [];
function walk(b) { for (var i = 0; i < b.children.numItems; i++) { var it = b.children[i]; if (it.type == 2) { oldBins.push(it); walk(it); } else items.push(it); } }
walk(root);
// per-reel folder = the finals_v4/<key>/ folder the file came from ("Reel - <key>")
function reelOf(p) { var m = /finals_v4\/([^\/]+)\//.exec(p); return m ? m[1] : "Other"; }
function place(it) {
  if (it.isSequence()) return ["01 Sequences"];
  var p = ""; try { p = it.getMediaPath(); } catch (e) {}
  if (/\.(MP4|mp4|MOV|mov)$/.test(p)) return ["02 Footage"];
  if (p.indexOf("/videos/") >= 0 || p.indexOf("voice") >= 0) return ["03 Clean Voice"];
  var off = false; try { off = it.isOffline(); } catch (e) {}
  if (!used[it.nodeId] || off) return ["99 Unused - old versions"];
  var reel = reelOf(p);
  var n = (it.name + " " + p).toLowerCase(), kind = "Graphics";
  if (/\.(wav|mp3|aif|m4a)$/.test(p.toLowerCase())) kind = (n.indexOf("music") >= 0) ? "Music" : "SFX";
  return ["Reel - " + reel, kind];
}
// 3. bins (created on demand)
var cache = {};
function bin(path) {
  var key = path.join("/"); if (cache[key]) return cache[key];
  var parent = path.length > 1 ? bin(path.slice(0, -1)) : root, name = path[path.length - 1], b = null;
  for (var i = 0; i < parent.children.numItems; i++) if (parent.children[i].type == 2 && parent.children[i].name == name) b = parent.children[i];
  if (!b) b = parent.createBin(name);
  return (cache[key] = b);
}
var count = {};
for (var k = 0; k < items.length; k++) {
  var dest = place(items[k]); var key = dest.join(" / "); count[key] = (count[key] || 0) + 1;
  if (!DRY) items[k].moveBin(bin(dest));
}
// 4. remove the old bins that are now empty (deepest first)
var removed = [];
if (!DRY) for (var b2 = oldBins.length - 1; b2 >= 0; b2--) {
  var ob = oldBins[b2], keep = false; for (var kk in cache) if (cache[kk].nodeId == ob.nodeId) keep = true;
  if (!keep && ob.children.numItems == 0) { removed.push(ob.name); ob.deleteBin(); }
}
var out = []; for (var x in count) out.push(x + ": " + count[x]);
out.sort();
return (DRY ? "PLAN (" : "DONE (") + items.length + " items)\n" + out.join("\n") + (removed.length ? "\nremoved empty bins: " + removed.join(", ") : "");
})();
