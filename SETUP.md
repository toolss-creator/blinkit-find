# Setting up a new Mac to edit Blinkit Find reels

About 30 minutes, once per computer. After this, open the repo in Claude Code, give it `PROMPT.md` (or the PDF), and
say "edit C1456" — it will work exactly like the original setup.

## 1. Apps

| What | Why | How |
|---|---|---|
| **Adobe Premiere Pro** (2025 or newer) | the editor | Creative Cloud |
| **Claude desktop app** (Code tab) | Claude Code + computer use (to see the Program monitor) | claude.ai/download |
| **Xcode Command Line Tools** | `swift` for face detection (Apple Vision) | `xcode-select --install` |
| **Homebrew** | installs the rest | brew.sh |
| **ffmpeg**, **uv** | audio/video processing, Python runner | `brew install ffmpeg uv` |
| **Whisper** | transcripts with word timings | `uv tool install openai-whisper` |
| **Poppins** ExtraBold + ExtraBold Italic | the graphics font | fonts.google.com/specimen/Poppins → install both |

DeepFilterNet (voice isolation) and the Python packages (numpy, pillow, numba, scipy) are fetched automatically by
`uv` the first time a script runs.

## 2. Let Claude drive Premiere (Adobe MCP Bridge)

Premiere's XML import **drops the Transform effect**, and we animate everything on Transform. So Claude edits the
open sequence directly through ExtendScript:


1. Install the **adobe-mcp** extension in the Claude desktop app (the `.mcpb` bundle from
   github.com/AJSMonty/adobe-mcp — third-party, not made by Adobe): double-click it, then **Install**.

2. In Claude, ask: "run adobe_install_panel". This installs the **MCP Bridge** panel into Premiere and turns on
   Adobe's `PlayerDebugMode` (needed for unsigned panels).

3. In Premiere: **Window → Extensions → MCP Bridge**. Keep that panel open while editing.
4. Check: ask Claude "ppro_get_state" — it should name your open project.
5. Give Claude **computer use** access to Premiere when it asks (it only takes screenshots of the Program monitor
   to verify frames).

Optional: connect the **Figma** connector in Claude if you want AI product images for cards (uses Figma AI credits).

## 3. Get the kit

```bash
git clone https://github.com/toolss-creator/blinkit-find.git
cd blinkit-find
```

Folders it expects (not in git — media is never committed):

| Folder | What goes in it |
|---|---|
| `footage/` (or set `REEL_SRC=/path/to/card/CLIP`) | camera clips `C1456.MP4` … |
| `music_pixabay/` | the music tracks, `.mp3`, named as in `assets/SOURCES.md` (download from Pixabay) |
| `images_unsplash/` | card photos `.jpg` (Unsplash/Pexels downloads, crops from clips, AI images) |
| `videos/<clip>/` | created by `tools/voice.sh` (clean voice, transcript) |
| `finals_v4/<key>/` | created by the finish scripts (graphics, SFX, music bed, plan) |

## 4. Smoke test

```bash
export REEL_SRC=/path/to/your/clips
tools/voice.sh C1456          # -> videos/C1456/voice_iso.wav + transcript printed
```

Then in Claude Code (in this folder, Premiere open, MCP Bridge panel open):
> Read PROMPT.md and STYLE.md. Edit C1456.

## 5. Sharing with other editors


- Everyone clones the same repo and keeps their own `footage/`, `music_pixabay/`, `images_unsplash/`.
- New reels are one entry in `flows.py` (the flow) and one in `reel_configs.py` (the finish). Commit those so the
  team can see how each reel was built.

- `CLAUDE.md` and `.claude/skills/blinkit-reel-style/` make Claude follow the style automatically in this folder.
