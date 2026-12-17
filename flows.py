"""Story flow per reel: (clip, src_in, src_out, marker label or None). Times are source seconds; build_flow.py snaps them to pauses."""
SRC = __import__("os").environ.get("REEL_SRC", "footage")

FLOWS = {
    "pen": dict(name="REEL - Pen (Writer Gift)", cuts=[
        ("C1444", 98.5, 101.8, "INTRO - I'm a writer, I need a pen"),
        ("C1444", 105.5, 115.1, None),            # today everyone types / Wispr Flow, I still write with a pen
        ("C1444", 117.0, 120.9, None),            # so I ordered a cute pen
        ("C1444", 128.0, 129.7, "UNBOXING"),      # unbox it with great love
        ("C1444", 144.1, 148.3, None),            # this is my pen, white, aesthetic
        ("C1444", 167.5, 170.8, "FUNNY - figured out how to open it"),
        ("C1444", 188.4, 191.9, "FUNNY - autograph"),
        ("C1445", 41.8, 44.8, "PART 2 - two refills also came"),
        ("C1445", 46.1, 48.5, "FUNNY - worth it, worth it"),
        ("C1445", 51.1, 53.2, "CTA - comment for link"),
    ]),
    "santa": dict(name="REEL - Secret Santa Gift Ideas", cuts=[
        ("C1446", 68.6, 78.75, "INTRO - Secret Santa, corporate besties"),
        ("C1446", 80.35, 82.95, None),            # let's find something on Blinkit
        ("C1446", 146.6, 150.3, "GIFT 1 - headphones"),
        ("C1446", 154.9, 159.15, None),
        ("C1446", 122.8, 125.0, "FUNNY - too rude"),   # do bad things but wear headphones
        ("C1446", 127.2, 128.4, None),            # no, it's getting too rude
        ("C1446", 204.05, 208.15, "GIFT 2 - coffee + mug"),
        ("C1446", 250.4, 258.1, "GIFT 3 - cute gifts"),
        ("C1446", 360.2, 363.45, "OUTRO - list will never end"),
    ]),
    "hat": dict(name="REEL - Christmas Part 1 (Santa Hat)", cuts=[
        ("C1447", 59.5, 64.0, "INTRO - Blinkit is my sister's wardrobe"),
        ("C1447", 85.1, 87.5, "FUNNY - no, unbox THESE"),
        ("C1447", 112.7, 118.8, "UNBOXING - the cap"),
        ("C1447", 128.4, 131.2, None),            # oh! oh!
        ("C1447", 142.4, 143.2, "REVEAL"),        # ta-da
        ("C1447", 169.9, 170.9, "FUNNY - asking my audience, not you"),
        ("C1447", 174.0, 177.1, None),
        ("C1447", 200.2, 205.3, None),            # stars make it cute and unique
        ("C1447", 228.8, 234.6, "CTA - comment for link"),
        ("C1448", 0.0, 2.0, "TEASER - what's in this box? Part 2"),
        ("C1448", 6.7, 10.2, None),               # that's part two, till then bye
    ]),
    "tree": dict(name="REEL - Christmas Part 2 (Office Tree)", cuts=[
        ("C1449", 35.2, 41.0, "INTRO - Part 2"),
        ("C1449", 188.9, 190.95, "FUNNY - setup struggle"),   # oh my god
        ("C1449", 230.1, 232.3, None),            # I think I'm putting it upside down
        ("C1449", 237.2, 239.3, None),            # sorry, this is ALSO upside down
        ("C1449", 262.15, 265.05, "UNBOXING - our office tree"),
        ("C1449", 266.8, 268.05, "FUNNY - it won't open"),
        ("C1449", 370.55, 372.7, None),           # are you serious? it won't open
        ("C1460", 2.1, 6.8, "PAYOFF - it opens like this"),
        ("C1449", 438.8, 443.4, "DETAILS - Blinkit in 10 min, 2 ft tall"),
        ("C1460", 28.5, 31.5, "REVEAL - so cute"),
        ("C1460", 50.1, 54.7, "CTA - comment for link, bye"),
    ]),
    "chips": dict(name="REEL - Mix Veggie Chips", cuts=[
        ("C1443", 9.8, 17.8, "INTRO - everyone says eat healthy, how will I get fat?"),
        ("C1443", 18.5, 22.7, None),              # so I found a healthy snack, Blinkit sent it
        ("C1443", 23.7, 25.1, "FUNNY - ordered with my own money"),
        ("C1443", 100.0, 104.1, "REVEAL - mixed veggie chips"),
        ("C1443", 157.5, 161.6, "UNBOXING - need two people to open it"),
        ("C1443", 214.2, 215.9, "TASTE - potato in chips for the first time"),
        ("C1443", 332.5, 335.9, "FUNNY - these are not insects"),
        ("C1443", 359.9, 361.8, "VERDICT - so crunchy, so yum"),
        ("C1443", 373.8, 377.3, "CTA - you should try, buy two"),
        ("C1443", 386.3, 387.5, "FUNNY END - do you want to eat this?"),
    ]),
    "avocado2": dict(name="REEL - Avocado Soft Toy (C1450)", rotation=90, cuts=[
        ("C1450", 26.02, 32.36, "HOOK - Blinkit Find: something you and your bandi will love"),
        ("C1450", 33.14, 39.18, None),            # under 150, will literally blow your mind - and it's very cute
        ("C1450", 43.18, 47.02, "UNBOXING + FUNNY - ripped the paper in excitement"),
        ("C1450", 47.46, 62.10, "TALK - soft toy / keychain / reminds you to eat healthy"),
        ("C1450", 81.56, 87.12, "CTA - comment avocado"),
        ("C1450", 88.76, 91.42, "FUNNY - so how was it? it was great"),
    ]),
    "heartpen": dict(name="REEL - Heart Pen Gift (C1454)", rotation=0, cuts=[
        ("C1454", 12.90, 19.04, "HOOK - a gift for New Year / Christmas, everyone will like it"),
        ("C1454", 47.66, 51.18, "REVEAL - it's a heart-shaped pen"),
        ("C1454", 59.20, 63.36, "UNBOXING + FUNNY - 'professional' unboxing"),
        ("C1454", 68.76, 70.58, None),
        ("C1454", 100.60, 105.20, "FUNNY - I'm not a professional unboxer... here's the pen"),
        ("C1454", 109.30, 113.34, "TALK - feels premium, only Rs 300"),
        ("C1454", 117.08, 119.06, None),
        ("C1454", 152.10, 154.18, "HEART - the pen may end, your love won't"),
        ("C1454", 163.12, 166.10, "REFILL - remember your love whenever you write"),
        ("C1454", 167.44, 170.22, "CTA - comment pen, link in DM"),
    ]),
    "santacap": dict(name="REEL - Light-up Santa Cap (C1456)", rotation=0, cuts=[
        ("C1456", 5.28, 11.78, "HOOK - Christmas on a budget, delivered in 10 minutes"),
        ("C1456", 13.20, 20.30, "REVEAL - and that product is... this. Not a simple cap"),
        ("C1456", 29.34, 35.96, "TALK - it's different: it lights up"),
        ("C1456", 36.74, 39.28, "FUNNY - put it on, it ruins my hair"),
        ("C1456", 40.60, 48.14, "FUNNY - looks so good... lights on, I know I am not looking good, but you might"),
        ("C1456", 66.46, 70.84, "FUNNY - don't want it? take it for your husband"),
        ("C1456", 122.26, 125.52, "CTA - want the link? just comment"),
    ]),
}
