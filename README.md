# blinkit-find

Scripts and a style guide for editing **"I found this on Blinkit"** product Reels (9:16, 30–40 s) in
Adobe Premiere Pro. They take raw camera clips to a finished, engaging reel: a clean voice, funny
upbeat music, Blinkit-themed motion graphics, product cards and sound effects. Every element sits on
its own track so you can still adjust it by hand.

**The house style is in [STYLE.md](STYLE.md). Read it first.** If you use Claude Code in this folder, it
follows the style automatically (see `CLAUDE.md` and `.claude/skills/blinkit-reel-style`).

## What you need

- macOS, Adobe Premiere Pro, `ffmpeg`, [`uv`](https://github.com/astral-sh/uv)
- Python packages: `numpy`, `pillow`, `numba`, `openai-whisper`. DeepFilterNet is loaded on demand by `uv`.
- Poppins ExtraBold and ExtraBold Italic fonts
- Your own music and photos (free for commercial use). The list is in [assets/SOURCES.md](assets/SOURCES.md).

Put your camera clips in `footage/`, or set `REEL_SRC=/path/to/clips`.

## Pipeline

Premiere is driven through **FCP7 XML**: each script writes an `.xml` file, and you bring it in with
*File → Import*.

| Step | What | Script |
|---|---|---|
| 1 | Extract audio, then a production voice clean (mono, both ears, −14 LUFS) | `tools/clean_voice.py <clip>` |
| 2 | Remove traffic, horns and background noise so only the voice is left | `tools/isolate_voice.sh videos/<clip>/voice_clean.wav` |
| 3 | Transcribe with word timings | `whisper videos/<clip>/voice16k.wav --word_timestamps True` |
| 4 | **Flow cut** for approval: picture plus voice, section markers, cuts snapped to pauses | `flows.py` (story) → `build_flow.py` |
| 5 | Raw-clip sequences, if you'd rather build the flow yourself | `build_raw.py` |
| 6 | Export your approved flow sequence from Premiere as `USER_<key>.xml` | in Premiere |
| 7 | **Finish:** zoom drift, centring, header, hook, motion emoji, product cards, bursts, notification, particles, music, SFX | `finish_reels.py <key> …` → `FINAL_<key>.xml` |
| 8 | Import `FINAL_<key>.xml`, then copy everything into your sequence | in Premiere |

To run the finishing step:

```bash
uv run -q --with pillow --with numpy --with numba python -I finish_reels.py pen santa hat tree
```

Each reel is one config entry in the `REELS` / `EXTRA` dicts in `finish_reels.py`:
- `music`, `title`, `emoji`, `zoom`
- `boxes`, `cards`, `badge`, `hook`, `elems` (motion emoji)
- `react` (bursts), `notif`, `rating`, `particles`, `sfx`

All times are in sequence seconds, taken from the transcript.

### Other scripts
- `build_reel.py` / `reels.py`: the earlier all-in-one builder (cut, graphics and sound) from a config.
- `make_cut.py`, `make_graphics.py`, `make_sound.py`, `make_cute_sfx.py`: the first reel. They hold the
  synth SFX library (pop, whoosh, ding, boing, sparkle, heart, jingle, mwah…) that the other scripts reuse.
- `center_subject.py` + `tools/face.swift`: centre the subject in every shot using Apple Vision face detection.
- `docs/reference-breakdown.md`: a breakdown of the reference reels this style is based on.

## Track layout of a finished reel

| Track | Contents |
|---|---|
| V1 | Clips, with zoom and centring |
| V2 | B-roll and particles |
| V3 / V4 | Header logo / title |
| V5 / V6 | Left / right product cards |
| V7 / V8 | Red boxes / box text |
| V9 | ⚡ badge |
| V10 | Stickers |
| V11 / V12 | Motion emoji, left / right |
| V13 + | Reaction bursts, hook, notification, rating |
| A1 | Voice |
| A2 | Music |
| A3 + | SFX |

## Licence

MIT for the code. Media is not included: use only music and photos you have the rights to use.
