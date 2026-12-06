#!/usr/bin/env python3
"""Compose 'The World in One Day' — Sunday 6 December 2026.

A 1024x1024 newspaper broadsheet built with Pillow. It carries 30
stories, every one dated 6 December 2026 on its cited source (most
describe Saturday 5 December events published as Dec 6 news), across
10 regions, each with a dateline and a verification tag.
Sources, date evidence and the excluded stories are in SOURCES.md.

The 12 large features use AI-generated illustrations pasted from
illust/; the story-locator map is a generated image from illust/
(world-map.webp) with numbered pins added on top. Pillow only sets
type, rules, pins and the timeline — no scene is drawn with code.

Page order, top to bottom:
  masthead -> stats strip -> 12 illustrated features (4 columns x 3 rows)
  -> story-locator map + DATE CHECK / HOW SURE column
  -> UTC timeline -> DAY IN NUMBERS -> 'Also on Sunday' index.
"""

import hashlib
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(BASE, "entry.png")
ART_DIR = os.path.join(BASE, "illust")

PAGE_W, PAGE_H = 1024, 1024
PAPER = (248, 244, 233)
INK = (26, 26, 26)
FADED = (110, 105, 92)
RULE = (60, 58, 50)
RED = (164, 30, 34)
BLUE = (31, 78, 121)
GREEN = (30, 107, 52)
AMBER = (154, 106, 0)
GREY = (90, 90, 90)
HAIR = (200, 194, 178)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def face(path, size):
    return ImageFont.truetype(path, size)


def lines_for(drw, text, fnt, limit):
    """Greedy word wrap to a pixel width; returns the lines."""
    out, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if drw.textlength(trial, font=fnt) <= limit:
            cur = trial
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def block(drw, text, fnt, x, y, limit, max_lines, fill, leading):
    """Draw wrapped text, at most max_lines; return the y below it."""
    shown = lines_for(drw, text, fnt, limit)[:max_lines]
    for i, line in enumerate(shown):
        drw.text((x, y + i * leading), line, font=fnt, fill=fill)
    return y + len(shown) * leading


TAG_FILL = {
    "OFFICIAL": GREEN,
    "REPORT": BLUE,
    "CLAIM": AMBER,
    "CLOSE": GREY,
}


def paste_cover(page, name, x, y, w, h):
    """Centre-crop a generated image into the (x, y, w, h) box."""
    art = Image.open(os.path.join(ART_DIR, name)).convert("RGB")
    if art.width / art.height > w / h:
        nw = int(art.height * w / h)
        off = (art.width - nw) // 2
        art = art.crop((off, 0, off + nw, art.height))
    else:
        nh = int(art.width * h / w)
        off = (art.height - nh) // 2
        art = art.crop((0, off, art.width, off + nh))
    art = art.resize((w, h), Image.LANCZOS)
    # Flat illustrations compress far better as a small palette; the
    # style is flat colour, so 96 colours stay faithful. A light median
    # pass first removes the halftone grain that bloats PNGs.
    art = art.filter(ImageFilter.MedianFilter(3))
    art = art.quantize(colors=96, method=Image.Quantize.MEDIANCUT)
    art = art.convert("RGB")
    page.paste(art, (x, y))


# ------------------------------------------------------------------ data
# (story no., headline, dateline, tag, summary, why-it-matters, illust)
FEATURES = [
    (1, "Fort Hood shooter executed by firing squad",
     "FORT HOOD, TEXAS", "REPORT",
     "The 2009 Fort Hood killer is executed — the first US military "
     "execution in 65 years.",
     "Trump called it an 'Act of Justice'; the Army's first "
     "firing-squad execution since WWII.",
     "lead01-fort-hood"),
    (2, "Trump defends Iran war at Reagan Library",
     "SIMI VALLEY", "REPORT",
     "Trump defends the Iran war and tariffs, hailing 'the greatest "
     "national revival' since Reagan.",
     "Weeks after losing both chambers, he doubles down — and wants "
     "$1.5 trillion for the military.",
     "lead02-trump-reagan"),
    (7, "'China' hackers used AI to breach US agencies",
     "WASHINGTON", "CLAIM",
     "China-linked hackers are suspected of using AI tool Artex to "
     "breach CIA and FBI networks.",
     "Attribution rests on unnamed officials — but the AI-hacking era "
     "has arrived.",
     "lead12-china-hackers"),
    (8, "Russia fires 653 drones and 51 missiles at Ukraine",
     "KYIV", "REPORT",
     "Overnight strikes hit energy sites; Fastiv burns, Odesa loses "
     "heat and water.",
     "The grid war grinds on as winter sets in.",
     "lead03-kyiv-attack"),
    (11, "F-16 goes down over Hormuz; drone boat rescues pilot",
     "STRAIT OF HORMUZ", "REPORT",
     "A US jet crashes near the strait; the pilot is rescued off "
     "Oman by a drone boat.",
     "Second drone-boat rescue of the Iran war — cause still unknown.",
     "lead04-f16-hormuz"),
    (12, "Saudi defences down Houthi missile aimed at Riyadh",
     "RIYADH", "OFFICIAL",
     "Saudi downs a Houthi missile bound for Riyadh; attacks now "
     "come almost daily.",
     "Days after missile debris wounded four at a Riyadh tower.",
     "lead05-riyadh-missile"),
    (13, "Gaza floods leave 1.4 million in tents facing winter",
     "GAZA CITY", "REPORT",
     "Heavy rain floods tent camps; 40,000 shelters damaged, "
     "temperatures down to 13°C.",
     "The cold and the sewage in the floodwater are now the threat.",
     "lead06-gaza-flood"),
    (18, "Gunmen kill 50+ in raids on five Nigerian villages",
     "PLATEAU, NIGERIA", "REPORT",
     "More than 50 die in two days of raids in Plateau State; the "
     "toll reaches 54.",
     "The middle belt's killing season shows no sign of ending.",
     "lead07-nigeria-raids"),
    (19, "Eight killed in attack on Pakistan's Reko Diq mine",
     "REKO DIQ, PAKISTAN", "REPORT",
     "Militants storm Barrick's copper-gold camp, killing eight "
     "hostages; all seven attackers die.",
     "A blow to Pakistan's bid to draw mining investment to "
     "Balochistan.",
     "lead10-reko-diq"),
    (21, "Tunnel fire kills 26 in Fujian",
     "FUJIAN, CHINA", "REPORT",
     "A truck fire in the Jikeng tunnel traps vehicles; most of the "
     "26 dead are bus passengers.",
     "China's deadliest road tunnel fire in years.",
     "lead08-tunnel-fire"),
    (24, "China Coast Guard fires water cannon at Philippine ship",
     "SOUTH CHINA SEA", "OFFICIAL",
     "CCG-4304 water-cannons the Philippine ship BRP Teresa "
     "Magbanua and cuts across its bow.",
     "Nine days inside the Philippine EEZ without permission.",
     "lead09-water-cannon"),
    (27, "Bitcoin crashes below $42,000",
     "NEW YORK", "REPORT",
     "Bitcoin falls 22% to $41,985, its lowest since January 2024; "
     "$3.6bn in bets wiped out.",
     "The quantum-scare rout has now erased 65% from the October "
     "peak.",
     "lead11-bitcoin-crash"),
]

# The other 18 stories, as they appear in the "Also on Sunday" index.
# (story no., headline, dateline)
INDEX = [
    (3, "ICE agent critically injures man in San Antonio", "SAN ANTONIO"),
    (4, "Waltz named press secretary", "WASHINGTON"),
    (5, "Mangione: 'not a hero', sorry", "NEW YORK"),
    (6, "Democrats seek Iran-war leverage", "WASHINGTON"),
    (9, "Ukraine–US talks, day 3 in Miami", "MIAMI"),
    (10, "France halves Russian tourist visas", "PARIS"),
    (14, "Doha Forum: frustration over Iran war", "DOHA"),
    (15, "IRGC: five tankers on fire in Hormuz", "TEHRAN"),
    (16, "Iran, Saudi FMs meet in Doha", "DOHA"),
    (17, "Saudi launches 'decisive response'", "RIYADH"),
    (20, "Bengaluru Pink Line trials begin", "BENGALURU"),
    (22, "Lai: defence is duty, not provocation", "TAIPEI"),
    (23, "TSMC holds US investment at $265bn", "HSINCHU"),
    (25, "Duterte verdict set for Dec 17", "MANILA"),
    (26, "Albanese: more to fight antisemitism", "SYDNEY"),
    (28, "OpenAI, Anthropic confirm crypto flaws", "SAN FRANCISCO"),
    (29, "Man Utd end winless run, 3-1", "MANCHESTER"),
    (30, "Errol Musk hospitalised in Rome", "ROME"),
]

# (minutes after 00:00 UTC on 5 Dec, label, row: 0 above, 1 below)
TIMELINE = [
    (120, "02:00 #8 RUSSIA ATTACK", 0),
    (784, "13:04 #11 F-16 DOWN", 1),
    (950, "15:50 #21 TUNNEL FIRE", 0),
    (971, "16:11 #12 RIYADH MISSILE", 1),
    (1380, "23:00 #27 BITCOIN $42K", 0),
]

NUMBERS = [
    ("653", "drones"),
    ("51", "missiles"),
    ("26", "tunnel dead"),
    ("50+", "Nigeria dead"),
    ("$41,985", "Bitcoin low"),
    ("8", "mine dead"),
]

NOT_DATED_6_DEC = [
    ("MI6 chief: 600,000 Russians killed", "dated 5 Dec"),
    ("Gambia presidential election", "voting 5 Dec, result not yet out"),
    ("Brazil Discord court ruling", "dated 5 Dec"),
]

CUT_FOR_SPACE = (
    "Bangladesh garment strain · Korea winter downpour · NZ recounts · "
    "Thailand arsenic push · Pakistan tractor fine · Canada Day of "
    "Remembrance · Fiji–Nauru HIV rules · Japan expressway trash cans"
)

# Map pins: (story no., px, py) in the 400x156 map panel.
PINS = [
    (1, 62, 66), (2, 42, 60), (7, 82, 48), (8, 205, 32),
    (11, 232, 58), (12, 218, 70), (13, 210, 52), (18, 195, 88),
    (19, 275, 62), (21, 335, 62), (24, 340, 78), (27, 84, 44),
]


# ---------------------------------------------------------------- sections
def draw_masthead(drw):
    drw.line([(20, 6), (PAGE_W - 20, 6)], fill=RULE, width=2)
    drw.text((PAGE_W // 2, 12), "THE WORLD IN ONE DAY",
             font=face(SERIF_B, 46), fill=INK, anchor="ma")
    drw.text((20, 66), "SUNDAY, 6 DECEMBER 2026",
             font=face(SANS_B, 13), fill=RED)
    drw.text((PAGE_W - 20, 66),
             "FIRST EDITION  ·  ALL STORIES DATED 6 DECEMBER 2026",
             font=face(SANS_B, 13), fill=INK, anchor="ra")
    drw.line([(20, 86), (PAGE_W - 20, 86)], fill=RULE, width=2)


def draw_stats(drw):
    y = 92
    drw.text((20, y), "30 STORIES", font=face(SANS_B, 13), fill=INK)
    drw.text((160, y), "10 REGIONS", font=face(SANS_B, 13), fill=INK)
    drw.text((290, y), "12 ILLUSTRATED FEATURES",
             font=face(SANS_B, 13), fill=INK)
    drw.text((PAGE_W - 20, y), "ALL DATED 6 DEC 2026  ·  VERIFIED",
             font=face(SANS_B, 13), fill=RED, anchor="ra")
    drw.line([(20, 112), (PAGE_W - 20, 112)], fill=RULE, width=1)


def draw_feature(drw, page, item, x, y, cw, ch):
    num, head, place, tag, summ, why, art_name = item
    ill_h = 58
    paste_cover(page, art_name + ".webp", x, y, cw, ill_h)
    drw.rectangle([x, y, x + cw, y + ill_h], outline=INK, width=1)
    drw.ellipse([x + 4, y + 4, x + 26, y + 26], fill=RED, outline=PAPER)
    drw.text((x + 15, y + 7), str(num), font=face(SANS_B, 12),
             fill=(255, 255, 255), anchor="ma")
    # tag chip + dateline
    ty = y + ill_h + 4
    drw.rectangle([x, ty, x + 76, ty + 14], fill=TAG_FILL.get(tag, BLUE))
    drw.text((x + 38, ty + 1), tag, font=face(SANS_B, 9),
             fill=(255, 255, 255), anchor="ma")
    drw.text((x + 82, ty + 1), place, font=face(SANS_B, 10), fill=FADED)
    # headline, summary, why-it-matters
    hy = ty + 18
    block(drw, head, face(SERIF_B, 14), x, hy, cw, 2, INK, 16)
    sy = hy + 34
    block(drw, summ, face(SANS, 10), x, sy, cw, 2, INK, 12)
    wy = sy + 26
    drw.text((x, wy), "WHY IT MATTERS", font=face(SANS_B, 8), fill=RED)
    block(drw, why, face(SANS, 9), x, wy + 11, cw, 2, (70, 66, 58), 11)
    drw.line([(x, y + ch - 2), (x + cw, y + ch - 2)], fill=HAIR, width=1)


def draw_map_band(drw, page):
    # Generated world map (left) with numbered pins.
    x, y, w, h = 20, 666, 400, 156
    drw.text((x, 648), "WHERE THE NEWS IS  —  STORY LOCATOR",
             font=face(SANS_B, 12), fill=INK)
    paste_cover(page, "world-map.webp", x, y, w, h)
    drw.rectangle([x, y, x + w, y + h], outline=RULE, width=1)
    for num, px, py in PINS:
        cx, cy = x + px, y + py
        drw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED,
                    outline=PAPER)
        drw.text((cx, cy - 6), str(num), font=face(SANS_B, 8),
                 fill=(255, 255, 255), anchor="ma")

    # DATE CHECK + HOW SURE (right).
    x = 440
    drw.text((x, 648), "DATE CHECK — ALL 30 STORIES DATED 6 DEC 2026",
             font=face(SANS_B, 11), fill=RED)
    yy = 668
    yy = block(drw, "Every story is dated 6 December 2026 on its "
               "source. Most describe Saturday 5 Dec events — the "
               "Fort Hood execution, the tunnel fire, the Bitcoin "
               "crash — published as Dec 6 news.",
               face(SANS, 9), x, yy, 564, 3, INK, 11) + 4
    drw.text((x, yy), "LEFT OUT ON PURPOSE:", font=face(SANS_B, 9),
             fill=INK)
    yy += 13
    for head, when in NOT_DATED_6_DEC:
        drw.text((x, yy), "✕", font=face(SANS_B, 10), fill=RED)
        yy = block(drw, "%s — %s." % (head, when), face(SANS, 9),
                   x + 14, yy, 544, 1, INK, 11) + 2
    yy += 2
    drw.text((x, yy), "CUT FOR SPACE — 8 MORE VERIFIED DEC 6 STORIES:",
             font=face(SANS_B, 9), fill=INK)
    yy += 13
    yy = block(drw, CUT_FOR_SPACE + ". See SOURCES.md.",
               face(SANS, 9), x, yy, 564, 2, INK, 11) + 4
    drw.text((x, yy), "HOW SURE ARE WE?  ", font=face(SANS_B, 9),
             fill=INK)
    legend = ("OFFICIAL = stated by an authority  ·  REPORT = press "
              "report, dated 6 Dec  ·  CLAIM = attributed, unverified  "
              "·  CLOSE = not yet announced.")
    block(drw, legend, face(SANS, 9), x, yy + 13, 564, 2, FADED, 11)


def draw_timeline(drw, x, y, w):
    drw.text((x, y), "THE DAY IN UTC  —  SATURDAY 5 DECEMBER 2026, 00:00 TO 24:00",
             font=face(SANS_B, 12), fill=INK)
    span = 1440.0  # 00:00 -> 24:00 UTC on 5 Dec
    strip = y + 30
    drw.line([(x, strip), (x + w, strip)], fill=RULE, width=2)
    for off, label, row in TIMELINE:
        px = x + (off / span) * w
        drw.ellipse([px - 4, strip - 4, px + 4, strip + 4], fill=RED)
        ly = strip - 14 if row == 0 else strip + 8
        # Keep labels inside the page: clamp the anchor point.
        cx = min(max(px, x + 55), x + w - 55)
        drw.text((cx, ly), label, font=face(SANS_B, 8), fill=INK,
                 anchor="ma")


def draw_numbers(drw, x, y):
    drw.text((x, y), "DAY IN NUMBERS",
             font=face(SANS_B, 11), fill=RED)
    parts = ["%s %s" % (value, what) for value, what in NUMBERS]
    line = "  ·  ".join(parts)
    fnt = face(SANS_B, 10)
    while drw.textlength(line, font=fnt) > PAGE_W - 20 - (x + 128) \
            and fnt.size > 7:
        fnt = face(SANS_B, fnt.size - 1)
    drw.text((x + 128, y), line, font=fnt, fill=INK)


def draw_index(drw, y):
    x = 20
    drw.text((x, y), "ALSO ON SUNDAY — THE OTHER 18 STORIES, ALL DATED 6 DEC 2026",
             font=face(SANS_B, 11), fill=INK)
    col_w = 320
    per_col = 6
    for i, (num, head, place) in enumerate(INDEX):
        col, row = i // per_col, i % per_col
        ix = x + col * (col_w + 8)
        iy = y + 16 + row * 14
        drw.text((ix, iy), "%d." % num, font=face(SANS_B, 8), fill=RED)
        drw.text((ix + 20, iy), "%s — %s · 6 DEC" % (head, place),
                 font=face(SANS, 8), fill=INK)


def build():
    page = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    drw = ImageDraw.Draw(page)

    draw_masthead(drw)
    draw_stats(drw)

    cw, ch = 237, 174
    xs = [20, 269, 518, 767]
    ys = [118, 292, 466]
    for i, item in enumerate(FEATURES):
        col, row = i % 4, i // 4
        draw_feature(drw, page, item, xs[col], ys[row], cw, ch)

    draw_map_band(drw, page)
    draw_timeline(drw, 20, 832, 984)
    draw_numbers(drw, 20, 886)
    draw_index(drw, 910)

    drw.line([(20, 1014), (PAGE_W - 20, 1014)], fill=RULE, width=1)

    page.save(TARGET, "PNG", optimize=True)
    size = os.path.getsize(TARGET)
    digest = hashlib.sha256(open(TARGET, "rb").read()).hexdigest()
    print("wrote %s: %d bytes, sha256 %s" % (TARGET, size, digest))
    return size, digest


if __name__ == "__main__":
    build()
