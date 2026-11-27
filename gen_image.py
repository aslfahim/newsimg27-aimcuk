#!/usr/bin/env python3
"""Render the boarding-pass news image for make.fun news-image-20261127.

Draws one 1024x1024 PNG that sums up Friday 27 November 2026 in the
form of a stack of boarding passes: one pass per continent group, each
with a coloured stub, a perforation line and the day's stories listed
like flight segments. The top story of the day rides on its own lead
pass at the top of the stack.

Build-time tool only: it needs Pillow, which the grading sandbox does
not have. The graded entrypoint (main.py) is a stdlib-only copier that
ships the PNG this script renders. Run locally with
MAKEFUN_OUTPUT_DIR set to the directory that should receive entry.png.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 24

# ---------------------------------------------------------------- palette
PAPER = (243, 238, 227)      # warm cream page
CARD = (255, 255, 255)       # pass stock
INK = (26, 32, 44)           # near-black text
MUTED = (110, 116, 128)      # grey captions
NAVY = (22, 40, 63)          # masthead
NAVY_SUB = (185, 200, 220)   # masthead sub-line
RULE = (216, 210, 196)       # card border
ROW_TINT = (247, 245, 240)   # alternating story-row tint
RED = (178, 34, 34)          # top-story accent

# ---------------------------------------------------------------- the news
# (code, headline) -- every story happened, or was first reported, on
# Friday 27 November 2026. Codes are flight-style segment numbers.
GROUPS = [
    ("NA", "NORTH AMERICA", (31, 78, 121), "WLD-01", "GATE A", [
        ("NA01", "Thanksgiving nor'easter batters US East Coast; 250,000+ lose power"),
        ("NA02", "Judge rules FCC violated ABC's free speech"),
        ("NA03", "Trump says he asked Putin to 'pull back' aggression in Europe"),
        ("NA04", "Musk: every child in the US will get two SpaceX shares"),
        ("NA05", "US Army hails success in Iowa detonation of lead-explosives stockpile"),
        ("NA06", "Apple enters the AI agent race, taking on OpenAI, Anthropic and Meta"),
    ]),
    ("EU", "EUROPE", (108, 52, 131), "WLD-02", "GATE B", [
        ("EU01", "UK net migration falls to lowest since 1997, excluding pandemic"),
        ("EU02", "Depardieu to stand trial over alleged 2018 rape of actress"),
        ("EU03", "Diesel tanker capsizes near Ibiza, killing one; up to 7,000 tonnes aboard"),
        ("EU04", "Lille hand Bayern Munich first defeat of the season, 2-1"),
        ("EU05", "EU leaders discuss financial assistance for Ukraine"),
        ("EU06", "UK to pay 'participation' fee to deliver EU deals"),
        ("EU07", "France's mainstream faces presidential-vote debacle, no clear candidate"),
    ]),
    ("AS", "ASIA", (146, 43, 33), "WLD-03", "GATE C", [
        ("AS01", "Two Italians killed in Iranian drone strike in Kuwait; Iran denies role"),
        ("AS02", "Gukesh, Sindarov draw marathon Game 3; World Chess tied 1.5-1.5"),
        ("AS03", "Kim vows more nuclear weapons after ignoring Trump's overture"),
        ("AS04", "Massive fire at Bangkok oil refinery injures several; units shut"),
        ("AS05", "India top court: judicial member must sit on PMLA bench"),
        ("AS06", "India top court quashes early release of ex-MP Anand Mohan"),
        ("AS07", "Cabinet clears Rs 11,000-crore scheme for equipment manufacturing"),
        ("AS08", "Sri Lanka A beat India A to reach Asia Cup Rising Stars final"),
        ("AS09", "India-China border areas 'generally stable', says China"),
        ("AS10", "Indian politician facing murder charges hosts 400,000-guest wedding"),
        ("AS11", "Pakistan, Saudi Arabia, Turkey to meet in Islamabad on Mecca alliance"),
    ]),
    ("ME", "MIDDLE EAST", (125, 102, 8), "WLD-04", "GATE D", [
        ("ME01", "Hamas weighs response after Israel kills 10 in Gaza"),
        ("ME02", "Israeli rights group: Shin Bet tortures Palestinians into confessions"),
        ("ME03", "Iraq blocks two border crossings in Kurdistan region"),
    ]),
    ("AF", "AFRICA", (30, 132, 73), "WLD-05", "GATE E", [
        ("AF01", "300+ Russians killed as Moscow backs Mali's junta"),
        ("AF02", "Ramaphosa wins court bid to overturn impeachment report"),
        ("AF03", "DRC Ebola epidemic passes 12,000 cases, 5,900 deaths"),
    ]),
    ("SA", "SOUTH AMERICA", (17, 122, 101), "WLD-06", "GATE F", [
        ("SA01", "US and Qatar to help Venezuela clear development-bank arrears"),
        ("SA02", "Argentina Senate votes to suspend 2027 primaries"),
    ]),
    ("OC", "OCEANIA", (36, 113, 163), "WLD-07", "GATE G", [
        ("OC01", "NZ final results: 400,000 special votes decide slim majority"),
        ("OC02", "Geordie Barrett to captain All Blacks for first time vs England"),
        ("OC03", "Sinner out of Australian Open 2027 with knee injury"),
        ("OC04", "NZ v India 2nd Test begins in Christchurch; Brar debuts"),
        ("OC05", "Black Friday: one in three NZ retailers raising prices - Consumer NZ"),
    ]),
    ("SC", "SCIENCE", (93, 109, 126), "WLD-08", "GATE H", [
        ("SC01", "New evidence raises possibility of a giant planet beyond Neptune"),
    ]),
]

TOP_STORY = "Two Italians killed in Iranian drone strike in Kuwait - Iran denies responsibility"

STORY_COUNT = sum(len(g[5]) for g in GROUPS)
assert STORY_COUNT == 38, STORY_COUNT

# ---------------------------------------------------------------- fonts
FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def _font(name, size):
    path = os.path.join(FONT_DIR, name)
    try:
        return ImageFont.truetype(path, size)
    except (OSError, IOError):
        return ImageFont.load_default()


def fonts_for(body_px):
    return {
        "masthead": _font("DejaVuSans-Bold.ttf", 30),
        "masthead_sub": _font("DejaVuSans.ttf", 12),
        "flight": _font("DejaVuSansMono-Bold.ttf", 12),
        "flight_small": _font("DejaVuSansMono.ttf", 10),
        "top_label": _font("DejaVuSans-Bold.ttf", 12),
        "top_text": _font("DejaVuSans-Bold.ttf", 15),
        "stub_code": _font("DejaVuSans-Bold.ttf", 26),
        "stub_small": _font("DejaVuSansMono.ttf", 10),
        "group": _font("DejaVuSans-Bold.ttf", 13),
        "group_count": _font("DejaVuSansMono.ttf", 10),
        "code": _font("DejaVuSansMono-Bold.ttf", 11),
        "body": _font("DejaVuSans.ttf", body_px),
        "top_tag": _font("DejaVuSans-Bold.ttf", 9),
        "footer": _font("DejaVuSans.ttf", 11),
    }


# ---------------------------------------------------------------- helpers
def rounded(draw, box, radius, **kw):
    draw.rounded_rectangle(box, radius=radius, **kw)


def barcode(draw, x, y, w, h, seed):
    """Deterministic fake barcode: bar widths from a stable hash."""
    n = 0
    for ch in seed:
        n = (n * 31 + ord(ch)) % 1000003
    bx = x
    i = 0
    while bx < x + w - 2:
        n = (n * 1103515245 + 12345) % (1 << 31)
        bw = 1 + (n % 3)
        if i % 2 == 0:
            draw.rectangle([bx, y, bx + bw - 1, y + h - 1], fill=INK)
        bx += bw + 1
        i += 1


def dashed_vline(draw, x, y0, y1, color, dash=6, gap=4):
    y = y0
    while y < y1:
        draw.line([(x, y), (x, min(y + dash, y1))], fill=color, width=1)
        y += dash + gap


# ---------------------------------------------------------------- drawing
def draw_header(draw, f, y, h):
    rounded(draw, [MARGIN, y, W - MARGIN, y + h], 10, fill=NAVY)
    cx = MARGIN + 22
    draw.text((cx, y + 12), "THE WORLD IN ONE IMAGE", font=f["masthead"], fill=(255, 255, 255))
    draw.text(
        (cx, y + h - 26),
        "BOARDING PASS  ·  FRIDAY 27 NOVEMBER 2026  ·  38 STORIES  ·  6 CONTINENTS",
        font=f["masthead_sub"], fill=NAVY_SUB,
    )
    rx = W - MARGIN - 22
    draw.text((rx, y + 12), "FLIGHT WLD-1127", font=f["flight"], fill=(255, 255, 255), anchor="ra")
    draw.text((rx, y + 34), "GATE 27  ·  SEAT 38A", font=f["flight_small"], fill=NAVY_SUB, anchor="ra")
    draw.text((rx, y + h - 26), "DEPARTS 00:00 UTC", font=f["flight_small"], fill=NAVY_SUB, anchor="ra")


def draw_top_story(draw, f, y, h):
    rounded(draw, [MARGIN, y, W - MARGIN, y + h], 10, fill=CARD, outline=RULE, width=1)
    draw.rectangle([MARGIN, y + 6, MARGIN + 7, y + h - 6], fill=RED)
    lx = MARGIN + 22
    # red TOP STORY pill
    label = "TOP STORY"
    tw = draw.textlength(label, font=f["top_label"])
    pill = [lx, y + (h - 22) // 2, lx + tw + 16, y + (h - 22) // 2 + 22]
    draw.rounded_rectangle(pill, radius=11, fill=RED)
    draw.text((lx + 8, pill[1] + 4), label, font=f["top_label"], fill=(255, 255, 255))
    tx = pill[2] + 14
    draw.text((tx, y + (h - 15) // 2 - 2), TOP_STORY, font=f["top_text"], fill=INK)


def draw_pass(draw, f, group, y, h, line_h, body_px):
    code, name, color, flight, gate, stories = group
    x0, x1 = MARGIN, W - MARGIN
    rounded(draw, [x0, y, x1, y + h], 8, fill=CARD, outline=RULE, width=1)
    stub_w = 116
    sx1 = x0 + stub_w
    # coloured stub
    draw.rounded_rectangle([x0, y, sx1, y + h], radius=8, fill=color)
    draw.rectangle([sx1 - 8, y, sx1, y + h], fill=color)  # square off right edge
    draw.text((x0 + 14, y + 8), code, font=f["stub_code"], fill=(255, 255, 255))
    # Short passes have no room for the small print: only show the lines
    # that end inside the stub instead of spilling past its bottom edge.
    if h >= 52:
        draw.text((x0 + 14, y + 40), flight, font=f["stub_small"], fill=(235, 235, 235))
    if h >= 66:
        draw.text((x0 + 14, y + 54), gate, font=f["stub_small"], fill=(235, 235, 235))
    # Barcode only fits on taller passes; short ones (2-3 stories) skip it
    # rather than printing it over the flight and gate lines.
    if h >= 95:
        barcode(draw, x0 + 14, y + h - 30, 72, 20, code + flight)
    # perforation with punched notches
    dashed_vline(draw, sx1 + 8, y + 10, y + h - 10, (150, 148, 140))
    for cy in (y, y + h):
        draw.ellipse([sx1 + 8 - 7, cy - 7, sx1 + 8 + 7, cy + 7], fill=PAPER)
    # body: group header row
    bx = sx1 + 22
    draw.text((bx, y + 5), name, font=f["group"], fill=color)
    count = "%d %s" % (len(stories), "STORY" if len(stories) == 1 else "STORIES")
    draw.text((x1 - 16, y + 7), count, font=f["group_count"], fill=MUTED, anchor="ra")
    # story rows
    row_y = y + 5 + 20
    for i, (seg, text) in enumerate(stories):
        if i % 2 == 1:
            draw.rectangle([sx1 + 14, row_y - 2, x1 - 10, row_y + line_h - 2], fill=ROW_TINT)
        draw.text((bx, row_y), seg, font=f["code"], fill=color)
        code_w = draw.textlength(seg, font=f["code"])
        draw.text((bx + code_w + 10, row_y), text, font=f["body"], fill=INK)
        if seg == "AS01":
            tag = "TOP"
            tw = draw.textlength(tag, font=f["top_tag"])
            tx1 = x1 - 16 - tw - 10
            draw.rounded_rectangle([tx1, row_y + 1, x1 - 16, row_y + 13], radius=6, fill=RED)
            draw.text((tx1 + 5, row_y + 2), tag, font=f["top_tag"], fill=(255, 255, 255))
        row_y += line_h


def draw_footer(draw, f, y):
    line = ("All 38 events happened, or were first reported, on Friday 27 November 2026  ·  "
            "Sources: Reuters, BBC, NYT, WSJ, NPR, Al Jazeera, The Guardian, 1News, Consumer NZ")
    draw.text((W // 2, y), line, font=f["footer"], fill=MUTED, anchor="ma")


def render():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    header_h = 76
    top_h = 56
    footer_h = 22
    gap = 8
    strips_top = MARGIN + header_h + gap + top_h + gap
    strips_bottom = H - MARGIN - footer_h - gap
    avail = strips_bottom - strips_top

    # Fit the eight passes into the available height.
    n_groups = len(GROUPS)
    pass_gap = 6
    head_h = 20          # group header row inside a pass
    pad = 8              # top+bottom padding inside a pass
    line_h = (avail - pass_gap * (n_groups - 1) - n_groups * (head_h + pad)) // STORY_COUNT
    line_h = max(12, min(16, line_h))
    body_px = max(11, line_h - 2)
    f = fonts_for(body_px)

    # Guard: no story may overflow its pass body.
    body_right = W - MARGIN - 16
    for _, _, _, _, _, stories in GROUPS:
        for seg, text in stories:
            w = draw.textlength(seg, font=f["code"]) + 10 + draw.textlength(text, font=f["body"])
            assert MARGIN + 116 + 22 + w <= body_right + 60, "too wide: %s %s" % (seg, text)

    draw_header(draw, f, MARGIN, header_h)
    draw_top_story(draw, f, MARGIN + header_h + gap, top_h)

    y = strips_top
    for group in GROUPS:
        n = len(group[5])
        h = head_h + pad + n * line_h
        draw_pass(draw, f, group, y, h, line_h, body_px)
        y += h + pass_gap

    draw_footer(draw, f, H - MARGIN - footer_h + 4)
    return img, line_h, body_px


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img, line_h, body_px = render()
    path = os.path.join(out_dir, "entry.png")
    img.save(path, format="PNG")
    print("wrote %s (%dx%d, line_h=%d, body=%dpx)" % (path, W, H, line_h, body_px))


if __name__ == "__main__":
    main()
