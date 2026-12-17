# Blinkit Find: reel style guide

The house style for short "I found this on Blinkit" product Reels (9:16, about 40 s). Every reel made with this
repo, by a person or by Claude, follows these rules. `PROMPT.md` is the short version you give Claude.

## 1. Workflow


- **Flow first.** Build a plain cut (picture + clean voice + section markers) and get it approved before adding
  music, SFX, zooms or graphics.

- **The editor may re-cut the flow.** When they say the flow is done, read *their* cuts from Premiere and finish on
  top of them. Never change their cuts or their voice track.

- **One sequence per reel, forever.** All later changes go into that sequence. Delete any temporary sequence you
  make. Never wipe and re-paste a sequence the editor has touched; change only the clip / track / media asked for.

- **Edit only the clips named.** If another clip seems to be part of the same video, ask before merging it.
- **Respect the editor's changes:** clips they disabled stay disabled; things they moved stay moved.
- **Never save the project for them** — remind them to press Cmd+S.

## 2. Story


- **Length:** 30–50 s, ideally ~40 s. Order: **hook → reveal / unboxing → talk / features → light funny moments → CTA**.
- **Funny moments (1–3):** real reactions and stumbles ("Did you give me cheap stuff?", "I'm not a professional
  unboxer", "it ruins my hair", "oh, it's *not* baked"). A black beat is allowed on an awkward line, never while
  someone is speaking.

- **Never clip a word.** Whisper timestamps end early: cut in real pauses found in the audio (`build_flow.py` snaps
  every cut). If someone speaks without pausing, move the cut to the previous real pause.

- Cut retakes, crew talk, "is it recording?", light/camera talk. Use the cleanest take of the CTA (often the last).

## 3. Picture


- **Rotation:** Sony vertical clips carry a −90° tag. Depending on how Premiere imported the file the clip needs
  Motion rotation **0** or **90** — always check one frame after importing.

- **Face centred** in every shot (Apple Vision face detection → horizontal re-centre with a small scale-up).
- **No still frames:** gentle constant zoom drift on every shot, **punch-ins** (~118–130 %) on the hook and every
  punchline.

- **All motion on a Transform effect**, never on Motion/Opacity — editors keep Motion for their own tweaks.
  (Premiere's XML import drops Transform, so finishing is applied through the MCP Bridge: `apply.jsx`.)

## 4. Graphics (Blinkit theme)


- **Colours:** Blinkit yellow `#F8CB46`, Blinkit green `#0C831F`, red callout boxes, white bold-italic Poppins.
- **Header (whole reel):** yellow *blinkit* logo box + an emoji, title under it.
- **Hook line** in the first ~2.3 s (dark pill, yellow underline), then a **⚡ badge** ("Found on blinkit").
- **First 20 s: motion, not text.** Emoji rise / fly / jiggle in on the exact word, each with a pop or whoosh.
- **Comic bursts** (yellow starbursts) on jokes; small white **tags** for asides.
- **Red boxes** for price and CTA. **Never put an emoji in box text** — Poppins has no emoji glyphs and Premiere
  shows an empty square. Emoji are fine in hook, bursts, tags (they use the emoji font).

- **Product cards:** Blinkit-style white tile, photo, **product name**, green ADD. Never "10 MINS". Two options named
  → both cards, the second on its word. Photo from the clip (crop), Unsplash/Pexels, or an AI image.

- **Blinkit moments:** "Your order has arrived! 🛵" notification at unboxing; ★★★★★ "Worth it!" near the end.
- **Particles:** confetti on the reveal, hearts on cute lines, snow for Christmas.
- **Animation:** pop / slide / drop with a small overshoot and a fade. Nothing hard-cuts on or off.
- **NEVER cover the face.** No text or graphic may touch the face (hair to beard) at any moment, at any zoom.
  `face_clearance.py` measures the face every 0.25 s through the zoom and moves graphics below the chin or beside the
  face; then check frames by eye, especially during punch-ins and when the subject looks down.

- **Every element on its own track.**

| Track | Contents | Track | Contents |
|---|---|---|---|
| V1 | the editor's clips (+ Transform zoom) | V9 | ⚡ badge |
| V2 | particles / snow | V10–V11 | motion emoji L / R |
| V3 / V4 | header logo / title | V12 | bursts + tags |
| V5 / V6 | product cards L / R | V13 | hook |
| V7 / V8 | red boxes / box text | V14 / V15 | notification / rating |
| A1 | voice | A2 | music |
| A3+ | SFX (as many lanes as needed) | | |

## 5. Sound


- **Voice** (`tools/voice.sh`): the channel that has the voice → high-pass → DeepFilterNet 3 with `--atten-lim 22`
  (gentle: removes traffic, horns and hiss but keeps a little room tone, so the voice never cuts in and out) → EQ
  (−4 dB @ 220 Hz, +2.5 dB @ 3 kHz, +1.5 dB @ 9 kHz) → de-ess → 2.2:1 compression → −14 LUFS, −1.5 dBTP. Mono, plays
  in both ears. Same length as the clip, so Premiere's *Replace Footage* can swap it without touching the edit.

- **Music:** **funny, upbeat, energetic** — never soft, peaceful or "calm Christmas". **A different track for every
  reel** (Pixabay). Bed at −17 dB RMS, ducked −9 dB under the voice → about 13 dB under speech; 0.15 s fade-in,
  1.2 s fade-out.
- **SFX:** comic sounds on every joke (record scratch, boing, slide whistle, wow, aww, angel choir on reveals,
  drumroll into a reveal, cha-ching on price, squeak, nom, mwah on bye) and pop / whoosh / ding / sparkle for
  graphics. **No gap longer than ~2 s without a sound.** Peaks −18 to −24 dBFS each.

- **Final mix:** ≈ −14 LUFS; peak ≤ −1 dB. If a shouted word + music touches 0 dB, tell the editor to lower the master
  1 dB on export.

## 6. Project panel

`01 Sequences` · `02 Footage` · `03 Clean Voice` · `Reel - <key>/{Graphics, Music, SFX}` · `99 Unused - old versions`
(`tools/ppro/organize_bins.jsx` — only moves items, deletes nothing but empty bins). Don't touch other open projects.

## 7. Licensing


- **Music:** Pixabay Music. **Photos:** Unsplash, Pexels, crops from our own clips, or AI images (Figma AI — mention
  the credits used). **Never** Google Images or Pinterest.

- Don't commit media to the repo; list sources in `assets/SOURCES.md`.
