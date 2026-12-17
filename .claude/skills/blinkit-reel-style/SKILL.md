---
name: blinkit-reel-style
description: House style and workflow for editing "Blinkit Find" product Reels in Premiere Pro (flow first, finish on the editor's own flow in the same sequence, Transform not Motion, never cover the face, funny music + comic SFX, Blinkit motion graphics and product cards, every element on its own track). Use for any reel edit, flow, music, SFX, graphics, voice clean-up or project tidy-up in this repo.
---

# Blinkit Find reel editing

`PROMPT.md` is the brief and `STYLE.md` the full rules — read both before editing. The rules people most often break:

1. **Flow first**, as one new sequence `REEL - <Product> (<clip>)`; wait for approval. Edit only the clips named.
2. **The editor's flow is sacred.** When they say the flow is done, export it (`tools/ppro/export_flow.jsx`) and
   finish on *their* cuts, in *that* sequence. Never new sequences, never re-cut, never touch their voice track.
3. **Never clip a word** — cut in real pauses (`build_flow.py`).
4. **Transform, not Motion**, for every zoom and animation (Motion only for the rotation fix). Applied via the MCP
   Bridge (`apply.jsx`), because XML import drops Transform.
5. **Never cover the face** — run `face_clearance.py` + `tools/ppro/apply_face_moves.jsx`, then check frames by eye.
6. **No emoji inside red-box text** (empty square in Premiere).
7. **Funny, energetic music, different per reel**, ~13 dB under the voice; **comic SFX on every joke** and no 2 s
   silence (`funny_audio.py`).
8. **First 20 s = motion emoji on the words**, plus hook line and badge.
9. **Cards show the product name** (never "10 MINS"); two options named → both cards.
10. **Every element on its own track; project in folders** (`tools/ppro/organize_bins.jsx`).
11. Verify frames in the Program monitor, report what you couldn't check, and remind the editor to press Cmd+S.

Pipeline: `README.md`. New computer: `SETUP.md`.
