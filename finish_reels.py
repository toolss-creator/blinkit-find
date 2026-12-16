"""Finish the user's own flow sequences (USER_<key>.xml, exported from Premiere) without changing their cuts or voice.

v2: upbeat Pixabay music, Blinkit-style product cards with Unsplash photos, a yellow "10 mins" badge,
smooth pop/slide/fade animation on every graphic, constant gentle zoom on every shot, centred mono voice.

Every element is on its own track so it can be adjusted by hand:
  V1 clips + zoom   V2 B-roll   V3 header logo   V4 header title   V5 left product cards   V6 right / single cards
  V7 red box shapes   V8 box text   V9 blinkit badge   V10 emoji stickers
  A1 voice (untouched)   A2 music   A3/A4 sound effects
Run:  uv run -q --with pillow --with numpy --with numba python -I finish_reels.py pen santa hat tree
"""
import sys, subprocess, wave
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE / "tools"))
import build_reel as br            # noqa: E402  fonts, tsize, emoji_img, faces(), framing()
import make_sound as ms            # noqa: E402
import make_cute_sfx as cs         # noqa: E402
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps  # noqa: E402

FPS, W, H, SR = 25, 2160, 3840, 48000
SRC = __import__("os").environ.get("REEL_SRC", "footage")
FF = "ffmpeg"
IMG = HERE / "images_unsplash"; MUS = HERE / "music_pixabay"
RATE = f"<rate><timebase>{FPS}</timebase><ntsc>FALSE</ntsc></rate>"
YEL, GRN, RED = (248, 203, 70, 255), (12, 131, 31, 255), (225, 6, 0, 255)
fr = lambda s: int(round(s * FPS))
url = lambda p: "file://localhost" + str(p).replace(" ", "%20")
P = lambda *a: list(a)

# ------------------------------------------------------------------ per-reel plan (sequence seconds)
# zoom: clip index -> [(sec into clip, scale)]; a gentle drift is added on top so no shot is ever still.
# cards: (image, a, b, kind, caption)  kind = "product" (blinkit tile with ADD) or "photo" (polaroid)
REELS = {
    "pen": dict(music=("uke_funny", 0.0), emoji="✍️", title="Cutest Pen Ever",
        zoom={0: P((0, 104)), 1: P((0, 106), (4.7, 106), (4.74, 122), (11.56, 124)), 2: P((0, 112)),
              3: P((0, 124)), 4: P((0, 104)), 5: P((0, 100)), 6: P((0, 114), (4.48, 124)),
              7: P((0, 110), (2.15, 110), (2.18, 128)), 8: P((0, 102)), 9: P((0, 112), (0.96, 112), (1.0, 126))},
        boxes=[(["White & Aesthetic"], 27.55, 30.12, 2520)], cta=40.5,
        cards=[("writer_desk", 0.5, 4.6, "photo", "writer mode ✍️", "S")],
        badge=None,
        stickers=[("💖", 18.25, 20.72, (1640, 1500), 300)], broll=[],
        sfx=[("whoosh", 0.45), ("heart", 18.25), ("whoosh", 21.85), ("ding", 22.1), ("pop", 27.55), ("sparkle", 39.35), ("pop", 40.5)]),
    "santa": dict(music=("funk_walk", 0.0), emoji="🎁", title="Secret Santa Gift Ideas",
        zoom={0: P((0, 102)), 1: P((0, 126)), 2: P((0, 110)), 3: P((0, 104)),
              4: P((0, 110), (2.7, 110), (2.74, 126), (4.0, 126), (4.04, 112)),
              5: P((0, 106), (6.6, 106), (6.64, 122), (9.9, 122), (9.94, 112)),
              6: P((0, 110), (2.38, 110), (2.42, 128), (3.8, 128), (3.84, 112)),
              7: P((0, 108), (3.86, 108), (3.9, 128))},
        boxes=[(["Gift Idea 1"], 20.3, 22.68, 2640), (["Gift Idea 2"], 32.8, 35.28, 2640), (["Gift Idea 3"], 40.75, 43.68, 2640)],
        cta=None,
        cards=[("headphones", 20.3, 22.68, "product", "Headphones", "L"), ("earphones", 21.0, 22.68, "product", "Earphones", "R"),
               ("coffee", 32.8, 35.28, "product", "Coffee", "L"), ("coffee_mug", 33.6, 35.28, "product", "Cup", "R"),
               ("snacks", 40.75, 43.68, "product", "Snacks", "L"), ("chocolates", 42.5, 43.68, "product", "Chocolates", "R")],
        badge=("Find it on blinkit", 7.4, 9.36),
        stickers=[], broll=[],
        sfx=[("boing", 5.0), ("ding", 7.4), ("whoosh", 9.1), ("pop", 20.3), ("pop", 21.0), ("pop", 32.8), ("pop", 33.6),
             ("pop", 40.75), ("pop", 42.5), ("mwah", 47.05)]),
    "hat": dict(music=("xmas_swing", 1.0), emoji="🎅", title="Cutest Santa Cap Ever", fix_raw={"C1453"},
        zoom={0: P((0, 104)), 1: P((0, 110)), 2: P((0, 100)), 3: P((0, 110), (4.9, 110), (4.94, 124)), 4: P((0, 100)),
              5: P((0, 108), (1.64, 108), (1.68, 124), (3.7, 124), (3.74, 110), (10.8, 110), (10.84, 124)),
              6: P((0, 104)), 7: P((0, 106), (5.26, 106), (5.3, 122))},
        boxes=[(["Light-up Star Cap"], 27.4, 31.4, 2520)], cta=48.6,
        cards=[("normal_cap", 33.4, 36.3, "product", "Normal Cap", "L"), ("star_cap", 34.9, 36.3, "product", "Star Light Cap", "R"),
               ("star_lights", 36.4, 38.44, "photo", "they glow ✨", "S")],
        badge=("Ordered on blinkit", 0.8, 3.6),
        stickers=[("⭐", 27.4, 31.4, None, 260)], broll=[],
        sfx=[("jingle", 0.05), ("ding", 0.8), ("boing", 13.1), ("whoosh", 14.8), ("sparkle", 23.56), ("pop", 27.4),
             ("pop", 33.4), ("pop", 34.9), ("whoosh", 36.3), ("twinkle", 38.44), ("pop", 48.6)]),
    "tree": dict(music=("whistle_song", 0.0), emoji="🎄", title="Office Christmas Tree",
        zoom={0: P((0, 104)), 1: P((0, 100)), 2: P((0, 104)), 3: P((0, 110), (2.56, 110), (2.6, 124)),
              4: P((0, 100)), 5: P((0, 102)), 6: P((0, 108)),
              7: P((0, 106), (2.96, 106), (3.0, 122), (4.0, 122), (4.04, 110)), 8: P((0, 106))},
        boxes=[(["Budget Friendly"], 21.45, 24.76, 2520), (["Link in Part 1"], 30.5, 33.6, 2700)], cta=None,
        cards=[("mini_tree", 18.44, 21.3, "product", "Christmas Tree", "S"), ("star_cap", 28.7, 30.45, "product", "Star Santa Cap", "S")],
        badge=("Delivered in 10 mins", 22.55, 24.76),
        stickers=[], broll=[("C1460", 28.5, 35.9, 38.08)],
        sfx=[("jingle", 0.05), ("slide", 9.6), ("sparkle", 11.3), ("whoosh", 18.2), ("pop", 21.45), ("ding", 22.55),
             ("pop", 28.7), ("pop", 30.5), ("heart", 36.0)]),
}

# v3 extras: hook line, reaction bursts / tags, blinkit order notification, snowfall, star rating
EXTRA = {
    "pen": dict(hook=("Only writers will get this ✍️", 0.1, 2.6), notif=(22.1, 25.4),
        react=[("burst", "WAIT\nFOR IT 👀", 31.9, 33.5, "R"), ("burst", "NO CAP 🧢", 38.4, 39.35, "L")],
        sfx=[("pop", 31.9), ("pop", 38.4)],
        elems=[("🛍️", 0.6, 2.6, "L", "fly"), ("📲", 3.0, 4.7, "L", "rise"), ("📱", 4.9, 7.0, "L", "scroll"), ("🔍", 6.8, 8.8, "R", "fly"),
               ("🥰", 9.2, 11.0, "R", "rise"), ("📝", 11.0, 12.8, "L", "fly"), ("🛒", 13.0, 15.0, "R", "fly"), ("📦", 14.4, 16.2, "L", "rise"),
               ("🎁", 16.3, 18.0, "R", "rise")],
        particles=[("hearts", 18.0, 20.7)]),
    "santa": dict(hook=("Secret Santa sorted in 10 mins 🎁", 0.1, 2.6),
        react=[("burst", "GOSSIP\nALERT 👀", 4.8, 6.6, "R"), ("burst", "STAND-UP\nCOMEDIAN 🎤", 18.2, 20.2, "L"),
               ("burst", "OSCAR\nWORTHY 🏆", 29.2, 31.5, "R"), ("tag", "that's me 🙋‍♀️", 37.6, 39.1, "L"),
               ("burst", "TO BE\nCONTINUED…", 47.5, 49.52, "R")],
        elems=[("💼", 0.5, 2.4, "L", "fly"), ("👯", 2.2, 4.5, "R", "rise"), ("👀", 4.8, 6.6, "L", "jiggle"), ("🔍", 7.0, 9.3, "L", "fly"),
               ("📞", 10.2, 12.6, "R", "jiggle"), ("🏢", 13.0, 15.2, "L", "rise"), ("🎭", 16.2, 18.1, "L", "fly"), ("🎤", 18.3, 20.2, "R", "jiggle")],
        sfx=[("whoosh", 0.3), ("pop", 18.2), ("sparkle", 29.2), ("pop", 37.6), ("pop", 47.5)]),
    "hat": dict(hook=("A Santa cap with a twist ⭐", 0.1, 2.6), notif=(5.6, 8.4), snow=(0.0, 5.08), rating=(45.5, 48.5),
        react=[("burst", "STUCK 😩", 12.9, 14.9, "R"), ("burst", "PLOT\nTWIST 🤯", 21.0, 23.5, "L"), ("burst", "IT\nGLOWS!! ✨", 41.0, 43.25, "R")],
        elems=[("👗", 0.5, 2.6, "L", "fly"), ("🎀", 2.4, 4.9, "R", "rise"), ("📦", 6.0, 8.0, "R", "rise"), ("✂️", 8.2, 9.4, "L", "fly"),
               ("🥶", 9.6, 11.4, "R", "jiggle"), ("💪", 12.9, 14.9, "L", "jiggle"), ("🎄", 15.1, 17.3, "L", "rise"), ("🎅", 17.6, 19.8, "R", "fly")],
        particles=[("snow", 9.6, 11.4)],
        sfx=[("ding", 5.6), ("slide", 21.0), ("sparkle", 41.0), ("pop", 45.5)]),
    "tree": dict(hook=("Part 2: the office tree 🎄", 0.1, 2.6), snow=(0.0, 3.64),
        react=[("burst", "SO MUCH\nWORK 😓", 9.4, 11.05, "L"), ("burst", "TA-DA! 🎉", 11.1, 13.0, "R"), ("tag", "so cute 🥹", 36.0, 38.08, "L")],
        elems=[("📦", 0.8, 3.4, "R", "rise"), ("❓", 1.8, 3.6, "L", "jiggle"), ("✂️", 3.8, 5.5, "L", "fly"), ("🎁", 5.6, 7.8, "R", "rise"),
               ("⚡", 9.5, 11.0, "R", "jiggle"), ("🎄", 13.1, 15.4, "L", "rise"), ("🙌", 15.6, 17.6, "R", "rise"), ("⭐", 18.6, 21.0, "L", "fly")],
        particles=[("confetti", 11.1, 13.0)],
        sfx=[("whoosh", 0.3), ("pop", 11.1)]),
}
for _k, _e in EXTRA.items():
    REELS[_k]["sfx"] = REELS[_k]["sfx"] + _e.pop("sfx"); REELS[_k].update(_e)

SFX = {"whoosh": (lambda: ms.sfx_whoosh(0.5), -22), "pop": (ms.sfx_pop, -19), "sparkle": (ms.sfx_sparkle, -20),
       "heart": (cs.sfx_heart, -19), "jingle": (cs.sfx_jingle, -23), "twinkle": (cs.sfx_twinkle_hook, -20),
       "mwah": (cs.sfx_mwah, -17), "ding": (lambda: ms.sfx_ding(0.8), -22), "boing": (ms.sfx_boing, -19),
       "slide": (cs.sfx_slide_whistle, -21), "softpop": (ms.sfx_pop, -25), "softwhoosh": (lambda: ms.sfx_whoosh(0.35), -27)}


# ------------------------------------------------------------------ graphics (each piece its own transparent PNG)
def canvas(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def shadowed(img, blur=22, off=14, alpha=110):
    """img with a soft drop shadow, padded by 3*blur on every side."""
    pad = blur * 3
    out = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 255), (pad, pad + off), img.split()[3].point(lambda v: v * alpha // 255))
    out = Image.alpha_composite(out, sh.filter(ImageFilter.GaussianBlur(blur)))
    out.alpha_composite(img, (pad, pad))
    return out


def rounded(img, r):
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, img.width - 1, img.height - 1], r, fill=255)
    img = img.convert("RGBA"); img.putalpha(m); return img


def header_pngs(d, emoji, title, top=480):
    f = ImageFont.truetype(br.B, 122); pad_x, pad_y = 38, 22
    w1, h1, l1, t1 = br.tsize(f, "blink"); w2, *_ = br.tsize(f, "it"); bw = w1 + w2 + 2 * pad_x - 4; bh = h1 + 2 * pad_y
    em = br.emoji_img(emoji, 150); gap = 34; x0 = (W - (bw + gap + em.width)) // 2
    logo = canvas(); dr = ImageDraw.Draw(logo)
    dr.rounded_rectangle([x0, top, x0 + bw, top + bh], 18, fill=YEL)
    tx, ty = x0 + pad_x - l1, top + pad_y - t1
    dr.text((tx, ty), "blink", font=f, fill=(12, 12, 12, 255)); dr.text((tx + w1 + l1 - 4, ty), "it", font=f, fill=GRN)
    logo.alpha_composite(em, (x0 + bw + gap, top + (bh - em.height) // 2)); logo.save(d / "header_logo.png")
    ft = ImageFont.truetype(br.BI, 112); tw, th, tl, tt = br.tsize(ft, title)
    tx, ty = (W - tw) // 2 - tl, top + bh + 30 - tt
    sh = canvas(); ImageDraw.Draw(sh).text((tx, ty + 6), title, font=ft, fill=(0, 0, 0, 200))
    img = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), canvas())
    ImageDraw.Draw(img).text((tx, ty), title, font=ft, fill=(255, 255, 255, 255)); img.save(d / "header_title.png")
    return (0, top + bh / 2 - H / 2), (0, top + bh + 30 + th / 2 - H / 2)


def box_pngs(d, name, lines, center_y, size=118):
    """Red rounded box and its white text as two separate full-frame PNGs. Returns the box rect."""
    f = ImageFont.truetype(br.BI, size); sizes = [br.tsize(f, s) for s in lines]; lh = int(size * 1.12)
    bw = max(s[0] for s in sizes) + 130; bh = lh * len(lines) + 50; x0, y0 = (W - bw) // 2, center_y - bh // 2
    box = canvas(); ImageDraw.Draw(box).rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 26, fill=RED); box.save(d / f"{name}_box.png")
    txt = canvas(); dr = ImageDraw.Draw(txt)
    for i, (s, (w, h, l, t)) in enumerate(zip(lines, sizes)):
        dr.text(((W - w) // 2 - l, y0 + 25 + i * lh + (lh - h) // 2 - t), s, font=f, fill=(255, 255, 255, 255))
    txt.save(d / f"{name}_text.png")
    return x0, y0, x0 + bw, y0 + bh


def product_card(img_path, caption=None, kind="product", w=700):
    """Blinkit-style product tile (photo, '10 MINS' tag, green ADD button) or a polaroid photo with a caption."""
    ph = ImageOps.fit(Image.open(img_path).convert("RGB"), (w - 60, int((w - 60) * (0.86 if kind == "product" else 1.0))), Image.LANCZOS)
    if kind == "product":
        hgt = 30 + ph.height + 150
        card = Image.new("RGBA", (w, hgt), (0, 0, 0, 0)); dr = ImageDraw.Draw(card)
        dr.rounded_rectangle([0, 0, w - 1, hgt - 1], 44, fill=(255, 255, 255, 255))
        card.alpha_composite(rounded(ph, 30), (30, 30))
        y = 30 + ph.height + 38
        fb = ImageFont.truetype(br.B, 42); bw_, bh_ = 150, 78; bx, by = w - 30 - bw_, y - 4
        room = bx - 30 - 18; size = 76                       # product name, shrunk to fit beside ADD
        while size > 34 and br.tsize(ImageFont.truetype(br.B, size), caption or "")[0] > room: size -= 2
        ft = ImageFont.truetype(br.B, size); tw, th, tl, tt = br.tsize(ft, caption or "")
        dr.text((30 - tl, y + 35 - th / 2 - tt), caption or "", font=ft, fill=(20, 20, 20, 255))
        dr.rounded_rectangle([bx, by, bx + bw_, by + bh_], 20, fill=(247, 255, 249, 255), outline=GRN, width=6)
        aw, ah, al, at = br.tsize(fb, "ADD"); dr.text((bx + (bw_ - aw) / 2 - al, by + (bh_ - ah) / 2 - at), "ADD", font=fb, fill=GRN)
    else:
        hgt = 30 + ph.height + 170
        card = Image.new("RGBA", (w, hgt), (0, 0, 0, 0)); dr = ImageDraw.Draw(card)
        dr.rounded_rectangle([0, 0, w - 1, hgt - 1], 22, fill=(255, 255, 255, 255))
        card.alpha_composite(rounded(ph, 10), (30, 30))
        if caption:
            words = caption.split(); emo = words[-1] if not words[-1].isascii() else None
            text = " ".join(words[:-1]) if emo else caption
            ft = ImageFont.truetype(br.BI, 66); tw, th, tl, tt = br.tsize(ft, text); em = br.emoji_img(emo, 70) if emo else None
            tot = tw + (em.width + 16 if em else 0); x = (w - tot) / 2; yc = 30 + ph.height + 85
            dr.text((x - tl, yc - th / 2 - tt), text, font=ft, fill=(25, 25, 25, 255))
            if em: card.alpha_composite(em, (int(x + tw + 16), int(yc - em.height / 2)))
    return shadowed(card, 26, 16, 120)


def card_png(d, name, img, kind, caption, cx, cy, tilt, w=700):
    c = product_card(IMG / f"{img}.jpg", caption, kind, w).rotate(tilt, resample=Image.BICUBIC, expand=True)
    out = canvas(); out.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2))); out.save(d / f"{name}.png")


def badge_png(d, text, cy=3060):
    f = ImageFont.truetype(br.BI, 84); tw, th, tl, tt = br.tsize(f, text); bolt_w = 62
    pw, ph = tw + bolt_w + 30 + 120, 150; x0, y0 = (W - pw) // 2, cy - ph // 2
    pill = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); dr = ImageDraw.Draw(pill)
    dr.rounded_rectangle([0, 0, pw - 1, ph - 1], ph // 2, fill=YEL)
    bx, by = 60, 28   # black lightning bolt, 62 x 94
    dr.polygon([(bx + 40, by), (bx + 4, by + 54), (bx + 28, by + 54), (bx + 18, by + 94), (bx + 60, by + 36), (bx + 35, by + 36), (bx + 48, by)], fill=(15, 15, 15, 255))
    dr.text((60 + bolt_w + 30 - tl, (ph - th) / 2 - tt), text, font=f, fill=(15, 15, 15, 255))
    s = shadowed(pill, 18, 10, 110); out = canvas(); pad = (s.width - pw) // 2
    out.alpha_composite(s, (x0 - pad, y0 - pad)); out.save(d / "badge.png")
    return 0, cy - H / 2


def split_emoji(text):
    """'GOSSIP\nALERT 👀' -> (['GOSSIP', 'ALERT'], '👀')"""
    words = text.rsplit(" ", 1)
    if len(words) == 2 and ord(words[1][0]) >= 0x2600 and words[1] != "…": return words[0].split("\n"), words[1]
    return text.split("\n"), None


def text_block(lines, emoji, font, ink, em_size):
    """Rendered multi-line text, emoji after the last line; returns RGBA image."""
    lh = int(font.size * 1.08); sizes = [br.tsize(font, l) for l in lines]
    em = br.emoji_img(emoji, em_size) if emoji else None
    widths = [s[0] + (em.width + 18 if (em and i == len(lines) - 1) else 0) for i, s in enumerate(sizes)]
    img = Image.new("RGBA", (max(widths) + 10, lh * len(lines) + 10), (0, 0, 0, 0)); dr = ImageDraw.Draw(img)
    for i, (l, (w, h, lft, top)) in enumerate(zip(lines, sizes)):
        x = (img.width - widths[i]) / 2; y = i * lh + (lh - h) / 2
        dr.text((x - lft, y - top), l, font=font, fill=ink)
        if em and i == len(lines) - 1: img.alpha_composite(em, (int(x + w + 18), int(y + h / 2 - em.height / 2)))
    return img


def place(d, name, el, cx, cy, tilt=0):
    """Rotate + shadow an element, clamp it inside the frame, save full-frame PNG; returns its centre offset."""
    el = shadowed(el.rotate(tilt, resample=Image.BICUBIC, expand=True) if tilt else el, 18, 10, 110)
    cx = min(max(cx, el.width / 2 + 10), W - el.width / 2 - 10)
    out = canvas(); out.alpha_composite(el, (int(cx - el.width / 2), int(cy - el.height / 2))); out.save(d / f"{name}.png")
    return cx - W / 2, cy - H / 2


def reaction_png(d, name, style, text, side, cy=1330):
    import math
    lines, emo = split_emoji(text)
    if style == "burst":
        tb = text_block(lines, emo, ImageFont.truetype(br.BI, 86), (12, 12, 12, 255), 92)
        rx, ry = tb.width / 2 + 120, tb.height / 2 + 105; n = 22
        img = Image.new("RGBA", (int(2 * rx + 60), int(2 * ry + 60)), (0, 0, 0, 0)); dr = ImageDraw.Draw(img); c = (img.width / 2, img.height / 2)
        def star(k): return [(c[0] + (rx + k) * (1 if i % 2 == 0 else 0.86) * math.cos(math.pi * i / n),
                              c[1] + (ry + k) * (1 if i % 2 == 0 else 0.80) * math.sin(math.pi * i / n)) for i in range(2 * n)]
        dr.polygon(star(14), fill=(12, 12, 12, 255)); dr.polygon(star(0), fill=YEL)
        img.alpha_composite(tb, (int(c[0] - tb.width / 2), int(c[1] - tb.height / 2)))
    else:  # tag: white pill
        tb = text_block(lines, emo, ImageFont.truetype(br.BI, 78), (20, 20, 20, 255), 84)
        img = Image.new("RGBA", (tb.width + 110, tb.height + 60), (0, 0, 0, 0))
        ImageDraw.Draw(img).rounded_rectangle([0, 0, img.width - 1, img.height - 1], img.height // 2, fill=(255, 255, 255, 255))
        img.alpha_composite(tb, (55, 30))
    return place(d, name, img, 470 if side == "L" else 1690, cy, 7 if side == "L" else -7)


def hook_png(d, text, cy=2700):
    lines, emo = split_emoji(text)
    tb = text_block(lines, emo, ImageFont.truetype(br.BI, 96), (255, 255, 255, 255), 104)
    img = Image.new("RGBA", (tb.width + 120, tb.height + 70), (0, 0, 0, 0))
    ImageDraw.Draw(img).rounded_rectangle([0, 0, img.width - 1, img.height - 1], 34, fill=(15, 15, 15, 235))
    ImageDraw.Draw(img).rounded_rectangle([0, img.height - 16, img.width - 1, img.height - 1], 8, fill=YEL)
    img.alpha_composite(tb, (60, 28))
    return place(d, "hook", img, W / 2, cy)


def notif_png(d, cy=2760):
    w, h = 1860, 280; img = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dr = ImageDraw.Draw(img)
    dr.rounded_rectangle([0, 0, w - 1, h - 1], 64, fill=(250, 250, 250, 245))
    dr.rounded_rectangle([40, 50, 220, 230], 44, fill=YEL)                     # app icon
    fi = ImageFont.truetype(br.B, 54); iw, ih, il, it = br.tsize(fi, "blinkit")
    dr.text((130 - iw / 2 - il, 140 - ih / 2 - it), "blink", font=fi, fill=(12, 12, 12, 255))
    bw, *_ = br.tsize(fi, "blink"); dr.text((130 - iw / 2 - il + bw - 2, 140 - ih / 2 - it), "it", font=fi, fill=GRN)
    ft = ImageFont.truetype(br.B, 60); dr.text((260, 50), "blinkit", font=ft, fill=(20, 20, 20, 255))
    fn = ImageFont.truetype(br.B, 46); nw, *_ = br.tsize(fn, "now"); dr.text((w - 60 - nw, 60), "now", font=fn, fill=(140, 140, 140, 255))
    tb = text_block(["Your order has arrived!"], "🛵", ImageFont.truetype(br.B, 62), (40, 40, 40, 255), 70)
    img.alpha_composite(tb, (255, 140))
    return place(d, "notif", img, W / 2, cy)


def rating_png(d, cy=2720):
    import math
    ft = ImageFont.truetype(br.BI, 84); tw, th, tl, tt = br.tsize(ft, "Worth it!")
    sw = 5 * 120; w, h = sw + tw + 190, 190
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dr = ImageDraw.Draw(img)
    dr.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=(255, 255, 255, 255))
    for k in range(5):
        cx, cy0, R, r = 95 + k * 120, h / 2, 52, 22
        pts = [(cx + (R if i % 2 == 0 else r) * math.cos(-math.pi / 2 + math.pi * i / 5), cy0 + (R if i % 2 == 0 else r) * math.sin(-math.pi / 2 + math.pi * i / 5)) for i in range(10)]
        dr.polygon(pts, fill=YEL, outline=(200, 140, 0, 255))
    dr.text((60 + sw + 20 - tl, h / 2 - th / 2 - tt), "Worth it!", font=ft, fill=(15, 15, 15, 255))
    return place(d, "rating", img, W / 2, cy)


def snow_png(d, seed=7):
    import math, random
    rnd = random.Random(seed); img = canvas(); dr = ImageDraw.Draw(img)
    for _ in range(140):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.choice([5, 7, 9, 12, 15])
        dr.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, rnd.choice([150, 190, 230])))
    for _ in range(18):                                   # a few drawn snowflakes
        x, y, R = rnd.uniform(60, W - 60), rnd.uniform(0, H), rnd.uniform(26, 44)
        for k in range(6):
            a = math.pi * k / 3; dr.line([x, y, x + R * math.cos(a), y + R * math.sin(a)], fill=(255, 255, 255, 220), width=6)
    img.filter(ImageFilter.GaussianBlur(1.2)).save(d / "snow.png")


ELEM_POS = {"L": (330, 1640), "R": (1830, 1640)}


def elem_png(d, name, emoji, side, size=330):
    em = br.emoji_img(emoji, size)
    return place(d, name, em, *ELEM_POS[side], -8 if side == "R" else 8)


def elem_keys(d, style, side):
    """Motion for an emoji element: fly (in from its side), rise (up from below), jiggle (ringing shake), scroll (phone bob)."""
    sg = -1 if side == "L" else 1
    if style == "fly":
        ins = [(0, 60, 650 * sg, -120, 0), (4, 112, -40 * sg, 8, 100), (7, 96, 10 * sg, 0, 100), (9, 100, 0, 0, 100)]
    elif style == "rise":
        ins = [(0, 40, 0, 320, 0), (4, 116, 0, -24, 100), (7, 95, 0, 8, 100), (9, 100, 0, 0, 100)]
    else:
        ins = [(0, 50, 0, 0, 0), (3, 112, 0, 0, 100), (6, 100, 0, 0, 100)]
    t, keys, k = ins[-1][0], list(ins), 0
    while t + 6 < d - 6:                      # keep it alive while on screen
        t += 3 if style == "jiggle" else 6 if style == "scroll" else 12; k += 1
        if style == "jiggle":   keys.append((t, 100 + (k % 2) * 3, (22 if k % 2 else -22) if (k // 4) % 2 == 0 else 0, 0, 100))
        elif style == "scroll": keys.append((t, 100, 0, -30 if k % 2 else 18, 100))
        else:                   keys.append((t, 103 if k % 2 else 100, 0, -18 if k % 2 else 10, 100))
    keys = [kk for kk in keys if kk[0] < d - 4]
    return keys + [(d - 3, 112, 0, -12, 85), (d, 30, 0, -40, 0)]


def particles_png(d, name, kind, seed=3):
    import math, random
    rnd = random.Random(seed); img = canvas(); dr = ImageDraw.Draw(img)
    if kind == "snow": snow_png(d, seed); (d / "snow.png").rename(d / f"{name}.png"); return
    if kind == "confetti":
        cols = [YEL, GRN, RED, (255, 255, 255, 255), (60, 140, 255, 255)]
        for _ in range(130):
            x, y, w_, h_ = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(18, 34), rnd.uniform(36, 64)
            piece = Image.new("RGBA", (int(w_), int(h_)), rnd.choice(cols)).rotate(rnd.uniform(0, 180), expand=True)
            img.alpha_composite(piece, (int(x), int(y)))
    else:  # hearts
        for _ in range(26):
            em = br.emoji_img(rnd.choice(["💗", "💖", "💕"]), rnd.choice([90, 120, 150]))
            img.alpha_composite(em, (int(rnd.uniform(40, W - 200)), int(rnd.uniform(200, H - 200))))
    img.save(d / f"{name}.png")


def sticker_png(d, name, emoji, cx, cy, size):
    img = canvas(); em = br.emoji_img(emoji, size).rotate(-8, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(em, (int(cx - em.width / 2), int(cy - em.height / 2))); img.save(d / f"{name}.png")


# ------------------------------------------------------------------ animation xml
def anim_filters(keys, ox, oy):
    """keys: [(frame, scale, dx, dy, opacity)]; (ox, oy) = element centre offset from frame centre in px.
    Scales around the element's own centre. Returns Basic Motion + Opacity filters."""
    def c(k): return ((ox * (1 - k[1] / 100) + k[2]) / H, (oy * (1 - k[1] / 100) + k[3]) / H)
    sc = "".join(f"<keyframe><when>{k[0]}</when><value>{k[1]:.2f}</value></keyframe>" for k in keys)
    ce = "".join(f"<keyframe><when>{k[0]}</when><value><horiz>{c(k)[0]:.6f}</horiz><vert>{c(k)[1]:.6f}</vert></value></keyframe>" for k in keys)
    op = "".join(f"<keyframe><when>{k[0]}</when><value>{k[4]:.1f}</value></keyframe>" for k in keys)
    k0 = keys[0]
    return (f'<filter><effect><name>Basic Motion</name><effectid>basic</effectid><effectcategory>motion</effectcategory><effecttype>motion</effecttype>'
            f'<mediatype>video</mediatype><parameter authoringApp="PremierePro"><parameterid>scale</parameterid><name>Scale</name><valuemin>0</valuemin>'
            f'<valuemax>1000</valuemax><value>{k0[1]:.2f}</value>{sc}</parameter><parameter authoringApp="PremierePro"><parameterid>center</parameterid>'
            f'<name>Center</name><value><horiz>{c(k0)[0]:.6f}</horiz><vert>{c(k0)[1]:.6f}</vert></value>{ce}</parameter></effect></filter>'
            f'<filter><effect><name>Opacity</name><effectid>opacity</effectid><effectcategory>motion</effectcategory><effecttype>motion</effecttype>'
            f'<mediatype>video</mediatype><parameter authoringApp="PremierePro"><parameterid>opacity</parameterid><name>opacity</name><valuemin>0</valuemin>'
            f'<valuemax>100</valuemax><value>{k0[4]:.1f}</value>{op}</parameter></effect></filter>')


def pop_keys(d, style="pop", side=1):
    """Eased in/out keyframes for a d-frame element. pop: springy scale; slide: in from the right with overshoot; drop: from above."""
    if style == "pop":
        ins = [(0, 60, 0, 0, 0), (2, 92, 0, 0, 90), (4, 108, 0, 0, 100), (6, 98, 0, 0, 100), (8, 101, 0, 0, 100), (10, 100, 0, 0, 100)]
        outs = [(d - 3, 104, 0, 0, 70), (d, 86, 0, 0, 0)]; hold = 103
    elif style == "slide":
        ins = [(0, 92, 520 * side, 0, 0), (3, 98, 120 * side, 0, 90), (5, 102, -26 * side, 0, 100), (7, 100, 8 * side, 0, 100), (9, 100, 0, 0, 100)]
        outs = [(d - 3, 103, 60 * side, 0, 60), (d, 100, 420 * side, 0, 0)]; hold = 103
    else:  # drop
        ins = [(0, 90, 0, -90, 0), (3, 104, 0, 10, 100), (5, 99, 0, -4, 100), (7, 100, 0, 0, 100)]
        outs = [(d - 3, 100, 0, 0, 60), (d, 100, 0, -60, 0)]; hold = 100
    hold_end = max(ins[-1][0] + 1, d - 5)
    return [k for k in ins if k[0] < hold_end] + [(hold_end, hold, 0, 0, 100)] + outs


def motion_filter(pts, base):
    """V1 zoom: pts [(sec_into_clip, scale, dx_px, dy_px)] -> Basic Motion with keyframes at SOURCE frames."""
    def param(pid, name, fmt):
        kf = "".join(f"<keyframe><when>{base + fr(p[0])}</when>{fmt(p)}</keyframe>" for p in pts)
        return f'<parameter authoringApp="PremierePro"><parameterid>{pid}</parameterid><name>{name}</name>{fmt(pts[0])}{kf}</parameter>'
    sc = param("scale", "Scale", lambda p: f"<value>{p[1]:.2f}</value>")
    ce = param("center", "Center", lambda p: f"<value><horiz>{p[2] / H:.6f}</horiz><vert>{p[3] / H:.6f}</vert></value>")
    return ET.fromstring(f"<filter><effect><name>Basic Motion</name><effectid>basic</effectid><effectcategory>motion</effectcategory>"
                         f"<effecttype>motion</effecttype><mediatype>video</mediatype>{sc}{ce}</effect></filter>")


def still(uid, path, a, b, keys=None, o=(0, 0)):
    s, e = fr(a), fr(b); d = e - s
    fx = anim_filters(keys(d) if callable(keys) else keys, *o) if keys else ""
    return ET.fromstring(f'<clipitem id="{uid}"><name>{path.name}</name><enabled>TRUE</enabled><duration>{d}</duration>{RATE}'
                         f'<start>{s}</start><end>{e}</end><in>0</in><out>{d}</out><file id="{uid}-f"><name>{path.name}</name>'
                         f'<pathurl>{url(path)}</pathurl>{RATE}<duration>{d}</duration><media><video><samplecharacteristics>'
                         f'<width>{W}</width><height>{H}</height></samplecharacteristics></video></media></file>{fx}</clipitem>')


def wav_clip(uid, path, a, nframes, name=None):
    s = fr(a)
    return ET.fromstring(f'<clipitem id="{uid}"><name>{name or path.name}</name><enabled>TRUE</enabled><duration>{nframes}</duration>{RATE}'
                         f'<start>{s}</start><end>{s + nframes}</end><in>0</in><out>{nframes}</out><file id="{uid}-f"><name>{path.name}</name>'
                         f'<pathurl>{url(path)}</pathurl>{RATE}<duration>{nframes}</duration><media><audio><samplecharacteristics><depth>16</depth>'
                         f'<samplerate>48000</samplerate></samplecharacteristics><channelcount>1</channelcount></audio></media></file>'
                         f'<sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack></clipitem>')


def broll_clip(uid, cid, src_in, a, b):
    s, e = fr(a), fr(b); i = fr(src_in); p = Path(SRC) / f"{cid}.MP4"
    dur = int(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                   capture_output=True, text=True).stdout) * FPS)
    mo = (f'<filter><effect><name>Basic Motion</name><effectid>basic</effectid><effectcategory>motion</effectcategory><effecttype>motion</effecttype>'
          f'<mediatype>video</mediatype><parameter authoringApp="PremierePro"><parameterid>scale</parameterid><name>Scale</name><value>104</value>'
          f'<keyframe><when>{i}</when><value>104</value></keyframe><keyframe><when>{i + e - s}</when><value>114</value></keyframe></parameter></effect></filter>')
    return ET.fromstring(f'<clipitem id="{uid}"><name>{cid}.MP4 (B-roll)</name><enabled>TRUE</enabled><duration>{dur}</duration>{RATE}'
                         f'<start>{s}</start><end>{e}</end><in>{i}</in><out>{i + e - s}</out><file id="{uid}-f"><name>{cid}.MP4</name>'
                         f'<pathurl>{url(p)}</pathurl>{RATE}<duration>{dur}</duration><media><video><samplecharacteristics><width>3840</width>'
                         f'<height>2160</height></samplecharacteristics></video></media></file>{mo}</clipitem>')


def new_track(items):
    t = ET.Element("track")
    for it in items: t.append(it)
    ET.SubElement(t, "enabled").text = "TRUE"; ET.SubElement(t, "locked").text = "FALSE"
    return t


# ------------------------------------------------------------------ audio
def pcm(path, offset=0.0, dur=None):
    cmd = [FF, "-v", "error", "-ss", f"{offset}", "-i", str(path)] + (["-t", f"{dur}"] if dur else []) + ["-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).astype(np.float64)


_pcm = {}
def voice_pcm(cid):
    if cid not in _pcm: _pcm[cid] = pcm(HERE / "videos" / cid / "voice_clean.wav")
    return _pcm[cid]


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())


def rms_db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)


def duck_env(voice, depth_db=-7.0):
    hop = int(0.01 * SR); n = len(voice) // hop
    lv = 20 * np.log10(np.sqrt((voice[: n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    on = (lv > -40).astype(float); g = np.empty(n); s = 0.0
    for i in range(n):                                       # ~60 ms attack, ~400 ms release
        a = 0.15 if on[i] > s else 0.025; s += a * (on[i] - s); g[i] = s
    return np.interp(np.arange(len(voice)), np.arange(n) * hop, 10 ** (depth_db * g / 20))


# ------------------------------------------------------------------ main
def finish(key):
    cfg = REELS[key]; out = HERE / "finals_v4" / key; out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("*"): f.unlink()
    root = ET.parse(HERE / f"USER_{key}.xml").getroot(); seq = root.find(".//sequence")
    T = int(seq.findtext("duration")) / FPS
    vtracks = seq.find("media/video").findall("track"); atracks = seq.find("media/audio").findall("track")
    v1 = vtracks[0].findall("clipitem")
    print(f"== {key}: '{seq.findtext('name')}'  {T:.2f}s  {len(v1)} clips")

    # --- V1: face-centred zoom + constant gentle drift (alternating push-in / pull-out)
    for i, c in enumerate(v1):
        cid = c.findtext("name").split(".")[0]; a, b = int(c.findtext("in")) / FPS, int(c.findtext("out")) / FPS; dur = b - a
        zp = sorted(cfg["zoom"].get(i, [(0, 100)]))
        if zp[0][0] > 0: zp.insert(0, (0, zp[0][1]))
        if zp[-1][0] < dur - 0.04: zp.append((dur, zp[-1][1]))
        drift = 6.0 if dur > 2.5 else 4.0
        fc = br.faces(f"{SRC}/{cid}.MP4", [a + dur * k for k in (0.2, 0.5, 0.8)], HERE / "videos" / cid / "faces")
        fm = br.framing(fc, zp, 136, 2.0 if key in ("hat", "tree") else 0.95)
        # drift added AFTER centring: a bigger scale at the same centre only adds coverage, so no edges ever show
        dz = lambda t: drift * t / dur if i % 2 == 0 else drift * (1 - t / dur)
        pts = [(t, s_ + dz(t), dx, dy) for (t, _), (s_, dx, dy) in zip(zp, fm)]
        for old in c.findall("filter"):
            if old.findtext("effect/effectid") == "basic": c.remove(old)
        c.append(motion_filter(pts, int(c.findtext("in"))))
        print(f"   V1 {i}: {cid} {a:6.2f}-{b:6.2f} " + " ".join(f"{s_:.0f}" for _, s_, _, _ in pts))

    # --- raw camera audio -> clean, centred mono voice (cut every tie to the stereo camera master clip)
    for cid in cfg.get("fix_raw", ()):
        voice_file = HERE / "videos" / cid / "voice_clean.wav"; drop, fixed, first = set(), set(), True
        for ti, t in enumerate(atracks):
            for c in list(t.findall("clipitem")):
                if not (c.findtext("name") or "").startswith(cid): continue
                if ti == 0:
                    fixed.add(c.get("id")); c.find("name").text = f"{cid} clean voice"
                    for tag in ("masterclipid", "link", "file", "sourcetrack", "logginginfo", "colorinfo"):
                        for e in c.findall(tag): c.remove(e)
                    body = (f'<file id="clean-{cid}"><name>{voice_file.name}</name><pathurl>{url(voice_file)}</pathurl>{RATE}'
                            f'<duration>{fr(len(voice_pcm(cid)) / SR)}</duration><media><audio><samplecharacteristics><depth>16</depth>'
                            f'<samplerate>48000</samplerate></samplecharacteristics><channelcount>1</channelcount></audio></media></file>') if first \
                        else f'<file id="clean-{cid}"/>'
                    first = False
                    c.insert(list(c).index(c.find("out")) + 1, ET.fromstring(body))
                    c.append(ET.fromstring("<sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack>"))
                else:
                    drop.add(c.get("id")); t.remove(c)
        gone = drop | fixed
        for c in root.iter("clipitem"):
            for l in c.findall("link"):
                if l.findtext("linkclipref") in gone: c.remove(l)
        print(f"   A1: {cid} -> centred mono clean voice ({len(fixed)} clips), {len(drop)} raw camera channel clips removed")

    # --- voice timeline (for ducking + level check)
    voice = np.zeros(int(T * SR) + SR)
    for c in atracks[0].findall("clipitem"):
        cid = c.findtext("name").split()[0].split(".")[0]
        s, i, o = int(c.findtext("start")), int(c.findtext("in")), int(c.findtext("out"))
        seg = voice_pcm(cid)[int(i / FPS * SR): int(o / FPS * SR)]
        voice[int(s / FPS * SR): int(s / FPS * SR) + len(seg)] += seg
    voice = voice[: int(T * SR)]

    # --- music: upbeat Pixabay track, level-matched, ducked under speech, faded
    name, off = cfg["music"]; m = pcm(MUS / f"{name}.mp3", off, T + 0.1)[: len(voice)]
    m = np.pad(m, (0, len(voice) - len(m)))
    m = m / (np.sqrt((m ** 2).mean()) + 1e-9) * 10 ** (-22 / 20)
    n_in, n_out = int(0.25 * SR), int(1.4 * SR)
    m[:n_in] *= np.linspace(0, 1, n_in); m[-n_out:] *= np.linspace(1, 0, n_out) ** 1.5
    m = np.clip(m * duck_env(voice), -0.6, 0.6)
    write_wav(out / f"music_{name}.wav", m)

    # --- sfx
    sfx_items, lanes, mix_sfx = [], [[] for _ in range(6)], np.zeros_like(voice)
    for emoji, a, b, side, style in cfg.get("elems", []):   # soft sound under each element
        cfg["sfx"] = cfg["sfx"] + [("softwhoosh" if style == "fly" else "softpop", a)]
    for n, (sname, t) in enumerate(cfg["sfx"]):
        fn, peak = SFX[sname]; x = ms.norm(fn(), peak); p = out / f"sfx_{n:02d}_{sname}.wav"; write_wav(p, x)
        nfr = int(np.ceil(len(x) / SR * FPS)); s, e = fr(t), fr(t) + nfr
        lane = next(k for k, ln in enumerate(lanes) if all(e <= a or s >= b for a, b in ln)); lanes[lane].append((s, e))
        sfx_items.append((lane, wav_clip(f"fin-sfx-{n}", p, t, nfr, f"SFX {sname}")))
        i0 = int(t * SR); mix_sfx[i0: i0 + len(x)] += x[: len(mix_sfx) - i0]

    # --- graphics, each on its own track, each animated
    o_logo, o_title = header_pngs(out, cfg["emoji"], cfg["title"])
    hl = still("fin-hlogo", out / "header_logo.png", 0, T, [(0, 70, 0, -40, 0), (3, 106, 0, 4, 100), (5, 98, 0, 0, 100), (7, 100, 0, 0, 100)], o_logo)
    ht = still("fin-htitle", out / "header_title.png", 0, T, [(0, 100, 0, 30, 0), (3, 100, 0, 30, 0), (7, 100, 0, -4, 100), (9, 100, 0, 0, 100)], o_title)
    allboxes = list(cfg["boxes"])
    if cfg.get("cta"): allboxes.append((["Comment", "“Link”"], cfg["cta"], T, 2780))
    boxes, texts, rects = [], [], []
    for n, (lines, a, b, y) in enumerate(allboxes):
        x0, y0, x1, y1 = box_pngs(out, f"popup{n}", lines, y); rects.append((a, (x0, y0, x1, y1)))
        o = ((x0 + x1) / 2 - W / 2, (y0 + y1) / 2 - H / 2)
        boxes.append(still(f"fin-box{n}", out / f"popup{n}_box.png", a, b, lambda d: pop_keys(d, "pop"), o))
        texts.append(still(f"fin-txt{n}", out / f"popup{n}_text.png", a + 0.08, b, lambda d: pop_keys(d, "pop"), o))
    cards = []
    for n, (img, a, b, kind, cap, slot) in enumerate(cfg["cards"]):
        cx, cy, tilt, cw = {"L": (560, 2060, 4, 600), "R": (1600, 2060, -4, 600), "S": (1600, 2090, -5, 700)}[slot]
        if kind == "photo": cy = 2160
        card_png(out, f"card{n}_{img}", img, kind, cap, cx, cy, tilt, cw)
        side = -1 if slot == "L" else 1
        cards.append((slot, still(f"fin-card{n}", out / f"card{n}_{img}.png", a, b, lambda d, side=side: pop_keys(d, "slide", side), (cx - W / 2, cy - H / 2))))
    badge = []
    if cfg.get("badge"):
        text, a, b = cfg["badge"]; o = badge_png(out, text)
        badge.append(still("fin-badge", out / "badge.png", a, b, lambda d: pop_keys(d, "drop"), o))
    stick = []
    for n, (e, a, b, pos, size) in enumerate(cfg["stickers"]):
        if pos is None:
            x0, y0, x1, y1 = next(r for a2, r in rects if abs(a2 - a) < 0.05)
            pos = (min(W - size / 2 - 40, x1 + size / 2 - 30), y0 - size / 2 + 20)
        sticker_png(out, f"sticker{n}", e, *pos, size)
        stick.append(still(f"fin-stk{n}", out / f"sticker{n}.png", a, b, lambda d: pop_keys(d, "pop"), (pos[0] - W / 2, pos[1] - H / 2)))
    broll = [broll_clip(f"fin-broll{n}", cid, si, a, b) for n, (cid, si, a, b) in enumerate(cfg["broll"])]
    reacts = []
    for n, (style, text, a, b, side) in enumerate(cfg.get("react", [])):
        o = reaction_png(out, f"react{n}", style, text, side)
        reacts.append(still(f"fin-react{n}", out / f"react{n}.png", a, b, lambda d: pop_keys(d, "pop"), o))
    hook = []
    if cfg.get("hook"):
        text, a, b = cfg["hook"]; o = hook_png(out, text)
        hook.append(still("fin-hook", out / "hook.png", a, b, lambda d: pop_keys(d, "pop"), o))
    notif = []
    if cfg.get("notif"):
        a, b = cfg["notif"]; o = notif_png(out)
        notif.append(still("fin-notif", out / "notif.png", a, b, lambda d: pop_keys(d, "drop"), o))
    rating = []
    if cfg.get("rating"):
        a, b = cfg["rating"]; o = rating_png(out)
        rating.append(still("fin-rating", out / "rating.png", a, b, lambda d: pop_keys(d, "pop"), o))
    elems = {"L": [], "R": []}
    for n, (emoji, a, b, side, style) in enumerate(cfg.get("elems", [])):
        o = elem_png(out, f"elem{n}", emoji, side)
        elems[side].append(still(f"fin-elem{n}", out / f"elem{n}.png", a, b, lambda d, st=style, sd=side: elem_keys(d, st, sd), o))
    snow = []
    for n, (kind, a, b) in enumerate(cfg.get("particles", [])):
        particles_png(out, f"particles{n}", kind, seed=n + 11)
        dy = (260, -260) if kind == "hearts" else (-260, 250)
        snow.append(still(f"fin-part{n}", out / f"particles{n}.png", a, b, lambda d, dy=dy: [(0, 100, 0, dy[0], 0), (6, 100, 0, dy[0] * 0.8, 90),
                          (max(7, d - 6), 100, 0, dy[1] * 0.8, 90), (d, 100, 0, dy[1], 0)]))
    if cfg.get("snow"):
        a, b = cfg["snow"]; snow_png(out)
        snow.append(still("fin-snow", out / "snow.png", a, b, lambda d: [(0, 100, 0, -260, 0), (8, 100, 0, -215, 85), (max(9, d - 8), 100, 0, 200, 85), (d, 100, 0, 250, 0)]))

    vmedia = seq.find("media/video")
    for t in vtracks[1:]: vmedia.remove(t)
    for items in (broll, snow, [hl], [ht], [c for sl, c in cards if sl == "L"], [c for sl, c in cards if sl != "L"], boxes, texts,
                  badge, stick, elems["L"], elems["R"], reacts, hook, notif, rating): vmedia.append(new_track(items))
    amedia = seq.find("media/audio")
    for t in atracks[1:]: amedia.remove(t)
    nfr = int(np.ceil(T * FPS))
    amedia.append(new_track([wav_clip("fin-music", out / f"music_{name}.wav", 0, nfr, f"Music - {name} (Pixabay)")]))
    for ln in range(6):
        if any(l == ln for l, _ in sfx_items): amedia.append(new_track([c for l, c in sfx_items if l == ln]))

    seq.find("name").text = "TEMP " + seq.findtext("name")
    (HERE / f"FINAL_{key}.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n' + ET.tostring(root, encoding="unicode"))

    mix = voice + m + mix_sfx; write_wav(out / "mixdown_check.wav", mix)
    r = subprocess.run([FF, "-hide_banner", "-i", str(out / "mixdown_check.wav"), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = r.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0].strip(); pk = r.split("True peak:")[1].split("Peak:")[1].split("dBFS")[0].strip()
    sp = np.abs(voice) > 0.02
    print(f"   music {name}: under speech {rms_db(m[sp]):.1f} dB, in gaps {rms_db(m[~sp]):.1f} dB (voice {rms_db(voice[sp]):.1f})")
    print(f"   mix {I} LUFS, true peak {pk} dB | {len(boxes)} boxes, {len(cards)} cards, {len(badge)} badge, {len(stick)} stickers, "
          f"{len(broll)} b-roll, {len(sfx_items)} sfx -> FINAL_{key}.xml")


if __name__ == "__main__":
    for k in sys.argv[1:] or REELS: finish(k)
