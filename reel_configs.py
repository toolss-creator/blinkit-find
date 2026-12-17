"""One entry per reel. This is the only file you edit for a new reel.

REELS[key]  -> what goes on screen and the base SFX (all times are SEQUENCE seconds of the approved flow,
               read off the transcript; clip indexes in `zoom` are the V1 clips of the flow, 0-based).
FUNNY[key]  -> comic SFX on the jokes: (sound, time, sound-name, peak dB). Sound names: wow, aww, angel, mwah,
               cash, squeak, nom, jingle, heart, slide_whistle, twinkle_hook, drumroll:<seconds>, scratch,
               boing, pop, sparkle, whoosh, ding.

Images for cards: images/<name>.jpg (a crop from the clip, or a licensed / AI image).
Music: music/<name>.mp3 (Pixabay, free for commercial use). Use a different track for every reel.

Field reference (see STYLE.md for the why):
  music=(track, start_s)   emoji / title = header        zoom={clip: P((t, scale%), ...)} punch-ins on jokes
  boxes=[([lines], a, b, y)]  red box + its text (two tracks). NO emoji in box text: the box font has none.
  cards=[(image, a, b, "product", "Product Name", "L"|"R")]   name of the product, never "10 MINS"
  badge=(text, a, b)   hook=(text, a, b)   notif=(a, b)   rating=(a, b)   snow=(a, b)
  react=[("burst"|"tag", text, a, b, "L"|"R")]   elems=[(emoji, a, b, "L"|"R", "rise"|"fly"|"jiggle")]
  particles=[("confetti"|"hearts"|"snow", a, b)]   sfx=[(pop|whoosh|ding|boing|sparkle|slide|heart|jingle, t)]
"""
P = lambda *pts: list(pts)   # same helper as finish_reels.P
REELS, FUNNY = {}, {}

# ---- worked example 1: heart-shaped pen gift (50.3 s, 9 cuts) ----
REELS["heartpen"] = dict(
    music=("funny_music", 0.0), emoji="❤️", title="Cute Heart Pen Gift",
    # seconds into each of the user's 9 V1 clips -> scale %; punch-ins land on the funny / key words
    zoom={0: P((0, 104)), 1: P((0, 106), (2.55, 106), (2.59, 120)), 2: P((0, 108), (2.9, 108), (2.94, 122)),
          3: P((0, 104), (0.9, 104), (0.94, 130)), 4: P((0, 112)), 5: P((0, 106), (1.3, 106), (1.34, 118)),
          6: P((0, 104), (6.4, 104), (6.44, 124), (8.0, 124), (8.04, 108)), 7: P((0, 110), (0.62, 110), (0.66, 120)),
          8: P((0, 104), (1.3, 104), (1.34, 116))},
    boxes=[(["Only ₹300"], 28.6, 33.4, 2640), (["Comment", "“Pen”"], 47.6, 50.28, 2780)], cta=None,
    cards=[("heartpen_real", 6.3, 9.8, "product", "Heart Pen", "R"),
           ("heartpen_real", 41.6, 46.3, "product", "Heart Pen", "L"), ("heartpen_gift", 42.8, 46.3, "product", "Perfect Gift", "R")],
    badge=("Found on blinkit", 2.4, 5.0), stickers=[], broll=[],
    hook=("Best gift under ₹300 🎁", 0.1, 2.3), notif=(10.0, 12.2), rating=(37.4, 40.0),
    react=[("burst", "PRO\nUNBOXER 😎", 12.6, 14.9, "L"), ("burst", "CHEAP?! 😤", 16.0, 17.7, "R"),
           ("tag", "feels premium ✨", 22.6, 25.2, "L"), ("burst", "₹100?? 😂", 33.6, 35.6, "R")],
    elems=[("🎄", 1.6, 3.2, "L", "rise"), ("🎁", 3.3, 5.0, "R", "fly"), ("🥰", 4.6, 6.0, "L", "rise"), ("💘", 6.1, 7.9, "L", "rise"),
           ("📦", 10.3, 12.0, "R", "fly"), ("🙄", 17.8, 19.3, "L", "jiggle"), ("💸", 35.8, 37.3, "L", "fly")],
    particles=[("confetti", 19.3, 20.6), ("hearts", 41.2, 42.7)],
    sfx=[("whoosh", 0.3), ("pop", 1.6), ("ding", 2.4), ("pop", 3.3), ("heart", 6.1), ("pop", 6.3), ("ding", 10.0), ("pop", 10.3),
         ("pop", 12.6), ("pop", 19.3), ("sparkle", 22.6), ("ding", 28.6), ("sparkle", 37.4), ("heart", 41.2), ("pop", 41.6),
         ("pop", 42.8), ("pop", 47.6)],
)

FUNNY["heartpen"] = [("wow", 6.0, "wow", -21), ("scratch", 15.2, "scratch", -20), ("boing", 16.1, "boing", -20),
       ("slide", 17.75, "slide_whistle", -21), ("angel", 19.34, "angel", -21), ("cash", 28.7, "cash", -19),
       ("boing", 33.6, "boing", -20), ("drumroll", 39.4, "drumroll:1.3", -24), ("aww", 41.75, "aww", -19),
       ("mwah", 45.2, "mwah", -18), ("twinkle", 47.3, "twinkle_hook", -20), ("mwah", 49.55, "mwah", -18)]

# ---- worked example 2: light-up Santa cap (49.9 s, 8 cuts) ----
REELS["santacap"] = dict(
    music=("uke_circus_funk", 0.0), emoji="🎅", title="Light-up Santa Cap",
    zoom={0: P((0, 104)), 1: P((0, 106), (3.45, 106), (3.49, 120), (5.5, 120), (5.54, 108)), 2: P((0, 108), (2.3, 108), (2.34, 118)),
          3: P((0, 104), (1.2, 104), (1.24, 126)), 4: P((0, 106), (3.5, 106), (3.54, 124), (6.2, 124), (6.24, 110)),
          5: P((0, 112)), 6: P((0, 106), (1.7, 106), (1.74, 118)), 7: P((0, 104), (0.8, 104), (0.84, 116))},
    boxes=[(["Lights Up!"], 23.3, 27.9, 2640), (["Comment", "“Cap”"], 47.1, 49.92, 2780)], cta=None,
    cards=[("star_cap", 11.0, 14.2, "product", "Star Light Cap", "R"),
           ("normal_cap", 42.2, 47.0, "product", "Normal Cap", "L"), ("star_cap", 43.6, 47.0, "product", "Light-up Cap", "R")],
    badge=("Delivered in 10 mins", 4.7, 7.1), stickers=[], broll=[],
    hook=("Christmas on a budget 🎄", 0.1, 2.3), snow=(0.0, 4.6), rating=(39.9, 42.0),
    react=[("burst", "PLOT\nTWIST 💡", 20.9, 22.9, "R"), ("burst", "MY HAIR 😭", 29.3, 31.4, "L"),
           ("tag", "not me 😅", 35.2, 37.6, "R"), ("tag", "you'll look 🔥", 38.6, 39.85, "L")],
    elems=[("🎄", 0.5, 2.3, "L", "rise"), ("💸", 2.5, 4.3, "R", "fly"), ("🎁", 3.6, 5.2, "L", "rise"), ("👀", 8.0, 10.0, "R", "rise"),
           ("🎅", 10.7, 12.4, "L", "rise"), ("😐", 15.2, 17.4, "L", "jiggle"), ("⭐", 17.6, 19.0, "R", "rise")],
    particles=[("confetti", 10.7, 12.0)],
    sfx=[("jingle", 0.2), ("pop", 0.5), ("pop", 2.5), ("pop", 3.6), ("ding", 4.7), ("pop", 8.0), ("pop", 10.7), ("pop", 11.0),
         ("pop", 15.2), ("pop", 17.6), ("ding", 23.3), ("pop", 29.3), ("pop", 35.2), ("pop", 38.6), ("sparkle", 39.9),
         ("pop", 42.2), ("pop", 43.6), ("pop", 47.1)],
)

FUNNY["santacap"] = [("drumroll", 8.9, "drumroll:1.7", -24), ("angel", 10.68, "angel", -21), ("wow", 11.3, "wow", -21),
       ("scratch", 20.8, "scratch", -20), ("twinkle", 23.5, "twinkle_hook", -20), ("boing", 29.2, "boing", -20),
       ("slide", 35.5, "slide_whistle", -21), ("wow", 38.75, "wow", -21), ("jingle", 42.1, "jingle", -21),
       ("twinkle", 47.3, "twinkle_hook", -20), ("mwah", 49.35, "mwah", -18)]
