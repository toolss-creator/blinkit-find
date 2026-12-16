"""Per-video edit decisions for build_reel.py. Times are SOURCE seconds; build_reel snaps them to quiet gaps.
cuts: (in, out, zoom) with zoom = % or [(sec_into_clip, %), ...] keyframes. Target length 30-40 s."""
CARD = __import__("os").environ.get("REEL_SRC", "footage")

REELS = {
    "C1445": dict(
        id="C1445", slug="Pen_WriterGift", name="Creator Pen - Writer Gift", src=f"{CARD}/C1445.MP4", src_dur=58.08,
        header=dict(tag="Gift Idea", title="For Every Writer", emoji="✍️"),
        cuts=[
            (20.45, 28.44, [(0, 112), (7.9, 124)]),   # hook: thinking what gift to give a writer? gift him this
            (28.44, 35.25, 116),                       # gift it eyes closed... he'll write all day long
            (35.30, 37.95, [(0, 112), (0.2, 138)]),   # "and this is NOT just a pen" - snap zoom
            (38.30, 40.95, 118),                       # with this, with this, with this
            (41.75, 45.10, 112),                       # I'll take it out - two refills also came
            (46.00, 47.35, 116),                       # so yeah it's worth it
            (47.45, 48.35, 130),                       # it's worth it  (jump-cut punch)
            (48.60, 49.60, 145),                       # IT'S WORTH IT  (bigger punch)
            (49.80, 53.30, 112),                       # go and buy it, comment for link
            (55.25, 56.40, 120),                       # go and do it
        ],
        whoosh_cuts=[2, 4],
        boxes=[dict(name="refills", lines=["+2 Refills Free"], at=43.3, until=45.1),
               dict(name="cta", lines=["Comment", "“Link”"], size=124, y=2560, at=51.1, until=None)],
        sfx=[("heart", 24.6), ("wow", 34.6), ("sparkle", 36.4), ("ding", 43.9), ("boing", 47.5), ("boing", 48.7),
             ("cash", 50.2), ("mwah", 55.4)],
    ),
    "C1446": dict(
        id="C1446", slug="SecretSanta_Gifts", name="Creator Secret Santa - Gift Ideas", src=f"{CARD}/C1446.MP4", src_dur=365.76,
        header=dict(tag="", title="Secret Santa Gift Ideas", emoji="🎅", blinkit=True),
        cuts=[
            (68.60, 76.00, [(0, 112), (7.3, 126)]),   # hook: Secret Santa is coming, no idea what to gift corporate besties
            (76.70, 78.75, 132),                       # ...who poke their nose in others' business (punch)
            (80.35, 82.95, 114),                       # so let's find something on Blinkit
            (146.60, 150.30, 112),                     # 1) the colleague who's on calls all day
            (154.90, 156.80, 130),                     # even in the background his stand-up comedy is going on
            (156.80, 159.15, [(0, 114), (2.3, 122)]), # gift him headphones and earphones
            (204.05, 208.15, 116),                     # 2) coffee lover: coffee + mug, thoughtful combo
            (248.25, 254.50, [(0, 112), (6.2, 124)]), # 3) people who meet you once in 4 days and are very nice
            (254.50, 258.10, 118),                     # ...give them cute, beautiful gifts
            (360.20, 363.45, [(0, 114), (0.2, 132)]), # okay let's go, bye, otherwise my list will never end
        ],
        whoosh_cuts=[3, 6, 7, 9],
        boxes=[dict(name="b1", lines=["Headphones"], at=157.6, until=159.15),
               dict(name="b2", lines=["Coffee + Mug"], at=205.3, until=208.15),
               dict(name="b3", lines=["Cute Gifts"], at=255.4, until=258.1)],
        sfx=[("jingle", 68.7), ("boing", 77.4), ("cash", 82.4), ("wow", 156.0), ("aww", 253.0), ("heart", 256.0),
             ("mwah", 361.9)],
    ),
    "C1449": dict(
        id="C1449", slug="Xmas_Tree", name="Creator Christmas Tree - Part 2", src=f"{CARD}/C1449.MP4", src_dur=463.2,
        header=dict(tag="", title="Office Christmas Tree", emoji="🎄", blinkit=True),
        max_scale=180, head_k=2.0,   # camera was moved to a wide angle mid-shoot; Santa hat sits above the face
        cuts=[
            (35.20, 41.00, [(0, 112), (5.8, 124)]),   # hook: so this is part 2, what have we ordered this Christmas
            (186.25, 187.30, 118),                     # "and..."
            (188.90, 190.95, [(0, 116), (0.15, 140)]),# OH MY GOD (snap zoom)
            (219.55, 222.65, 120),                     # no no no, something has happened
            (230.10, 232.30, 118),                     # I think I'm putting it upside down
            (237.20, 239.30, 132),                     # no sorry, this is ALSO upside down
            (262.15, 265.05, [(0, 112), (2.9, 122)]), # come on, our office's Christmas tree has come!
            (266.80, 268.05, 120),                     # but it won't open
            (361.00, 363.10, 135),                     # you people are not listening to me
            (370.55, 372.70, 145),                     # are you serious? it won't open
            (434.15, 443.50, [(0, 112), (9.3, 122)], dict(cx=0.5)), # our tree: budget, Blinkit in 10 minutes, 2 feet tall
            (453.40, 457.75, 114, dict(cx=0.5)),        # link in part 1, go check it out
            (459.40, 460.45, 125, dict(cx=0.45)),       # it is cute
        ],
        whoosh_cuts=[1, 3, 6, 10],
        boxes=[dict(name="b1", lines=["2 ft tall • 10 min delivery"], size=100, at=438.8, until=443.5),
               dict(name="cta", lines=["Link in Part 1"], size=118, at=453.5, until=None)],
        sfx=[("jingle", 35.3), ("drumroll", 188.9, 1.4), ("wow", 189.5), ("scratch", 219.6), ("boing", 231.9),
             ("boing", 238.9), ("angel", 262.3), ("squeak", 267.6), ("scratch", 361.0), ("boing", 371.8),
             ("cash", 437.6), ("heart", 459.6)],
    ),
}

