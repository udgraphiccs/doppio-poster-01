#!/usr/bin/env python3
"""Render the Doppio poster (1200x675 PNG) for the make.fun bounty.

Deterministic: no network, no wall clock, no files outside this repository.
Run:  python3 poster/render_poster.py
Writes: poster/doppio-poster.png (same bytes on every run).

Creative (decided in the build session):
  The hook is Doppio's most distinctive fact -- it transcribes in 60+
  languages even when people switch languages mid-sentence. The poster
  shows that switch happening: one spoken line that starts in Bangla and
  finishes in English, transcribed live, with the summary and action items
  that follow the meeting. Everything on the poster is a fact from the
  bounty's RULES.txt; nothing invented.

The official Doppio logo is rendered from poster/logo.svg -- the exact SVG
from RULES.txt, with every #3B2C56 changed to #F3EEE9 for the dark
background, as the rules require. It is drawn unaltered: same circles,
same clip, same colours, same Outfit 700 wordmark, no stretch.
"""

import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
FONTS = HERE / "fonts"
OUT = HERE / "doppio-poster.png"

W, H = 1200, 675

CREAM = (243, 238, 233)      # #F3EEE9
CORAL = (240, 102, 74)       # #F0664A
PEACH = (244, 164, 126)      # #F4A47E
PLUM = (59, 44, 86)          # #3B2C56
PLUM_LIGHT = (74, 56, 106)
MUTED = (196, 183, 214)      # soft lavender-grey for secondary text
BORDER = (122, 96, 158)


def outfit(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / "Outfit-Bold.ttf"), size)


def bengali(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / "NotoSansBengali-Regular.ttf"), size)


def render_logo(scale: float) -> Image.Image:
    """Render poster/logo.svg faithfully with PIL (circles, clip, wordmark)."""
    ns = {"svg": "http://www.w3.org/2000/svg"}
    root = ET.parse(HERE / "logo.svg").getroot()
    vw, vh = 330, 100
    # The wordmark overflows the 330-wide viewBox in the SVG itself
    # (overflow is visible there), so widen the canvas to fit the text.
    text_el = root.find("svg:text", ns)
    font = outfit(round(float(text_el.get("font-size")) * scale))
    text_w = font.getlength("Doppio")
    width = max(vw * scale, (float(text_el.get("x")) + text_w) * scale + 2)
    img = Image.new("RGBA", (round(width), round(vh * scale)), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    def circle(el, layer_draw, fill=None):
        cx, cy, r = (float(el.get(k)) * scale for k in ("cx", "cy", "r"))
        layer_draw.ellipse([cx - r, cy - r, cx + r, cy + r],
                           fill=fill if fill is not None else el.get("fill"))

    clips = {}
    for clip in root.findall(".//svg:clipPath", ns):
        for c in clip.findall("svg:circle", ns):
            clips[clip.get("id")] = c
    for el in root.findall("svg:circle", ns):
        clip_ref = el.get("clip-path")
        if clip_ref:
            clip_id = clip_ref.strip("url(#)")
            clip_el = clips[clip_id]
            layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
            circle(el, ImageDraw.Draw(layer))
            # Intersect the circle's own alpha with the clip region,
            # then composite -- a plain paste would erase what is under
            # the layer's transparent pixels.
            clip_mask = Image.new("L", img.size, 0)
            circle(clip_el, ImageDraw.Draw(clip_mask), fill=255)
            alpha = ImageChops.multiply(layer.split()[3], clip_mask)
            layer.putalpha(alpha)
            img.alpha_composite(layer)
        else:
            circle(el, draw)
    for text in root.findall("svg:text", ns):
        x = float(text.get("x")) * scale
        y = float(text.get("y")) * scale
        font = outfit(round(float(text.get("font-size")) * scale))
        cursor = x
        parts = [(text.text or "", text.get("fill"))]
        for tspan in text.findall("svg:tspan", ns):
            parts.append((tspan.text or "", tspan.get("fill")))
            if tspan.tail:  # text after </tspan>, e.g. "io" in "Dop<p>io"
                parts.append((tspan.tail, text.get("fill")))
        for s, fill in parts:
            draw.text((cursor, y), s, font=font, fill=fill, anchor="ls")
            cursor += font.getlength(s)
    return img


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def background() -> Image.Image:
    img = Image.new("RGB", (W, H))
    top, bottom = (46, 26, 68), (24, 13, 38)
    px = img.load()
    for y in range(H):
        c = lerp(top, bottom, y / (H - 1))
        for x in range(W):
            px[x, y] = c
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    g = ImageDraw.Draw(glow)
    g.ellipse([880, -140, 1300, 220], fill=(96, 32, 48))
    g.ellipse([-180, 480, 260, 820], fill=(52, 30, 88))
    glow = glow.filter(ImageFilter.GaussianBlur(110))
    return Image.blend(img, Image.blend(img, glow, 0.55), 0.5)


def draw_check(d: ImageDraw.ImageDraw, x: int, y: int, s: int, color) -> None:
    d.line([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.9), (x + s, y + s * 0.1)],
           fill=color, width=3, joint="curve")


def tracked_text(d, xy, text, font, fill, tracking=2):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill, anchor="ls")
        x += font.getlength(ch) + tracking
    return x


def draw_mixed(d, xy, segments, fill):
    """Draw a line made of (text, font, language) segments left to right.

    Noto Sans Bengali ships no Latin glyphs, so the Bangla and Latin
    parts of one spoken line are drawn with their own fonts.
    """
    x, y = xy
    for text, font, lang in segments:
        d.text((x, y), text, font=font, fill=fill, anchor="ls", language=lang)
        x += font.getlength(text)
    return x


def pill(d, x, y, text, font, fill, border, text_fill):
    w = round(font.getlength(text)) + 56
    h = 46
    d.rounded_rectangle([x, y, x + w, y + h], radius=23, fill=fill, outline=border, width=1)
    d.text((x + 28, y + h / 2), text, font=font, fill=text_fill, anchor="lm")
    return x + w


def main() -> None:
    img = background()
    d = ImageDraw.Draw(img, "RGBA")

    # Official logo, top-left, unaltered.
    logo = render_logo(1.3)
    img.paste(logo, (64, 46), logo)

    # Top-right pill: what Doppio is for.
    pill_text = "MEETINGS  ·  CLASSES  ·  CALLS"
    f_pill = outfit(19)
    pw = round(f_pill.getlength(pill_text)) + 48
    d.rounded_rectangle([W - 64 - pw, 62, W - 64, 62 + 44], radius=22,
                        outline=CORAL, width=2)
    d.text((W - 64 - pw / 2, 62 + 22), pill_text, font=f_pill, fill=CREAM, anchor="mm")

    # Headline: the mid-sentence language switch.
    f_head = outfit(64)
    d.text((64, 232), "Switches languages mid-sentence?", font=f_head, fill=CREAM, anchor="ls")
    d.text((64, 306), "Doppio keeps up.", font=f_head, fill=CREAM, anchor="ls")
    d.text((64 + f_head.getlength("Doppio "), 306), "keeps up.", font=f_head, fill=CORAL, anchor="ls")

    # Transcript card: one line, Bangla then English, transcribed live.
    card_x, card_y, card_w, card_h = 64, 356, 672, 164
    d.rounded_rectangle([card_x, card_y, card_x + card_w, card_y + card_h],
                        radius=18, fill=PLUM, outline=BORDER, width=1)
    tracked_text(d, (card_x + 28, card_y + 38), "AYESHA  ·  14:32",
                 outfit(18), CORAL, tracking=2)
    draw_mixed(d, (card_x + 28, card_y + 84), [
        ("আমি ", bengali(29), "bn"),
        ("Friday", outfit(26), None),
        ("-তে ", bengali(29), "bn"),
        ("free — let's move the meeting there.", outfit(26), None),
    ], CREAM)
    d.line([(card_x + 28, card_y + 108), (card_x + card_w - 28, card_y + 108)],
           fill=BORDER, width=1)
    d.text((card_x + 28, card_y + 140),
           "Transcribed as it streams — in both languages.",
           font=outfit(21), fill=MUTED, anchor="ls")

    # Notes panel: what you get after the meeting.
    px0, py0, pw2, ph2 = 768, 356, 368, 164
    d.rounded_rectangle([px0, py0, px0 + pw2, py0 + ph2],
                        radius=18, fill=PLUM, outline=BORDER, width=1)
    tracked_text(d, (px0 + 26, py0 + 38), "AFTER THE MEETING",
                 outfit(18), CORAL, tracking=2)
    f_item = outfit(20)
    for i, line in enumerate(("Summary + action items",
                              "Speaker labels",
                              "Ask Doppio — timestamped answers")):
        y = py0 + 66 + i * 34
        draw_check(d, px0 + 26, y - 15, 15, CORAL)
        d.text((px0 + 52, y), line, font=f_item, fill=CREAM, anchor="ls")

    # Fact pills along the bottom.
    f_fact = outfit(22)
    x = 64
    for text in ("No bot joins your call",
                 "Your audio is never stored",
                 "Free · 2 hrs a month · No card"):
        x = pill(d, x, 556, text, f_fact, PLUM_LIGHT, BORDER, CREAM) + 16

    # Footer: where to try it.
    d.text((64, 648), "Try free:  heydoppio.com", font=outfit(26), fill=CORAL, anchor="ls")

    img.save(OUT, format="PNG")
    print(f"wrote {OUT} ({W}x{H})")


if __name__ == "__main__":
    main()
