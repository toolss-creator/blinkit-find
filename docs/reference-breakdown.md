# Edit breakdown: 3 Blinkit product Reels (for rebuilding in Premiere Pro)

The three videos analysed:
- **A**: "This is so cute… Comment LINK" (26.98 s): Sugar Pop phone-grip lip balm
- **B**: "Follow for more recommendations" (36.14 s): ₹199 men's perfume
- **C**: "Harry Potter fans, you NEED this!" (23.44 s): Colgate Harry Potter toothpaste

How I analysed them: scene-cut detection, frames every 0.25 s (every 0.1 s around key moments), Whisper transcription with word timings, loudness (EBU R128) and spectrograms.

---

## 1. The formula (all three videos use the same template)

| Element | Spec |
|---|---|
| Canvas | 9:16, exported at 716×1274, 30 fps. **Edit at 1080×1920, 30 fps.** |
| Length | 23–36 s. Each line of the script is one clip. |
| Set | She sits on a chair. Behind her is a black wall with a **diagonal orange/red paper backdrop** on the left of the frame. One soft key light from the front-right, so the background stays dark and moody. |
| Wardrobe | The same black-and-white check overshirt and striped top in every video, so the series looks consistent. |
| Header | A **permanent top title** for the whole video: the yellow *blinkit* logo box, an emoji PNG next to it, and under it "**___est Thing Ever**" in white, bold italic. |
| Popups | Only two, both **red rectangle boxes with white bold-italic text**: the price ("Rs 199") and the CTA (Comment "Link"). |
| Captions | **None.** There are no word-by-word subtitles. The header does the job of the caption. |
| Cutting | Fast **jump cuts** every 1–4 s: every pause, breath and stumble is removed. The framing alternates between wide, medium and close. |
| Audio | Her voice is the main track, with a quiet music bed underneath. Everything is normalised to about **−14 LUFS**, the Instagram loudness target. A few SFX/ASMR moments. |
| Script | Hook ("I found the ___est thing on Blinkit, look at this"), then "this is not a normal X, this is Y", features/demo, price, "according to me, best find on Blinkit", then CTA "if you want the link, comment". |

---

## 2. Visual layers (top to bottom in your Premiere timeline)

```
V5  CTA box  "Comment "Link""     (last ~1.5–2 s)
V4  Price box "Rs 199"            (~1.5 s, on the line that says the price)
V3  Emoji PNG (changes per video: 🥺💐 / 😎 mustache guy / Harry Potter sticker)
V2  Header: blinkit logo PNG + "Cutest/Sexiest/Coolest Thing Ever" text  (full duration)
V1  Footage (jump-cut A-roll)
A1  Voice
A2  SFX (whoosh, chime, ASMR unboxing)
A3  Music bed
```

### 2.1 Header (V2 + V3), on screen the whole time and never animated
Measured on the 716 px frame; multiply by about 1.5 for 1080 px:
- **blinkit logo**: the real logo in a yellow rectangle (#F8CB46-ish yellow, black "blink" and green "it"). Width ≈ **185 px** on 716 px, so about **280 px wide at 1080**. Centred, with its top ≈ **118 px** down (≈ 178 px at 1080).
- **Emoji PNG**: sits right of the logo, about the same height (~75 px, so ~115 px at 1080), with a small gap.
  - A (cute): 🥺 pleading face with flowers
  - B (sexy): cartoon man with sunglasses and moustache 😎
  - C (cool): Harry Potter cartoon sticker
  - → **The emoji/sticker matches the adjective.** Use Apple-style emoji PNGs or stickers with transparent backgrounds.
- **Title text**: "Cutest Thing Ever". White, **Bold Italic** geometric sans (Montserrat ExtraBold Italic / Poppins Bold Italic / "Proxima Nova" Bold Italic will match). ~42 px at 716, so **~60–64 pt at 1080**. Add a **soft black drop shadow** (opacity 60–70 %, distance 2–3, size/softness 6–8) so it reads on the black wall. No stroke.
- The header sits **over the black part of the backdrop**, above her head. Frame her so there is headroom for it.
- In Premiere, make the header in Essential Graphics: logo PNG + emoji PNG + text in one graphic, then save it as a **.mogrt template** and change only the word each time.

### 2.2 Price tag "Rs 199" (V4)
- Red box (#E50914 / pure red ~#E10000), **white Bold Italic** text, small (~16 % of frame width), no rounded corners (or 2–4 px at most).
- Position: **mid-chest, next to the product**, not centred. In A it sits beside the phone grip; in B it sits under the perfume box.
- Timing: appears **on the exact word "199"** and stays ~1.5 s.
  - A: 21.9 s → 23.4 s ("…it is only of 199")
  - B: ~2.1 s → 4.5 s ("…this one 99's perfume") and again during the "Rs 200" line
- **Animation**: a quick **pop / scale-in**. In the 0.1 s frames you can see it grow from ~40 % to 100 % within ~3 frames. Premiere: Scale keyframes 0 → 110 → 100 over 5–6 frames (Ease Out), and add a "pop" SFX.

### 2.3 CTA "Comment "Link"" (V5)
- Same red box style, two lines: **Comment** / **"Link"** (with quote marks), white Bold Italic, centred.
- Position: **lower-middle, about 75 % down the frame**, over her hands/product.
- Timing: the **last ~1.5–2 s**, starting on the word "comment":
  - A: 25.1 s → end (26.98)
  - C: 21.6 s → end (23.44)
  - B has **no** CTA box (its caption says "Follow for more" instead).
- Same pop-in animation as the price tag. It stays until the last frame, with no outro.

---

## 3. Zoom-in / zoom-out (the main "energy" trick)

This edit uses no transitions, only **framing changes between jump cuts**:

1. **Jump cut + scale change.** Every new sentence alternates framing:
   - **Wide** (100 %): full chair, knees visible (B uses this a lot)
   - **Medium** (~115–125 %): waist up
   - **Close** (~150–180 %): face + product
   Some of these are real camera reframes (the light and focus change), and many are **digital punch-ins** from 4K footage. Shoot in 4K so a 150 % punch-in still looks sharp at 1080.
2. **Push-in on the hook** (A 2.2–3.3 s): she brings the product to the lens while the shot **zooms in continuously** to a big close-up of her face and the lip balm. Premiere: Scale 100 → 140 over ~0.8 s, Ease In, anchor on her face.
3. **Macro "hero" insert** (C 15.5–16.1 s): cuts from a medium shot into an extreme close-up of the paste on the tissue (lips + nails filling the frame) with a slight continuous zoom. Use a second close-up clip, or punch to ~250 % and keyframe a slow push (Scale +5–8 % over the clip).
4. **Reveal moments are wide, talking moments are tighter.** Unboxing (opening the Blinkit bag, cutting the box, spraying perfume) is shown **wide**. Reactions and opinions are **closer**.
5. The **header never scales**. Only V1 is zoomed.

Measured cut points (starts of new shots):
- **A**: 0 · 3.37 · 6.77 · ~8.2 · ~10.3 · 15.33 · 18.13 · 20.6 · 22.8 → about one cut per sentence (see transcript below)
- **B**: 0 · 2.47 · 3.70 · 5.53 · 7.40 · 8.57 · 9.0 · 11.13 · 12.93 · 14.8 · 18.87 · 19.2 · 19.57 · 20.77 · 21.73 · 23.07 · 25.9 · 28.13 · 29.57 · 34.73
- **C**: 0 · 3.60 · 7.17 · 9.47 · 11.7 · 13.87 · 15.5 · 15.87 · 16.07 · 17.3 · 20.1 · 21.57

**Rule of thumb: a new shot every 1.5–3.5 s, and never hold a single shot longer than ~4 s.**

---

## 4. Sound design

| Layer | What's in it | How to rebuild |
|---|---|---|
| **Voice** | Close and clean (lav or shotgun), no room echo. Very compressed and loud. | Essential Sound → Dialogue → *Enhance Speech* (light), Parametric EQ (high-pass 80 Hz, +2 dB at 3–5 kHz), Dynamics / Hard Limiter at −1 dB, then **Loudness Normalise to −14 LUFS** on export. |
| **Music bed** | Present underneath the whole video (the spectrogram shows a steady low tonal/rhythmic bed between words). Light, upbeat, trending-style beat. | Music at **−24 to −28 dB** under the voice, with Auto-Duck (Essential Sound → Music → Ducking). It runs end to end with no fade-in and a short fade-out on the last 5–10 frames. |
| **ASMR / natural sound** | C 7.1–9.5 s: **loud scissors/box-cutting and paper rustle**, louder than the voice. B 18.4–22.3 s: no talking, only unboxing and the perfume spray. | When she unboxes, **stop talking and raise the natural sound** (+6 to +10 dB). Viewers love the crunch. Record it close. |
| **SFX** | C ~10.3–11.5 s: a **magic chime/sparkle** (clear harmonic stack in the spectrogram) right before "And wait, the best part is still left". A ~14.5–15.3 s: a **rising whoosh** into the "Look at the pigment" cut. | Add 2–4 SFX per video: a whoosh on 1–2 big cuts, a "pop/ding" on the price box, a themed sting (magic for Harry Potter, sparkle for "cute"). |
| **Pacing** | `silencedetect` found **no gap longer than 0.15 s** in any of the three videos. | Cut **every** breath and pause: the next word starts 1–3 frames after the last one ends. |

---

## 5. Colour / look
- Bright, slightly warm skin; **deep blacks** in the background; the orange backdrop is **saturated**.
- In Lumetri: Exposure +0.2, Contrast +15, Highlights −10, Shadows −15, Blacks −20, Saturation 110–115, a small warm Temp shift (+5), Vibrance +10. Light sharpening (+15).
- No LUT look, film grain or vignette. Keep it clean and "phone-premium".

---

## 6. Scripts with timings (Whisper transcripts; this is where each cut lands)

**A (Lip balm, "Cutest")**
```
0.0–3.3   I found the cutest thing on Blinkit, look at this.        ← hook + push-in, bag unboxing
3.4–6.7   This is not a normal popsocket, this is a ... lip balm.   ← product at camera
6.8–7.5   Which is directly stuck on the phone.
8.2–9.7   Now I am done searching for lip balm in the bag.
10.3–14.9 I ordered its peach shade and when I scrolled it...       ← demo
15.3–17.5 Look at the pigment, natural peachy tint.                 ← whoosh into cut, applies on lips
18.1–20.2 They look very hydrating.
20.6–22.1 And the best part is it is only 199.                       ← Rs 199 pop (21.9 s)
22.8–25.2 According to me, this is my best find of Blinkit.
25.2–26.5 If you want a link then comment.                           ← CTA box (25.1 s)
```

**B (Perfume, "Sexiest")**
```
0.0–3.3   Yesterday while scrolling Blinkit I saw this ₹199 perfume  ← bag unboxing, Rs 199 pop
3.7–7.9   I didn't know this brand's perfume is so cheap.
8.5–18.4  "Old Money" · men's perfume · 199 · 30 ml · ₹10-15 delivery · gift for my brother
18.4–22.3 (no talking: unbox + spray, ASMR)
22.3–29.4 Look at its bottle · Can anyone guess it's ₹200? · classy, fruity, woody vibe
29.4–34.6 Closing opinion (wide shot)
```

**C (Toothpaste, "Coolest")**
```
0.0–3.6   I got the coolest toothpaste from Blinkit, look at this.  ← hand-on-heart hook
3.6–6.9   Not a normal Colgate, this is the Harry Potter Sorting Hat edition.
7.1–9.5   (scissors + box-opening ASMR, box packaging to camera)
~10.3     magic-chime SFX
11.0–13.8 And wait, the best part is still left.
15.1–17.0 Can you see, it has small heads.                          ← macro close-up of the paste
17.3–20.9 Harry Potter fans, best Blinkit find till date.
21.3–22.8 If you want the link, comment.                            ← CTA box (21.6 s)
```

---

## 7. Step-by-step in Premiere Pro (after you cut the raw video)

1. **New Sequence** → 1080×1920, 30 fps, square pixels. Shoot the raw video in 4K/30, and in 9:16 if you can.
2. **Rough cut.** Use Text-Based Editing (Window → Text) to transcribe, then delete fumbles and pauses. Then go clip by clip and trim so there is **zero dead air** (Ripple Delete, shortcut `Shift+Delete`). Target 22–30 s.
3. **Reframe each clip.** Alternate Scale 100 / 120 / 150 % per sentence (Effect Controls → Scale and Position). Set the anchor around her face/product so the head stays below the header area.
4. **Hook push-in.** On the first 1–3 s, keyframe Scale 100 → 140 % (Ease In). Optional: a micro shake (Transform effect, 2–3 frames) when the product hits the lens.
5. **Header.** Add a graphic layer spanning the whole sequence: blinkit PNG + emoji PNG + "___ Thing Ever" text (Bold Italic, white, drop shadow). Export it as a .mogrt to reuse.
6. **Price box.** Rectangle (red fill) + text "Rs 199" (white Bold Italic). Place it next to the product on the word "199", ~1.5 s long, with a scale pop 0 → 110 → 100 % over 6 frames, plus a pop SFX.
7. **CTA box.** Same style, "Comment / "Link"", lower-middle, last 1.5–2 s, with the same pop.
8. **Audio.**
   - Voice: Essential Sound → Dialogue → Loudness auto-match + light Enhance Speech.
   - Music: a quiet bed at −25 dB with Ducking on.
   - SFX: whoosh on 1–2 big cuts, a themed sting before the "best part" line, ASMR boosted during unboxing.
9. **Colour.** One Adjustment Layer with Lumetri (section 5) over V1 only.
10. **Export.** H.264, 1080×1920, 30 fps, VBR 2-pass 12–16 Mbps, AAC 320 kbps 48 kHz, **Loudness Normalisation ON → ITU BS.1770-3, −14 LUFS, true peak −1 dB**.

---

## 8. Things that make these work (copy these)
- **Same set, outfit, header and box style every time**, so the series looks like one brand.
- The **header word changes the emotion** (cutest / sexiest / coolest) and the emoji matches it.
- **The product is in frame the whole time**, and she pushes it toward the lens on key lines.
- **Price is said aloud and shown on screen at the same moment.**
- **No captions**, which keeps the frame clean and premium. If you want more retention you can add small captions in the lower third, but the originals don't use them.
- **Ending = CTA only.** No outro and no "thanks for watching". The video ends right on "comment", which helps rewatches and loops.
