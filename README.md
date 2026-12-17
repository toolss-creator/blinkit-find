# blinkit-find

Scripts, style guide and a ready-made Claude brief for editing **"I found this on Blinkit"** product Reels (9:16,
~40 s) in Adobe Premiere Pro: clean voice, funny energetic music, comic sound effects, Blinkit-themed motion
graphics and product cards — every element on its own track, all motion on a Transform effect, nothing ever covering
the face.

| Start here | |
|---|---|
| **[PROMPT.md](PROMPT.md)** / `Blinkit-Find-Editing-Brief.pdf` | give this to Claude on any computer: how we work + the style |
| **[STYLE.md](STYLE.md)** | every rule in detail |
| **[SETUP.md](SETUP.md)** | set up a new Mac (Premiere, Claude, MCP Bridge, tools) |

## Pipeline

| Step | What | How |
|---|---|---|
| 1 | Clean voice (mono, noise removed, −14 LUFS) + transcript with word timings | `tools/voice.sh <clip>` |
| 2 | **Flow** for approval: picture + voice, cuts snapped to pauses, section markers | entry in `flows.py` → `build_flow.py <key>` → import `FLOW_<key>.xml` |
| 3 | Editor approves or re-cuts the flow in Premiere | — |
| 4 | Export the editor's flow | `tools/ppro/export_flow.jsx` (`$.global.KEY="<key>"`) → `USER_<key>.xml` |
| 5 | Describe the finish: graphics, cards, jokes, SFX, music | entry in `reel_configs.py` (`REELS[key]`, `FUNNY[key]`) |
| 6 | Build graphics, zoom/centre keys, music bed, SFX | `finish_flow.py <key>` |
| 7 | Funny music level, comic SFX, fill every gap > 2 s | `funny_audio.py <key>` |
| 8 | Find graphics that would cover the face | `face_clearance.py <key>` |
| 9 | Put it all into the open sequence (Transform effects) | `apply_plan_ppro.py <key>` → run `finals_v4/<key>/apply.jsx` |
| 10 | Move graphics off the face, tidy the Project panel | `tools/ppro/apply_face_moves.jsx`, `tools/ppro/organize_bins.jsx` |

Python steps run with:

```bash
uv run -q --with pillow --with numpy --with numba --with scipy python finish_flow.py <key>
```

`.jsx` files run inside Premiere through the MCP Bridge (`ppro_run_extendscript` → `$.evalFile(...)`), with the
reel's sequence active.

### Other scripts
- `finish_reels.py`: the graphics / music / SFX engine the finish step uses (and the older XML-based finisher).
- `make_sound.py`, `make_cute_sfx.py`: the synthesized SFX library (pop, whoosh, ding, boing, sparkle, scratch,
  wow, aww, angel, mwah, cash, squeak, nom, jingle, slide whistle, drumroll…).
- `tools/face.swift`, `tools/facebox.swift`, `center_subject.py`: Apple Vision face detection and centring.
- `build_raw.py`: full raw clip + clean voice sequences, if the editor wants to build the flow alone.
- `build_reel.py`, `reels.py`, `make_cut.py`, `make_graphics.py`: the earlier all-in-one builders.
- `docs/reference-breakdown.md`: the reference reels this style is based on.

## Licence

MIT for the code. Media is not included: use only music and photos you have the rights to use.
