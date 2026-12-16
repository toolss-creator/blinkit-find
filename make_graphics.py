"""Renders transparent 2160x3840 overlay PNGs (header, price box, CTA) for the first (avocado) reel."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 2160, 3840
OUT = Path(__file__).resolve().parent / "graphics"
OUT.mkdir(exist_ok=True)
FONTS = Path.home() / "Library/Fonts"
BI = str(FONTS / "Poppins-ExtraBoldItalic.ttf")
B = str(FONTS / "Poppins-ExtraBold.ttf")
EMOJI = "/System/Library/Fonts/Apple Color Emoji.ttc"
RED, WHITE = (225, 6, 0, 255), (255, 255, 255, 255)


def canvas():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def text_size(font, s):
    l, t, r, b = font.getbbox(s)
    return r - l, b - t, l, t


def header(word="Cutest", emoji="🥑", top=480):
    img = canvas()
    d = ImageDraw.Draw(img)
    # blinkit wordmark box
    f = ImageFont.truetype(B, 122)
    w1, h1, l1, t1 = text_size(f, "blink")
    w2, _, _, _ = text_size(f, "it")
    pad_x, pad_y = 38, 22
    box_w, box_h = w1 + w2 + 2 * pad_x - 4, h1 + 2 * pad_y
    em = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
    ImageDraw.Draw(em).text((0, 0), emoji, font=ImageFont.truetype(EMOJI, 160), embedded_color=True)
    em = em.crop(em.getbbox()).resize((150, 150), Image.LANCZOS)
    gap = 34
    row_w = box_w + gap + em.width
    x0 = (W - row_w) // 2
    d.rectangle([x0, top, x0 + box_w, top + box_h], fill=(248, 203, 70, 255))
    tx, ty = x0 + pad_x - l1, top + pad_y - t1
    d.text((tx, ty), "blink", font=f, fill=(12, 12, 12, 255))
    d.text((tx + w1 + l1 - 4, ty), "it", font=f, fill=(12, 131, 31, 255))
    img.alpha_composite(em, (x0 + box_w + gap, top + (box_h - em.height) // 2))
    # title with soft shadow
    ft = ImageFont.truetype(BI, 112)
    title = f"{word} Thing Ever"
    tw, th, tl, tt = text_size(ft, title)
    tx, ty = (W - tw) // 2 - tl, top + box_h + 30 - tt
    sh = canvas()
    ImageDraw.Draw(sh).text((tx, ty + 6), title, font=ft, fill=(0, 0, 0, 200))
    img = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), img)
    ImageDraw.Draw(img).text((tx, ty), title, font=ft, fill=WHITE)
    img.save(OUT / "header.png")


def red_box(lines, size, center_y, name):
    img = canvas()
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(BI, size)
    sizes = [text_size(f, s) for s in lines]
    lh = int(size * 1.12)
    bw = max(s[0] for s in sizes) + 2 * 60
    bh = lh * len(lines) + 2 * 22
    x0, y0 = (W - bw) // 2, center_y - bh // 2
    d.rectangle([x0, y0, x0 + bw, y0 + bh], fill=RED)
    for i, (s, (w, h, l, t)) in enumerate(zip(lines, sizes)):
        d.text(((W - w) // 2 - l, y0 + 22 + i * lh + (lh - h) // 2 - t), s, font=f, fill=WHITE)
    img.save(OUT / f"{name}.png")


if __name__ == "__main__":
    header()
    red_box(["Under Rs 150"], 118, 2520, "price")
    red_box(["Comment", "“Link”"], 124, 2560, "cta")
    print("rendered:", sorted(p.name for p in OUT.glob("*.png")))
