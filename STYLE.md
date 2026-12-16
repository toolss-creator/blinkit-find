# Blinkit Find: reel style guide

This is the house style for short "I found this on Blinkit" product Reels (9:16, about 40 s). Every reel
made with this repo, by a person or by Claude, should follow these rules.

## 1. Story and flow (approve this first)

- **Approve the flow before decorating it.** Build a plain cut (picture plus clean voice, with section
  markers) and get it approved. Only then add music, SFX, zooms and graphics.
- **One sequence per reel.** Every later change goes into that same sequence, never a new copy.
- **Length:** 30–40 s. Order: **hook → intro → unboxing → talk/features → light funny moments → CTA**.
- **Merge multi-part shoots** of the same product into one reel.
- **Never clip a word.** Whisper timestamps end early, so cut at real silences found in the audio, not at
  segment times.
- **Funny moments:** keep 1–3 light ones, such as a reaction, a stumble or "it won't open… are you
  serious?". You can use a black screen for a beat on an awkward line, but never while she is speaking.

## 2. Picture

- **Subject centred** in every shot (face detection, then horizontal re-centre with a small scale-up).
- **No frame is ever still:** every shot gets a gentle constant zoom drift (4–6 %, alternating push-in /
  pull-out), plus punch-ins (about 120–128 %) on hooks and punchlines.
- **Effects go on a Transform effect**, not on the clip's built-in Motion/Opacity. Editors use Motion for
  their own manual tweaks.

## 3. Graphics (Blinkit theme)

- **Colours:** Blinkit yellow `#F8CB46`, Blinkit green `#0C831F`, a red box for callouts, white
  bold-italic text (Poppins ExtraBold / ExtraBold Italic).
- **Permanent header:** a yellow *blinkit* logo box plus an emoji, with a title under it ("Cutest ___ Ever").
- **Hook line** in the first 2.5 s: a dark pill with a yellow underline, e.g. "Only writers will get this ✍️".
- **First 15–20 s: motion elements, not text.** Emoji or objects pop, fly in or rise, timed to her
  words (📦 when she mentions the box, 🔍 on "find", 🎁 on "gift"…). Each one gets a soft whoosh or pop.
- **Product cards:** a Blinkit-style white tile with the photo, the **product name** and a green **ADD**
  button. Never write "10 MINS" on a card. When she names two options (headphones / earphones,
  coffee / cup), show **both** cards, the second one landing on its word.
- **Reaction bursts:** yellow comic starbursts on funny lines ("PLOT TWIST 🤯", "GOSSIP ALERT 👀").
- **Blinkit moments:** a phone-style notification ("Your order has arrived! 🛵") when the box arrives, a
  ⚡ badge ("Find it on blinkit"), and a ★★★★★ "Worth it!" pill near the end.
- **Particles** for big moments: snow (Christmas), confetti (reveal), floating hearts (cute).
- **Animation:** smooth pop / slide / drop with a small overshoot and a fade. Nothing hard-cuts on or off.
- **Every element on its own track.** Text, its red box, cards (left and right), badge, stickers,
  bursts, hook, notification and rating each go on a separate track, so the editor can move them by hand.

## 4. Sound

- **Voice:** production-clean and mono, playing in **both** ears (Sony clips record the voice on one
  channel only). Voice level −14 LUFS, −1.5 dBTP.
  1. `tools/clean_voice.py`: HP/LP, FFT denoise, de-ess, EQ, compression, 2-pass loudnorm.
  2. `tools/isolate_voice.sh` (DeepFilterNet 3): removes traffic, horns and background chatter so only her voice is left.
     The output is sample-identical in length, so you can swap it in with Premiere's *Replace Footage*
     without touching the edit.
- **Music:** upbeat, funny and jolly, matching her energy. Never soft, "peaceful Christmas" music.
  **Use a different track for every reel.** Sit it about 17 dB under the voice, ducked another 7 dB
  while she speaks, with a 0.25 s fade-in and a 1.4 s fade-out.
- **SFX:** they must make sense and be pleasing. Use pop for cards, whoosh for fly-ins, ding for badges,
  boing or slide-whistle for jokes, sparkle or twinkle for reveals, and mwah for "bye".
- **Final mix:** about −14 LUFS integrated, true peak ≤ −1 dB.

## 5. Licensing

Only use media that is free for commercial use:
- **Music:** Pixabay Music.
- **Photos:** Unsplash or Pexels.
- **Not allowed:** Google Images and Pinterest.

Don't commit the media itself to the repo; list the sources instead (see `assets/SOURCES.md`).
