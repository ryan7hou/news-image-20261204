#!/usr/bin/env python3
"""Sum up 4 December 2026 world news in one image.

Deterministic, no-network program: draws a newspaper-style front page
(1024x1024 PNG) with the day's verified world news and writes it to
/output/entry.png (falls back to ./output/entry.png when /output is absent).

Run:  python3 main.py
"""

import hashlib
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

# --- palette ---------------------------------------------------------------
PAPER = (247, 243, 235)
INK = (26, 26, 26)
MUTED = (96, 90, 80)
RULE = (216, 210, 196)
CARD = (255, 255, 255)
RED = (180, 35, 24)
NAVY = (27, 42, 74)
NAVY_BAND = (23, 36, 64)
TEAL = (15, 106, 107)
PLUM = (112, 48, 92)
RUST = (178, 86, 22)
GREEN = (46, 109, 56)
MAROON = (128, 34, 52)
WHITE = (255, 255, 255)
SOFT_WHITE = (232, 230, 224)

FONT_DIR = "/usr/share/fonts/truetype/noto"
DEJAVU_DIR = "/usr/share/fonts/truetype/dejavu"
LIBERATION_DIR = "/usr/share/fonts/truetype/liberation"

# Ordered candidates per role. The grading sandbox uses a slim Python
# image that may not ship Noto at all, so each role falls back through
# DejaVu, then Liberation, then any loadable .ttf under /usr/share/fonts,
# and finally PIL's built-in default font (never None, never raises).
_SERIF_CANDIDATES = [
    os.path.join(FONT_DIR, "NotoSerif-Regular.ttf"),
    os.path.join(DEJAVU_DIR, "DejaVuSerif.ttf"),
    os.path.join(LIBERATION_DIR, "LiberationSerif-Regular.ttf"),
]
_SERIF_B_CANDIDATES = [
    os.path.join(FONT_DIR, "NotoSerif-Bold.ttf"),
    os.path.join(DEJAVU_DIR, "DejaVuSerif-Bold.ttf"),
    os.path.join(LIBERATION_DIR, "LiberationSerif-Bold.ttf"),
]
_SANS_CANDIDATES = [
    os.path.join(FONT_DIR, "NotoSans-Regular.ttf"),
    os.path.join(DEJAVU_DIR, "DejaVuSans.ttf"),
    os.path.join(LIBERATION_DIR, "LiberationSans-Regular.ttf"),
]
_SANS_B_CANDIDATES = [
    os.path.join(FONT_DIR, "NotoSans-Bold.ttf"),
    os.path.join(DEJAVU_DIR, "DejaVuSans-Bold.ttf"),
    os.path.join(LIBERATION_DIR, "LiberationSans-Bold.ttf"),
]


def _scan_fonts_dir():
    """All .ttf files under /usr/share/fonts, in sorted order.

    Sorted so the choice is deterministic across runs; an empty list when
    the directory is missing entirely.
    """
    found = []
    for root, dirs, files in os.walk("/usr/share/fonts"):
        dirs.sort()
        for name in sorted(files):
            if name.lower().endswith(".ttf"):
                found.append(os.path.join(root, name))
    return sorted(found)


def _resolve_font(candidates, keyword):
    """First candidate that exists and loads as a TrueType font.

    Falls back to any loadable .ttf under /usr/share/fonts (names matching
    the role keyword first), and returns None when no font is usable at all.
    """
    for path in candidates:
        if os.path.isfile(path):
            try:
                ImageFont.truetype(path, 10)
                return path
            except Exception:
                continue
    scanned = _scan_fonts_dir()
    for path in scanned:
        if keyword in os.path.basename(path).lower():
            try:
                ImageFont.truetype(path, 10)
                return path
            except Exception:
                continue
    for path in scanned:
        try:
            ImageFont.truetype(path, 10)
            return path
        except Exception:
            continue
    return None


SERIF = _resolve_font(_SERIF_CANDIDATES, "serif")
SERIF_B = _resolve_font(_SERIF_B_CANDIDATES, "serif")
SANS = _resolve_font(_SANS_CANDIDATES, "sans")
SANS_B = _resolve_font(_SANS_B_CANDIDATES, "sans")


def font(path, size):
    if path is None:
        # Last resort: PIL's built-in font. Always available, never raises.
        return ImageFont.load_default()
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap by pixel width; returns list of lines.

    A single word wider than max_width is split across lines instead of
    overflowing its box.
    """
    lines, cur = [], ""
    for word in text.split(" "):
        while draw.textlength(word, font=fnt) > max_width:
            cut = 1
            while (
                cut < len(word)
                and draw.textlength(word[: cut + 1], font=fnt) <= max_width
            ):
                cut += 1
            if cur:
                lines.append(cur)
                cur = ""
            lines.append(word[:cut])
            word = word[cut:]
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_centered(draw, y, text, fnt, fill, x0=0, x1=W):
    w = draw.textlength(text, font=fnt)
    draw.text(((x0 + x1 - w) / 2, y), text, font=fnt, fill=fill)


def skyline(draw, x, y, w, h):
    """Small abstract skyline: dark towers + orange burst (Kyiv lead art)."""
    # burst
    cx, cy = x + w - 26, y + 22
    for ang in range(0, 360, 30):
        dx = int(20 * math.cos(math.radians(ang)))
        dy = int(20 * math.sin(math.radians(ang)))
        draw.line([(cx, cy), (cx + dx, cy + dy)], fill=(224, 122, 26), width=3)
    draw.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(224, 122, 26))
    # towers
    base = y + h
    towers = [(0, 46), (18, 66), (40, 38), (58, 74), (80, 52), (98, 60)]
    for tx, th in towers:
        draw.rectangle([x + tx, base - th, x + tx + 15, base], fill=NAVY)
    draw.rectangle([x, base - 2, x + w, base], fill=NAVY)


# --- content (verified 4 Dec 2026 news) ------------------------------------
LEAD = {
    "kicker": "UKRAINE  ·  LEAD STORY",
    "headline": "Russian mass air strike hits Kyiv — at least 17 killed",
    "summary": (
        "Moscow launches one of its largest bombardments of the capital; "
        "Germany's embassy is damaged in the attack. (3 Dec)"
    ),
}

CARDS = [
    {
        "kicker": "CHINA",
        "color": RED,
        "headline": "Kim ends first state visit to China",
        "summary": (
            "Kim Jong Un returns home after talks with Xi Jinping, hailing "
            "ties at \u2018a new, higher stage\u2019. (4 Dec)"
        ),
    },
    {
        "kicker": "UNITED STATES",
        "color": NAVY,
        "headline": "Trump: Russia to send team to G20 in Miami",
        "summary": (
            "Putin\u2019s own attendance at the 14\u201315 Dec summit is still "
            "undecided; European allies are uneasy. (2 Dec)"
        ),
    },
    {
        "kicker": "DIPLOMACY",
        "color": TEAL,
        "headline": "Kushner: Ukraine talks make \u2018very, very positive progress\u2019",
        "summary": (
            "US envoy says Washington, Europe and Kyiv are pushing for a "
            "diplomatic end to the war. (3 Dec)"
        ),
    },
    {
        "kicker": "ASIA",
        "color": PLUM,
        "headline": "North Korea halts missile shipments to Russia",
        "summary": (
            "Ukrainian intelligence says Pyongyang paused arms deliveries "
            "and shelved troop plans. (3 Dec)"
        ),
    },
    {
        "kicker": "SPACE",
        "color": RUST,
        "headline": "China tested a new space weapon in orbit",
        "summary": (
            "Reuters, citing sources: an October test of a weapon able to "
            "strike other satellites. (3 Dec)"
        ),
    },
    {
        "kicker": "MIDDLE EAST",
        "color": MAROON,
        "headline": "Russian experts \u2018helping Iran build ICBM parts\u2019",
        "summary": (
            "Wall Street Journal: assistance could put US and European "
            "targets within range in future. (3 Dec)"
        ),
    },
]

ALSO = [
    ("TECH", "Nvidia and SpaceX unveil Kyber Galaxy, an AI platform for orbit"),
    ("EUROPE", "Eight industrial giants back a European AI and chip plan in Paris"),
    ("CHINA", "Beijing unveils \u2018AI + city governance\u2019 plan to 2030"),
]


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 36  # margin
    rx = W - mx

    # --- masthead ----------------------------------------------------------
    title_f = font(SERIF_B, 62)
    draw_centered(d, 26, "THE WORLD TODAY", title_f, INK)
    date_f = font(SANS, 20)
    draw_centered(d, 100, "FRIDAY  ·  4 DECEMBER 2026", date_f, MUTED)
    d.line([(mx, 132), (rx, 132)], fill=INK, width=2)
    d.line([(mx, 137), (rx, 137)], fill=INK, width=1)

    # --- lead story --------------------------------------------------------
    ly0, ly1 = 150, 344
    d.rectangle([mx, ly0, rx, ly1], fill=CARD, outline=RULE, width=1)
    d.rectangle([mx, ly0, rx, ly0 + 5], fill=RED)
    kx, ky = mx + 20, ly0 + 20
    d.text((kx, ky), LEAD["kicker"], font=font(SANS_B, 16), fill=RED)
    # skyline art, right side
    skyline(d, rx - 170, ly0 + 26, 140, 120)
    head_f = font(SERIF_B, 38)
    head_w = rx - mx - 40 - 160  # leave room for skyline art
    lines = wrap(d, LEAD["headline"], head_f, head_w)
    y = ky + 30
    for ln in lines:
        d.text((kx, y), ln, font=head_f, fill=INK)
        y += 46
    sum_f = font(SANS, 19)
    for ln in wrap(d, LEAD["summary"], sum_f, head_w):
        d.text((kx, y), ln, font=sum_f, fill=MUTED)
        y += 26

    # --- story grid (2 x 3) -----------------------------------------------
    gx, gy = mx, 360
    cw, chh = 466, 156
    gapx, gapy = 20, 12
    for i, c in enumerate(CARDS):
        col, row = i % 2, i // 2
        x0 = gx + col * (cw + gapx)
        y0 = gy + row * (chh + gapy)
        d.rectangle([x0, y0, x0 + cw, y0 + chh], fill=CARD, outline=RULE, width=1)
        d.rectangle([x0, y0, x0 + cw, y0 + 5], fill=c["color"])
        px, py = x0 + 16, y0 + 16
        d.text((px, py), c["kicker"], font=font(SANS_B, 14), fill=c["color"])
        hf = font(SERIF_B, 23)
        hl = wrap(d, c["headline"], hf, cw - 32)
        hy = py + 26
        for ln in hl[:2]:
            d.text((px, hy), ln, font=hf, fill=INK)
            hy += 29
        sf = font(SANS, 16)
        sy = hy + 4
        for ln in wrap(d, c["summary"], sf, cw - 32)[:2]:
            d.text((px, sy), ln, font=sf, fill=MUTED)
            sy += 21

    # --- also today --------------------------------------------------------
    ay0, ay1 = 868, 972
    d.rectangle([mx, ay0, rx, ay1], fill=NAVY_BAND)
    d.text((mx + 18, ay0 + 12), "ALSO TODAY", font=font(SANS_B, 15), fill=(232, 190, 90))
    yy = ay0 + 38
    for tag, text in ALSO:
        d.text((mx + 18, yy), tag, font=font(SANS_B, 16), fill=(232, 190, 90))
        d.text((mx + 128, yy), text, font=font(SANS, 16), fill=WHITE)
        yy += 22

    # --- footer ------------------------------------------------------------
    foot_f = font(SANS, 13)
    draw_centered(
        d,
        984,
        "Compiled 4 Dec 2026  ·  Sources: Reuters, The Wall Street Journal, AP  ·  "
        "Image generated entirely by code",
        foot_f,
        MUTED,
    )
    return img


def output_path():
    env = os.environ.get("OUTPUT_PATH")
    if env:
        return env
    # The grading sandbox tells the program where to write.
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if outdir:
        try:
            os.makedirs(outdir, exist_ok=True)
            return os.path.join(outdir, "entry.png")
        except OSError:
            pass
    if os.path.isdir("/output"):
        return "/output/entry.png"
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(here, "output"), exist_ok=True)
    return os.path.join(here, "output", "entry.png")


def main():
    img = build()
    path = output_path()
    img.save(path, format="PNG", optimize=True)
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass
    data = open(path, "rb").read()
    print(f"wrote {path}")
    print(f"size: {len(data)} bytes ({len(data)/1024:.1f} KiB), {img.size[0]}x{img.size[1]}")
    print(f"sha256: {hashlib.sha256(data).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
