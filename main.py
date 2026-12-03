#!/usr/bin/env python3
"""The World in One Image - a newspaper front page for 3 December 2026.

Draws a 1024x1024 front page summing up the day's world news and
writes it to /output/entry.png (and, when the repository is writable,
to assets/entry.png next to this file). No network, no randomness, no
clock: the same run always produces the same bytes.

Headlines verified for 3 December 2026: Kim Jong Un's first state
visit to China; Warren Buffett dies at 96; a reported Chinese
space-weapon test; a UN finding on Lebanon; 224 migrants dead off
Mauritania; a magnitude 7.5 quake off Alaska; Russian strikes on Kyiv
kill 24; India's Lok Sabha passes a delimitation bill. Also in the
news: Estonia closes its border with Russia; an EU force boards a
suspected Russian shadow-fleet ship in the Arabian Sea; South Africa
probes funeral-parlour fraud after 122 bodies are found in Cape Town.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 230)
INK = (26, 26, 26)
NAVY = (22, 35, 63)
GOLD = (201, 162, 39)
GRAY = (85, 85, 85)
GLOBE = (43, 74, 115)
GLOBE_LINE = (125, 156, 196)
WHITE = (255, 255, 255)

SERIF_BOLD = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
CJK_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
CJK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"


def load(path, size, index=0):
    try:
        return ImageFont.truetype(path, size, index=index)
    except OSError:
        return ImageFont.load_default()


def font_bold(size):
    return load(CJK_BOLD, size, index=2)


def font_text(size):
    return load(CJK, size, index=2)


def font_serif(size):
    return load(SERIF_BOLD, size)


def font_sans(size):
    return load(SANS, size)


def wrap(text, fnt, max_w):
    """Wrap text to lines that fit max_w pixels (works for CJK)."""
    lines, cur = [], ""
    for ch in text:
        if fnt.getlength(cur + ch) <= max_w:
            cur += ch
        else:
            if cur:
                lines.append(cur)
            cur = ch
    if cur:
        lines.append(cur)
    return lines


def centered(draw, cx, y, text, fnt, fill):
    draw.text((cx - draw.textlength(text, font=fnt) / 2, y),
              text, font=fnt, fill=fill)


def draw_globe(img, box):
    """Stylised globe with an orbit ring, drawn inside box."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    globe = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    cx, cy, r = w // 2, h // 2, 84
    ld.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GLOBE + (255,))
    ld.polygon([(cx - 68, cy - 42), (cx - 28, cy - 58), (cx - 2, cy - 30),
                (cx - 34, cy - 6), (cx - 66, cy - 12)], fill=GOLD + (255,))
    ld.polygon([(cx + 14, cy + 4), (cx + 54, cy - 12), (cx + 70, cy + 24),
                (cx + 34, cy + 46), (cx + 10, cy + 30)], fill=GOLD + (255,))
    ld.polygon([(cx - 22, cy + 44), (cx + 6, cy + 58), (cx - 6, cy + 76),
                (cx - 32, cy + 64)], fill=GOLD + (255,))
    ld.ellipse([cx - r, cy - 40, cx + r, cy + 40],
               outline=GLOBE_LINE + (255,), width=2)
    ld.ellipse([cx - 40, cy - r, cx + 40, cy + r],
               outline=GLOBE_LINE + (255,), width=2)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    globe.paste(layer, (0, 0), mask)
    gd = ImageDraw.Draw(globe)
    gd.ellipse([cx - 118, cy - 34, cx + 118, cy + 34],
               outline=GOLD + (255,), width=3)
    gd.ellipse([cx + 104, cy - 42, cx + 118, cy - 28], fill=GOLD + (255,))
    for sx, sy in ((30, 30), (w - 34, 44), (44, h - 36), (w - 46, h - 30)):
        gd.polygon([(sx, sy - 7), (sx + 2, sy - 2), (sx + 7, sy),
                    (sx + 2, sy + 2), (sx, sy + 7), (sx - 2, sy + 2),
                    (sx - 7, sy), (sx - 2, sy - 2)], fill=GOLD + (255,))
    img.paste(globe, (x0, y0), globe)


LEAD_HEAD = ["金正恩首次", "国访中国"]
LEAD_DECK = ["习近平在北京会见金正恩，", "双方承诺深化经济与外交合作。"]

STORIES = [
    ("商业", "巴菲特逝世 96 岁", "“股神”辞世，享年 96 岁，各界致哀。"),
    ("太空", "中国新型太空武器", "五角大楼称中方已进行试验，路透社报道。"),
    ("中东", "联合国称以色列或在黎巴嫩犯战争罪", "联合国调查称以方行为或构成战争罪。"),
    ("非洲", "毛里塔尼亚沉船 224 人遇难", "船只倾覆，至少 224 名移民遇难。"),
    ("灾害", "阿拉斯加 7.5 级地震", "阿留申群岛附近海域强震，已发海啸预警。"),
    ("欧洲", "基辅遭袭 24 死", "俄军空袭基辅致 24 死，多国使馆受损。"),
    ("亚洲", "印度人民院通过选区重划法案", "人民院以 363 票对 166 票通过法案。"),
]

ALSO = [
    "爱沙尼亚无限期关闭与俄罗斯的边境",
    "欧盟部队在阿拉伯海登检疑似俄罗斯“影子船队”船只",
    "南非调查殡仪馆欺诈，此前开普敦发现 122 具遗体",
]

NUMBERS = [
    ("224", "移民遇难"),
    ("7.5", "阿拉斯加震级"),
    ("363–166", "人民院投票"),
    ("24", "基辅遇难"),
]


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Masthead
    d.rectangle([0, 0, W, 128], fill=NAVY)
    centered(d, W // 2, 12, "ONE DAY  ·  ONE PAGE  ·  THE WHOLE WORLD",
             font_sans(20), GOLD)
    centered(d, W // 2, 34, "THE WORLD IN ONE IMAGE",
             font_serif(56), WHITE)
    centered(d, W // 2, 96, "Thursday, 3 December 2026",
             font_serif(19), GOLD)
    d.rectangle([0, 128, W, 132], fill=GOLD)

    # Lead story
    d.text((40, 148), "外交", font=font_bold(20), fill=GOLD)
    d.line([40, 176, 112, 176], fill=GOLD, width=3)
    y = 186
    for line in LEAD_HEAD:
        d.text((40, y), line, font=font_bold(66), fill=INK)
        y += 72
    y = 336
    for line in LEAD_DECK:
        d.text((40, y), line, font=font_text(23), fill=GRAY)
        y += 30

    # Illustration
    d.rectangle([624, 148, 984, 396], outline=NAVY, width=2)
    draw_globe(img, (632, 156, 976, 388))

    # Rule
    d.rectangle([36, 412, 988, 414], fill=NAVY)

    # Secondary stories: 2 columns, 4 rows
    col_x = [40, 532]
    col_w = 452
    order = [0, 1, 2, 3, 4, 5, 6]
    for row in range(4):
        ry = 430 + row * 92
        for col in range(2):
            idx = row * 2 + col
            if idx >= len(order):
                continue
            kicker, head, deck = STORIES[order[idx]]
            x = col_x[col]
            d.text((x, ry), kicker, font=font_bold(17), fill=GOLD)
            hy = ry + 24
            for line in wrap(head, font_bold(25), col_w):
                d.text((x, hy), line, font=font_bold(25), fill=INK)
                hy += 30
            d.text((x, ry + 58), deck, font=font_text(18), fill=GRAY)

    # By the numbers panel (bottom-right cell)
    px0, py0, px1, py1 = 532, 706, 984, 798
    d.rectangle([px0, py0, px1, py1], outline=NAVY, width=2)
    d.rectangle([px0, py0, px1, py0 + 30], fill=NAVY)
    d.text((px0 + 14, py0 + 5), "BY THE NUMBERS", font=font_sans(18), fill=WHITE)
    cell_w = (px1 - px0) // 4
    for i, (num, label) in enumerate(NUMBERS):
        cx = px0 + cell_w * i + cell_w // 2
        centered(d, cx, py0 + 40, num, font_bold(26), NAVY)
        centered(d, cx, py0 + 70, label, font_text(14), GRAY)

    # Rule
    d.rectangle([36, 812, 988, 814], fill=NAVY)

    # Also in the news
    d.rectangle([36, 826, 988, 940], outline=NAVY, width=2)
    d.text((52, 836), "ALSO IN THE NEWS  ·  其他消息",
           font=font_bold(20), fill=NAVY)
    ay = 866
    for item in ALSO:
        d.rectangle([52, ay + 7, 62, ay + 17], fill=GOLD)
        d.text((74, ay), item, font=font_text(20), fill=INK)
        ay += 26

    # Source line
    centered(d, W // 2, 956,
             "Sources: BBC · Reuters · AP · Al Jazeera · Times of India — 3 December 2026",
             font_sans(17), GRAY)
    return img


def main():
    img = build()
    root = os.path.dirname(os.path.abspath(__file__))
    os.makedirs("/output", exist_ok=True)
    img.save("/output/entry.png")
    try:
        os.makedirs(os.path.join(root, "assets"), exist_ok=True)
        img.save(os.path.join(root, "assets", "entry.png"))
    except OSError:
        pass


if __name__ == "__main__":
    main()
