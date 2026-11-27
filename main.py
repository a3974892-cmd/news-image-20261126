#!/usr/bin/env python3
"""Draw a black-and-white newspaper front page summing up the world news
of Thursday 26 November 2026, and write it to /output/entry.png.

The page is drawn with Pillow from the DejaVu fonts shipped in fonts/.
It uses no network, no clock and no randomness: running it twice writes
byte-identical PNGs.

Usage: python3 main.py
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 36
CONTENT_W = W - 2 * MARGIN
OUT = "/output/entry.png"

BLACK = 0
WHITE = 255
DARK = 60
MID = 140


def font_paths():
    here = os.path.dirname(os.path.abspath(__file__))
    return [
        os.path.join(here, "fonts"),
        "/usr/share/fonts/truetype/dejavu",
    ]


def load_font(filename, size):
    for directory in font_paths():
        path = os.path.join(directory, filename)
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)


def wrap(draw, text, font, max_width):
    """Wrap text into lines that fit max_width, word by word."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        line = words[0]
        for word in words[1:]:
            trial = line + " " + word
            if draw.textlength(trial, font=font) <= max_width:
                line = trial
            else:
                lines.append(line)
                line = word
        lines.append(line)
    return lines


def draw_lines(draw, lines, font, x, y, leading, fill=BLACK):
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def hrule(draw, y, x0, x1, width=2):
    draw.line([(x0, y), (x1, y)], fill=BLACK, width=width)


def draw_kicker(draw, text, x, y):
    font = load_font("DejaVuSans-Bold.ttf", 19)
    draw.text((x, y), text, font=font, fill=DARK)
    return y + 26


def draw_story(draw, story, x, y, width, headline_size, body_size,
               headline_leading, body_leading, max_body_lines):
    y = draw_kicker(draw, story["kicker"], x, y)
    hfont = load_font("DejaVuSans-Bold.ttf", headline_size)
    bfont = load_font("DejaVuSans.ttf", body_size)
    hlines = wrap(draw, story["headline"], hfont, width)
    y = draw_lines(draw, hlines, hfont, x, y, headline_leading)
    y += 6
    blines = wrap(draw, story["summary"], bfont, width)[:max_body_lines]
    y = draw_lines(draw, blines, bfont, x, y, body_leading, fill=BLACK)
    return y


STORIES = [
    {
        "kicker": "MIDDLE EAST",
        "headline": "Two Italians killed as drones strike Kuwait",
        "summary": (
            "Two Italian technicians working for Rheinmetall Italia died on "
            "Thursday when Iranian drones struck an air-defence station in "
            "Kuwait. Kuwait said four people were hurt by falling debris; "
            "Iran denied any role in the attack."
        ),
    },
    {
        "kicker": "UNITED STATES",
        "headline": "Thanksgiving storm grounds flights, cuts power",
        "summary": (
            "A nor'easter swept the US East Coast on Thanksgiving Day, "
            "cancelling 400-plus flights and cutting power to nearly "
            "a million customers. New York postponed the 100th Macy's "
            "parade."
        ),
    },
    {
        "kicker": "UKRAINE",
        "headline": "Ukraine and Russia swap bodies of the fallen",
        "summary": (
            "Ukraine brought home the bodies of 250 people Russia says "
            "were its soldiers and returned the remains of 22 Russian "
            "service members, the tenth such exchange this year."
        ),
    },
    {
        "kicker": "GERMANY",
        "headline": "Berlin weighs \u20ac8,000 bonus for Syrians who go home",
        "summary": (
            "Germany is preparing a 2027 voluntary return plan that "
            "could pay Syrians up to \u20ac8,000 per adult to go home, "
            "Bild reported. The figure is not confirmed."
        ),
    },
    {
        "kicker": "THAILAND",
        "headline": "Blast at Bangkok refinery injures at least seven",
        "summary": (
            "An explosion and fire at Bangchak's Phra Khanong refinery "
            "injured at least seven people, four critically, and forced "
            "evacuations nearby. The fire was out in half an hour."
        ),
    },
    {
        "kicker": "TRADE",
        "headline": "China vows to answer new US tariffs",
        "summary": (
            "China said it reserves the right to take \u201cnecessary "
            "measures\u201d after Washington proposed new Section 301 "
            "tariffs of up to 20 per cent on Chinese goods."
        ),
    },
]


def main():
    img = Image.new("L", (W, H), WHITE)
    draw = ImageDraw.Draw(img)

    # Masthead.
    mast_font = load_font("DejaVuSerif-Bold.ttf", 88)
    mast = "THE WORLD"
    mw = draw.textlength(mast, font=mast_font)
    draw.text(((W - mw) / 2, 22), mast, font=mast_font, fill=BLACK)

    # Double rule under the masthead.
    hrule(draw, 132, MARGIN, W - MARGIN, 3)
    hrule(draw, 138, MARGIN, W - MARGIN, 1)

    # Dateline.
    date_font = load_font("DejaVuSans-Bold.ttf", 26)
    date = "THURSDAY 26 NOVEMBER 2026"
    dw = draw.textlength(date, font=date_font)
    draw.text(((W - dw) / 2, 150), date, font=date_font, fill=BLACK)
    hrule(draw, 190, MARGIN, W - MARGIN, 1)

    # Lead story, full width.
    lead = STORIES[0]
    draw_story(draw, lead, MARGIN, 202, CONTENT_W,
               headline_size=42, body_size=23,
               headline_leading=50, body_leading=30, max_body_lines=3)
    hrule(draw, 428, MARGIN, W - MARGIN, 2)

    # Two rows of two stories.
    col_w = (CONTENT_W - 24) // 2
    col_x = [MARGIN, MARGIN + col_w + 24]
    row_y = [438, 656]
    for i, story in enumerate(STORIES[1:5]):
        row = i // 2
        col = i % 2
        draw_story(draw, story, col_x[col], row_y[row], col_w,
                   headline_size=28, body_size=19,
                   headline_leading=34, body_leading=25, max_body_lines=4)
        if col == 0:
            draw.line([(MARGIN + col_w + 12, row_y[row]),
                       (MARGIN + col_w + 12, row_y[row] + 200)],
                      fill=MID, width=1)
    hrule(draw, 650, MARGIN, W - MARGIN, 1)

    # Bottom strip: the sixth story, full width.
    hrule(draw, 866, MARGIN, W - MARGIN, 2)
    strip = STORIES[5]
    y = draw_kicker(draw, strip["kicker"], MARGIN, 880)
    hfont = load_font("DejaVuSans-Bold.ttf", 30)
    bfont = load_font("DejaVuSans.ttf", 20)
    hlines = wrap(draw, strip["headline"], hfont, CONTENT_W)
    y = draw_lines(draw, hlines, hfont, MARGIN, y, 36)
    y += 4
    blines = wrap(draw, strip["summary"], bfont, CONTENT_W)[:2]
    draw_lines(draw, blines, bfont, MARGIN, y, 26)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, format="PNG")
    print("wrote %s (%d bytes)" % (OUT, os.path.getsize(OUT)))


if __name__ == "__main__":
    main()
