#!/usr/bin/env python3
"""Draw the 5 December 2026 world-news front page (1024x1024 PNG).

Everything is drawn with code (Pillow): no fetched images, no timestamps,
no randomness, so drawing twice gives byte-identical output.
Run:  python3 draw_entry.py   -> writes entry.png next to this file.
"""

import hashlib
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# --- palette: newsprint ------------------------------------------------------
PAPER = (247, 243, 232)
INK = (18, 18, 18)
RED = (178, 34, 34)
DARK_BLUE = (28, 52, 92)
GOLD = (176, 132, 30)
TEAL = (24, 96, 88)
ORANGE = (214, 96, 24)
GREY = (96, 96, 92)
LIGHT_RULE = (190, 184, 170)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_REG = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_text_block(draw, x, y, lines, fnt, fill=INK, leading=None):
    if leading is None:
        leading = int(fnt.size * 1.28)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


# --- pictograms (simple code-drawn shapes, no flags or faces) ---------------

def pic_jet(d, x, y, s):
    """F-16 over waves, with a small drone boat below."""
    # sky band
    d.rectangle([x, y, x + s, y + int(s * 0.62)], fill=(214, 230, 240))
    # sea
    d.rectangle([x, y + int(s * 0.62), x + s, y + s], fill=(178, 205, 224))
    for i, wy in enumerate((0.70, 0.82, 0.93)):
        yy = y + int(s * wy)
        d.line([(x + 8, yy), (x + s - 8, yy)], fill=(255, 255, 255), width=3)
    # jet silhouette (side view, nose right): long thin fuselage, tail fin,
    # swept main wing and cockpit canopy
    cx, cy = x + s // 2, y + int(s * 0.30)
    # fuselage: pointed nose, straight body, flat tail
    d.polygon([(cx - 84, cy + 4), (cx - 60, cy - 4), (cx + 30, cy - 8),
               (cx + 84, cy + 1), (cx + 30, cy + 8), (cx - 60, cy + 8)],
              fill=DARK_BLUE)
    # tail fin (vertical, at the rear)
    d.polygon([(cx - 78, cy - 2), (cx - 58, cy - 34), (cx - 44, cy - 2)],
              fill=DARK_BLUE)
    # swept main wing, angled down and back
    d.polygon([(cx - 20, cy + 2), (cx + 6, cy + 4), (cx - 34, cy + 34),
               (cx - 52, cy + 30)], fill=DARK_BLUE)
    # small rear wing near the tail
    d.polygon([(cx - 62, cy + 4), (cx - 46, cy + 6), (cx - 66, cy + 20),
               (cx - 76, cy + 16)], fill=DARK_BLUE)
    # cockpit canopy
    d.polygon([(cx + 18, cy - 8), (cx + 40, cy - 8), (cx + 48, cy - 2),
               (cx + 18, cy - 2)], fill=(120, 160, 200))
    # drone boat on the waves
    bx, by = x + int(s * 0.62), y + int(s * 0.74)
    d.polygon([(bx, by), (bx + 52, by), (bx + 44, by + 14), (bx + 8, by + 14)], fill=RED)
    d.rectangle([bx + 22, by - 16, bx + 28, by], fill=RED)
    d.ellipse([bx + 18, by - 22, bx + 32, by - 8], fill=RED)


def pic_people(d, x, y, s):
    """Three figures in front of a building (Papua unrest)."""
    d.rectangle([x, y, x + s, y + s], fill=(232, 226, 208))
    # building
    d.rectangle([x + int(s * 0.12), y + int(s * 0.30), x + int(s * 0.88), y + int(s * 0.86)],
                outline=INK, width=4)
    for wx in (0.24, 0.44, 0.64):
        d.rectangle([x + int(s * wx), y + int(s * 0.42), x + int(s * (wx + 0.12)), y + int(s * 0.56)],
                    outline=INK, width=3)
    # flame above the roof
    fx, fy = x + s // 2, y + int(s * 0.10)
    d.polygon([(fx - 16, fy + 22), (fx - 4, fy + 6), (fx, fy - 8), (fx + 6, fy + 8),
               (fx + 16, fy + 22)], fill=ORANGE)
    # three figures
    for i, px in enumerate((0.22, 0.50, 0.78)):
        px = x + int(s * px)
        py = y + int(s * 0.88)
        d.ellipse([px - 9, py - 34, px + 9, py - 16], fill=INK)
        d.polygon([(px - 12, py), (px - 12, py - 16), (px + 12, py - 16), (px + 12, py)],
                  fill=INK)


def pic_gavel(d, x, y, s):
    """Gavel over a document (court sentence)."""
    d.rectangle([x, y, x + s, y + s], fill=(232, 226, 208))
    # document on the left
    d.rectangle([x + int(s * 0.10), y + int(s * 0.18), x + int(s * 0.56), y + int(s * 0.82)],
                fill=(255, 255, 255), outline=INK, width=3)
    for i in range(4):
        ly = y + int(s * (0.30 + i * 0.12))
        d.line([(x + int(s * 0.18), ly), (x + int(s * 0.48), ly)], fill=GREY, width=3)
    # gavel on the right: head as a tilted bar, handle down to the right
    gx, gy = x + int(s * 0.72), y + int(s * 0.38)
    d.polygon([(gx - 26, gy - 6), (gx + 22, gy - 22), (gx + 28, gy - 8),
               (gx - 20, gy + 8)], fill=DARK_BLUE)
    d.line([(gx + 2, gy + 2), (gx + 22, gy + 44)], fill=DARK_BLUE, width=8)
    # base line
    d.line([(x + int(s * 0.10), y + int(s * 0.90)), (x + int(s * 0.92), y + int(s * 0.90))],
           fill=INK, width=4)


def pic_blast(d, x, y, s):
    """Starburst blast over a factory roofline (Sarov)."""
    d.rectangle([x, y, x + s, y + s], fill=(232, 226, 208))
    cx, cy, r = x + s // 2, y + int(s * 0.42), int(s * 0.30)
    pts = []
    for i in range(16):
        ang = i * math.pi / 8
        rr = r if i % 2 == 0 else int(r * 0.45)
        pts.append((cx + rr * 0.95 * math.cos(ang),
                    cy + rr * 0.95 * math.sin(ang)))
    d.polygon(pts, fill=ORANGE)
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=GOLD)
    # factory roofline
    d.rectangle([x + int(s * 0.10), y + int(s * 0.78), x + int(s * 0.90), y + int(s * 0.88)],
                fill=INK)
    d.rectangle([x + int(s * 0.16), y + int(s * 0.62), x + int(s * 0.24), y + int(s * 0.78)],
                fill=INK)
    d.rectangle([x + int(s * 0.70), y + int(s * 0.58), x + int(s * 0.78), y + int(s * 0.78)],
                fill=INK)


def pic_coin(d, x, y, s):
    """Gold coin with a B, and a falling arrow (Bitcoin)."""
    d.rectangle([x, y, x + s, y + s], fill=(232, 226, 208))
    cx, cy, r = x + int(s * 0.42), y + int(s * 0.46), int(s * 0.30)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD, outline=(140, 100, 16), width=3)
    d.ellipse([cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8], outline=(140, 100, 16), width=2)
    bf = font(SANS_BOLD, int(s * 0.44))
    d.text((cx, cy), "B", font=bf, fill=(255, 255, 255), anchor="mm")
    # falling arrow
    ax = x + int(s * 0.80)
    d.line([(ax, y + int(s * 0.18)), (ax, y + int(s * 0.78))], fill=RED, width=7)
    d.polygon([(ax - 12, y + int(s * 0.62)), (ax + 12, y + int(s * 0.62)),
               (ax, y + int(s * 0.86))], fill=RED)


def pic_chart(d, x, y, s):
    """Rising line chart with an arrow (rate rise)."""
    d.rectangle([x, y, x + s, y + s], fill=(232, 226, 208))
    ox, oy = x + int(s * 0.16), y + int(s * 0.82)
    d.line([(ox, y + int(s * 0.14)), (ox, oy)], fill=INK, width=4)
    d.line([(ox, oy), (x + int(s * 0.90), oy)], fill=INK, width=4)
    pts = [(ox + 4, y + int(s * 0.66)), (ox + 24, y + int(s * 0.60)),
           (ox + 42, y + int(s * 0.46)), (ox + 58, y + int(s * 0.38)),
           (ox + 74, y + int(s * 0.24))]
    d.line(pts, fill=TEAL, width=6, joint="curve")
    hx, hy = pts[-1]
    d.polygon([(hx, hy - 12), (hx + 14, hy + 2), (hx - 2, hy + 8)], fill=TEAL)
    pf = font(SANS_BOLD, int(s * 0.26))
    d.text((x + int(s * 0.08), y + int(s * 0.10)), "%", font=pf, fill=TEAL)


def pic_crown(d, x, y, s):
    """A crown above a small circuit of dots (AI principles)."""
    d.rectangle([x, y, x + s, y + s], fill=(232, 226, 208))
    cx, cy = x + s // 2, y + int(s * 0.42)
    crown = [(cx - 46, cy + 26), (cx - 46, cy - 8), (cx - 22, cy + 8),
             (cx, cy - 26), (cx + 22, cy + 8), (cx + 46, cy - 8),
             (cx + 46, cy + 26)]
    d.polygon(crown, fill=GOLD, outline=(140, 100, 16))
    d.rectangle([cx - 46, cy + 26, cx + 46, cy + 36], fill=GOLD, outline=(140, 100, 16))
    for gx in (-46, -22, 0, 22, 46):
        d.ellipse([cx + gx - 5, cy - 34 if gx == 0 else cy - 14,
                   cx + gx + 5, cy - 24 if gx == 0 else cy - 4], fill=GOLD)
    # circuit dots below the crown band
    for dx, dy in ((0.24, 0.84), (0.42, 0.90), (0.60, 0.84), (0.78, 0.90)):
        px, py = x + int(s * dx), y + int(s * dy)
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=DARK_BLUE)
    d.line([(x + int(s * 0.24), y + int(s * 0.84)), (x + int(s * 0.78), y + int(s * 0.90))],
           fill=DARK_BLUE, width=2)


# --- page --------------------------------------------------------------------

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 28  # margin
    CW = W - 2 * M

    # masthead
    mast = font(SERIF, 66)
    d.text((W // 2, 24), "THE WORLD TODAY", font=mast, fill=INK, anchor="ma")
    d.line([(M, 108), (W - M, 108)], fill=INK, width=3)
    d.line([(M, 114), (W - M, 114)], fill=INK, width=1)
    date_f = font(SANS_BOLD, 21)
    d.text((W // 2, 122), "SATURDAY 5 DECEMBER 2026", font=date_f, fill=RED, anchor="ma")
    d.line([(M, 156), (W - M, 156)], fill=INK, width=2)

    # ---- lead story: F-16 ---------------------------------------------------
    ly = 172
    pic_jet(d, M, ly, 300)
    tx = M + 324
    tw = W - M - tx
    head_f = font(SERIF, 44)
    body_f = font(SANS, 21)
    headline = "U.S. JET DOWN NEAR HORMUZ"
    hl = wrap(d, headline, head_f, tw)
    y = ly + 4
    y = draw_text_block(d, tx, y, hl, head_f, fill=DARK_BLUE, leading=50)
    body = ("An F-16 went down near the Strait of Hormuz on Friday. "
            "The pilot was picked up by a U.S. drone boat. "
            "What brought it down is not yet known.")
    y = draw_text_block(d, tx, y + 10, wrap(d, body, body_f, tw), body_f, leading=28)
    d.line([(M, 486), (W - M, 486)], fill=INK, width=2)

    # ---- six secondary stories, 2 columns x 3 rows --------------------------
    stories = [
        ("62 KILLED IN PAPUA UNREST",
         "Police say 39 of the dead were in Wamena. "
         "69 people were hurt and over 11,000 fled their homes.",
         pic_people),
        ("BOLTON GETS SIX MONTHS",
         "The ex-Trump adviser was jailed for keeping classified notes. "
         "He must also pay a $2.25m fine.",
         pic_gavel),
        ("FIVE DIE IN SAROV BLAST",
         "A gunpowder charge blew up at Russia's arms research centre. "
         "Officials say there was no radiation.",
         pic_blast),
        ("BITCOIN BELOW $50,000",
         "First time since August 2024. It is down more than 60% "
         "from its peak last October.",
         pic_coin),
        ("INDIA LIFTS RATE TO 6%",
         "The central bank surprised markets with a half-point rise "
         "to fight inflation.",
         pic_chart),
        ("KING SETS OUT AI RULES",
         "Charles and tech chiefs agree 10 principles to keep humans "
         "in charge of AI.",
         pic_crown),
    ]
    sh_f = font(SERIF, 24)
    sb_f = font(SANS, 18)
    col_w = (CW - 24) // 2
    row_h, row_gap = 148, 8
    gy = 502
    for i, (title, text, pic) in enumerate(stories):
        col, row = i % 2, i // 2
        x0 = M + col * (col_w + 24)
        y0 = gy + row * (row_h + row_gap)
        if col == 1:
            d.line([(M + col_w + 12, y0 + 4), (M + col_w + 12, y0 + row_h - 4)],
                   fill=LIGHT_RULE, width=2)
        pic(d, x0, y0 + 6, 108)
        tx2 = x0 + 122
        tw2 = x0 + col_w - tx2
        y = y0 + 6
        y = draw_text_block(d, tx2, y, wrap(d, title, sh_f, tw2), sh_f, leading=28)
        draw_text_block(d, tx2, y + 2, wrap(d, text, sb_f, tw2), sb_f, leading=23)
        if row < 2:
            d.line([(M, y0 + row_h + 2), (W - M, y0 + row_h + 2)], fill=LIGHT_RULE, width=1)

    # ---- footer --------------------------------------------------------------
    fy = 968
    d.line([(M, fy), (W - M, fy)], fill=INK, width=2)
    foot_f = font(SANS, 16)
    d.text((W // 2, fy + 10),
           "ALSO TODAY: WORLD SOIL DAY  •  THE WORLD TODAY — SATURDAY 5 DECEMBER 2026",
           font=foot_f, fill=GREY, anchor="ma")

    img.save(OUT, format="PNG", optimize=True)
    return OUT


if __name__ == "__main__":
    path = build()
    data = open(path, "rb").read()
    print(f"{path}: {len(data)} bytes, sha256={hashlib.sha256(data).hexdigest()}")
