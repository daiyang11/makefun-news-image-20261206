#!/usr/bin/env python3
"""Render output/entry.png: one 1024x1024 image summing up 6 December 2026 world news.

Build-time only (requires Pillow). The judged entry point is main.py, which
only copies the pre-rendered PNG, so this script never runs on the judge.
"""

import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output", "entry.png")

FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap measured in pixels; returns list of lines."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        cur = ""
        for w in words:
            trial = (cur + " " + w).strip()
            if draw.textlength(trial, font=fnt) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, max_w, max_lines):
    """Wrap text and hard-truncate with an ellipsis if it exceeds max_lines."""
    lines = wrap(draw, text, fnt, max_w)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        # Trim the last line until the ellipsis fits.
        while lines and draw.textlength(lines[-1] + "...", font=fnt) > max_w:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip() + "..."
    return lines


# ---------------------------------------------------------------- stories ---
STORIES = [
    {
        "tag": "USA",
        "color": (178, 34, 34),
        "headline": "Fort Hood gunman executed by firing squad",
        "body": (
            "Former Army Major Nidal Hasan was put to death at Fort Hood, "
            "Texas, 17 years after killing 13 people in 2009. It was the "
            "first US military execution since 1961."
        ),
        "source": "Source: Al Jazeera",
    },
    {
        "tag": "MIDDLE EAST",
        "color": (196, 110, 0),
        "headline": "Five oil tankers catch fire in the Strait of Hormuz",
        "body": (
            "Iran's Revolutionary Guard said the tankers were hit by "
            "explosions while moving crude on \u201cunauthorised routes\u201d. "
            "The claims could not be independently verified."
        ),
        "source": "Source: Al Jazeera",
    },
    {
        "tag": "PAKISTAN",
        "color": (0, 110, 90),
        "headline": "Eight hostages killed in attack on Reko Diq mine",
        "body": (
            "Gunmen stormed the Barrick copper-gold mine camp in "
            "Balochistan, taking workers hostage. An Australian and two "
            "South Africans were among the dead."
        ),
        "source": "Source: CNN",
    },
    {
        "tag": "CHINA",
        "color": (150, 40, 90),
        "headline": "Tunnel fire kills 26 in Fujian province",
        "body": (
            "A truck caught fire in the Jikeng tunnel on the "
            "Shenyang-Haikou expressway, trapping a bus behind it. It was "
            "the world's deadliest road tunnel fire in years."
        ),
        "source": "Source: Dawn",
    },
    {
        "tag": "SAUDI ARABIA",
        "color": (0, 90, 140),
        "headline": "Coalition downs Houthi missile aimed at Riyadh",
        "body": (
            "Saudi-led coalition air defences intercepted a ballistic "
            "missile and a drone headed for the capital. The coalition "
            "then launched a military response against the Houthis."
        ),
        "source": "Source: Arab News",
    },
    {
        "tag": "EUROPE",
        "color": (70, 70, 160),
        "headline": "MI6: over 600,000 Russian troops killed in Ukraine",
        "body": (
            "Britain's spy chief said Russia has suffered more than 1.6 "
            "million casualties since the invasion, with 50,000 killed or "
            "wounded every month."
        ),
        "source": "Source: CNN",
    },
]

SPORT = (
    "SPORT  |  Premier League: Brentford 1\u20131 Man City \u2014 Haaland's "
    "penalty was cancelled out by Igor Thiago's 88th-minute equaliser. "
    "Arsenal stay top on 30 points. (Reuters)"
)


def main():
    img = Image.new("RGB", (W, H), (247, 245, 240))
    d = ImageDraw.Draw(img)

    # ---- header band ------------------------------------------------------
    d.rectangle([0, 0, W, 132], fill=(20, 38, 63))
    d.rectangle([0, 132, W, 138], fill=(212, 175, 55))
    title_f = font(FONT_BOLD, 46)
    date_f = font(FONT_REG, 26)
    d.text((24, 18), "THE WORLD IN ONE IMAGE", font=title_f, fill=(255, 255, 255))
    d.text((24, 82), "Sunday, 6 December 2026", font=date_f, fill=(212, 175, 55))

    # ---- six news cards: 2 columns x 3 rows -------------------------------
    margin = 24
    gap = 16
    card_w = (W - 2 * margin - gap) // 2          # 480
    card_h = 228
    top0 = 156
    row_gap = 12
    tag_f = font(FONT_BOLD, 16)
    head_f = font(FONT_BOLD, 23)
    body_f = font(FONT_REG, 18)
    src_f = font(FONT_BOLD, 15)

    for i, s in enumerate(STORIES):
        col = i % 2
        row = i // 2
        x0 = margin + col * (card_w + gap)
        y0 = top0 + row * (card_h + row_gap)
        x1 = x0 + card_w
        y1 = y0 + card_h

        d.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=(255, 255, 255),
                            outline=(210, 205, 195), width=1)
        d.rounded_rectangle([x0, y0, x1, y0 + 8], radius=4, fill=s["color"])
        d.rectangle([x0, y0 + 4, x1, y0 + 8], fill=s["color"])

        px = x0 + 16
        inner_w = card_w - 32
        y = y0 + 20
        d.text((px, y), s["tag"], font=tag_f, fill=s["color"])
        y += 26

        head_lines = fit_lines(d, s["headline"], head_f, inner_w, 2)
        for ln in head_lines:
            d.text((px, y), ln, font=head_f, fill=(20, 30, 45))
            y += 29
        y += 4

        body_lines = fit_lines(d, s["body"], body_f, inner_w, 4)
        for ln in body_lines:
            d.text((px, y), ln, font=body_f, fill=(60, 60, 60))
            y += 24
        assert y + 22 <= y1, f"card {i} body overflow"

        d.text((px, y1 - 30), s["source"], font=src_f, fill=(120, 120, 120))

    # ---- sport strip -------------------------------------------------------
    sy0 = 876
    sy1 = 1000
    d.rounded_rectangle([margin, sy0, W - margin, sy1], radius=10,
                        fill=(20, 38, 63))
    sport_f = font(FONT_REG, 21)
    sport_b = font(FONT_BOLD, 21)
    label = "SPORT  |  "
    label_w = d.textlength(label, font=sport_b)
    rest = SPORT[len("SPORT  |  "):]
    lines = fit_lines(d, rest, sport_f, W - 2 * margin - 32 - label_w, 3)
    y = sy0 + 18
    d.text((margin + 16, y), label, font=sport_b, fill=(212, 175, 55))
    for ln in lines:
        d.text((margin + 16 + label_w, y), ln, font=sport_f, fill=(255, 255, 255))
        y += 28
    assert y <= sy1, "sport strip overflow"

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    size = os.path.getsize(OUT)
    print(f"wrote {OUT} ({size} bytes)")
    assert size <= 1024 * 1024, "PNG exceeds 1 MiB"


if __name__ == "__main__":
    main()
