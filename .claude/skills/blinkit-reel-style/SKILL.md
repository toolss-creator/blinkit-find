---
name: blinkit-reel-style
description: House style and workflow for editing "Blinkit Find" product Reels in Premiere Pro (flow first, one sequence per reel, clean voice, upbeat funny music, Blinkit motion graphics, product cards, every element on its own track). Use for any reel edit, flow, music, SFX, graphics or voice clean-up in this repo.
---

# Blinkit Find reel editing

Follow `STYLE.md` at the repo root exactly. It is the source of truth. The rules people most often get wrong:

1. **Flow first.** Deliver a plain flow cut (picture + clean voice + section markers) and wait for approval
   before you add music, SFX or graphics.
2. **Same sequence forever.** All changes go into the reel's existing sequence. Never make new sequences
   for the user to sort through. Temporary import sequences must be deleted after you paste.
3. **Don't overwrite the editor's manual work.** Once they've touched a sequence, change only what was
   asked: a track, a clip, or a media swap (for example *Replace Footage* for audio). Don't wipe and
   re-paste the whole sequence.
4. **Never clip a word.** Cut at real silences in the audio. Whisper end times are early.
5. **Animate with a Transform effect**, not the clip's Motion/Opacity. Editors keep Motion for themselves.
6. **Every graphic on its own track.** A text and its red box go on separate tracks, and so do left and right cards.
7. **Music is upbeat and funny, and different for every reel.** Never soft or peaceful. Keep it about
   17 dB under the voice and ducked while she speaks. Use Pixabay (music) and Unsplash/Pexels (photos)
   only.
8. **The first 15–20 s must hook:** a hook line, plus motion emoji or objects timed to her words (not text).
9. **Product cards show the product name.** Never "10 MINS". When she names two options, show both.
10. **Voice:** mono in both ears, isolated from traffic and horns (`tools/isolate_voice.sh`), −14 LUFS.

Pipeline and scripts: see `README.md`. Deliver Premiere edits as FCP7 XML (File → Import). Always check
frames in the Program monitor after importing, and tell the user to save (Cmd+S). Never save for them.
